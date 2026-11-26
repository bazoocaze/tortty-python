"""Kitty graphics protocol (APC `G ...`) — the pure part.

An app sends an image like this::

    ESC _ G a=T,f=100,i=1,q=2;<base64 of the PNG> ESC \\

and the terminal answers (unless silence was asked) `ESC _ G i=1;OK ESC \\`.
Only the parse/decoding and the list of *placements* live here; cairo comes
later, in `window.py` (`surface_from_image`). That is what makes the protocol
testable without a display.

Supported (enough for `kitten icat`):

    a=t transmit   a=T transmit+show   a=p show (already transmitted)
    a=d delete (d=i/p/P/a)   a=q query   p=<placement id, reused to move>
    f=24 RGB  f=32 RGBA  f=100 PNG   (m=1 for a chunked image)
    i=<id>  c=<columns>  r=<rows>  C=1 (do not move the cursor)  q=<silence>
    x=/y=/w=/h= source crop (refused outside the image, cells follow it)

    a=f frame (`z=` gap, `x=`/`y=`/`s=`/`v=` rect, `X=` replace, `Y=`/`c=` canvas)
    a=c compose a rect (`X=` blends)   a=a animate (`s=` 1 stop / 2 run / 3 loop)
    z=<n> (`<0`: behind text)

Compression `o=z` is supported (zlib), transmission by file/shared memory
(`t=f`/`t=t`/`t=s`) reads the path the child names, and an image carries a
serial (`Image.stamp`) so the view knows a bitmap changed. The iTerm2 form
(`OSC 1337;File=`, P84) also lands here: `inline()` paints at the cursor, and
DECSIXEL (P83) is decoded by `decode_sixel` into ARGB32 (fmt 101).
"""

import base64
import colorsys
import itertools
import math
import struct
import zlib

from .media import MEDIA_MAX

SIXEL_MAX_PX = 16 << 20  # teto do bitmap: 16 MP (P83)
SIXEL_MAX_SIDE = 8192  # e nenhum lado passa disso
SIXEL_KEEP = 64  # sem `d=` nem id, o mais antigo sai com as colocações (P116)


def png_size(data):
    """Largura/altura do IHDR — o PNG já diz, então não precisa de s=/v=."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return 0, 0
    return struct.unpack(">II", data[16:24])


def _sixel_nums(data, i):
    """Lê `P1;P2;...` a partir de i: devolve (lista, índice depois do último)."""
    out = []
    n = len(data)
    while i < n:
        j = i
        while j < n and data[j].isdigit():
            j += 1
        if j == i:
            break
        out.append(int(data[i:j]))
        i = j
        if i < n and data[i] == ";":
            i += 1
        else:
            break
    return out, i


def _sixel_color(mode, vals):
    """`#` definition: mode 2 is RGB in %, mode 1 is HLS (hue 0..360)."""
    if mode == 1:
        matiz, luz, sat = vals[0] * 3.6 / 360, vals[1] / 100, vals[2] / 100
        r, g, b = colorsys.hls_to_rgb(matiz, luz, sat)
        return round(r * 255), round(g * 255), round(b * 255)
    return tuple(min(255, round(v * 255 / 100)) for v in vals[:3])


def decode_sixel(data, bg=None):
    """DECSIXEL -> (width, height, ARGB32 rows) or (0, 0, None) (P83). Pure.

    Sixel draws six vertical pixels per character, one band at a time; the
    canvas grows as the stream asks for it. `bg` (an (r, g, b) tuple, normally
    the terminal background, `Ps2`=0/2) fills the pixels the stream never sets
    and is the colour before the first `#`; without it the canvas stays
    transparent, which is what the checks use.
    """
    colors = {}
    rgb = (0, 0, 0) if bg is None else bg
    rows = []  # one bytearray per pixel row, ARGB32 (=BGRA bytes)
    x = top = 0
    w = h = 0

    def paint(bits, rep):
        nonlocal x, w, h
        px = bytes((rgb[2], rgb[1], rgb[0], 255))
        for _ in range(rep):
            if bits:
                for bit in range(6):
                    if bits >> bit & 1:
                        y = top + bit
                        while len(rows) <= y:
                            rows.append(bytearray())
                        row = rows[y]
                        need = (x + 1) * 4
                        if len(row) < need:
                            row.extend(bytes(need - len(row)))
                        row[x * 4 : x * 4 + 4] = px
            x += 1
            if x > SIXEL_MAX_SIDE:
                return
        w = max(w, x)

    i, n = 0, len(data)
    while i < n:
        c = data[i]
        if c == "#":
            fields, i = _sixel_nums(data, i + 1)
            if len(fields) >= 5:
                colors[fields[0]] = _sixel_color(fields[1], fields[2:5])
            if fields:
                rgb = colors.get(fields[0], (0, 0, 0))
        elif c == '"':
            fields, i = _sixel_nums(data, i + 1)
            if len(fields) >= 4:  # Pan;Pad;Ph;Pv
                w, h = max(w, fields[2]), max(h, fields[3])
        elif c == "!":
            fields, i = _sixel_nums(data, i + 1)
            rep = fields[0] if fields else 1
            if i < n and "?" <= data[i] <= "~":
                paint(ord(data[i]) - 0x3F, min(rep, SIXEL_MAX_SIDE))
                i += 1
        elif c == "$":
            x, i = 0, i + 1
        elif c == "-":
            top, x, i = top + 6, 0, i + 1
        elif "?" <= c <= "~":
            paint(ord(c) - 0x3F, 1)
            i += 1
        else:  # newline and anything else outside the alphabet
            i += 1

    if not rows:
        return 0, 0, None
    w = max(w, max((len(r) // 4 for r in rows), default=0))
    h = max(h, len(rows))  # `h` já traz o Ph;Pv do raster, quando veio
    if not w or not h or w > SIXEL_MAX_SIDE or w * h > SIXEL_MAX_PX:
        return 0, 0, None
    if bg is None:
        buf = bytearray(w * h * 4)
    else:  # fundo do tema: opaco, sem buraco entre as bandas
        buf = bytearray(bytes((bg[2], bg[1], bg[0], 255)) * (w * h))
    for y, row in enumerate(rows):
        if row:
            buf[y * w * 4 : y * w * 4 + len(row)] = row
    return w, h, buf


ANIM_GAP_MS = 40  # `z=` ausente: quanto um frame espera (default da kitty)
ANIM_FRAMES_MAX = 512  # teto de frames por imagem: 320x160 RGBA são 200 KB cada


def argb32(data, width, height, fmt):
    """RGBA/RGB -> ARGB32 do cairo (BGRA premultiplicado) por slice (P92)."""
    n = width * height
    out = bytearray(n * 4)
    if fmt == 24:
        out[0::4], out[1::4], out[2::4] = data[2::3], data[1::3], data[0::3]
        out[3::4] = b"\xff" * n
    else:
        out[0::4], out[1::4] = data[2::4], data[1::4]
        out[2::4], out[3::4] = data[0::4], data[3::4]
    if fmt == 32 and data[3::4] != b"\xff" * n:
        for i in range(0, n * 4, 4):  # alpha parcial: premultiplica (raro)
            a = out[i + 3]
            if a == 0:
                out[i : i + 3] = b"\x00\x00\x00"
            elif a != 255:
                out[i] = out[i] * a // 255
                out[i + 1] = out[i + 1] * a // 255
                out[i + 2] = out[i + 2] * a // 255
    return out


_SERIAL = itertools.count(1)  # muda a cada bitmap novo: a chave do cache do view


def blit(dst, dw, dh, src, sw, sh, ox, oy):
    """Copia o bitmap ARGB32 `src` (sw x sh) sobre `dst` (dw x dh) em (ox, oy)."""
    x0, x1 = max(0, ox), min(dw, ox + sw)
    if x1 <= x0:
        return
    n = (x1 - x0) * 4
    for y in range(max(0, oy), min(dh, oy + sh)):
        s = (y - oy) * sw * 4 + (x0 - ox) * 4
        d = (y * dw + x0) * 4
        dst[d : d + n] = src[s : s + n]


def blend(dst, dw, dh, src, sw, sh, ox, oy):
    """Como `blit`, mas mistura por cima (src-over, P117, kitty).

    Premultiplicado dos dois lados: `X=1` sobrescreve, sem ele o alpha manda.
    """
    for y in range(max(0, oy), min(dh, oy + sh)):
        for x in range(max(0, ox), min(dw, ox + sw)):
            si, di = ((y - oy) * sw + (x - ox)) * 4, (y * dw + x) * 4
            sa = src[si + 3]
            if sa == 255:
                dst[di : di + 4] = src[si : si + 4]
            elif sa:
                inv = 255 - sa
                dst[di] = src[si] + dst[di] * inv // 255
                dst[di + 1] = src[si + 1] + dst[di + 1] * inv // 255
                dst[di + 2] = src[si + 2] + dst[di + 2] * inv // 255
                dst[di + 3] = sa + dst[di + 3] * inv // 255


def canvas_buf(value, w, h):
    """Um bitmap w x h da cor RGBA de 32 bits `value` (`Y=`, P117, Rust)."""
    r, g, b, a = (value >> 24) & 255, (value >> 16) & 255, (value >> 8) & 255, value & 255
    if a == 0:
        return bytearray(w * h * 4)  # `0` é um pixel preto e transparente
    return bytearray(bytes((b * a // 255, g * a // 255, r * a // 255, a)) * (w * h))


def _over(dst, dw, dh, src, sw, sh, ox, oy, replace):
    """`X=1` sobrescreve (`blit`); sem ele mistura (`blend`, P117)."""
    if replace:
        blit(dst, dw, dh, src, sw, sh, ox, oy)
    else:
        blend(dst, dw, dh, src, sw, sh, ox, oy)


class Frame:
    """Um frame de animação: o bitmap inteiro, o `z=` e o ARGB32 já montado."""

    __slots__ = ("fmt", "data", "gap", "buf")

    def __init__(self, fmt, data, gap=None):
        self.fmt, self.data, self.gap, self.buf = fmt, data, gap, None


class Anim:
    """A metade sem relógio: qual frame está na tela e quando troca (P92)."""

    __slots__ = ("current", "mode", "loops", "played", "due")

    def __init__(self):
        self.current = 1  # 1-based, como o `c=`
        self.mode = 0  # 0 nunca controlada, 1 parada, 2 rodando, 3 em laço
        self.loops = 1  # `v=`: quantas voltas (0 = para sempre)
        self.played = 0  # quantas vezes chegou no fim
        self.due = 0.0  # relógio (ms) da próxima troca; 0 = já


class Image:
    __slots__ = ("id", "width", "height", "fmt", "data", "frames", "anim", "stamp", "sixel")

    def __init__(self, id_, width, height, fmt, data, sixel=False):
        self.id, self.width, self.height = id_, width, height
        self.fmt, self.data = fmt, data
        self.sixel = sixel  # P116: só o sixel entra no teto de 64
        self.frames = [Frame(fmt, data)]  # o frame 1 é o que veio na transmissão
        self.anim = Anim()
        self.stamp = next(_SERIAL)

    def touch(self):
        """O bitmap mudou: o cache de surface do view tem de largar o antigo."""
        self.stamp = next(_SERIAL)
        return self

    def argb(self, seat):
        """ARGB32 do frame `seat` (1-based), convertido uma vez e guardado."""
        frame = self.frames[seat - 1]
        if frame.buf is None:
            frame.buf = (
                frame.data
                if frame.fmt == 101
                else argb32(frame.data, self.width, self.height, frame.fmt)
            )
        return frame.buf

    def gap_ms(self, seat):
        """Quanto o frame `seat` (1-based) fica na tela."""
        gap = self.frames[seat - 1].gap
        return ANIM_GAP_MS if gap is None else max(1, gap)

    def show_frame(self, seat):
        """Põe o frame na imagem: o view.py desenha fmt 101 sem cópia (P83)."""
        self.fmt, self.data = 101, self.argb(seat)
        self.touch()


def iterm_dim(spec, px, cell_len, total_px):
    """`N` células, `Npx`, `N%` da tela ou `auto` (o tamanho em pixels)."""
    if not spec or spec == "auto":
        return max(1, math.ceil(px / cell_len)) if px else 0
    try:
        if spec.endswith("%"):
            return max(1, math.ceil(total_px * float(spec[:-1]) / 100 / cell_len))
        if spec.endswith("px"):
            return max(1, math.ceil(float(spec[:-2]) / cell_len))
        return max(1, int(float(spec)))
    except ValueError:
        return 0


class Placement:
    __slots__ = ("image_id", "pid", "col", "row", "cols", "rows", "dx", "dy", "z", "crop")

    def __init__(self, image_id, col, row, cols, rows, dx=0, dy=0, z=0, pid=0, crop=None):
        self.image_id, self.pid, self.col, self.row = image_id, pid, col, row
        self.cols, self.rows = cols, rows
        # `z=`: maior fica na frente; negativo vai ATRÁS do texto (como no kitty)
        self.z = z
        # `X=`/`Y=`: deslocamento em PIXELS da imagem dentro da primeira
        # célula. É assim que o `icat` centraliza (ele move o cursor por
        # células inteiras e deixe o resto no offset).
        self.dx, self.dy = dx, dy
        # `x=`/`y=`/`w=`/`h=`: o retângulo da FONTE a mostrar, em pixels da
        # imagem; `None` é a imagem inteira (P118, kitty)
        self.crop = crop


class Graphics:
    def __init__(self):
        self.images = {}  # id -> Image
        self.placements = []  # o que está desenhado agora
        self.saved = None  # placement do buffer principal enquanto o alt está no ar
        self._next_id = 1
        self._buf = None  # chunks de uma transmissão em curso (m=1)
        self.measure = None  # set by the GUI layer; the pure layer needs no decoder
        self.load = None  # set by the GUI layer; P96 reads the file/memory the child names

    # -- utilidades ---------------------------------------------------
    def clear(self):
        self.images.clear()
        self.placements.clear()
        self.saved = None
        self._buf = None

    def erase(self, top, bottom, left, right):
        """P86: erasing the cells takes the picture drawn in them.

        `ED`/`EL`/`ECH` erase cells; without this the placement survived, and an
        app that paints over without the alternate screen (`mc`) kept the image
        in every cell it left blank. A picture in the history is out of 0..rows
        and stays, so scrolling up to it still finds it.
        """
        if top >= bottom or left >= right:
            return
        self.placements = [
            p
            for p in self.placements
            if not (
                p.row < bottom and p.row + p.rows > top and p.col < right and p.col + p.cols > left
            )
        ]

    def enter_alt(self):
        """The alternate screen has its own set; the main one waits here (P86)."""
        self.saved = self.placements
        self.placements = []

    def leave_alt(self):
        """Leaving gives the main screen's pictures back, on their own lines."""
        if self.saved is not None:
            self.placements = self.saved
            self.saved = None

    def scroll(self, top, bottom, floor=None):
        """Acompanha o scroll: placements sobem junto com o texto.

        `floor`: até que linha (negativa, ou seja dentro do scrollback) guardar
        uma colocação que saiu pelo topo. `None` = descarta (scroll de região,
        onde não existe histórico). Sem isso a imagem sumia na primeira linha
        que rolava e não voltava ao subir no histórico com o wheel.
        """
        keep = []
        for p in self.placements:
            if p.row > bottom:
                keep.append(p)  # fora da região: não mexe
                continue
            p.row -= 1
            if floor is not None and p.row >= floor:
                keep.append(p)
            elif floor is None and p.row >= top:
                keep.append(p)
        self.placements = keep

    def drop_above(self, floor):
        """Descarta o que saiu de vez do scrollback (as linhas mais antigas)."""
        self.placements = [p for p in self.placements if p.row >= floor]

    def _media(self, kv, payload):
        """Os bytes de uma transmissão por arquivo/memória, ou None (P96).

        `t=f` e `t=t` mandam um CAMINHO no lugar dos pixels, `t=s` manda o nome
        de uma memória POSIX (que mora em /dev/shm). Quem abre o arquivo é o
        `view.py` pelo gancho `load`; aqui só se confere o teto.
        """
        kind = kv.get("t", "d")
        if kind == "d" or self.load is None:
            return None
        path = payload.decode("utf-8", "replace").strip()
        if not path:
            return None
        if kind == "s":
            path = "/dev/shm/" + path.lstrip("/")
        try:
            data = self.load(path, kind == "t")  # `t=t` é temporário: apaga
        except Exception:
            return None
        if not data or len(data) > MEDIA_MAX:
            return None
        return data

    def paint_order(self, behind):
        """As colocações de um lado do texto, em ordem de `z` (kitty, P99).

        `behind` é o lado: `z` negativo vai atrás do texto (e o desenho precisa
        disso antes das letras); empate em `z` mantém a ordem de chegada.
        """
        return sorted((p for p in self.placements if (p.z < 0) == behind), key=lambda p: p.z)

    def _place(self, img, kv, cursor, cell):
        cw, ch = cell
        iw, ih = max(1, img.width), max(1, img.height)
        try:  # `x=`/`y=`/`w=`/`h=`: o recorte da fonte; fora dela, recusado (P118)
            x = int(kv.get("x") or 0)
            y = int(kv.get("y") or 0)
            w = int(kv["w"]) if kv.get("w") else iw
            h = int(kv["h"]) if kv.get("h") else ih
            pid = int(kv.get("p", "0") or 0)
        except ValueError:
            return None
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > iw or y + h > ih:
            return None
        # sem `c=`/`r=`, as células seguem o recorte, não a imagem inteira
        cols = int(kv["c"]) if kv.get("c") else max(1, math.ceil(w / cw))
        rows = int(kv["r"]) if kv.get("r") else max(1, math.ceil(h / ch))
        col, row = cursor
        dx = int(kv.get("X") or 0)
        dy = int(kv.get("Y") or 0)
        z = int(kv.get("z") or 0)
        if pid:  # o mesmo (imagem, p) move a colocação, não soma outra (P119)
            self.placements = [
                p for p in self.placements if not (p.image_id == img.id and p.pid == pid)
            ]
        self.placements.append(
            Placement(img.id, col, row, cols, rows, dx, dy, z, pid, (x, y, w, h))
        )
        return rows

    def inline(self, body, cursor=(0, 0), cell=(10, 19), screen=(0, 0)):
        """`OSC 1337;File=...:<base64>` (P84): desenha no cursor e diz quantas linhas.

        O iTerm2 manda qualquer formato que ele saiba ler — o `chafa` manda
        TIFF — então aqui os bytes ficam crus e quem decodifica é o `view.py`.
        Devolve `(linhas, move)`, no mesmo contrato do `handle`.
        """
        if not body.startswith("File="):
            return 0, False
        args, _, payload = body[5:].partition(":")
        kv = {}
        for item in args.split(";"):
            k, _, v = item.partition("=")
            if k:
                kv[k] = v
        if kv.get("inline", "1") == "0":
            return 0, False  # download sem mostrar
        try:
            data = base64.b64decode(payload + "=" * (-len(payload) % 4))
        except Exception:
            return 0, False
        if not data:
            return 0, False
        width, height = png_size(data)  # 0,0 fora do PNG (TIFF, JPEG)
        if (not width or not height) and self.measure is not None:
            try:
                width, height = self.measure(data) or (0, 0)  # P90: imgcat manda só o File=
            except Exception:
                width, height = 0, 0
        cw, ch = cell
        w_spec, h_spec = kv.get("width", ""), kv.get("height", "")
        cols = iterm_dim(w_spec, width, cw, screen[0])
        rows = iterm_dim(h_spec, height, ch, screen[1])
        # preserveAspectRatio=1 (o default): o lado que falta sai da proporção
        if kv.get("preserveAspectRatio", "1") != "0" and width and height:
            if cols and not h_spec:
                rows = max(1, math.ceil(cols * cw * height / width / ch))
            elif rows and not w_spec:
                cols = max(1, math.ceil(rows * ch * width / height / cw))
        if not cols or not rows:
            return 0, False  # sem tamanho e sem cabeçalho: nada a desenhar
        ident = self._next_id
        self._next_id += 1
        self.images[ident] = Image(ident, width, height, 100, data)
        self.placements.append(
            Placement(ident, cursor[0], cursor[1], cols, rows, crop=(0, 0, width, height))
        )
        return rows, True

    def sixel(self, data, cursor=(0, 0), cell=(10, 19), bg=None):
        """DECSIXEL (P83): decodifica e coloca no cursor, como o iTerm2 faz."""
        w, h, buf = decode_sixel(data, bg)
        if not w or not h:
            return 0, False
        cw, ch = cell
        ident = self._next_id
        self._next_id += 1
        # fmt 101 = ARGB32 pronto: o view.py entrega ao cairo sem cópia por pixel
        self.images[ident] = Image(ident, w, h, 101, buf, sixel=True)
        self._prune_sixel()  # P116: sem `d=`, um por frame de vídeo crescia sem fim
        cols, rows = max(1, math.ceil(w / cw)), max(1, math.ceil(h / ch))
        self.placements.append(
            Placement(ident, cursor[0], cursor[1], cols, rows, crop=(0, 0, w, h))
        )
        return rows, True

    def _prune_sixel(self):
        """Só os 64 sixels mais novos ficam, com as colocações (P116, Rust)."""
        ids = sorted(i for i, img in self.images.items() if img.sixel)
        for drop in ids[: max(0, len(ids) - SIXEL_KEEP)]:
            self.images.pop(drop, None)
            self.placements = [p for p in self.placements if p.image_id != drop]

    # -- o protocolo --------------------------------------------------
    def handle(self, body, cursor=(0, 0), cell=(10, 19)):
        """Processa o `G...` de um APC. Devolve `(respostas, linhas, move)`.

        `respostas` são os corpos de APC a devolver ao app (sem ESC _ / ST);
        `linhas` é quantas linhas a imagem ocupou; `move` diz se o cursor deve
        descer (o `C=1` pede pra não mexer).
        """
        if not body.startswith("G"):
            return [], 0, False
        stream = body[1:]

        ctrl, sep, payload = stream.partition(";")
        cur = {}
        for item in ctrl.split(","):
            if item:
                k, _, v = item.partition("=")
                cur[k] = v
        # the control data of the FIRST chunk covers the whole transmission
        if self._buf is None:
            self._buf = {"data": b"", "kv": dict(cur)}
        # each chunk is base64 on its own, padding included (chafa and icat both
        # do it): decoding the join would stop at the first `=`
        try:
            self._buf["data"] += base64.b64decode(payload + "=" * (-len(payload) % 4))
        except Exception:
            kv = self._buf["kv"]
            self._buf = None
            return ["G" + self._err(kv, "EINVAL:base64")], 0, False
        if cur.get("m") == "1":
            return [], 0, False  # still more chunks to come

        kv, data = self._buf["kv"], self._buf["data"]
        self._buf = None
        from_media = kv.get("t", "d") != "d"
        if from_media:
            # the payload was a PATH: the bytes come from the reader hook
            data = self._media(kv, data)
            if data is None:
                ident = int(kv["i"]) if kv.get("i") else 0
                return ([] if kv.get("q", "0") != "0" else [f"Gi={ident};ENOENT:file"]), 0, False
        if kv.get("o") == "z" and data:
            # `o=z`: o payload vem comprimido (o `icat --place` manda PNG
            # decodificado + zlib pra escalar no terminal sem reencodar)
            try:
                data = zlib.decompress(data)
            except zlib.error:
                return ["G" + self._err(kv, "EINVAL:zlib")], 0, False

        action = kv.get("a", "t")
        quiet = kv.get("q", "0") != "0"
        ident = int(kv["i"]) if kv.get("i") else 0

        if action == "f":
            return self._frame(kv, data, quiet)
        if action == "a":
            return self._anim(kv, quiet)
        if action == "c":
            return self._compose(kv, data, quiet)
        if action == "q":
            # `a=q` é sonda de CAPACIDADE, não consulta de imagem: o
            # `kitten icat` manda três (direto / arquivo / memória) e só segue
            # se receber OK na de transmissão direta. Responder ENOENT por o
            # id não existir faz o icat desistir com "terminal does not
            # support the graphics protocol".
            medium = kv.get("t", "d")
            fmt = int(kv.get("f", "32"))
            if medium == "d":
                ok = fmt in (24, 32, 100)
            else:
                ok = from_media  # a sonda já leu o caminho acima: OK = "eu leio"
            name = "OK" if ok else "EINVAL:unsupported transmission"
            return ([f"Gi={ident};{name}"] if ident else []), 0, False
        if action == "d":
            how = kv.get("d", "a")
            if how == "i":
                self.images.pop(ident, None)
                self.placements = [p for p in self.placements if p.image_id != ident]
            elif how in ("p", "P"):  # P119: por colocação, sem apagar a imagem
                pid = kv.get("p")
                try:
                    pid = int(pid) if pid is not None else None
                except ValueError:
                    pid = None
                if how == "p":  # uma só; sem `p=`, nada casa (kitty)
                    self.placements = [
                        p for p in self.placements if not (p.image_id == ident and p.pid == pid)
                    ]
                else:
                    self.placements = [p for p in self.placements if p.image_id != ident]
            elif how in ("f", "F"):  # P122: os frames vão, a imagem fica
                img = self.images.get(ident)
                if img is not None:
                    img.frames, img.anim = img.frames[:1], Anim()
            else:
                self.placements.clear()
                if how == "a":
                    self.images.clear()
            return ([] if quiet else ["Gi=%d;OK" % ident]), 0, False
        if action == "p":
            img = self.images.get(ident)
            if img is None:
                return (["Gi=%d;ENOENT" % ident], 0, False)
            rows = self._place(img, kv, cursor, cell)
            if rows is None:  # o recorte saiu da imagem: recusado, não clampado
                return (["Gi=%d;EINVAL:crop outside the image" % ident], 0, False)
            return (
                ([] if quiet else ["Gi=%d;OK" % ident]),
                rows,
                kv.get("C") != "1",
            )
        if action not in ("t", "T"):
            return (
                ([] if quiet else ["G" + self._err(kv, "EINVAL:action")]),
                0,
                False,
            )

        # transmissão: f=24/32/100 (PNG é autodetectado pelo magic)
        fmt = int(kv.get("f", "32"))
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            fmt = 100
        if fmt == 100:
            width, height = png_size(data)
            width = int(kv.get("s") or width)
            height = int(kv.get("v") or height)
        else:
            width, height = int(kv.get("s") or 0), int(kv.get("v") or 0)
            need = width * height * (4 if fmt == 32 else 3)
            if not width or not height or len(data) < need:
                return ([f"Gi={ident};EINVAL:size"], 0, False)
        if not ident:
            ident = self._next_id
            self._next_id += 1
        img = Image(ident, width, height, fmt, data)
        self.images[ident] = img
        rows = 0
        move = False
        if action == "T":
            rows = self._place(img, kv, cursor, cell)
            if rows is None:  # a transmissão fica; só a colocação é recusada
                return (["Gi=%d;EINVAL:crop outside the image" % ident], 0, False)
            move = kv.get("C") != "1"
        return ([] if quiet else [f"Gi={ident};OK"]), rows, move

    def _frame(self, kv, data, quiet):
        """`a=f`: mais um frame; `x=`/`y=`/`s=`/`v=` compõe só um retângulo (P92)."""
        ident = int(kv.get("i", "0") or 0)
        img = self.images.get(ident)
        if img is None:
            return ([] if quiet else ["G" + self._err(kv, "ENOENT:image")]), 0, False
        w, h = int(kv.get("s", "0") or 0), int(kv.get("v", "0") or 0)
        x, y = int(kv.get("x", "0") or 0), int(kv.get("y", "0") or 0)
        at = int(kv.get("r", "0") or 0)  # 1-based: substitui um frame existente
        gap = int(kv["z"]) if kv.get("z") else None
        if x or y or (w and w != img.width) or (h and h != img.height):
            frame = self._rect_frame(img, kv, data, x, y, w, h, at, gap)
            if frame is None:
                return ([] if quiet else ["G" + self._err(kv, "EINVAL:frame rect")]), 0, False
        else:
            fmt = int(kv.get("f", "32") or 32)
            if fmt not in (24, 32) or len(data) < img.width * img.height * (3, 4)[fmt == 32]:
                return ([] if quiet else ["G" + self._err(kv, "EINVAL:frame")]), 0, False
            frame = Frame(fmt, data, gap)
        if len(img.frames) >= ANIM_FRAMES_MAX and not (0 < at <= len(img.frames)):
            return ([] if quiet else ["G" + self._err(kv, "ENOSPC:frames")]), 0, False
        if 0 < at <= len(img.frames):
            img.frames[at - 1] = frame
        else:
            img.frames.append(frame)
        img.touch()
        return ([] if quiet else ["Gi=%d;OK" % ident]), 0, False

    def _rect_frame(self, img, kv, data, x, y, w, h, at, gap):
        """O frame retangular: a tela, o retângulo por cima, ARGB32.

        Sem `c=`/`Y=` a tela é o frame anterior (empilha, P92); com `c=` é o
        frame N (1-based) e com `Y=` a cor RGBA de 32 bits (P117, kitty). Sem
        `X=1` o retângulo mistura por cima; com ele sobrescreve.
        """
        w = w or img.width - x
        h = h or img.height - y
        if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > img.width or y + h > img.height:
            return None
        fmt = int(kv.get("f", "32") or 32)
        if fmt not in (24, 32) or len(data) < w * h * (3, 4)[fmt == 32]:
            return None
        n = int(kv.get("c", "0") or 0)
        if n:
            if not 1 <= n <= len(img.frames):
                return None
            buf = bytearray(img.argb(n))
        elif kv.get("Y") is not None:
            buf = canvas_buf(int(kv.get("Y") or 0), img.width, img.height)
        else:  # base: o frame que este substitui (r=) ou o último
            base = img.frames[at - 1] if 0 < at <= len(img.frames) else img.frames[-1]
            buf = bytearray(img.argb(img.frames.index(base) + 1))
        _over(buf, img.width, img.height, argb32(data, w, h, fmt), w, h, x, y, kv.get("X") == "1")
        return Frame(101, buf, gap)

    def _compose(self, kv, data, quiet):
        """`a=c`: compõe um retângulo no bitmap da imagem, sem criar frame."""
        ident = int(kv.get("i", "0") or 0)
        img = self.images.get(ident)
        if img is None:
            return ([] if quiet else ["G" + self._err(kv, "ENOENT:image")]), 0, False
        x, y = int(kv.get("x", "0") or 0), int(kv.get("y", "0") or 0)
        w, h = int(kv.get("s", "0") or 0), int(kv.get("v", "0") or 0)
        w = w or img.width - x
        h = h or img.height - y
        if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > img.width or y + h > img.height:
            return ([] if quiet else ["G" + self._err(kv, "EINVAL:rect")]), 0, False
        fmt = int(kv.get("f", "32") or 32)
        if fmt not in (24, 32) or len(data) < w * h * (3, 4)[fmt == 32]:
            return ([] if quiet else ["G" + self._err(kv, "EINVAL:data")]), 0, False
        buf = bytearray(img.argb(1))  # frame 1 = o dado da imagem
        _over(buf, img.width, img.height, argb32(data, w, h, fmt), w, h, x, y, kv.get("X") == "1")
        img.frames[0] = Frame(101, buf)
        if img.anim.current == 1:  # parada no frame 1: o novo bitmap é o visível
            img.fmt, img.data = 101, buf
        img.touch()
        return ([] if quiet else ["Gi=%d;OK" % ident]), 0, False

    def _anim(self, kv, quiet):
        """`a=a`: `s=` 1 para / 2 roda / 3 roda em laço, `v=` quantas voltas."""
        ident = int(kv.get("i", "0") or 0)
        img = self.images.get(ident)
        if img is None:
            return ([] if quiet else ["G" + self._err(kv, "ENOENT:image")]), 0, False
        if len(img.frames) < 2:
            return ([] if quiet else ["Gi=%d;OK" % ident]), 0, False
        modo = int(kv.get("s", "3") or 3)
        a = img.anim
        a.mode = modo if modo in (1, 2, 3) else 1
        a.loops = max(0, int(kv.get("v", "1") or 1))
        a.played = 0
        a.due = 0.0  # já vence: o timer do view.py chama anim_tick agora
        if a.mode >= 2:
            a.current = 1
            img.show_frame(1)
        return ([] if quiet else ["Gi=%d;OK" % ident]), 0, False

    def has_animation(self):
        """Alguma imagem rodando? O view.py só arma o timer se sim (P92)."""
        for img in self.images.values():
            if img.anim.mode >= 2 and len(img.frames) > 1:
                return True
        return False

    def anim_tick(self, now):
        """Avança o que venceu: devolve (ids que mudaram, ms até o próximo)."""
        mudou, espera = [], None
        for ident, img in self.images.items():
            a = img.anim
            if a.mode < 2 or len(img.frames) < 2:
                continue
            for _ in range(1000):  # freio: um `z=0` não pode travar o laço
                if now < a.due:
                    break
                if not self._next_frame(img, a):
                    break
                mudou.append(ident)
                a.due = now + img.gap_ms(a.current)
            if a.mode >= 2:
                falta = max(1, int(a.due - now)) if a.due else 1
                espera = falta if espera is None else min(espera, falta)
        return mudou, espera

    def _next_frame(self, img, a):
        """Põe o próximo frame que vale mostrar; False quando a animação acabou."""
        total = len(img.frames)
        seat = a.current
        for _ in range(total + 1):
            seat += 1
            if seat > total:
                a.played += 1
                if a.mode == 3 and (a.loops == 0 or a.played < a.loops):
                    seat = 1
                else:
                    a.mode = 1
                    return False
            if (img.frames[seat - 1].gap or 0) < 0:
                continue  # `z<0`: frame de base, nunca é mostrado
            a.current = seat
            img.show_frame(seat)
            return True
        a.mode = 1
        return False

    @staticmethod
    def _err(kv, msg):
        ident = kv.get("i", "0")
        return f"i={ident};{msg}"

"""`OSC 99` — kitty's identified notification (P136): assemble, then notify.

Wire: `OSC 99 ; metadata ; payload ST`, both semicolons always present, the
metadata colon-separated `key=value`. `p` names what the payload is (`title`,
`body`, or a lifecycle command: `close`, `alive`, `?`), `i` is the id, `d=0`
holds the pieces until a chunk with the same id says `d=1`, and `e=1` says the
payload is Base64. Unknown keys are ignored, by spec. No I/O and no clock: what
an outcome becomes is the caller's decision, and so are the replies.
"""

import base64
import binascii
from typing import NamedTuple, Optional

from . import notify

# Payload ceiling, plain bytes (the spec's DoS answer) and encoded ones, which is
# also the ceiling of the assembled whole.
PLAIN_MAX = 2048
ENCODED_MAX = 4096
# Half-assembled notifications kept at once: an id that never sends its `d=1`
# must not rent memory forever -- the oldest leaves when the map is full.
PENDING_MAX = 16
# What the `p=?` reply declares: the two pieces this terminal draws, and no
# occasion (the spec demands `o=always` then). No actions, no close events, no
# sounds, no urgency, no expiry: absent rather than a lie.
SUPPORT = "p=title,body:o=always"


class Outcome(NamedTuple):
    """One escape in, one of these out. `kind` says which of the rest is set."""

    kind: str
    notif: Optional[notify.Notif] = None
    id: Optional[str] = None


class Assembler:
    """The half-assembled notifications, keyed by id."""

    def __init__(self):
        self.partial = {}

    def pending(self):
        """The ids waiting for a continuation, oldest first."""
        return tuple(self.partial)

    def feed(self, arg):
        """One `OSC 99` argument (`<meta>;<payload>`), one `Outcome`."""
        meta, sep, payload = arg.partition(";")
        if not sep:
            return Outcome("refused")  # no payload section
        ident, done, encoded, kind, saw_p, cmd = _read_meta(meta)
        # the commands ride on the metadata alone (their payload is empty by
        # spec): no caps and no assembly. A close also kills a half-assembled
        # one under the id -- "forget it" means the whole of it.
        if cmd is not None:
            if cmd == "close" and ident is not None:
                self.partial.pop(ident, None)
            return Outcome(cmd, id=ident)
        if not saw_p:
            kind = kind or "title"
        elif kind is None:
            return Outcome("ignored", id=ident)
        cap = ENCODED_MAX if encoded else PLAIN_MAX
        if len(payload) > cap:
            return Outcome("refused", id=ident)  # payload over the cap
        if encoded:
            try:
                raw = base64.b64decode(payload + "=" * (-len(payload) % 4), validate=False)
                text = raw.decode("utf-8")
            except (binascii.Error, ValueError):
                return Outcome("refused", id=ident)  # bad base64 payload
        else:
            text = payload
        # without an id there is nothing to assemble with: the spec forbids
        # updating an unidentified notification, so the piece shows by itself
        if ident is None:
            return Outcome("notify", notif=_single(None, kind, text))
        if ident not in self.partial:
            if len(self.partial) >= PENDING_MAX:
                # dicts keep insertion order: the first key is the oldest
                self.partial.pop(next(iter(self.partial)), None)
            self.partial[ident] = {"title": "", "body": ""}
        entry = self.partial[ident]
        # the whole is capped too: a piece that does not fit is dropped and the
        # assembly keeps what it had
        if len(entry[kind]) + len(text) <= ENCODED_MAX:
            entry[kind] += text
        if not done:
            return Outcome("held", id=ident)
        whole = self.partial.pop(ident)
        return Outcome(
            "notify",
            notif=notify.Notif(
                notify.Source.OSC99,
                id=ident,
                title=whole["title"] or None,
                body=whole["body"] or None,
                shade=notify.Shade.INFO,
            ),
        )


def _single(ident, kind, text):
    """A one-piece notification: the piece is whichever side it is."""
    return notify.Notif(
        notify.Source.OSC99,
        id=ident,
        title=text if kind == "title" else None,
        body=text if kind == "body" else None,
        shade=notify.Shade.INFO,
    )


def _read_meta(meta):
    """The six facts of one metadata section: id, done, encoded, kind, saw_p, cmd."""
    ident = None
    done = True
    encoded = False
    kind = None
    cmd = None
    saw_p = False
    for pair in meta.split(":"):
        key, sep, value = pair.partition("=")
        if not sep:
            continue
        if key == "i":
            ident = value[: notify.FIELD_MAX]
        elif key == "d":
            done = value != "0"
        elif key == "e" and value == "1":
            encoded = True
        elif key == "p":
            saw_p = True
            if value in ("close", "alive", "?"):
                cmd = "query" if value == "?" else value
            elif value in ("title", "body"):
                kind = value
        # `f`, `t`, `n`, `g`, `s`, `a`, `c`, `w`, `o`, `u` and anything unknown:
        # filtering and click-lifecycle keys with no surface here -- ignored
    return ident, done, encoded, kind, saw_p, cmd

"""URLs found in what the child printed (P137): a link nobody declared.

`OSC 8` declares a link, and most programs do not: they print the URL as text.
This module finds those, over the rows the user is looking at and only when
asked (Ctrl held, or a click) -- nothing is stored per cell. The rules are the
Rust's `links.rs`, including the one list of schemes shared with the opener: an
underline that opens nothing is worse than no underline. A URL cut by the right
edge is joined through the row's soft-wrap flag.
"""

from typing import NamedTuple

# The only schemes that are links, and the only ones the opener takes: one list,
# two readers, so a click never fails what the underline offered.
SCHEMES = ("https://", "http://", "file://", "ftp://", "mailto:")
# Ceiling per scan: a grid of 30x200 cells holds a few hundred at most, and the
# cap exists so a pathological line cannot make the scan unbounded.
MAX_LINKS = 512


class Run(NamedTuple):
    """The cells one link covers on one row, in columns (not characters)."""

    row: int
    col: int
    length: int


class Link(NamedTuple):
    """A URL found in the text, and every cell it is written on."""

    uri: str
    runs: list

    def covers(self, row, col):
        """Is that cell part of this link? The click's test, and the underline's."""
        return any(r.row == row and r.col <= col < r.col + r.length for r in self.runs)


def opens(uri):
    """Does the shared scheme list cover it? Schemes are case-insensitive."""
    low = uri.lower()
    return any(low.startswith(s) for s in SCHEMES)


def scan(rows):
    """Every URL in `rows`, a list of `(text, wrapped)` in screen order."""
    out = []
    y = 0
    while y < len(rows) and len(out) < MAX_LINKS:
        line, nxt = _logical_line(rows, y)
        _scan_line(line, out)
        y = nxt
    return out


def _logical_line(rows, start):
    """The characters of one logical line (soft-wrapped rows glued) and the next row."""
    line = []
    y = start
    while True:
        text, wrapped = rows[y]
        # the tail of the row is padding, not text: a URL does not end in the
        # blanks the grid wrote to fill it
        last = len(text.rstrip())
        for x in range(last):
            line.append((text[x], y, x))
        y += 1
        if not wrapped or y >= len(rows):
            return line, y


def _scan_line(line, out):
    """Walks one logical line looking for the schemes, back to back."""
    i = 0
    while i < len(line) and len(out) < MAX_LINKS:
        n = _scheme_at(line, i)
        if n is None:
            i += 1
            continue
        end = i + n
        while end < len(line) and _url_char(line[end][0]):
            end += 1
        end = _trim(line, i, end)
        if _valid(line, i, end):
            out.append(_build(line, i, end))
        # the candidate is consumed whole: a URL never holds another one inside
        i = max(end, i + n)


def _scheme_at(line, i):
    """Length of the scheme starting at `i`, or None. `xhttp://` is not a link."""
    if i > 0 and line[i - 1][0].isalnum():
        return None
    for s in SCHEMES:
        if len(line) - i < len(s):
            continue
        if all(line[i + k][0].lower() == c for k, c in enumerate(s)):
            return len(s)
    return None


def _url_char(c):
    """What a URL may contain: prose quotes and frames end it, brackets do not."""
    return not c.isspace() and not (c < " " or c == "\x7f") and c not in '<>"`|\\^{}'


def _trim(line, start, end):
    """Takes off the punctuation that belongs to the sentence, not to the URL."""
    while end > start:
        c = line[end - 1][0]
        if c in ".,;:!?'\"":
            end -= 1
        elif c in ")]}" and _unbalanced(line, start, end, c):
            end -= 1
        else:
            break
    return end


def _unbalanced(line, start, end, close):
    """Does `line[start:end]` close more often than it opens?"""
    opener = {")": "(", "]": "[", "}": "{"}[close]
    depth = 0
    for ch, _y, _x in line[start:end]:
        if ch == opener:
            depth += 1
        elif ch == close:
            depth -= 1
    return depth < 0


def _valid(line, start, end):
    """Does the candidate carry an address? A scheme alone and a bare label do not."""
    text = "".join(ch for ch, _y, _x in line[start:end])
    scheme = next((s for s in SCHEMES if text[: len(s)].lower() == s), None)
    if scheme is None:
        return False
    rest = text[len(scheme) :]
    if scheme.startswith("mailto:"):
        local, sep, domain = rest.partition("@")
        if not sep:
            return False
        domain = domain.split("?")[0].split("#")[0]
        return bool(local) and bool(domain)
    # authority: up to the path, without the `user:pass@` and the `:port`
    auth = rest.split("/")[0].split("?")[0].split("#")[0]
    if "@" in auth:
        auth = auth.rsplit("@", 1)[1]
    # an IPv6 literal is bracketed, and the colons inside are not a port
    if auth.startswith("["):
        return "]" in auth
    host = auth.split(":")[0]
    if not host or host.startswith("."):
        return False
    # a dotted name, or the one host every machine resolves without a domain:
    # `http://build` is a name only inside somebody's network and is left alone
    return "." in host or host.lower() == "localhost"


def _build(line, start, end):
    """Turns the candidate into a link, merging consecutive cells into runs."""
    uri = "".join(ch for ch, _y, _x in line[start:end])
    runs = []
    for _ch, y, x in line[start:end]:
        if runs and runs[-1].row == y and runs[-1].col + runs[-1].length == x:
            runs[-1] = Run(runs[-1].row, runs[-1].col, runs[-1].length + 1)
        else:
            runs.append(Run(y, x, 1))
    return Link(uri, runs)

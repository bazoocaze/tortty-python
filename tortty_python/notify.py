"""The notifications of one terminal: what the child asked the user to look at.

A notification is a **call to come back**, not a payload: the state lives in the
terminal's text, and this list only answers "what was said". Two consequences
shape everything here:

- it is bounded (`LIST_MAX`) and keyed by `(source, id)`: a program that updates
  one thing in a loop occupies **one** entry, not eight;
- `title` and `body` stay apart, because a desktop notification wants both and
  only the one-line rendering flattens them (`Notif.text`).

The two questions any consumer asks a state live in one table (`BITS`): the
progress bar asks `in_flight`, the notification asks `notifies`. A state is a
row of that table, not a kind -- nothing here looks at where it came from, which
is what lets `OSC 9;4` and a rich status protocol share the same drawing.
"""

from enum import Enum
from typing import NamedTuple, Optional

# Entries kept per terminal. A program that notifies in a loop must not grow
# this: the oldest pays for the newest.
LIST_MAX = 8
# One field of one entry (title or body), after cleaning.
FIELD_MAX = 512


class Source(Enum):
    """Who raised it; the value is how a list names where an entry came from."""

    BELL = "BEL"
    # `OSC 9;4`: the progress form, which only speaks when it reaches a final
    # state -- a 1 Hz repeater says nothing.
    PROGRESS = "OSC 9;4"
    OSC9 = "OSC 9"
    OSC777 = "OSC 777"
    OSC99 = "OSC 99"
    OSC7501 = "OSC 7501"
    # `OSC 133;D`: the shell reporting how the command ended.
    OSC133 = "OSC 133"


class Shade(Enum):
    """A rendering hint, not a meaning: the list may colour the entry with it."""

    INFO = "info"
    WARN = "warn"
    ERR = "err"


class State(Enum):
    """What a program may report it is doing (`clear` is not a state)."""

    IDLE = "idle"
    WORKING = "working"
    DONE = "done"
    BLOCKED = "blocked"
    PAUSED = "paused"
    ERROR = "error"


# The table: `(in_flight, notifies)`. `idle` and `done` are the same row;
# `blocked` and `paused` are the same row -- a pause asks the user exactly like
# a block does, and only the kind tells them apart.
BITS = {
    State.WORKING: (True, False),
    State.BLOCKED: (True, True),
    State.PAUSED: (True, True),
    State.DONE: (False, True),
    State.ERROR: (False, True),
    State.IDLE: (False, True),
}


def in_flight(state):
    """Is the work still going? This is the progress bar's only question."""
    return state is not None and BITS[state][0]


def notifies(state):
    """Does reaching this state call the user? (`done` does: the result is ready.)"""
    return state is not None and BITS[state][1]


def shade(state):
    """The shade a state wears: an error is red, a wait for the user yellow."""
    if state in (State.BLOCKED, State.PAUSED):
        return Shade.WARN
    if state is State.ERROR:
        return Shade.ERR
    return Shade.INFO


class Record(NamedTuple):
    """What a program reports it is doing; the bar is derived from this."""

    state: Optional[State] = None
    pct: Optional[int] = None


class Progress(NamedTuple):
    """The `OSC 9;4` shape the bar speaks: its state (1..4) and the percentage."""

    state: int
    pct: Optional[int] = None


def bar_ink(record):
    """The `OSC 9;4` the bar wears for a record, or `None` when nothing is flying.

    The state decides the shade, never a second stored meaning: work without a
    number is indeterminate (3), a wait for the user is the warning one (4), and
    a state that is not in flight has no bar at all -- a final state is news for
    the list, not a bar frozen at whatever percentage it reached.
    """
    if not in_flight(record.state):
        return None
    if record.state is State.WORKING:
        return Progress(1, record.pct) if record.pct is not None else Progress(3, None)
    return Progress(4, record.pct)


class Notif(NamedTuple):
    """One notification. `id` is identity **inside the source** only."""

    source: Source
    id: Optional[str] = None
    title: Optional[str] = None
    body: Optional[str] = None
    shade: Shade = Shade.INFO

    def text(self):
        """One line, for a surface that has room for one only."""
        if self.title and self.body:
            return self.title + " — " + self.body
        return self.title or self.body or ""

    def label(self):
        """What the entry shows: its text, or where it came from (the BEL)."""
        return self.text() or self.source.value


def toast_text(title, n):
    """The title of a toast, plus how many times those words arrived (`×3`)."""
    return title if n <= 1 else f"{title}  ×{n}"


class List:
    """The notifications of one terminal, newest first."""

    def __init__(self):
        self.entries = []

    def push(self, notif):
        """Pushes one, replacing the entry with the same `(source, id)`.

        Both free fields are cleaned: control characters out, each capped at
        `FIELD_MAX`, and an empty one becomes absent -- an empty string would
        make the flattening add a separator for nothing. `False` = there was
        nothing to keep (a message of control characters only), which the caller
        must not count as an event.
        """
        item = _clean(notif)
        if item is None:
            return False
        if item.id is not None:
            self.entries = [
                e for e in self.entries if not (e.source == item.source and e.id == item.id)
            ]
        elif item.source is Source.BELL:
            # the BEL has no id and always says the same thing (nothing): one
            # entry per tab, the newest bell
            self.entries = [e for e in self.entries if e.source is not Source.BELL]
        del self.entries[LIST_MAX - 1 :]
        self.entries.insert(0, item)
        return True

    def remove(self, source, ident):
        """Retires the entry with this `(source, id)`; says whether there was one."""
        for at, e in enumerate(self.entries):
            if e.source == source and e.id == ident:
                del self.entries[at]
                return True
        return False

    def first(self):
        """Newest first: the first entry is what the tab's mark is about."""
        return self.entries[0] if self.entries else None

    def clear(self):
        self.entries.clear()

    def __len__(self):
        return len(self.entries)


def _clean(notif):
    """A notification from the child, with its free fields cleaned."""
    ident = _field(notif.id)
    title = _field(notif.title)
    body = _field(notif.body)
    # an entry that says nothing at all is still an entry: it is the BEL's whole
    # content
    if title is None and body is None and notif.source is not Source.BELL:
        return None
    return Notif(notif.source, ident, title, body, notif.shade)


def _field(text):
    """One free field: control characters out, cap, empty becomes absent."""
    if text is None:
        return None
    clean = "".join(c for c in text if not _is_control(c))[:FIELD_MAX].strip()
    return clean or None


def _is_control(ch):
    """`Cc` only, as in the Rust (`char::is_control`): zero-width is content."""
    return "\x00" <= ch <= "\x1f" or "\x7f" <= ch <= "\x9f"

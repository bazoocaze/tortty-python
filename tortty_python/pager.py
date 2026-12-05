"""The viewer's pager: `$PAGER` as it is, or our own `less -R` (pure).

Rust parity (`platform::pager`, B81): a pager we did not pick gets a **plain**
dump, because escapes we cannot vouch for break its search; our `less` takes
`-R` (never `-r`) on a dump that keeps the colour of the output. The pair is
one decision, so it lives in one place.
"""

import os

LESS = "less -R"


def command(env=None):
    """(command, keeps_colour): the owner's pager or ours, and what it can read."""
    env = os.environ if env is None else env
    pager = (env.get("PAGER") or "").strip()
    if pager:
        return pager, False
    return LESS, True

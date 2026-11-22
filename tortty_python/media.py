"""The bytes a kitty transmission by file or shared memory names (`t=f`/`t=t`/`t=s`).

Pure stdlib and no display, so `--selftest` can exercise the only place that
opens a path the child chose: the ceiling, the `t=t` rule and the delete.
"""

import os
import tempfile

MEDIA_MAX = 32 << 20  # a real picture is far below; 32 MB keeps a hostile one out


def delete_allowed(path):
    """Only a temp path carrying `tty-graphics-protocol` may go (P115, Rust parity)."""
    real = os.path.realpath(path)
    if "tty-graphics-protocol" not in real:
        return False
    tmp = os.path.realpath(tempfile.gettempdir())
    return real.startswith(tmp) or real.startswith("/tmp") or real.startswith("/dev/shm")


def load(path, delete=False):
    """Read `path` (a `~` expanded, `/dev/shm` included), or None.

    `delete` is the `t=t` contract, under the protocol's rule: only a path
    `delete_allowed` accepts is removed once read — anything else is read but
    kept, since the path comes from the child. A directory is never a picture.
    """
    if not path:
        return None
    p = os.path.expanduser(path)
    try:
        if os.path.isdir(p):
            return None
        with open(p, "rb") as f:
            data = f.read(MEDIA_MAX + 1)
    except (OSError, ValueError):
        return None
    finally:
        if delete and delete_allowed(p):
            try:
                os.unlink(p)
            except OSError:
                pass
    return data if len(data) <= MEDIA_MAX else None

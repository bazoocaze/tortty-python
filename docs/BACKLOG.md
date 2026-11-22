# TorTTY-Python — backlog (pending)

Current and future activities. Id `P<n>`. A completed activity leaves here and
goes to [HISTORY.md](HISTORY.md); what is not an item — a limit accepted by
decision, a tool and its pitfalls — belongs to [LIMITATIONS.md](LIMITATIONS.md)
and [DEBUG.md](DEBUG.md).

P26 — Drawing: `cr.show_glyphs` with precomputed glyphs. **Experiment, not a
commitment.** It is the only path that really attacks the emission cost:
2.43 → 0.76 µs (-69%, ~24% of the drawing). The price is leaving Pango: no font
fallback, no bold attrs and no widget resolution (the app uses 130 dpi).
Measured: 440–958 different bytes out of 56,000 in a cell (~0.8% of the bytes)
and optimal `dy` equal to Pango's. The faithful path (extract the glyphs *from*
Pango and call `show_glyphs`) **does not exist in pygobject**:
`GlyphString.glyphs` blows up "Stack overflow protection" and returns `[]`. If
you try it, the drawing must choose per run (ASCII without `.notdef` → cairo;
otherwise Pango) and the validation is pixel comparison, not fps.

P38 — Alternative runtime: PyPy and Cython on the hot path. **Experiment, not a
commitment.** Request: can the project be measured under PyPy and under Cython?
Not the whole app: `gi` is only imported in `tortty_python/gui.py`, but view and window
go through it, and PyGObject does not run on PyPy (`cpyext` does not cover the C
API it uses) — the window does not come up. What can be measured is the pure hot
path (`palette`, `term`, `graphics`, `kitty_kbd`, `mouse`): feed N MB into `Term`
and compare parse+grid MB/s with CPython, which is the ruler of the
[BENCHMARKS.md](BENCHMARKS.md). Cython is viable on the same subset (none of
those modules imports `gi`), at the price of a build step per Python version in
`install.sh`/pipx and of typing the hot loops — compiling without C types yields
little. It fits in the same measurement: mypyc (requires annotating the code)
and Nuitka. Today `pypy3` and `cython` are not installed.

P39 — Splits: more than one terminal in the same view. **Feature.** Request:
split the view into several terminals. Cost raised for free in the conversation
(2026-11-01, Xvfb, font 13, text scene with 8 colors): per frame there is a
fixed ~0.4 ms plus ~0.5 µs per cell — 61x18 gives 0.99 ms, 31x18 gives 0.68 ms,
16x9 gives 0.49 ms, so drawing N splits in the same widget costs practically the
same as today's full screen, and one widget per split pays the fixed cost once
per split. Memory is what really scales: 90 KB per screen and **~5 MB per
terminal** with `scrollback` 1000 (84 B per cell). There is no thread in the
project: each split is one more pty stream on the same drawing thread (like N
tabs today, but with draw together). What to decide at execution time: one
widget with damage per region vs. widget per split, shared layout cache and font
metrics, blink only on the visible one, and the practical ceiling of splits —
which comes from memory, not from the frame.

P30 — Graphical portability: running on Linux, Windows and macOS. **Open**
(reviewed on 2026-11-01): neither Python nor cairo/Pango are identity — they
were an initial choice. Points at stake, only recorded (they are not
requirements): target OS, target features (splits, attention notice, CLI),
throughput/latency, install form. The study, the blocks in the code and the cost
of each route (conda, Qt, FFI) are in [PORTABILITY.md](PORTABILITY.md); none of
it is decided.

P115 — The `t=t` delete follows the protocol rule. **Activity.** Only a path
inside a known temporary directory carrying `tty-graphics-protocol` is deleted
after reading — anything else is read but kept, since the path comes from the
child. Rust parity (`platform::temp_delete_allowed`: canonical path contains
the mark and starts with the temp dir, `/tmp` or `/dev/shm`).

P116 — Cap of 64 sixel pictures. **Activity.** A sixel has no `d=` and no id,
so a program drawing one per frame would grow the map forever. Rust parity
(`SIXEL_KEEP`): the oldest go, with their placements. Pure layer, one prune in
`sixel()`.

P117 — `X=`, `Y=` and `c=` in frame composition. **Activity.** Rust parity for
`a=f` rectangles: `X=1` overwrites, without it alpha-blends; `Y=` is the 32-bit
RGBA that fills the canvas the data does not reach; `c=` picks the 1-based
frame used as the canvas. Same `X=` blend in `a=c`. Eager full-bitmap frames
stay; only the compose step changes.

P118 — Source crop on placement (`x=`/`y=`/`w=`/`h=`). **Activity.** Rust parity:
the rectangle of the picture to show; the cells follow it when `c=`/`r=` are
absent; a rectangle leaving the image answers `EINVAL:crop outside the image`
instead of being clamped. A `crop` field on `Placement`, sampled in `view.py`
with cairo translate/scale.

P119 — Placement id (`p=`) with `d=p`/`d=P`. **Activity.** Rust parity: the same
`(image, p)` moves that placement instead of adding another one, `d=p` deletes
one placement, `d=P` every placement of an image without deleting the image.
An `id` field on `Placement`.

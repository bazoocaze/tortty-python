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


P128 — `copy_output`: the last command's output on the clipboard. **Activity.**
Rust parity (`B78`, `Ctrl+Shift+Y`): the range the `OSC 133` marks name (last
`C` to the following `D`, or to the last line alive while it runs), extracted
by the selection's road, onto `CLIPBOARD` and `PRIMARY`.

P129 — `view_output`: that same range alone in a viewer tab. **Activity.**
Rust parity (`B79`, `Ctrl+Shift+Alt+O`): the seed of `P128` handed to the
`P127` primitive, `dump_span` giving the range its colour.

P130 — `shell_notify_secs`: a long command notifies. **Activity.** Rust parity
(config key, default 10): the `C`→`D` wait of a command that ran at least this
long notifies with `exit 0 · 32.0 s`; a fast command means the owner was
watching. Needs a clock fed to the `Term` (it knows no time).

P131 — `progress_show`: where the progress shows. **Activity.** Rust parity
(config key: `none`/`title`/`bar`, default `bar`): `none` draws nothing,
`title` puts the percentage on the label (today's behaviour), `bar` paints a
2 px bar at the foot of the tab.

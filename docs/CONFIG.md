# Configuration

One file, kitty format: **one option per line**, `key value`, leading and
trailing space ignored and `#` commenting to the end of the line — except when
the `#` **opens** the value, which is what makes `foreground #e6e6e6` a colour
and not a comment. A repeated key: the last one wins.

```sh
~/.config/tortty-python/tortty-python.conf     # or $XDG_CONFIG_HOME/...
tortty-python -c /tmp/my.conf                  # another file
```

**Precedence is command line > your file > built-in defaults**, and only
`--font-family`, `--font-size` and `--scrollback` are allowed on the command
line; anything else lives in the file. A value out of range there is a usage
error (exit 2), never a silent fallback.

You do not need to create it: **the defaults are built in** in
`tortty_python/data/tortty-python.conf` (shipped inside the package, readable as
any configuration) and your file goes on top of it, key by key — `-c` only
changes the path of *your* file, the base still applies. `FALLBACK` in
`tortty_python/config.py` is the safety net for a broken package and the list of
known keys; a check (`config_options`) keeps the two in sync, so this page,
the file and the code cannot drift apart silently.

`Ctrl+Shift+F2` opens this file (the user one) in `vim`, in a new tab, with the
window still open behind it. Saving applies it to every tab on the spot: font,
padding, cursor, colours, scrollback and chrome. `--version` prints the version;
the other command line options are in `tortty-python -h` and they win over the
file (`--cmd`, `--debug-log`, `--cols`/`--rows`, `--dpi`).

## Keys

| key | default | what it does |
|---|---|---|
| `shell` | empty | program of each new tab; empty = the environment's `$SHELL`, and `/bin/bash` if there is none. A bare name is searched in `PATH`, anything with a `/` must be executable. `--cmd` wins and does **not** change the child's `$SHELL` |
| `font_family` | `Monospace` | font family; monospaced only (the cell is the advance of "M", a proportional font misses the grid). A family that does not exist falls back to Pango's, without error |
| `font_size` | `12` | size in **points** (4..30, float is fine: `12.5`); Pango converts through the DPI, so a HiDPI screen is right on its own |
| `ligatures` | `standard` | `off`, `standard` (`liga`/`calt`: `fi`, `->`, `!=`) or `all` (`standard` + discretionary `dlig`). Only shows up in a font that has them (Fira Code, JetBrains Mono); it does not merge cells — the cell is still one character |
| `letter_spacing` | `0` | extra space between characters in px (0..20): the cell grows with it, the text stays on the grid |
| `cursor_shape` | `block` | `block`, `beam` or `underline`; a `CSI 6 q` from an app wins while it lasts |
| `cursor_blink` | `off` | blinking cursor (530 ms per phase); a key or a paste lights it immediately. `CSI 6 q` can ask for the other |
| `scrollback` | `1000` | history lines above the screen (1..10000). A line costs ~50 B per column, so 10000 at 200 columns is ~100 MB; `0` used to turn the history off in silence, today it is an error |
| `window_padding_width` | `0` | margin in px around the grid (0..200); the mouse click still lands on the right cell |
| `bell` | `none` | BEL: `none`, `visual` (becomes a notification: a flash on the tab in front, a bold yellow mark that waits for the visit elsewhere) or `audible` (a beep, no trace) |
| `shell_notify_secs` | `10` | the `133;D` rule: a command that ran at least this long (its `C` to its `D`) notifies when it ends (`exit 0 · 32.0 s`); a fast command means the owner was watching, so speed alone is never news. `none`/`off`/`0` turn it off, and it needs a shell that emits the marks (`OSC 133`) |
| `progress_show` | `bar` | where the program's progress shows (`OSC 9;4`): `none` (it exists and is not drawn), `title` (the percentage on the tab label, the card and the window title) or `bar` (2 px at the foot of the tab **and** of the workspace card, filled to the percentage — full when the program sends no number). The bar exists only while work is **in flight**: a final state (`error`, `done`) takes it away and becomes a notification, a pause keeps it yellow, indeterminate is cyan, and `9;4;0` takes it away. Progress is a state, not a call: it shows wherever you are, never marks a tab |
| `copy_on_select` | `off` | the mouse selection goes to the clipboard without `Ctrl+Shift+C` |
| `bold_as_bright` | `off` | SGR 1 on the eight low colours (`0`–`7`) draws the bright half (`8`–`15`) — xterm's `boldColors`; off by default, because the palette is the owner's and a theme may give the low half its own meaning |
| `restore_state` | `layout` | what the next run inherits: `none` (one clean tab; nothing of the session is written, the geometry included), `layout` (the workspaces, the tabs in order, the cwd of each shell, the front where it was) or `content` (the layout **and** what each tab had on screen and in the history — a photograph, not the process: the shell starts again in the same directory). `PYTERM_GEOM` disables the restore, and `--cols`/`--rows` pin the grid and skip it |
| `debug_log` | `/tmp/tortty-python.debug.log` | JSONL diagnostic log of the `?2026` x scroll events; `off` turns it off. `--debug-log FILE` wins. Events and usage: `docs/DEBUG.md` |
| `foreground` | `#d6d6d6` | text colour (`#rrggbb` or `#rgb`) |
| `background` | `#000000` | background colour |
| `cursor_color` | `#d6d6d6` | cursor colour |
| `color0` … `color15` | see the file | ANSI palette; the rest of the 256 palette (cube and greys) is computed |

### Chrome (`chrome_`)

The window's interface — sidebar, tabs and cards — has its own tokens, separate
from the terminal palette above (`foreground`/`background`/`colorN` do not touch
it). The code has no loose hex: the tokens live in `tortty_python/style.py` and
the defaults here come from there.

| key | default | what it colours |
|---|---|---|
| `chrome_bg` | `#000000` | tab bar, sidebar, card background |
| `chrome_hover_bg` | `#141414` | card under the mouse |
| `chrome_fg` | `#e0e0e0` | text of the cards and tabs |
| `chrome_info_fg` | `#8a8a8a` | the dim info line (title, cwd) |
| `chrome_accent_bg` | `#1f4d2e` | active tab and active card (green) |
| `chrome_accent_fg` | `#ffffff` | text on top of the accent |
| `chrome_accent_info_fg` | `#cfe3d5` | dim info on top of the accent |
| `chrome_sep` | `#333333` | separator between tabs |

## Values

A boolean accepts `on/yes/true/1` and `off/no/false/0`. A colour is `#RGB` or
`#RRGGBB` and an **empty colour is an error** (there is no "no colour"). An
enum is case-insensitive. A number out of range is an error, not a clamp.

The colour default is the **classic xterm palette** (black background, blue
`#0000ee`). It is not laziness: `mc`, `htop`, `ls --color` and `git diff` were
calibrated on it, and swapping it for a "pretty" theme changes the meaning of
the colours the program picked — `mc` blue becomes something else.

## An error is per line

- **initial load**: what validated holds; the invalid key keeps the default and
  the message carries the line number
  (`line 1: font_size is not a number: abc`). The toast at the bottom of the
  window shows the first error;
- **reload** (editing the file with the app open): **any** error keeps the
  configuration that was already in effect and changes nothing. Half a
  configuration is worse than none.

An unknown key is an error, it is not silently ignored. A **repeated** key is a
warning (`line 4: font_size repeated, this one wins (line 1 ignored)`) — the
last one wins.

## Colours change at run time

A program can query (`OSC 4;N;?`, `OSC 10;?`, `OSC 11;?`) and **change**
(`OSC 4;N;colour`, `OSC 10`, `OSC 11`, `OSC 12`, and the resets
`104`/`110`/`111`/`112`) the colours. The theme belongs to the tab, so two tabs
can show different colours at the same time. Editing the file re-seeds the base
from the configuration; what the program asked for stays on top until the
program itself resets it (or the tab closes).

### `map` and `unmap` — the shortcut table

| key | default | meaning |
|---|---|---|
| `map` | the table below | `map CHORD ACTION [N]`: binds a chord to an action, and re-binds one already in use |
| `unmap` | — | `unmap CHORD`: frees the chord, so the program sees the key again |

These two are the only keys that **accumulate**: every line counts, in file
order (every other key is "the last one wins"). The defaults are `map` lines in
the embedded file itself, written in the same syntax, so a line of yours adds to
them or overrides that one chord; deleting your line goes back to the default.

`CHORD` is `modifier+...+key` with `ctrl`, `shift`, `alt`, `super` and the key
as a GDK name (`page_up`, `f2`, `up`, `Return`) or one character. A digit under
`ctrl`, `alt` or `super` is read from the physical key, so a non-QWERTY layout
reaches the same number. The 25 actions:

`copy`, `paste`, `new_tab`, `close_tab`, `new_workspace`, `close_workspace`,
`rename_workspace` (no default chord, like the Rust),
`prev_prompt`, `next_prompt`, `search`, `copy_mode`, `view_scrollback`,
`copy_output`, `view_output`, `open_config`,
`scroll_page_up`, `scroll_page_down`, `scroll_top`, `scroll_bottom`, `ws_prev`,
`ws_next`, `ws_move_up`, `ws_move_down`, `select_tab N`, `select_workspace N`
(both `N` in 1..10).

The defaults: `Ctrl+Shift+C/V/T/W/N/Q`, `Ctrl+Shift+F` (search),
`Ctrl+Shift+Space` (copy mode), `Ctrl+Shift+O` (scrollback viewer),
`Ctrl+Shift+Y` (copy the last output), `Ctrl+Shift+Alt+O` (output viewer),
`Ctrl+Shift+F2` (config), `Ctrl+Shift+Up/Down`
(prompt walk), `Shift+PgUp/PgDn/Home/End` (scroll),
`Alt+1`..`0` (tab), `Ctrl+Shift+1`..`0` and `Super+1`..`0` (workspace), `Super+N/Q`
and `Super+Up/Down` (workspace walk). Editing the file applies on the next reload,
with no restart.

## Not here (yet)

- **No `include`**: there is only the user file over the embedded defaults.
- **No override for every key**: the command line wins over the file only for
  `--font-family`, `--font-size` and `--scrollback` (`--cols`/`--rows` pin the
  grid instead, and skip session restore). Everything else is the file's.
  `--dpi` is not a key at all: it forces the resolution that turns points into
  pixels (the display's, `Xft.dpi`, is the default).

## When this page is wrong

Three things can go stale, in order of probability: the ranges (they live in
`tortty_python/config.py` as `FONT_MIN`, `SCROLLBACK_MAX`, `PADDING_MAX`,
`LETTER_SPACING_MAX`), the enum values (`CURSOR_SHAPES`, `LIGATURES`, `BELLS`,
`RESTORE_STATES`) and the defaults (the `.conf` above). The check
`config_options` already fails when the file and `FALLBACK` disagree; a key that
exists here and not in `KNOWN` is an error the moment someone types it.

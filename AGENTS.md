# Project notes (agent memory)

## What this repo builds
Two Bangla SSC math books as PDFs, generated from a Python DSL, rendered to HTML/CSS and printed by headless Chromium.

- `content/gmath.py` + `content/g01.py`–`g14.py` → General Mathematics (16 chapters, 186 pages)
- `content/hmath.py` + `content/h01.py`–`h13.py` → Higher Mathematics (13 chapters, 133 pages)

## Build
```
python3 tools/lint.py
python3 tools/build.py gmath SSC_General_Mathematics_Complete_Bangla_Guide.pdf
python3 tools/build.py hmath SSC_Higher_Mathematics_Complete_Bangla_Guide.pdf
```
Chromium must be at `/usr/bin/chromium`. `build/` holds intermediate HTML/PNGs and is gitignored.

## DSL cheatsheet
`P` paragraph, `LI` bullet, `OL` ordered, `H3`/`H4` headings, `DEF`/`EX`/`TIP`/`NOTE`/`WARN` boxes,
`FS` formula line, `S` solution step, `A` answer box, `QB` board-question header, `MCQ`/`OPT`/`COR`/`EXP`,
`TBL`/`CAP`, `FIG`, `PB` page break. Inline: `fr(a,b)` fraction, `pw(x,n)` power, `rt(x)` sqrt, `vec(v)` arrow.

## Figure arg conventions (tools/figadapter.py)
- `triangle`, `rtriangle`, `circle_angle`: one label per `~~` group, passed positionally.
- `plot`: `expr~~xmin~~xmax~~ymin~~ymax`; grid step is adaptive (≤12 lines per axis).
- `vectors`: `dx:dy:label` specs joined by `;;`; `bar`/`hist`: two `;;`-joined series.

## Gotchas
- Keep Bengali + math inside `fr()`/`pw()` compact: stacked fractions at 82% font with 1.1pt margin.
- Avoid stacked fractions in dense bullet lists — use `a ÷ b` text instead.
- Chromium clips overflow, so very long unbreakable formula lines can lose their tail; split them.
- PDF text layer of shaped Bengali extracts garbled (glyph order + ToUnicode); verify visually, not by copy/paste.
- Do not print ASCII digits in prose — `bn()` converts, but text typed directly in sources must already use Bengali numerals.

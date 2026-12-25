# Project notes (agent memory)

## What this repo builds
Two Bangla SSC math books as PDFs, generated from a Python DSL, rendered to HTML/CSS and printed by WeasyPrint.

- `content/gmath.py` + `content/g01.py`–`g14.py` → General Mathematics (17 chapters, 196 pages)
- `content/hmath.py` + `content/h01.py`–`h13.py` → Higher Mathematics (15 chapters, 155 pages)

## Build
```
python3 tools/lint.py
python3 tools/build.py gmath SSC_General_Mathematics_Complete_Bangla_Guide.pdf
python3 tools/build.py hmath SSC_Higher_Mathematics_Complete_Bangla_Guide.pdf
```
`weasyprint` renders the PDF; `build/` holds intermediate HTML/PNGs and is gitignored (created on demand).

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
- Long unbreakable formula lines can overflow the print area; split them across steps.
- PDF text layer of shaped Bengali extracts garbled (glyph order + ToUnicode); verify visually, not by copy/paste.
- Do not print ASCII digits in prose — `bn()` converts, but text typed directly in sources must already use Bengali numerals.

## Bangla typography and numerals (hard rules)

- All numerals in both books are ASCII (0-9): values, powers, ratios, step numbers, page footers, cover badge. Bengali prose stays Bengali, but nothing numeric is written in Bengali digits. Do not reintroduce the old `bnify()` step (removed from `bookkit.py`); it re-Bengalified every DSL line.
- Powers use `<sup>`: content stores `a<sup>m+n</sup>`, never `a^m`. A caret inside a helper call such as `fr('x^(n + 1)','n + 1')` is a bug - use `pw()`.
- WeasyPrint's SVG text renderer cannot shape Bengali clusters (no Bengali font is installed system-wide), so figure text must stay ASCII: vertices `A B C`, sides `a b c`, digits only. Chart category names go into the HTML legend that `figadapter.figure()` injects inside `<figure>`; captions carry the Bengali wording.

## Book contents and design system (current)

- Chapters: সাধারণ গণিত 17 (g01-g17), উচ্চতর গণিত 16 (h01-h16). `gmath.py` scans g01-g18, `hmath.py` scans h01-h18; adding `h17.py` etc. is enough to extend a book.
- Every chapter has six parts rendered in fixed order: topics table, `part2` concepts, `part3` formulas, `part4` NCTB-style examples, `part5` board-style questions, revision cards.
- Question blocks are auto-numbered per chapter (`উদাহরণ 16.3`, `বোর্ড প্রশ্ন 16.5`); MCQs use their own `MCQ 16.2` series so the two never collide. The chip on the right shows source + question number.
- Steps render as a single `.steps` list with circled numbers under a "সমাধান" label; `.ans` prints the answer block.
- `q` block labels come from the `QB` head text: anything containing বোর্ড/সৃজনশীল becomes "বোর্ড প্রশ্ন", everything else "উদাহরণ".
- Revision lists are emitted as two-column cards; the TOC lists chapters only (parts are explained by a legend) so it fits on one page.
- Formulas as stacked fractions use the `fr()` helper inside backticks; inline ASCII division still renders as `a/b` text.

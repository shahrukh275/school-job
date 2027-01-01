# Project notes (agent memory)

## What this repo builds
Two Bangla SSC math books as PDFs, generated from a Python DSL, rendered to HTML/CSS and printed by WeasyPrint.

- `content/gmath.py` assembles General Mathematics (17 NCTB 2027 chapters + 2 appendices, 517 pages)
- `content/hmath.py` assembles Higher Mathematics (14 NCTB 2027 chapters, 290 pages)
- Assembly order, official chapter numbers and titles live in the `ORDER` list in each `*math.py`; do not rely on filenames.
- `content/align.py` renumbers section labels (`অনুশীলনী`, `H3|`, topics, `টপিক:`) when a module moves to another chapter number.
- Split chapters: `g_britto.py` (8), `g_porimiti.py` (16), `g_trig_ratio.py` (9), `g_height.py` (10), `g_geometry.py` (6, drops circle board Qs), `h_algebra.py` (2, drops equation sections).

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

- Chapters follow the printed NCTB 2027 order exactly. General: 1 বাস্তব সংখ্যা … 8 বৃত্ত, 9 ত্রিকোণমিতিক অনুপাত, 10 দূরত্ব ও উচ্চতা … 16 পরিমিতি, 17 পরিসংখ্যান; appendices 18–19 (ratio/unitary, percentage/finance). Higher: 1 সেট ও ফাংশন, 2 বীজগাণিতিক রাশি, 3 জ্যামিতি, 4 জ্যামিতিক অঙ্কন, 5 সমীকরণ, … 14 সম্ভাবনা.
- A module may be shared by no more than one chapter; split modules slice the old combined chapter by `H3` section. `ALIGNED = True` tells `*math.py` not to append `exam_blocks`/`board_mcq` again.
- Every chapter has six parts rendered in fixed order: topics table, `part2` concepts, `part3` formulas, `part4` NCTB-style examples, `part5` board-style questions, revision cards.
- Question blocks are auto-numbered per chapter (`উদাহরণ 16.3`, `বোর্ড প্রশ্ন 16.5`); MCQs use their own `MCQ 16.2` series so the two never collide. The chip on the right shows source + question number.
- Steps render as a single `.steps` list with circled numbers under a "সমাধান" label; `.ans` prints the answer block.
- `q` block labels come from the `QB` head text: anything containing বোর্ড/সৃজনশীল becomes "বোর্ড প্রশ্ন", everything else "উদাহরণ".
- Revision lists are emitted as two-column cards; the TOC lists chapters only (parts are explained by a legend) so it fits on one page.
- Formulas as stacked fractions use the `fr()` helper inside backticks; inline ASCII division still renders as `a/b` text.

## NCTB textbook sources (2026 academic-year revised edition, Oct 2025)

Official PDFs come from Nextcloud shares linked on
`https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612`.
Fetch with `curl -skL "https://drive.egovcloud.gov.bd/index.php/s/<token>/download" -o src/nctb_<token>.pdf`
(`-k` is required; the site's certificate chain fails verification).

| Book | token | pages |
|---|---|---|
| গণিত (নবম-দশম) | HwrCrAtDhb9K484 | 362 |
| গণিত link-2 | xRY6S1rHN20EoMR | 390 |
| উচ্চতর গণিত | iSz6xhjfGbQnu4G | 342 |
| উচ্চতর গণিত link-2 | OlfWblTouy8ntja | 354 |

These are scanned images: `get_text()` returns nothing. Read them by rendering
pages to PNG (`page.get_pixmap(dpi=105)`) and viewing the image. The PDFs have
6 front-matter pages, so printed page = PDF index - 5 (index 7 shows printed 2).
The official portal lists the **2026 academic year** edition; no separate 2027
edition was published as of 26 Dec 2026. Its TOC matches the 17/14 lists below.

### Official general math chapter list (2025, printed pages)

1 বাস্তব সংখ্যা 1-20, 2 সেট ও ফাংশন 21-42, 3 বীজগাণিতিক রাশি 43-74,
4 সূচক ও লগারিদম 75-92, 5 এক চলকবিশিষ্ট সমীকরণ 93-110,
6 রেখা, কোণ ও ত্রিভুজ 111-135, 7 ব্যবহারিক জ্যামিতি 136-151, 8 বৃত্ত 152-173,
9 ত্রিকোণমিতিক অনুপাত 174-196, 10 দূরত্ব ও উচ্চতা 197-204,
11 বীজগাণিতিক অনুপাত ও সমানুপাত 205-223, 12 দুই চলকবিশিষ্ট সরল সহসমীকরণ 224-248,
13 সসীম ধারা 249-265, 14 অনুপাত, সদৃশতা ও প্রতিসমতা 266-284,
15 ক্ষেত্রফল সম্পর্কিত উপপাদ্য ও সম্পাদ্য 285-293, 16 পরিমিতি 294-325,
17 পরিসংখ্যান 326-344; answers 345-354.

Note: there is no অর্থনীতি/আর্থিক গণিত chapter in this edition, and geometry is
split across chapters 6, 7, 8 and 15 - our chapter list must be aligned to this.

### Math helper gotcha

`pp(x, p="2")` in `tools/mh.py` wraps the base in parentheses and adds its own
exponent. Never append another `²`/`³` after the closing backtick: write
`pp('3x − 2','3')` for a cube, not `pp('3x − 2')`³, which renders `(…)²)³`.

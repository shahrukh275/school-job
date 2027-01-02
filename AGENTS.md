# Project notes (agent memory)

## What this repo builds
Two Bangla SSC math books as PDFs, generated from a Python DSL, rendered to HTML/CSS and printed by WeasyPrint.

- `content/gmath.py` assembles General Mathematics (17 NCTB 2027 chapters + 2 appendices, 979 pages)
- `content/hmath.py` assembles Higher Mathematics (14 NCTB 2027 chapters, 373 pages)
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
- `triangle`, `rtriangle`, `circle_angle`, `median`, `cyclic`, `tangent`: one `~~`-separated flat list of positional labels (e.g. `rtriangle|A~~B~~C~~b~~c~~a`). `‖` separates groups only for multi-series figures. Never put `fr()`/HTML in a figure label — SVG cannot shape Bengali or render HTML.
- `plot`: `expr~~xmin~~xmax~~ymin~~ymax`; grid step is adaptive (≤12 lines per axis). `plot2` takes two exprs first; its eval env includes `sin`, `cos`, `tan`, `sqrt`, `abs`, `pi`.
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

- Chapters: সাধারণ গণিত 17 (g01-g17), উচ্চতর গণিত 14 (h01-h14). The ORDER lists in `gmath.py`/`hmath.py` are authoritative; filenames do not always match chapter numbers (e.g. higher chapter 3 is `h05`, chapter 6 is `h03`).
- A module may be shared by no more than one chapter; split modules slice the old combined chapter by `H3` section. `ALIGNED = True` tells `*math.py` not to append `exam_blocks`/`board_mcq` again.
- Every chapter has six parts rendered in fixed order: topics table, `part2` concepts, `part3` formulas, `part4` NCTB-style examples, `part5` board-style questions, revision cards.
- Question blocks are auto-numbered per chapter (`উদাহরণ 16.3`, `অনুশীলনী 3.8`, `বোর্ড প্রশ্ন 16.5`); MCQs use their own `MCQ 16.2` series so the two never collide. The chip on the right shows source + question number. A `QB` head containing `অনুশীলনী` is labelled অনুশীলনী, a board/CQ head is labelled বোর্ড প্রশ্ন, everything else উদাহরণ.
- Board/year chips come only from the question's following `META|` line. Never assign boards or years deterministically; a question whose board/year is not verified stays generic ("বোর্ড প্রশ্ন") with `বছর: একাধিক | বোর্ড: একাধিক বোর্ড`.
- Steps render as a single `.steps` list with circled numbers under a "সমাধান" label; `.ans` prints the answer block.
- `q` block labels come from the `QB` head text: anything containing বোর্ড/সৃজনশীল becomes "বোর্ড প্রশ্ন", everything else "উদাহরণ".
- Revision lists are emitted as two-column cards; the TOC lists chapters only (parts are explained by a legend) so it fits on one page.
- Formulas as stacked fractions use the `fr()` helper inside backticks; inline ASCII division still renders as `a/b` text.

## NCTB textbook sources (2027 academic-year edition, July 2026)

The 2027 page is separate from the 2026 page
(`https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612`):

`https://nctb.gov.bd/pages/static-pages/২০২৭-শিক্ষাবর্ষের-মাধ্যমিক-স্তরের-নবম-দশম-শ্রেণির-পাঠ্যপুস্তক-ylvwt8-6b30da2ea3811bf3614ea8a6`

Its Bangla-version links point to official Nextcloud downloads:

| Book | official download | mirror | pages |
|---|---|---|---|
| গণিত (নবম-দশম) | https://drive.egovcloud.gov.bd/index.php/s/XYZQRXd4jkafPhf/download | https://pdf.nctbbook.com/class9/Math-Class-9-10-BV-2027_nctbbook.com.pdf | 362 |
| উচ্চতর গণিত | https://drive.egovcloud.gov.bd/index.php/s/dtcGu9Xw1ilNAtT/download | https://pdf.nctbbook.com/class9/Higher-Math-Class-9-10-BV-2027_nctbbook.com.pdf | 342 |

Older 2026 scans remain in `src/nctb/` (`HwrCrAtDhb9K484.pdf`,
`iSz6xhjfGbQnu4G.pdf`) and are fetched from Nextcloud with
`curl -skL "https://drive.egovcloud.gov.bd/index.php/s/<token>/download"`.
These are image PDFs: `get_text()` returns nothing. Read them by rendering pages
to PNG (`page.get_pixmap(dpi=105)`) and viewing the image. The 2027 PDFs have
6 front-matter pages, so printed page = PDF index - 5 (index 68 shows printed 63).

### Question banks
Two scanned Udvash SSC 2026 chapter-wise banks are kept in `src/questionbank/` (gitignored):

| Book | pages | md5 |
|---|---:|---|
| সাধারণ গণিত | 277 | 9178eedcc2663eba0735351e0c6efb29 |
| উচ্চতর গণিত | 261 | 3086a3c3bcd948c6f799eab8fba5b077 |

They are image PDFs (`get_text()` empty), so read them by rendering pages. General-bank chapters follow the 2027 order; the higher bank uses the older chapter order, so map board questions to the 2027 chapters by topic before adding them. Do not copy unsourced year/board labels from these banks without reading the printed tag on the page.

### Official general math chapter list (2027, printed pages)

1 বাস্তব সংখ্যার মৌলিক ধারণা 1-20, 2 সেট ও ফাংশন 21-82, 3 বীজগাণিতিক রাশি 43-74,
4 সূচক ও লগারিদমের ধারণা 75-92, 5 এক চলকবিশিষ্ট সমীকরণ 93-110,
6 মৌলিক জ্যামিতি: সরলরেখা, কোণ ও ত্রিভুজ 111-135,
7 ব্যবহারিক জ্যামিতি ও অঙ্কন 136-151, 8 বৃত্ত ও এর বৈশিষ্ট্য 152-173,
9 ত্রিকোণমিতিক অনুপাত ও অভেদ 174-196, 10 উচ্চতা ও দূরত্ব 197-204,
11 বীজগাণিতিক অনুপাত ও সমানুপাত 205-223, 12 দুই চলকবিশিষ্ট সরল সহসমীকরণ 224-288,
13 অনক্রম ও সসীম ধারা 249-265, 14 সাদৃশ্য, অনুপাত ও প্রতিসমতা 266-284,
15 ক্ষেত্রফল সংক্রান্ত উপপাদ্য ও জ্যামিতিক অঙ্কন 285-293,
16 পরিমিতি ও ঘনবস্তুর পরিমাপ 294-325, 17 পরিসংখ্যান 326-344.

### Official higher math chapter list (2027, printed pages)

1 সেট ও ফাংশন 1-37, 2 বীজগাণিতিক রাশি 38-62, 3 পিথাগোরাসের উপপাদ্যের বিস্তৃতি 63-81,
4 জ্যামিতিক অঙ্কন 82-95, 5 সমীকরণ 96-122, 6 অসমতা 123-135, 7 অসীম ধারা 136-145,
8 ত্রিকোণমিতি 146-192, 9 সূচকীয় ও লগারিদমীয় ফাংশন 193-222, 10 দ্বিপদী বিস্তৃতি 223-238,
11 স্থানাঙ্ক জ্যামিতি 239-270, 12 সমতলীয় ভেক্টর 271-286, 13 ঘন জ্যামিতি 287-305,
14 সম্ভাবনা 306-327.

Chapter 3 (printed 63-81) is **Extension of Pythagoras' theorem**: orthogonal
projection, Pythagoras and its converse, similar triangles, triangle centroid /
orthocentre / nine-point circle, Brahmagupta's theorem and Ptolemy's theorem.
The old circle-angle and tangent material is kept only as section 3.7 (extra).

Note: there is no অর্থনীতি/আর্থিক গণিত chapter in this edition, and geometry is
split across chapters 6, 7, 8 and 15 - our chapter list must be aligned to this.

### Math helper gotcha

`pp(x, p="2")` in `tools/mh.py` wraps the base in parentheses and adds its own
exponent. Never append another `²`/`³` after the closing backtick: write
`pp('3x − 2','3')` for a cube, not `pp('3x − 2')`³, which renders `(…)²)³`.

- Higher Math chapter 1 part4 is assembled from `content/h01_full.py` (`PART4`/`PART5`); the `part4` inside `content/h01.py` is overridden, so edit `h01_full.py` for exercise changes.

## Higher Math chapter 2 wiring (2027)

- `content/hmath.py` maps chapter 2 to `h_algebra`, not `h02`. `h_algebra.py` is a thin wrapper that reads concepts/formulas from `h02.CH` and `PART4`/`PART5` from `h02_full.py`. Editing `h02.py` alone will not change the PDF unless the wrapper consumes it.
- NCTB 2027 higher-math chapter 2 is **বীজগাণিতিক রাশি** with one exercise, `অনুশীলনী ২`, containing 8 multi-part questions (pp. 60–61 of the 2027 book). There are no quadratic-equation sections in this chapter; equations live in chapter 5.
- Exercise 2 covers polynomial/factor theorems, symmetric-cyclic identities, simplification, partial fractions, and polynomial analysis. Solutions live in `content/h02_full.py` as `PART4`; the board/MCQ section is `PART5`.

## Board MCQ bank PDFs (2025–2026)

`content/board_2018_2020.py` adds verified 2018 combined and Dhaka 2019-2020 MCQs with explanations; figure-only items are omitted.

`tools/scrape_satt.py` writes `data/board/satt_general.json` (192 questions) and
`satt_higher.json` (189). The scraper flattens MathML to plain text
(`x^(2)`, `sqrt(...)`, fractions as `(a)/(b)`) and keeps board, year, answer and
topic for every row.

The final deliverable is exactly two PDFs; no separate question-bank PDF is built or kept. The PDFs contain no website/source links or question-bank provenance; board and year appear only as a chip on each question.

### Satt CQ import (2025–2026)

`tools/satt_cq_scrape.py` reads the public written (CQ) pages and writes `src/board/satt_cq.json`. Satt leaves many sub-part answer boxes empty; `tools/satt_cq_build.py` imports only CQ sets whose three sub-parts all have a real worked answer, so a question never appears without a solution. Current yield: 152 rows scraped, 35 complete sets imported into `content/board_satt_cq.py` (116 CQ blocks total across both books; 100 general + 15 higher). Re-run the scraper only when the HTML cache in `src/board/satt_cq/html/` is stale; the builder is offline.

The front-matter coverage table is generated from the assembled `part5` strings (count `QB|` for CQ and `META|বোর্ড:` for MCQ). Recompute it after adding board blocks; do not hand-edit the counts.

## Satt Academy board sets (2025–2026)

The board-exam list endpoint returns JSON with an `html` key; per-set `/mcq`
pages return normal HTML. Parse `.question-span`, the option `<label>`s, and the
option whose sibling `<i>` has class `fa-check-circle` for the answer. Each page
currently shows 10 questions (the set header says 30 MCQ / 44 CQ), so read the
remaining pages before claiming full board coverage. Topic chips give the
chapter mapping (e.g. `সেট ও ফাংশন`, `ত্রিকোণমিতিক অনুপাত`).

The 2027 general-math mirror was verified byte-for-byte against the local copy:

```
md5 afc661b29e01bd341e9ed2b700b872ac  Math-Class-9-10-BV-2027_nctbbook.com.pdf
```

## Board question/solution PDFs (2025)

Downloaded from Chancellor Publications' 2025 SSC board-question pages:

```
src/board/ssc_2025_math_solution.pdf         69 pp, all-board Math MCQ + CQ solutions
src/board/ssc_2025_higher_math_solution.pdf  66 pp, all-board Higher Math solutions
```

The text layer is Bijoy-encoded (`MwYZ` = গণিত), so read pages as images
(`page.get_pixmap(dpi=150)`) instead of `get_text()`. The first pages are Dhaka
Board 2025; the printed MCQ answer key sits at the bottom of the first page.
Use these PDFs to verify the exact wording and board/year of any question before
adding it to `content/board_mcq.py` or a chapter's `part5`.

## NCTB 2027 official PDFs and verified TOC

Downloaded 2027 editions (same 362/342 pages as the older `src/nctb/2027_*.pdf` copies, different compression):

```
src/nctb/2027/general_nctbbook.pdf   362 pp
src/nctb/2027/higher_nctbbook.pdf    342 pp
https://pdf.nctbbook.com/class9/Math-Class-9-10-BV-2027_nctbbook.com.pdf
https://pdf.nctbbook.com/class9/Higher-Math-Class-9-10-BV-2027_nctbbook.com.pdf
```

General Math has exactly 17 chapters (verified TOC, printed pages): 1 Real Numbers 1-20, 2 Sets and Functions 21-42, 3 Algebraic Expressions 43-74, 4 Exponents and Logarithms 75-92, 5 Equations in One Variable 93-110, 6 Basic Geometry 111-135, 7 Practical Geometry and Constructions 136-151, 8 Circle and Its Properties 152-173, 9 Trigonometric Ratios and Identities 174-196, 10 Heights and Distances 197-204, 11 Ratio and Proportion in Algebra 205-223, 12 Simultaneous Linear Equations 224-248, 13 Sequences and Finite Series 249-265, 14 Similarity, Ratio and Symmetry 266-284, 15 Area Related Theorems and Constructions 285-293, 16 Mensuration and Solids 294-325, 17 Statistics 326-344; answers 345-354.

Higher Math has exactly 14 chapters: 1 Sets and Functions 1-37, 2 Algebraic Expressions 38-62, 3 Extension of Pythagoras 63-81, 4 Geometric Constructions 82-95, 5 Equations 96-122, 6 Inequalities 123-135, 7 Infinite Series 136-145, 8 Trigonometry 146-192, 9 Exponential and Logarithmic Functions 193-222, 10 Binomial Expansion 223-238, 11 Coordinate Geometry 239-270, 12 Vectors in a Plane 271-286, 13 Solid Geometry 287-305, 14 Probability 306-327; appendix 333-336.

`content/gmath.py` now exposes only the 17 official chapters. `g07.py` and `g09.py` remain on disk as unused sources for the old "extra" arithmetic chapters; do not re-add them to `ORDER` if strict 2027 alignment is required.

### Coverage reality check

- General Math: chapters 1-4, 10, 13 and 17 have complete textbook exercise sets. Chapter 13 has a single exercise (13.2) with 17 questions in `g13_official.py`. Chapter 12 is complete: Exercise 12.1 (10 questions), 12.2 (15) and 12.3 (16) live in `g12_1_official.py`, `g12_2_official.py` and `g12_3_official.py`. Chapter 5 is complete: Exercise 5.1 (24 questions) and 5.2 (26 questions) live in `g05_1_official.py` and `g05_2_official.py`. Chapter 6 is complete: 6.1 (8), 6.2 (4) and 6.3 (16) live in `g_geometry_official.py` and `g_geometry_ex63.py`. Chapter 7 is complete: Exercise 7.1 (14 questions) and 7.2 (13 questions with sub-parts) live in `g11_official.py`. Chapter 8 is complete: 8.1 (12 proofs), 8.2 (5 questions, 7 parts), 8.3 (4 proofs) and 8.4 (4 proofs) live in `g_britto_official.py`. Chapter 9 is complete: Exercise 9.1 (25 questions) and 9.2 (27 questions, including MCQ, proofs, equations and triangle applications) live in `g_trig_official.py`; `g_trig_ratio.py` adds complementary-angle/equation concepts, a formula table and four worked examples. Chapter 12 has only three exercises; the graphical method is taught inside 12.3. QNO can take an exercise-qualified string such as `2.3` to print `12.2.3`. `plot2` takes `expr1~~expr2~~xmin~~xmax~~ymin~~ymax`. Chapter 10 has all 14 official questions in `g_height.py`; chapter 17 has all 4 MCQs plus questions 5-6 in `g14.py`. Chapter 11 is complete: Exercise 11.1 (Q1-20, with Q7/Q8/Q9 multi-part proofs) and 11.2 (Q1-18, including MCQs and Q18 with three parts) live in `g15_official.py`; `g15.py` uses that file as `part4` and keeps `g15_full.PART5` for board questions. Chapter 15 is complete: the single official exercise has 14 questions (Q1-14), including the four Pythagoras applications (Q10-Q13) and the three-part construction Q14, in `g17_official.py`. Chapter 14 is complete: Exercise 14.2 (12 questions with sub-parts) and 14.3 (14 questions, including symmetry drawings) live in `g16_official.py`; `g16.py` uses it as `part4` and keeps `g16_full.PART5` for board questions. Chapter 16 is complete: Exercises 16.1 (5 questions), 16.2 (16 questions, Q16 with four sub-figures), 16.3 (9) and 16.4 (12) live in `g_porimiti_official.py`; `g_porimiti.py` uses it as `part4`. That is 42 question blocks, all with the original question text and an ALT solution.
- `QNO|5` before a `QB|` line overrides the auto chapter.question number, so a question keeps its original textbook number even when MCQs precede it.
- Higher Math: chapters 1-3 have complete exercise sets (1.1-1.2, Exercise 2, 3.1-3.2). Chapter 7 (অসীম ধারা) is complete: Exercise 7 has 11 questions (Q1-11), including the four-frog spiral problem Q11, in `h09_official.py`; `h09.py` wires it as `part4` and keeps `h09_full.PART5`. Chapters 4-6 and 8-14 have official-style blocks but still need question-by-question verification against the 2027 pages.

### Next exercise batches (counted from 2027 pages)

- General Math 12.4 alone has Q1-3, Q8 and Q5-11; the chapter has earlier exercises 12.1-12.3 too, so the chapter is not a one-sitting replacement.
- General Math Exercise 13.2 has Q1-17, with Q17(a)-(c); Exercise 13.1 must also be checked.
- General Math Exercise 7 has Q1-13, most with multiple construction subparts.
- Higher Math Exercise 7 has Q1-11, including Q10(a)-(c) and Q11(a)-(c).
- Higher Math Exercise 4 has Q7-14 after the earlier construction questions, with Q13-Q14 each having three parts.

## Board-question archive reality (2026-12 review)

- `src/questionbank/udvash_ssc2026_general_math.pdf` (277 pp) and
  `udvash_ssc2026_higher_math.pdf` (261 pp) are CamScanner image PDFs; the only
  text layer is the watermark. The 2027 edition (284 pp, 198 MB) is the same.
- Panjeree `Digital Question Bank` (133 pp) is a model-test book, not a
  2015-2026 board archive.
- Satt general-math archive exposes 64 sets: 2018 combined (1), 2019 (9),
  2020 (9), 2022-2026 (9 each). No 2015-2017 or 2021.
- Satt higher-math archive exposes 20 sets: 2024 (2), 2025-2026 (9 each).
  No 2015-2023.
- Each MCQ page declares 25-30 questions but renders only 10-12; page 2 is
  empty. Each CQ page declares 44 questions but renders 6, and answer buttons
  have an empty `data-uid`, so solutions are login-gated.
- Do not claim complete 2015-2026 coverage from these files. A text/Word
  question bank is required before every question can be integrated.
- Official 2027 general math PDF:
  `https://pdf.nctbbook.com/class9/Math-Class-9-10-BV-2027_nctbbook.com.pdf`
  MD5 `afc661b29e01bd341e9ed2b700b872ac`.
- Repository policy: only the two final guide PDFs are tracked; `src/` is
  gitignored and must never add question-bank PDFs to Git.

## Why Satt bulk import was rejected (2026-12)

- Scraped 428 general + 209 higher Satt MCQs (2018-2020, 2022-2026).
- Their MathML flattening corrupts notation: `θ` sometimes becomes `0`,
  `√`/fractions become `sqrt(x)` / `(a)/(b)`, and superscripts become `sin^(2)`.
- Many cards reference a missing figure or stimulus ("চিত্রে", "উদ্দীপক",
  "নিচের তথ্যের আলোকে"), so the question is unusable alone.
- CQ cards expose only 6 of 44 questions and the `Ans` button has an empty
  `data-uid`; answers are login-gated.
- Attempted bulk build (553 MCQs) produced 673/343-page PDFs but failed visual
  review: garbled math and generic explanations. Reverted; do not ship it.
- 2026-12: added 16 general + 12 higher hand-verified 2026 board MCQs
  (`content/board_2026.py`) with board labels and concise solutions.
  General guide 597 pages, higher 302 pages. The bulk 553-MCQ import remains
  rejected; only curated items are shipped.
- 2026-12: added 5 general + 5 higher hand-verified 2025 board MCQs
  (`content/board_2025.py`) for chapters that had no 2026 item. General guide
  598 pages; higher 302 pages. Board/year labels only; no source names.
- 2026-12: added 8 general + 8 higher hand-verified 2024 board MCQs
  (`content/board_2024.py`). General guide 602 pages; higher 302 pages.
- Satt `pdf-questions/<slug>` pages embed the original scanned paper as
  `uploads/upload_question/<id>.0.jpg` / `.1.jpg` (all 30 MCQs with the correct
  option ticked). Public, no login. The `<slug>` may contain a broken year glyph
  (`২০২ব`); replacing it with `২০২৬` works. Satt `/written` CQ pages currently
  report 0 CQ for 2026, and `/pdf-generator/written/board-exam=<id>` redirects
  to login. The automated browser does not share the user's Satt session.
- NCTB 2027 PDFs (scanned, verified Dec 2026): general math 362 pp from
  `https://pdf.nctbbook.com/class9/Math-Class-9-10-BV-2027_nctbbook.com.pdf`;
  higher math 342 pp from Google Drive id `1U_q1wBTUS1ngtfqRr21LB-nQGjxXrrsA`.
  TOC matches `gmath.py` 17 chapters and `hmath.py` 14 chapters; chapter 3 of
  higher math is `পিথাগোরাসের উপপাদ্যের বিস্তৃতি`. Titles/order now mirror the 2027 TOC.

## 2026-12-26 bulk Satt import (supersedes the rejection above)

- `tools/satt_parse.py` caches the 87 general + 42 higher Satt MCQ papers and
  writes `src/board/satt/mcq.json`; `tools/satt_map.py` maps topic tags (with a
  keyword fallback for older papers that have no tags); `tools/satt_build.py`
  emits `content/board_satt_mcq.py`.
- Filters remove cards with a figure, truncated stems, unbalanced parentheses,
  and obvious MathML corruption. The remaining 713 general + 121 higher items
  are integrated in each chapter's part 5. Board/year labels only; no source
  URL or question-bank name is printed.
- Explanations are deliberately short and topic-level ("সঠিক উত্তর …; সূত্র
  প্রয়োগে …"). They are not a substitute for the hand-written solutions in the
  curated `board_2025*`, `board_2026*` modules. Review a chapter visually before
  calling its imported block final.
- 2015-2017 all-board papers are not in Satt's public MCQ archive; only the
  curated Dhaka sets cover those years.

## Board MCQ bank (Prottoy)

`content/board_2024_dhaka.py` holds 26 verified 2024 Dhaka Board general-math
MCQs with full explanations. Four figure-dependent items (4, 6, 19, 23) are
skipped because the source figures are not embedded. Shared stems for the
statistics and mensuration pairs are inlined into each question. The rendered
book keeps only the board and year; no source name or URL is printed.

## Board-question sources (verified 2026)

- Newton SSC supplements (2017-2023 questions, all nine boards):
  `https://newtonpublications.com/ebook/ssc_supplement/common/Mathematics.pdf`
  `https://newtonpublications.com/ebook/ssc_supplement/science/Higher_Mathematics.pdf`
- Chancellor board solutions (2023, 2024, 2025; eight boards each):
  `https://chancellorpb.com/wp-content/uploads/2025/07/03.-Math-Board-Question-Solution.pdf`
  `https://chancellorpb.com/wp-content/uploads/2024/06/05.-Math-2024-Que-Ans-503-588-compressed.pdf`
  `https://chancellorpb.com/wp-content/uploads/2024/06/05.01-Math-2023-Que-Ans.-589-672-compressed.pdf`
  `https://chancellorpb.com/wp-content/uploads/2024/06/15.-Higher-Math-Board-2024-20231785-1900-1.pdf`
- These PDFs use legacy SutonnyMJ Bengali fonts. Use `tools/legacy_pdf.py`; it
  converts only the Bengali font spans and keeps Latin math variables intact.
  Converting a whole page with `to_unicode()` corrupts `x`, `y`, `A`, etc.
- Satt Academy's public panel shows only the first 10 MCQs of each 2026 paper
  (30 for older papers); pagination needs a logged-in user panel.
- 2015-2016 Bengali board papers are not in the Newton/Chancellor files above;
  do not claim full 2015-2026 coverage until those papers are sourced.

## NCTB 2027 official PDFs (verified 2026-12-26)

- General math: `https://pdf.nctbbook.com/class9/Math-Class-9-10-BV-2027_nctbbook.com.pdf` (362 pages)
- Higher math: `https://pdf.nctbbook.com/class9/Higher-Math-Class-9-10-BV-2027_nctbbook.com.pdf` (342 pages)
- Both are scanned; the printed TOC matches the 17/14-chapter `ORDER` lists in `content/gmath.py` and `content/hmath.py`.
- Fully solved board sets currently in the books: Dhaka 2015 (9 CQ + 25 selected MCQ), Dhaka 2016, and Dhaka 2017 (CQ + MCQ). Coverage table lives in `content/front.py`.
- The front-matter coverage table is now count-based (`M40·C9` = MCQ/CQ counts per board-year), generated from `META`/`QB` lines. It deliberately shows `—` for gaps instead of a bare tick.
- All-board paper PDFs are downloadable from teachingbd24 with a browser UA and referer:
  `curl -sL -A 'Mozilla/5.0' -e 'https://teachingbd24.com/' <page> | grep -oE 'https?://[^" ]+\.pdf'`.
  Verified example: 2018 general math all-board (5 scanned pages, CQ 1–11 + MCQ 1–30 with answers) at
  `https://teachingbd247.wordpress.com/wp-content/uploads/2019/11/ssc-all-board-mathematics-board-question-2018.pdf`.
  2015 Dhaka general math is already under `src/board/2015/dhaka.pdf` (9 CQ + 40 MCQ, answer key on page 5).
- Dhaka 2015 MCQ source has 40 items; 25 text-only items were added. The remaining 15 are figure-based (circle/chord, right-triangle ratios) or have unreadable/ambiguous options (Q11, Q12, Q20, Q24-Q30, Q34, Q38) and must be read from the scan before adding.
- All-board 2018 general math CQ: 10 of 11 questions added from `https://teachingbd247.wordpress.com/wp-content/uploads/2019/11/ssc-all-board-mathematics-board-question-2018.pdf` (Q1, Q3-Q11). Q2 (log simplification) is skipped because the printed values do not satisfy the stated identity. Q6 uses the new `circle_chord` figure; Q10 uses the new `freqpoly` figure.

## 2026-12-26 completion pass

- Verified the 2027 chapter order against the printed NCTB TOC: general 17
  chapters, higher 14 chapters (higher ch.3 = পিথাগোরাসের উপপাদ্যের বিস্তৃতি).
- Added 28 hand-checked all-board 2018 general MCQs (`content/board_2018_mcq.py`);
  Q7 and Q18 remain skipped because the scan is ambiguous/figure-dependent.
- Added higher 2025 Dhaka CQ 1 (`content/board_2025_higher_cq.py`) with all three
  parts and alternative methods; higher CQ coverage is no longer zero.
- Added general 2025 Dhaka CQ 1 (`content/board_2025_cq.py`) with three parts and
  an involution short-cut.
- Removed every printed `SRC|…` source note. The books now show only board + year;
  no website, publisher, or PDF name appears in the reader.
- `tools/coverage.py` prints the two front-matter coverage tables from the
  assembled `part5` blocks; `content/front.py` embeds the output.
- `tools/bookkit.py` now runs `supify()` on every tag path, so legacy caret
  exponents (`x^2`, `2^{n+1}`) render as `<sup>` instead of leaking a literal ^.
- Final builds: general 709 pages, higher 305 pages.

## 2026-12-26 later pass (boards + TOC)

- General TOC titles rewritten to the exact printed NCTB 2027 wording
  (`বাস্তব সংখ্যা`, `বৃত্ত`, `দূরত্ব ও উচ্চতা`, `সসীম ধারা`, `পরিমিতি`, …).
- Added Dhaka 2025 general CQ 1–11 (`content/board_2025_dhaka_cq.py`) and 8 MCQs
  (`content/board_2025_dhaka_mcq.py`); corrected সংখ্যা/মধ্যমা/বৃত্ত proofs and
  the median (44.0) calculation during review.
- Added higher Dhaka 2025 CQ 2–8 (`content/board_2025_higher_more.py`) and 9 MCQs
  (`content/board_2025_higher_mcq.py`). Higher block keys use the **new** 2027
  chapter number (`("h", 7)` = অসীম ধারা, `("h", 8)` = ত্রিকোণমিতি,
  `("h", 11)` = স্থানাঙ্ক জ্যামিতি, `("h", 14)` = সম্ভাবনা), not the old module id.
- New figure `rectcircle` (rectangle inscribed in its circumcircle) registered in
  `figures.py`/`figadapter.py`; used by general Q9.
- Front coverage rows updated: general Dhaka 2025 M15·C11; higher Dhaka 2025 M10·C8.
- Final builds: general 731 pages, higher 321 pages, lint errors 0.

## 2026-12-26 final archive + alternative pass

- Downloaded 47 original 2015–2017 general/higher board papers from teachingbd24
  into `src/board/teachingbd/` (4–6 scanned pages each) with `manifest.json`
  (subject, year, board, pages, file). Higher 2017 Sylhet was not published at
  the source, so that cell stays at 7 papers.
- Added `content/front_qbank.py` (question-bank provenance, 47-paper table,
  download paths, where each question type lives). The old front-matter line
  claiming no separate question bank existed is gone.
- Added `content/alt_guide.py`: 17 general + 14 higher chapter summaries of
  alternative methods. They render at the start of part 5, not inside the last
  exercise box (part4 can be a list; concatenating there nests the block inside
  the final `.q` div).
- Expanded `tools/satt_map.H` (`লগারিদম`, `lnx`, `ত্রিভুজের ক্ষেত্রফল`) so the
  2026 higher logs/triangle-area items map instead of being dropped.
- `tools/coverage.py` tables were regenerated into `content/front.py`; higher
  2026 counts changed (কুমিল্লা M12, যশোর M8, দিনাজপুর M9), total 124.
- Final lint 0; builds general 897 pages (11 MB), higher 348 pages (6.3 MB).
  `weasyprint` was installed with pip (it was absent from the runtime).

## Satt topic CQ collection

`tools/satt_topic_cq.py [pages] [per_topic]` reads Satt's chapter-topic CQ
pages, keeps only sets whose every sub-part has a worked answer, and writes
`src/board/satt_topic_cq.json`. `tools/satt_topic_build.py` converts that to
`content/board_satt_topic.py`; `gmath.py`/`hmath.py` append it after the
board-paper CQs. Topic pages expose far more years than the board-paper pages,
but many answers are login-gated, so incomplete sets are skipped.

Legacy Chancellor PDFs use `Sunetra`/`Saroda`/`SutonnyMJ` fonts; `tools/legacy_pdf.py`
converts those spans with `bijoy_unicode` but leaves spans that already contain
Unicode Bengali untouched. Chancellor text is still unreliable for math
variables, so Satt remains the preferred source for question text.

## Board coverage reporting

- `content/coverage_table.py` renders the front-matter board/year matrix from the
  assembled `part5` blocks; `content/board_summary.py` prepends a per-chapter
  year/count note. Both count `MCQ|…META|বোর্ড: … বছর: …` and `QB|<board> <year>|`.
- 2021 had no SSC examination (COVID-19), so the matrix deliberately has no 2021 row.
- Higher Math board coverage starts at 2023 because that is when the current
  curriculum's board papers begin.

## 2027 exercise audit notes

- General Math PDF is now 993 pages after adding the missing 2027 items:
  Exercise 1 Q5 (irrationality proofs for √5, √7, √10) and Q16 (ঙ–জ);
  Exercise 2.2 Q12–Q16 (domain/range/function tests, plotting, collinearity,
  `y = 3x + 5` and `x + y = 2` graphs). Higher Math remains 374 pages.
- 2027 chapter order is already enforced by wrapper modules: `g_geometry`,
  `g_britto`, `g_trig_ratio`, `g_height`, `g_porimiti`; the legacy `g06`, `g08`,
  `g11`, `g15`, `g16`, `g17` modules are renumbered when assembled. Do not assume
  a module name equals its printed chapter number.
- Satt board-paper pages expose only page 1 without login; page 2+ redirects to
  `/login`. The page-1 sets for 2019–2022 are already deduplicated into the
  existing board modules, so re-scraping them adds almost nothing.
- Do not start an `S` step with `⇒`: the renderer treats it as a step marker and
  leaves a large gap before the expression. Write “x = 0 হলে y = 5” or split the
  line. Avoid stacked `fr()` inside dense inline sentences and split long
  formula lines; otherwise the line overflows the right margin.

## Board bank expansion (Mymensingh)

- `content/board_mym_extra.py` now carries Mymensingh MCQs: general 2020/2022/2023/2026, higher 2023–2026, all with `COR`, `EXP`, and `META` (board/year).
- Satt Academy's older board pages are sometimes only reachable through the filter endpoint (`/board-exams/নবম-দশম-শ্রেণি-মাধ্যমিক?year=…&board=ময়মনসিংহ-বোর্ড&subject=…&ques_type=mcq`), not the guessed `/math-ssc-mymensingh-board-<year>/mcq` URL. 2023+ higher pages use Bengali slugs.
- Public Satt data has no 2019 Mymensingh math set (filter returns "No data found"), so that cell in the coverage table stays 0.

## NCTB 2027 verification and last board additions

- Downloaded the 2027 general (`Math-Class-9-10-BV-2027.pdf`, 362 pp) and higher (`Higher-Math-Class-9-10-BV-2027.pdf`, 342 pp) books into `src/nctb2027/` (ignored). Rendered TOCs confirm the current 17/14 chapter lists and order; higher ch.3 is **পিথাগোরাসের উপপাদ্যের বিস্তৃতি** and probability starts at printed page 306.
- `content/board_satt_missing.py` adds 28 previously missing Satt board MCQs (2023–2026, Dhaka/Rajshahi/Cumilla/Jashore/Chattogram/Sylhet/Barishal/Dinajpur/Mymensingh) with worked explanations. Wired as `EXTRA_G2` / `EXTRA_H2` after the Mymensingh append.
- In MCQ/OPT text, write comparisons as `&lt;` when the next character is a letter (e.g. `ac&lt;bc`, `a(x+b)&lt;c`); a raw `<` is parsed as an HTML tag and drops the rest of the option.

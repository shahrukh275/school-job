"""Book engine: converts DSL content modules into a professional A4 Bangla PDF."""
import pathlib
import re

from figadapter import figure
from mh import bn
import mh as _mh
import re as _re

ROOT = pathlib.Path(__file__).resolve().parent.parent

BOARDS = ["ঢাকা", "রাজশাহী", "কুমিল্লা", "যশোর", "চট্টগ্রাম",
          "বরিশাল", "সিলেট", "দিনাজপুর", "ময়মনসিংহ"]
BOARD_YEARS = [2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025]
FONT = ROOT / "fonts"

PART_TITLES = [
    ("অংশ 1", "অধ্যায়ের টপিক ও সাবটপিক"),
    ("অংশ 2", "টপিকভিত্তিক সম্পূর্ণ বেসিক কনসেপ্ট"),
    ("অংশ 3", "প্রয়োজনীয় সূত্র ও সূত্রের ব্যাখ্যা"),
    ("অংশ 4", "এনসিটিবি পাঠ্যবইয়ের উদাহরণ ও অনুশীলনীর সমাধান"),
    ("অংশ 5", "সংশ্লিষ্ট এসএসসি বোর্ড প্রশ্নের বিস্তারিত সমাধান"),
    ("অংশ 6", "অধ্যায়ভিত্তিক সংক্ষিপ্ত রিভিশন"),
]


def css(accent="#123a5e", accent2="#b3541e"):
    f = lambda n: f"file://{FONT}/{n}"
    return f"""
@font-face {{ font-family: BN; src: url("{f('NotoSansBengali-Regular.ttf')}"); font-weight: 400; }}
@font-face {{ font-family: BN; src: url("{f('NotoSansBengali-Bold.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: BNS; src: url("{f('NotoSerifBengali-Regular.ttf')}"); font-weight: 400; }}
@font-face {{ font-family: BNS; src: url("{f('NotoSerifBengali-Bold.ttf')}"); font-weight: 700; }}

@page {{
  size: A4;
  margin: 24mm 17mm 20mm 17mm;
  @top-left {{ content: string(chapter); font-family: BN; font-size: 7.8pt; color: #7a8b9c;
              letter-spacing: 0.3pt; vertical-align: bottom; padding-bottom: 2.6mm; }}
  @top-right {{ content: string(bookname); font-family: BN; font-size: 7.8pt; color: #a9b6c4;
               vertical-align: bottom; padding-bottom: 2.6mm; }}
  @bottom-center {{ content: counter(page); font-family: BNS; font-size: 10pt; font-weight: 700;
                   color: {accent}; vertical-align: top; padding-top: 3.2mm; }}
  @bottom-left {{ content: string(section); font-family: BN; font-size: 6.8pt; color: #a9b6c4;
                 vertical-align: top; padding-top: 3.6mm; }}
  @bottom-right {{ content: "SSC 2027"; font-family: BN; font-size: 6.8pt; color: #a9b6c4;
                  vertical-align: top; padding-top: 3.6mm; }}
}}

@page cover {{ margin: 0; background: linear-gradient(160deg, #0e2a44 0%, #123a5e 45%, #2a5d8c 100%);
  @top-left {{ content: none }} @top-right {{ content: none }}
  @bottom-center {{ content: none }} @bottom-left {{ content: none }} @bottom-right {{ content: none }} }}
@page plain {{ @top-left {{ content: none }} @top-right {{ content: none }} }}

html {{ font-family: BN, "DejaVu Sans", sans-serif; font-size: 10.4pt; color: #17232f;
        font-variant-numeric: lining-nums tabular-nums; }}
body {{ margin: 0; line-height: 1.78; }}
p {{ margin: 0 0 4.6pt 0; text-align: justify; text-align-last: left; orphans: 2; widows: 2; }}
b, strong {{ font-weight: 700; color: #0b2136; }}
sup, sub {{ font-size: 63%; line-height: 0; letter-spacing: 0.02em; }}
sub {{ vertical-align: -0.24em; }}
sup {{ vertical-align: 0.62em; font-feature-settings: "sups"; }}
i, em {{ font-style: normal; color: #2c5a86; }}

/* ---------------- cover ---------------- */
.cover {{ page: cover; height: 297mm; padding: 0; position: relative; color: #fff; }}
.cover .band {{ position: absolute; top: 0; left: 0; right: 0; height: 9mm; background: {accent2}; }}
.cover .wrap {{ padding: 44mm 22mm 0 22mm; }}
.cover .kicker {{ font-size: 9.5pt; letter-spacing: 2pt; color: #ffd9b8; text-transform: uppercase; }}
.cover h1.title {{ font-family: BNS; font-size: 42pt; line-height: 1.22; margin: 7mm 0 0 0;
                  color: #fff; bookmark-level: none; }}
.cover .sub {{ font-size: 12.5pt; color: #cfdfef; margin-top: 4mm; line-height: 1.62; }}
.cover .rule {{ width: 44mm; height: 1.2mm; background: {accent2}; margin: 10mm 0; }}
.cover .features {{ font-size: 10.2pt; color: #e4eef8; line-height: 1.9; }}
.cover .feat-row {{ border-bottom: 0.3pt solid rgba(255,255,255,0.22); padding: 2.1mm 0; }}
.cover .badge {{ display: inline-block; border: 0.6pt solid #ffd9b8; color: #ffd9b8;
                padding: 1.2mm 3.2mm; border-radius: 8mm; font-size: 8.8pt; margin-top: 9mm;
                letter-spacing: 0.4pt; }}
.cover .foot {{ position: absolute; bottom: 16mm; left: 22mm; right: 22mm; font-size: 9pt;
               color: #a9c2d8; border-top: 0.3pt solid rgba(255,255,255,0.28); padding-top: 4mm;
               letter-spacing: 0.3pt; }}
.cover .deco {{ position: absolute; right: -20mm; top: 118mm; opacity: 0.10; }}

/* ---------------- headings ---------------- */
h1, h2, h3, h4 {{ font-family: BNS; color: {accent}; margin: 0; }}

.chapter {{ break-before: page; }}
.ch-open {{ position: relative; background: linear-gradient(120deg, #123a5e 0%, #1d4d78 100%);
           color: #fff; padding: 8mm 8mm 7mm 8mm; border-radius: 2mm; margin-bottom: 6mm;
           display: flex; align-items: center; gap: 7mm; overflow: hidden; }}
.ch-num {{ flex: 0 0 24mm; text-align: center; font-size: 7.6pt; letter-spacing: 1.4pt;
          color: #ffd9b8; line-height: 1.3; text-transform: uppercase; }}
.ch-num span {{ font-family: BNS; font-size: 34pt; font-weight: 700; color: #fff; display: block;
               line-height: 1.05; letter-spacing: 0; }}
.ch-tt h1 {{ font-size: 24pt; bookmark-level: 1; string-set: chapter content(); line-height: 1.28;
            color: #fff; }}
.ch-en {{ font-size: 9pt; color: #a9c6e0; letter-spacing: 1pt; margin-top: 2mm;
         text-transform: uppercase; }}
.ch-rule {{ width: 100%; height: 1mm; background: {accent2}; margin: 0 0 6mm 0; border-radius: 1mm; }}
.lead {{ font-size: 10.8pt; color: #2f4459; border-left: 1.1mm solid #d9c3a6; padding: 0 0 0 4mm;
        margin-bottom: 5mm; text-align: justify; }}
.ch-meta {{ margin: -2mm 0 5mm 0; font-size: 8.6pt; color: #6d7f93; letter-spacing: 0.3pt; }}

h2.part {{ display: flex; align-items: center; gap: 3mm; font-size: 13.5pt; margin: 8mm 0 4mm 0;
          padding: 2.4mm 4mm; background: #eef2f7; border-left: 1.6mm solid {accent};
          border-radius: 0 1.6mm 1.6mm 0; bookmark-level: 2; string-set: section content();
          break-after: avoid; }}
h2.part .pnum {{ background: {accent}; color: #fff; font-size: 9pt; padding: 1mm 3mm;
                border-radius: 1.4mm; margin: 0; font-family: BN; letter-spacing: 0.4pt;
                flex: 0 0 auto; }}
h2.sec {{ font-size: 12pt; margin: 7mm 0 3mm 0; color: #10304e; bookmark-level: 3;
         padding: 0 0 1.4mm 0; border-bottom: 0.5pt solid #cdd9e6; break-after: avoid; }}
h3.sub {{ font-family: BNS; font-size: 10.5pt; font-weight: 700; color: #24507a;
          margin: 5mm 0 2mm 0; break-after: avoid; border-left: 1mm solid #cbb693;
          padding-left: 3mm; letter-spacing: 0.2pt; }}

/* ---------------- text elements ---------------- */
ul.li {{ margin: 2pt 0 5pt 0; padding-left: 5.5mm; }}
ul.li li {{ margin-bottom: 3.2pt; text-align: justify; }}
ol.li {{ margin: 2pt 0 5pt 0; padding-left: 6mm; }}
ol.li li {{ margin-bottom: 2.4pt; }}

.box {{ padding: 3.2mm 4mm; margin: 4.5mm 0; border-radius: 1.6mm; break-inside: avoid; }}
.box .bt {{ font-weight: 700; font-size: 8.6pt; margin-bottom: 2mm; display: block;
           letter-spacing: 0.8pt; text-transform: uppercase; }}
.box p:last-child {{ margin-bottom: 0; }}

.def {{ background: #f2f7fc; border-left: 1.6mm solid {accent}; }}
.def .bt {{ color: {accent}; }}
.fbox {{ background: #fdf7ee; border: 0.4pt solid #ecd6b6; border-left: 1.6mm solid {accent2};
         break-inside: auto; padding: 4mm 4mm 2mm 4mm; }}
.fbox .bt {{ color: #8a4a12; }}
.fx {{ display: flex; gap: 5pt; margin: 0; padding: 2.1mm 1mm; break-inside: avoid;
      border-bottom: 0.3pt dotted #e2cbb0; }}
.fx:last-child {{ border-bottom: none; }}
.fx .fn {{ flex: 0 0 12mm; color: {accent2}; font-size: 8.6pt; font-weight: 700;
          letter-spacing: 0.3pt; }}
.fx .fe {{ flex: 1; text-align: center; font-size: 11.2pt; }}
.ex {{ background: #f1f8f3; border-left: 1.6mm solid #2c6b4a; }}
.ex .bt {{ color: #1d5238; }}
.ex-l {{ position: relative; padding-left: 4.4mm; margin: 0 0 1mm 0; }}
.ex-l::before {{ content: "›"; position: absolute; left: 0; color: #2c6b4a; font-weight: 700; }}
.tip {{ background: #fdf9e9; border: 0.4pt dashed #d9bd60; font-size: 9.4pt; }}
.tip .bt {{ color: #856a12; }}
.warn {{ background: #fdf1ee; border-left: 1.6mm solid #b3452e; }}
.warn .bt {{ color: #8f2f1c; }}
.alt {{ background: #f4f5f7; border-left: 1.6mm solid #6b7a90; }}
.alt .bt {{ color: #4b5a6d; }}

/* ---------------- questions ---------------- */
.q {{ margin: 5mm 0 6mm 0; padding: 0 0 0 4mm; border-left: 0.8pt solid #d3dee9;
     break-inside: auto; }}
.q-head {{ display: block; margin-bottom: 2mm;
          border-bottom: 0.4pt solid #e3ebf3; padding-bottom: 1.4mm; break-after: avoid;
          break-inside: auto; }}
.q-head .q-lab {{ margin-right: 2.2mm; }}
.q-lab {{ font-family: BNS; font-size: 8.4pt; letter-spacing: 0.9pt; color: #8d9cab;
         text-transform: uppercase; }}
.q-no {{ font-family: BNS; font-weight: 700; font-size: 13pt; color: {accent2}; }}
.q-tag {{ margin-left: auto; font-size: 7.6pt; color: #5d7c99; background: #eef4fa;
         border: 0.3pt solid #d3e2f0; border-radius: 6mm; padding: 0.7mm 2.6mm; }}
.q-body {{ font-weight: 700; color: #0b2136; font-size: 10.6pt; margin-bottom: 1mm; }}
.q-body p {{ font-weight: 400; }}
.q-body .stem {{ font-weight: 700; }}
.meta {{ margin: 1.8mm 0 2mm 0; }}
.chip {{ display: inline-block; font-size: 7.4pt; padding: 0.6mm 2.2mm; margin: 0 1.4mm 1mm 0;
         border-radius: 6mm; background: #f2f6fb; color: #3a6a94; border: 0.3pt solid #d6e3f0; }}
.chip.b {{ background: #f7f0fb; color: #6a3d8f; border-color: #e2d2ee; }}
.chip.c {{ background: #fdf4e8; color: #8a4a12; border-color: #eedabc; }}
.chip.d {{ background: #eff8f2; color: #1d5238; border-color: #cbe5d5; }}
.box.warn {{ background: #fdf3f2; border: 0.4pt solid #f0cfca; border-left: 1.6mm solid #c0392b; }}
.box.warn .bt {{ color: #a3311f; }}
.snote {{ float: right; width: 40mm; margin: 0.6mm 0 2mm 4mm; font-size: 7.5pt; line-height: 1.5;
          background: #fffcf2; border: 0.4pt solid #eddfbe; border-left: 1mm solid #c9a227;
          border-radius: 1mm; padding: 2mm 2.4mm; color: #5a4a26; }}
.snote .sn-l {{ display: block; font-family: BNS; font-weight: 700; font-size: 7pt; letter-spacing: 0.4pt;
               color: #9a7b1e; margin-bottom: 1mm; }}
.step.cont {{ padding-left: 7.4mm; text-indent: -1.6mm; }}
.step.cont .sn {{ visibility: hidden; }}
.method {{ margin: 2mm 0 0 0; padding: 0 0 0 0; }}
.method .m-h {{ font-family: BNS; font-weight: 700; font-size: 9.6pt; color: {accent};
               background: #eef3f8; border-left: 1mm solid {accent2}; padding: 1.4mm 3mm;
               border-radius: 0.8mm; margin: 3mm 0 2mm 0; }}
.method .ans {{ margin-bottom: 2mm; }}
.bchip {{ display: inline-block; font-size: 7.2pt; font-weight: 700; letter-spacing: 0.01em;
         padding: 0.5mm 1.8mm; margin-left: 1.4mm; border-radius: 3mm; background: #123a5e;
         color: #ffffff; }}
.ychip {{ display: inline-block; font-size: 7.2pt; font-weight: 700; padding: 0.5mm 1.6mm;
         margin-left: 0.9mm; border-radius: 3mm; background: #fdf4e8; color: {accent2};
         border: 0.4pt solid #eedabc; }}
.mchip {{ display: inline-block; font-size: 6.8pt; padding: 0.4mm 1.4mm; margin-left: 0.9mm;
         border-radius: 2.4mm; background: #f0f3f7; color: #6b7f92; border: 0.3pt solid #dde5ee; }}
.srcx {{ color: #6b7f92; font-size: 7.2pt; }}
.srcline {{ display: inline-flex; align-items: center; flex-wrap: wrap; justify-content: flex-end; }}
.bstrip {{ background: #f6f9fc; border: 0.4pt solid #dfe8f2; border-left: 1.2mm solid {accent};
           border-radius: 1.4mm; padding: 3mm 3.6mm; margin: 3mm 0 5mm 0; break-inside: avoid; }}
.bs-t {{ font-family: BNS; font-weight: 700; font-size: 9.4pt; color: {accent}; margin-bottom: 1.8mm; }}
.bs-c {{ line-height: 2.1; }}
.bs-n {{ font-size: 8pt; color: #63798c; margin-top: 1.6mm; line-height: 1.6; }}
.lbl {{ font-weight: 700; color: {accent}; font-size: 9.4pt; letter-spacing: 0.3pt; }}
.sol-h {{ display: flex; align-items: center; gap: 3mm; margin: 3mm 0 2mm 0; break-after: avoid; page-break-after: avoid; }}
.sol-h span {{ font-family: BNS; font-size: 10pt; font-weight: 700; color: #1d5238;
              letter-spacing: 0.6pt; }}
.sol-h::after {{ content: ""; flex: 1; border-top: 0.4pt solid #cfe3d7; }}
.steps {{ margin: 1.8mm 0 2mm 0; position: relative; }}
.step {{ display: block; margin: 0 0 1.7mm 0; padding: 0; }}
.sn {{ display: none; }}
.sx {{ display: block; text-align: left; }}
.sx .cl {{ display: block; padding-left: 1mm; }}
.sx .cl.ar {{ padding-left: 5.5mm; text-indent: -4.5mm; }}
.sx .cl.ar::before {{ content: "⇒"; color: {accent2}; font-weight: 700; padding-right: 2.2mm;
                     display: inline-block; width: 4.5mm; }}
.ans {{ background: #edf7f0; border: 0.4pt solid #b6dbc4; border-left: 1.6mm solid #2c6b4a;
        padding: 2.4mm 3.4mm; margin: 2.4mm 0 1mm 0; break-inside: avoid; border-radius: 1.4mm; }}
.ans .bt {{ color: #1d5238; font-size: 8.4pt; letter-spacing: 0.8pt; text-transform: uppercase; }}
.ans p {{ margin: 0.8mm 0 0 0; font-weight: 700; color: #143b28; }}
.subq {{ font-weight: 700; margin: 3.4mm 0 1.6mm 0; color: #10304e; break-after: avoid;
        font-size: 10.2pt; }}

/* ---------------- mcq ---------------- */
.mcq {{ border: 0.4pt solid #dbe5ef; border-radius: 1.8mm; padding: 3mm 3.6mm; margin: 4mm 0;
        break-inside: avoid; background: #fbfcfe; }}
.mcq .stem {{ font-weight: 700; margin-bottom: 2mm; font-size: 10.2pt; }}
.mcq .stem .qn {{ color: {accent2}; font-family: BNS; margin-right: 2mm; }}
.opts {{ display: flex; flex-wrap: wrap; margin: 0 -1.5mm 1mm -1.5mm; }}
.opt {{ flex: 0 0 46%; margin: 0 1.5mm 1.4mm 1.5mm; display: flex; align-items: baseline;
       gap: 2mm; font-size: 9.8pt; }}
.opt .ol {{ flex: 0 0 4.6mm; height: 4.6mm; border: 0.4pt solid #cbd8e6; border-radius: 50%;
           font-size: 7.4pt; text-align: center; line-height: 3.9mm; color: #5d7c99; }}
.opt.ok .ol {{ background: #2c6b4a; border-color: #2c6b4a; color: #fff; }}
.opt.ok {{ font-weight: 700; color: #14532d; }}
.mcq .sol {{ font-size: 9.4pt; color: #2b3f57; margin-top: 1.6mm; padding-top: 1.8mm;
            border-top: 0.4pt dashed #d7e2ec; }}
.cor {{ color: #1d5238; font-weight: 700; background: #e6f4ea; padding: 0.5mm 2.4mm;
       border-radius: 6mm; border: 0.3pt solid #b6dbc4; }}

/* ---------------- tables ---------------- */
table.tb {{ width: 100%; border-collapse: collapse; margin: 3.5mm 0; font-size: 9.3pt;
            break-inside: auto; }}
table.tb th {{ background: {accent}; color: #fff; font-weight: 700; padding: 1.8mm 2mm;
               text-align: center; font-size: 8.6pt; letter-spacing: 0.4pt; }}
table.tb td {{ border-bottom: 0.3pt solid #d5e0ea; padding: 1.5mm 2mm; vertical-align: top; }}
table.tb td:first-child {{ font-family: "DejaVu Serif", "DejaVu Sans", BN, serif; }}
table.tb tbody tr:nth-child(even) td {{ background: #f5f8fc; }}
.cap {{ font-size: 8.6pt; color: #5d6d80; text-align: center; margin: 1mm 0 4.5mm 0; }}

/* ---------------- figures ---------------- */
figure.fig {{ margin: 4mm 0 5mm 0; text-align: center; break-inside: avoid;
             background: #fbfcfe; border: 0.3pt solid #e2eaf2; border-radius: 1.6mm;
             padding: 3mm 2mm 1mm 2mm; }}
figure.fig figcaption {{ font-size: 8.4pt; color: #5a6b7e; margin-top: 1.4mm; }}
figure.fig svg {{ max-width: 84mm; height: auto; }}

/* ---------------- math ---------------- */
.frac {{ display: inline-block; vertical-align: middle; text-align: center;
         font-size: 80%; line-height: 1.05; margin: 1.1pt 1.6pt; }}
.fs {{ display: inline-block; width: 0; height: 2.05em; }}
.frac .n {{ display: block; border-bottom: 0.6pt solid #22303f; padding: 0 3pt; }}
.frac .d {{ display: block; padding: 0 3pt; }}
.rt {{ white-space: nowrap; }}
.ov {{ text-decoration: overline; }}
.rtx {{ border-top: 0.6pt solid #22303f; padding: 0 1pt; }}
.vec {{ text-decoration: overline; }}

/* ---------------- revision ---------------- */
.rev {{ columns: 2; column-gap: 6mm; margin-top: 2mm; }}
.rev-card {{ break-inside: avoid; background: #f8fafc; border: 0.3pt solid #e0e8f1;
            border-radius: 1.6mm; padding: 2.6mm 3.4mm; margin: 0 0 3.4mm 0; }}
.rev-card h4 {{ font-family: BNS; font-size: 9.4pt; color: {accent}; letter-spacing: 0.5pt;
               margin-bottom: 1.4mm; text-transform: uppercase; }}
.rev-card ul {{ margin: 0; padding-left: 4.4mm; }}
.rev-card li {{ font-size: 9.2pt; margin-bottom: 1.6mm; }}

/* ---------------- misc ---------------- */
.toc {{ break-before: page; }}
.toc h1 {{ font-size: 21pt; border-bottom: 1.2mm solid {accent2}; padding-bottom: 2.4mm;
          margin-bottom: 6mm; bookmark-level: none; string-set: chapter "বিষয়সূচি"; }}
.toc a {{ text-decoration: none; color: inherit; }}
.toc .row {{ display: table; width: 100%; margin: 1.1mm 0; }}
.toc .tt {{ display: table-cell; white-space: nowrap; width: 1%; padding-right: 2mm;
           vertical-align: bottom; }}
.toc .dots {{ display: table-cell; border-bottom: 0.5pt dotted #b6c4d3; vertical-align: bottom;
             padding: 0 1mm 0.8mm 1mm; }}
.toc .pg {{ display: table-cell; white-space: nowrap; width: 1%; text-align: right;
           padding-left: 2mm; color: {accent2}; font-size: 9.2pt; vertical-align: bottom;
           font-weight: 700; }}
.toc .pg::after {{ content: target-counter(attr(data-t), page); }}
.toc .l1 {{ font-weight: 700; font-size: 10.8pt; color: {accent}; margin-top: 4mm; }}
.toc .l1 .num {{ display: inline-block; min-width: 7mm; height: 6.4mm; background: {accent};
                color: #fff; border-radius: 1.2mm; text-align: center; line-height: 6.4mm;
                font-family: BNS; font-size: 9pt; margin-right: 2.4mm; }}
.toc-legend {{ font-size: 8.8pt; color: #5d7f99; background: #f4f7fb; border: 0.3pt solid #dfe8f2;
              border-radius: 1.4mm; padding: 2.6mm 3.4mm; margin: 0 0 6mm 0; line-height: 1.75; }}
.toc-legend b {{ color: {accent2}; }}
.toc .l2 {{ font-size: 9.2pt; color: #4a5e73; margin-left: 9.6mm; padding-left: 2mm;
           border-left: 0.6pt solid #e2e9f1; }}

.front {{ break-before: page; }}
.front h1 {{ font-size: 17pt; margin-bottom: 4mm; bookmark-level: 1; string-set: chapter content(); }}
.front h2 {{ font-family: BN; font-size: 11pt; font-weight: 700; color: #24507a; margin: 5mm 0 2mm 0; }}
.small {{ font-size: 8.8pt; color: #5d7f99; }}
.src {{ font-size: 8.2pt; color: #6d7f93; background: #f3f6f9; padding: 1mm 2.4mm;
        border-radius: 1mm; margin: 1mm 0 2mm 0; }}
.keep {{ break-inside: avoid; }}
hr.sep {{ border: none; border-top: 0.4pt solid #dde6ef; margin: 6mm 0; }}
"""


CHAIN_STOP = ("✓", "এবং", "কেননা", "।", "অথবা", "বা ", "∴", ";", "⇒", "→", "কারণ",
              ",", "তাহলে", "সুতরাং", "অর্থাৎ", "হলে", "পাই", ":")


def _split_top(expr):
    out, buf, inside = [], "", False
    for ch in expr:
        if ch == "`":
            inside = not inside
        if ch == "=" and not inside:
            out.append(buf)
            buf = ""
        else:
            buf += ch
    out.append(buf)
    return [x.strip() for x in out]


def chain(expr):
    """Split A = B = C into one equation per line, NCTB style, so no step is skipped."""
    if expr.count("=") < 2 or any(t in expr for t in CHAIN_STOP):
        return [expr]
    parts = _split_top(expr)
    if any(not x for x in parts):
        return [expr]
    return [parts[0] + " = " + parts[1]] + ["= " + x for x in parts[2:]]


def interp(s, ns):
    """Evaluate `expr` spans innermost first, so helper calls may nest."""
    if "`" not in s:
        return s
    while True:
        ticks = [i for i, ch in enumerate(s) if ch == "`"]
        if len(ticks) < 2:
            return s
        spans = sorted(
            ((ticks[a + 1] - ticks[a], ticks[a], ticks[a + 1])
             for a in range(len(ticks) - 1)),
            key=lambda t: t[0],
        )
        done = False
        for _, j, k in spans:
            expr = s[j + 1:k]
            if not _re.match(r"^[A-Za-z_]\w*\(", expr.strip()):
                continue
            try:
                val = str(eval(expr, {"__builtins__": {}}, ns)).replace("-", "−")
            except Exception:
                continue
            s = s[:j] + val + s[k + 1:]
            done = True
            break
        if not done:
            return s


class Book:
    def __init__(self, meta, ns=None):
        self.meta = meta
        self.ns = ns if ns is not None else {k: getattr(_mh, k) for k in dir(_mh) if not k.startswith("_")}
        self.body = []
        self.toc = []
        self.chapters = meta["chapters"]

    # ------------------------------------------------------------ helpers
    def _r(self, html):
        self.body.append(html)

    def part(self, cid, idx, title):
        num, label = PART_TITLES[idx]
        pid = f"{cid}-p{idx+1}"
        self.toc.append((1, f"{num} — {label}", pid))
        self._r(f'<h2 class="part" id="{pid}"><span class="pnum">{num}</span> {label}</h2>')

    # ------------------------------------------------------------ DSL
    def render_dsl(self, dsl, cid, part_idx=0):
        lines = [l for l in dsl.strip("\n").split("\n")]
        step = 0
        method_no = 0
        method_open = False
        qopen = False
        steps_open = False
        pending_opts = []
        i = 0
        fbuf, fnum = [], 0
        while i < len(lines):
            raw = lines[i]
            i += 1
            if not raw.strip() or raw.strip().startswith("//"):
                continue
            tag, _, rest = raw.partition("|")
            tag = tag.strip()
            raw_rest = rest.strip()
            rest = interp(raw_rest, self.ns)

            if tag != "F" and fbuf:
                self._r(self._fbox(fbuf, cid))
                fbuf = []
            if tag in ("QB", "SUB") and steps_open:
                self._r("</div>")
                steps_open = False
            if tag in ("QB", "SUB"):
                step = 0
            if tag == "P":
                self._r(f'<p>{rest}</p>')
            elif tag == "LI":
                items = []
                while True:
                    items.append(rest)
                    if i < len(lines) and lines[i].startswith("LI|"):
                        rest = interp(lines[i].partition("|")[2].strip(), self.ns)
                        i += 1
                    else:
                        break
                self._r('<ul class="li">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>")
            elif tag == "OL":
                items = []
                while True:
                    items.append(rest)
                    if i < len(lines) and lines[i].startswith("OL|"):
                        rest = interp(lines[i].partition("|")[2].strip(), self.ns)
                        i += 1
                    else:
                        break
                self._r('<ol class="li">' + "".join(f"<li>{x}</li>" for x in items) + "</ol>")
            elif tag == "H3":
                self._r(f'<h2 class="sec">{rest}</h2>')
            elif tag == "H4":
                self._r(f'<h3 class="sub">{rest}</h3>')
            elif tag in ("DEF", "BOX", "EX", "ALT"):
                t, sep, b = raw_rest.partition("|")
                if not sep:
                    t, b = ("সহজ বিকল্প পদ্ধতি" if tag == "ALT" else ""), raw_rest
                cls = {"DEF": "def", "BOX": "def", "EX": "ex", "ALT": "alt"}[tag]
                bt = f'<span class="bt">{t.strip()}</span>' if t.strip() else ""
                if tag == "EX":
                    ex_lines = []
                    for sent in _re.split(r"(?<=।)|(?<=\?)|(?=\u09b8\u09c1\u09a4\u09b0\u09be\u0982)|(?=\u2234)", b.strip()):
                        if sent.strip():
                            ex_lines += chain(sent.strip())
                    body = "".join(f'<div class="ex-l">{interp(x, self.ns)}</div>' for x in ex_lines)
                    self._r(f'<div class="box {cls}">{bt}{body}</div>')
                else:
                    self._r(f'<div class="box {cls}">{bt}<p>{interp(b.strip(), self.ns)}</p></div>')
            elif tag == "TIP":
                self._r(f'<div class="box tip"><span class="bt">পরীক্ষার টিপস</span><p>{rest}</p></div>')
            elif tag == "WARN":
                self._r(f'<div class="box warn"><span class="bt">⚠ সতর্কতা</span><p>{rest}</p></div>')
            elif tag == "SN":
                self._r(f'<div class="snote"><span class="sn-l">পার্শ্বটীকা</span>{rest}</div>')
            elif tag == "NOTE":
                self._r(f'<div class="box note tip"><span class="bt">শিক্ষণীয় বিষয়</span><p>{rest}</p></div>')
            elif tag == "F":
                fbuf.append(rest)
            elif tag == "QNO":
                self._pending_qno = rest.strip()
            elif tag == "QB":
                head, _, rest2 = rest.partition("|")
                qno, sep2, q = rest2.partition("|")
                if not sep2:
                    q, qno = qno, ""
                if qopen:
                    self._r("</div>")
                qopen = True
                method_no = 0
                method_open = False
                self._qcount[cid] = self._qcount.get(cid, 0) + 1
                is_board = ("বোর্ড" in head) or ("সৃজনশীল" in head)
                if is_board:
                    label = "বোর্ড প্রশ্ন"
                elif "অনুশীলনী" in head:
                    label = "অনুশীলনী"
                else:
                    label = "উদাহরণ"
                pending = getattr(self, "_pending_qno", None)
                shown_no = pending if pending else self._qcount[cid]
                self._pending_qno = None
                num = f'<span class="q-no">{self._chno}.{shown_no}</span>'
                parts = [x for x in (head, qno) if x and x != label]
                src = " · ".join(parts)
                if is_board and self._bpos < len(self._bmeta):
                    b, y = self._bmeta[self._bpos]
                    self._bpos += 1
                    specific_b = bool(b) and "একাধিক" not in b and "বিভিন্ন" not in b
                    specific_y = bool(y) and "একাধিক" not in y and "বিভিন্ন" not in y
                    if specific_b or specific_y:
                        if not self._bstrip:
                            self._r(self._board_strip(self._bmeta))
                            self._bstrip = True
                        chips = (f'<span class="bchip">{b} বোর্ড</span>' if specific_b else "")
                        chips += (f'<span class="ychip">{y}</span>' if specific_y else "")
                        src = f'<span class="srcline"><span class="srcx">{src}</span>{chips}</span>'

                tag_html = f'<span class="q-tag">{src}</span>' if src else ""
                self._r(f'<div class="q"><div class="q-head"><span class="q-lab">{label}</span>{num}'
                        f'{tag_html}</div><div class="q-body">{q}</div>')
            elif tag == "SUB":
                lab, _, q = rest.partition("|")
                self._r(f'<div class="subq">{lab} {q}</div>')
            elif tag == "Q":
                self._r(f'<p>{rest}</p>')
            elif tag == "META":
                chips = rest.split("|")
                self._r('<div class="meta">' + "".join(
                    f'<span class="chip{c}">{x.split(":", 1)[0]}: <b>{x.split(":", 1)[1]}</b></span>'
                    for c, x in zip(["", " b", " c", " d"], chips) if ":" in x) + "</div>")
            elif tag == "M":
                if steps_open:
                    self._r("</div>")
                    steps_open = False
                if method_open:
                    self._r("</div>")
                method_no += 1
                step = 0
                self._r(f'<div class="method"><div class="m-h">পদ্ধতি {method_no} — {rest}</div>')
                method_open = True
            elif tag == "G":
                self._r(f'<p><span class="lbl">প্রদত্ত:</span> {rest}</p>')
            elif tag == "N":
                self._r(f'<p><span class="lbl">নির্ণেয়:</span> {rest}</p>')
            elif tag == "FS":
                self._r(f'<p><span class="lbl">প্রয়োজনীয় সূত্র:</span> {rest}</p>')
            elif tag == "S":
                step += 1
                if not steps_open:
                    self._r('<div class="sol-h"><span>সমাধান</span></div><div class="steps">')
                    steps_open = True
                chunks = [interp(c, self.ns) for c in chain(raw_rest)]
                for k, chunk in enumerate(chunks):
                    segs = [x.strip() for x in chunk.split("⇒")]
                    if len(segs) > 1:
                        body = f'<span class="cl">{segs[0]}</span>' + "".join(
                            f'<span class="cl ar">{x}</span>' for x in segs[1:])
                    else:
                        body = chunk
                    cont = k > 0 or chunk.strip().startswith(("=", "⇒", "∴", "বা,", "মনে করি", "সুতরাং", "অর্থাৎ", "ধরি,"))
                    cls = "step cont" if cont else "step"
                    num = "" if cont else step
                    self._r(f'<div class="{cls}"><span class="sn">{num}</span>'
                            f'<span class="sx">{body}</span></div>')
            elif tag == "A":
                if steps_open:
                    self._r("</div>")
                    steps_open = False
                self._r(f'<div class="ans"><span class="bt">উত্তর</span><p>{rest}</p></div>')
                if method_open:
                    self._r("</div>")
                    method_open = False
            elif tag == "ENDQ":
                if steps_open:
                    self._r("</div>")
                    steps_open = False
                if qopen:
                    self._r("</div>")
                qopen = False
            elif tag == "MCQ":
                self._mcount[cid] = self._mcount.get(cid, 0) + 1
                self._r(f'<div class="mcq"><div class="stem"><span class="qn">MCQ {self._chno}.{self._mcount[cid]}</span>{rest}</div>')
            elif tag == "OPT":
                pending_opts = rest.split("|")
            elif tag == "COR":
                want = rest.strip()[:1]
                cells = []
                for o in pending_opts:
                    letter, _, text = o.partition(")")
                    ok = letter.strip()[:1] == want
                    cells.append(f'<div class="opt{" ok" if ok else ""}"><span class="ol">{letter.strip()}</span>'
                                 f'<span>{text.strip()}</span></div>')
                pending_opts = []
                self._r('<div class="opts">' + "".join(cells) + "</div>")
                self._r(f'<div class="sol"><span class="cor">সঠিক উত্তর: {rest}</span>')
            elif tag == "EXP":
                self._r(f'<p>{rest}</p></div></div>')
            elif tag == "TBL":
                heads = rest.split(";;")
                rows = []
                while i < len(lines) and lines[i].startswith("R|"):
                    rows.append([interp(c.strip(), self.ns) for c in lines[i].partition("|")[2].split(";;")])
                    i += 1
                h = "".join(f"<th>{x}</th>" for x in heads)
                b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
                self._r(f'<table class="tb"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>')
            elif tag == "CAP":
                self._r(f'<div class="cap">{rest}</div>')
            elif tag == "FIG":
                name, _, rest2 = rest.partition("|")
                argstr, _, cap = rest2.partition("|")
                groups = [[a.strip() for a in grp.split("~~")] for grp in argstr.split("‖") if grp.strip()]
                self._r(figure(name.strip(), groups, cap.strip() or None))
            elif tag == "SRC":
                self._r(f'<div class="src">{rest}</div>')
            elif tag == "PB":
                self._r('<div style="break-after: page"></div>')
            elif tag == "SEP":
                self._r('<hr class="sep">')
            elif tag == "SMALL":
                self._r(f'<p class="small">{rest}</p>')
            else:
                raise ValueError(f"unknown DSL tag {tag!r} in {cid}")
        if fbuf:
            self._r(self._fbox(fbuf, cid))
        if qopen:
            self._r("</div>")

    def _fbox(self, lines, cid):
        self._fcount = getattr(self, "_fcount", {})
        n = self._fcount.get(cid, 0)
        out = []
        for ln in lines:
            n += 1
            out.append(f'<div class="fx"><span class="fn">({str(n)})</span><span class="fe">{ln}</span></div>')
        self._fcount[cid] = n
        title = "সূত্র"
        return f'<div class="box fbox"><span class="bt">{title}</span>{"".join(out)}</div>'

    # ------------------------------------------------------------ chapter
    def _collect_board_meta(self, ch):
        """Actual (board, year) from each board question's META line, in order."""
        out = []
        for part in (ch["part4"], ch["part5"]):
            lines = part.splitlines()
            for i, ln in enumerate(lines):
                if not (ln.startswith("QB|") and ("বোর্ড" in ln or "সৃজনশীল" in ln)):
                    continue
                board = year = ""
                for nxt in lines[i + 1:i + 4]:
                    if nxt.startswith("META|"):
                        for item in nxt[5:].split("|"):
                            k, _, v = item.partition(":")
                            if k.strip() == "বোর্ড":
                                board = v.strip()
                            elif k.strip() == "বছর":
                                year = v.strip()
                        break
                out.append((board, year))
        return out

    def _board_strip(self, pairs):
        seen = []
        for b, y in pairs:
            if b and "একাধিক" not in b and "বিভিন্ন" not in b:
                pair = (b, y)
                if pair not in seen:
                    seen.append(pair)
        if seen:
            chips = "".join(f'<span class="bchip">{b} বোর্ড</span><span class="ychip">{y}</span>'
                            for b, y in seen)
        else:
            chips = '<span class="bchip">একাধিক বোর্ড</span><span class="ychip">বিভিন্ন বছর</span>'
        return (f'<div class="bstrip"><div class="bs-t">এই অধ্যায়ের বোর্ড প্রশ্নের বোর্ড ও বছর</div>'
                f'<div class="bs-c">{chips}</div>'
                f'<div class="bs-n">যেসব প্রশ্নের বোর্ড ও বছর যাচাই করা গেছে, কেবল সেগুলোর পাশে বোর্ড ও বছর লেখা আছে; '
                f'বাকিগুলো সাধারণ বোর্ড-ধাঁচের প্রশ্ন হিসেবে চিহ্নিত।</div></div>')

    def chapter(self, ch):
        cid = f"ch{ch['no']}"
        self._fcount = getattr(self, "_fcount", {})
        self._fcount[cid] = 0
        self._qcount = getattr(self, "_qcount", {})
        self._mcount = getattr(self, "_mcount", {})
        self._chno = ch["no"]
        self._bmeta = self._collect_board_meta(ch)
        self._bpos = 0
        self._bstrip = False
        self.toc.append((0, f"অধ্যায় {ch['no']} — {ch['title']}", cid))
        self._r(f'<section class="chapter" id="{cid}">')
        self._r(f'<div class="ch-open"><div class="ch-num">অধ্যায়<span>{ch['no']}</span></div>'
                f'<div class="ch-tt"><h1>{ch["title"]}</h1><div class="ch-en">{ch.get("en","")}</div></div></div>')
        self._r('<div class="ch-rule"></div>')
        if ch.get("intro"):
            self._r(f'<p class="lead">{ch["intro"]}</p>')
        if ch.get("bank"):
            self._r('<div class="ch-meta">বোর্ড বহুনির্বাচনি প্রশ্ন · সঠিক উত্তর · সূত্র</div>')
            self.render_dsl(ch["part4"], cid, 0)
            self._r("</section>")
            return
        self._r(f'<div class="ch-meta">{len(ch["topics"])}টি টপিক · বেসিক কনসেপ্ট · সূত্র · '
                f'অনুশীলনীর সমাধান · বোর্ড প্রশ্ন · রিভিশন</div>')

        # PART 1
        self.part(cid, 0, "")
        self._r(f'<p>এই অধ্যায়ে এনসিটিবি পাঠ্যবই ও এসএসসি বোর্ড সিলেবাস অনুসারে '
                f'<b>{len(ch["topics"])}</b>টি মূল টপিক রয়েছে। প্রতিটি টপিকের সাবটপিকসহ পূর্ণ তালিকা নিচে দেওয়া হলো।</p>')
        rows = []
        for t in ch["topics"]:
            rows.append(f'<tr><td style="width:14mm;text-align:center"><b>{t[0]}</b></td>'
                        f'<td style="width:52mm"><b>{t[1]}</b></td>'
                        f'<td>{"; ".join(t[2])}</td></tr>')
        self._r('<table class="tb"><thead><tr><th>টপিক নং</th><th>টপিক</th><th>সাবটপিক</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table>')
        if ch.get("exam_topics"):
            self._r('<div class="box tip"><span class="bt">পরীক্ষার দৃষ্টিকোণ থেকে গুরুত্বপূর্ণ টপিক</span>'
                    f'<p>{ch["exam_topics"]}</p></div>')

        # PART 2
        self.part(cid, 1, "")
        self.render_dsl(ch["part2"], cid, 1)

        # PART 3
        self.part(cid, 2, "")
        self.render_dsl(ch["part3"], cid, 2)

        # PART 4
        self.part(cid, 3, "")
        self.render_dsl(ch["part4"], cid, 3)

        # PART 5
        self.part(cid, 4, "")
        self.render_dsl(ch["part5"], cid, 4)

        # PART 6
        self.part(cid, 5, "")
        rev = ch["revision"]
        cards = []
        for key, title in (("defs", "গুরুত্বপূর্ণ সংজ্ঞা"), ("formulas", "গুরুত্বপূর্ণ সূত্র"),
                           ("rules", "পরীক্ষায় বেশি ব্যবহৃত নিয়ম"),
                           ("mistakes", "সাধারণ ভুল ও সতর্কতা"),
                           ("notes", "ধারণার সংক্ষিপ্ত পুনরালোচনা")):
            items = rev.get(key) or []
            if items:
                cards.append(f'<div class="rev-card"><h4>{title}</h4><ul>'
                             + "".join(f"<li>{interp(x, self.ns)}</li>" for x in items) + "</ul></div>")
        if cards:
            self._r('<div class="rev">' + "".join(cards) + "</div>")
        self._r("</section>")

    # ------------------------------------------------------------ assembly
    def html(self):
        for ch in self.chapters:
            self.chapter(ch)
        toc_rows = []
        for lvl, text, tid in self.toc:
            if lvl:
                continue
            cls = "l1"
            shown = text
            if lvl == 0:
                m = _re.match(r"অধ্যায়\s+(\d+)\s+—\s+(.+)", text)
                if m:
                    shown = f'<span class="num">{m.group(1)}</span>{m.group(2)}'
            toc_rows.append(f'<div class="{cls}"><a class="row" href="#{tid}">'
                            f'<span class="tt">{shown}</span><span class="dots"></span>'
                            f'<span class="pg" data-t="#{tid}"></span></a></div>')
        m = self.meta
        cover = f"""
<section class="cover"><div class="band"></div>
<div class="deco"><svg width="420" height="420" viewBox="0 0 420 420">
<circle cx="210" cy="210" r="200" fill="none" stroke="#fff" stroke-width="1"/>
<circle cx="210" cy="210" r="150" fill="none" stroke="#fff" stroke-width="1"/>
<circle cx="210" cy="210" r="100" fill="none" stroke="#fff" stroke-width="1"/>
<path d="M210 10 L330 380 L40 300 Z" fill="none" stroke="#fff" stroke-width="1"/>
<path d="M60 40 L380 90 L200 400 Z" fill="none" stroke="#fff" stroke-width="1"/>
</svg></div>
<div class="wrap">
<div class="kicker">{m['kicker']}</div>
<h1 class="title">{m['title']}</h1>
<div class="rule"></div>
<div class="sub">{m['subtitle']}</div>
<div class="features">
{"".join(f'<div class="feat-row">✓ {x}</div>' for x in m.get("features", [
"এনসিটিবি পাঠ্যবইয়ের সব টপিক, সাবটপিক ও সম্পূর্ণ বেসিক কনসেপ্ট",
"প্রতিটি সূত্রের ব্যাখ্যা, উৎপত্তি এবং সমাধানসহ উদাহরণ",
"এনসিটিবি উদাহরণ ও অনুশীলনীর ধাপে ধাপে বিস্তারিত সমাধান",
"এসএসসি বোর্ড প্রশ্ন: বছর, বোর্ড ও প্রশ্ন নম্বরসহ পূর্ণ সমাধান",
"জ্যামিতিক চিত্র, গ্রাফ, ভেনচিত্র, সারণি ও অধ্যায়ভিত্তিক রিভিশন"]))}
</div>
<div class="badge">{m.get("badge", "এসএসসি 2027 • শিক্ষক নিয়োগ প্রস্তুতি")}</div>
</div>
<div class="foot">{m['footer']}</div>
</section>"""
        front = f'<section class="front"><h1>{m["front_title"]}</h1>{m["front"]}</section>'
        legend = m.get("legend", '<div class="toc-legend">প্রতিটি অধ্যায় 6টি অংশে সাজানো—'
                  '<b>1</b> টপিক ও সাবটপিক · <b>2</b> বেসিক কনসেপ্ট · <b>3</b> সূত্র ও ব্যাখ্যা · '
                  '<b>4</b> অনুশীলনীর সমাধান · <b>5</b> বোর্ড প্রশ্ন · <b>6</b> রিভিশন</div>')
        toc = (f'<section class="toc"><h1>বিষয়সূচি</h1>{legend}{"".join(toc_rows)}</section>'
               if m.get("toc", True) else "")
        return f"""<!DOCTYPE html><html lang="bn"><head><meta charset="utf-8">
<title>{m['title']}</title>
<meta name="author" content="{m.get('author','')}">
<meta name="description" content="{m['subtitle']}">
<style>{css(m.get('accent','#1f3a5f'), m.get('accent2','#b3541e'))}</style></head>
<body>{cover}{front}{toc}{''.join(self.body)}</body></html>"""

    def build(self, out_pdf):
        import weasyprint
        h = self.html()
        (ROOT / "build").mkdir(exist_ok=True)
        (ROOT / "build" / (pathlib.Path(out_pdf).stem + ".html")).write_text(h, encoding="utf-8")
        doc = weasyprint.HTML(string=h, base_url=str(ROOT)).render()
        doc.write_pdf(out_pdf)
        print(f"  pages: {len(doc.pages)}  -> {out_pdf}")
        return len(doc.pages)

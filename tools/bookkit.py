"""Book engine: converts DSL content modules into a professional A4 Bangla PDF."""
import pathlib
import re

from figadapter import figure
from mh import bn
import mh as _mh
import re as _re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = ROOT / "fonts"

PART_TITLES = [
    ("অংশ ১", "অধ্যায়ের টপিক ও সাবটপিক"),
    ("অংশ ২", "টপিকভিত্তিক সম্পূর্ণ বেসিক কনসেপ্ট"),
    ("অংশ ৩", "প্রয়োজনীয় সূত্র ও সূত্রের ব্যাখ্যা"),
    ("অংশ ৪", "এনসিটিবি পাঠ্যবইয়ের উদাহরণ ও অনুশীলনীর সমাধান"),
    ("অংশ ৫", "সংশ্লিষ্ট এসএসসি বোর্ড প্রশ্নের বিস্তারিত সমাধান"),
    ("অংশ ৬", "অধ্যায়ভিত্তিক সংক্ষিপ্ত রিভিশন"),
]


def css(accent="#1f3a5f", accent2="#b3541e"):
    f = lambda n: f"file://{FONT}/{n}"
    return f"""
@font-face {{ font-family: BN; src: url("{f('NotoSansBengali-Regular.ttf')}"); font-weight: 400; }}
@font-face {{ font-family: BN; src: url("{f('NotoSansBengali-Bold.ttf')}"); font-weight: 700; }}
@font-face {{ font-family: BNS; src: url("{f('NotoSerifBengali-Regular.ttf')}"); font-weight: 400; }}
@font-face {{ font-family: BNS; src: url("{f('NotoSerifBengali-Bold.ttf')}"); font-weight: 700; }}

@page {{
  size: A4;
  margin: 23mm 17mm 19mm 17mm;
  @top-left {{ content: string(chapter); font-family: BN; font-size: 8pt; color: #6d7f93;
              vertical-align: bottom; padding-bottom: 3mm; }}
  @top-right {{ content: string(bookname); font-family: BN; font-size: 8pt; color: #6d7f93;
               vertical-align: bottom; padding-bottom: 3mm; }}
  @bottom-center {{ content: counter(page); font-family: BN; font-size: 9.5pt; color: {accent};
                   vertical-align: top; padding-top: 3mm; }}
  @bottom-left {{ content: string(section); font-family: BN; font-size: 7pt; color: #9aa7b6;
                 vertical-align: top; padding-top: 3.4mm; }}
  @bottom-right {{ content: "SSC ২০২৭"; font-family: BN; font-size: 7pt; color: #9aa7b6;
                  vertical-align: top; padding-top: 3.4mm; }}
}}

@page cover {{ margin: 0; background: linear-gradient(160deg, #16304d 0%, #1f3a5f 45%, #2c5a86 100%);
  @top-left {{ content: none }} @top-right {{ content: none }}
  @bottom-center {{ content: none }} @bottom-left {{ content: none }} @bottom-right {{ content: none }} }}
@page plain {{ @top-left {{ content: none }} @top-right {{ content: none }} }}

html {{ font-family: BN, "DejaVu Sans", sans-serif; font-size: 10.5pt; color: #1b2733; }}
body {{ margin: 0; line-height: 1.72; }}
p {{ margin: 0 0 4.5pt 0; text-align: justify; text-align-last: left; }}
b, strong {{ font-weight: 700; color: #10263d; }}
sup, sub {{ font-size: 68%; line-height: 0; }}
sub {{ vertical-align: -0.28em; }}
sup {{ vertical-align: 0.5em; }}

/* ---------------- cover ---------------- */
.cover {{ page: cover; height: 297mm; padding: 0; position: relative; color: #fff; }}
.cover .band {{ position: absolute; top: 0; left: 0; right: 0; height: 8mm; background: {accent2}; }}
.cover .wrap {{ padding: 46mm 22mm 0 22mm; }}
.cover .kicker {{ font-size: 10pt; letter-spacing: 1.5pt; color: #ffd9b8; }}
.cover h1.title {{ font-family: BNS; font-size: 40pt; line-height: 1.25; margin: 6mm 0 0 0;
                  color: #fff; bookmark-level: none; }}
.cover .sub {{ font-size: 13pt; color: #d6e4f2; margin-top: 4mm; line-height: 1.6; }}
.cover .rule {{ width: 40mm; height: 1.4mm; background: {accent2}; margin: 9mm 0; }}
.cover .features {{ font-size: 10.5pt; color: #e8f0f8; line-height: 2.0; }}
.cover .feat-row {{ border-bottom: 0.3pt solid rgba(255,255,255,0.25); padding: 1.6mm 0; }}
.cover .badge {{ display: inline-block; border: 0.6pt solid #ffd9b8; color: #ffd9b8;
                padding: 1mm 3mm; border-radius: 2mm; font-size: 9pt; margin-top: 8mm; }}
.cover .foot {{ position: absolute; bottom: 18mm; left: 22mm; right: 22mm; font-size: 9.5pt;
               color: #b9cde0; border-top: 0.3pt solid rgba(255,255,255,0.3); padding-top: 4mm; }}
.cover .deco {{ position: absolute; right: -18mm; top: 120mm; opacity: 0.12; }}

/* ---------------- headings ---------------- */
h1, h2, h3, h4 {{ font-family: BNS; color: {accent}; margin: 0; }}

.chapter {{ break-before: page; }}
.ch-open {{ border-top: 2.4mm solid {accent2}; border-bottom: 0.4mm solid {accent};
           padding: 5mm 0 4mm 0; margin-bottom: 5mm; display: flex; align-items: center; gap: 6mm; }}
.ch-num {{ flex: 0 0 26mm; text-align: center; font-size: 8.5pt; color: {accent2}; line-height: 1.2; }}
.ch-num span {{ font-family: BNS; font-size: 30pt; font-weight: 700; color: {accent}; display: block; }}
.ch-tt h1 {{ font-size: 23pt; bookmark-level: 1; string-set: chapter content(); line-height: 1.3; }}
.ch-en {{ font-size: 9.5pt; color: #7b8a9c; letter-spacing: 0.6pt; margin-top: 1.5mm; }}

h2.part {{ font-size: 13.5pt; margin: 7mm 0 3mm 0; padding: 2mm 0 2mm 0;
          border-bottom: 0.5pt solid #cdd9e6; bookmark-level: 2;
          string-set: section content(); break-after: avoid; }}
h2.part .pnum {{ background: {accent}; color: #fff; font-size: 10pt; padding: 0.8mm 3mm;
                border-radius: 1.5mm; margin-right: 2.5mm; font-family: BN; }}
h2.sec {{ font-size: 12pt; margin: 6mm 0 2mm 0; color: #16304d; bookmark-level: 3;
         border-left: 1.2mm solid {accent2}; padding-left: 3mm; break-after: avoid; }}
h3.sub {{ font-family: BN; font-size: 11pt; font-weight: 700; color: #2c5a86;
          margin: 4mm 0 1.5mm 0; break-after: avoid; }}

/* ---------------- text elements ---------------- */
.lead {{ font-size: 10.5pt; color: #33475c; }}
ul.li {{ margin: 2pt 0 5pt 0; padding-left: 5.5mm; }}
ul.li li {{ margin-bottom: 3.5pt; text-align: justify; }}
ol.li {{ margin: 2pt 0 5pt 0; padding-left: 6mm; }}
ol.li li {{ margin-bottom: 2.5pt; }}

.box {{ padding: 3mm 3.6mm; margin: 4mm 0; border-radius: 1.5mm; break-inside: avoid; }}
.box .bt {{ font-weight: 700; font-size: 9.5pt; margin-bottom: 1.5mm; display: block; }}

.def {{ background: #eef4fb; border-left: 1.4mm solid {accent}; }}
.def .bt {{ color: {accent}; }}
.fbox ol {{ text-align: left; margin: 0; padding-left: 26pt; }}
.fbox {{ background: #fdf6ec; border: 0.4pt solid #e8c9a0; border-left: 1.4mm solid {accent2}; }}
.fbox .bt {{ color: #8a4a12; }}
.fx {{ display: flex; gap: 4pt; margin: 1.6mm 0; break-inside: avoid; }}
.fx .fn {{ flex: 0 0 9mm; color: {accent2}; font-size: 9pt; }}
.fx .fe {{ flex: 1; text-align: center; font-size: 11pt; }}
.ex {{ background: #f2f8f4; border-left: 1.4mm solid #2e7d52; }}
.ex .bt {{ color: #1e5c39; }}
.tip {{ background: #fffbe8; border: 0.4pt dashed #d8b53c; font-size: 9.5pt; }}
.tip .bt {{ color: #8a6d0b; }}
.warn {{ background: #fdf0ee; border-left: 1.4mm solid #b3452e; }}
.warn .bt {{ color: #8f2f1c; }}
.alt {{ background: #f4f5f7; border-left: 1.4mm solid #6b7a90; }}
.alt .bt {{ color: #4b5a6d; }}

/* ---------------- questions ---------------- */
.q {{ margin: 4mm 0 5mm 0; padding: 0 0 0 3mm; border-left: 0.9mm solid #c2d2e2; break-inside: auto; }}
.q-head {{ display: flex; align-items: baseline; gap: 2.5mm; margin-bottom: 1.8mm; }}
.q-tag {{ background: {accent}; color: #fff; font-size: 8pt; padding: 0.6mm 2.4mm;
          border-radius: 1.2mm; }}
.q-no {{ font-weight: 700; font-size: 9.5pt; color: {accent2}; }}
.q-body {{ font-weight: 700; color: #10263d; }}
.q-body p {{ font-weight: 400; }}
.q-body .stem {{ font-weight: 700; }}
.meta {{ margin: 1.6mm 0 2mm 0; }}
.chip {{ display: inline-block; font-size: 7.8pt; padding: 0.5mm 2mm; margin-right: 1.5mm;
         border-radius: 1mm; background: #eef4fb; color: #2c5a86; border: 0.3pt solid #c8d9ec; }}
.chip.b {{ background: #f6eefb; color: #6a3d8f; border-color: #ddc9ec; }}
.chip.c {{ background: #fdf3e6; color: #8a4a12; border-color: #ecd3b4; }}
.chip.d {{ background: #eef7f0; color: #1e5c39; border-color: #c6e3d0; }}
.lbl {{ font-weight: 700; color: {accent}; }}
.steps {{ margin: 1.5mm 0 2mm 0; }}
.step {{ display: flex; gap: 2.5mm; margin: 1.4mm 0; }}
.sn {{ flex: 0 0 15mm; color: {accent2}; font-weight: 700; font-size: 9pt; }}
.sx {{ flex: 1; text-align: justify; }}
.ans {{ background: #eaf6ee; border: 0.4pt solid #a9d5ba; border-left: 1.4mm solid #2e7d52;
        padding: 2.2mm 3mm; margin: 2mm 0 1mm 0; break-inside: avoid; }}
.ans .bt {{ color: #1e5c39; }}
.subq {{ font-weight: 700; margin: 3mm 0 1.5mm 0; color: #16304d; break-after: avoid; }}

/* ---------------- mcq ---------------- */
.mcq {{ border: 0.4pt solid #d5e0ec; border-radius: 1.5mm; padding: 2.6mm 3mm; margin: 3.5mm 0;
        break-inside: avoid; background: #fbfcfe; }}
.mcq .stem {{ font-weight: 700; margin-bottom: 1.5mm; }}
.opts {{ display: flex; flex-wrap: wrap; margin: 0 -1mm; }}
.opt {{ flex: 0 0 48%; padding: 0.4mm 1mm; font-size: 10pt; }}
.mcq .sol {{ font-size: 9.6pt; color: #2b3f57; margin-top: 1.2mm; }}
.cor {{ color: #1e5c39; font-weight: 700; }}

/* ---------------- tables ---------------- */
table.tb {{ width: 100%; border-collapse: collapse; margin: 3mm 0; font-size: 9.5pt;
            break-inside: avoid; }}
table.tb th {{ background: {accent}; color: #fff; font-weight: 700; padding: 1.6mm 2mm;
               text-align: center; font-size: 9pt; }}
table.tb td {{ border: 0.3pt solid #cbd8e5; padding: 1.4mm 2mm; vertical-align: top; }}
table.tb tr:nth-child(even) td {{ background: #f5f8fc; }}
.cap {{ font-size: 8.8pt; color: #5d6d80; text-align: center; margin: 1mm 0 4mm 0; }}

/* ---------------- figures ---------------- */
figure.fig {{ margin: 3.5mm 0; text-align: center; break-inside: avoid; }}
figure.fig figcaption {{ font-size: 8.8pt; color: #5d6d80; margin-top: 1.2mm; }}

/* ---------------- math ---------------- */
.frac {{ display: inline-block; vertical-align: middle; text-align: center;
         font-size: 82%; line-height: 1.06; margin: 1.1pt 1.4pt; }}
.fs {{ display: inline-block; width: 0; height: 2.05em; }}
.frac .n {{ display: block; border-bottom: 0.6pt solid #22303f; padding: 0 3pt; }}
.frac .d {{ display: block; padding: 0 3pt; }}
.rt {{ white-space: nowrap; }}
.ov {{ text-decoration: overline; }}
.rtx {{ border-top: 0.6pt solid #22303f; padding: 0 1pt; }}
.vec {{ position: relative; }}
.vec::after {{ content: "→"; position: absolute; left: 0; right: 0; top: -0.75em;
               font-size: 62%; text-align: center; }}

/* ---------------- misc ---------------- */
.toc {{ break-before: page; }}
.toc h1 {{ font-size: 20pt; border-bottom: 1mm solid {accent2}; padding-bottom: 2mm;
          margin-bottom: 5mm; bookmark-level: none; string-set: chapter "বিষয়সূচি"; }}
.toc a {{ text-decoration: none; color: inherit; }}
.toc .row {{ display: table; width: 100%; margin: 1.2mm 0; }}
.toc .tt {{ display: table-cell; white-space: nowrap; width: 1%; padding-right: 2mm;
           vertical-align: bottom; }}
.toc .dots {{ display: table-cell; border-bottom: 0.55pt dotted #8fa2b8; vertical-align: bottom; padding: 0 1mm 0.6mm 1mm; }}
.toc .pg {{ display: table-cell; white-space: nowrap; width: 1%; text-align: right;
           padding-left: 2mm; color: {accent2}; font-size: 9.5pt; vertical-align: bottom; }}
.toc .pg::after {{ content: target-counter(attr(data-t), page); }}
.toc .l1 {{ font-weight: 700; font-size: 11pt; color: {accent}; margin-top: 3.2mm; }}
.toc .l2 {{ font-size: 9.7pt; color: #3c5065; margin-left: 7mm; }}

.front {{ break-before: page; }}
.front h1 {{ font-size: 17pt; margin-bottom: 4mm; bookmark-level: 1; string-set: chapter content(); }}
.front h2 {{ font-family: BN; font-size: 11.5pt; font-weight: 700; color: #2c5a86; margin: 5mm 0 2mm 0; }}
.small {{ font-size: 9pt; color: #5d6d80; }}
.src {{ font-size: 8.4pt; color: #6d7f93; background: #f3f6f9; padding: 1mm 2mm;
        border-radius: 1mm; margin: 1mm 0 2mm 0; }}
.keep {{ break-inside: avoid; }}
hr.sep {{ border: none; border-top: 0.4pt solid #d7e1eb; margin: 5mm 0; }}
"""


_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def bnify(s):
    return s.translate(_DIGITS)


def interp(s, ns):
    if "`" not in s:
        return s
    return _re.sub(r"`([^`]+)`", lambda m: str(eval(m.group(1), {"__builtins__": {}}, ns)).replace("-", "−"), s)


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
    def render_dsl(self, dsl, cid):
        lines = [l for l in dsl.strip("\n").split("\n")]
        step = 0
        qopen = False
        i = 0
        fbuf, fnum = [], 0
        while i < len(lines):
            raw = lines[i]
            i += 1
            if not raw.strip() or raw.strip().startswith("//"):
                continue
            tag, _, rest = raw.partition("|")
            tag = tag.strip()
            rest = interp(rest.strip(), self.ns)
            if tag not in ("FIG", "META", "SRC"):
                rest = bnify(rest)

            if tag != "F" and fbuf:
                self._r(self._fbox(fbuf, cid))
                fbuf = []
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
                t, sep, b = rest.partition("|")
                if not sep:
                    t, b = ("সহজ বিকল্প পদ্ধতি" if tag == "ALT" else ""), rest
                cls = {"DEF": "def", "BOX": "def", "EX": "ex", "ALT": "alt"}[tag]
                bt = f'<span class="bt">{t}</span>' if t else ""
                self._r(f'<div class="box {cls}">{bt}<p>{b}</p></div>')
            elif tag == "TIP":
                self._r(f'<div class="box tip"><span class="bt">পরীক্ষার টিপস</span><p>{rest}</p></div>')
            elif tag == "NOTE":
                self._r(f'<div class="box note tip"><span class="bt">শিক্ষণীয় বিষয়</span><p>{rest}</p></div>')
            elif tag == "WARN":
                self._r(f'<div class="box warn"><span class="bt">সাধারণ ভুল</span><p>{rest}</p></div>')
            elif tag == "F":
                fbuf.append(rest)
            elif tag == "QB":
                head, _, rest2 = rest.partition("|")
                qno, sep2, q = rest2.partition("|")
                if not sep2:
                    q, qno = qno, ""
                if qopen:
                    self._r("</div>")
                qopen = True
                badge = f'<span class="q-no">{qno}</span>' if qno else ""
                lead = "" if qno else '<span class="stem">প্রশ্ন: </span>'
                self._r(f'<div class="q"><div class="q-head"><span class="q-tag">{head}</span>{badge}</div>'
                        f'<div class="q-body">{lead}{q}</div>')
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
            elif tag == "G":
                self._r(f'<p><span class="lbl">প্রদত্ত:</span> {rest}</p>')
            elif tag == "N":
                self._r(f'<p><span class="lbl">নির্ণেয়:</span> {rest}</p>')
            elif tag == "FS":
                self._r(f'<p><span class="lbl">প্রয়োজনীয় সূত্র:</span> {rest}</p>')
            elif tag == "S":
                step += 1
                self._r(f'<div class="steps"><div class="step"><span class="sn">ধাপ {bn(step)}</span>'
                        f'<span class="sx">{rest}</span></div></div>')
            elif tag == "A":
                self._r(f'<div class="ans"><span class="bt">চূড়ান্ত উত্তর</span><p>{rest}</p></div>')
            elif tag == "ENDQ":
                if qopen:
                    self._r("</div>")
                qopen = False
            elif tag == "MCQ":
                self._r(f'<div class="mcq"><div class="stem">প্রশ্ন: {rest}</div>')
            elif tag == "OPT":
                opts = rest.split("|")
                self._r('<div class="opts">' + "".join(f'<div class="opt">{o}</div>' for o in opts) + "</div>")
            elif tag == "COR":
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
            out.append(f'<div class="fx"><span class="fn">({bn(n)})</span><span class="fe">{ln}</span></div>')
        self._fcount[cid] = n
        title = "সূত্র"
        return f'<div class="box fbox"><span class="bt">{title}</span>{"".join(out)}</div>'

    # ------------------------------------------------------------ chapter
    def chapter(self, ch):
        cid = f"ch{ch['no']}"
        self._fcount = getattr(self, "_fcount", {})
        self._fcount[cid] = 0
        self.toc.append((0, f"অধ্যায় {bn(ch['no'])} — {ch['title']}", cid))
        self._r(f'<section class="chapter" id="{cid}">')
        self._r(f'<div class="ch-open"><div class="ch-num">অধ্যায়<span>{bn(ch["no"])}</span></div>'
                f'<div class="ch-tt"><h1>{ch["title"]}</h1><div class="ch-en">{ch.get("en","")}</div></div></div>')
        if ch.get("intro"):
            self._r(f'<p class="lead">{ch["intro"]}</p>')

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
        self.render_dsl(ch["part2"], cid)

        # PART 3
        self.part(cid, 2, "")
        self.render_dsl(ch["part3"], cid)

        # PART 4
        self.part(cid, 3, "")
        self.render_dsl(ch["part4"], cid)

        # PART 5
        self.part(cid, 4, "")
        self.render_dsl(ch["part5"], cid)

        # PART 6
        self.part(cid, 5, "")
        rev = ch["revision"]
        if rev.get("defs"):
            self._r('<h3 class="sub">গুরুত্বপূর্ণ সংজ্ঞা</h3><ul class="li">'
                    + "".join(f"<li>{x}</li>" for x in rev["defs"]) + "</ul>")
        if rev.get("formulas"):
            self._r('<h3 class="sub">গুরুত্বপূর্ণ সূত্র</h3>'
                    '<div class="box fbox">'
                    + "".join(f'<div class="fx"><span class="fn">({bn(k+1)})</span>'
                              f'<span class="fe">{x}</span></div>'
                              for k, x in enumerate(rev["formulas"])) + "</div>")
        if rev.get("rules"):
            self._r('<h3 class="sub">পরীক্ষায় বেশি ব্যবহৃত নিয়ম</h3><ul class="li">'
                    + "".join(f"<li>{x}</li>" for x in rev["rules"]) + "</ul>")
        if rev.get("mistakes"):
            self._r('<h3 class="sub">সাধারণ ভুল ও সতর্কতা</h3><ul class="li">'
                    + "".join(f"<li>{x}</li>" for x in rev["mistakes"]) + "</ul>")
        if rev.get("notes"):
            self._r('<h3 class="sub">ধারণার সংক্ষিপ্ত পুনরালোচনা</h3><ul class="li">'
                    + "".join(f"<li>{x}</li>" for x in rev["notes"]) + "</ul>")
        self._r("</section>")

    # ------------------------------------------------------------ assembly
    def html(self):
        for ch in self.chapters:
            self.chapter(ch)
        toc_rows = []
        for lvl, text, tid in self.toc:
            cls = "l1" if lvl == 0 else "l2"
            toc_rows.append(f'<div class="{cls}"><a class="row" href="#{tid}">'
                            f'<span class="tt">{text}</span><span class="dots"></span>'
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
<div class="feat-row">✓ এনসিটিবি পাঠ্যবইয়ের সব টপিক, সাবটপিক ও সম্পূর্ণ বেসিক কনসেপ্ট</div>
<div class="feat-row">✓ প্রতিটি সূত্রের ব্যাখ্যা, উৎপত্তি এবং সমাধানসহ উদাহরণ</div>
<div class="feat-row">✓ এনসিটিবি উদাহরণ ও অনুশীলনীর ধাপে ধাপে বিস্তারিত সমাধান</div>
<div class="feat-row">✓ এসএসসি বোর্ড প্রশ্ন: বছর, বোর্ড ও প্রশ্ন নম্বরসহ পূর্ণ সমাধান</div>
<div class="feat-row">✓ জ্যামিতিক চিত্র, গ্রাফ, ভেনচিত্র, সারণি ও অধ্যায়ভিত্তিক রিভিশন</div>
</div>
<div class="badge">এসএসসি ২০২৭ • শিক্ষক নিয়োগ প্রস্তুতি</div>
</div>
<div class="foot">{m['footer']}</div>
</section>"""
        front = f'<section class="front"><h1>{m["front_title"]}</h1>{m["front"]}</section>'
        toc = f'<section class="toc"><h1>বিষয়সূচি</h1>{"".join(toc_rows)}</section>' if m.get("toc", True) else ""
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

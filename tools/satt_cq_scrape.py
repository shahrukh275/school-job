"""Scrape Satt Academy board CQ papers and their worked answers.

Satt's public CQ pages expose the full question and an answer for every
sub-part. We cache the raw HTML under src/board/satt_cq/html so a re-run is
cheap, then write one compact JSON row per CQ set.
"""
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from satt_parse import html_text

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "src" / "board" / "satt_cq" / "html"
CACHE.mkdir(parents=True, exist_ok=True)


def fetch(url):
    key = hashlib.sha1(url.encode()).hexdigest()
    fp = CACHE / (key + ".html")
    if fp.exists():
        return fp.read_text(errors="ignore")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
            fp.write_text(html)
            return html
        except Exception:
            if attempt == 2:
                raise
    return ""


def txt(node):
    return re.sub(r"[ \t]+", " ", html_text(node)).strip()


def norm(s):
    return re.sub(r"\s+", "", s)


def parse_paper(html, url):
    soup = BeautifulSoup(html, "html.parser")
    secs = soup.select(".section-div")
    groups, cur = [], None
    for sec in secs:
        is_stem = bool(sec.select("span.badge"))
        if is_stem:
            cur = [sec]
            groups.append(cur)
        elif cur is not None:
            cur.append(sec)
    out = []
    for group in groups:
        stem_sec = group[0]
        stem_a = stem_sec.select_one("a.fs-4")
        if stem_a is None:
            continue
        stem = txt(stem_a)
        if not stem:
            continue
        badges = [txt(b) for b in stem_sec.select("span.badge")]
        board = year = None
        for b in badges:
            m = re.match(r"(.+?)\s*বোর্ড\s*-\s*(\d{4})", b)
            if m:
                board, year = m.group(1).strip(), int(m.group(2))
        topics = []
        for b in badges:
            if b in ("এসএসসি", "গণিত", "উচ্চতর গণিত"):
                continue
            if re.match(r".+?\s*বোর্ড", b):
                continue
            if b:
                topics.append(b)
        qlink = stem_sec.select_one('a[href*="/question/"]')
        parts = []
        for sec in group[1:]:
            lab = sec.select_one("span.me-2.fs-3")
            qa = sec.select_one("a.fs-4")
            if lab is None or qa is None:
                continue
            parts.append({"label": txt(lab), "q": txt(qa)})
        if qlink is None or not parts:
            continue
        out.append({
            "paper": url, "board": board, "year": year,
            "topics": topics, "stem": stem, "qurl": qlink["href"],
            "parts": parts,
        })
    return out


def parse_answers(html, n):
    soup = BeautifulSoup(html, "html.parser")
    des = soup.select(".des")
    out = []
    for block in des[:n]:
        prose = block.select_one(".prose") or block
        text = html_text(prose)
        text = re.split(r"\n\s*Satt AI\b", text)[0]
        text = re.sub(r"\n{2,}", "\n", text).strip()
        out.append(text)
    return out


def main():
    links = []
    for f in ("satt_paper_links.json", "satt_higher_links.json"):
        links += [x for x in json.load(open(ROOT / "src/board" / f)) if x.endswith("/written")]
    # Board-years already hand-written in the books.
    skip = {("g", "ঢাকা", 2023), ("g", "রাজশাহী", 2023), ("g", "ঢাকা", 2025),
            ("h", "ঢাকা", 2025)}
    rows = []
    for url in links:
        subject = "h" if "উচ্চতর" in urllib.parse.unquote(url) else "g"
        try:
            paper = parse_paper(fetch(url), url)
        except Exception as e:
            print("PAPER ERR", url, e, file=sys.stderr)
            continue
        for item in paper:
            if (subject, item["board"], item["year"]) in skip:
                continue
            try:
                ans = parse_answers(fetch(item["qurl"]), len(item["parts"]))
            except Exception as e:
                print("ANS ERR", item["qurl"], e, file=sys.stderr)
                continue
            item["subject"] = subject
            item["answers"] = ans
            rows.append(item)
        print("PAPER", subject, paper[0]["board"] if paper else "?", paper[0]["year"] if paper else "?", len(paper), len(rows))
    json.dump(rows, open(ROOT / "src/board/satt_cq.json", "w"), ensure_ascii=False, indent=1)
    print("TOTAL", len(rows))


if __name__ == "__main__":
    main()

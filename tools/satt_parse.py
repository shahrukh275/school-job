"""Parse Satt Academy board MCQ pages into a JSON dataset."""
import hashlib
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "src" / "board" / "satt" / "html"
CACHE.mkdir(parents=True, exist_ok=True)


def mathml_text(tag):
    name = tag.name
    if name in ("mi", "mn", "mo", "mtext"):
        return tag.get_text("", strip=True)
    if name == "msup":
        ch = tag.find_all(recursive=False)
        return f"{mathml_text(ch[0])}^({mathml_text(ch[1])})" if len(ch) > 1 else tag.get_text("", strip=True)
    if name == "msub":
        ch = tag.find_all(recursive=False)
        return f"{mathml_text(ch[0])}_{mathml_text(ch[1])}" if len(ch) > 1 else tag.get_text("", strip=True)
    if name == "mfrac":
        ch = tag.find_all(recursive=False)
        return f"({mathml_text(ch[0])})/({mathml_text(ch[1])})" if len(ch) > 1 else tag.get_text("", strip=True)
    if name == "msqrt":
        return "√(" + "".join(mathml_text(c) for c in tag.find_all(recursive=False)) + ")"
    if name == "mfenced":
        return "{" + "".join(html_text(c) for c in tag.find_all(recursive=False)) + "}"
    return "".join(mathml_text(c) if isinstance(c, Tag) else str(c) for c in tag.children)


def html_text(node):
    if isinstance(node, NavigableString):
        return str(node)
    if not isinstance(node, Tag):
        return ""
    if node.name == "math":
        return mathml_text(node)
    if node.name == "br":
        return "\n"
    if node.name in ("p", "div"):
        inner = "".join(html_text(c) for c in node.children)
        return inner.strip() + "\n"
    return "".join(html_text(c) for c in node.children)


def norm(s):
    s = s.replace("\u00a0", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    return s.strip()



def clean_tex(s):
    s = s.replace("\u00a0", " ")
    s = s.replace("\\left", "").replace("\\right", "")
    s = s.replace("\\(", "").replace("\\)", "").replace("\\[", "").replace("\\]", "")
    s = re.sub(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", s)
    s = re.sub(r"\\dfrac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", s)
    s = re.sub(r"\\sqrt\s*\{([^{}]*)\}", r"√(\1)", s)
    s = re.sub(r"\\text\s*\{([^{}]*)\}", r"\1", s)
    reps = {r"\times": "×", r"\div": "÷", r"\pm": "±", r"\le": "≤", r"\leq": "≤",
            r"\ge": "≥", r"\geq": "≥", r"\neq": "≠", r"\pi": "π", r"\theta": "θ",
            r"\alpha": "α", r"\beta": "β", r"\angle": "∠", r"\triangle": "△",
            r"\Rightarrow": "⇒", r"\rightarrow": "→", r"\because": "∵", r"\therefore": "∴",
            r"\infty": "∞", r"\in": "∈", r"\cup": "∪", r"\cap": "∩", r"\subset": "⊂",
            r"\left": "", r"\right": "", r"\,": " ", r"\;": " ", r"\!": "", r"\ ": " "}
    for a, b in reps.items():
        s = s.replace(a, b)
    s = s.replace("^\\circ", "°").replace("^{\\circ}", "°")
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    s = s.replace("{", "").replace("}", "").replace("\\", "")
    return s

def parse_paper(html, slug):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for qno, card in enumerate(soup.select("div.card.card-bordered"), 1):
        ans = card.find("input", {"name": "answer"})
        qspan = card.select_one(".question-span")
        if not ans or not qspan:
            continue
        if qspan.find("img"):
            continue
        q = clean_tex(norm(html_text(qspan)))
        labels = [clean_tex(norm(html_text(x))) for x in card.select(".reading-mode-data label")]
        if len(labels) < 4 or any(not x for x in labels[:4]):
            continue
        tags = [clean_tex(norm(a.get_text(" ", strip=True))) for a in card.select(".tag-div a")]
        board = year = None
        topics = []
        for t in tags:
            m = re.match(r"(.+?)\s*বোর্ড(?:\s*\(সকল\))?\s*-\s*(\d{4})", t)
            if m:
                board, year = m.group(1).strip(), int(m.group(2))
            elif t not in ("এসএসসি", "গণিত", "উচ্চতর গণিত"):
                topics.append(t)
        out.append({
            "slug": slug, "q": q, "options": labels[:4],
            "answer": int(ans.get("value", "0")), "board": board, "year": year,
            "topics": topics, "qno": qno,
        })
    return out


def main():
    import urllib.request
    urls = json.load(open(ROOT / "src/board/satt/math_paper_urls.json"))
    urls += json.load(open(ROOT / "src/board/satt/higher_paper_urls.json"))
    allrows = []
    for u in urls:
        slug = u.split("/board-exams/")[-1].replace("/", "__")
        if not slug.endswith("mcq"):
            continue
        for page in range(1, 5):
            page_url = u if page == 1 else f"{u}?page={page}"
            fp = CACHE / (hashlib.md5(page_url.encode()).hexdigest() + ".html")
            if not fp.exists():
                req = urllib.request.Request(page_url, headers={"User-Agent": "Mozilla/5.0"})
                try:
                    fp.write_bytes(urllib.request.urlopen(req, timeout=45).read())
                except Exception as e:
                    print("ERR", slug, page, e, file=sys.stderr)
                    break
            rows = parse_paper(fp.read_text(errors="ignore"), slug)
            if not rows:
                break
            allrows += rows
        print(slug, page, len(rows))
    json.dump(allrows, open(ROOT / "src/board/satt/mcq.json", "w"), ensure_ascii=False, indent=1)
    print("TOTAL", len(allrows))


if __name__ == "__main__":
    main()

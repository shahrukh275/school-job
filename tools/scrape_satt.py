"""Collect public Satt Academy SSC board MCQs into JSON, grouped by exam."""

import json
import re
import ssl
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "board"
BASE = "https://sattacademy.com"
SUBJECTS = {
    "general": "https://sattacademy.com/board-exams/%E0%A6%A8%E0%A6%AC%E0%A6%AE-%E0%A6%A6%E0%A6%B6%E0%A6%AE-%E0%A6%B6%E0%A7%8D%E0%A6%B0%E0%A7%87%E0%A6%A3%E0%A6%BF-%E0%A6%AE%E0%A6%BE%E0%A6%A7%E0%A7%8D%E0%A6%AF%E0%A6%AE%E0%A6%BF%E0%A6%95?subject=%E0%A6%97%E0%A6%A3%E0%A6%BF%E0%A6%A4-71124",
    "higher": "https://sattacademy.com/board-exams/%E0%A6%A8%E0%A6%AC%E0%A6%AE-%E0%A6%A6%E0%A6%B6%E0%A6%AE-%E0%A6%B6%E0%A7%8D%E0%A6%B0%E0%A7%87%E0%A6%A3%E0%A6%BF-%E0%A6%AE%E0%A6%BE%E0%A6%A7%E0%A7%8D%E0%A6%AF%E0%A6%AE%E0%A6%BF%E0%A6%95?subject=%E0%A6%89%E0%A6%9A%E0%A7%8D%E0%A6%9A%E0%A6%A4%E0%A6%B0-%E0%A6%97%E0%A6%A3%E0%A6%BF%E0%A6%A4-91991",
}
TAGS = ("এসএসসি", "গণিত", "উচ্চতর গণিত")



def mathml(el):
    """Flatten MathML into a readable one-line expression."""
    tag = el.name.split("}")[-1] if el.name else ""
    kids = [c for c in el.children if getattr(c, "name", None)]
    if tag in ("mi", "mn", "mo", "mtext"):
        return el.get_text()
    if tag == "msup":
        base = mathml(kids[0]) if kids else ""
        exp = mathml(kids[1]) if len(kids) > 1 else ""
        return f"{base}^({exp})"
    if tag == "msub":
        base = mathml(kids[0]) if kids else ""
        sub = mathml(kids[1]) if len(kids) > 1 else ""
        return f"{base}_({sub})"
    if tag == "mfrac":
        num = mathml(kids[0]) if kids else ""
        den = mathml(kids[1]) if len(kids) > 1 else ""
        return f"({num})/({den})"
    if tag == "msqrt":
        return "sqrt(" + "".join(mathml(k) for k in kids) + ")"
    if tag == "mroot":
        base = mathml(kids[0]) if kids else ""
        root = mathml(kids[1]) if len(kids) > 1 else ""
        return f"root({base},{root})"
    if tag == "mfenced":
        return "(" + "".join(mathml(k) for k in kids) + ")"
    if tag == "mspace":
        return " "
    if tag in ("mover", "munder", "munderover"):
        return mathml(kids[0]) if kids else ""
    if tag in ("semantics", "annotation", "annotation-xml"):
        return mathml(kids[0]) if kids and tag == "semantics" else ""
    return "".join(mathml(k) for k in kids)


def fetch(url):
    ctx = ssl._create_unverified_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        return r.read().decode("utf-8-sig")


def listing(subject, page):
    url = SUBJECTS[subject] + f"&page={page}"
    try:
        data = json.loads(fetch(url))
    except Exception as exc:
        print(f"listing {subject} p{page}: {exc}", file=sys.stderr)
        return []
    soup = BeautifulSoup(data.get("html", ""), "html.parser")
    exams, seen = [], set()
    for card in soup.select(".card"):
        node = card.select_one("[data-mcq-url]")
        if not node:
            continue
        link = node.get("data-mcq-url", "").strip()
        if not link or link in seen:
            continue
        seen.add(link)
        exams.append(
            {
                "url": link,
                "year": node.get("data-year", ""),
                "name": node.get("data-exam_name", ""),
                "total": node.get("data-total_question", ""),
                "grade": node.get("data-sub_cat", ""),
            }
        )
    return exams


def exam_questions(exam):
    soup = BeautifulSoup(fetch(exam["url"]), "html.parser")
    out = []
    for card in soup.select("#question-data .card"):
        q = card.select_one(".question-span")
        ans = card.select_one("input[name=answer]")
        if q:
            for node in q.select("math"):
                node.replace_with(mathml(node))
        if not q or not ans:
            continue
        options = {}
        for opt in card.select("[data-option_value]"):
            options[opt.get("data-option_value")] = opt.get_text(" ", strip=True)
        tags = [a.get_text(" ", strip=True) for a in card.select(".tag-div a")]
        topics = [t for t in tags if t and t not in TAGS and "বোর্ড" not in t]
        board_tag = next((t for t in tags if "বোর্ড" in t), "")
        qlink = next(
            (a.get("href", "").strip() for a in card.select("a") if "/mcq/" in a.get("href", "")),
            "",
        )
        out.append(
            {
                "question": q.get_text(" ", strip=True),
                "options": [re.sub(r"\s+", " ", options.get(str(i), "")).strip() for i in range(1, 5)],
                "answer": ans.get("value", ""),
                "board": board_tag,
                "topic": topics[-1] if topics else "",
                "url": qlink,
            }
        )
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for subject in SUBJECTS:
        exams, seen, empty = [], set(), 0
        for page in range(1, 31):
            batch = listing(subject, page)
            fresh = [e for e in batch if e["url"] not in seen]
            if not fresh:
                empty += 1
                if empty >= 2:
                    break
                continue
            empty = 0
            for e in fresh:
                seen.add(e["url"])
                exams.append(e)
            if all(int(e["year"] or 0) < 2024 for e in batch):
                break
        exams = [e for e in exams if int(e["year"] or 0) >= 2025]
        rows = []
        for n, exam in enumerate(exams, 1):
            qs = exam_questions(exam)
            for q in qs:
                q.update({"year": exam["year"], "exam": exam["name"], "total": exam["total"]})
            rows.extend(qs)
            print(f"{subject} {n}/{len(exams)} {exam['year']} {exam['name']}: {len(qs)}", flush=True)
        path = OUT / f"satt_{subject}.json"
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {path} ({len(rows)} questions)")


if __name__ == "__main__":
    main()

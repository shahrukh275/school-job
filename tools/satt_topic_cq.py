"""Collect chapter-tagged CQ sets from Satt topic pages.

The board-paper pages only expose a handful of years. Satt's topic pages keep
the same questions grouped by NCTB topic and expose a worked answer for every
sub-part, which is exactly what the chapter-wise question banks need.
"""
import json
import re
import sys
import urllib.parse
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from satt_cq_scrape import fetch, parse_answers, parse_paper

ROOT = Path(__file__).resolve().parents[1]
SUBJECT_PAGES = {
    "g": "https://sattacademy.com/all-written/%E0%A6%97%E0%A6%A3%E0%A6%BF%E0%A6%A4-71124",
    "h": "https://sattacademy.com/all-written/%E0%A6%89%E0%A6%9A%E0%A7%8D%E0%A6%9A%E0%A6%A4%E0%A6%B0-%E0%A6%97%E0%A6%A3%E0%A6%BF%E0%A6%A4-91991",
}

# Topic text -> chapter. Explicit is safer than keyword guessing for geometry.
TOPIC_CHAPTER = {
    "g": {
        "বাস্তব সংখ্যা": 1, "মূলদ ও অমূলদ": 1,
        "সেট": 2, "সেট ও ফাংশন": 2, "অন্বয়": 2, "ফাংশন": 2,
        "বীজগাণিতিক রাশি": 3, "বর্গ সংবলিত": 3, "ঘন সংবলিত": 3,
        "সূচক": 4, "লগারিদম": 4, "সূচক ও লগারিদম": 4,
        "এক চলকবিশিষ্ট সমীকরণ": 5, "দ্বিঘাত সমীকরণ": 5,
        "রেখা": 6, "কোণ": 6, "ত্রিভুজ": 6,
        "ব্যবহারিক জ্যামিতি": 7, "অঙ্কন": 7, "সম্পাদ্য": 7,
        "বৃত্ত": 8, "বৃত্তচাপ": 8, "জ্যা": 8, "স্পর্শক": 8,
        "ত্রিকোণমিতিক অনুপাত": 9, "ত্রিকোণমিতি": 9,
        "দূরত্ব ও উচ্চতা": 10, "উচ্চতা": 10,
        "অনুপাত": 11, "সমানুপাত": 11,
        "সহসমীকরণ": 12, "দুই চলক": 12,
        "ধারা": 13, "অনুক্রম": 13, "সসীম ধারা": 13,
        "সদৃশতা": 14, "প্রতিসমতা": 14,
        "ক্ষেত্রফল": 15,
        "পরিমিতি": 16, "পরিমাপ": 16, "ঘনবস্তু": 16,
        "পরিসংখ্যান": 17, "সম্ভাবনা": 17,
    },
    "h": {
        "সেট": 1, "ফাংশন": 1, "অন্বয়": 1,
        "বীজগাণিতিক রাশি": 2, "বহুপদী": 2, "আংশিক ভগ্নাংশ": 2,
        "পিথাগোরাস": 3, "ত্রিভুজের ক্ষেত্রফল": 3,
        "জ্যামিতিক অঙ্কন": 4, "অঙ্কন": 4, "সম্পাদ্য": 4,
        "সমীকরণ": 5, "দ্বিঘাত": 5,
        "অসমতা": 6,
        "ধারা": 7, "অসীম ধারা": 7, "অনুক্রম": 7,
        "ত্রিকোণমিতি": 8, "ত্রিকোণমিতিক": 8,
        "সূচক": 9, "লগারিদম": 9,
        "দ্বিপদী": 10, "দ্বিপদী বিস্তৃতি": 10,
        "সরলরেখা": 11, "স্থানাঙ্ক": 11,
        "ভেক্টর": 12,
        "ঘন জ্যামিতি": 13, "ঘনবস্তু": 13,
        "সম্ভাবনা": 14,
    },
}


def topic_urls(subject, pages=2):
    base = SUBJECT_PAGES[subject]
    urls = []
    for page in range(1, pages + 1):
        url = base if page == 1 else f"{base}?page={page}"
        html = fetch(url)
        soup = BeautifulSoup(html, "html.parser")
        for a in soup.select('a[href*="/all-written/"]'):
            text = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
            href = a["href"]
            if not text or text.startswith("CQ:") or "?" in href:
                continue
            if text in ("গণিত", "উচ্চতর গণিত"):
                continue
            if href not in urls:
                urls.append(href)
    return urls


def chapter_for(subject, topics, stem):
    table = TOPIC_CHAPTER[subject]
    joined = " ".join(topics)
    for key, ch in sorted(table.items(), key=lambda kv: -len(kv[0])):
        if key in joined:
            return ch
    return None


def main():
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    per_topic = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    rows, seen = [], set()
    for subject in ("g", "h"):
        urls = topic_urls(subject, pages)
        print(subject, "topics", len(urls), file=sys.stderr)
        for url in urls:
            topic = urllib.parse.unquote(url.rsplit("/", 1)[-1]).rsplit("-", 1)[0]
            try:
                paper = parse_paper(fetch(url), url)
            except Exception as e:
                print("PAPER ERR", url, e, file=sys.stderr)
                continue
            for item in paper[:per_topic]:
                ch = chapter_for(subject, item["topics"] or [topic], item["stem"])
                if not ch:
                    continue
                key = re.sub(r"\s+", "", item["stem"])
                if (subject, ch, key) in seen:
                    continue
                try:
                    answers = parse_answers(fetch(item["qurl"]), len(item["parts"]))
                except Exception as e:
                    print("ANS ERR", item["qurl"], e, file=sys.stderr)
                    continue
                if len(answers) < len(item["parts"]):
                    continue
                if any(len(a) < 25 or "Add Explanation" in a for a in answers):
                    continue
                seen.add((subject, ch, key))
                item.update(subject=subject, chapter=ch, answers=answers, topic=topic)
                rows.append(item)
            print("TOPIC", subject, topic, len(rows), file=sys.stderr)
    out = ROOT / "src" / "board" / "satt_topic_cq.json"
    json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
    print("TOTAL", len(rows), out)


if __name__ == "__main__":
    main()

"""Shared builder for Satt Academy board-MCQ bank books."""

import json
import re
import unicodedata
from pathlib import Path

LETTER = {"1": "ক", "2": "খ", "3": "গ", "4": "ঘ"}


def clean(text):
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    text = text.replace("|", "।")
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    for _ in range(3):
        text = re.sub(r"\^\(([^()]*)\)", r"<sup>\1</sup>", text)
    text = text.replace("sqrt(", "√(")
    return text


def block(q, n):
    opts = [clean(o) or "—" for o in (q.get("options") or [])][:4]
    while len(opts) < 4:
        opts.append("—")
    ans = str(q.get("answer", ""))
    letter = LETTER.get(ans, "?")
    correct = opts[int(ans) - 1] if ans in "1234" else ""
    lines = [
        f"QNO|{n}",
        f"MCQ|{clean(q.get('question'))}",
        "OPT|" + "|".join(f"{LETTER[str(i)]}) {o}" for i, o in enumerate(opts, 1)),
        f"COR|{letter}",
        f"EXP|সঠিক উত্তর: ({letter}) {correct}। উৎস: {clean(q.get('board'))}।",
        f"META|উৎস: Satt Academy|বছর: {q.get('year','')}|বোর্ড: {clean(q.get('board'))}|ধরন: বহুনির্বাচনি",
    ]
    return "\n".join(lines)


def chapter(no, title, en, formulas, questions):
    seen, picked = set(), []
    for q in questions:
        key = clean(q.get("question"))
        if key and key not in seen:
            seen.add(key)
            picked.append(q)
    body = [f"H3|অধ্যায় {no} — {title}"]
    body += [f"FS|{f}" for f in formulas]
    body += ["P|নিচের প্রশ্নগুলো এসএসসি বোর্ড পরীক্ষায় আসা বহুনির্বাচনি প্রশ্ন। প্রতিটি প্রশ্নের সঠিক উত্তর সবশেষে দেওয়া আছে।"]
    for i, q in enumerate(picked, 1):
        body.append(block(q, i))
    return dict(
        no=no,
        title=title,
        en=en,
        intro=f"{title} অধ্যায়ের বোর্ড বহুনির্বাচনি প্রশ্নের সংকলন—{len(picked)}টি প্রশ্ন।",
        topics=[(str(no), title, ["বোর্ড MCQ"])],
        exam_topics="",
        part2="",
        part3="",
        part4="\n".join(body),
        part5="",
        revision=dict(defs=[], formulas=formulas, rules=[], mistakes=[], notes=[]),
        bank=True,
    )


def load(name):
    path = Path(__file__).resolve().parent.parent / "data" / "board" / name
    return json.loads(path.read_text(encoding="utf-8"))


def group(rows, mapping):
    out = {}
    for q in rows:
        no = mapping.get(unicodedata.normalize("NFC", str(q.get("topic") or "")))
        if no:
            out.setdefault(no, []).append(q)
    return out

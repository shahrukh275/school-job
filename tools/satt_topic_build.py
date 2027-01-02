"""Turn chapter-tagged Satt topic CQ rows into book DSL blocks."""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "content"))
sys.path.insert(0, str(ROOT / "tools"))
from satt_cq_build import split_steps  # noqa: E402


def _norm(s):
    return re.sub(r"\s+", "", s)


def dsl_for(rows):
    blocks = {}
    existing = json.load(open(ROOT / "src" / "board" / "satt_cq.json"))
    seen = {_norm(r["stem"]) for r in existing}
    for r in rows:
        stem = re.sub(r"\s+", " ", r["stem"]).strip()
        if not stem or not r.get("board") or not r.get("year"):
            continue
        if stem.startswith("সংক্ষিপ্ত প্রশ্ন"):
            continue
        if _norm(stem) in seen:
            continue
        seen.add(_norm(stem))
        lines = [f"QB|{r['board']} বোর্ড {r['year']}||{html.escape(stem).replace('&amp;', '&')}"]
        for part, ans in zip(r["parts"], r["answers"]):
            q = re.sub(r"\s+", " ", part["q"]).strip()
            q = re.sub(r"^\(\S+\)\s*", "", q)
            lines.append(f"SUB|{part['label']}|{html.escape(q).replace('&amp;', '&')}")
            for s in split_steps(ans):
                lines.append(f"S|{html.escape(s).replace('&amp;', '&')}")
        blocks.setdefault((r["subject"], r["chapter"]), []).append("\n".join(lines))
    return {k: "\n\n".join(v) for k, v in blocks.items()}


def main():
    rows = json.load(open(ROOT / "src" / "board" / "satt_topic_cq.json"))
    blocks = dsl_for(rows)
    out = ['"""Board CQ blocks collected from Satt topic pages."""', "", "EXTRA = {"]
    for (subj, ch), text in sorted(blocks.items()):
        out.append(f"    ({subj!r}, {ch}): r'''{text}''',")
    out.append("}")
    (ROOT / "content" / "board_satt_topic.py").write_text("\n".join(out) + "\n")
    print("blocks", sum(len(v.split("QB|")) - 1 for v in blocks.values()), "chapters", len(blocks))


if __name__ == "__main__":
    main()

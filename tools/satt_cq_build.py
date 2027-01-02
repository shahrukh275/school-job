"""Turn the scraped Satt CQ rows into book DSL blocks.

Only CQ sets whose every sub-part has a real worked answer are emitted. Satt
leaves many answer boxes empty; adding those would give the reader a question
without a solution, so they stay out until a solution is available.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "content"))
from satt_map import G, H, classify_text, pick  # noqa: E402


def clean_tex(s):
    s = s.replace("\u00a0", " ")
    s = s.replace("\\left", "").replace("\\right", "")
    s = s.replace("\\,", " ").replace("\\;", " ").replace("\\!", "").replace("\\ ", " ")
    s = s.replace("\\[", "\n").replace("\\]", "\n")
    s = s.replace("\\(", "").replace("\\)", "")
    s = s.replace("\\begin{aligned}", "\n").replace("\\end{aligned}", "\n")
    s = s.replace("\\begin{array}{l}", "\n").replace("\\end{array}", "\n")
    s = re.sub(r"\\(?:text|mathrm|mathbf|operatorname|boxed|overline|underline)\s*\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\vec\s*\{([^{}]*)\}", r"\1⃗", s)
    for _ in range(3):
        s = re.sub(r"\\(?:d?frac)\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", s)
        s = re.sub(r"\\sqrt\s*\{([^{}]*)\}", r"√(\1)", s)
    reps = {
        r"\times": "×", r"\div": "÷", r"\cdot": "·", r"\pm": "±",
        r"\le": "≤", r"\leq": "≤", r"\ge": "≥", r"\geq": "≥",
        r"\ne": "≠", r"\neq": "≠", r"\approx": "≈", r"\equiv": "≡",
        r"\pi": "π", r"\theta": "θ", r"\alpha": "α", r"\beta": "β",
        r"\gamma": "γ", r"\lambda": "λ", r"\mu": "μ", r"\Sigma": "Σ",
        r"\sum": "Σ", r"\int": "∫", r"\infty": "∞", r"\angle": "∠",
        r"\triangle": "△", r"\parallel": "∥", r"\perp": "⊥",
        r"\sim": "∼", r"\cong": "≅", r"\Rightarrow": "⇒", r"\rightarrow": "→",
        r"\therefore": "∴", r"\because": "∵", r"\in": "∈", r"\notin": "∉",
        r"\cup": "∪", r"\cap": "∩", r"\subset": "⊂", r"\supset": "⊃",
        r"\emptyset": "∅", r"\varnothing": "∅", r"\degree": "°",
        r"\circ": "°", r"\log": "log", r"\ln": "ln", r"\sin": "sin",
        r"\cos": "cos", r"\tan": "tan", r"\cot": "cot", r"\sec": "sec",
        r"\csc": "cosec", r"\max": "max", r"\min": "min",
        r"\quad": " ", r"\qquad": " ", r"\overline": "", r"\vec": "",
        r"\mathrm": "", r"\mathbf": "", r"\text": "", r"\operatorname": "",
        r"\boxed": "", r"\displaystyle": "", r"\limits": "",
    }
    for a, b in reps.items():
        s = s.replace(a, b)
    s = s.replace("^\\circ", "°").replace("^{\\circ}", "°")
    s = re.sub(r"\\(?:left|right|big|Big|bigg|Bigg)[.()\[\]|]", "", s)
    s = s.replace("\\{", "{").replace("\\}", "}")
    s = re.sub(r"\\[a-zA-Z]+\*?", "", s)
    s = s.replace("&", " ").replace("\\\\", "\n")
    s = s.replace("$", "").replace("\\", "")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    return s.strip()


def split_steps(text):
    text = clean_tex(text)
    text = re.sub(r"^\s*উত্তর\s*[ঃ:]\s*", "", text)
    text = text.replace("Satt AI", "")
    out = []
    for line in text.splitlines():
        line = line.strip(" ।;")
        if not line:
            continue
        # Long prose/equation lines are split at sentence ends, not mid-formula.
        if len(line) > 260 and "।" in line:
            parts = re.split(r"(?<=।)\s+", line)
        else:
            parts = [line]
        for p in parts:
            p = p.strip()
            if p:
                out.append(p)
    return out


def dsl_for(rows):
    blocks = {}
    seen = set()
    for r in rows:
        subj = r["subject"]
        table = H if subj == "h" else G
        ch = pick(r["topics"], table) or classify_text(r["stem"] + " " + " ".join(p["q"] for p in r["parts"]), subj)
        if not ch:
            continue
        key = re.sub(r"\s+", "", r["stem"])
        if (subj, ch, key) in seen:
            continue
        seen.add((subj, ch, key))
        lines = []
        board = r["board"] or "সকল"
        head = f"{board} বোর্ড {r['year']}"
        stem = re.sub(r"\s+", " ", r["stem"]).strip()
        stem = html.escape(stem).replace("&amp;", "&")
        lines.append(f"QB|{head}||{stem}")
        for part, ans in zip(r["parts"], r["answers"]):
            q = re.sub(r"\s+", " ", part["q"]).strip()
            q = html.escape(q).replace("&amp;", "&")
            lines.append(f"SUB|{part['label']}|{q}")
            for s in split_steps(ans):
                s = html.escape(s).replace("&amp;", "&")
                lines.append(f"S|{s}")
        blocks.setdefault((subj, ch), []).append("\n".join(lines))
    return {k: "\n\n".join(v) for k, v in blocks.items()}


def main():
    rows = json.load(open(ROOT / "src/board/satt_cq.json"))
    full = [r for r in rows if all(len(a) > 40 and "Add Explanation" not in a for a in r["answers"])]
    blocks = dsl_for(full)
    out = ['"""Board CQ blocks generated from Satt Academy public CQ pages."""', "", "EXTRA = {"]
    for (subj, ch), text in sorted(blocks.items()):
        out.append(f"    ({subj!r}, {ch}): r'''{text}''',")
    out.append("}")
    (ROOT / "content" / "board_satt_cq.py").write_text("\n".join(out) + "\n")
    print("full rows", len(full), "chapters", len(blocks), "blocks", sum(len(v) for v in blocks.values()))


if __name__ == "__main__":
    main()

"""Print board-question coverage tables from the assembled chapter blocks."""
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "content"))

import gmath  # noqa: E402
import hmath  # noqa: E402

BOARDS = ["ঢাকা", "রাজশাহী", "কুমিল্লা", "যশোর", "চট্টগ্রাম", "সিলেট", "বরিশাল", "দিনাজপুর", "ময়মনসিংহ", "সমন্বিত"]


def norm(board):
    board = board.strip().replace("ময়", "ময়")
    return "সমন্বিত" if board in ("সকল", "সমন্বিত") else board


def counts():
    counter = collections.Counter()
    for key, book in (("g", gmath), ("h", hmath)):
        for ch in book.chapters:
            text = ch.get("part5", "")
            for match in re.finditer(r"MCQ\|(.*?)META\|([^\n]*)", text, re.S):
                meta = match.group(2)
                board = re.search(r"বোর্ড[:ঃ]\s*([^|\n]+)", meta)
                year = re.search(r"বছর[:ঃ]\s*([0-9]{4})", meta)
                if board and year:
                    counter[(key, int(year.group(1)), norm(board.group(1)), "M")] += 1
            for line in text.splitlines():
                if line.startswith("QB|"):
                    parts = line.split("|")
                    if len(parts) > 2:
                        found = re.search(r"([\u0980-\u09E5]+)\s*(?:বোর্ড)?.*?([0-9]{4})", parts[1])
                        if found:
                            counter[(key, int(found.group(2)), norm(found.group(1)), "C")] += 1
    return counter


def table(counter, key):
    out = ['<table class="tb cov"><thead><tr><th>বছর</th>' + "".join(f"<th>{b}</th>" for b in BOARDS) + "</tr></thead><tbody>"]
    for year in range(2026, 2014, -1):
        if key == "g" and year == 2021:
            out.append('<tr><td><b>2021</b></td><td colspan="10">করোনাকালে এসএসসি পরীক্ষা হয়নি</td></tr>')
            continue
        cells = []
        for board in BOARDS:
            m = counter[(key, year, board, "M")]
            c = counter[(key, year, board, "C")]
            cells.append("—" if not (m or c) else (f"M{m}" if m else "") + ("·" if m and c else "") + (f"C{c}" if c else ""))
        if any(cell != "—" for cell in cells):
            out.append(f"<tr><td><b>{year}</b></td>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
    out.append("</tbody></table>")
    return "\n".join(out)


if __name__ == "__main__":
    data = counts()
    print(table(data, "g"))
    print("@@@")
    print(table(data, "h"))
    print("@@@")
    print("general total:", sum(v for k, v in data.items() if k[0] == "g"))
    print("higher total:", sum(v for k, v in data.items() if k[0] == "h"))

"""Board/year coverage table for the front matter."""
import collections
import re

BOARDS = ["ঢাকা", "রাজশাহী", "কুমিল্লা", "যশোর", "চট্টগ্রাম", "সিলেট", "বরিশাল", "দিনাজপুর", "ময়মনসিংহ", "সমন্বিত"]


def _board(name):
    name = name.strip()
    if name in ("সকল", "সমন্বিত"):
        return "সমন্বিত"
    return name.replace("ময়", "ময়")


def _counts(chapters):
    counter = collections.Counter()
    for ch in chapters:
        text = ch.get("part5", "")
        for match in re.finditer(r"MCQ\|(.*?)META\|([^\n]*)", text, re.S):
            meta = match.group(2)
            board = re.search(r"বোর্ড[:ঃ]\s*([^|\n]+)", meta)
            year = re.search(r"বছর[:ঃ]\s*([0-9]{4})", meta)
            if board and year:
                counter[(int(year.group(1)), _board(board.group(1)), "M")] += 1
        for line in text.splitlines():
            if not line.startswith("QB|"):
                continue
            parts = line.split("|")
            if len(parts) < 3:
                continue
            found = re.search(r"([\u0980-\u09E5]+)\s*(?:বোর্ড)?.*?([0-9]{4})", parts[1])
            if found:
                counter[(int(found.group(2)), _board(found.group(1)), "C")] += 1
    return counter


def html(chapters, higher=False):
    counter = _counts(chapters)
    rows = []
    for year in range(2026, 2014, -1):
        cells = []
        for board in BOARDS:
            m = counter[(year, board, "M")]
            c = counter[(year, board, "C")]
            cells.append("—" if not (m or c) else (f"M{m}" if m else "") + ("·" if m and c else "") + (f"C{c}" if c else ""))
        if any(cell != "—" for cell in cells):
            rows.append(f"<tr><td><b>{year}</b></td>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
    total_m = sum(v for (y, b, t), v in counter.items() if t == "M")
    total_c = sum(v for (y, b, t), v in counter.items() if t == "C")
    head = "".join(f"<th>{b}</th>" for b in BOARDS)
    return (
        '<h2>বোর্ড ও বছরভিত্তিক কভারেজ</h2>\n'
        '<p>নিচের সারণিতে দেখা যায় কোন বোর্ডের কোন বছরের প্রশ্ন এই বইয়ে আছে। '
        'M = বহুনির্বাচনি (MCQ), C = সৃজনশীল (CQ); যেমন M15·C4 অর্থ ১৫টি MCQ ও ৪টি CQ। '
        'প্রতিটি প্রশ্ন সংশ্লিষ্ট অধ্যায়ের শেষে রাখা হয়েছে, তাই একই বছরের প্রশ্ন বিভিন্ন অধ্যায়ে ছড়িয়ে থাকতে পারে।</p>\n'
        f'<table class="tb cov"><thead><tr><th>বছর</th>{head}</tr></thead><tbody>' + "".join(rows) + "</tbody></table>\n"
        f'<p class="small">মোট: {total_m}টি MCQ ও {total_c}টি CQ। ২০২১ সালে কোভিড-১৯ মহামারির কারণে এসএসসি পরীক্ষা হয়নি; '
        + ('উচ্চতর গণিতের বর্তমান সিলেবাস ২০২৩ সালে চালু হওয়ায় ২০২৩–২০২৬ সালের বোর্ড প্রশ্ন সংকলিত হয়েছে।' if higher else 'সে বছরের কোনো বোর্ড প্রশ্ন নেই। ২০১৫–২০১৭ ও ২০১৮ সালের প্রশ্নের যেসব সেট উন্মুক্তভাবে পাওয়া গেছে, সেগুলোই সংকলিত।') + '</p>\n'
    )

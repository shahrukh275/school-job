"""Per-chapter board-question summary inserted before part 5."""
import collections
import re


def _counts(text):
    mcq = collections.Counter()
    cq = collections.Counter()
    for match in re.finditer(r"MCQ\|(.*?)META\|([^\n]*)", text, re.S):
        meta = match.group(2)
        year = re.search(r"বছর[:ঃ]\s*([0-9]{4})", meta)
        if year:
            mcq[int(year.group(1))] += 1
    for line in text.splitlines():
        if not line.startswith("QB|"):
            continue
        parts = line.split("|")
        if len(parts) < 3:
            continue
        found = re.search(r"([\u0980-\u09E5]+)\s*(?:বোর্ড)?.*?([0-9]{4})", parts[1])
        if found:
            cq[int(found.group(2))] += 1
    return mcq, cq


def note(text):
    mcq, cq = _counts(text)
    if not mcq and not cq:
        return ""
    parts = []
    for year in sorted(set(mcq) | set(cq), reverse=True):
        bits = []
        if mcq[year]:
            bits.append(f"{mcq[year]}টি MCQ")
        if cq[year]:
            bits.append(f"{cq[year]}টি CQ")
        parts.append(f"{year}: " + " ও ".join(bits))
    total = f"মোট {sum(mcq.values())}টি MCQ ও {sum(cq.values())}টি CQ"
    return "NOTE|এই অধ্যায়ে বোর্ড প্রশ্নের সারসংক্ষেপ—" + total + "। বছরভিত্তিক: " + "; ".join(parts) + "।\n"

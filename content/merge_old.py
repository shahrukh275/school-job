"""Guards against dropping textbook questions when a chapter is rewritten.

A rewritten chapter must add to the old one, never silently lose questions, so
every QB block from the previous version whose question text does not appear in
the new version is appended back.
"""


def _blocks(text):
    out, cur = [], []
    for line in text.splitlines():
        if line.startswith(("QB|", "EX|", "H3|")):
            if cur:
                out.append(cur)
            cur = [line]
        elif cur:
            cur.append(line)
    if cur:
        out.append(cur)
    return out


def keep_old(old, new):
    kept = []
    for b in _blocks(old):
        if not b[0].startswith("QB|"):
            continue
        question = b[0].split("|")[-1].strip()
        if question and question in new:
            continue
        kept.append("\n".join(b))
    return ("\n" if kept else "") + "\n".join(kept)

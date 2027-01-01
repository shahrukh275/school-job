"""Helpers for aligning the generated books to the NCTB 2027 chapter order.

The content modules were written chapter-by-chapter over several passes, so
their internal section numbers follow the module filename, not the printed
textbook.  Renumbering and splitting happen here at assembly time so the
source files keep a single, stable identity.
"""

import re

BN = "0123456789"
_BN2EN = {b: str(i) for i, b in enumerate(BN)}


def to_bn(text):
    return "".join(BN[int(d)] if d.isdigit() else d for d in str(text))


def _en(text):
    return "".join(_BN2EN.get(ch, ch) for ch in text)


def _num_style(tok, template):
    """Return ``template`` written in the same digit script as ``tok``."""
    return to_bn(template) if any(c in BN for c in tok) else template


def build_map(pairs):
    """Map ``old -> new`` section tokens in both ASCII and Bengali digits."""
    out = {}
    for old, new in pairs:
        out[old] = new
        out[to_bn(old)] = to_bn(new)
    return out


_RE_H3 = re.compile(r"(?m)^(H3|H4)\|(\d+\.\d+|\d+|[0-9]+(?:\.[0-9]+)?)(\.?[ \u2014-]?)")
_RE_EX = re.compile(r"(অনুশীলনী(?:[ -]|\u2011)?)(\d+\.\d+|\d+|[0-9]+(?:\.[0-9]+)?)")
_RE_TOPIC = re.compile(r"(টপিক:\s*)(\d+\.\d+|\d+|[0-9]+(?:\.[0-9]+)?)")
_RE_PART = re.compile(r"(অংশ[- ])(\d+|[0-9]+)")


def _map_tok(tok, mapping):
    if tok in mapping:
        return mapping[tok]
    if tok.endswith(".") and tok[:-1] in mapping:
        return mapping[tok[:-1]] + "."
    # Fall back to the major section when only a sub-number was supplied.
    major = tok.split(".")[0]
    if major in mapping:
        return mapping[major]
    return tok


def renumber_labels(text, mapping):
    """Rewrite section labels in DSL text according to ``mapping``."""
    def h3(m):
        return f"{m.group(1)}|{_map_tok(m.group(2), mapping)}{m.group(3)}"

    def ex(m):
        tok = m.group(2)
        new = _map_tok(tok, mapping)
        if any(c in BN for c in tok) and not any(c in BN for c in new):
            new = to_bn(new)
        return m.group(1) + new

    def topic(m):
        tok = m.group(2)
        new = _map_tok(tok, mapping)
        if any(c in BN for c in tok) and not any(c in BN for c in new):
            new = to_bn(new)
        return m.group(1) + new

    text = _RE_H3.sub(h3, text)
    text = _RE_EX.sub(ex, text)
    text = _RE_TOPIC.sub(topic, text)
    return text


def renumber_chapter(ch, old, new):
    """Renumber every section label of a chapter from ``old`` to ``new``."""
    if old == new:
        return ch
    pairs = []
    for i in range(1, 10):
        pairs.append((f"{old}.{i}", f"{new}.{i}"))
    pairs.append((str(old), str(new)))
    mapping = build_map(pairs)
    for key in ("part2", "part3", "part4", "part5"):
        ch[key] = renumber_labels(ch.get(key, ""), mapping)
    topics = []
    for num, title, subs in ch.get("topics", []):
        topics.append((_num_style(num, _map_tok(num, mapping)), title, subs))
    ch["topics"] = topics
    return ch


def sections(text):
    """Split DSL text into ``[(heading_line, body), ...]`` on H3 headings."""
    out, head, body = [], None, []
    for line in text.splitlines():
        if line.startswith("H3|"):
            if head is not None:
                out.append((head, "\n".join(body)))
            head, body = line, []
        elif head is None:
            if line.strip():
                head, body = "", [line]
        else:
            body.append(line)
    if head is not None:
        out.append((head, "\n".join(body)))
    return [(h, b) for h, b in out if h]


def pick_sections(text, keep):
    """Keep only the H3 sections selected by ``keep(index, heading)``."""
    return "\n".join(f"{h}\n{b}".rstrip() for i, (h, b) in enumerate(sections(text)) if keep(i, h))


def replace_heading(text, index, new_heading):
    parts = sections(text)
    if index >= len(parts):
        return text
    head, body = parts[index]
    parts[index] = (f"H3|{new_heading}", body)
    return "\n".join(f"{h}\n{b}".rstrip() for h, b in parts)


def _blocks(text):
    """Split DSL text into sections and the question blocks inside them."""
    groups, cur, block = [], None, None
    for line in text.splitlines():
        if line.startswith("H3|"):
            if block:
                cur["blocks"].append(block)
                block = None
            cur = {"head": line, "pre": [], "blocks": []}
            groups.append(cur)
        elif line.startswith(("QB|", "MCQ|")):
            if block:
                cur["blocks"].append(block)
            block = [line]
        elif block is not None:
            block.append(line)
        elif cur is not None:
            cur["pre"].append(line)
    if block and cur is not None:
        cur["blocks"].append(block)
    return groups


def filter_blocks(text, keep, chapters=("A", "B")):
    """Split question blocks between two chapters using ``keep(block_text)``.

    Standalone prose (tips, SRC notes) is copied into both chapters so no
    explanatory material disappears.
    """
    out = {c: [] for c in chapters}
    for grp in _blocks(text):
        split = {c: [] for c in chapters}
        for block in grp["blocks"]:
            split[keep("\n".join(block))].append(block)
        for c in chapters:
            if not split[c] and grp["blocks"]:
                continue
            lines = [grp["head"]] + grp["pre"]
            for block in split[c]:
                lines += block
            out[c].append("\n".join(lines).rstrip())
    return {c: "\n\n".join(out[c]) for c in chapters}


def drop_blocks(text, drop):
    """Remove question blocks for which ``drop(block_text)`` is true."""
    groups = _blocks(text)
    out = []
    for grp in groups:
        if not grp["blocks"]:
            out.append("\n".join([grp["head"]] + grp["pre"]).rstrip())
            continue
        kept = [b for b in grp["blocks"] if not drop("\n".join(b))]
        if not kept:
            continue
        lines = [grp["head"]] + grp["pre"]
        for b in kept:
            lines += b
        out.append("\n".join(lines).rstrip())
    return "\n\n".join(out)

"""Extract mixed Bengali/ASCII text from legacy SutonnyMJ board-question PDFs.

The PDFs set Bengali in legacy ASCII fonts while keeping mathematical variables
in a separate Latin font. Converting the whole page with a Bijoy table mangles
the variables, so conversion is applied span by span and only to the Bengali
font subsets.
"""

from __future__ import annotations

import sys

import pymupdf
from bijoy_unicode import to_unicode

BENGALI_FONTS = {
    "CIDFont+F1",
    "CIDFont+F2",
    "CIDFont+F3",
    "CIDFont+F5",
    "CIDFont+F6",
    "CIDFont+F7",
    "CIDFont+F8",
    "CIDFont+F9",
    "CIDFont+F10",
    "CIDFont+F11",
    "CIDFont+F12",
    "CIDFont+F13",
    "Sunetra",
    "SutonnyMJ",
    "SutonnyMJ,Bold",
    "alfatahprosnaHK",
    "Saroda",
    "Saroda,Bold",
}


def _has_bengali(text: str) -> bool:
    return any("\u0980" <= ch <= "\u09ff" for ch in text)


def page_text(page: pymupdf.Page) -> str:
    lines: list[str] = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            parts: list[str] = []
            for span in line["spans"]:
                text = span["text"]
                if span["font"] in BENGALI_FONTS and not _has_bengali(text):
                    text = to_unicode(text)
                parts.append(text)
            lines.append("".join(parts))
    return "\n".join(lines)


def extract(path: str, first: int = 0, last: int | None = None) -> str:
    doc = pymupdf.open(path)
    end = len(doc) if last is None else min(last, len(doc))
    pages = [f"--- PAGE {i + 1}\n{page_text(doc[i])}" for i in range(first, end)]
    return "\n\n".join(pages)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: legacy_pdf.py FILE [FIRST_PAGE] [LAST_PAGE]")
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    last = int(sys.argv[3]) if len(sys.argv) > 3 else None
    print(extract(sys.argv[1], first, last))

"""NCTB 2027 chapter 6 — রেখা, কোণ ও ত্রিভুজ.

The 2023 Dhaka/Rajshahi board questions bundled with this module are circle
theorem questions; they now belong to chapter 8 (বৃত্ত), so they are removed
here and re-attached in ``g_britto``.
"""

from align import pick_sections
import g10

CH = dict(g10.CH)
CH["part5"] = pick_sections(CH["part5"], lambda i, h: "বৃত্ত" not in h)

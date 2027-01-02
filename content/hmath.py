import importlib

from align import renumber_chapter
from exam_blocks import BLOCKS as EXAM_BLOCKS
from board_mcq import EXTRA as _BM
from board_2026 import EXTRA as _B26
from board_2025 import EXTRA as _B25
from board_2025_higher_cq import BLOCKS as _B25HCQ
from board_2025_higher_more import BLOCKS as _B25HM
from board_2025_higher_mcq import EXTRA as _B25HMCQ
from board_2024 import EXTRA as _B24
from front import FRONT_COMMON
from coverage_table import html as _coverage_html
from board_summary import note as _board_note
from alt_guide import build as _build_alt, HIGHER as _ALT_RAW
_ALT = _build_alt(_ALT_RAW)
from board_satt_mcq import EXTRA as _SATT
from board_mym_extra import EXTRA_H as _MYMH
from board_satt_missing import EXTRA_H2 as _SATT2
from board_satt_cq import EXTRA as _SCQ
from board_satt_topic import EXTRA as _STCQ

# NCTB 2027 printed order for উচ্চতর গণিত (14 chapters).
ORDER = [
    ("h01", 1, "সেট ও ফাংশন"),
    ("h_algebra", 2, "বীজগাণিতিক রাশি"),
    ("h05", 3, "পিথাগোরাসের উপপাদ্যের বিস্তৃতি"),
    ("h12", 4, "জ্যামিতিক অঙ্কন"),
    ("h14", 5, "সমীকরণ"),
    ("h03", 6, "অসমতা"),
    ("h09", 7, "অসীম ধারা"),
    ("h07", 8, "ত্রিকোণমিতি"),
    ("h04", 9, "সূচকীয় ও লগারিদমীয় ফাংশন"),
    ("h08", 10, "দ্বিপদী বিস্তৃতি"),
    ("h06", 11, "স্থানাঙ্ক জ্যামিতি"),
    ("h10", 12, "সমতলীয় ভেক্টর"),
    ("h13", 13, "ঘন জ্যামিতি"),
    ("h11", 14, "সম্ভাবনা"),
]

chapters = []
for mod_name, no, title in ORDER:
    mod = importlib.import_module(mod_name)
    ch = mod.CH
    old = ch["no"]
    if not getattr(mod, "ALIGNED", False):
        ch["part5"] = ch["part5"] + EXAM_BLOCKS.get(("h", old), "")
        ch["part5"] = ch["part5"] + _BM.get(("h", old), "")
    if old != no:
        renumber_chapter(ch, old, no)
    ch["title"] = title
    ch["no"] = no
    ch["part5"] = _ALT.get(no, "") + ch.get("part5", "") + _B25HCQ.get(("h", no), "") + _B25HM.get(("h", no), "") + _B25HMCQ.get(("h", no), "") + _B26.get(("h", no), "") + _B25.get(("h", no), "") + _B24.get(("h", no), "") + (("\nH3|বোর্ড সৃজনশীল প্রশ্ন (CQ)—সমাধানসহ\n" + _SCQ.get(("h", no), "")) if _SCQ.get(("h", no), "") else "") + (("\n" + _STCQ.get(("h", no), "")) if _STCQ.get(("h", no), "") else "") + _SATT.get(("h", no), "") + _MYMH.get(no, "") + _SATT2.get(no, "")
    ch["part5"] = _board_note(ch.get("part5", "")) + ch.get("part5", "")
    chapters.append(ch)

META = dict(
    kicker="এসএসসি 2027 • উচ্চতর গণিত সিরিজ",
    title="এসএসসি উচ্চতর গণিত",
    subtitle="সম্পূর্ণ এনসিটিবি 2027 পাঠ্যবই, অনুশীলনী ও বোর্ড প্রশ্নের বিস্তারিত সমাধান",
    footer="উচ্চতর গণিত • সম্পূর্ণ প্রস্তুতি গাইড • বাংলা সংস্করণ",
    author="গণিত সম্পাদনা পর্ষদ",
    front_title="ভূমিকা ও ব্যবহারবিধি",
    front=FRONT_COMMON + _coverage_html(chapters, higher=True),
    accent="#123b4f",
    accent2="#8a3b12",
    chapters=chapters,
)

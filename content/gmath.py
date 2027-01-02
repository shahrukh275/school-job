import importlib

from align import renumber_chapter
from exam_blocks import BLOCKS as EXAM_BLOCKS
from board_mcq import EXTRA as _BM
from board_2026 import EXTRA as _B26
from board_2026_more import EXTRA as _B26M
from board_2026_cq import EXTRA as _B26CQ
from board_2025 import EXTRA as _B25
from board_2025_dhaka_cq import BLOCKS as _B25CQ
from board_2025_dhaka_mcq import EXTRA as _B25DM
from board_2024 import EXTRA as _B24
from board_2024_dhaka import EXTRA as _B24D
from board_2018_2020 import EXTRA as _B1820
from board_2017_dhaka import EXTRA as _B17D, BLOCKS as _B17CQ
from board_2016_dhaka import EXTRA as _B16D, BLOCKS as _B16CQ
from board_2015_dhaka import BLOCKS as _B15CQ, EXTRA as _B15M
from board_2018_all import BLOCKS as _B18CQ
from board_2018_mcq import EXTRA as _B18M
from front import FRONT_COMMON
from coverage_table import html as _coverage_html
from board_summary import note as _board_note
from alt_guide import build as _build_alt, GENERAL as _ALT_RAW
_ALT = _build_alt(_ALT_RAW)
from board_satt_mcq import EXTRA as _SATT
from board_mym_extra import EXTRA_G as _MYMG
from board_satt_missing import EXTRA_G2 as _SATT2
from board_satt_cq import EXTRA as _SCQ
from board_satt_topic import EXTRA as _STCQ

# NCTB 2027 printed order. Every entry is (module, official chapter no, title).
ORDER = [
    ("g01", 1, "বাস্তব সংখ্যার মৌলিক ধারণা"),
    ("g02", 2, "সেট ও ফাংশন"),
    ("g03", 3, "বীজগাণিতিক রাশি"),
    ("g04", 4, "সূচক ও লগারিদমের ধারণা"),
    ("g05", 5, "এক চলকবিশিষ্ট সমীকরণ"),
    ("g_geometry", 6, "মৌলিক জ্যামিতি: সরলরেখা, কোণ ও ত্রিভুজ"),
    ("g11", 7, "ব্যবহারিক জ্যামিতি ও অঙ্কন"),
    ("g_britto", 8, "বৃত্ত ও এর বৈশিষ্ট্য"),
    ("g_trig_ratio", 9, "ত্রিকোণমিতিক অনুপাত ও অভেদ"),
    ("g_height", 10, "উচ্চতা ও দূরত্ব"),
    ("g15", 11, "বীজগাণিতিক অনুপাত ও সমানুপাত"),
    ("g06", 12, "দুই চলকবিশিষ্ট সরল সহসমীকরণ"),
    ("g08", 13, "অনুক্রম ও সসীম ধারা"),
    ("g16", 14, "সাদৃশ্য, অনুপাত ও প্রতিসমতা"),
    ("g17", 15, "ক্ষেত্রফল সংক্রান্ত উপপাদ্য ও জ্যামিতিক অঙ্কন"),
    ("g_porimiti", 16, "পরিমিতি ও ঘনবস্তুর পরিমাপ"),
    ("g14", 17, "পরিসংখ্যান"),
]

chapters = []
for mod_name, no, title in ORDER:
    mod = importlib.import_module(mod_name)
    ch = mod.CH
    old = ch["no"]
    if not getattr(mod, "ALIGNED", False):
        ch["part5"] = ch["part5"] + EXAM_BLOCKS.get(("g", old), "")
        ch["part5"] = ch["part5"] + _BM.get(("g", old), "")
    if old != no:
        renumber_chapter(ch, old, no)
    ch["title"] = title
    ch["no"] = no
    ch["part5"] = _ALT.get(no, "") + ch.get("part5", "") + _B18M.get(("g", no), "") + _B15M.get(("g", no), "") + _B15CQ.get(("g", no), "") + _B18CQ.get(("g", no), "") + _B16CQ.get(("g", no), "") + _B17CQ.get(("g", no), "") + _B26.get(("g", no), "") + _B26M.get(("g", no), "") + _B26CQ.get(("g", no), "") + _B25.get(("g", no), "") + _B25CQ.get(("g", no), "") + _B25DM.get(("g", no), "") + _B24.get(("g", no), "") + _B24D.get(("g", no), "") + _B1820.get(("g", no), "") + _B16D.get(("g", no), "") + _B17D.get(("g", no), "") + (("\nH3|বোর্ড সৃজনশীল প্রশ্ন (CQ)—সমাধানসহ\n" + _SCQ.get(("g", no), "")) if _SCQ.get(("g", no), "") else "") + (("\n" + _STCQ.get(("g", no), "")) if _STCQ.get(("g", no), "") else "") + _SATT.get(("g", no), "") + _MYMG.get(no, "") + _SATT2.get(no, "")
    ch["part5"] = _board_note(ch.get("part5", "")) + ch.get("part5", "")
    chapters.append(ch)

META = dict(
    kicker="এসএসসি 2027 • গণিত সিরিজ",
    title="এসএসসি সাধারণ গণিত",
    subtitle="সম্পূর্ণ এনসিটিবি 2027 পাঠ্যবই, অনুশীলনী ও বোর্ড প্রশ্নের বিস্তারিত সমাধান",
    footer="সাধারণ গণিত • সম্পূর্ণ প্রস্তুতি গাইড • বাংলা সংস্করণ",
    author="গণিত সম্পাদনা পর্ষদ",
    front_title="ভূমিকা ও ব্যবহারবিধি",
    front=FRONT_COMMON + _coverage_html(chapters),
    accent="#1f3a5f",
    accent2="#b3541e",
    chapters=chapters,
)

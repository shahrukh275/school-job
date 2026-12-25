import importlib

from front import FRONT_COMMON

chapters = []
for i in range(1, 16):
    try:
        chapters.append(importlib.import_module(f"g{i:02d}").CH)
    except ModuleNotFoundError:
        pass

META = dict(
    kicker="এসএসসি ২০২৭ • গণিত সিরিজ",
    title="এসএসসি সাধারণ গণিত",
    subtitle="সম্পূর্ণ এনসিটিবি পাঠ্যবই, অনুশীলনী ও বোর্ড প্রশ্নের বিস্তারিত সমাধান",
    footer="সাধারণ গণিত • সম্পূর্ণ প্রস্তুতি গাইড • বাংলা সংস্করণ",
    author="গণিত সম্পাদনা পর্ষদ",
    front_title="ভূমিকা ও ব্যবহারবিধি",
    front=FRONT_COMMON,
    accent="#1f3a5f",
    accent2="#b3541e",
    chapters=chapters,
)

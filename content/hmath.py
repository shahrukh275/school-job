import importlib

from front import FRONT_COMMON

chapters = []
for i in range(1, 19):
    try:
        chapters.append(importlib.import_module(f"h{i:02d}").CH)
    except ModuleNotFoundError:
        pass

META = dict(
    kicker="এসএসসি 2027 • উচ্চতর গণিত সিরিজ",
    title="এসএসসি উচ্চতর গণিত",
    subtitle="সম্পূর্ণ এনসিটিবি পাঠ্যবই, অনুশীলনী ও বোর্ড প্রশ্নের বিস্তারিত সমাধান",
    footer="উচ্চতর গণিত • সম্পূর্ণ প্রস্তুতি গাইড • বাংলা সংস্করণ",
    author="গণিত সম্পাদনা পর্ষদ",
    front_title="ভূমিকা ও ব্যবহারবিধি",
    front=FRONT_COMMON,
    accent="#123b4f",
    accent2="#8a3b12",
    chapters=chapters,
)

"""NCTB 2027 chapter 2 — বীজগাণিতিক রাশি.

Chapter content lives in h02.py (topics, concepts, formulas) and h02_full.py
(exercise 2 and board section).  This wrapper keeps the 2027 chapter order.
"""

import h02
import h02_full

ALIGNED = True

CH = dict(
    no=2,
    title="বীজগাণিতিক রাশি",
    en="Algebraic Expressions",
    intro=h02.CH["intro"],
    topics=h02.CH["topics"],
    exam_topics=h02.CH["exam_topics"],
    part2=h02.CH["part2"],
    part3=h02.CH["part3"],
    part4=h02_full.PART4,
    part5=h02_full.PART5,
    revision=dict(
        defs=["বহুপদী: অঋণাত্মক পূর্ণ ঘাতের রাশি", "ভাগশেষ উপপাদ্য: P(x) ÷ (x − a)-এর ভাগশেষ P(a)",
              "উৎপাদক উপপাদ্য: P(a) = 0 ⇔ (x − a) উৎপাদক", "প্রতিসম রাশি: দুই চলকের স্থান বিনিময়ে অপরিবর্তিত",
              "আংশিক ভগ্নাংশ: প্রকৃত ভগ্নাংশকে সরল ভগ্নাংশের যোগফলে প্রকাশ"],
        formulas=["a³ + b³ = (a + b)(a² − ab + b²)", "a³ − b³ = (a − b)(a² + ab + b²)",
                  "a³ + b³ + c³ − 3abc = (a + b + c)(a² + b² + c² − ab − bc − ca)",
                  "a + b + c = 0 ⇒ a³ + b³ + c³ = 3abc",
                  "(a + b + c)² = a² + b² + c² + 2(ab + bc + ca)"],
        rules=["P(x) ÷ (ax + b)-এর ভাগশেষ P(−b/a)", "লবের মাত্রা < হরের মাত্রা হলে প্রকৃত ভগ্নাংশ",
               "ভিন্ন রৈখিক উৎপাদকের জন্য আলাদা ধ্রুবক", "পুনরাবৃত্ত উৎপাদকের প্রতিটি ঘাতের জন্য আলাদা পদ"],
        mistakes=["a³ − b³-এর উৎপাদকে চিহ্ন ভুল", "উৎপাদক উপপাদ্যে x = a এর বদলে x = −a বসানো",
                  "আংশিক ভগ্নাংশে হর শূন্য করা মান বাদ না দেওয়া", "প্রতিসম ও চক্রক্রমিক রাশি গুলিয়ে ফেলা"],
        notes=["ভাগশেষ উপপাদ্য ও উৎপাদক উপপাদ্য আসলে একই সমীকরণের দুই রূপ",
               "জটিল উৎপাদকে বিশ্লেষণে আগে মূলদ মূল পরীক্ষা করুন"],
    ),
)

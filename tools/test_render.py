import weasyprint, pypdf, pathlib

F = pathlib.Path("/workspace/project/school-job/fonts")
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:BN;src:url(file://{F}/NotoSansBengali-Regular.ttf);font-weight:400}}
@font-face{{font-family:BN;src:url(file://{F}/NotoSansBengali-Bold.ttf);font-weight:700}}
@font-face{{font-family:BNS;src:url(file://{F}/NotoSerifBengali-Bold.ttf);font-weight:700}}
@page{{size:A4;margin:18mm 16mm;@bottom-center{{content:"পৃষ্ঠা " counter(page);font-family:BN;font-size:9pt}}}}
body{{font-family:BN,"DejaVu Sans",sans-serif;font-size:11pt;line-height:1.7}}
h1{{font-family:BNS;font-size:18pt}}
.frac{{display:inline-block;text-align:center;vertical-align:middle;font-size:85%}}
.frac .n{{display:block;border-bottom:1px solid #000;padding:0 3px}}
.frac .d{{display:block;padding:0 3px}}
</style></head><body>
<h1>অধ্যায় ১ — বাস্তব সংখ্যা</h1>
<p>মূলদ সংখ্যা: যে সংখ্যাকে <b>p/q</b> আকারে লেখা যায়, যেখানে p, q ∈ ℤ এবং q ≠ 0। উদাহরণ: √2 অমূলদ। ক্ষুদ্রতম মৌলিক সংখ্যা ২।</p>
<p>সূত্র: (a+b)² = a² + 2ab + b² ; √(a²+b²) ; ∠ABC = 90° ; x² − 5x + 6 = 0 ; ≤ ≥ ≠ ∪ ∩ ⊂ π θ Δ α β δ</p>
<p>ভগ্নাংশ: <span class="frac"><span class="n">৩</span><span class="d">৪</span></span> এবং <span class="frac"><span class="n">a+b</span><span class="d">২</span></span></p>
<p>ক্ষেত্রফল = <span class="frac"><span class="n">১</span><span class="d">২</span></span> × ভূমি × উচ্চতা = ½ × ৬ × ৪ = ১২ বর্গ একক। সেট: A = {{১, ২, ৩}} এবং A ∪ B, A ∩ B।</p>
</body></html>"""
weasyprint.HTML(string=html).write_pdf("/tmp/t.pdf")
r = pypdf.PdfReader("/tmp/t.pdf")
print("pages:", len(r.pages))
print(r.pages[0].extract_text()[:500])

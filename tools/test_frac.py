import weasyprint, pymupdf, pathlib

F = pathlib.Path("/workspace/project/school-job/fonts")
variants = {
 "v1": ".frac{display:inline-block;text-align:center;vertical-align:middle;font-size:85%}.frac span{display:block;padding:0 4px}.frac .n{border-bottom:1px solid #000}",
 "v2": ".frac{display:inline-table;vertical-align:middle;text-align:center;font-size:85%;line-height:1.1}.frac .r{display:table-row}.frac .c{display:table-cell;padding:0 4px}.frac .n .c{border-bottom:1px solid #000}",
 "v3": ".frac{display:inline-block;text-align:center;vertical-align:middle;font-size:88%;line-height:1.05}.frac span{display:block;padding:0 4px}.frac .n{border-bottom:0.8pt solid #000}",
 "v4": ".frac{display:inline-block;text-align:center;vertical-align:baseline;font-size:88%;line-height:1.1;position:relative;top:0.35em}.frac span{display:block;padding:0 4px}.frac .n{border-bottom:0.8pt solid #000}",
}
blocks = []
for k, css in variants.items():
    blocks.append(f"""<style>{css}</style><p style="font-size:11pt;line-height:1.75">[{k}] ক্ষেত্রফল = <span class="frac"><span class="n">১</span><span class="d">২</span></span> × ভূমি × উচ্চতা, এবং <span class="frac"><span class="n">a+b</span><span class="d">c−d</span></span> = <span class="frac"><span class="n">৩x</span><span class="d">৪y</span></span> হয়।</p>""")
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:BN;src:url(file://{F}/NotoSansBengali-Regular.ttf)}}
@page{{size:A4;margin:14mm}}
body{{font-family:BN,"DejaVu Sans",sans-serif;font-size:11pt;line-height:1.75}}
</style></head><body>{''.join(blocks)}</body></html>"""
weasyprint.HTML(string=html).write_pdf("/tmp/f.pdf")
d = pymupdf.open("/tmp/f.pdf")
d[0].get_pixmap(dpi=140, clip=pymupdf.Rect(30, 30, 560, 330)).save("/tmp/f.png")
print("ok")

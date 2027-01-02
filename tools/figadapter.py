"""Adapter: turn DSL figure groups into the positional args builders expect."""
import re

from figures import figure as _fig

BN_CHARS = re.compile(r"[\u0980-\u09E5]")


def figure(name, groups, cap=None):
    legend = []
    if name in ("bar", "hist", "freqpoly"):
        labels = groups[0]
        if any(BN_CHARS.search(x) for x in labels):
            legend = list(labels)
            num = "123456789"
            groups = [[num[i] if i < len(num) else str(i + 1) for i in range(len(labels))], groups[1]]
        argv = [";;".join(groups[0]), ";;".join(groups[1])]
    elif name in ("plot", "plot2"):
        argv = list(groups[0])
    elif name == "vectors":
        argv = [";;".join(groups[0])]
    elif name == "numberline":
        argv = list(groups[0]) + (list(groups[1]) if len(groups) > 1 else [])
    elif name in ("triangle", "rtriangle", "circle_angle", "twotri", "tri3", "extangle",
                  "elevation", "pt2", "angles", "parallel", "isosceles", "cyclic", "tangent",
                  "box", "cylinder", "cone", "sphere", "circle_r", "chord",
                  "tri_bh", "median", "midtriangle", "circlequad", "rectcircle", "elev2", "pyramid", "broken_tree", "incenter", "cevian", "circle_chord", "freqpoly"):
        # One ~~-separated group is the flat positional arg list; multiple
        # ‖-separated groups each contribute their first label.
        argv = groups[0] if len(groups) == 1 else [g[0] for g in groups if g]
    elif name == "construct":
        argv = list(groups[0])
    elif name == "venn2":
        argv = list(groups[0])
    else:
        argv = [";;".join(groups[0])]
    out = _fig(name, argv)
    if legend:
        num = "123456789"
        items = " ·  ".join(f"{num[i]} = {x}" for i, x in enumerate(legend))
        strip = f'<div style="text-align:center;font-size:9pt;color:#44576b;margin-top:-1mm">{items}</div>'
        out = out.replace("</figure>", strip + "</figure>")
    if cap:
        out = out.replace("</figure>", f"<figcaption>{cap}</figcaption></figure>")
    return out

"""Adapter: turn DSL figure groups into the positional args builders expect."""
from figures import figure as _fig


def figure(name, groups, cap=None):
    if name in ("bar", "hist"):
        argv = [";;".join(groups[0]), ";;".join(groups[1])]
    elif name in ("plot", "plot2"):
        argv = list(groups[0])
    elif name == "vectors":
        argv = [";;".join(groups[0])]
    elif name == "numberline":
        argv = list(groups[0]) + (list(groups[1]) if len(groups) > 1 else [])
    elif name in ("triangle", "rtriangle", "circle_angle"):
        argv = [g[0] for g in groups if g]
    elif name == "venn2":
        argv = [";;".join(groups[0])]
    else:
        argv = [";;".join(groups[0])]
    out = _fig(name, argv)
    if cap:
        out = out.replace("</figure>", f"<figcaption>{cap}</figcaption></figure>")
    return out

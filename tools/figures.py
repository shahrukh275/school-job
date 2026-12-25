"""Vector figure builders (inline SVG) for the Bangla mathematics books."""
import math
import re

INK = "#1f3a5f"
ACC = "#b3541e"
FILL = "#dbe6f3"
GRID = "#c9d6e4"

BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
LB = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def bn(x):
    if isinstance(x, float):
        s = ("%.2f" % x).rstrip("0").rstrip(".")
    else:
        s = str(x)
    return s.translate(BN)


def _svg(w, h, body, cap=None):
    c = f'<figcaption>{cap}</figcaption>' if cap else ""
    return (f'<figure class="fig"><svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<g font-family="BN" font-size="12">{body}</g></svg>{c}</figure>')


def _clean(s):
    return re.sub(r"<[^>]+>", "", str(s))


def _t(x, y, s, anchor="middle", size=12, fill=INK, weight="400", style=""):
    # WeasyPrint's SVG text does not shape Bengali clusters, so figures carry ASCII only
    s = _clean(s).translate(LB)
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{fill}" font-weight="{weight}" {style}>{s}</text>')


def _line(x1, y1, x2, y2, w=1.2, col=INK, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="{w}"{d}/>')


def _poly(pts, w=1.5, col=INK, fill="none", closed=True):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    tag = "polygon" if closed else "polyline"
    return f'<{tag} points="{p}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>'


def _circle(cx, cy, r, fill="none", col=INK, w=1.4):
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" '
            f'stroke="{col}" stroke-width="{w}"/>')


def _dot(x, y, r=2.6, col=INK):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>'


def _arc(cx, cy, r, a1, a2, col=ACC, w=1.2):
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy - r * math.sin(math.radians(a1))
    x2, y2 = cx + r * math.cos(math.radians(a2)), cy - r * math.sin(math.radians(a2))
    large = 1 if abs(a2 - a1) > 180 else 0
    sweep = 1 if a2 > a1 else 0
    return (f'<path d="M{x1:.1f},{y1:.1f} A{r:.1f},{r:.1f} 0 {large},{sweep} {x2:.1f},{y2:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{w}"/>')


# ---------------------------------------------------------------- figures

def numberline(args):
    """args: xmin, xmax, then items "value:label" (prefix * to mark the point)."""
    xmin, xmax = float(args[0]), float(args[1])
    items = args[2:]
    w, h = 500, 96
    x0, x1, y = 32, w - 28, 56
    body = _line(x0, y, x1, y, 1.6)
    body += f'<polygon points="{x1},{y} {x1-9},{y-4.5} {x1-9},{y+4.5}" fill="{INK}"/>'
    sx = lambda v: x0 + 8 + (v - xmin) / (xmax - xmin) * (x1 - x0 - 22)
    for it in sorted(items, key=lambda s: float(s.split(":")[0].lstrip("*"))):
        v, _, lab = it.partition(":")
        mark = v.startswith("*")
        v = float(v.lstrip("*"))
        x = sx(v)
        body += _line(x, y - 6, x, y + 6, 1.2)
        if mark:
            body += _dot(x, y, 3.8, ACC)
            body += _t(x, y - 13, lab, size=12, fill=ACC, weight="700")
        else:
            body += _t(x, y + 21, lab, size=11)
    return _svg(w, h, body, None)


def venn2(args):
    w, h = 420, 230
    body = _circle(155, 110, 78, FILL)
    body += _circle(265, 110, 78, FILL)
    body += _t(112, 115, args[0] if args else "A", size=15, weight="700")
    body += _t(308, 115, args[1] if len(args) > 1 else "B", size=15, weight="700")
    body += _t(210, 115, args[2] if len(args) > 2 else "", size=12)
    body += f'<rect x="10" y="10" width="400" height="205" fill="none" stroke="{INK}" stroke-width="1"/>'
    return _svg(w, h, body, args[3] if len(args) > 3 else None)


def venn3(args):
    w, h = 430, 250
    body = _circle(185, 100, 72, FILL)
    body += _circle(245, 100, 72, FILL)
    body += _circle(215, 155, 72, FILL)
    body += _t(140, 80, "A", size=14, weight="700")
    body += _t(290, 80, "B", size=14, weight="700")
    body += _t(215, 215, "C", size=14, weight="700")
    body += f'<rect x="10" y="8" width="410" height="232" fill="none" stroke="{INK}" stroke-width="1"/>'
    return _svg(w, h, body, args[0] if args else None)


def triangle(args):
    """args: vertex labels A;;B;;C | optional caption"""
    A = (150, 30); B = (40, 175); C = (330, 175)
    body = _poly([A, B, C])
    body += _t(A[0] - 4, A[1] - 8, args[0] if args else "A")
    body += _t(B[0] - 12, B[1] + 14, args[1] if len(args) > 1 else "B")
    body += _t(C[0] + 12, C[1] + 14, args[2] if len(args) > 2 else "C")
    return _svg(370, 200, body, args[3] if len(args) > 3 else None)


def twotri(args):
    """Two triangles sharing one base, apexes on a line parallel to it."""
    B, C, y = (45, 200), (330, 200), 60
    A, D = (125, y), (245, y)
    body = _line(20, y, 355, y, 1.0, "#8aa0b8", "4 3")
    body += _poly([A, B, C], 1.5, INK)
    body += _poly([D, B, C], 1.5, ACC)
    body += _dot(*A) + _dot(*D) + _dot(*B) + _dot(*C)
    body += _t(A[0] - 6, A[1] - 8, args[0] if args else "A")
    body += _t(D[0] + 6, D[1] - 8, args[1] if len(args) > 1 else "D")
    body += _t(B[0] - 12, B[1] + 16, "B") + _t(C[0] + 12, C[1] + 16, "C")
    body += _t((B[0] + C[0]) / 2, C[1] + 16, args[2] if len(args) > 2 else "BC", size=11)
    return _svg(370, 230, body, None)


def rtriangle(args):
    """Right triangle, right angle at B. args: angle label at A, side labels."""
    A = (50, 40); B = (50, 175); C = (300, 175)
    body = _poly([A, B, C])
    body += f'<rect x="50" y="160" width="15" height="15" fill="none" stroke="{ACC}" stroke-width="1.1"/>'
    body += _t(A[0] - 10, A[1] - 6, args[0] if args else "A")
    body += _t(B[0] - 10, B[1] + 16, args[1] if len(args) > 1 else "B")
    body += _t(C[0] + 12, C[1] + 16, args[2] if len(args) > 2 else "C")
    body += _t(195, 195, args[3] if len(args) > 3 else "", size=11)
    body += _t(30, 110, args[4] if len(args) > 4 else "", size=11)
    body += _t(180, 95, args[5] if len(args) > 5 else "", size=11, fill=ACC)
    body += _arc(50, 40, 42, -44, 0)
    return _svg(330, 205, body, args[6] if len(args) > 6 else None)


def plot(args):
    """args: expr;;xmin;;xmax;;ymin;;ymax;;caption"""
    expr = args[0]
    xmin, xmax = float(args[1]), float(args[2])
    ymin, ymax = float(args[3]), float(args[4])
    cap = args[5] if len(args) > 5 else None
    W, H = 420, 300
    L, R, T, B = 42, W - 22, 22, H - 34
    sx = lambda x: L + (x - xmin) / (xmax - xmin) * (R - L)
    sy = lambda y: B - (y - ymin) / (ymax - ymin) * (B - T)
    body = ""
    # grid (adaptive step keeps at most ~12 lines per axis)
    gstep_x = max(1, math.ceil((xmax - xmin) / 12))
    gstep_y = max(1, math.ceil((ymax - ymin) / 10))
    gx = math.ceil(xmin / gstep_x) * gstep_x
    while gx <= xmax:
        body += _line(sx(gx), T, sx(gx), B, 0.5, GRID)
        if gx != 0:
            body += _t(sx(gx), B + 14, bn(int(gx) if float(gx).is_integer() else gx), size=9)
        gx += gstep_x
    gy = math.ceil(ymin / gstep_y) * gstep_y
    while gy <= ymax:
        body += _line(L, sy(gy), R, sy(gy), 0.5, GRID)
        if gy != 0:
            body += _t(L - 12, sy(gy) + 3, bn(int(gy) if float(gy).is_integer() else gy), size=9)
        gy += gstep_y
    if ymin <= 0 <= ymax:
        body += _line(L, sy(0), R, sy(0), 1.5)
        body += _t(R + 8, sy(0) + 4, "X", size=11, weight="700")
    if xmin <= 0 <= xmax:
        body += _line(sx(0), T, sx(0), B, 1.5)
        body += _t(sx(0) + 6, T + 10, "Y", size=11, weight="700", anchor="start")
    body += _t(sx(0) - 6, sy(0) + 14, "O", size=10, anchor="end")
    # curve
    pts = []
    N = 240
    env = {"x": 0, "sin": math.sin, "cos": math.cos, "tan": math.tan,
           "sqrt": math.sqrt, "log": math.log, "exp": math.exp, "abs": abs, "pi": math.pi}
    for i in range(N + 1):
        x = xmin + (xmax - xmin) * i / N
        env["x"] = x
        try:
            y = eval(expr, {"__builtins__": {}}, env)
        except Exception:
            continue
        if y is None or not isinstance(y, (int, float)) or math.isnan(y) or math.isinf(y):
            continue
        pts.append((sx(x), sy(y)))
    body += _poly(pts, 2.0, ACC, closed=False)
    return _svg(W, H, body, cap)


def sector(args):
    """args: angle degrees;;radius label;;arc label"""
    ang = float(args[0]) if args else 90
    r = 105
    cx, cy = 150, 150
    x2 = cx + r * math.cos(math.radians(-ang))
    y2 = cy + r * math.sin(math.radians(-ang))
    body = _circle(cx, cy, r)
    body += f'<path d="M{cx},{cy} L{cx+r},{cy} A{r},{r} 0 0,0 {x2:.1f},{y2:.1f} Z" fill="{FILL}" stroke="{INK}" stroke-width="1.2"/>'
    body += _dot(cx, cy)
    body += _t(cx, cy + 5, "O", size=11, anchor="end")
    body += _arc(cx, cy, 34, -ang, 0)
    body += _t(cx + 48, cy - 16, args[1] if len(args) > 1 else "θ", size=12, fill=ACC)
    body += _t(cx + r + 14, cy + 5, args[2] if len(args) > 2 else "r", size=11)
    return _svg(300, 300, body, args[3] if len(args) > 3 else None)


def bar(args):
    """args: labels (;;) | values (;;) | caption"""
    labs = args[0].split(";;")
    vals = [float(v) for v in args[1].split(";;")]
    W, H = 420, 260
    L, R, T, B = 46, W - 18, 20, H - 40
    mx = max(vals) * 1.15 if max(vals) else 1
    body = _line(L, T, L, B, 1.3) + _line(L, B, R, B, 1.3)
    bw = (R - L) / (len(vals) * 1.6)
    for i, (lb, v) in enumerate(zip(labs, vals)):
        x = L + (i + 0.35) * ((R - L) / len(vals))
        hh = (v / mx) * (B - T - 10)
        body += f'<rect x="{x:.1f}" y="{B-hh:.1f}" width="{bw:.1f}" height="{hh:.1f}" fill="{FILL}" stroke="{INK}" stroke-width="1.1"/>'
        body += _t(x + bw / 2, B - hh - 5, bn(v) if v != int(v) else bn(int(v)), size=10, fill=ACC)
        body += _t(x + bw / 2, B + 15, lb, size=10)
    for gy in range(0, 5):
        yv = mx * gy / 4
        yy = B - (yv / mx) * (B - T - 10)
        body += _line(L, yy, R, yy, 0.5, GRID)
        body += _t(L - 10, yy + 3, bn(round(yv, 1)), size=9)
    return _svg(W, H, body, args[2] if len(args) > 2 else None)


def hist(args):
    """args: class mid/bounds labels | freqs | caption"""
    labs = args[0].split(";;")
    vals = [float(v) for v in args[1].split(";;")]
    W, H = 430, 250
    L, R, T, B = 46, W - 16, 18, H - 38
    mx = max(vals) * 1.15
    body = _line(L, T, L, B, 1.3) + _line(L, B, R, B, 1.3)
    bw = (R - L) / len(vals)
    for i, (v, lb) in enumerate(zip(vals, labs)):
        hh = v / mx * (B - T - 8)
        body += f'<rect x="{L+i*bw:.1f}" y="{B-hh:.1f}" width="{bw:.1f}" height="{hh:.1f}" fill="{FILL}" stroke="{INK}" stroke-width="1"/>'
        body += _t(L + i * bw + bw / 2, B + 14, lb, size=9)
    body += _t(L - 8, T + 6, bn(int(mx)) if mx else "", size=9)
    body += _t(L - 24, (T + B) / 2, "গণসংখ্যা", size=10)
    return _svg(W, H, body, args[2] if len(args) > 2 else None)


def vectors(args):
    """args: 'dx:dy:label' pairs split by ;; | caption"""
    specs = [s.split(":") for s in args[0].split(";;")]
    W, H = 380, 260
    ox, oy = 80, 200
    sc = 70
    body = _line(30, oy, W - 20, oy, 1.0)
    body += _line(ox, 30, ox, H - 20, 1.0)
    for dx, dy, lb in specs:
        x, y = ox + float(dx) * sc, oy - float(dy) * sc
        body += _line(ox, oy, x, y, 1.8, ACC)
        ang = math.atan2(y - oy, x - ox)
        l = 9
        p1 = (x - l * math.cos(ang - 0.4), y - l * math.sin(ang - 0.4))
        p2 = (x - l * math.cos(ang + 0.4), y - l * math.sin(ang + 0.4))
        body += _poly([(x, y), p1, p2], 1.0, ACC, fill=ACC)
        body += _t(x + 14 * math.cos(ang), y + 14 * math.sin(ang) - 4, lb, size=12, fill=ACC, weight="700")
    body += _t(ox - 10, oy + 14, "O", size=10)
    return _svg(W, H, body, args[1] if len(args) > 1 else None)


def circle_angle(args):
    """Circle with centre O, points A, B on circle and inscribed point C."""
    cx, cy, r = 150, 145, 100
    body = _circle(cx, cy, r)
    A = (cx - r * math.cos(math.radians(40)), cy - r * math.sin(math.radians(40)))
    B = (cx + r * math.cos(math.radians(25)), cy - r * math.sin(math.radians(25)))
    C = (cx - r * math.cos(math.radians(55)), cy + r * math.sin(math.radians(55)))
    body += _line(*A, *B, 1.2)
    body += _line(*A, *C, 1.2) + _line(*B, *C, 1.2) + _line(*A, cx, cy, 1.0) + _line(*B, cx, cy, 1.0)
    body += _dot(*A) + _dot(*B) + _dot(*C) + _dot(cx, cy)
    body += _t(A[0] - 12, A[1] - 6, "A") + _t(B[0] + 12, B[1] - 6, "B")
    body += _t(C[0] - 6, C[1] + 16, "C") + _t(cx + 8, cy + 16, "O", size=11)
    body += _t(cx + r + 10, cy - 30, args[0] if args else "", size=11, fill=ACC)
    return _svg(300, 300, body, args[1] if len(args) > 1 else None)


def plot2(args):
    """args: expr1, expr2, xmin, xmax, ymin, ymax"""
    e1, e2 = args[0], args[1]
    xmin, xmax = float(args[2]), float(args[3])
    ymin, ymax = float(args[4]), float(args[5])
    W, H = 400, 300
    L, R, T, B = 42, W - 22, 22, H - 34
    sx = lambda x: L + (x - xmin) / (xmax - xmin) * (R - L)
    sy = lambda y: B - (y - ymin) / (ymax - ymin) * (B - T)
    body = ""
    for gx in range(int(math.ceil(xmin)), int(math.floor(xmax)) + 1):
        body += _line(sx(gx), T, sx(gx), B, 0.5, GRID)
        if gx != 0:
            body += _t(sx(gx), B + 14, bn(gx), size=9)
    for gy in range(int(math.ceil(ymin)), int(math.floor(ymax)) + 1):
        body += _line(L, sy(gy), R, sy(gy), 0.5, GRID)
        if gy != 0:
            body += _t(L - 12, sy(gy) + 3, bn(gy), size=9)
    body += _line(L, sy(0), R, sy(0), 1.5) + _line(sx(0), T, sx(0), B, 1.5)
    body += _t(R + 6, sy(0) + 4, "X", size=11, weight="700")
    body += _t(sx(0) + 6, T + 10, "Y", size=11, weight="700", anchor="start")
    env = {"x": 0, "sqrt": math.sqrt, "abs": abs, "pi": math.pi}
    for expr, col in ((e1, ACC), (e2, "#1f6f5c")):
        pts = []
        for i in range(241):
            x = xmin + (xmax - xmin) * i / 240
            env["x"] = x
            try:
                y = eval(expr, {"__builtins__": {}}, env)
            except Exception:
                continue
            if isinstance(y, (int, float)) and not math.isnan(y) and not math.isinf(y):
                pts.append((sx(x), sy(y)))
        body += _poly(pts, 2.0, col, closed=False)
    return _svg(W, H, body, None)


def construct(args):
    """Construction sketch of a triangle from base c, side b, side a.
    args: label_AB, label_AC, label_BC"""
    A = (55, 195); B = (315, 195); C = (185, 45)
    r1 = math.dist(A, C); r2 = math.dist(B, C)
    body = _poly([A, B, C])
    body += _arc(A[0], A[1], r1, 20, 100, "#8aa0b8", 0.9)
    body += _arc(B[0], B[1], r2, 80, 160, "#8aa0b8", 0.9)
    body += _dot(*A) + _dot(*B) + _dot(*C)
    body += _t(A[0] - 14, A[1] + 16, "A") + _t(B[0] + 14, B[1] + 16, "B")
    body += _t(C[0], C[1] - 12, "C")
    body += _t((A[0] + B[0]) / 2, A[1] + 18, args[0] if args else "c")
    body += _t((A[0] + C[0]) / 2 - 18, (A[1] + C[1]) / 2, args[1] if len(args) > 1 else "b")
    body += _t((B[0] + C[0]) / 2 + 18, (B[1] + C[1]) / 2, args[2] if len(args) > 2 else "a")
    return _svg(370, 225, body, None)


FIGURES = {
    "numberline": numberline, "venn2": venn2, "venn3": venn3, "triangle": triangle,
    "rtriangle": rtriangle, "plot": plot, "sector": sector, "bar": bar, "hist": hist,
    "vectors": vectors, "circle_angle": circle_angle, "plot2": plot2, "construct": construct,
    "twotri": twotri,
}


def figure(name, args):
    fn = FIGURES.get(name)
    if fn is None:
        raise KeyError(f"unknown figure: {name}")
    return fn(args)

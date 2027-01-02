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


def _arc(cx, cy, r, a1, a2, col=ACC, w=1.2, sweep=None):
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy - r * math.sin(math.radians(a1))
    x2, y2 = cx + r * math.cos(math.radians(a2)), cy - r * math.sin(math.radians(a2))
    large = 1 if abs(a2 - a1) > 180 else 0
    if sweep is None:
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
    body += _t(L - 24, (T + B) / 2, "f", size=10)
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
    body += _t(cx, 24, args[0] if args else "", size=11, fill=ACC)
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
    env = {"x": 0, "sqrt": math.sqrt, "abs": abs, "pi": math.pi,
           "sin": math.sin, "cos": math.cos, "tan": math.tan}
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


# ---------------------------------------------------------------- geometry helpers

def angles(args):
    """Angles on a straight line: args = label of acute angle, label of obtuse angle."""
    O = (150, 150)
    body = _line(20, 150, 300, 150, 1.4)
    body += _line(*O, 260, 55, 1.4)
    body += _arc(*O, 42, 0, 66, sweep=0)
    body += _arc(*O, 60, 66, 180, sweep=0)
    body += _dot(*O)
    body += _t(O[0] - 8, O[1] + 18, "O", size=11)
    body += _t(40, 132, "A", size=11) + _t(292, 132, "B", size=11)
    body += _t(248, 42, "C", size=11)
    body += _t(200, 128, args[0] if args else "x", size=11, fill=ACC)
    body += _t(85, 118, args[1] if len(args) > 1 else "y", size=11, fill=ACC)
    return _svg(320, 190, body, None)


def parallel(args):
    """Two parallel lines cut by a transversal: args = upper angle label, lower label."""
    body = _line(20, 70, 320, 70, 1.5)
    body += _line(20, 170, 320, 170, 1.5)
    body += _line(90, 30, 250, 210, 1.4)
    body += _t(24, 62, "P", size=10, fill="#7a8b9c")
    body += _t(24, 162, "Q", size=10, fill="#7a8b9c")
    body += _arc(158, 70, 30, 0, 62, sweep=0)
    body += _arc(200, 170, 34, 180, 242, sweep=1)
    body += _t(196, 52, args[0] if args else "x", size=11, fill=ACC)
    body += _t(160, 196, args[1] if len(args) > 1 else "y", size=11, fill=ACC)
    return _svg(340, 220, body, None)


def isosceles(args):
    """Isosceles triangle with apex angle label and base angle label."""
    A = (160, 40); B = (55, 180); C = (265, 180)
    body = _poly([A, B, C])
    body += _arc(*A, 34, 250, 290)
    body += _arc(*B, 34, 8, 52)
    body += _dot(*A) + _dot(*B) + _dot(*C)
    body += _t(A[0], A[1] - 12, "A") + _t(B[0] - 14, B[1] + 16, "B") + _t(C[0] + 14, C[1] + 16, "C")
    body += _t(A[0], A[1] + 46, args[0] if args else "40", size=11, fill=ACC)
    body += _t(B[0] + 44, B[1] - 10, args[1] if len(args) > 1 else "70", size=11, fill=ACC)
    return _svg(320, 210, body, None)


def cyclic(args):
    """Cyclic quadrilateral ABCD with opposite angle labels."""
    cx, cy, r = 155, 145, 100
    pts = [(-140, ), ]
    import math as _m
    A = (cx + r * _m.cos(_m.radians(120)), cy - r * _m.sin(_m.radians(120)))
    B = (cx + r * _m.cos(_m.radians(35)), cy - _m.sin(_m.radians(35)) * r)
    C = (cx + r * _m.cos(_m.radians(-60)), cy - _m.sin(_m.radians(-60)) * r)
    D = (cx + r * _m.cos(_m.radians(200)), cy - _m.sin(_m.radians(200)) * r)
    body = _circle(cx, cy, r)
    body += _poly([A, B, C, D], 1.3)
    body += _dot(*A) + _dot(*B) + _dot(*C) + _dot(*D)
    body += _t(A[0] - 4, A[1] - 10, "A") + _t(B[0] + 12, B[1] - 4, "B")
    body += _t(C[0] + 8, C[1] + 14, "C") + _t(D[0] - 14, D[1] + 10, "D")
    body += _t(cx - 46, cy - 66, args[0] if args else "70", size=11, fill=ACC)
    body += _t(cx + 44, cy + 62, args[1] if len(args) > 1 else "110", size=11, fill=ACC)
    return _svg(320, 300, body, None)



def midtriangle(args):
    """Triangle MNF with midpoints P on MN, Q on MF, R on NF."""
    M = (180, 35); N = (40, 190); F = (335, 190)
    P = ((M[0] + N[0]) / 2, (M[1] + N[1]) / 2)
    Q = ((M[0] + F[0]) / 2, (M[1] + F[1]) / 2)
    R = ((N[0] + F[0]) / 2, (N[1] + F[1]) / 2)
    body = _poly([M, N, F])
    body += _line(*P, *Q, 1.1, ACC)
    body += _line(*M, *R, 1.0, "#8aa0b8", "4 3")
    for X, lb, dx, dy in [(M, args[0] if args else "M", -4, -10),
                          (N, args[1] if len(args) > 1 else "N", -14, 16),
                          (F, args[2] if len(args) > 2 else "F", 12, 16),
                          (P, args[3] if len(args) > 3 else "P", -14, -2),
                          (Q, args[4] if len(args) > 4 else "Q", 8, -2),
                          (R, args[5] if len(args) > 5 else "R", -2, 18)]:
        body += _dot(*X) + _t(X[0] + dx, X[1] + dy, lb)
    return _svg(380, 230, body, None)


def circlequad(args):
    """Cyclic quadrilateral MNPQ with diagonals crossing at R."""
    import math as _m
    cx, cy, r = 155, 145, 96
    ang = [125, 35, -55, 215]
    pts = [(cx + r * _m.cos(_m.radians(a)), cy - r * _m.sin(_m.radians(a))) for a in ang]
    M, N, P, Q = pts
    def inter(A, B, C, D):
        x1, y1 = A; x2, y2 = B; x3, y3 = C; x4, y4 = D
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    R = inter(M, P, N, Q)
    body = _circle(cx, cy, r)
    body += _poly([M, N, P, Q], 1.3)
    body += _line(*M, *P, 1.0, "#8aa0b8", "4 3")
    body += _line(*N, *Q, 1.0, "#8aa0b8", "4 3")
    body += f'<rect x="{R[0]-9}" y="{R[1]-9}" width="9" height="9" fill="none" stroke="{ACC}" stroke-width="1.0"/>'
    labels = [args[i] if len(args) > i else ch for i, ch in enumerate("MNPQ")]
    offsets = [(-6, -10), (12, -4), (8, 16), (-14, 10)]
    for X, lb, (dx, dy) in zip(pts, labels, offsets):
        body += _dot(*X) + _t(X[0] + dx, X[1] + dy, lb)
    body += _dot(*R) + _t(R[0] + 5, R[1] + 15, args[4] if len(args) > 4 else "R", size=10)
    body += _dot(cx, cy) + _t(cx + 10, cy - 6, args[5] if len(args) > 5 else "C", size=10)
    return _svg(320, 300, body, None)



def rectcircle(args):
    """Rectangle inscribed in a circle; labels width and height."""
    cx, cy = 170, 145
    w, h = 220, 150
    r = (w * w + h * h) ** 0.5 / 2
    body = _circle(cx, cy, r)
    body += f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" fill="none" stroke="{INK}" stroke-width="1.4"/>'
    body += _line(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 1.0, "#8aa0b8", "4 3")
    body += _dot(cx, cy)
    body += _t(cx, cy + h / 2 + 17, args[0] if args else "8 m", size=10, fill=ACC)
    body += _t(cx + w / 2 + 14, cy, args[1] if len(args) > 1 else "6 m", size=10, fill=ACC)
    return _svg(340, 300, body, None)


def tangent(args):
    """Circle with external point P, tangent PT and radius OT; args = r label, OP label."""
    cx, cy, r = 130, 150, 62
    P = (300, 150)
    # tangent point T on the circle: OT ⟂ PT
    d = P[0] - cx
    tx = cx + r * r / d
    ty = cy - r * math.sqrt(1 - (r / d) ** 2)
    body = _circle(cx, cy, r)
    body += _line(cx, cy, *P, 1.1, "#8aa0b8", "4 3")
    body += _line(cx, cy, tx, ty, 1.4)
    body += _line(tx, ty, *P, 1.4, ACC)
    body += f'<rect x="{tx - 2:.1f}" y="{ty - 10:.1f}" width="10" height="10" fill="none" stroke="{ACC}" stroke-width="1"/>'
    body += _dot(cx, cy) + _dot(tx, ty) + _dot(*P)
    body += _t(cx - 8, cy + 18, "O", size=11)
    body += _t(tx - 10, ty - 10, "T", size=11)
    body += _t(P[0] + 10, P[1] + 6, "P", size=11)
    body += _t((cx + tx) / 2, (cy + ty) / 2 - 8, args[0] if args else "r", size=11, fill=ACC)
    body += _t((cx + P[0]) / 2, cy + 18, args[1] if len(args) > 1 else "d", size=11)
    return _svg(340, 300, body, None)


def box(args):
    """Cuboid: args = length, width, height labels."""
    x, y, w, h, d = 60, 90, 170, 95, 55
    front = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    back = [(x + d, y - d), (x + w + d, y - d), (x + w + d, y + h - d), (x + d, y + h - d)]
    body = _poly(back, 1.2, "#8aa0b8") + _poly(front, 1.5)
    for i in range(4):
        body += _line(*front[i], *back[i], 1.1, "#8aa0b8")
    body += _t(x + w / 2, y + h + 20, args[0] if args else "l", size=11, fill=ACC)
    body += _t(x + w + 30, y + h + 8, args[1] if len(args) > 1 else "b", size=11, fill=ACC)
    body += _t(x - 14, y + h / 2, args[2] if len(args) > 2 else "h", size=11, fill=ACC)
    return _svg(360, 240, body, None)


def cylinder(args):
    """Cylinder: args = radius label, height label."""
    cx, top, bot, rx = 160, 60, 200, 70
    body = (f'<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="22" fill="{FILL}" stroke="{INK}" stroke-width="1.4"/>')
    body += f'<path d="M{cx - rx},{top} L{cx - rx},{bot} A{rx},22 0 0,0 {cx + rx},{bot} L{cx + rx},{top}" fill="none" stroke="{INK}" stroke-width="1.4"/>'
    body += _line(cx, top, cx + rx, top, 1.1, "#8aa0b8", "4 3")
    body += _dot(cx, top) + _t(cx - 8, top + 4, "O", size=10)
    body += _t(cx + rx / 2, top - 8, args[0] if args else "r", size=11, fill=ACC)
    body += _t(cx + rx + 22, (top + bot) / 2, args[1] if len(args) > 1 else "h", size=11, fill=ACC)
    return _svg(340, 250, body, None)


def cone(args):
    """Cone: args = radius label, height label, slant label."""
    apex = (160, 40); left = (85, 195); right = (235, 195)
    body = _poly([apex, left, right], 1.4)
    body += f'<ellipse cx="160" cy="195" rx="75" ry="20" fill="{FILL}" stroke="{INK}" stroke-width="1.2"/>'
    body += _line(160, 40, 160, 195, 1.0, "#8aa0b8", "4 3")
    body += _dot(160, 195)
    body += _t(152, 212, "O", size=10)
    body += _t(200, 205, args[0] if args else "r", size=11, fill=ACC)
    body += _t(146, 130, args[1] if len(args) > 1 else "h", size=11, fill=ACC)
    body += _t(212, 110, args[2] if len(args) > 2 else "l", size=11)
    return _svg(330, 240, body, None)


def sphere(args):
    """Sphere: args = radius label."""
    cx, cy, r = 150, 130, 85
    body = _circle(cx, cy, r, FILL)
    body += (f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="26" fill="none" stroke="{INK}" '
             f'stroke-width="1" stroke-dasharray="4 3"/>')
    body += _line(cx, cy, cx + r, cy, 1.1, "#8aa0b8", "4 3")
    body += _dot(cx, cy) + _t(cx - 8, cy + 16, "O", size=10)
    body += _t(cx + r / 2, cy - 8, args[0] if args else "r", size=11, fill=ACC)
    return _svg(310, 250, body, None)


def tri3(args):
    """Triangle with the three angle labels at the vertices."""
    A = (160, 42); B = (50, 185); C = (285, 185)
    body = _poly([A, B, C])
    body += _arc(*A, 40, 244, 296, sweep=0)
    body += _arc(*B, 40, 0, 56, sweep=0)
    body += _arc(*C, 40, 124, 180, sweep=0)
    body += _dot(*A) + _dot(*B) + _dot(*C)
    body += _t(A[0], A[1] - 12, "A") + _t(B[0] - 14, B[1] + 16, "B") + _t(C[0] + 14, C[1] + 16, "C")
    body += _t(A[0], A[1] + 52, args[0] if args else "x", size=11, fill=ACC)
    body += _t(B[0] + 56, B[1] - 12, args[1] if len(args) > 1 else "y", size=11, fill=ACC)
    body += _t(C[0] - 56, C[1] - 12, args[2] if len(args) > 2 else "z", size=11, fill=ACC)
    return _svg(330, 215, body, None)


def extangle(args):
    """Triangle ABC with BC produced to D; labels for angle at A, B and exterior angle at C."""
    A = (150, 40); B = (60, 180); C = (240, 180); D = (320, 180)
    body = _poly([A, B, C])
    body += _line(*C, *D, 1.1, "#8aa0b8", "5 3")
    body += _arc(*A, 36, 244, 296, sweep=0)
    body += _arc(*B, 36, 0, 52, sweep=0)
    body += _arc(*C, 40, -46, 0, sweep=1)
    body += _dot(*A) + _dot(*B) + _dot(*C) + _dot(*D)
    body += _t(A[0], A[1] - 12, "A") + _t(B[0] - 14, B[1] + 16, "B")
    body += _t(C[0] - 4, C[1] + 18, "C") + _t(D[0] + 10, D[1] + 16, "D")
    body += _t(A[0], A[1] + 48, args[0] if args else "50", size=11, fill=ACC)
    body += _t(B[0] + 48, B[1] - 12, args[1] if len(args) > 1 else "60", size=11, fill=ACC)
    body += _t(C[0] + 44, C[1] - 16, args[2] if len(args) > 2 else "x", size=11, fill=ACC)
    return _svg(360, 215, body, None)


def elevation(args):
    """Height and distance: vertical object, observer on the ground, angle of elevation."""
    base = (60, 200); foot = (250, 200); top = (250, 60)
    body = _line(20, 200, 320, 200, 1.4)
    body += _line(*foot, *top, 1.6, ACC)
    body += _line(*base, *top, 1.2, INK, "4 3")
    body += _arc(*base, 62, 0, 27, sweep=0)
    body += _dot(*base) + _dot(*foot)
    body += _t(252, 56, "A", size=11) + _t(244, 216, "B", size=11) + _t(52, 216, "C", size=11)
    body += _t(262, 134, args[0] if args else "h", size=11, fill=ACC)
    body += _t(156, 216, args[1] if len(args) > 1 else "d", size=11)
    body += _t(96, 186, args[2] if len(args) > 2 else "θ", size=11, fill=ACC)
    return _svg(340, 240, body, None)


def pt2(args):
    """Two points on a coordinate plane joined by a segment; args = P label, Q label."""
    ox, oy = 60, 230
    body = _line(ox, oy, 330, oy, 1.0, "#8aa0b8") + _line(ox, oy, ox, 20, 1.0, "#8aa0b8")
    body += _t(334, oy + 4, "x", size=10) + _t(ox - 12, 22, "y", size=10)
    P = (ox + 70, oy - 60); Q = (ox + 230, oy - 150)
    body += _line(*P, *Q, 1.5, ACC)
    body += _line(P[0], P[1], Q[0], P[1], 1.0, "#8aa0b8", "4 3")
    body += _line(Q[0], P[1], Q[0], Q[1], 1.0, "#8aa0b8", "4 3")
    body += _dot(*P) + _dot(*Q)
    body += _t(P[0], P[1] + 18, args[0] if args else "P", size=11)
    body += _t(Q[0] + 14, Q[1] - 4, args[1] if len(args) > 1 else "Q", size=11)
    return _svg(350, 260, body, None)


def circle_r(args):
    """Circle with centre O and a labelled radius."""
    cx, cy, r = 150, 145, 95
    body = _circle(cx, cy, r)
    body += _line(cx, cy, cx + r, cy, 1.1, "#8aa0b8", "4 3")
    body += _dot(cx, cy) + _t(cx - 8, cy + 16, "O", size=10)
    body += _t(cx + r / 2, cy - 8, args[0] if args else "r", size=11, fill=ACC)
    return _svg(310, 300, body, None)


def chord(args):
    """Circle with a chord and the perpendicular distance from the centre."""
    cx, cy, r = 150, 150, 95
    y = cy - 35
    half = math.sqrt(r * r - 35 * 35)
    A = (cx - half, y); B = (cx + half, y)
    body = _circle(cx, cy, r)
    body += _line(*A, *B, 1.4)
    body += _line(cx, cy, cx, y, 1.1, "#8aa0b8", "4 3")
    body += f'<rect x="{cx - 8}" y="{y}" width="8" height="8" fill="none" stroke="{ACC}" stroke-width="1"/>'
    body += _dot(cx, cy) + _dot(*A) + _dot(*B)
    body += _t(cx - 8, cy + 16, "O", size=10)
    body += _t(A[0] - 10, A[1] - 6, "A", size=10) + _t(B[0] + 10, B[1] - 6, "B", size=10)
    body += _t(cx - 14, cy - 12, args[0] if args else "d", size=10, fill=ACC)
    body += _t(cx + half / 2, y - 8, args[1] if len(args) > 1 else "AB", size=10)
    return _svg(310, 300, body, None)


def tri_bh(args):
    """Triangle with base b and dashed altitude h."""
    B, C, A = (50, 200), (300, 200), (215, 60)
    foot = (215, 200)
    body = _poly([A, B, C])
    body += _line(*A, *foot, 1.0, "#8aa0b8", "4 3")
    body += f'<rect x="215" y="188" width="12" height="12" fill="none" stroke="{ACC}" stroke-width="1"/>'
    body += _dot(*A) + _dot(*B) + _dot(*C)
    body += _t(A[0], A[1] - 10, "A") + _t(B[0] - 12, B[1] + 16, "B") + _t(C[0] + 12, C[1] + 16, "C")
    body += _t((B[0] + C[0]) / 2, 220, args[0] if args else "b", size=11, fill=ACC)
    body += _t(226, 136, args[1] if len(args) > 1 else "h", size=11, fill=ACC)
    return _svg(350, 240, body, None)


def median(args):
    """Triangle ABC with median AD to the midpoint D of BC."""
    A = (150, 45); B = (55, 185); C = (285, 185)
    D = ((B[0] + C[0]) / 2, 185)
    body = _poly([A, B, C])
    body += _line(*A, *D, 1.3, ACC)
    body += _dot(*A) + _dot(*B) + _dot(*C) + _dot(*D)
    body += _t(A[0], A[1] - 10, "A") + _t(B[0] - 14, B[1] + 16, "B")
    body += _t(C[0] + 14, C[1] + 16, "C") + _t(D[0], D[1] + 16, "D", size=10)
    body += _t(105, 126, args[0] if args else "c", size=11) + _t(228, 120, args[1] if len(args) > 1 else "b", size=11)
    body += _t(120, 206, args[2] if len(args) > 2 else "a/2", size=10, fill=ACC)
    return _svg(340, 220, body, None)


def elev2(args):
    """Tower seen from two points on opposite sides: args = height, angle A, angle B."""
    foot = (170, 205); top = (170, 55); left = (45, 205); right = (315, 205)
    body = _line(20, 205, 340, 205, 1.4)
    body += _line(*foot, *top, 1.8, ACC)
    body += _line(*left, *top, 1.1, INK, "4 3")
    body += _line(*right, *top, 1.1, INK, "4 3")
    body += _arc(*left, 55, 0, 35, sweep=0)
    body += _arc(*right, 55, 145, 180, sweep=0)
    body += _dot(*left) + _dot(*right) + _dot(*foot)
    body += _t(178, 50, "P", size=11) + _t(160, 221, "O", size=10)
    body += _t(36, 221, "A", size=11) + _t(324, 221, "B", size=11)
    body += _t(182, 132, args[0] if args else "h", size=11, fill=ACC)
    body += _t(84, 190, args[1] if len(args) > 1 else "45°", size=11, fill=ACC)
    body += _t(262, 190, args[2] if len(args) > 2 else "30°", size=11, fill=ACC)
    return _svg(360, 245, body, None)


def pyramid(args):
    """Square pyramid: args = base side label, height label."""
    A = (70, 190); B = (250, 190); C = (300, 150); D = (120, 150)
    apex = (185, 55); foot = (185, 170)
    body = _poly([A, B, C, D], 1.4)
    body += _line(*apex, *A, 1.3) + _line(*apex, *B, 1.3) + _line(*apex, *C, 1.3)
    body += _line(*apex, *D, 1.1, "#8aa0b8", "4 3")
    body += _line(*apex, *foot, 1.0, "#8aa0b8", "4 3")
    body += _dot(*apex) + _dot(*foot)
    body += _t(185, 46, "P", size=11) + _t(176, 182, "O", size=10)
    body += _t(160, 206, args[0] if args else "a", size=11, fill=ACC)
    body += _t(196, 112, args[1] if len(args) > 1 else "h", size=11, fill=ACC)
    return _svg(360, 225, body, None)


def broken_tree(args):
    """Broken tree: standing part h, broken part l, ground distance d, angle at tip."""
    ground = 215
    foot = (250, ground)
    top = (250, 70)
    tip = (70, ground)
    body = _line(20, ground, 340, ground, 1.4)
    body += _line(*foot, *top, 1.6, ACC)
    body += _line(*top, *tip, 1.4, INK)
    body += _dot(*top) + _dot(*foot) + _dot(*tip)
    body += _t(top[0] + 12, 135, args[0] if args else "h", size=11, fill=ACC)
    body += _t(150, 118, args[1] if len(args) > 1 else "l", size=11)
    body += _t(160, 231, args[2] if len(args) > 2 else "d", size=11)
    body += _t(96, 196, args[3] if len(args) > 3 else "30°", size=11, fill=ACC)
    body += _arc(tip[0], ground, 56, 0, 30, sweep=0)
    return _svg(360, 245, body, None)


def incenter(args):
    """Triangle with incenter O and the three angle bisectors."""
    D = (180, 30); E = (40, 190); F = (330, 190); O = (181, 126)
    body = _poly([D, E, F])
    for X in (D, E, F):
        body += _line(*X, *O, 1.0, "#8aa0b8", "4 3")
    body += _dot(*O) + _dot(*D) + _dot(*E) + _dot(*F)
    body += _t(D[0] - 4, D[1] - 10, args[0] if args else "D")
    body += _t(E[0] - 14, E[1] + 16, args[1] if len(args) > 1 else "E")
    body += _t(F[0] + 12, F[1] + 16, args[2] if len(args) > 2 else "F")
    body += _t(O[0] + 7, O[1] - 6, "O", size=11, fill=ACC)
    return _svg(370, 225, body, None)


def cevian(args):
    """Triangle ABC with cevian AD and point O on it."""
    A = (180, 30); B = (40, 190); C = (330, 190); D = (214, 190); O = (203, 132)
    body = _poly([A, B, C])
    body += _line(*A, *D, 1.3)
    body += _dot(*O) + _dot(*D)
    body += _t(A[0] - 4, A[1] - 10, args[0] if args else "A")
    body += _t(B[0] - 14, B[1] + 16, args[1] if len(args) > 1 else "B")
    body += _t(C[0] + 12, C[1] + 16, args[2] if len(args) > 2 else "C")
    body += _t(D[0] - 4, D[1] + 18, args[3] if len(args) > 3 else "D")
    body += _t(O[0] + 8, O[1] - 4, args[4] if len(args) > 4 else "O", size=11, fill=ACC)
    return _svg(370, 225, body, None)


def circle_chord(args):
    """Circle centre C, diameter RS, vertical chord PQ through O on RS."""
    cx, cy, r = 150, 148, 100
    O = (190, cy)
    R = (cx - r, cy); S = (cx + r, cy)
    P = (190, cy - 100); Q = (190, cy + 100)
    body = _circle(cx, cy, r)
    body += _line(*R, *S, 1.2) + _line(*P, *Q, 1.2)
    body += _line(cx, cy, *P, 1.0, "#8aa0b8", "4 3")
    body += _line(cx, cy, *Q, 1.0, "#8aa0b8", "4 3")
    body += _line(cx, cy, *R, 1.0, "#8aa0b8", "4 3")
    body += _line(cx, cy, *S, 1.0, "#8aa0b8", "4 3")
    body += f'<rect x="{O[0]-13}" y="{O[1]-13}" width="13" height="13" fill="none" stroke="{ACC}" stroke-width="1.1"/>'
    body += _dot(cx, cy) + _dot(*O) + _dot(*P) + _dot(*Q) + _dot(*R) + _dot(*S)
    body += _t(cx - 14, cy - 6, "C", size=11) + _t(O[0] + 4, O[1] + 16, "O", size=10)
    body += _t(P[0] - 4, P[1] - 10, "P") + _t(Q[0] - 4, Q[1] + 18, "Q")
    body += _t(R[0] - 16, R[1] + 18, "R") + _t(S[0] + 10, S[1] + 18, "S")
    return _svg(300, 300, body, None)


def freqpoly(args):
    """Frequency polygon: labels;;freqs."""
    labs = args[0].split(";;")
    vals = [float(v) for v in args[1].split(";;")]
    W, H = 430, 250
    L, R, T, B = 46, W - 16, 18, H - 38
    mx = max(vals) * 1.15
    step = (R - L) / (len(vals) + 1)
    pts = [(L + step * (i + 1), B - v / mx * (B - T - 8)) for i, v in enumerate(vals)]
    body = _line(L, T, L, B, 1.3) + _line(L, B, R, B, 1.3)
    body += _line(L, B, *pts[0], 1.1, ACC)
    body += _line(*pts[0], *pts[1], 1.1, ACC)
    for a, b in zip(pts[1:], pts[2:]):
        body += _line(*a, *b, 1.1, ACC)
    body += _line(*pts[-1], R, B, 1.1, ACC)
    for i, (p, lb) in enumerate(zip(pts, labs)):
        body += _dot(*p, 2.2, ACC)
        body += _t(p[0], B + 14, lb, size=9)
    body += _t(L - 24, (T + B) / 2, "f", size=10)
    return _svg(W, H, body, args[2] if len(args) > 2 else None)


FIGURES = {
    "numberline": numberline, "venn2": venn2, "venn3": venn3, "triangle": triangle,
    "rtriangle": rtriangle, "plot": plot, "sector": sector, "bar": bar, "hist": hist,
    "vectors": vectors, "circle_angle": circle_angle, "plot2": plot2, "construct": construct,
    "twotri": twotri, "angles": angles, "parallel": parallel, "isosceles": isosceles,
    "cyclic": cyclic, "tangent": tangent, "box": box, "cylinder": cylinder,
    "cone": cone, "sphere": sphere, "tri3": tri3, "extangle": extangle,
    "elevation": elevation, "pt2": pt2, "circle_r": circle_r, "chord": chord,
    "tri_bh": tri_bh, "median": median, "midtriangle": midtriangle, "circlequad": circlequad, "rectcircle": rectcircle, "elev2": elev2, "pyramid": pyramid,
    "broken_tree": broken_tree, "incenter": incenter, "cevian": cevian, "circle_chord": circle_chord, "freqpoly": freqpoly,
}




def figure(name, args):
    fn = FIGURES.get(name)
    if fn is None:
        raise KeyError(f"unknown figure: {name}")
    return fn(args)

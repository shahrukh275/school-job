"""Math/typography helpers shared by all content modules."""
import math

BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def bn(x):
    if isinstance(x, float):
        s = ("%.4f" % x).rstrip("0").rstrip(".")
    else:
        s = str(x)
    return s.translate(BN)


def fr(n, d):
    """Stacked fraction."""
    return (f'<span class="frac"><span class="n">{n}</span>'
            f'<span class="d">{d}</span></span>')


def sq(x):
    return f'{x}<sup>2</sup>'


def cu(x):
    return f'{x}<sup>3</sup>'


def pw(x, p):
    return f'{x}<sup>{p}</sup>'


def rt(x):
    """Square root with overline."""
    return f'<span class="rt">√<span class="rtx">{x}</span></span>'


def ang(*pts):
    return f'∠{"".join(str(p) for p in pts)}'


def tri(*pts):
    return f'△{"".join(str(p) for p in pts)}'


def v(letter, sub=None, arrow=True):
    s = f'{letter}<sub>{sub}</sub>' if sub else letter
    return f'<span class="vec">{s}</span>' if arrow else s


def seg(*pts):
    return f'{"".join(str(p) for p in pts)}'


def deg(x="90"):
    return f'{x}°'


def mul(a, b):
    return f'{a} × {b}'


def ov(x):
    """Overline (for recurring decimals)."""
    return f'<span class="ov">{x}</span>'


def pp(x, p="2"):
    """Parenthesised power, e.g. (√3)^2."""
    return f'({x})<sup>{p}</sup>'


def mm(*xs, sep="−"):
    """Join math parts with a minus sign."""
    return sep.join(xs)


def lg(b, x):
    """Logarithm with subscript base."""
    return f'log<sub>{b}</sub> {x}'

"""Shared drawing helpers: tapered thorn vines and the house palette.

Pure standard library, so the GitHub Action needs no installs.
"""
import math
import os
import random
from xml.sax.saxutils import escape

MONO = "'JetBrains Mono','Cascadia Code',Consolas,monospace"
SANS = "'Segoe UI',Inter,Helvetica,Arial,sans-serif"


#: Set SIGIL_STATIC=1 to render the finished state without animation (previews).
STATIC = bool(os.environ.get("SIGIL_STATIC"))


def anim(attr, hidden, shown, begin, dur, spline=".45 0 .2 1") -> str:
    """Animate from hidden to shown. Starts at 0s and holds the hidden value
    until `begin`, so the element's own attribute can be the finished state:
    a renderer that ignores animation then shows the finished artwork."""
    if STATIC:
        return ""
    total = begin + dur
    if begin <= 0:
        return (f'<animate attributeName="{attr}" values="{hidden};{shown}" keyTimes="0;1" dur="{dur:.2f}s" '
                f'fill="freeze" calcMode="spline" keySplines="{spline}"/>')
    k = begin / total
    return (f'<animate attributeName="{attr}" values="{hidden};{hidden};{shown}" keyTimes="0;{k:.3f};1" '
            f'dur="{total:.2f}s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;{spline}"/>')


def fade_in(content, begin, dur=1.0) -> str:
    return f'<g opacity="1">{anim("opacity", 0, 1, begin, dur, "0 0 1 1")}{content}</g>'


def defs_common() -> str:
    """Gradients and the glow filter every asset shares."""
    return """
  <linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff"/>
    <stop offset=".38" stop-color="#e4e4e7"/>
    <stop offset=".5" stop-color="#52525b"/>
    <stop offset=".58" stop-color="#d4d4d8"/>
    <stop offset="1" stop-color="#8b8b94"/>
  </linearGradient>
  <linearGradient id="thorn" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#f3e8ff"/>
    <stop offset=".45" stop-color="#c084fc"/>
    <stop offset="1" stop-color="#7e22ce"/>
  </linearGradient>
  <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur stdDeviation="2.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>"""


def _bez(c, t):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = c
    u = 1 - t
    return (u ** 3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t ** 3 * x3,
            u ** 3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t ** 3 * y3)


def _fmt(points) -> str:
    return " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


def mirror(ctrl, width):
    return [(width - x, y) for x, y in ctrl]


def vine(ctrl, width=6.0, thorns=6, thorn_len=26.0, side=1, seed=0, lean=0.65, samples=90, base_scale=1.0):
    """A tapered stem along a cubic Bezier with hooked thorns on alternating sides."""
    pts = [_bez(ctrl, i / (samples - 1)) for i in range(samples)]
    tans = []
    for i in range(samples):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, samples - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy) or 1.0
        tans.append((dx / length, dy / length))

    def half(t):
        return (0.35 + width * (1 - t) ** 1.15) / 2

    left, right = [], []
    for i, (p, tg) in enumerate(zip(pts, tans)):
        t = i / (samples - 1)
        n = (-tg[1], tg[0])
        h = half(t)
        left.append((p[0] + n[0] * h, p[1] + n[1] * h))
        right.append((p[0] - n[0] * h, p[1] - n[1] * h))
    body = "M" + _fmt(left + right[::-1]) + "Z"
    center = "M" + _fmt(pts)
    total = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
                for i in range(samples - 1))

    rng = random.Random(seed)
    spikes = []
    for k in range(thorns):
        t = min(max(0.1 + 0.82 * (k + 0.5) / thorns + rng.uniform(-0.03, 0.03), 0.02), 0.97)
        i = int(t * (samples - 1))
        p, tg = pts[i], tans[i]
        n = (-tg[1] * side, tg[0] * side)
        size = thorn_len * (1 - 0.6 * t) * rng.uniform(0.8, 1.15)
        base = max(half(t) * 1.8, 1.1) * base_scale
        d = (n[0] * math.cos(lean) + tg[0] * math.sin(lean),
             n[1] * math.cos(lean) + tg[1] * math.sin(lean))
        tip = (p[0] + d[0] * size, p[1] + d[1] * size)
        b1 = (p[0] - tg[0] * base * 1.7, p[1] - tg[1] * base * 1.7)
        b2 = (p[0] + tg[0] * base * 0.7, p[1] + tg[1] * base * 0.7)
        if base_scale < 1:
            # Needle: near-straight sides along the thorn direction, a slight hook.
            c1 = (b1[0] + d[0] * size * 0.55 - tg[0] * size * 0.02,
                  b1[1] + d[1] * size * 0.55 - tg[1] * size * 0.02)
            c2 = (b2[0] + d[0] * size * 0.45 + tg[0] * size * 0.06,
                  b2[1] + d[1] * size * 0.45 + tg[1] * size * 0.06)
        else:
            c1 = (b1[0] + n[0] * size * 0.62 + tg[0] * size * 0.05,
                  b1[1] + n[1] * size * 0.62 + tg[1] * size * 0.05)
            c2 = (b2[0] + n[0] * size * 0.42 + tg[0] * size * 0.32,
                  b2[1] + n[1] * size * 0.42 + tg[1] * size * 0.32)
        path = (f"M{b1[0]:.1f},{b1[1]:.1f} Q{c1[0]:.1f},{c1[1]:.1f} {tip[0]:.1f},{tip[1]:.1f} "
                f"Q{c2[0]:.1f},{c2[1]:.1f} {b2[0]:.1f},{b2[1]:.1f}Z")
        spikes.append((t, path))
        side = -side
    return {"body": body, "center": center, "length": total, "thorns": spikes, "width": width}


def draw_vine(v, uid, begin=0.0, dur=1.6, fill="url(#thorn)") -> str:
    """The stem grows along its length, each thorn appears as the stem reaches it."""
    length = v["length"] + 2
    out = [
        f'<mask id="m{uid}" maskUnits="userSpaceOnUse"><path d="{v["center"]}" fill="none" '
        f'stroke="#fff" stroke-width="{v["width"] + 8:.1f}" stroke-linecap="round" '
        f'stroke-dasharray="{length:.1f}" stroke-dashoffset="0">'
        + anim("stroke-dashoffset", f"{length:.1f}", 0, begin, dur)
        + "</path></mask>",
        f'<path d="{v["body"]}" fill="{fill}" mask="url(#m{uid})"/>',
    ]
    for t, path in v["thorns"]:
        start = begin + dur * (0.15 + 0.85 * t)
        out.append(
            f'<path d="{path}" fill="{fill}" opacity="1">'
            + anim("opacity", 0, 1, start, 0.35, "0 0 1 1")
            + "</path>"
        )
    return "\n".join(out)


def notched(x, y, w, h, cut=14) -> str:
    """Rectangle with cut corners."""
    pts = [(x + cut, y), (x + w - cut, y), (x + w, y + cut), (x + w, y + h - cut),
           (x + w - cut, y + h), (x + cut, y + h), (x, y + h - cut), (x, y + cut)]
    return "M" + _fmt(pts) + "Z", 2 * (w + h) - 8 * cut + 4 * cut * math.sqrt(2)


def draw_frame(x, y, w, h, begin=0.0, dur=1.4) -> str:
    d, length = notched(x, y, w, h)
    return (
        f'<path d="{d}" fill="#050505" stroke="#1f1f23" stroke-width="1"/>'
        f'<path d="{d}" fill="none" stroke="url(#thorn)" stroke-width="1.3" '
        f'stroke-dasharray="{length:.1f}" stroke-dashoffset="0">'
        + anim("stroke-dashoffset", f"{length:.1f}", 0, begin, dur)
        + "</path>"
    )


def text(x, y, value, size, fill, family=SANS, weight=400, anchor="start", spacing=0, extra="") -> str:
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{spacing}" {extra}>{escape(str(value))}</text>')


def svg(width, height, body, label) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            f"<defs>{defs_common()}</defs>{body}</svg>\n")

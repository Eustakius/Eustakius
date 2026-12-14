"""Build the static artwork: hero, divider and one card per project.

    python scripts/build_assets.py
"""
import base64
import os

from sigil import MONO, SANS, draw_vine, fade_in, svg, text, vine

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")

# Public repositories only.
PROJECTS = [
    ("equalizer-apo-editor", "ApoEditor", "Replacement editor for Equalizer APO, with a live EQ graph.",
     "Python · Qt", "#3572A5"),
    ("mfhp-linux", "mfhp-linux", "Mobile forensics toolkit: ADB extraction, WhatsApp decryption.",
     "Rust", "#dea584"),
    ("vulnerability_monitor", "vulnerability_monitor", "Tracks vulnerabilities across internal systems.",
     "Laravel · Blade", "#f7523f"),
    ("security-management", "security-management", "Threat log, IP blocking and risk tracking.",
     "PHP", "#4F5D95"),
    ("yt-converter", "yt-converter", "YouTube downloader up to 4K, merged with local FFmpeg.",
     "Laravel 11 · React", "#4F5D95"),
    ("return-by-death-visual", "return-by-death-visual", "Swaps the death screen for a full-screen clip and sound.",
     "Java · Paper", "#b07219"),
    ("7-deadly-sins-plugin-1.21.11", "7 Deadly Sins", "70 custom enchantments built around the seven sins.",
     "Java · Paper 1.21", "#b07219"),
    ("FlowType", "FlowType", "Typing speed test with themes and live WPM.",
     "JavaScript", "#f1e05a"),
]


def write(name, content):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    print("wrote", os.path.relpath(path, ROOT))


def hero():
    """The main image, graded dark, with grain and thin hand-drawn needles."""
    W, H = 1200, 600
    with open(os.path.join(OUT, "src", "main.jpg"), "rb") as fh:
        data = base64.b64encode(fh.read()).decode()
    parts = [
        '<filter id="grade" color-interpolation-filters="sRGB">'
        '<feColorMatrix type="saturate" values=".8"/>'
        '<feComponentTransfer><feFuncR type="gamma" exponent="1.25"/>'
        '<feFuncG type="gamma" exponent="1.25"/><feFuncB type="gamma" exponent="1.15"/></feComponentTransfer>'
        "</filter>",
        '<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="4"/>'
        '<feColorMatrix type="saturate" values="0"/>'
        '<feComponentTransfer><feFuncA type="linear" slope=".09"/></feComponentTransfer></filter>',
        '<radialGradient id="vig" cx=".55" cy=".45" r=".75">'
        '<stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".92"/>'
        "</radialGradient>",
        '<linearGradient id="foot" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>',
        f'<rect width="{W}" height="{H}" fill="#000"/>',
        f'<image href="data:image/jpeg;base64,{data}" x="0" y="-8" width="1200" height="675" '
        'preserveAspectRatio="xMidYMid slice" filter="url(#grade)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#vig)"/>',
        f'<rect width="{W}" height="{H}" fill="url(#foot)"/>',
        f'<rect width="{W}" height="{H}" filter="url(#grain)"/>',
    ]
    white = WHITE
    # Asymmetric needles: (control points, width, thorns, length, side, seed, begin, lean)
    lines = [
        ([(-20, 120), (140, 60), (210, 250), (90, 560)], 3.0, 9, 46, 1, 51, 0.2, 0.18),
        ([(880, 620), (930, 560), (1010, 590), (1040, 520)], 2.0, 5, 30, -1, 52, 0.7, 0.25),
        ([(1220, 30), (1060, 70), (1150, 200), (1040, 250)], 2.6, 7, 40, -1, 53, 0.4, 0.2),
        ([(1210, 590), (1100, 520), (1160, 430), (1060, 380)], 1.8, 5, 28, 1, 54, 1.0, 0.3),
        ([(760, -10), (790, 40), (740, 70), (800, 120)], 1.4, 4, 18, 1, 55, 1.3, 0.35),
    ]
    vines = [draw_vine(vine(c, w, n, length, side, seed, lean=lean, base_scale=0.4), f"h{i}", begin, 1.8, fill=white)
             for i, (c, w, n, length, side, seed, begin, lean) in enumerate(lines)]
    parts.append(f'<g opacity=".92">{"".join(vines)}</g>')
    parts.append(fade_in(
        text(64, 532, "EUSTAKIUS", 44, "#f4f4f5", SANS, 300, spacing=22)
        + f'<line x1="66" y1="552" x2="330" y2="552" stroke="#f4f4f5" stroke-opacity=".5" stroke-width="1"/>',
        0.8, 1.2))
    parts.append(text(1180, 588, "art: not mine", 11, "#71717a", MONO, anchor="end", spacing=1))
    write("hero.svg", svg(W, H, "".join(parts), "Eustakius"))


WHITE = "#ececec"


def divider():
    """One asymmetric needle line, left to right."""
    W, H = 1200, 40
    line = vine([(-10, 22), (300, 14), (700, 30), (1210, 18)], 1.8, 14, 14, 1, 61, lean=0.3, base_scale=0.4)
    write("divider.svg", svg(W, H, draw_vine(line, "d", 0.0, 2.2, fill=WHITE), "divider"))


def card(repo, title, desc, tech, colour):
    W, H = 600, 190
    parts = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="#000" stroke="#27272a"/>']
    needle = vine([(W + 10, H - 30), (440, H - 20), (300, H - 44), (180, H - 26)], 1.6, 6, 16, 1, 70,
                  lean=0.3, base_scale=0.4)
    parts.append(draw_vine(needle, "n", 0.2, 1.6, fill=WHITE))
    parts.append(text(36, 70, title, 26, "#f4f4f5", SANS, 300, spacing=1.5))
    parts.append(text(36, 104, desc, 15, "#a1a1aa", SANS))
    parts.append(f'<circle cx="41" cy="140" r="4" fill="{colour}"/>')
    parts.append(text(54, 144, tech, 12, "#71717a", MONO, 500, spacing=1))
    write(f"cards/{repo}.svg", svg(W, H, "".join(parts), f"{title}: {desc}"))


if __name__ == "__main__":
    hero()
    divider()
    for project in PROJECTS:
        card(*project)

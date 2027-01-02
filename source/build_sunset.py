"""Builds the sunset banner, project banners and glossy pill badges used in the README. Run:

    pip install uharfbuzz
    python source/build_sunset.py

To add a badge, add a line to BADGES: file name, label, colour, icon.
An icon is either a name from ICONS below or a file in source/icons (from simpleicons.org, CC0).
Text is saved as outlines because GitHub blocks web fonts inside README images.
"""
import math
import random
import re

from build_assets import HERE, MEDIUM, OUT, SCRIPT, SERIF, Font, Svg

BOLD = Font("Inter-Bold")
BOLD.key = "b"

OUTLINE = "#2a1b2e"
DARK_TEXT, LIGHT_TEXT = "#1f1614", "#f4f1ea"

# ---------- badges ----------
COLOURS = {  # gradient top, gradient bottom, text
    "cream": ("#fffaf0", "#ffe2b4", DARK_TEXT),
    "peach": ("#ffe6d2", "#ffb78f", DARK_TEXT),
    "apricot": ("#ffe6b3", "#f8b866", DARK_TEXT),
    "coral": ("#ffc2ae", "#f28a70", DARK_TEXT),
    "rose": ("#f9cfdb", "#e093b1", DARK_TEXT),
    "lavender": ("#e4d3f4", "#b596d6", DARK_TEXT),
    "plum": ("#8a4a78", "#5a2748", LIGHT_TEXT),
    "indigo": ("#6560a0", "#373663", LIGHT_TEXT),
}

BADGES = [
    # links
    ("portfolio", "Portfolio", "apricot", "globe"),
    ("email", "Email", "coral", "mail"),
    ("github", "GitHub", "indigo", "github"),
    ("linkedin", "LinkedIn", "lavender", "linkedin"),
    # languages
    ("python", "Python", "apricot", "python"),
    ("java", "Java", "coral", "openjdk"),
    ("cpp", "C++", "indigo", "cplusplus"),
    ("javascript", "JavaScript", "cream", "javascript"),
    ("typescript", "TypeScript", "lavender", "typescript"),
    ("html", "HTML", "peach", "html5"),
    ("css", "CSS", "rose", "css3"),
    ("sql", "SQL", "plum", "database"),
    # frameworks and libraries
    ("react", "React", "indigo", "react"),
    ("tailwind-css", "Tailwind CSS", "rose", "tailwindcss"),
    ("threejs", "Three.js", "cream", "threedotjs"),
    # tools
    ("git", "Git", "coral", "git"),
    ("supabase", "Supabase", "plum", "supabase"),
    ("vite", "Vite", "lavender", "vite"),
    ("playwright", "Playwright", "peach", "playwright"),
    ("vercel", "Vercel", "apricot", "vercel"),
    # project actions
    ("live-demo", "Live Demo", "coral", "play"),
    ("source-code", "Source Code", "indigo", "code"),
]

# ---------- badge motion ----------
# SMIL, so it runs by itself inside README images. SMIL has no reduced-motion setting of its own,
# so a small style rule stills the badges for visitors who ask for that.
FLOAT_SECONDS, FLOAT_LIFT, FLOAT_STAGGER = 3.6, 2, 0.45
SHEEN_LOOP, SHEEN_SWEEP, SHEEN_WIDTH = 5.4, 1.1, 30  # seconds, seconds, pixels
CALM = "<style>@media (prefers-reduced-motion:reduce){.float{transform:none!important}.sheen{display:none}}</style>\n"


def float_motion(turn):
    """Neighbours start a little apart. Negative times mean every badge is already mid-float on load."""
    return (
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-FLOAT_LIFT};0 0" keyTimes="0;.5;1" '
        f'calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" dur="{FLOAT_SECONDS}s" '
        f'begin="{turn * FLOAT_STAGGER % FLOAT_SECONDS - FLOAT_SECONDS:.2f}s" repeatCount="indefinite"/>'
    )


def sheen(turn, w, h):
    """A slanted strip of light that crosses the pill, then waits. The golden ratio scatters the timing."""
    start, end = -SHEEN_WIDTH - 4, w + h * 0.37 + 4  # fully off both sides, allowing for the slant
    return (
        f'<g class="sheen" clip-path="url(#face)"><g transform="translate({start} 0)">'
        f'<animateTransform attributeName="transform" type="translate" values="{start} 0;{end:.0f} 0;{end:.0f} 0" '
        f'keyTimes="0;{SHEEN_SWEEP / SHEEN_LOOP:.3f};1" calcMode="spline" keySplines=".4 0 .6 1;0 0 1 1" dur="{SHEEN_LOOP}s" '
        f'begin="{turn * 0.618 % 1 * SHEEN_LOOP - SHEEN_LOOP:.2f}s" repeatCount="indefinite"/>'
        f'<rect width="{SHEEN_WIDTH}" height="{h}" transform="skewX(-20)" fill="url(#light)"/></g></g>'
    )


LINE = 'fill="none" stroke="{0}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {  # drawn in a 24 x 24 box
    "globe": f'<g {LINE}><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2c-6 5.5-6 14.5 0 20M12 2c6 5.5 6 14.5 0 20"/></g>',
    "mail": f'<g {LINE}><rect x="2" y="4" width="20" height="16" rx="3"/><path d="M3 7l9 6.5L21 7"/></g>',
    "database": f'<g {LINE}><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 4 18 4 18 0V5M3 12c0 4 18 4 18 0"/></g>',
    "play": '<path d="M6 3.5L20 12L6 20.5Z" fill="{0}" stroke="{0}" stroke-width="3" stroke-linejoin="round"/>',
    "code": f'<path d="M8 5L1.5 12L8 19M16 5L22.5 12L16 19" {LINE}/>',
}


def icon_markup(name, colour):
    if name in ICONS:
        return ICONS[name].format(colour)
    d = re.search(r'<path d="([^"]+)"', (HERE / "icons" / f"{name}.svg").read_text(encoding="utf-8")).group(1)
    return f'<path d="{d}" fill="{colour}"/>'


def badge(name, label, colour, icon, turn):
    top, bottom, ink = COLOURS[colour]
    height, drop, size, pad, icon_size, gap = 36, 3, 15, 14, 16, 8
    w = round(pad + icon_size + gap + BOLD.width(label, size) + pad)
    svg = Svg(w, height + drop + FLOAT_LIFT, label)
    svg.css = CALM
    svg.add(gradient("fill", [(0, top, 1), (1, bottom, 1)]))
    svg.add(gradient("light", [(0, "#fff", 0), (0.5, "#fff", 0.55), (1, "#fff", 0)], 'x1="0" y1="0" x2="1" y2="0"'))
    svg.add(f'<clipPath id="face"><rect x="2" y="2" width="{w - 4}" height="{height - 4}" rx="11"/></clipPath>')
    shape = f'width="{w - 2}" height="{height - 2}" rx="12"'
    svg.add(f'<g transform="translate(0 {FLOAT_LIFT})">')  # room to rise into
    svg.add(f'<rect x="1" y="{1 + drop}" {shape} fill="{OUTLINE}" stroke="{OUTLINE}" stroke-width="2"/>')
    svg.add(f'<g class="float">{float_motion(turn)}')  # the shadow above stays on the ground
    svg.add(f'<rect x="1" y="1" {shape} fill="url(#fill)" stroke="{OUTLINE}" stroke-width="2"/>')
    shine = 0.32 if ink == LIGHT_TEXT else 0.75
    svg.add(f'<rect x="9" y="4" width="{w - 18}" height="4" rx="2" fill="#fff" opacity="{shine}"/>')
    svg.add(sheen(turn, w, height))  # under the label, so the text stays crisp
    svg.add(f'<g transform="translate({pad} {(height - icon_size) / 2 + 0.5}) scale({icon_size / 24:.4f})">{icon_markup(icon, ink)}</g>')
    svg.text(pad + icon_size + gap, 23.9, label, BOLD, size, ink)
    svg.add("</g></g>")
    svg.save(f"badges/{name}")


# ---------- banner: the same shapes and colours as the portfolio cover ----------
W, H, SCENE_W, HORIZON = 1200, 260, 1440, 189

FAR = [(0, 78), (70, 48), (130, 72), (215, 18), (270, 52), (330, 34), (420, 92), (480, 80), (560, 128), (640, 140), (720, 150), (800, 138), (880, 122), (950, 84), (1010, 96), (1100, 30), (1160, 62), (1230, 12), (1310, 58), (1370, 40), (1440, 74)]
RIDGE = [(0, 104), (60, 92), (150, 120), (240, 88), (310, 118), (390, 128), (470, 158), (560, 172), (660, 184), (790, 184), (880, 170), (960, 150), (1040, 126), (1120, 132), (1210, 94), (1290, 122), (1370, 98), (1440, 112)]
HILLS = [(0, 128), (110, 140), (240, 150), (380, 176), (500, 188), (620, 190), (840, 190), (960, 188), (1080, 172), (1220, 146), (1340, 152), (1440, 132)]
SHORE = [(0, 206), (120, 212), (260, 246), (400, 262), (540, 306), (720, 322), (900, 304), (1040, 268), (1180, 240), (1320, 216), (1440, 200)]
FRONT = [(0, 268), (140, 276), (300, 318), (480, 338), (720, 352), (960, 340), (1140, 314), (1300, 280), (1440, 262)]
TREES = [(14, 276, 92), (52, 280, 70), (88, 282, 104), (130, 290, 78), (168, 296, 88), (212, 306, 60), (262, 318, 66), (330, 330, 44), (392, 336, 34), (1050, 336, 34), (1112, 328, 46), (1176, 314, 64), (1222, 306, 56), (1268, 294, 90), (1308, 286, 74), (1350, 280, 106), (1392, 276, 72), (1428, 272, 94)]
RIPPLES = [(196, 74), (205, 58), (215, 66), (226, 44), (238, 52), (251, 34), (265, 40), (280, 24), (296, 30)]
CLOUD = (
    "M14 60a11 11 0 0 1 2-22 17 17 0 0 1 27-9 27 27 0 0 1 49-9 20 20 0 0 1 32 9 14 14 0 0 1 24 9h22a11 11 0 0 1 0 22z",
    "M66 68a9 9 0 0 1 1-18 15 15 0 0 1 25-7 23 23 0 0 1 42-5 17 17 0 0 1 27 10 12 12 0 0 1 18 3h40a8.5 8.5 0 0 1 0 17z",
)


def sharp(points, floor):
    return f"M0 {floor}L" + "L".join(f"{x} {y}" for x, y in points) + f"L{SCENE_W} {floor}Z"


def smooth(points, floor):
    d, inner = f"M0 {floor}L{points[0][0]} {points[0][1]}", points[1:-1]
    for i, (x, y) in enumerate(inner):
        nx, ny = points[i + 2]
        ex, ey = (nx, ny) if i == len(inner) - 1 else ((x + nx) / 2, (y + ny) / 2)
        d += f"Q{x} {y} {ex} {ey}"
    return d + f"L{SCENE_W} {floor}Z"


def tree(x, base, tall):
    d = ""
    for i, r in enumerate((0, 0.26, 0.52)):
        half = tall * (0.13 + i * 0.055)
        d += f"M{x} {base - tall * (1 - r):.1f}L{x + half:.1f} {base - tall * (0.5 - i * 0.23):.1f}H{x - half:.1f}Z"
    return d + f"M{x - 2} {base - tall * 0.1:.1f}h4v{tall * 0.1 + 14:.1f}h-4Z"


def tracked(svg, cx, y, text, font, size, fill, spacing):
    """Centred text with letter spacing."""
    x = cx - (sum(font.width(c, size) for c in text) + spacing * (len(text) - 1)) / 2
    for c in text:
        svg.text(x, y, c, font, size, fill)
        x += font.width(c, size) + spacing


def gradient(name, stops, extra='x1="0" y1="0" x2="0" y2="1"', kind="linearGradient"):
    body = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<{kind} id="{name}" {extra}>{body}</{kind}>'


def banner():
    svg = Svg(W, H, "Song Tung Lynn. CS Student, Interactive Web and AI.")
    svg.add(gradient("sky", [(0, "#b596d6", 1), (0.26, "#e79cc0", 1), (0.48, "#ffa99c", 1), (0.64, "#ffc48e", 1), (0.8, "#ffe3b0", 1)]))
    svg.add(gradient("glow", [(0.3, "#fff0b8", 0.9), (0.6, "#ffe3a0", 0.35), (1, "#ffdf9c", 0)], "", "radialGradient"))
    svg.add(gradient("water", [(0, "#ffd49a", 1), (1, "#e58a80", 1)]))
    svg.add(gradient("lavender", [(0, "#f3d9f2", 0.75), (1, "#d9b2e0", 0.15)]))
    svg.add(gradient("peach", [(0, "#ffe6d2", 0.75), (1, "#ffc9b4", 0.15)]))
    drop = 4
    frame = f'x="1.5" y="1.5" width="{W - 3}" height="{H - drop - 3}" rx="20"'
    svg.add(f'<clipPath id="frame"><rect {frame}/></clipPath>')
    svg.add(f'<rect x="1.5" y="{1.5 + drop}" width="{W - 3}" height="{H - drop - 3}" rx="20" fill="{OUTLINE}" stroke="{OUTLINE}" stroke-width="3"/>')
    svg.add(f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="url(#sky)"/>')
    svg.add('<circle cx="600" cy="196" r="105" fill="url(#glow)"/><circle cx="600" cy="196" r="40" fill="#fdeebb"/>')

    for x, y, scale, tint, flip in [(36, 26, 0.85, "lavender", 1), (1166, 20, 0.9, "lavender", -1), (330, 84, 0.52, "peach", -1), (884, 88, 0.5, "peach", 1)]:
        svg.add(
            f'<g transform="translate({x} {y}) scale({scale * flip} {scale})" fill="url(#{tint})">'
            f'<path opacity=".6" d="{CLOUD[0]}"/><path d="{CLOUD[1]}"/></g>'
        )
    for x, y, scale in [(1010, 92, 0.8), (1036, 80, 0.62), (1046, 101, 0.54), (1070, 89, 0.44)]:
        svg.add(f'<path transform="translate({x} {y}) scale({scale})" d="M1 3.5Q7 .5 12 8Q17 .5 23 3.5" fill="none" stroke="#8d4260" stroke-width="2" stroke-linecap="round" opacity=".75"/>')

    # The land is flattened less than the canvas; the lake runs off the bottom edge instead.
    sx, sy, shoreline = W / SCENE_W, 0.5, 206
    top = shoreline - HORIZON * sy
    svg.add(f'<g transform="translate(0 {top}) scale({sx:.5f} {sy})">')
    svg.add(f'<path d="{sharp(FAR, 190)}" fill="#dc8a80"/><path d="{sharp(RIDGE, 190)}" fill="#b9616f"/><path d="{smooth(HILLS, 190)}" fill="#8d4260"/>')
    svg.add(f'<rect y="{HORIZON}" width="{SCENE_W}" height="201" fill="url(#water)"/>')
    svg.add(f'<path d="{sharp(RIDGE, 190)}" fill="#b9616f" opacity=".28" transform="matrix(1 0 0 -.8 0 342)"/>')
    for i, (y, half) in enumerate(RIPPLES[:7]):
        svg.add(f'<rect x="{720 - half + (7 if i % 2 else -5)}" y="{y}" width="{half * 2}" height="4" rx="2" fill="#fff3d2" opacity="{0.9 - i * 0.07:.2f}"/>')
    svg.add(f'<path d="{smooth(SHORE, 640)}" fill="#652a4c"/><path d="{smooth(FRONT, 640)}" fill="#40173a"/></g>')
    trees = "".join(tree(round(x * sx, 1), round(top + base * sy, 1), tall * 0.55) for x, base, tall in TREES)
    svg.add(f'<path d="{trees}" fill="#40173a"/></g>')

    # Text sits in the middle of the frame, over the sun; the ink is dark enough to read on the ridges.
    ink = "#2e0a18"
    svg.add('<g id="title">')
    svg.text(W / 2 - 2, 126.5, "Song Tung Lynn", SCRIPT, 66, ink, "middle", f' stroke="{ink}" stroke-width="10"')
    tracked(svg, W / 2, 177.5, "CS STUDENT \u00b7 INTERACTIVE WEB & AI", MEDIUM, 15.5, ink, 3.6)
    svg.add("</g>")
    svg.add(f'<rect {frame} fill="none" stroke="{OUTLINE}" stroke-width="3"/>')
    svg.save("banner")


# ---------- project banners: one evening, from golden hour to midnight ----------
PW, PH = 800, 180
CREAM, PLUM_INK = "#fff3e6", "#4a1630"


def star(x, y, r, fill, opacity=1.0):
    q = r * 0.18
    return f'<path transform="translate({x} {y})" d="M0 {-r}Q{q:.1f} {-q:.1f} {r} 0Q{q:.1f} {q:.1f} 0 {r}Q{-q:.1f} {q:.1f} {-r} 0Q{-q:.1f} {-q:.1f} 0 {-r}Z" fill="{fill}" opacity="{opacity}"/>'


def glow(svg, x, y, r, colour, strength):
    svg.add(gradient("halo", [(0, colour, strength), (0.5, colour, strength * 0.4), (1, colour, 0)], "", "radialGradient"))
    svg.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#halo)"/>')


def art_worksheet(svg):
    glow(svg, 610, 84, 190, "#fffbe8", 0.95)
    line = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'

    def sheet(x, y, tilt, fill, front):
        svg.add(f'<g transform="translate({x} {y}) rotate({tilt})"><rect x="-62" y="-74" width="124" height="164" rx="6" fill="{fill}" stroke="{OUTLINE}" stroke-width="2.5"/>')
        grid = "".join(f"M-62 {v}H62" for v in range(-46, 90, 14)) + "".join(f"M{v} -74V90" for v in range(-48, 62, 14))
        svg.add(f'<path d="{grid}" stroke="#e8a06a" stroke-width="1" opacity=".38"/>')
        if front:
            svg.add(f'<rect x="-48" y="-62" width="62" height="8" rx="4" fill="{PLUM_INK}"/>')
            for i, width in enumerate((58, 46, 62)):
                v = -32 + i * 32
                svg.add(f'<rect x="-48" y="{v}" width="18" height="18" rx="4" fill="#fffaf0" stroke="{OUTLINE}" stroke-width="2.2"/>')
                svg.add(f'<path d="M-44 {v + 8}l5 6L-27 {v - 3}" {line} stroke="#d0533f" stroke-width="4"/>')
                svg.add(f'<path d="M-18 {v + 9}h{width}" {line} stroke="{PLUM_INK}" stroke-width="3.5" opacity=".5"/>')
        svg.add("</g>")

    sheet(540, 104, -13, "#ffe2c4", False)
    sheet(684, 106, 12, "#ffe9cf", False)
    sheet(608, 92, -2, "#fffaf0", True)
    svg.add(f'<g transform="translate(716 92) rotate(28)" stroke="{OUTLINE}" stroke-width="2.5" stroke-linejoin="round">')
    svg.add('<path d="M-9 -58h18v86h-18z" fill="#f8b866"/><path d="M-9 -58v-8a6 6 0 0 1 6-6h6a6 6 0 0 1 6 6v8z" fill="#e88a8f"/><path d="M-9 28h18L0 52z" fill="#fff0d8"/>')
    svg.add(f'<path d="M-3.5 43h7L0 52z" fill="{OUTLINE}"/><path d="M-2 -56v82" stroke="#fff" stroke-width="3" opacity=".5"/></g>')


def art_particles(svg):
    cx, cy, radius, rng = 620, 88, 70, random.Random(11)
    glow(svg, cx, cy, 150, "#ffb08f", 0.75)
    points = []
    for i in range(170):  # evenly spread over a sphere, then tipped forward
        y = 1 - 2 * (i + 0.5) / 170
        r, a = math.sqrt(1 - y * y), i * math.pi * (3 - math.sqrt(5))
        x, z = r * math.cos(a), r * math.sin(a)
        points.append((x, y * 0.92 - z * 0.39, y * 0.39 + z * 0.92))
    lines = ""
    for i, p in enumerate(points):
        for q in points[i + 1:]:
            if p[2] > 0 and q[2] > 0 and math.dist(p, q) < 0.29:
                lines += f"M{cx + p[0] * radius:.1f} {cy + p[1] * radius:.1f}L{cx + q[0] * radius:.1f} {cy + q[1] * radius:.1f}"
    svg.add(f'<path d="{lines}" stroke="#ffd9c4" stroke-width="1" opacity=".5"/>')
    for x, y, z in sorted(points, key=lambda p: p[2]):
        svg.add(f'<circle cx="{cx + x * radius:.1f}" cy="{cy + y * radius:.1f}" r="{1.7 + (z + 1) * 0.8:.1f}" fill="{"#fff3e6" if z > 0 else "#ffc2ae"}" opacity="{0.5 + (z + 1) * 0.25:.2f}"/>')
    strays = []
    for _ in range(46):
        a, d = rng.uniform(0, math.tau), radius * (1.12 + abs(rng.gauss(0, 0.55)))
        x, y = cx + math.cos(a) * d * 1.25, cy + math.sin(a) * d * 0.95
        if 440 < x < 785 and 10 < y < 160:
            strays.append((x, y))
            svg.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.uniform(1.3, 3):.1f}" fill="#ffe0cc" opacity="{rng.uniform(0.45, 0.95):.2f}"/>')
    links = "".join(f"M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}" for i, p in enumerate(strays) for q in strays[i + 1:] if math.dist(p, q) < 34)
    svg.add(f'<path d="{links}" stroke="#ffe0cc" stroke-width="1" opacity=".45"/>')


def art_flashcards(svg):
    glow(svg, 610, 88, 170, "#e7b7dc", 0.5)
    for x, y, tilt, fill in [(556, 92, -15, "#8f79b8"), (582, 88, -7, "#c9a3cf"), (614, 86, 4, "#fff3e6")]:
        svg.add(f'<g transform="translate({x} {y}) rotate({tilt})"><rect x="-84" y="-52" width="168" height="104" rx="12" fill="{fill}" stroke="{OUTLINE}" stroke-width="2.5"/>')
        if fill == "#fff3e6":
            svg.text(-64, 2, "?", SERIF, 54, "#6b3f78", extra=' stroke="#6b3f78" stroke-width="26"')
            svg.add('<path d="M-22 -24H60M-22 -6H38" stroke="#54477a" stroke-width="6" stroke-linecap="round" opacity=".55"/>')
            svg.add('<path d="M-62 30H62" stroke="#dccbe4" stroke-width="9" stroke-linecap="round"/><path d="M-62 30H22" stroke="#e58a80" stroke-width="9" stroke-linecap="round"/>')
        svg.add("</g>")
    # a ring for how much of the deck is mastered
    around = 2 * math.pi * 20
    svg.add(f'<circle cx="736" cy="112" r="20" fill="#373663" stroke="#8f86c4" stroke-width="7"/><circle cx="736" cy="112" r="20" fill="none" stroke="#ffc48e" stroke-width="7" stroke-linecap="round" stroke-dasharray="{around * 0.7:.1f} {around:.1f}" transform="rotate(-90 736 112)"/>')
    for args in [(728, 42, 15, "#ffe3b0"), (758, 66, 7, "#ffe3b0", 0.8), (462, 36, 9, "#ffe3b0", 0.85), (700, 20, 5, "#fff3e6", 0.8)]:
        svg.add(star(*args))


def art_hogwarts(svg):
    rng = random.Random(4)
    for _ in range(75):
        x, y = rng.uniform(12, 788), rng.uniform(8, 120)
        if (x < 320 and y > 24) or x > 680:  # keep clear of the title and the moon
            continue
        svg.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(0.7, 1.8):.1f}" fill="#fff3e6" opacity="{rng.uniform(0.3, 0.85):.2f}"/>')
    glow(svg, 596, 92, 165, "#ffb35c", 0.75)
    svg.add('<path d="M742 22A31 31 0 1 0 764 73A26 26 0 0 1 742 22Z" fill="#ffe9b8"/>')
    for args in [(690, 32, 9, "#ffe9b8"), (476, 44, 10, "#ffe9b8", 0.9), (700, 112, 6, "#fff3e6", 0.8), (448, 96, 5, "#fff3e6", 0.7)]:
        svg.add(star(*args))
    edge = f'stroke="{OUTLINE}" stroke-width="2.5" stroke-linejoin="round"'
    # parchment scroll, curled at both ends
    svg.add(f'<path d="M524 94H668V154H524Z" fill="#ffe4b3" {edge}/>')
    svg.add('<path d="M546 110H646M546 123H632M546 136H612" stroke="#a5673f" stroke-width="4" stroke-linecap="round" opacity=".6"/>')
    for x in (510, 666):
        svg.add(f'<rect x="{x}" y="86" width="16" height="76" rx="8" fill="#f3bf78" {edge}/>')
    svg.add(star(636, 138, 9, "#d0533f"))
    # owl perched on the scroll
    owl = "#33203f"
    svg.add(f'<path d="M574 22Q580 30 596 30Q612 30 618 22Q624 36 621 50Q628 76 612 92Q596 100 580 92Q564 76 571 50Q568 36 574 22Z" fill="{owl}" stroke="#ffcf8a" stroke-width="2" stroke-linejoin="round"/>')
    svg.add('<path d="M583 70q4 5 8 0M592 70q4 5 8 0M601 70q4 5 8 0M587 79q4 5 8 0M597 79q4 5 8 0" fill="none" stroke="#ffcf8a" stroke-width="1.8" stroke-linecap="round" opacity=".7"/>')
    for x in (585, 607):
        svg.add(f'<circle cx="{x}" cy="46" r="9" fill="#ffd27f"/><circle cx="{x}" cy="46" r="4.2" fill="{OUTLINE}"/>')
    svg.add('<path d="M592 53h8l-4 8z" fill="#f28a70"/><path d="M584 95v5M590 96v5M602 96v5M608 95v5" stroke="#f8b866" stroke-width="3" stroke-linecap="round"/>')


PROJECTS = [  # file name, title lines, text colour, sky from left to right, far and near hills, artwork
    ("worksheet-studio", ["Worksheet Studio"], PLUM_INK, ("#fff0d4", "#ffdcae", "#ffb98a"), ("#f4a77f", "#dc8a80"), art_worksheet),
    ("particle-field", ["Particle Field"], "#3d1029", ("#ffb59c", "#dd7f95", "#6b2f5a"), ("#b9587a", "#652a4c"), art_particles),
    ("flashcards", ["Flashcards"], CREAM, ("#865a88", "#62508a", "#3d3a6e"), ("#574479", "#373060"), art_flashcards),
    ("hogwarts-spells", ["The Hogwarts", "Book of Spells"], CREAM, ("#2d2a58", "#1a2048", "#0d1230"), ("#1d1f45", "#0b0f28"), art_hogwarts),
]


def project(name, lines, ink, sky, hills, art):
    svg = Svg(PW, PH, " ".join(lines))
    svg.add(gradient("sky", [(0, sky[0], 1), (0.5, sky[1], 1), (1, sky[2], 1)], 'x1="0" y1="0" x2="1" y2=".25"'))
    svg.add(f'<clipPath id="frame"><rect x="1.5" y="1.5" width="{PW - 3}" height="{PH - 3}" rx="18"/></clipPath>')
    svg.add(f'<g clip-path="url(#frame)"><rect width="{PW}" height="{PH}" fill="url(#sky)"/>')
    # the cover's mountains run along the foot of every banner
    svg.add(f'<g transform="translate(0 124) scale({PW / SCENE_W:.5f} .3)"><path d="{sharp(RIDGE, 200)}" fill="{hills[0]}" opacity=".7"/><path d="{smooth(HILLS, 200)}" fill="{hills[1]}" opacity=".85"/></g>')
    art(svg)
    size = 50
    y = 98 if len(lines) == 1 else 72
    for i, line in enumerate(lines):
        svg.text(36, y + i * 52, line, SERIF, size, ink, extra=f' stroke="{ink}" stroke-width="20"')
    svg.add(f'</g><rect x="3.5" y="3.5" width="{PW - 7}" height="{PH - 7}" rx="16" fill="none" stroke="#fff" stroke-width="1.5" opacity=".28"/>')
    svg.add(f'<rect x="1.5" y="1.5" width="{PW - 3}" height="{PH - 3}" rx="18" fill="none" stroke="{OUTLINE}" stroke-width="3"/>')
    svg.save(f"projects/{name}")


if __name__ == "__main__":
    for folder in ("badges", "projects"):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
    banner()
    for args in PROJECTS:
        project(*args)
    for turn, args in enumerate(BADGES):
        badge(*args, turn)
    print(f"Built banner.svg, {len(PROJECTS)} project banners and {len(BADGES)} badges in {OUT}")

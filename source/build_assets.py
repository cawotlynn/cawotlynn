"""Builds every SVG in ../assets. Edit the settings below, then run:

    pip install uharfbuzz
    python build_assets.py

Text is saved as outlines because GitHub blocks web fonts inside README images.
All motion is CSS inside the SVG, and it is switched off for visitors who prefer reduced motion.
"""
import math
from pathlib import Path

import uharfbuzz as hb

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"

# Palette: ink, paper, maroon. MUTED is paper toned down; BLUSH is maroon tinted for dark surfaces.
INK, INK_LINE = "#1C1917", "#4A423D"
PAPER, MUTED = "#FAF7F2", "#CFC6BC"
MAROON, MAROON_DARK, BLUSH = "#6E1B2A", "#551420", "#E9B9B0"

PASTEL = {"maroon": MAROON, "blush": "#EFC3BA", "butter": "#F3DFA8", "sage": "#CBD8BC", "blue": "#C3D3DE"}

# ---------- header ----------
NAME = "Song Tung Lynn"
SUBTITLES = ["CS (AI) @ Universiti Malaya", "Code \u00b7 Design \u00b7 AI"]
KEYS = [("L", "blush"), ("Y", "ink"), ("N", "paper"), ("N", "blush")]
WAVE_COUNT = "1"  # "infinite" repeats the keycap wave every 8 seconds

# ---------- pills: file name, label, colour, icon ----------
PILLS = [
    ("contact-portfolio", "View portfolio", "maroon", None),
    ("contact-cv", "Read my CV", "butter", None),
    ("contact-linkedin", "LinkedIn", "blue", None),
    ("contact-email", "Email me", "sage", None),
    ("action-demo", "Demo", "blush", "play"),
    ("action-code", "Code", "blue", "code"),
    ("skill-typescript", "TypeScript", "blush", None),
    ("skill-javascript", "JavaScript", "blush", None),
    ("skill-html-css", "HTML/CSS", "blush", None),
    ("skill-java", "Java", "blush", None),
    ("skill-python", "Python", "blush", None),
    ("skill-react", "React", "butter", None),
    ("skill-tailwind-css", "Tailwind CSS", "butter", None),
    ("skill-threejs", "Three.js", "butter", None),
    ("skill-supabase", "Supabase", "butter", None),
    ("skill-vite", "Vite", "sage", None),
    ("skill-playwright", "Playwright", "sage", None),
    ("skill-git", "Git", "sage", None),
]

# ---------- project banners: file name, title, three tags at most ----------
BANNERS = [
    ("worksheet-studio", "Worksheet Studio", ["React", "TypeScript", "Supabase"]),
    ("particle-field", "Particle Field", ["JavaScript", "Three.js", "MediaPipe"]),
    ("flashcards", "Flashcards", ["TypeScript", "Vite", "Playwright"]),
]


# ---------- text as outlines ----------
class Font:
    def __init__(self, file):
        self.key = "".join(c for c in file if c.isupper())
        face = hb.Face(hb.Blob.from_file_path(str(HERE / "fonts" / f"{file}.ttf")))
        self.font, self.upem = hb.Font(face), face.upem

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf)
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def width(self, text, size):
        return sum(p.x_advance for _, p in self.shape(text)) * size / self.upem

    def outline(self, gid):
        d = []
        n = lambda *v: " ".join(str(round(x)) for x in v)
        funcs = hb.DrawFuncs()
        funcs.set_move_to_func(lambda x, y, _: d.append("M" + n(x, y)))
        funcs.set_line_to_func(lambda x, y, _: d.append("L" + n(x, y)))
        funcs.set_quadratic_to_func(lambda a, b, x, y, _: d.append("Q" + n(a, b, x, y)))
        funcs.set_cubic_to_func(lambda a, b, c, e, x, y, _: d.append("C" + n(a, b, c, e, x, y)))
        funcs.set_close_path_func(lambda _: d.append("Z"))
        self.font.draw_glyph(gid, funcs, None)
        return "".join(d)


SANS, MEDIUM = Font("Inter-Regular"), Font("Inter-Medium")
SERIF, SCRIPT, CJK = Font("HinaMincho-Latin"), Font("PinyonScript-Latin"), Font("HinaMincho-CJK")
SERIF.key, CJK.key, SANS.key, MEDIUM.key, SCRIPT.key = "s", "c", "r", "m", "p"


class Svg:
    """Collects shapes. Each glyph is stored once and reused."""

    def __init__(self, w, h, label):
        self.w, self.h, self.label, self.glyphs, self.body, self.css = w, h, label, {}, [], ""

    def add(self, markup):
        self.body.append(markup)

    def text(self, x, y, text, font, size, fill, anchor="start", extra="", typed=None):
        """`typed` is (start, seconds per letter). It makes the letters appear one at a time."""
        if anchor == "middle":
            x -= font.width(text, size) / 2
        s, pen, uses = size / font.upem, 0, []
        for i, (info, pos) in enumerate(font.shape(text)):
            gid = f"{font.key}{info.codepoint}"
            delay = f' class="k" style="animation-delay:{typed[0] + i * typed[1]:.2f}s"' if typed else ""
            path = self.glyphs.get(gid) or font.outline(info.codepoint)
            if path:
                self.glyphs[gid] = path
                uses.append(f'<use href="#{gid}" x="{pen + pos.x_offset}"{delay}/>')
            pen += pos.x_advance
        self.add(f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f} {-s:.5f})" fill="{fill}"{extra}>{"".join(uses)}</g>')

    def save(self, name):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.glyphs.items())
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{self.label}">\n'
            f"<title>{self.label}</title>\n{self.css}<defs>{defs}</defs>\n" + "\n".join(self.body) + "\n</svg>\n",
            encoding="utf-8",
        )


# ---------- keycaps, same projection as the portfolio ----------
U, V, STEPS, KEY_H, TAPER = (88, 33), (-36, 84), 7, 46, 0.09


def project(x, y, z=0):
    return x * U[0] + y * V[0], x * U[1] + y * V[1] - z


def key_outline(x, y, inset, r, z):
    x0, y0, x1, y1 = x + inset, y + inset, x + 1 - inset, y + 1 - inset
    pts = []
    for cx, cy, start in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        for i in range(STEPS + 1):
            a = math.radians(start + i / STEPS * 90)
            pts.append(project(cx + math.cos(a) * r, cy + math.sin(a) * r, z))
    return pts


def path(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def hull(points):
    def half(pts):
        chain = []
        for p in pts:
            while len(chain) > 1:
                a, b = chain[-2:]
                if (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0:
                    break
                chain.pop()
            chain.append(p)
        return chain[:-1]

    pts = sorted(points)
    return half(pts) + half(pts[::-1])


TONES = {  # top, dish, right side, front, letter
    "paper": ("#FFFDF9", "#FAF7F2", "#EADFCE", "#CDBCA3", INK),
    "blush": ("#F4E6E8", "#F9EFF0", "#DCB5B9", "#BF8B91", MAROON),
    "ink": ("#2B2623", "#352F2B", "#171412", "#0E0C0B", PAPER),
}


def keycap(svg, x, y, label, tone, lift=0):
    top_c, dish, right, front, ink = TONES[tone]
    lower, upper = key_outline(x, y, 0, 0.17, lift), key_outline(x, y, TAPER, 0.2, KEY_H + lift)
    corner = STEPS + 1 + STEPS // 2
    svg.add(f'<g stroke="{INK}" stroke-width="2.2" stroke-linejoin="round">')
    svg.add(f'<path d="{path(hull(lower + upper))}" fill="{front}"/>')
    svg.add(f'<path d="{path(upper[: corner + 1] + lower[: corner + 1][::-1])}" fill="{right}" stroke="none"/>')
    svg.add(f'<path d="{path(hull(lower + upper))}" fill="none"/><path d="{path(upper)}" fill="{top_c}"/>')
    svg.add(f'<path d="{path(key_outline(x, y, TAPER + 0.09, 0.17, KEY_H + lift))}" fill="{dish}" stroke="none"/></g>')
    tx, ty = project(x + 0.5, y + 0.5, KEY_H + lift)
    svg.add(f'<g transform="matrix(.88 .33 -.36 .84 {tx:.1f} {ty:.1f})">')
    svg.text(0, 18, label, SERIF, 52, ink, "middle", f' stroke="{ink}" stroke-width="22"')
    svg.add("</g>")


def panel(svg, w, h, fill):
    """The frame every banner shares: 2 px ink border and a hard offset shadow."""
    svg.add(f'<rect x="{SHADOW}" y="{SHADOW}" width="{w}" height="{h}" rx="14" fill="{BLUSH}"/>')
    svg.add(f'<rect width="{w}" height="{h}" rx="14" fill="{fill}"/>')


def border(svg, w, h):
    svg.add(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13" fill="none" stroke="{INK}" stroke-width="2"/>')


SHADOW = 6


def sparkle(svg, x, y, size, seconds, delay):
    q = size * 0.2
    star = f"M0 {-size}Q{q} {-q} {size} 0Q{q} {q} 0 {size}Q{-q} {q} {-size} 0Q{-q} {-q} 0 {-size}Z"
    svg.add(
        f'<g transform="translate({x} {y}) rotate(12)"><g class="s" style="animation-duration:{seconds}s;animation-delay:{delay}s" '
        f'stroke="{INK}" stroke-width="1.6" stroke-linejoin="round">'
        f'<path d="{star}" transform="translate({size * .14:.1f} {size * .2:.1f})" fill="{INK}"/>'
        f'<path d="{star}" fill="{PASTEL["butter"]}"/></g></g>'
    )


def header():
    w, h = 818, 264
    svg = Svg(w + SHADOW, h + SHADOW, f"Hello, I'm {NAME}. {SUBTITLES[0]}. {SUBTITLES[1]}.")
    panel(svg, w, h, MAROON)
    svg.text(46, 62, "Hello, I\u2019m", SERIF, 25, BLUSH)

    # Type each line, and note where the cursor is at every moment.
    lines = [(42, 130, NAME, SCRIPT, 72, PAPER, 0.09), (46, 188, SUBTITLES[0], SERIF, 26, PAPER, 0.045), (46, 223, SUBTITLES[1], SERIF, 26, BLUSH, 0.045)]
    clock, stops, wave_start = 0.5, [], 0
    for x, y, text, font, size, fill, pace in lines:
        svg.text(x, y, text, font, size, fill, typed=(clock, pace))
        pen, tall = x, 1 if font is SCRIPT else 0.48
        stops.append((clock - 0.25, x, y, tall))
        for i, (_, pos) in enumerate(font.shape(text)):
            if text == NAME and i == NAME.rindex(" ") + 1:
                wave_start = clock + i * pace  # the keys move as "Lynn" is typed
            pen += pos.x_advance * size / font.upem
            stops.append((clock + i * pace, pen + 8, y, tall))
        clock += len(text) * pace + 0.45
    end = stops[-1][0]
    move = lambda x, y, tall: f"transform:translate({x:.1f}px,{y + 6}px) scaleY({tall})"
    frames = "".join(f"{max(t, 0) / end * 100:.2f}%{{{move(x, y, t2)}}}" for t, x, y, t2 in [(0, *stops[0][1:])] + stops)
    svg.add(f'<g class="c"><rect class="b" y="-56" width="2.5" height="56" fill="{BLUSH}"/></g>')

    svg.add('<g transform="translate(560 84) scale(.63)">')
    for i in range(len(KEYS)):
        svg.add(f'<g transform="translate(12 12)"><path class="w d" style="animation-delay:{wave_start + i * .16:.2f}s" d="{path(key_outline(i * 1.1, 0, 0, .17, 0))}" fill="{MAROON_DARK}"/></g>')
    for i, (letter, tone) in enumerate(KEYS):
        svg.add(f'<g class="w" style="animation-delay:{wave_start + i * .16:.2f}s">')
        keycap(svg, i * 1.1, 0, letter, tone)
        svg.add("</g>")
    svg.add("</g>")
    for args in [(716, 62, 17, 3.2, 0.4), (760, 98, 9, 2.6, 1.3), (556, 198, 8, 2.9, 0.9), (598, 222, 13, 3.6, 1.9)]:
        sparkle(svg, *args)
    border(svg, w, h)

    svg.css = f"""<style>
.c{{{move(*stops[-1][1:])}}}
@media (prefers-reduced-motion:no-preference){{
.k{{animation:type 1ms both}}
.c{{animation:move {end:.2f}s step-end both}}
.b{{animation:blink 1.1s step-end {end:.2f}s infinite}}
.w{{animation:wave 8s ease-in-out {WAVE_COUNT} both}}
.d{{animation-name:shade}}
.s{{transform-box:fill-box;transform-origin:center;animation:twinkle 3s ease-in-out infinite}}
}}
@keyframes type{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes wave{{0%,11%,100%{{transform:translateY(0)}}4.5%{{transform:translateY(-26px)}}8.5%{{transform:translateY(3px)}}}}
@keyframes shade{{0%,11%,100%{{transform:none;opacity:1}}4.5%{{transform:translate(12px,10px);opacity:.6}}}}
@keyframes twinkle{{0%,100%{{transform:scale(1);opacity:1}}50%{{transform:scale(.55) rotate(20deg);opacity:.45}}}}
@keyframes move{{{frames}}}
</style>
"""
    svg.save("header")


# ---------- banner artwork, drawn around (0, 0) ----------
def art_worksheet(svg):
    def sheet(tilt, x, fill, body):
        svg.add(f'<g transform="translate({x} 6) rotate({tilt})"><rect x="-56" y="-76" width="112" height="152" rx="4" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
        body()
        svg.add("</g>")

    rule = lambda y, w, x=-42: svg.add(f'<path d="M{x} {y}h{w}" stroke="{INK}" stroke-width="2" stroke-linecap="round" opacity=".5"/>')

    def english():
        svg.text(-42, -48, "English", SERIF, 17, INK)
        for y in (-30, -14, 2, 18, 34, 50):
            rule(y, 60)

    def chinese():
        svg.text(2, -46, "中文", CJK, 20, INK)
        for y in (-30, -14, 2, 18, 34, 50):
            rule(y, 48, -6)

    def maths():
        svg.text(-42, -48, "Fractions", SERIF, 17, MAROON)
        svg.add(f'<circle cx="-18" cy="-8" r="22" fill="none" stroke="{INK}" stroke-width="2"/>')
        svg.add(f'<path d="M-18 -8V-30A22 22 0 1 1 -40 -8Z" fill="{MAROON}"/><path d="M-18 -30V14M-40 -8H4" stroke="{INK}" stroke-width="2"/>')
        svg.text(28, -12, "3", SERIF, 22, INK, "middle")
        svg.add(f'<path d="M18 -7h20" stroke="{INK}" stroke-width="2"/>')
        svg.text(28, 12, "4", SERIF, 22, INK, "middle")
        for y, w in ((36, 70), (52, 46)):
            svg.add(f'<rect x="-42" y="{y - 5}" width="9" height="9" rx="1.5" fill="none" stroke="{INK}" stroke-width="1.6"/>')
            rule(y, w - 16, -26)

    sheet(-11, -84, BLUSH, english)
    sheet(11, 84, BLUSH, chinese)
    sheet(0, 0, PAPER, maths)


def art_particles(svg):
    count, radius, dots = 620, 76, {1: [], 2: [], 3: []}
    for i in range(count):
        y = 1 - 2 * (i + 0.5) / count
        r, a = math.sqrt(1 - y * y), i * math.pi * (3 - math.sqrt(5))
        x, z = r * math.cos(a), r * math.sin(a)
        y, z = y * 0.92 - z * 0.39, y * 0.39 + z * 0.92
        px, py = x * radius, y * radius
        rand = lambda k: math.modf(math.sin(i * 12.9898 + k * 78.233) * 43758.5453)[0]  # -1 to 1, same every run
        edge = (x - y) / math.sqrt(2) - 0.42  # how far into the corner that is bursting
        if edge > 0:
            fly = edge * (18 + 150 * abs(rand(1)) ** 2)
            px += fly * (1 + 0.5 * rand(2))
            py -= fly * (0.42 + 0.5 * rand(3))
        depth = 1 if z < -0.25 else 2 if z < 0.45 else 3
        if abs(py) < 92:
            dots[depth].append((px, py))
    for depth, (size, fill, alpha) in {1: (0.9, BLUSH, 0.45), 2: (1.25, BLUSH, 0.85), 3: (1.6, PAPER, 1)}.items():
        d = "".join(f"M{x:.1f} {y:.1f}h0" for x, y in dots[depth])
        svg.add(f'<path d="{d}" stroke="{fill}" stroke-width="{size * 2}" stroke-linecap="round" opacity="{alpha}"/>')


def art_flashcards(svg):
    box = 'x="-112" y="-60" width="224" height="120" rx="8"'
    svg.add(f'<rect {box} transform="rotate(-9) translate(-6 -4)" fill="{MAROON}" stroke="{INK}" stroke-width="2"/>')
    svg.add(f'<rect {box} transform="rotate(-4) translate(-2 -2)" fill="{MAROON_DARK}" stroke="{INK}" stroke-width="2"/>')
    svg.add(f'<g transform="rotate(2) translate(4 4)"><rect {box} fill="{PAPER}" stroke="{INK}" stroke-width="2"/>')
    svg.text(0, -8, "What is a closure?", SERIF, 23, INK, "middle")
    x = -98
    for label, w in (("Again", 48), ("Hard", 44), ("Good", 48), ("Easy", 44)):
        on = label == "Good"
        svg.add(f'<rect x="{x}" y="22" width="{w}" height="22" rx="11" fill="{MAROON if on else "none"}" stroke="{MAROON if on else INK}" stroke-width="1.4"/>')
        svg.text(x + w / 2, 37, label, MEDIUM, 11.5, PAPER if on else INK, "middle")
        x += w + 4
    svg.add("</g>")


ART = {
    "worksheet-studio": (MAROON, art_worksheet),
    "particle-field": ("#0F0D0C", art_particles),
    "flashcards": (BLUSH, art_flashcards),
}


def banner(slug, title, tags):
    (bg, art), w, h, split = ART[slug], 818, 214, 424
    svg = Svg(w + SHADOW, h + SHADOW, f'{title}. Built with {", ".join(tags)}.')
    panel(svg, w, h, INK)
    svg.add(f'<clipPath id="art"><path d="M{split} 0H{w - 14}a14 14 0 0 1 14 14V{h - 14}a14 14 0 0 1 -14 14H{split}Z"/></clipPath>')
    svg.add(f'<g clip-path="url(#art)"><rect x="{split}" width="{w - split}" height="{h}" fill="{bg}"/>')
    svg.add(f'<g transform="translate({(split + w) / 2} {h / 2 - 2}) scale(1.08)">')
    art(svg)
    svg.add(f'</g></g><path d="M{split} 0V{h}" stroke="{INK}" stroke-width="2"/>')
    svg.text(36, 103, title, SERIF, 46, PAPER)
    x = 38
    for tag in tags:
        svg.text(x, 146, tag, SANS, 19, MUTED)
        x += SANS.width(tag, 19) + 22
    border(svg, w, h)
    svg.save(f"banner-{slug}")


ICONS = {  # drawn in a 14 px box around (0, 0)
    "play": '<path d="M-4 -6L6 0L-4 6Z" fill="{0}" stroke="{0}" stroke-width="1.6" stroke-linejoin="round"/>',
    "code": '<path d="M-4 -5L-9 0L-4 5M4 -5L9 0L4 5" fill="none" stroke="{0}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
}


def pill(name, text, colour, icon):
    size, h, drop = 15, 34, 3
    ink = PAPER if colour == "maroon" else INK
    lead = 24 if icon else 0
    w = round(MEDIUM.width(text, size) + 34 + lead)
    svg = Svg(w + drop + 1, h + drop + 1, text)  # the spare pixel keeps neighbours apart
    shadow = BLUSH if colour == "maroon" else MAROON
    svg.add(f'<rect x="{drop}" y="{drop}" width="{w}" height="{h}" rx="{h / 2}" fill="{shadow}"/>')
    svg.add(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{h / 2 - 1}" fill="{PASTEL[colour]}" stroke="{INK}" stroke-width="2"/>')
    if icon:
        svg.add(f'<g transform="translate(25 {h / 2})">{ICONS[icon].format(ink)}</g>')
    svg.text(17 + lead, 22.4, text, MEDIUM, size, ink)
    svg.save(name)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    header()
    for args in BANNERS:
        banner(*args)
    for args in PILLS:
        pill(*args)
    print("\n".join(f"{p.name}  {p.stat().st_size / 1024:.1f} KB" for p in sorted(OUT.glob("*.svg"))))

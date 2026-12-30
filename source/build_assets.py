"""Builds every SVG in ../assets. Edit the text in CARDS or BUTTONS, then run:

    pip install uharfbuzz
    python build_assets.py

Text is saved as outlines because GitHub blocks web fonts inside README images.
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

BUTTONS = [
    # file name, label, main button?
    ("button-portfolio", "View portfolio", True),
    ("button-cv", "Read my CV", False),
    ("button-linkedin", "LinkedIn", False),
    ("button-email", "Email me", False),
]

CARDS = {
    "worksheet-studio": dict(
        title="Worksheet Studio",
        text="Builds printable worksheets with answer keys from the Malaysian syllabus, in English, "
        "Chinese or both. Covers 11 subjects, from Primary 1 to Form 5.",
        tags=["React", "TypeScript", "Supabase"],
    ),
    "particle-field": dict(
        title="Particle Field",
        text="A sphere of 3,000 particles that you move, resize and burst with hand gestures over your webcam.",
        tags=["JavaScript", "Three.js", "MediaPipe"],
    ),
    "flashcards": dict(
        title="Flashcards",
        text="Turns notes, slides and screenshots into flashcards, then uses your ratings to schedule each review.",
        tags=["TypeScript", "Vite", "Playwright"],
    ),
}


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
        self.w, self.h, self.label, self.glyphs, self.body = w, h, label, {}, []

    def add(self, markup):
        self.body.append(markup)

    def text(self, x, y, text, font, size, fill, anchor="start", extra=""):
        if anchor == "middle":
            x -= font.width(text, size) / 2
        s, pen, uses = size / font.upem, 0, []
        for info, pos in font.shape(text):
            gid = f"{font.key}{info.codepoint}"
            path = self.glyphs.get(gid) or font.outline(info.codepoint)
            if path:
                self.glyphs[gid] = path
                uses.append(f'<use href="#{gid}" x="{pen + pos.x_offset}"/>')
            pen += pos.x_advance
        self.add(f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f} {-s:.5f})" fill="{fill}"{extra}>{"".join(uses)}</g>')

    def paragraph(self, x, y, text, width, size, leading, fill):
        line = ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if line and SANS.width(trial, size) > width:
                self.text(x, y, line, SANS, size, fill)
                y, line = y + leading, word
            else:
                line = trial
        self.text(x, y, line, SANS, size, fill)
        return y

    def save(self, name):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.glyphs.items())
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{self.label}">\n'
            f"<title>{self.label}</title>\n<defs>{defs}</defs>\n" + "\n".join(self.body) + "\n</svg>\n",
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


def header():
    svg = Svg(824, 236, "Hello, I'm Song Tung Lynn")
    svg.add('<clipPath id="panel"><rect width="824" height="236" rx="12"/></clipPath>')
    svg.add(f'<g clip-path="url(#panel)"><rect width="824" height="236" fill="{MAROON}"/>')
    svg.text(46, 90, "Hello, I\u2019m", SERIF, 28, BLUSH)
    svg.text(42, 156, "Song Tung Lynn", SCRIPT, 72, PAPER)
    svg.add('<g transform="translate(563 70) scale(.63)">')
    for i in range(4):
        svg.add(f'<path d="{path(key_outline(i * 1.1, 0, 0, .17, 0))}" transform="translate(12 12)" fill="{MAROON_DARK}"/>')
    for i, (letter, tone, lift) in enumerate([("L", "blush", 0), ("Y", "ink", 0), ("N", "paper", 0), ("N", "blush", 0)]):
        keycap(svg, i * 1.1, 0, letter, tone, lift)
    svg.add("</g></g>")
    svg.save("header")


# ---------- card artwork, drawn around (0, 0) ----------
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


def card_text(svg, card, x, y, width, title_size, tags_y, link_y):
    svg.text(x, y, card["title"], SERIF, title_size, PAPER)
    svg.paragraph(x, y + 34, card["text"], width, 16, 25, MUTED)
    tx = x
    for tag in card["tags"]:
        w = MEDIUM.width(tag, 13.5) + 24
        svg.add(f'<rect x="{tx + .5:.1f}" y="{tags_y + .5}" width="{w:.1f}" height="27" rx="13.5" fill="none" stroke="{INK_LINE}"/>')
        svg.text(tx + 12.5, tags_y + 19, tag, MEDIUM, 13.5, PAPER)
        tx += w + 8
    svg.text(x, link_y, "Open live demo", MEDIUM, 15.5, BLUSH)
    svg.add(f'<path d="M{x} {link_y + 5}h{MEDIUM.width("Open live demo", 15.5):.1f}" stroke="{BLUSH}" stroke-width="1.2"/>')


def line_count(text, width, size):
    count, line = 1, ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and SANS.width(trial, size) > width:
            count, line = count + 1, word
        else:
            line = trial
    return count


def label(card):
    return f'{card["title"]}. {card["text"]} Built with {", ".join(card["tags"])}.'


def tall_card(slug, name, left=0, right=0, below=14):
    """404 px wide. The clear space beside and below it is the gap to the next card."""
    card, (bg, art) = CARDS[slug], ART[slug]
    lines = line_count(card["text"], 356, 16)
    h = 238 + 34 + (lines - 1) * 25 + 118
    svg = Svg(404 + left + right, h + below, label(card))
    svg.add(f'<g transform="translate({left} 0)"><clipPath id="c"><rect width="404" height="{h}" rx="12"/></clipPath>')
    svg.add(f'<g clip-path="url(#c)"><rect width="404" height="{h}" fill="{INK}"/><rect width="404" height="196" fill="{bg}"/>')
    svg.add('<g transform="translate(202 98)">')
    art(svg)
    svg.add("</g></g>")
    svg.add(f'<rect x=".5" y=".5" width="403" height="{h - 1}" rx="11.5" fill="none" stroke="{INK_LINE}"/>')
    card_text(svg, card, 24, 238, 356, 27, h - 94, h - 27)
    svg.add("</g>")
    svg.save(name)


def wide_card(slug, name):
    card, (bg, art), h = CARDS[slug], ART[slug], 272
    svg = Svg(824, h, label(card))
    svg.add(f'<clipPath id="c"><rect width="824" height="{h}" rx="12"/></clipPath>')
    svg.add(f'<g clip-path="url(#c)"><rect width="824" height="{h}" fill="{INK}"/><rect width="404" height="{h}" fill="{bg}"/>')
    svg.add(f'<g transform="translate(202 {h / 2}) scale(1.2)">')
    art(svg)
    svg.add("</g></g>")
    svg.add(f'<rect x=".5" y=".5" width="823" height="{h - 1}" rx="11.5" fill="none" stroke="{INK_LINE}"/>')
    card_text(svg, card, 436, 54, 356, 31, h - 86, h - 25)
    svg.save(name)


def button(name, text, main):
    w = round(MEDIUM.width(text, 15.5) + 44)
    svg = Svg(w, 40, text)
    svg.add(f'<rect x=".75" y=".75" width="{w - 1.5}" height="38.5" rx="19.25" fill="{MAROON if main else INK}" stroke="{MAROON if main else INK_LINE}" stroke-width="1.5"/>')
    svg.text(w / 2, 25.5, text, MEDIUM, 15.5, PAPER, "middle")
    svg.save(name)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    header()
    for args in BUTTONS:
        button(*args)
    wide_card("worksheet-studio", "card-worksheet-studio")
    tall_card("particle-field", "card-particle-field", right=6)
    tall_card("flashcards", "card-flashcards", left=6)
    for slug in CARDS:
        tall_card(slug, f"card-{slug}-mobile", below=0 if slug == "worksheet-studio" else 14)
    print("\n".join(f"{p.name}  {p.stat().st_size / 1024:.1f} KB" for p in sorted(OUT.glob("*.svg"))))

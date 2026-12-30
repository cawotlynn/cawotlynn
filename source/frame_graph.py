"""Restyles the image made by github-profile-3d-contrib to match the README banners.

Keeps the 3D bars, drops the pie chart, radar chart, star and fork counts, and adds the frame.
The workflow runs this after each update. It needs only Python, no packages.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

WEEKS = 26  # use 53 for the full year
FILE = Path(__file__).parent.parent / "profile-3d-contrib" / "profile-lynn.svg"
INK, BLUSH = "#1C1917", "#E9B9B0"
W, H, SHADOW = 818, 380, 6
NS = "{http://www.w3.org/2000/svg}"

ET.register_namespace("", NS[1:-1])
root = ET.parse(FILE).getroot()
style, groups = root.find(f"{NS}style"), root.findall(f"{NS}g")
if style is None or not groups or len(groups[0]) < 300:
    sys.exit("The graph's layout has changed, so the last good image was kept.")

# One group per day, oldest first, and the first day is always a Sunday.
bars = groups[0]
days = list(bars)
first = max(0, (len(days) + 6) // 7 - WEEKS) * 7
for day in days[:first]:
    bars.remove(day)

left, right, top, bottom = [], [], [], []
for day in bars:
    x, y = map(float, re.findall(r"-?[\d.]+", day.get("transform"))[:2])
    side = day.findall(f"{NS}rect")[1]
    tall = float(side.get("height")) * float(re.findall(r"[\d.]+", side.get("transform"))[-1])
    left.append(x), right.append(x + 36), top.append(y - 11), bottom.append(y + tall + 11)
box = f"{min(left):.1f} {min(top):.1f} {max(right) - min(left):.1f} {max(bottom) - min(top):.1f}"

FILE.write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + SHADOW}" height="{H + SHADOW}" '
    f'viewBox="0 0 {W + SHADOW} {H + SHADOW}" role="img" aria-label="3D chart of GitHub contributions">\n'
    f"<style>{style.text}</style>\n"
    f'<rect x="{SHADOW}" y="{SHADOW}" width="{W}" height="{H}" rx="14" fill="{BLUSH}"/>\n'
    f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="13" fill="{INK}" stroke="{INK}" stroke-width="2"/>\n'
    f'<svg x="40" y="28" width="{W - 80}" height="{H - 56}" viewBox="{box}">'
    + ET.tostring(bars, encoding="unicode")
    + "</svg>\n</svg>\n",
    encoding="utf-8",
)

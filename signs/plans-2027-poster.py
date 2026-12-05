"""Build the 2027 plans poster as an SVG with live, editable text.

17 x 22 in portrait (1224 x 1584 pt), no bleed. It stands beside the
membership table sign and shows what members' support pays for next year.
It's laid out like that sign at twice the size: logo and headline, an Art
Night photo, the color stripe, and a navy panel, here holding the four plans.
Run it from script/build-signs, or directly:

    python3 signs/plans-2027-poster.py OUT.svg
"""
import base64
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGOS = HERE.parent / "images" / "logos"
out = Path(sys.argv[1])

NAVY, TEAL, CORAL, GOLD = "#162B48", "#00A89C", "#F26A51", "#F9C646"
FATFRANK = "FatFrank-Heavy, FatFrank, sans-serif"
RUCK_BOOK = "RuckSack-Book, RuckSack, sans-serif"
RUCK_DEMI = "RuckSack-Demi, RuckSack, sans-serif"

W, H = 1224, 1584
M = 57.6                  # 0.8 in margin, like the 0.4 in on the letter signs
INNER = W - 2 * M

# Logo: inline its paths, scaled into the measured box.
logo_svg = (LOGOS / "Arts Council Logo - Color Stacked.svg").read_text()
logo_vb_w = float(re.search(r'viewBox="0 0 ([\d.]+)', logo_svg).group(1))
logo_body = re.search(r"<svg[^>]*>(.*)</svg>", logo_svg, re.S).group(1).strip()
logo = dict(x=86.4, y=110, w=302.4)

# Ghost G-mark: the complete G-logo, every shape in white, at 10% on the navy panel.
ghost_svg = (LOGOS / "Arts Council Logo - Color G-Logo.svg").read_text()
ghost_vb_w = float(re.search(r'viewBox="0 0 ([\d.]+)', ghost_svg).group(1))
ghost_body = re.search(r"<svg[^>]*>(.*)</svg>", ghost_svg, re.S).group(1)
ghost_shapes = [re.sub(r'style="fill:[^;"]*;?"', 'fill="#ffffff"', s)
                for s in re.findall(r"<(?:path|rect)\b[^>]*/>", ghost_body)]
assert ghost_shapes and all('fill="#ffffff"' in s for s in ghost_shapes)
GHOST = dict(x=880, y=1000, w=300)

# Photo: embed the JPEG, cropped like CSS cover at 50% 25%, so every face fits.
photo_b64 = base64.b64encode((HERE / "community-arts-workshop.jpg").read_bytes()).decode()
img_w_px, img_h_px = 1206, 1117
STRIPE_Y = 800
box = dict(x=M, y=392, w=INNER, h=STRIPE_Y - 392)
scale = max(box["w"] / img_w_px, box["h"] / img_h_px)
pw, ph = img_w_px * scale, img_h_px * scale
px = box["x"] + (box["w"] - pw) * 0.5
py = box["y"] + (box["h"] - ph) * 0.25

PANEL_Y = STRIPE_Y + 20
PANEL_H = H - M - PANEL_Y


def text(x, y, s, family, size, fill, weight, spacing=None, opacity=None, anchor=None):
    a = (f'x="{x:.2f}" y="{y:.2f}" font-family="{family}" font-size="{size}" '
         f'font-weight="{weight}" fill="{fill}"')
    if spacing:
        a += f' letter-spacing="{spacing}"'
    if opacity:
        a += f' fill-opacity="{opacity}"'
    if anchor:
        a += f' text-anchor="{anchor}"'
    return f'    <text {a}>{s}</text>'


# The four plans: heading and body lines (broken by hand to fit the column).
PLANS = [
    ("SHOWS & EVENTS", [
        "Every quarter, a chance for local",
        "artists to show and sell their work.",
        "Look for a mix of art shows, vendor",
        "fairs, and community events.",
    ]),
    ("ART CLASSES", [
        "Free or low-cost classes for",
        "beginners every other month, from",
        "visual arts to photography, taught",
        "by local artists and teachers.",
    ]),
    ("ART NIGHTS", [
        "A night each month to make art,",
        "share it, and meet other artists.",
    ]),
    ("YOUTH ART", [
        "A summer fundraiser to support",
        "art education in our public schools.",
    ]),
]

COL_X = [M + 58, M + INNER / 2 + 30]
ROW_Y = [PANEL_Y + 104, PANEL_Y + 412]


def plans_group():
    g = ['  <g id="plans">']
    for i, (head, body) in enumerate(PLANS):
        x, y = COL_X[i % 2], ROW_Y[i // 2]
        g.append(text(x, y, head, FATFRANK, 50, "#ffffff", 900, spacing=0.5))
        for j, line in enumerate(body):
            g.append(text(x, y + 56 + j * 39, line, RUCK_BOOK, 27, "#ffffff", 400))
    g.append("  </g>")
    return g


lines = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"',
    f'     width="17in" height="22in" viewBox="0 0 {W} {H}">',
    "  <title>Griffin Arts Council plans for 2027 poster</title>",
    "  <!-- 17 x 22 in, no bleed. Text is live: FatFrank (heavy weight) and RuckSack (Book, Demi) from Adobe Fonts. -->",
    "  <defs>",
    f'    <clipPath id="photo-crop"><rect x="{box["x"]}" y="{box["y"]}" width="{box["w"]}" height="{box["h"]}"/></clipPath>',
    f'    <clipPath id="panel-crop"><rect x="{M}" y="{PANEL_Y}" width="{INNER}" height="{PANEL_H:.2f}"/></clipPath>',
    "  </defs>",
    f'  <rect id="paper" width="{W}" height="{H}" fill="#ffffff"/>',
    "",
    f'  <g id="logo" transform="translate({logo["x"]} {logo["y"]}) scale({logo["w"] / logo_vb_w:.6f})">',
    "    " + logo_body,
    "  </g>",
    "",
    '  <g id="headline">',
    text(475.2, 204, "OUR PLANS", FATFRANK, 131, NAVY, 900),
    text(475.2, 324, "FOR 2027", FATFRANK, 131, CORAL, 900),
    "  </g>",
    "",
    '  <g id="photo" clip-path="url(#photo-crop)">',
    f'    <image x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{ph:.2f}" preserveAspectRatio="none"',
    f'           xlink:href="data:image/jpeg;base64,{photo_b64}" href="data:image/jpeg;base64,{photo_b64}"/>',
    "  </g>",
    '  <g id="color-stripe">',
    f'    <rect x="{M}" y="{STRIPE_Y}" width="{INNER / 3:.2f}" height="20" fill="{TEAL}"/>',
    f'    <rect x="{M + INNER / 3:.2f}" y="{STRIPE_Y}" width="{INNER / 3:.2f}" height="20" fill="{CORAL}"/>',
    f'    <rect x="{M + 2 * INNER / 3:.2f}" y="{STRIPE_Y}" width="{INNER / 3:.2f}" height="20" fill="{GOLD}"/>',
    "  </g>",
    "",
    f'  <rect id="navy-panel" x="{M}" y="{PANEL_Y}" width="{INNER}" height="{PANEL_H:.2f}" fill="{NAVY}"/>',
    '  <g id="ghost-mark" opacity="0.1" clip-path="url(#panel-crop)">',
    f'    <g transform="translate({GHOST["x"]} {GHOST["y"]}) scale({GHOST["w"] / ghost_vb_w:.6f})">',
    *["      " + s for s in ghost_shapes],
    "    </g>",
    "  </g>",
    f'  <line id="divider" x1="{M + 58}" y1="{PANEL_Y + 318}" x2="{W - M - 58}" y2="{PANEL_Y + 318}"'
    ' stroke="#ffffff" stroke-opacity="0.2" stroke-width="1.5"/>',
    *plans_group(),
    f'  <text id="learn-more" x="{M + 58}" y="{H - M - 52}" fill="#ffffff">',
    f'    <tspan font-family="{RUCK_DEMI}" font-size="34" font-weight="600" fill-opacity="0.8">Learn more at </tspan>',
    f'    <tspan font-family="{RUCK_DEMI}" font-size="46" font-weight="600" fill="{GOLD}">griffinarts.org</tspan>',
    "  </text>",
    "</svg>",
    "",
]
out.write_text("\n".join(lines))
print(out, out.stat().st_size)

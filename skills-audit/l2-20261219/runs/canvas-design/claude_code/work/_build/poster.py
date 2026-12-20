"""Render the Soft Register poster (A2) to SVG; rsvg-convert makes the PDF and PNG."""
import math
import sys
from PIL import ImageFont

FONTS = "/Users/yheng/.claude/skills/canvas-design/canvas-fonts/"

# A2 in points
W, H = 1190.55, 1683.78
M = 72.0  # outer margin

INK_TOP, INK_BOT = "#131720", "#1b181c"
BONE = "#ece5d7"
AMBER = "#e6a05c"

# The field: 180 minutes of the evening, 12 rows of 15 minutes, 15 columns of one.
COLS, ROWS = 15, 12
S = 64.0  # module
FX = (W - COLS * S) / 2  # field box left
FY = 190.0  # field box top
FB = FY + ROWS * S
FR = FX + COLS * S
FOCUS_MIN = 69  # 19:09, the minute in register (180 x 0.382)
fr, fc = divmod(FOCUS_MIN, COLS)


def cx(c):
    return FX + S * (c + 0.5)


def cy(r):
    return FY + S * (r + 0.5)


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


def width(name, size, s, ls=0.0):
    return font(name, size).getlength(s) + ls * max(len(s) - 1, 0)


FACES = {
    "italiana": ("Italiana-Regular.ttf", "Italiana", "normal", "normal"),
    "serif-i": ("InstrumentSerif-Italic.ttf", "Instrument Serif", "italic", "normal"),
    "mono": ("DMMono-Regular.ttf", "DM Mono", "normal", "normal"),
    "jura": ("Jura-Light.ttf", "Jura", "normal", "300"),
}

out = []
placed = []  # text boxes for the overlap check


def text(x, y, s, face, size, fill=BONE, op=1.0, ls=0.0, anchor="start"):
    fn, fam, style, weight = FACES[face]
    w = width(fn, size, s, ls)
    x0 = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
    bx0, by0, bx1, by1 = font(fn, size).getbbox(s, anchor="ls")  # ink box from the baseline
    placed.append((s, x0 + bx0, y + by0, x0 + bx1 + ls * max(len(s) - 1, 0), y + by1))
    out.append(
        f'<text x="{x0:.2f}" y="{y:.2f}" font-family="{fam}" font-style="{style}" '
        f'font-weight="{weight}" font-size="{size}" letter-spacing="{ls}" '
        f'fill="{fill}" fill-opacity="{op}">{s}</text>'
    )
    return w


out.append(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}">'
)
out.append(
    f"""<defs>
<linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="{INK_TOP}"/><stop offset="1" stop-color="{INK_BOT}"/></linearGradient>
<radialGradient id="glow" cx="{cx(fc):.2f}" cy="{cy(fr):.2f}" r="440" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="{AMBER}" stop-opacity="0.09"/>
<stop offset="0.45" stop-color="{AMBER}" stop-opacity="0.026"/>
<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>
</defs>"""
)
out.append(f'<rect width="{W}" height="{H}" fill="url(#ground)"/>')
out.append(f'<rect width="{W}" height="{H}" fill="url(#glow)"/>')

# --- field: each minute is a point of light; defocus grows with distance from
# the minute in register, and opacity falls so each disc carries the same light
# spread thinner.
R_MIN, R_MAX = 1.6, S * 0.43
dmax = max(math.hypot(c - fc, r - fr) for r in range(ROWS) for c in range(COLS))
for r in range(ROWS):
    for c in range(COLS):
        if (r, c) == (fr, fc):
            continue
        d = math.hypot(c - fc, r - fr) / dmax
        rad = R_MIN + (R_MAX - R_MIN) * d
        op = min(0.93, (3.8 / rad) ** 1.25)
        out.append(
            f'<circle cx="{cx(c):.2f}" cy="{cy(r):.2f}" r="{rad:.2f}" fill="{BONE}" '
            f'fill-opacity="{op:.3f}"/>'
        )
        # the measuring layer stays sharp while the light diffuses
        a = 2.2
        out.append(
            f'<path d="M{cx(c)-a:.2f} {cy(r):.2f}H{cx(c)+a:.2f}'
            f'M{cx(c):.2f} {cy(r)-a:.2f}V{cy(r)+a:.2f}" '
            f'stroke="{BONE}" stroke-opacity="0.26" stroke-width="0.35"/>'
        )

# the minute in register: a registration mark in the single accent colour
X, Y = cx(fc), cy(fr)
out.append(f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="2.6" fill="{AMBER}"/>')
out.append(
    f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="10" fill="none" stroke="{AMBER}" stroke-width="0.6"/>'
)
arm_in, arm_out = 13.5, 22
out.append(
    f'<path d="M{X-arm_out:.2f} {Y:.2f}H{X-arm_in:.2f}M{X+arm_in:.2f} {Y:.2f}H{X+arm_out:.2f}'
    f'M{X:.2f} {Y-arm_out:.2f}V{Y-arm_in:.2f}M{X:.2f} {Y+arm_in:.2f}V{Y+arm_out:.2f}" '
    f'stroke="{AMBER}" stroke-width="0.6"/>'
)

# --- field apparatus: hairline ticks; amber locates the minute in register
for c in range(COLS):
    major = c % 5 == 0
    L = 6 if major else 3
    col, op = (AMBER, 0.95) if c == fc else (BONE, 0.5 if major else 0.3)
    out.append(
        f'<path d="M{cx(c):.2f} {FY-14:.2f}v{-L}" '
        f'stroke="{col}" stroke-opacity="{op}" stroke-width="0.4"/>'
    )
    if major or c == fc:
        text(cx(c), FY - 26, f"{c:02d}", "mono", 6.5, fill=col, op=max(op, 0.5), ls=0.6, anchor="middle")
text(FR, FY - 26, "MIN", "mono", 6.5, op=0.35, ls=1.2, anchor="end")
for r in range(ROWS):
    major = r % 4 == 0
    L = 6 if major else 3
    col, op = (AMBER, 0.95) if r == fr else (BONE, 0.5 if major else 0.3)
    out.append(
        f'<path d="M{FX-14:.2f} {cy(r):.2f}h{-L}" '
        f'stroke="{col}" stroke-opacity="{op}" stroke-width="0.4"/>'
    )
    if major:
        text(FX - 26, cy(r) + 2.3, f"{18 + r // 4}:00", "mono", 6.5, op=0.5, ls=0.6, anchor="end")

# --- header line
text(FX, M + 4, "PL. 01", "mono", 7, op=0.6, ls=1.6)
text(W / 2, M + 4, "STUDIES IN ATTENTION", "mono", 7, op=0.45, ls=1.6, anchor="middle")
text(FR, M + 4, "N = 180 MIN", "mono", 7, op=0.6, ls=1.6, anchor="end")

# --- title block, aligned to the field's left edge
TY = FB + 5.5 * S  # title baseline on the module
text(FX - 4, TY, "Quiet Focus", "italiana", 156, op=0.96, ls=1.5)
text(FX, TY + 92, "an open evening at the studio", "serif-i", 34, op=0.74)

# details column, right edge of the field
RX = FR
# details share the subtitle's baseline, right-aligned to the field
text(RX, TY + 92, "18:00 \u2013 21:00", "jura", 34, op=0.9, ls=1.0, anchor="end")
text(RX, TY + 122, "DOORS OPEN AT SIX", "mono", 7, op=0.5, ls=1.6, anchor="end")
text(RX, TY + 136, "ALL WELCOME", "mono", 7, op=0.5, ls=1.6, anchor="end")

# --- legend and footer
LY = H - M - 4
lx = FX
out.append(f'<circle cx="{lx+3:.2f}" cy="{LY-2.4:.2f}" r="1.6" fill="{BONE}" fill-opacity="0.9"/>')
w = text(lx + 12, LY, "ONE MINUTE, AT REST", "mono", 6.5, op=0.45, ls=1.2)
lx2 = lx + 12 + w + 30
out.append(f'<circle cx="{lx2+3:.2f}" cy="{LY-2.4:.2f}" r="2.4" fill="{AMBER}"/>')
text(lx2 + 12, LY, "ONE MINUTE, IN REGISTER", "mono", 6.5, op=0.45, ls=1.2)
text(FR, LY, "FIG. 1 \u2014 FIELD OF ATTENTION, MEASURED AT DUSK", "mono", 6.5, op=0.45, ls=1.2, anchor="end")

# --- crop marks at the four corners
C, L = 30.0, 14.0
for x, sx in ((C, 1), (W - C, -1)):
    for y, sy in ((C, 1), (H - C, -1)):
        out.append(
            f'<path d="M{x:.2f} {y+sy*6:.2f}v{sy*L}M{x+sx*6:.2f} {y:.2f}h{sx*L}" '
            f'stroke="{BONE}" stroke-opacity="0.3" stroke-width="0.4"/>'
        )

out.append("</svg>")

# self-check: every text box inside the margin band and no two boxes overlap
for s, x0, y0, x1, y1 in placed:
    assert x0 >= 36 and x1 <= W - 36 and y0 >= 36 and y1 <= H - 36, f"out of bounds: {s}"
for i, a in enumerate(placed):
    for b in placed[i + 1 :]:
        assert not (a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]), (
            f"overlap: {a[0]} / {b[0]}"
        )

sys.stdout.write("\n".join(out))

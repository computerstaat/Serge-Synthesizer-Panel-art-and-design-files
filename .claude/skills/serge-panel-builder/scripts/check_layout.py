"""Alignment checker for the Serge panel builder.

Usage: python3 check_layout.py LAYOUT.reg.json [LAYOUT2.reg.json ...]
(build_serge.py writes the .reg.json when you pass it as the 4th argument.)

Checks, per module:
  1. every jack / knob / dot / toggle sits on a column (96 k) or a wide-panel midpoint, and on a row (84 + 36 k)
  2. every label sits fully inside its panel
  3. no label overlaps another label
  4. no label overlaps a jack, dot, toggle or knob (knob = body disc + crescent box)
Needs Pillow for text widths.
"""
import json
import math
import sys

from PIL import ImageFont

FONT_PATH = "/System/Library/Fonts/Supplemental/Futura.ttc"


def load_font(size):
    for idx in range(8):
        try:
            f = ImageFont.truetype(FONT_PATH, size * 10, index=idx)
        except Exception:
            break
        if "Bold" in f.getname()[1] and "Condensed" not in f.getname()[1]:
            return f
    return ImageFont.load_default()


FONTS = {}


def text_box(x, y, s, anchor, size):
    f = FONTS.setdefault(size, load_font(size))
    w = f.getlength(s) / 10.0
    if anchor == "middle":
        x0 = x - w / 2
    elif anchor == "start":
        x0 = x
    else:
        x0 = x - w
    return (x0, y - 0.72 * size, x0 + w, y + 0.2 * size)      # cap-height above baseline, small descender


def circle_rect_hit(cx, cy, r, box, pad=1.0):
    x0, y0, x1, y1 = box
    nx = min(max(cx, x0), x1)
    ny = min(max(cy, y0), y1)
    return math.hypot(cx - nx, cy - ny) < r + pad


def rect_hit(a, b, pad=0.8):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def check(path):
    d = json.load(open(path))
    panels, items = d["panels"], d["items"]
    issues = []
    cols = [96.0 * k for k in range(1, 8)]
    mids = [(cols[i] + cols[i + 1]) / 2 for i in range(6)]
    rows = [84 + 36 * k for k in range(0, 16)]
    gaps = [panels[i + 1][0] - panels[i][1] for i in range(len(panels) - 1)]
    if gaps and max(gaps) - min(gaps) > 0.05:
        issues.append("uneven panel gaps: %s" % ", ".join("%.2f" % g for g in gaps))
    if panels and abs(panels[0][0] - (768 - panels[-1][1])) > 0.2:
        issues.append("left/right margins differ: %.2f vs %.2f" % (panels[0][0], 768 - panels[-1][1]))
    icons, texts = [], []
    for it in items:
        kind, x, y = it[0], it[1], it[2]
        if kind in ("jack", "knob", "dot", "toggle"):
            if min(abs(x - c) for c in cols + mids) > 0.01:
                issues.append("off-column %s at (%.2f, %.2f)" % (kind, x, y))
            if kind != "toggle" and min(abs(y - r) for r in rows) > 0.01:
                issues.append("off-row %s at (%.2f, %.2f)" % (kind, x, y))
        if kind == "jack":
            icons.append(("c", x, y, 20.6, "jack"))
        elif kind == "dot":
            icons.append(("c", x, y, 8.5, "dot"))
        elif kind == "toggle":
            icons.append(("c", x, y, 17.0, "toggle"))
        elif kind == "knob":
            icons.append(("c", x, y, 23.6, "knob"))
            if it[3]:
                off = (1.5, -7.8) if it[3] == "cres1" else (0.2, 3.0)
                w, h = (67.2, 47.6) if it[3] == "cres1" else (71.7, 61.8)
                icons.append(("r", (x + off[0] - w / 2, y + off[1] - h / 2, x + off[0] + w / 2, y + off[1] + h / 2), "crescent"))
        elif kind == "text":
            s, anchor, size = it[3], it[4], it[5]
            if size > 10:
                texts.append((s, text_box(x, y, s, anchor, size), x, y))
    for s, bx, x, y in texts:
        host = [p for p in panels if p[0] - 1 <= x <= p[1] + 1]
        if host:
            L, Rr = host[0]
            if bx[0] < L + 3.5 or bx[2] > Rr - 3.5:
                issues.append("label %r leaves its panel (%.1f..%.1f vs %.1f..%.1f)" % (s, bx[0], bx[2], L, Rr))
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            if texts[i][3] < 45 and texts[j][3] < 45:        # stacked title lines (13.4 apart) are meant to touch
                continue
            if rect_hit(texts[i][1], texts[j][1]):
                issues.append("labels overlap: %r and %r" % (texts[i][0], texts[j][0]))
    for s, bx, x, y in texts:
        for ic in icons:
            if ic[0] == "c" and circle_rect_hit(ic[1], ic[2], ic[3], bx):
                issues.append("label %r touches %s at (%.0f, %.0f)" % (s, ic[4], ic[1], ic[2]))
            elif ic[0] == "r" and rect_hit(bx, ic[1], pad=-2.0):
                issues.append("label %r overlaps %s box" % (s, ic[2]))
    return issues


if __name__ == "__main__":
    for p in sys.argv[1:]:
        iss = check(p)
        print("== %s : %d issue(s)" % (p, len(iss)))
        for i in iss:
            print("   -", i)

"""Build a Serge-style 4-panel module SVG from the icon set in ControlGenerator.svg.

Standard library only (Python 3.9+). No browser, no extra packages.

Every jack, knob, crescent, toggle, dot, arrow and drill mark is a deep copy of an
exemplar element in the source file, so shapes, colours and line widths match exactly.
Panel outlines and lines are 4.2 wide with an 8.89 corner radius; labels are Futura Medium Oblique 13 px,
titles Futura Bold Oblique 15.5 px, as in the repo. The page is 7 7/8" (viewBox 6 0 756 672) unless
SERGE_WIDTH=full is set.

Usage:   python3 build_serge.py [SRC.svg] [OUT.svg] [MODULE]
MODULE is one of: timegen (default), multifilter, waveprocessor, critter, mayhem,
         quadslope, stereomixer, eqshift, creature.
Defaults: source = $SERGE_SOURCE, else "Control Generator.svg" in the current folder;
          output = SergeTimegenLayout.svg in the current folder

To change the layout, edit the section between the two '=====' banners near the bottom
(titles, jack(), knob(), toggle(), dot(), text(), line(), box() calls). Every position is in
viewBox units: columns 96/192/.../672, rows 84 + 72*k. SRC must still contain the exemplar
elements listed in the EX table (do not delete them in Inkscape).
"""
import copy
import math
import re
import sys
import xml.etree.ElementTree as ET

import os
_default_src = os.environ.get('SERGE_SOURCE') or 'Control Generator.svg'
src_path = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else _default_src
out_path = sys.argv[2] if len(sys.argv) > 2 else 'SergeTimegenLayout.svg'
MODULE = sys.argv[3] if len(sys.argv) > 3 else 'timegen'
if not os.path.exists(src_path):
    sys.exit('icon source SVG not found: %s (set SERGE_SOURCE, or see "Without the icon source file" in SKILL.md)' % src_path)
REG_PATH = sys.argv[4] if len(sys.argv) > 4 else None     # optional: dump placed items as JSON for the checker


# ---------------------------------------------------------------- small SVG helpers
def parse_t(s):
    m = [1,0,0,1,0,0]
    for name, args in re.findall(r'(\w+)\(([^)]*)\)', s or ''):
        a = [float(x) for x in re.split(r'[ ,]+', args.strip()) if x]
        if name=='matrix': n=a
        elif name=='translate': n=[1,0,0,1,a[0],a[1] if len(a)>1 else 0]
        elif name=='scale': n=[a[0],0,0,a[1] if len(a)>1 else a[0],0,0]
        elif name=='rotate':
            import math; c,s=math.cos(math.radians(a[0])),math.sin(math.radians(a[0])); n=[c,s,-s,c,0,0]
        else: n=[1,0,0,1,0,0]
        m = mul(m,n)
    return m
def mul(p,c):
    return [p[0]*c[0]+p[2]*c[1], p[1]*c[0]+p[3]*c[1], p[0]*c[2]+p[2]*c[3], p[1]*c[2]+p[3]*c[3], p[0]*c[4]+p[2]*c[5]+p[4], p[1]*c[4]+p[3]*c[5]+p[5]]
def ap(m,x,y): return (m[0]*x+m[2]*y+m[4], m[1]*x+m[3]*y+m[5])


def bbox(d):
    toks=re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?',d); i=0; cx=cy=sx=sy=0; pts=[]; cmd=None
    def num():
        nonlocal i; v=float(toks[i]); i+=1; return v
    while i<len(toks):
        if re.match(r'[A-Za-z]',toks[i]): cmd=toks[i]; i+=1
        if cmd in 'Zz': cx,cy=sx,sy; continue
        rel=cmd.islower(); c=cmd.upper()
        if c=='M' or c=='L' or c=='T':
            x,y=num(),num(); 
            if rel: x+=cx;y+=cy
            cx,cy=x,y; pts.append((x,y))
            if c=='M': sx,sy=x,y; cmd='l' if rel else 'L'
        elif c=='H':
            x=num(); cx=x+cx if rel else x; pts.append((cx,cy))
        elif c=='V':
            y=num(); cy=y+cy if rel else y; pts.append((cx,cy))
        elif c=='C':
            for k in range(3):
                x,y=num(),num()
                if rel: x+=cx;y+=cy
                pts.append((x,y))
            cx,cy=pts[-1]
        elif c in 'SQ':
            for k in range(2):
                x,y=num(),num()
                if rel: x+=cx;y+=cy
                pts.append((x,y))
            cx,cy=pts[-1]
        elif c=='A':
            rx,ry,rot,fa,fs=[num() for _ in range(5)]; x,y=num(),num()
            if rel: x+=cx;y+=cy
            cx,cy=x,y; pts.append((x,y))
        else: return None
    return pts

SVG = "http://www.w3.org/2000/svg"
INK = "http://www.inkscape.org/namespaces/inkscape"
SODI = "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
XLINK = "http://www.w3.org/1999/xlink"
for p, u in (("", SVG), ("inkscape", INK), ("sodipodi", SODI), ("xlink", XLINK),
             ("rdf", "http://www.w3.org/1999/02/22-rdf-syntax-ns#"),
             ("cc", "http://creativecommons.org/ns#"),
             ("dc", "http://purl.org/dc/elements/1.1/"),
             ("adobe", "http://ns.adobe.com/AdobeIllustrator/10.0/")):
    ET.register_namespace(p, u)


def q(tag):
    return "{%s}%s" % (SVG, tag)


root = ET.parse(src_path).getroot()
par = {c: p for p in root.iter() for c in p}
byid = {e.get("id"): e for e in root.iter() if e.get("id")}


def cum_matrix(e):
    chain, p = [], par.get(e)
    while p is not None:
        chain.append(p)
        p = par.get(p)
    m = [1, 0, 0, 1, 0, 0]
    for a in reversed(chain):
        m = mul(m, parse_t(a.get("transform")))
    return m


def pts_of(e, m, out):
    tag = e.tag.split("}")[1]
    if tag in ("defs", "clipPath", "metadata", "marker", "foreignObject"):
        return
    m = mul(m, parse_t(e.get("transform")))
    if tag == "path" and e.get("d"):
        p = bbox(e.get("d"))
        if p:
            out.extend(ap(m, x, y) for x, y in p)
    elif tag in ("circle", "ellipse"):
        cx, cy = float(e.get("cx")), float(e.get("cy"))
        rx = float(e.get("r") or e.get("rx"))
        ry = float(e.get("r") or e.get("ry"))
        for a, b in ((cx - rx, cy - ry), (cx + rx, cy + ry)):
            out.append(ap(m, a, b))
    for ch in e:
        pts_of(ch, m, out)


def center_of(e, base=None):
    out = []
    pts_of(e, cum_matrix(e) if base is None else base, out)
    xs, ys = [a for a, b in out], [b for a, b in out]
    return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)


def ring_center(e):
    """Centre of the widest arc path in a jack group (its outer disc)."""
    best, bw = None, -1
    for p in e.iter(q("path")):
        d = p.get("d") or ""
        if re.search(r"[Aa]", d):
            out = []
            pts_of(p, cum_matrix(p), out)
            w = max(a for a, b in out) - min(a for a, b in out)
            if w > bw:
                best, bw = out, w
    xs, ys = [a for a, b in best], [b for a, b in best]
    return ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)


def first_circle_center(e):
    c = next(e.iter(q("circle")))
    out = []
    pts_of(c, cum_matrix(c), out)
    return ((out[0][0] + out[1][0]) / 2, (out[0][1] + out[1][1]) / 2)


# ---------------------------------------------------------------- exemplars
EX = {
    "jack-blue": (byid["g46558-0-6-5-3-8-8"], ring_center),
    "jack-black": (byid["g46548-2-1-0"], ring_center),
    "jack-red": (byid["g27"], ring_center),
    "dot": (byid["path27"], lambda e: center_of(e)),
    "knob": (byid["switch46612-7-6-2-2-6-30"], first_circle_center),
    "toggle": (byid["g46124-8-9-5-0-8-0"], first_circle_center),
    "xmark": (byid["g46362-5-5"], lambda e: center_of(e)),
    "corner": (byid["g7498"], lambda e: center_of(e)),
    "tri-left": (byid["g94-8"], lambda e: center_of(e)),
    "tri-right": (byid["g94-7"], lambda e: center_of(e)),
    "tri-down": (byid["g94"], lambda e: center_of(e)),
}
# crescent offsets measured against the knob each one belongs to
_k1 = first_circle_center(byid["switch46612-7-6-2-2-6-30"])
_k2 = first_circle_center(byid["switch46612-7-6-7"])
_c1 = center_of(byid["path46344-1-8-8-2-3-0"])
_c2 = center_of(byid["g7285"])
EX["cres1"] = (byid["path46344-1-8-8-2-3-0"], lambda e: center_of(e))
EX["cres2"] = (byid["g7285"], lambda e: center_of(e))
CRES_OFF = {"cres1": (_c1[0] - _k1[0], _c1[1] - _k1[1]), "cres2": (_c2[0] - _k2[0], _c2[1] - _k2[1])}
EXC = {k: v[1](v[0]) for k, v in EX.items()}
POINTER_BASE = math.degrees(math.atan2(37.585999 - 20.983999, -(27.909 - 20.940001))) % 360  # compass of baked pointer

# ---------------------------------------------------------------- output tree
out_root = ET.Element(root.tag, dict(root.attrib))
out_root.set("id", "svg-serge")
for k in list(out_root.attrib):
    if k.endswith("docname") or k.endswith("export-filename") or "export-" in k:
        del out_root.attrib[k]
# same Inkscape page settings and 12 px grid as the source file (guides belong to the old layout, so skip them)
_nv = copy.deepcopy(next(e for e in root if e.tag == "{%s}namedview" % SODI))
for g in list(_nv):
    if g.tag == "{%s}guide" % SODI:
        _nv.remove(g)
_nv.set("id", "namedview-serge")
_nv.set("pagecolor", "#ffffff")
_nv.set("{%s}pageopacity" % INK, "1")
_nv.set("{%s}current-layer" % INK, "layer-Jacks-Knobs")
out_root.append(_nv)
new_defs = ET.SubElement(out_root, q("defs"), {"id": "defs-serge"})
layer_style = {"display": "inline"}


def layer(label):
    g = ET.SubElement(out_root, q("g"), {"id": "layer-" + label.replace("/", "-").replace(" ", "-")})
    g.set("{%s}groupmode" % INK, "layer")
    g.set("{%s}label" % INK, label)
    return g


L_BG = layer("Background")
L_BG.set("{%s}insensitive" % SODI, "true")
ET.SubElement(L_BG, q("rect"), {"id": "background-white", "x": "0", "y": "0", "width": "768", "height": "672",
                                 "style": "fill:#ffffff;fill-opacity:1;stroke:none"})
L_LINE = layer("Linework")        # graphic: panel outlines, connector lines, crescents, arrows, labels
L_XXX = layer("XXX")              # drill-hole marks
L_JK = layer("Jacks/Knobs")       # jacks, knobs, LEDs (dots) and toggle switches only
L_TXT = L_LINE

_counter = [0]
REF_RE = re.compile(r"#([A-Za-z0-9_\-:.]+)")


def unique_ids(clone):
    _counter[0] += 1
    suf = "-s%d" % _counter[0]
    ids = {e.get("id") for e in clone.iter() if e.get("id")}
    mp = {i: i + suf for i in ids}

    def rw(v):
        return REF_RE.sub(lambda m: "#" + mp.get(m.group(1), m.group(1)), v)
    for e in clone.iter():
        if e.get("id"):
            e.set("id", mp[e.get("id")])
        for k, v in list(e.attrib.items()):
            if k == "id":
                continue
            if "#" in v:
                e.set(k, rw(v))
    return clone


def place(kind, x, y, target_layer, off=(0, 0), tweak=None, rot=0):
    ex = EX[kind][0]
    cx, cy = EXC[kind]
    dx, dy = x + off[0] - cx, y + off[1] - cy
    P = cum_matrix(ex)
    holder = target_layer
    if rot:                                   # rotate the whole icon about its target centre
        holder = ET.SubElement(target_layer, q("g"))
        holder.set("transform", "rotate(%s %s %s)" % (rot, x, y))
    wrap = ET.SubElement(holder, q("g"))
    wrap.set("transform", "matrix(%s)" % ",".join(repr(round(v, 6)) for v in
                                                  (P[0], P[1], P[2], P[3], P[4] + dx * 1.0, P[5] + dy * 1.0)))
    # translate in root space = add (dx,dy) after P, so shift e/f directly
    c = copy.deepcopy(ex)
    for parent in list(c.iter()):          # drop Illustrator-only metadata blobs; shapes render the same
        for ch in list(parent):
            if ch.tag == q("foreignObject"):
                parent.remove(ch)
    c = unique_ids(c)
    wrap.append(c)
    if tweak:
        tweak(c)
    return c


def recolor(clone, old, new):
    for e in clone.iter():
        s = e.get("style")
        if s and old in s:
            e.set("style", s.replace(old, new))


DOT_COLORS = {"red": "#ff0000", "orange": "#f28c1f", "green": "#3aa935", "blue": "#2846aa", "lightblue": "#5fb4e8",
              "amber": "#e8a317", "darkblue": "#1b2f7a", "darkred": "#8a1a1a"}
REG = []          # (kind, x, y, ...) of everything placed, for the optional alignment checker
PANELS = []       # (left, right) of every panel


def xmark(x, y):
    place("xmark", x, y, L_XXX)


def jack(x, y, kind):
    REG.append(("jack", x, y))
    xmark(x, y)
    if kind == "purple":                      # recoloured blue jack
        def tw(c):
            recolor(c, "fill:#2846aa", "fill:#7b2f73")
            recolor(c, "stroke:#0000a4", "stroke:#4a0f48")
            recolor(c, "stroke:#1e1ec8", "stroke:#5a1a55")
        place("jack-blue", x, y, L_JK, tweak=tw)
    else:
        place("jack-" + kind, x, y, L_JK)


def dot(x, y, color):
    REG.append(("dot", x, y))
    xmark(x, y)
    place("dot", x, y, L_JK, tweak=lambda c: recolor(c, "fill:#ff0000", "fill:" + DOT_COLORS[color]))


def knob(x, y, angle, cres="cres1"):
    REG.append(("knob", x, y, cres))
    xmark(x, y)
    if cres:
        place(cres, x, y, L_LINE, off=CRES_OFF[cres])

    def tw(c):
        for ln in c.iter(q("line")):
            ln.set("transform", "rotate(%.3f 20.984 20.940)" % ((angle - POINTER_BASE) % 360))
    place("knob", x, y, L_JK, tweak=tw)


def toggle(x, y, rot=0):
    REG.append(("toggle", x, y, rot))
    xmark(x, y)
    place("toggle", x, y, L_JK, rot=rot)


def tri(x, y, kind, rot=0):
    REG.append(("tri", x, y))
    place("tri-" + kind, x, y, L_LINE, rot=rot)


def corner(x, y):
    place("corner", x, y, L_XXX)


STROKE = "display:inline;fill:none;stroke:#000000;stroke-width:4.2;stroke-linecap:round;stroke-linejoin:round"
LINE_STYLE = "display:inline;fill:none;stroke:#000000;stroke-width:4.2;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:none;stroke-opacity:1"
RAD = 8.8898163


def rounded_path(pts, r):
    """Closed path through pts; r is one radius or a list with one radius per vertex (0 = square corner)."""
    n = len(pts)
    rs = list(r) if isinstance(r, (list, tuple)) else [r] * n
    segs = []
    for i in range(n):
        p, v, nx = pts[i - 1], pts[i], pts[(i + 1) % n]
        ri = rs[i]
        if ri == 0:
            segs.append((v, v, 0, 0))
            continue
        d1 = (p[0] - v[0], p[1] - v[1]); d2 = (nx[0] - v[0], nx[1] - v[1])
        l1, l2 = math.hypot(*d1), math.hypot(*d2)
        d1 = (d1[0] / l1, d1[1] / l1); d2 = (d2[0] / l2, d2[1] / l2)
        a = (v[0] + d1[0] * ri, v[1] + d1[1] * ri); b = (v[0] + d2[0] * ri, v[1] + d2[1] * ri)
        cross = (v[0] - p[0]) * (nx[1] - v[1]) - (v[1] - p[1]) * (nx[0] - v[0])
        segs.append((a, b, 1 if cross > 0 else 0, ri))
    d = "M %.4f,%.4f " % segs[0][0]
    for i, (a, b, sw, ri) in enumerate(segs):
        if i:
            d += "L %.4f,%.4f " % a
        if ri:
            d += "A %.4f,%.4f 0 0 %d %.4f,%.4f " % (ri, ri, sw, b[0], b[1])
    return d + "Z"


def box(pts, radii=None):
    ET.SubElement(L_LINE, q("path"), {"d": rounded_path(pts, radii if radii else RAD), "style": STROKE})


def rbox(l, t, r, b):
    box([(l, t), (r, t), (r, b), (l, b)])


def line(x1, y1, x2, y2):
    ET.SubElement(L_LINE, q("path"), {"d": "M %.3f,%.3f L %.3f,%.3f" % (x1, y1, x2, y2), "style": LINE_STYLE})


_lab = next(e for e in root.iter(q("text")) if "".join(e.itertext()).strip() == "VC RATE")
LABEL_STYLE = _lab.get("style")


# Repo type style (Dec 2026): labels Futura Medium Oblique 13 px, module titles Futura Bold Oblique 15.5 px.
LABEL_STYLE = re.sub(r"font-size:[^;]*", "font-size:13.0px", LABEL_STYLE)
LABEL_STYLE = re.sub(r"font-weight:[^;]*", "font-weight:normal", LABEL_STYLE)
LABEL_STYLE = re.sub(r";?font-style:[^;]*", "", LABEL_STYLE) + ";font-style:oblique"
TITLE_STYLE = LABEL_STYLE.replace("font-weight:normal", "font-weight:bold").replace("font-size:13.0px", "font-size:15.5px")


def text(x, y, s, anchor="middle", kind="label"):
    REG.append(("text", x, y, s, anchor, 15.5 if kind == "title" else 13.0))
    st = TITLE_STYLE if kind == "title" else LABEL_STYLE
    st = st.replace("text-anchor:middle", "text-anchor:" + anchor)
    if anchor != "middle":
        st = st.replace("text-align:center", "text-align:" + ("start" if anchor == "start" else "end"))
    t = ET.SubElement(L_TXT, q("text"), {"x": str(x), "y": str(y), "style": st})
    t.text = s


# =============================================================== layout
T, B = 49.43, 634.93
R = [84, 156, 228, 300, 372, 444, 516, 588]    # row centres; half rows (+36) are allowed for labels / switches


def X(c):
    """Centre of column c (1..7)."""
    return 96.0 * c


def narrow(c):
    x = X(c)
    return x - 43.79, x + 43.79


def wide(c1, c2):
    m = (X(c1) + X(c2)) / 2
    return m - 91.78, m + 91.78


def outer(L, Rr):
    """Panel outline with a gap in the bottom line for the small bold 'serge' (as in the repo panels)."""
    PANELS.append((L, Rr))
    m, r = (L + Rr) / 2, 8.8898
    d = ("M %.3f,%.3f L %.3f,%.3f A %.4f,%.4f 0 0 0 %.3f,%.3f L %.3f,%.3f A %.4f,%.4f 0 0 0 %.3f,%.3f "
         "L %.3f,%.3f A %.4f,%.4f 0 0 0 %.3f,%.3f L %.3f,%.3f A %.4f,%.4f 0 0 0 %.3f,%.3f L %.3f,%.3f") % (
        m + 23, B, Rr - r, B, r, r, Rr, B - r, Rr, T + r, r, r, Rr - r, T,
        L + r, T, r, r, L, T + r, L, B - r, r, r, L + r, B, m - 23, B)
    ET.SubElement(L_LINE, q("path"), {"d": d, "style": STROKE})
    t = ET.SubElement(L_TXT, q("text"), {"x": "%.3f" % m, "y": "%.3f" % (B + 4.2), "style":
        "font-family:'Futura','Century Gothic','DejaVu Sans',sans-serif;font-weight:bold;font-size:12px;"
        "text-anchor:middle;fill:#1d1d1b"})
    t.text = "serge"


def title(x, *lines):
    """Module title, bottom-aligned: the last line sits on baseline 40.0, lines 13.4 apart."""
    for i, s in enumerate(lines):
        text(x, 40.0 - 13.4 * (len(lines) - 1 - i), s, kind="title")


def frame_marks():
    for cx, cy in ((24, 12), (24, 660), (744, 12), (744, 660)):      # page corners only (repo panels have no edge marks)
        corner(cx, cy)


def footer():
    """SERGE MODULAR logo bottom right (no Sound Transform Systems text).
    Non-Serge designs drop it and put the designer's name in the middle of the bottom outline line (see rules.md)."""
    t = ET.SubElement(L_TXT, q("text"), {"x": "715.90", "y": "663.5", "style":
        "font-size:24px;font-family:Futura;font-weight:normal;font-style:normal;text-anchor:end;fill:#1d1d1b;letter-spacing:0.8px"})
    t.text = "SERGE MODULAR"


def vc_knob(x, label, angle, cres):
    """VC jack at row 4, label, broken connector, knob at y=480."""
    jack(x, 372, "blue")
    text(x, 422.5, label)                       # reference: 7.5 clear above the cap height, 5.5 below the baseline
    line(x, 392.6, x, 406.5)
    line(x, 428, x, 444.5)
    knob(x, 480, angle, cres)


# ---------------------------------------------------------------- the original X FADER / VCF / TIMEGEN / SMOOTH module
def layout_timegen():
    P1, P2, P3, P4 = (52.21, 139.79), (148.25, 331.81), (340.25, 523.80), (532.34, 715.90)
    for l, r in (P1, P2, P3, P4):
        PANELS.append((l, r))
        rbox(l, T, r, B)

    # ---- titles (baselines as in source: 28.65 / 43.44)
    text(96, 28.65, "X FADER")
    text(240, 28.65, "VARIABLE Q VCF")
    text(432, 28.65, "VC TIMEGEN OSC")
    text(624, 28.65, "SMOOTH / STEPPED")
    text(624, 43.44, "GENERATOR")

    # ---- P1 X FADER
    rbox(P1[0], T, P1[1], 204)
    jack(96, 84, "black")
    line(96, 104.6, 96, 135.4)
    jack(96, 156, "black"); text(96, 192, "OUT")
    jack(96, 228, "black"); text(96, 264, "IN 1")
    jack(96, 300, "black"); text(96, 336, "IN 2")
    jack(96, 372, "blue"); text(96, 408, "VC XFADE")
    jack(96, 444, "blue"); text(96, 480, "VC GAIN")
    knob(96, 516, 70); text(64, 552, "1"); text(96, 552, "X FADE"); text(128, 552, "2")
    knob(96, 588, 65); text(96, 624, "GAIN")

    # ---- P2 VARIABLE Q VCF
    rbox(P2[0], T, P2[1], 204)
    text(240, 69, "OUTPUTS")
    jack(192, 84, "black"); text(192, 120, "BAND")
    jack(288, 84, "black"); text(288, 120, "HI")
    jack(192, 156, "black"); text(192, 192, "NOTCH")
    jack(288, 156, "black"); text(288, 192, "LO")
    box([(P2[0], T), (P2[1], T), (P2[1], 276), (240, 276), (240, 348), (P2[0], 348)])   # nested like the source boxes
    jack(192, 228, "black"); text(192, 264, "AGC IN")
    jack(288, 228, "black"); text(288, 264, "IN")
    jack(192, 300, "red"); text(192, 336, "TRIG IN")
    jack(288, 300, "blue"); text(288, 336, "1V/OCT")
    jack(192, 372, "blue"); text(192, 422.5, "VC Q"); line(192, 392.6, 192, 406.5); line(192, 428, 192, 444.5)
    jack(288, 372, "blue"); text(288, 422.5, "VC F"); line(288, 392.6, 288, 406.5); line(288, 428, 288, 444.5)
    text(240, 393, "HI"); toggle(240, 426); text(240, 457, "LO")
    knob(192, 480, -75)
    knob(288, 480, 20, "cres2")
    knob(192, 588, -80); text(192, 624, "GAIN")
    knob(288, 588, -35, None); text(288, 624, "FREQUENCY")

    # ---- P3 VC TIMEGEN OSC
    rbox(P3[0], T, P3[1], 264)
    text(432, 69, "OUTPUTS")
    jack(384, 84, "blue"); jack(480, 84, "blue")
    tri(430, 84, "left")
    line(384, 104.6, 384, 148.6); line(480, 104.6, 480, 148.6)
    dot(384, 156, "green"); dot(480, 156, "blue")
    jack(432, 120, "black"); text(432, 156, "SIG IN")
    jack(432, 192, "red")
    text(384, 204, "GATE"); text(480, 204, "GATE")
    jack(384, 228, "red"); jack(480, 228, "red")
    text(432, 224, "TRIG"); text(432, 238.8, "IN"); tri(432, 253, "right")
    jack(384, 300, "blue"); jack(480, 300, "blue"); text(432, 304, "VC IN 2")
    knob(384, 372, -75); text(384, 408, "FREQ")
    knob(480, 372, 15); text(480, 408, "RISE")
    toggle(384, 456)
    text(404, 441, "RISE", "start"); text(404, 459, "BOTH", "start"); text(404, 477, "FALL", "start"); line(441, 473, 462, 496)
    knob(480, 444, 20); text(480, 480, "FALL")
    knob(384, 516, -20, "cres2"); knob(480, 516, 10, "cres2")
    line(384, 553, 384, 567); line(480, 553, 480, 567)
    jack(384, 588, "blue"); jack(480, 588, "blue"); text(432, 592, "VC IN 1")

    # ---- P4 SMOOTH / STEPPED GENERATOR
    rbox(P4[0], T, P4[1], 342)
    dot(576, 84, "orange"); jack(672, 84, "blue"); line(584, 84, 650, 84)
    text(624, 63.71, "SMOOTH"); text(624, 78.51, "OUT")
    jack(576, 156, "blue"); line(576, 176, 576, 197)
    jack(672, 156, "red"); text(672, 192, "CYCLE")
    knob(576, 228, -75); text(576, 264, "VC RATE")
    jack(672, 228, "red"); text(672, 264, "HOLD")
    knob(576, 300, 70); text(576, 336, "RATE")
    jack(672, 300, "black"); text(672, 336, "IN")
    jack(624, 336, "red")
    tri(624, 368.2, "down")
    text(624, 388.5, "CUPL"); text(624, 402, "OUT")
    jack(576, 372, "blue"); line(576, 392, 576, 413)
    jack(672, 372, "black"); text(672, 408, "IN")
    knob(576, 444, -70); text(576, 480, "VC RATE")
    jack(672, 444, "red"); text(672, 480, "SAMPLE")
    knob(576, 516, 15); text(576, 552, "RATE")
    jack(672, 516, "red"); text(672, 552, "CYCLE")
    dot(576, 588, "red"); jack(672, 588, "blue"); line(584, 588, 650, 588)
    text(624, 609.06, "STEPPED"); text(624, 623.86, "OUT")


# ---------------------------------------------------------------- reusable panels (columns are 1..7)
def p_xfader(c):
    x = X(c); L, Rr = narrow(c)
    outer(L, Rr); title(x, "X FADER")
    rbox(L, T, Rr, 204)
    jack(x, 84, "black"); line(x, 104.6, x, 135.4)
    jack(x, 156, "black"); text(x, 192, "OUT")
    jack(x, 228, "black"); text(x, 264, "IN 1")
    jack(x, 300, "black"); text(x, 336, "IN 2")
    jack(x, 372, "blue"); text(x, 408, "VC XFADE")
    jack(x, 444, "blue"); text(x, 480, "VC GAIN")
    knob(x, 516, 70, "cres2"); text(x - 32, 552, "1"); text(x, 552, "X FADE"); text(x + 32, 552, "2")
    knob(x, 588, 65); text(x, 624, "GAIN")


def p_mixpro(c):
    x = X(c); L, Rr = narrow(c)
    outer(L, Rr); title(x, "MIX PRO")
    rbox(L, T, Rr, 204)
    jack(x, 84, "blue"); text(x, 120, "OUT")
    knob(x, 156, 70, "cres2"); text(x - 17.5, 200, "-5"); text(x + 17.5, 200, "+5")
    jack(x, 228, "blue"); text(x, 264, "IN 3")
    jack(x, 300, "blue"); text(x, 336, "IN 2")
    jack(x, 372, "blue"); text(x, 408, "IN 1")
    knob(x, 444, 60, "cres2"); text(x, 480, "3")
    knob(x, 516, 50); text(x, 552, "2")
    knob(x, 588, 65); text(x, 624, "1")


def p_vsvcf(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "VARIABLE SLOPE VCF")
    box([(L, T), (Rr, T), (Rr, 276), (m, 276), (m, 348), (L, 348)])
    box([(L, T), (Rr, T), (Rr, 204), (m, 204), (m, 132), (L, 132)])
    text(m, 69, "OUTPUTS")
    jack(a, 84, "black"); text(a, 120, "BAND")
    jack(b, 84, "black"); text(b, 120, "HI")
    jack(b, 156, "black"); text(b, 192, "LO")
    knob(a, 192, 60, "cres2"); text(a - 30, 243, "1"); text(a, 243, "MIX"); text(a + 30, 243, "2")
    jack(b, 228, "black"); text(b, 264, "IN 2")
    jack(a, 300, "black"); text(a, 336, "IN 1")
    jack(b, 300, "blue"); text(b, 336, "1V/OCT")
    vc_knob(a, "VC SLOPE", -70, "cres2")
    vc_knob(b, "VC F", 20, "cres2")
    knob(a, 588, -35); text(a, 624, "SLOPE")
    knob(b, 588, 70, None); text(b, 624, "FREQUENCY")
    line(a, 506, a, 553); line(b, 506, b, 562)


def p_vbwvcf(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "VARIABLE", "BANDWIDTH VCF")
    box([(L, T), (Rr, T), (Rr, 204), (m, 204), (m, 276), (L, 276)])
    text(m, 69, "OUTPUTS")
    jack(a, 84, "black"); text(a, 120, "HI BAND")
    jack(b, 84, "black"); text(b, 120, "HI PASS")
    jack(a, 156, "black"); text(a, 192, "LO BAND")
    jack(b, 156, "black"); text(b, 192, "LO PASS")
    jack(a, 228, "black"); text(a, 264, "VAR WIDTH")
    jack(b, 228, "black"); text(b, 264, "IN")
    jack(a, 300, "blue"); text(a, 336, "1V/OCT")
    jack(b, 300, "blue"); text(b, 336, "1V/OCT")
    vc_knob(a, "VC BW", -70, "cres2")
    vc_knob(b, "VC F", 20, "cres2")
    knob(a, 588, -35); text(a, 624, "BANDWIDTH")
    knob(b, 588, 70, None); text(b, 624, "FREQUENCY")


def p_vqvcf(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "VARIABLE Q VCF")
    rbox(L, T, Rr, 204)
    text(m, 69, "OUTPUTS")
    jack(a, 84, "black"); text(a, 120, "BAND")
    jack(b, 84, "black"); text(b, 120, "HI")
    jack(a, 156, "black"); text(a, 192, "NOTCH")
    jack(b, 156, "black"); text(b, 192, "LO")
    box([(L, T), (Rr, T), (Rr, 276), (m, 276), (m, 348), (L, 348)])
    jack(a, 228, "black"); text(a, 264, "AGC IN")
    jack(b, 228, "black"); text(b, 264, "IN")
    jack(a, 300, "red"); text(a, 336, "TRIG IN")
    jack(b, 300, "blue"); text(b, 336, "1V/OCT")
    vc_knob(a, "VC Q", -75, "cres1")
    vc_knob(b, "VC F", 20, "cres2")
    text(m, 393, "HI"); toggle(m, 426); text(m, 457, "LO")
    knob(a, 588, -80); text(a, 624, "GAIN")
    knob(b, 588, -35, None); text(b, 624, "FREQUENCY")


def p_ring(c):
    """Six control rows instead of eight: first row = row 0 (84), last = row 7 (588), the rest evenly spaced."""
    x = X(c); L, Rr = narrow(c)
    r = [84 + (588 - 84) / 5.0 * k for k in range(6)]          # 84, 184.8, 285.6, 386.4, 487.2, 588
    outer(L, Rr); title(x, "RING")
    rbox(L, T, Rr, 144)
    jack(x, r[0], "black"); text(x, r[0] + 36, "OUT")
    jack(x, r[1], "black"); text(x, r[1] + 36, "SIGNAL IN")
    jack(x, r[2], "black"); line(x, r[2] + 21.5, x, r[2] + 31); text(x, r[2] + 43, "CARRIER IN")
    line(x, r[2] + 47.5, x, r[3] - 33)
    knob(x, r[3], 70)
    text(x, r[4] - 37, "AM"); knob(x, r[4], 70, "cres2")
    text(x - 30, r[4] + 46, "0"); text(x + 23, r[4] + 46, "RING")
    line(x, r[4] + 34, x, r[5] - 20.5)
    jack(x, r[5], "blue"); text(x, r[5] + 36, "VC MODE")


def p_triple(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "TRIPLE WAVESHAPER")
    box([(L, T), (Rr, T), (Rr, 490), (m, 490), (m, 414), (L, 414)])
    rbox(L, T, Rr, 273)
    box([(L, T), (Rr, T), (Rr, 273), (m, 273), (m, 182), (L, 182)])
    jack(a, 84, "black"); text(a, 120, "IN")
    jack(b, 84, "blue"); text(b, 120, "OUT")
    knob(a, 156, 60); jack(b, 156, "blue"); text(b, 192, "VC 1")
    text(a, 203, "SERIES"); toggle(a, 228); text(a, 267, "SINGLE")
    jack(b, 228, "blue"); text(b, 264, "VC 2")
    jack(a, 300, "black"); text(a, 336, "IN")
    jack(b, 300, "blue"); text(b, 336, "OUT")
    knob(a, 372, 60); jack(b, 372, "blue"); text(b, 408, "VC 1")
    jack(a, 444, "black"); text(a, 480, "IN")
    jack(b, 444, "blue"); text(b, 480, "VC 2")
    knob(a, 516, 60); jack(b, 516, "blue"); text(b, 552, "OUT")
    jack(a, 588, "blue"); text(a, 624, "VC 1")
    jack(b, 588, "blue"); text(b, 624, "VC 2")


def p_wavemult(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "WAVE MULTIPLIERS")
    rbox(L, T, Rr, 418)
    box([(L, T), (Rr, T), (Rr, 198), (m, 198), (m, 273), (L, 273)])
    jack(a, 84, "blue"); line(a, 104.6, a, 123)
    knob(a, 156, 40); text(a, 192, "VC")
    jack(b, 84, "black"); text(b, 120, "OUT")
    jack(b, 156, "black"); text(b, 192, "IN")
    toggle(a, 228, 270); text(a - 21, 265, "LO"); text(a + 21, 265, "HI")
    jack(b, 228, "black"); text(b, 264, "OUT")
    jack(a, 300, "blue"); line(a, 320.6, a, 339)
    knob(a, 372, 40); text(a, 408, "VC")
    jack(b, 300, "blue"); text(b, 336, "IN 2")
    jack(b, 372, "black"); text(b, 408, "IN 1")
    jack(a, 444, "blue"); text(a, 480, "OUT 2")
    jack(b, 444, "black"); text(b, 480, "OUT 1")
    jack(a, 516, "blue"); line(a, 536.6, a, 555)
    jack(b, 516, "black"); text(b, 552, "IN 2")
    knob(a, 588, 40); text(a, 624, "VC")
    jack(b, 588, "black"); text(b, 624, "IN 1")


def p_mixer(c):
    x = X(c); L, Rr = narrow(c)
    outer(L, Rr); title(x, "MIXER")
    rbox(L, T, Rr, 126)
    jack(x, 84, "black"); text(x, 120, "OUT")
    text(x - 31, 160, "–"); toggle(x, 156, 90); text(x + 31, 160, "+")
    text(x, 190, "Ø"); line(x, 196, x, 206.5)
    jack(x, 228, "black"); text(x, 264, "IN 3")
    jack(x, 300, "black"); text(x, 336, "IN 2")
    jack(x, 372, "black"); text(x, 408, "IN 1")
    knob(x, 444, 60); text(x, 480, "3")
    knob(x, 516, 50); text(x, 552, "2")
    knob(x, 588, 65); text(x, 624, "1")


def p_precision(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "PRECISION VCO")
    box([(L, T), (Rr, T), (Rr, 132), (m, 132), (m, 204), (L, 204)])
    text(m, 69, "OUTPUTS")
    jack(a, 84, "black"); text(a, 120, "SINE")
    jack(b, 84, "blue"); text(b, 120, "SAW")
    jack(a, 156, "blue"); text(a, 192, "TRIANGLE")
    jack(b, 192, "black"); line(b, 212.6, b, 226.5); text(b, 242.4, "IN FM"); line(b, 248, b, 264.5)
    knob(b, 300, 60)
    jack(a, 228, "blue"); text(a, 264, "1V/OCT")
    jack(a, 300, "blue"); text(a, 336, "1V/OCT")
    text(b, 357, "RANGE"); toggle(b, 384, 270)
    text(b - 20, 418, "HI"); text(b + 20, 418, "LO")
    vc_knob(a, "VC F", -70, "cres2")
    knob(b, 480, 20, "cres1"); text(b, 540, "FINE TUNE")
    knob(a, 588, -70, None); text(a + 10, 624, "FREQUENCY")   # shifted right: the drill mark sits at the left edge
    jack(b, 588, "purple"); text(b, 624, "SYNC")
    line(a + 17, 571, b - 28, 516)


def p_dtg(c1, c2, bipolar=False, dot_l="orange", dot_r="red"):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "DUAL TRANSIENT", "GENERATOR")
    rbox(L, T, Rr, 336)
    rbox(L, T, Rr, 264)
    text(m, 69, "OUTPUTS")
    jack(a, 84, "blue"); jack(b, 84, "blue")
    if not bipolar:
        tri(m - 2.3, 84, "left")
    line(a, 104.6, a, 148.6); line(b, 104.6, b, 148.6)
    dot(a, 156, dot_l); dot(b, 156, dot_r)
    jack(m, 120, "black"); text(m, 95 if bipolar else 156, "SIG IN")
    jack(m, 192, "black")
    if bipolar:
        text(m, 167, "BIPOLAR")
    jack(a, 228, "red"); jack(b, 228, "red"); tri(m + 2.3, 228, "right"); text(m, 252, "GATE")
    jack(a, 300, "red"); jack(b, 300, "red"); text(m, 297.17, "TRIG"); text(m, 311.97, "IN")
    knob(a, 372, -75); knob(b, 372, 15); text(m, 405, "RISE")
    knob(a, 444, -70); knob(b, 444, 20); text(m, 477, "FALL")
    knob(a, 516, -20, "cres2"); knob(b, 516, 10, "cres2")
    line(a, 553, a, 567); line(b, 553, b, 567)
    jack(a, 588, "blue"); jack(b, 588, "blue"); text(m, 585.66, "VC"); text(m, 600.46, "IN")


def p_smooth(c1, c2, dot_top="orange", dot_bot="red"):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "SMOOTH / STEPPED", "GENERATOR")
    rbox(L, T, Rr, 342)
    dot(a, 84, dot_top); jack(b, 84, "blue"); line(a + 8, 84, b - 22, 84)
    text(m, 63.71, "SMOOTH"); text(m, 78.51, "OUT")
    jack(a, 156, "blue"); line(a, 176, a, 197)
    jack(b, 156, "red"); text(b, 192, "CYCLE")
    knob(a, 228, -75); text(a, 264, "VC RATE")
    jack(b, 228, "red"); text(b, 264, "HOLD")
    knob(a, 300, 70); text(a, 336, "RATE")
    jack(b, 300, "black"); text(b, 336, "IN")
    jack(m, 336, "red")
    tri(m, 368.2, "down")
    text(m, 388.5, "CUPL"); text(m, 402, "OUT")
    jack(a, 372, "blue"); line(a, 392, a, 413)
    jack(b, 372, "black"); text(b, 408, "IN")
    knob(a, 444, -70); text(a, 480, "VC RATE")
    jack(b, 444, "red"); text(b, 480, "SAMPLE")
    knob(a, 516, 15); text(a, 552, "RATE")
    jack(b, 516, "red"); text(b, 552, "CYCLE")
    dot(a, 588, dot_bot); jack(b, 588, "blue"); line(a + 8, 588, b - 22, 588)
    text(m, 609.06, "STEPPED"); text(m, 623.86, "OUT")


def p_random(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "RANDOM SOURCE")
    rbox(L, T, Rr, 342)
    text(m, 69, "OUTPUTS")
    jack(a, 84, "red"); text(a, 120, "PULSE")
    jack(b, 84, "black"); text(b, 120, "WHITE")
    jack(a, 156, "blue"); text(a, 192, "STEPPED")
    jack(b, 156, "black"); text(b, 192, "PINK")
    jack(a, 228, "blue"); line(a, 248.5, a, 258); text(a, 270.5, "SMOOTH"); line(a, 278, a, 291); dot(a, 300, "lightblue")
    jack(b, 228, "blue"); text(b, 264, "S/H SOURCE")
    jack(b, 300, "blue"); text(b, 336, "S/H OUT")
    jack(a, 372, "blue"); line(a, 392.6, a, 448)
    knob(a, 480, 60); text(a, 516, "VC RATE")
    jack(b, 372, "red"); text(b, 408, "TRIG I/O")
    jack(b, 480, "red"); text(b, 516, "TRIG")
    knob(a, 588, 70); text(a, 624, "RATE")


def p_vcacomp(c):
    x = X(c); L, Rr = narrow(c)
    outer(L, Rr); title(x, "VCA", "COMP")
    rbox(L, T, Rr, 336)
    jack(x, 84, "blue"); text(x, 120, "OUTPUT")
    jack(x, 156, "blue"); text(x, 192, "INPUT")
    jack(x, 228, "blue"); text(x, 264, "VC")
    knob(x, 300, 50)
    jack(x, 372, "red"); text(x, 408, "OUT")
    knob(x, 444, 60, "cres2"); text(x - 17.5, 488, "-5"); text(x + 17.5, 488, "+5")
    jack(x, 516, "blue"); text(x, 552, "IN +")
    jack(x, 588, "blue"); text(x, 624, "IN -")


def wide3(c1, c3):
    """Panel spanning three columns."""
    return X(c1) - 43.79, X(c3) + 43.81


def p_timegen(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "VC TIMEGEN OSC")
    rbox(L, T, Rr, 264)
    text(m, 69, "OUTPUTS")
    jack(a, 84, "blue"); jack(b, 84, "blue")
    tri(m - 2, 84, "left")
    line(a, 104.6, a, 148.6); line(b, 104.6, b, 148.6)
    dot(a, 156, "green"); dot(b, 156, "blue")
    jack(m, 120, "black"); text(m, 156, "SIG IN")
    jack(m, 192, "red")
    text(a, 204, "GATE"); text(b, 204, "GATE")
    jack(a, 228, "red"); jack(b, 228, "red")
    tri(m + 2.3, 228, "right"); text(m, 252, "TRIG IN")
    jack(a, 300, "blue"); jack(b, 300, "blue"); text(m, 304, "VC IN 2")
    knob(a, 372, -75); text(a, 408, "FREQ")
    knob(b, 372, 15); text(b, 408, "RISE")
    toggle(a, 456)
    text(a + 20, 441, "RISE", "start"); text(a + 20, 459, "BOTH", "start"); text(a + 20, 477, "FALL", "start")
    line(a + 57, 473, b - 18, 496)
    knob(b, 444, 20); text(b, 480, "FALL")
    knob(a, 516, -20, "cres2"); knob(b, 516, 10, "cres2")
    line(a, 553, a, 567); line(b, 553, b, 567)
    jack(a, 588, "blue"); jack(b, 588, "blue"); text(m, 592, "VC IN 1")


def p_dusg(c1, c3, led_top="darkblue", led_bot="green"):
    """Dual Universal Slope Generator: three columns, two generators stacked (rows 0-3 and 4-7)."""
    a, m, b = X(c1), X(c1 + 1), X(c3); L, Rr = wide3(c1, c3)
    xl, xr = (a + m) / 2, (m + b) / 2
    outer(L, Rr); title(m, "DUAL UNIVERSAL", "SLOPE GENERATOR")
    rbox(L, T, Rr, 348)
    box([(xl, T), (Rr, T), (Rr, 270), (xr, 270), (xr, 132), (xl, 132)], [0, 0, RAD, RAD, RAD, RAD])
    box([(xl, 348), (Rr, 348), (Rr, 558), (xr, 558), (xr, 420), (xl, 420)], [RAD, 0, RAD, RAD, RAD, RAD])
    for o, led in ((0, led_top), (288, led_bot)):
        jack(a, 84 + o, "black"); text(a, 120 + o, "INPUT")
        knob(a, 156 + o, 60); text(a, 192 + o, "RISE")
        knob(a, 228 + o, 55); text(a, 264 + o, "FALL")
        knob(a, 300 + o, 60, "cres2"); text(a, 336 + o, "VC")
        jack(m, 84 + o, "black"); text(m, 120 + o, "BIPOLAR")
        jack(m, 156 + o, "blue"); text(m, 192 + o, "1V/OCT")
        jack(m, 228 + o, "blue"); text(m, 264 + o, "VC IN"); line(m, 270 + o, m, 282 + o)
        toggle(m, 300 + o)
        text(m + 26, 285 + o, "RISE", "start"); text(m + 26, 304 + o, "BOTH", "start"); text(m + 26, 324 + o, "FALL", "start")
        jack(b, 84 + o, "blue"); text(b, 120 + o, "OUTPUT"); line(m + 21, 84 + o, b - 21, 84 + o)
        line(b, 127 + o, b, 147.5 + o); dot(b, 156 + o, led)
        text(b, 203 + o, "GATE OUT"); jack(b, 228 + o, "red")
        jack(b, 300 + o, "red"); text(b, 336 + o, "TRIG IN")


def p_scaling(c):
    x = X(c); L, Rr = narrow(c)
    outer(L, Rr); title(x, "SCALING", "BUFFERS")
    rbox(L, T, Rr, 348)
    for o in (0, 288):
        jack(x, 84 + o, "blue"); text(x, 120 + o, "OUT")
        knob(x, 156 + o, 80, "cres2")
        knob(x, 228 + o, 70, "cres2")
        text(x - 31, 214 + o, "-5"); text(x + 31, 214 + o, "+5")
        text(x - 30, 283 + o, "–"); text(x + 30, 283 + o, "+")
        jack(x, 300 + o, "blue"); text(x, 336 + o, "IN")


def p_dualvca(c):
    x = X(c); L, Rr = narrow(c)
    outer(L, Rr); title(x, "DUAL VCA")
    rbox(L, T, Rr, 342)
    for o in (0, 288):
        jack(x, 84 + o, "black"); text(x, 120 + o, "OUTPUT")
        jack(x, 156 + o, "black"); text(x, 192 + o, "INPUT")
        jack(x, 228 + o, "blue"); text(x, 264 + o, "VC")
        knob(x, 300 + o, 70)


def p_quadosc(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "QUADRATURE", "OSCILLATOR")
    rbox(L, T, Rr, 348)
    rbox(L, T, Rr, 132)
    text(m, 69, "OUTPUTS")
    jack(a, 84, "black"); text(a, 120, "0°")
    jack(b, 84, "black"); text(b, 120, "90°")
    for x, name, ang in ((a, "0° GAIN", 20), (b, "90° GAIN", -20)):
        jack(x, 156, "blue"); text(x, 192, "VC GAIN"); line(x, 197, x, 211.5)
        toggle(x, 228, 270); text(x - 23, 262, "OFF"); text(x + 27, 262, "ON")
        line(x, 244.4, x, 266)
        knob(x, 300, ang); text(x, 336, name)
    jack(a, 372, "blue"); text(a, 422.5, "VC F"); line(a, 392.6, a, 406.5); line(a, 428, a, 444.5)
    knob(a, 480, -20, "cres2")
    jack(b, 372, "blue"); text(b, 422.5, "1V/OCT")
    knob(b, 480, 20, "cres1"); text(b, 540, "FINE TUNE")
    knob(a, 588, 70, None); text(a + 10, 624, "FREQUENCY")
    jack(b, 588, "red"); text(b, 624, "HOLD")
    line(a + 17, 571, b - 28, 516)


def p_stereomixer(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "DUAL CHANNEL", "STEREO MIXER")
    rbox(L, T, Rr, 276)
    rbox(L, T, Rr, 192)
    text(m, 69, "OUTS")
    jack(a, 84, "black"); jack(b, 84, "black")
    text(a, 130, "LEFT"); text(b, 130, "RIGHT")
    jack(a, 156, "black"); jack(b, 156, "black")
    jack(a, 228, "black"); jack(b, 228, "black")
    text(a - 31, 232, "L"); text(b + 30, 232, "R"); text(m, 226.6, "AUX"); text(m, 241.4, "INPUTS")
    jack(a, 300, "black"); text(a, 336, "CHAN 1")
    jack(b, 300, "black"); text(b, 336, "CHAN 2"); text(m, 304, "INPUTS")
    jack(a, 372, "blue"); jack(b, 372, "blue"); text(m, 370, "VC"); text(m, 384.8, "PAN")
    tri(a, 403, "left"); tri(b, 403, "right")
    knob(a, 444, -20, "cres2"); knob(b, 444, 70, "cres2")
    for x in (a, b):
        text(x - 34, 483, "L"); text(x + 33, 483, "R")
    knob(a, 516, 20); knob(b, 516, 110)
    line(a, 541, a, 567); line(b, 541, b, 567)
    jack(a, 588, "blue"); jack(b, 588, "blue"); text(m, 585.66, "VC"); text(m, 600.46, "GAIN")


def p_eq(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "RESONANT", "EQUALIZER")
    box([(L, T), (m, T), (m, 264), (L, 264)], [RAD, 0, RAD, RAD])
    text(a - 28, 69, "EQ"); jack(a, 84, "black")
    text(a, 127, "OUTPUTS"); jack(a, 156, "black"); tri(a - 32, 156, "left", 90)
    text(a, 199, "COMB"); jack(a, 228, "black"); tri(a - 32, 228, "right", 90)
    for y, name, ang in ((84, "11K", -20), (156, "5.2K", -20), (228, "2.8K", 70), (300, "1.5K", 70),
                         (372, "777", 20)):
        knob(b, y, ang, "cres2"); text(b, y + 33, name)
    for y, name, ang in ((300, "411", -75), (372, "218", 70), (444, "115", 20), (516, "61", -20), (588, "29", -70)):
        knob(a, y, ang, "cres2"); text(a, y + 33, name)
    jack(b, 444, "black"); text(b, 484, "IN")
    jack(b, 516, "black")
    knob(b, 588, 70, "cres1"); text(b, 624, "LEVEL")


def p_dualphaser(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "DUAL PHASER")
    rbox(L, T, Rr, 342)
    box([(m, T), (Rr, T), (Rr, 198), (m, 198)], [0, 0, RAD, RAD])
    box([(m, 342), (Rr, 342), (Rr, 486), (m, 486)], [RAD, 0, RAD, RAD])
    for o, outname in ((0, "720° OUT"), (288, "360° OUT")):
        knob(a, 84 + o, -70, "cres2"); text(a, 130 + o, "MIX")
        knob(a, 192 + o, 70, None); text(a, 233 + o, "PHASE")
        line(a, 238 + o, a, 254 + o)
        knob(a, 288 + o, -75, "cres2"); jack(b, 300 + o, "blue"); line(a + 37, 299 + o, b - 21, 300 + o)      # stops at the knob arc instead of crossing it
        text(m, 323 + o, "VC")
        jack(b, 84 + o, "black"); text(b, 120 + o, "MIX OUT")
        jack(b, 156 + o, "black"); text(b, 192 + o, outname)
        jack(b, 228 + o, "black"); text(b, 264 + o, "IN")


def p_audiomixer(c1, c2):
    a, b = X(c1), X(c2); m = (a + b) / 2; L, Rr = wide(c1, c2)
    outer(L, Rr); title(m, "AUDIO MIXER")
    rbox(L, T, Rr, 342)
    text(a - 27, 88, "–"); toggle(a, 84, 270); text(a + 28, 88, "+")
    text(a, 120, "Ø"); line(a, 125, a, 134.5)
    jack(b, 84, "black"); text(b, 120, "OUTPUT")
    angles = {156: -20, 228: 70, 300: -75, 444: 20, 516: 70, 588: -20}
    for y, name in ((156, "IN 3"), (228, "IN 2"), (300, "IN 1"), (444, "IN 3"), (516, "IN 2"), (588, "IN 1")):
        jack(a, y, "black"); line(a + 21, y, b - 24, y); knob(b, y, angles[y]); text(m, y + 21, name)
    jack(a, 372, "black"); text(a, 408, "AUX IN")
    jack(b, 372, "black"); text(b, 408, "OUTPUT")


MODULES = {
    "timegen": [layout_timegen],
    "multifilter": [lambda: p_vsvcf(1, 2), lambda: p_vbwvcf(3, 4), lambda: p_vqvcf(5, 6), lambda: p_mixpro(7)],
    "waveprocessor": [lambda: p_ring(1), lambda: p_triple(2, 3), lambda: p_wavemult(4, 5), lambda: p_mixer(6),
                      lambda: p_xfader(7)],
    "critter": [lambda: p_precision(1, 2), lambda: p_dtg(3, 4, bipolar=True), lambda: p_vsvcf(5, 6), lambda: p_xfader(7)],
    "mayhem": [lambda: p_vcacomp(1), lambda: p_dtg(2, 3, dot_l="orange", dot_r="orange"),
               lambda: p_smooth(4, 5, dot_top="green", dot_bot="orange"), lambda: p_random(6, 7)],
    "quadslope": [lambda: p_dusg(1, 3, "darkblue", "green"), lambda: p_scaling(4),
                  lambda: p_dusg(5, 7, "amber", "darkred")],
    "stereomixer": [lambda: p_quadosc(1, 2), lambda: p_dtg(3, 4, dot_l="green", dot_r="blue"), lambda: p_dualvca(5),
                    lambda: p_stereomixer(6, 7)],
    "eqshift": [lambda: p_eq(1, 2), lambda: p_dualphaser(3, 4), lambda: p_audiomixer(5, 6), lambda: p_xfader(7)],
    "creature": [lambda: p_xfader(1), lambda: p_vqvcf(2, 3), lambda: p_timegen(4, 5),
                 lambda: p_smooth(6, 7, dot_top="orange", dot_bot="red")],
}

frame_marks()
for _panel in MODULES[MODULE]:
    _panel()
footer()

if REG_PATH:
    import json
    json.dump({"panels": PANELS, "items": REG}, open(REG_PATH, "w"))

# ---------------------------------------------------------------- defs: keep only what is referenced
want, queue = set(), []


def scan(e):
    for el in e.iter():
        for v in el.attrib.values():
            for m in REF_RE.finditer(v):
                if m.group(1) not in want:
                    want.add(m.group(1)); queue.append(m.group(1))


own_ids = {e.get("id") for e in out_root.iter() if e.get("id")}
scan(out_root)
added = set()
while queue:
    i = queue.pop()
    if i in own_ids or i in added or i not in byid:
        continue
    el = copy.deepcopy(byid[i])
    new_defs.append(el)
    added.add(i)
    for e in el.iter():
        if e.get("id"):
            own_ids.add(e.get("id"))
    scan(el)

# M-Class panels are printed 1/16" narrower on each side (7 7/8" x 7"), so neighbouring panels don't crowd.
# The artwork keeps its 768-unit coordinates; only the page window shrinks by 6 units (1/16") per side.
# SERGE_WIDTH=full keeps the old 8" page (for comparing with old files).
if os.environ.get("SERGE_WIDTH", "mclass") != "full":
    out_root.set("viewBox", "6 0 756 672")
    out_root.set("width", "7.875in")
    out_root.set("height", "7in")

ET.indent(out_root, space=" ")
ET.ElementTree(out_root).write(out_path, encoding="UTF-8", xml_declaration=True)
open(out_path, "a").write("\n")
print("written", out_path, "defs kept:", len(added))

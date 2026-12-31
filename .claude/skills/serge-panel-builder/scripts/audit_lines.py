"""Line-work audit for the Serge panel builder.

Finds connector lines that run through other artwork (knob arcs, jacks, labels, panel outlines).

Step 1:  python3 audit_lines.py split  MODULE.svg OUTDIR
         writes OUTDIR/lines.svg (connector lines only, red) and OUTDIR/nolines.svg (everything else)
Step 2:  render both SVGs to PNG at the same size (any renderer, e.g. a browser screenshot)
Step 3:  python3 audit_lines.py compare OUTDIR/lines.png OUTDIR/nolines.png [pixels_per_unit]
         prints every place where a line overlaps other artwork, in SVG units.

A line legitimately touches the jack or knob at each end, so small overlaps are ignored (--min-area).
"""
import sys
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
LINE_MARK = "stroke-dasharray:none;stroke-opacity:1"      # LINE_STYLE in build_serge.py (panel outlines lack it)


def split(src, outdir):
    for p, u in (("", SVG), ("inkscape", "http://www.inkscape.org/namespaces/inkscape"),
                 ("sodipodi", "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"),
                 ("xlink", "http://www.w3.org/1999/xlink"), ("adobe", "http://ns.adobe.com/AdobeIllustrator/10.0/")):
        ET.register_namespace(p, u)
    for name in ("lines", "nolines"):
        root = ET.parse(src).getroot()
        for layer in root:
            if layer.tag != "{%s}g" % SVG:
                continue
            for child in list(layer):
                is_line = child.tag == "{%s}path" % SVG and LINE_MARK in (child.get("style") or "")
                label = layer.get("{http://www.inkscape.org/namespaces/inkscape}label")
                if name == "lines":
                    if label == "Background":
                        continue
                    if is_line:
                        child.set("style", child.get("style").replace("stroke:#000000", "stroke:#ff0000"))
                    else:
                        layer.remove(child)
                else:
                    if is_line:
                        layer.remove(child)
        ET.ElementTree(root).write("%s/%s.svg" % (outdir, name), encoding="UTF-8", xml_declaration=True)
    print("wrote", outdir + "/lines.svg", outdir + "/nolines.svg")


def compare(lines_png, nolines_png, ppu=2.0, min_area=1.2, x0=0.0):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(lines_png).convert("RGB")).astype(int)
    b = np.asarray(Image.open(nolines_png).convert("RGB")).astype(int)
    line = (a[:, :, 0] > 200) & (a[:, :, 1] < 90) & (a[:, :, 2] < 90)
    art = (b.min(axis=2) < 215)
    hit = line & art
    ys, xs = np.nonzero(hit)
    pts = set(zip(ys.tolist(), xs.tolist()))
    seen, comps = set(), []
    for p in pts:                                           # 8-connected components
        if p in seen:
            continue
        stack, comp = [p], []
        seen.add(p)
        while stack:
            y, x = stack.pop()
            comp.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (y + dy, x + dx)
                    if q in pts and q not in seen:
                        seen.add(q)
                        stack.append(q)
        comps.append(comp)
    out = []
    for comp in comps:
        area = len(comp) / (ppu * ppu)
        if area < min_area:
            continue
        cy = sum(c[0] for c in comp) / len(comp) / ppu
        cx = sum(c[1] for c in comp) / len(comp) / ppu
        out.append((area, cx, cy))
    out.sort(key=lambda t: -t[0])
    print("%d overlap(s) larger than %.1f sq units" % (len(out), min_area))
    for area, cx, cy in out:
        print("   area %5.1f at x=%.1f y=%.1f" % (area, cx + x0, cy))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "split":
        split(sys.argv[2], sys.argv[3])
    else:
        # optional 5th argument: the viewBox x origin (6 for 7 7/8" M-Class pages) so positions are in panel units
        compare(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 2.0,
                x0=float(sys.argv[5]) if len(sys.argv) > 5 else 0.0)

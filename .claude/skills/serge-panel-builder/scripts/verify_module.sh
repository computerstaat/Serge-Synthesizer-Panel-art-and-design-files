#!/bin/bash
# Build one module, run every automatic check, render it, and make a side-by-side with the reference photo.
# usage: verify_module.sh MODULE "REFERENCE.jpg" "OUTPUT NAME" [SOURCE_SVG]
#   MODULE       a key in MODULES inside build_serge.py (e.g. creature)
#   OUTPUT NAME  name of the SVG (use the reference photo's name: "Quad Slope"); written next to the photo
#   SOURCE_SVG   the icon source (default: $SERGE_SOURCE, else "Control Generator.svg" in the current folder)
set -e
here="$(cd "$(dirname "$0")" && pwd)"
m="$1"; ref="$2"; name="$3"
outdir="$(cd "$(dirname "$ref")" && pwd)"
out="$outdir/$name.svg"
work="$(mktemp -d)"
if [ -n "$4" ]; then src="$4"; else src=""; fi
if [ -n "$src" ]; then python3 "$here/build_serge.py" "$src" "$out" "$m" "$work/reg.json"; else python3 "$here/build_serge.py" "" "$out" "$m" "$work/reg.json"; fi
echo "--- alignment checks (grid, panel gaps, labels inside panels, label/icon overlaps)"
python3 "$here/check_layout.py" "$work/reg.json" | grep -v "crescent box" || true
echo "--- line audit (connector lines crossing artwork; ends touching a jack or knob show as 4-10 sq units with the 4.2 lines and are fine)"
python3 "$here/audit_lines.py" split "$out" "$work"
"$here/render_svg.sh" "$work/lines.svg" "$work/lines.png" 1536 &
"$here/render_svg.sh" "$work/nolines.svg" "$work/nolines.png" 1536 &
wait
read vx vw < <(python3 -c 'import re,sys; m=re.search(r"viewBox=\"\s*([-\d.]+)[\s,]+[-\d.]+[\s,]+([\d.]+)", open(sys.argv[1]).read(4000)); print(m.group(1), m.group(2))' "$out")
ppu="$(python3 -c "print(1536/$vw)")"
python3 "$here/audit_lines.py" compare "$work/lines.png" "$work/nolines.png" "$ppu" "$vx" | head -12
echo "--- render + side-by-side"
"$here/render_svg.sh" "$out" "$outdir/${name}_preview.png" 2304
python3 "$here/compare_ref.py" "$ref" "$outdir/${name}_preview.png" "$work/compare" "$out"
echo "Compare images: $work/compare_full.png  $work/compare_L.png  $work/compare_R.png"

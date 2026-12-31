#!/bin/bash
# Render an SVG to PNG.
# usage: render_svg.sh IN.svg OUT.png [WIDTH_PX=1536]
# Renderer: $SERGE_RENDERER = firefox | chrome | rsvg, else the first that exists in that order.
#   firefox: the Mac (needs the MOZ_DISABLE_*_SANDBOX variables, set below)
#   chrome:  the Linux cloud sandbox
#   rsvg:    rsvg-convert, with Futura mapped to Liberation Serif so renders match the repo PNGs
# The height comes from the SVG's viewBox, so 8" M-Class (768), 7 7/8" M-Class (756) and modules all keep their shape.
# Safe to run several copies in parallel (each uses its own temp profile).
set -e
in="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$1")"
out="$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$2")"
w="${3:-1536}"
h="$(python3 - "$in" "$w" <<'E'
import re, sys
head = open(sys.argv[1], encoding="utf-8", errors="ignore").read(4000)
m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', head)
vw, vh = (float(m.group(1)), float(m.group(2))) if m else (768.0, 672.0)
print(round(int(sys.argv[2]) * vh / vw))
E
)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT

FF=""
for c in /Applications/Firefox.app/Contents/MacOS/firefox "$(command -v firefox || true)"; do [ -x "$c" ] && FF="$c" && break; done
CH=""
for c in "$(command -v google-chrome || true)" "$(command -v chromium || true)" "$(command -v chromium-browser || true)" \
         "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; do [ -n "$c" ] && [ -x "$c" ] && CH="$c" && break; done
RS="$(command -v rsvg-convert || true)"

r="${SERGE_RENDERER:-}"
if [ -z "$r" ]; then
  if [ -n "$FF" ]; then r=firefox; elif [ -n "$CH" ]; then r=chrome; elif [ -n "$RS" ]; then r=rsvg; else
    echo "no renderer found (install Firefox, Chrome or rsvg-convert)"; exit 1; fi
fi

url="$(python3 -c 'import sys,urllib.parse; print("file://"+urllib.parse.quote(sys.argv[1]))' "$in")"
echo "<html><body style='margin:0;background:#fff'><img src='$url' width='$w' height='$h' style='display:block'></body></html>" > "$tmp/wrap.html"

case "$r" in
  firefox)
    mkdir "$tmp/profile"
    MOZ_DISABLE_CONTENT_SANDBOX=1 MOZ_DISABLE_GPU_SANDBOX=1 MOZ_DISABLE_RDD_SANDBOX=1 \
    MOZ_DISABLE_SOCKET_PROCESS_SANDBOX=1 MOZ_DISABLE_UTILITY_SANDBOX=1 \
    "$FF" --headless --profile "$tmp/profile" --screenshot "$out" --window-size "$w,$h" "file://$tmp/wrap.html" \
      > "$tmp/log.txt" 2>&1 || true ;;
  chrome)
    "$CH" --headless=new --no-sandbox --disable-gpu --hide-scrollbars --user-data-dir="$tmp/chrome" \
      --window-size="$w,$h" --screenshot="$out" "file://$tmp/wrap.html" > "$tmp/log.txt" 2>&1 || true ;;
  rsvg)
    cat > "$tmp/fc.conf" <<'E'
<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig><include ignore_missing="yes">/etc/fonts/fonts.conf</include>
<alias binding="same"><family>Futura</family><prefer><family>Liberation Serif</family></prefer></alias></fontconfig>
E
    FONTCONFIG_FILE="$tmp/fc.conf" "$RS" -b white -w "$w" "$in" -o "$out" ;;
  *) echo "unknown SERGE_RENDERER=$r"; exit 1 ;;
esac
[ -s "$out" ] && echo "rendered $out ($r)" || { echo "render failed for $in ($r)"; exit 1; }

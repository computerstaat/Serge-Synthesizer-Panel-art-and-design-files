# Verification checklist (from the owner's feedback)

Run this list on every module, every pass. Each item came from a real correction. "Auto" means a script catches it;
"Eye" means compare the photo and the render side by side (`compare_ref.py`, zoom with `crop_ref.py`).

| # | Check | How |
|---|---|---|
| 1 | Everything is aligned: controls on the column/row grid, labels centred under their control, nothing off by a few units. | Auto: `check_layout.py`. Eye. |
| 2 | Every connector line the photo shows exists (jack to knob, knob to knob, jack to LED, jack to jack, knob to jack). Look for missing ones in every panel, not just the one being discussed. | Eye, line by line against the photo. |
| 3 | Switches sit where the photo puts them (the VCF switch was too high; it belongs between the jack row and the knob row), with labels above, below or beside as in the photo. | Eye. |
| 4 | Box outlines line up with the larger boxes: same top edge, same side edges as the panel, no second outline slightly offset, no duplicated boxes. | Eye at high zoom. |
| 5 | All boxes share one corner radius (8.89), circular, never oval. | Source check: `rx == ry`. |
| 6 | Outline and connector line width is 4.2 units everywhere (the repo weight). | Auto: grep stroke widths; scaled groups must be divided by their scale. |
| 7 | No "Y" junctions: sub-boxes are nested from the panel top, not stacked end to end. On new and redesigned panels, box lines curve into the panel's side (see SKILL.md). | Eye at the panel edges (zoom on every step). |
| 8 | Same icons, fonts, line widths as the source file (cloned, never redrawn). | Build uses clones; check no hand-made shapes crept in. |
| 9 | Same 12 unit grid copied from the source, white background layer, page opaque white. | Open `namedview`; check layers. |
| 10 | Layers: jacks, knobs, LEDs, switches only in `Jacks/Knobs`; graphics (outlines, lines, crescents, arrows, labels) in `Linework`; drill marks in `XXX`. | Check layer contents. |
| 11 | Every knob has the right arc: plain, crescent, or thin arc + crescent, exactly as in the photo (VC knobs, GAIN, FREQUENCY, FINE TUNE and the numbered knobs differ). A plain knob in the photo gets no crescent at all. | Eye, knob by knob. |
| 12 | Every control in the photo is present: count jacks, knobs, switches and LEDs per panel (the Ring panel lacked its carrier knob). | Eye: count. |
| 13 | Panels with fewer than eight rows: first row = row 0 (84), last row = row 7 (588), the rest equally spaced. | Compute positions. |
| 14 | Box shapes follow the photo's steps and notches (waveshaper, multiplier, slope generator, VCF, phaser). | Eye. |
| 15 | Text next to lines follows the photo's gaps: lines break around labels with clear space, labels do not sit on lines. | Eye; see rules.md "Labels". |
| 16 | No connector line crosses knob arcs, jacks, labels or outlines. A line ends at the outer edge of a knob's arc. | Auto: `audit_lines.py` (areas of 2-4 sq units at line ends are normal; anything above about 8 needs a fix). |
| 17 | Labels stay inside their panel (3.5 clear of the edge) and clear of drill marks. | Auto: `check_layout.py`. |
| 18 | The output file is named after the reference photo (`Quad Slope.jpg` -> `Quad Slope.svg`), with `_preview.png`. | Check names. |
| 19 | Re-check all panels of the module against the photo each pass, not only the panel just changed. Iterate at least three passes (build, render, compare, fix). | Process. |
| 20 | Do not overwrite files the owner re-saved or renamed. New names for rebuilt files. | Process. |
| 21 | Report what differs from the photo and what the checkers still flag, in plain words. | Process. |

| 22 | Page size is right for the format: M-Class `viewBox="6 0 756 672"` 7.875in; modules 1/32" off each side; nothing important sits in the trimmed 6 units at either edge. | Open the SVG header. |
| 23 | Type matches the repo: labels 13 px oblique regular, titles 15.5 px bold oblique bottom-aligned at 40.0, SERGE MODULAR footer, "serge" in each bottom-line gap, no STS text, no other logo. | Eye on the render; grep styles. |
| 24 | Every drill mark in `XXX` sits exactly on its control's centre, including controls moved by hand. A knob's body and arc can be separate groups: both moved, and the drill mark with them. | Compare icon centres with drill-mark centres (script or Inkscape XML editor). |
| 25 | No control is nudged off its grid position or stated midpoint "for looks". | Compute positions; compare with the grid. |
| 26 | Custom (LE) panels: hole positions come from the maker's board, the art is Serge style, nothing copied from the maker's panel; the recorded decisions in `modules.md` are all honoured. | Eye; check modules.md. |
| 27 | Labels are the owner's chosen words (e.g. COUPLER, not CUPL OUT) and sit at the normal 36-unit spacing like the other jacks. | Eye. |
| 28 | New and redesigned panels: every line of "Rules for new and redesigned panels" in SKILL.md holds over the whole panel, not only where it was last corrected. | Go through the list, spot by spot. |

## Before anything is printed

Panels get printed and drilled, so before saying a panel is ready to order:

1. Re-render the final SVG and the drill template and look at both at full size.
2. Check every hole against the parts and the real I/O boards: positions read from photos are estimates until they
   have been measured on the board. Say which positions are estimated.
3. Diff the new panel against the last printed version (or the reference) and list every moved control by name and
   distance, so nothing moves by accident.
4. Rebuild the drill template and the `tools/data/module_holes.json` entry from the same final SVG.
5. If the panel has an `.fpd` file, say that it still shows the old artwork until the owner rebuilds it.

## Typical mistakes that slipped through earlier (do not repeat)

- Reading a rect's corner after a flip transform gives the wrong edge; compute the full bounding box.
- Using the first `ControlGenerator.svg` ids after the file was re-saved: look the exemplar ids up again.
- Assuming a wrong crescent type from a quick look at a small photo; zoom 3x to 4x and look again.
- Placing a drill mark or border where a long label (FREQUENCY, BANDWIDTH) collides with it.
- Treating "square"/"box" requests as corners only; check line width, radius and edges together.
- Moving a knob's arc group but not its body group (they are separate in hand-edited files), or forgetting the drill
  mark in `XXX` (the Multi_Filter_LE Q knob).
- "Nudging" a knob down 10 units and putting a toggle on a jack row; both reached print.
- Calling a panel a maker's layout (e.g. "Low-Gain SSG") without checking the maker's photo. Check before saying it.
- Rendering with rsvg without the Futura alias: the PNG comes out in a sans font and no longer matches the repo.

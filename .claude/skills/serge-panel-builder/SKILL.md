---
name: "serge-panel-builder"
description: "Make Serge-format synth panel artwork (SVG, PNG, drill template) with the repo's icon set and layout rules. Use for a new Serge module, M-Class or quarter panel from a photo, a panel for another designer's circuit (e.g. Haible), a custom variant on another maker's board layout (e.g. Low-Gain), a panel fixed or checked, or a real Serge system added to the repo."
---

# Serge panel builder

Turn a photo, a list of modules or a maker's board layout into Serge-format panel artwork that matches the panels in
this repo: same icons, line widths, fonts, grid, layers and corner shapes. Then verify it, because the repo's owner reviews
every detail, and panels are printed and drilled for real: **a layout error costs real money.**

Run the scripts from this skill's folder. "The owner" below is the owner of this repo.

## Files in this skill

- `scripts/build_serge.py` builds an M-Class panel SVG (7 7/8" x 7", four to seven columns). Every jack, knob,
  crescent, toggle, LED, arrow and drill mark is a deep copy of an element in the icon source file, so the icons
  are identical. Panels are Python functions (`p_xfader`, `p_vqvcf`, ...); modules are lists of panels in the
  `MODULES` table near the end of the file.
- `scripts/check_layout.py` checks grid, panel gaps, label fit and label/icon overlaps.
- `scripts/audit_lines.py` finds connector lines that run through knob arcs, jacks or labels (render based).
- `scripts/render_svg.sh` renders SVG to PNG (Firefox, Chrome or rsvg, see below).
- `scripts/crop_ref.py` zooms into a reference photo. `scripts/compare_ref.py` makes side-by-side images.
- `scripts/verify_module.sh` runs build, both checkers, render and comparison for one module.
- `references/rules.md`: geometry, sizes, type, colours and layout rules. **Read it before writing any layout.**
- `references/verify-checklist.md`: every piece of the owner's feedback as a check, plus the before-print checks.
- `references/modules.md`: modules in the builder, and the custom panel on Low-Gain boards and its decisions.
- `references/repo-workflow.md`: where each file goes in the repo, what to regenerate, systems pages, git.

## Workflow

1. **Find the inputs.** The reference photo(s) and the icon source SVG (`Control Generator.svg`, not in this
   repo; its path goes in `$SERGE_SOURCE`). The builder clones icons by element id, so the source must
   still contain the elements in the `EX` table. If it is missing, see
   "Without the icon source file" below. For an existing repo panel, the repo SVG is the authority, not the
   builder: many repo panels were edited by hand after building.
2. **Decide the format and era.** M-Class (7 7/8" x 7"), single module (Loudest Warning 4U, 175 mm high), full
   panel (17" x 7") or quarter panel (4.25" x 7"); and the era (Modern/STS, SMMS paper 1979 squared boxes, SMMS
   1980 rounded boxes, Paperface, CGS). A module joins an era's set only when a photo confirms it looks like that
   era. Skip panels that are not in the Serge format.
3. **Study the photo before writing code.** Zoom with `crop_ref.py` (small photos need 3x to 4x). For each panel
   note: column count, every control with type, colour and label, which labels sit above or below, where connector
   lines run, box outlines (steps and notches), and each knob's arc style (plain, crescent, or thin arc plus
   crescent). The photo is the authority. Authentic Serge panels are drawn as printed: later additions seen on a
   photo (extra jacks, mods) are not part of the artwork.
4. **Custom panels on another maker's boards** (LE panels with Low-Gain, Prism or Elby I/O boards): take only the
   **hole positions** from the maker's board or photo, and draw everything in Serge style. Never copy their panel
   art. Keep the recorded decisions in `references/modules.md`; ask before changing one. Positions read from a photo
   are estimates: say so, and ask the owner to check them against the real boards before ordering.
5. **Map to the grid.** Columns `96 * c`, rows `84 + 72 * k` (half rows allowed). See `references/rules.md`.
   Place every control exactly on its grid position or on the stated midpoint. **Never nudge a control off its
   position for looks** (a Q knob moved 10 units and a toggle on the wrong row once made it to print).
6. **Write the layout.** Reuse a `p_*` panel when it exists. Otherwise copy the nearest function, change positions
   and labels, register the module in `MODULES`.
7. **Verify.** `scripts/verify_module.sh MODULE "photo.jpg" "Output Name"`. Go through
   `references/verify-checklist.md` against the side-by-side images. Fix, rebuild, repeat at least three times.
   Show the owner the render next to the reference and take their feedback before moving on.
8. **Editing a finished SVG by hand?** Every control has up to three parts: its icon in `Jacks/Knobs` (a knob's
   body and its arc can be separate groups), any arc or line in `Linework`, and its drill mark in `XXX`. Move all
   of them, then re-render and check the drill marks sit exactly on the icon centres.
9. **Publish to the repo** once the owner approves the panel, following `references/repo-workflow.md` (PNG, thumbs,
   overview, drill template, `module_holes.json`, site rebuild).
10. **Report honestly.** List what differs from the photo, what is estimated, and what the checkers still flag.

## Rules for new and redesigned panels

Authentic Serge panels stay as printed; these are for new layouts and redesigns. When one spot is corrected, look for the
same mistake over the whole panel, and go through this list again before showing each new version.

- **Round where box lines meet the sides.** Every inner box line curves (radius 8.8898) up into the panel's side, as on
  Variable Q VCF, and curves into any other line it joins.
- **Use rounded boxes to group controls.** Don't cut the panel into a table with dividing lines. An output that belongs to
  one section (an LFO's own output) gets its box inside that section, as on Son of Storm Tide (`SOSTF`).
- **Jacks closer to the top, knobs at the bottom, when possible.** Outputs first, then inputs and CV jacks. Tone and
  other set-and-leave knobs (LOW, MID, HIGH, SHAPE) go in the bottom row. Don't rearrange a layout the owner already
  likes to force this.
- **IN on the left, OUT on the right** when both fit at the same height. Fill empty space with switches rather than
  leaving a hole.
- **An attenuator is joined to its jack by a line**, and the name sits in a break in that line, between jack and knob. This
  goes for input levels and for CV amounts. Attenuator knobs have an arc (the swoosh), unless it would touch a line.
- **Stages in the order they happen**, as ATTACK, ON TIME, DECAY, OFF TIME on Trapezoid VCA.
- **Big knobs for the main controls** when there is room: the Davies 1913 drawing on `Living_VCOs` (28 mm), as on
  String Filter (RESONANCE, SPREAD) and Frequency Shifter (MANUAL, RANGE). The pot behind stays the usual 9 mm one, 7 mm hole.
- **No ON / OFF text beside on/off switches.** The switch's name is enough. Keep position labels when a switch picks
  between named things (MIX / DRY, HI / LO, RISE / BOTH / FALL). Switches that belong together stand in one row.
- **Another designer's circuit: every control of theirs, and nothing extra without asking.** Go through the maker's
  schematics, wiring drawings and trimmers for every control, jack and option, and list what is left out and why. Offer
  additions (extra outputs, CV inputs, level knobs) as suggestions, with roughly what each costs in parts; don't draw them in
  as if they were the maker's.
- **Boxing IN** is off by default. Triple Chorus has a box around the IN jack and its level knob, by request.
- **No S-trig jacks.** Serge doesn't use them.
- **Rotary switches** soldered to a board (Tayda A-8233) turn 45 degrees a step, so draw the position marks at 45.
- **Designer's name:** Haible panels carry "Haible" in the gap of the bottom line, with no Serge logo. The same place takes
  any other designer's name, in the panel's own lettering. Don't copy a maker's logo.
- **Where a jack interrupts a panel outline** (CHILD 1 / 2 on `Dual_Wogglebug`), the cut ends are flat (butt caps).
  Everywhere else lines keep round ends.

Reference for these: `Modern/Vector Graphics/Quarter Panel/Triple_Chorus.svg`. Quarter panels use columns at x = 60, 156,
252 and 348 on a 408 x 672 page, with the usual rows. (In the files the layers are shifted: 96, 192, 288 and 384 inside a
layer, 36 more than on the page.) A knob's arc reaches about 33 units above its centre, so put a jack
or a switch, not a knob with an arc, directly under a box line.

## Without the icon source file

`build_serge.py` needs the icon source SVG, which is not in this repo. Without it, start from a finished repo panel of the
same size and era instead: open its SVG, keep the page, `namedview` and layers, and make every control a deep copy of an
element that is already there (jack, knob, arc in `Linework`, toggle, LED, drill mark in `XXX`, a label, a title), changing
only the position and the text and giving each copy a new id. `Quarter Panel/Resonator.svg`, `Triple_Chorus.svg`,
`Subtle_Chorus.svg` (LED) and `Half Panel/Living_VCOs.svg` (big knob) were the sources for the newest panels. Never draw an
icon from scratch.

## Rendering notes

- `render_svg.sh` picks headless Firefox (with the `MOZ_DISABLE_*_SANDBOX` variables a Mac needs), then headless
  Chrome, then `rsvg-convert`. Force one with `SERGE_RENDERER=firefox|chrome|rsvg`. It reads the page size from the
  viewBox, so 8", 7 7/8" and module pages all keep their shape.
- With rsvg the script maps Futura to Liberation Serif through a fontconfig alias, which is what the repo PNGs
  were rendered with. Without the alias rsvg falls back to a sans font and the PNGs won't match the rest.
- Label widths in `check_layout.py` need Futura: macOS system font, `SERGE_FONT=/path/to/Futura`, or a file in
  `fonts/` next to `scripts/`. Without it the checker uses DejaVu Sans Bold (approximate widths).
- Run Python tools that import Pillow or numpy without `-I`.
- Do not overwrite files the owner has re-saved in Inkscape without asking. Write rebuilt files under a new name.

## Running the scripts

```
python3 scripts/build_serge.py "SOURCE.svg" "OUT.svg" MODULE [REG.json]     # SERGE_WIDTH=full for the old 8" page
scripts/verify_module.sh MODULE "photo.jpg" "Output Name" [SOURCE.svg]
python3 scripts/check_layout.py REG.json
python3 scripts/audit_lines.py split OUT.svg DIR      # then render DIR/lines.svg and DIR/nolines.svg
python3 scripts/audit_lines.py compare DIR/lines.png DIR/nolines.png PIXELS_PER_UNIT [VIEWBOX_X]
python3 scripts/compare_ref.py photo.jpg render.png OUTPREFIX [OUT.svg]
```

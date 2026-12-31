# Rules for Serge panel artwork

All numbers are SVG user units, 96 units = 1 inch. The artwork is laid out on the 8" grid (0..768 x 0..672).

## Page sizes (current repo)

- **M-Class:** `viewBox="6 0 756 672"`, `width="7.875in"`, `height="7in"`: 1/16" off each side of 8", so neighbouring
  panels don't crowd. Coordinates stay on the 768 grid; only the page window shrinks. The builder does this by
  default (`SERGE_WIDTH=full` for the old 8" page).
- **Single modules** (Loudest Warning 4U): 175 mm = `height="6.88976in"`, viewBox height 661.417. Each module is
  1/32" narrower on each side than its nominal width: viewBox x + 3 and width - 6, `width` attribute - 0.0625in,
  the grey outline rect moved from x 0.2 to 3.2 and 6 narrower. Mounting holes 3.2 mm, 3 mm from top and bottom,
  NMW - 1" apart and centred.
- **Full panels:** 17" x 7". **Quarter panels:** 4.25" x 7" (107.95 x 177.8 mm), mounting holes 6.35 mm from the
  sides and 3.175 mm from top and bottom.

## Grid and panel geometry

- **Columns:** seven columns, centre `x = 96 * c` for c = 1..7 (96, 192, ... 672). A module always uses all seven:
  for example 1+2+2+2, 2+2+1+2, 1+2+2+1+1, or 3+1+3.
- **Rows:** `y = 84 + 72 * k`, k = 0..7 (84, 156, 228, 300, 372, 444, 516, 588). Half rows (+36) are allowed for
  items the photo places between rows (switches, some knobs, labels).
- **Panel box:** top `T = 49.43`, bottom `B = 634.93`.
  - narrow (1 column): `x - 43.79 .. x + 43.79`
  - wide (2 columns): `midpoint +/- 91.78`
  - three columns: `X(c1) - 43.79 .. X(c3) + 43.81`
  - gaps between panels are 8.43, side margins 52.2.
- **Titles:** bottom-aligned: the last line on baseline 40.0, lines 13.4 apart (two lines: 26.6 and 40.0).
- **Footer:** `SERGE MODULAR` bottom right, x 715.90 (end anchor), y 663.5, Futura 24 px regular, letter-spacing
  0.8. No "Sound Transform Systems" text and no other logo.
- **"serge" in the bottom line:** every panel outline leaves a gap from centre - 23 to centre + 23 in its bottom
  line, with `serge` (bold 12 px) centred at y = B + 4.2. On non-Serge designs (CGS, Haible, ...) the designer's name
  takes that place in the middle of the bottom line, not below the panel.
- **Drill marks (X):** page corners at (24,12), (24,660), (744,12), (744,660), and one under every control
  (layer XXX), exactly on the control's centre. (Older files also had panel-edge marks at (51.6,72.9) etc.; the
  repo panels no longer show them.)

## Style

- **Line width:** every panel outline and connector line is 4.2 units (the repo's current weight; early files used
  2.496), round caps and joins, black. When an element sits inside a scaled group, divide by the group scale so the
  visible width stays 4.2.
- **Corner radius:** 8.8898 on every box, circular (rx = ry). Boxes that came from stretched rects had oval corners;
  never reuse those.
- **Font:** labels Futura Medium Oblique (`font-weight:normal;font-style:oblique`) 13 px; module titles Futura Bold
  Oblique 15.5 px; fill `#1d1d1b`, centred. Leave a little space between the titles and the panel line.
- **Icons:** never redraw. Clone the existing elements (jack blue/black/red, knob, crescent `cres1`, thin-arc+crescent
  `cres2`, toggle, LED dot, arrows, X marks). Recolour LEDs by replacing the fill. Drop the `foreignObject`
  Illustrator blobs (they make the file huge and render nothing).
- **Layers (bottom to top):** `Background` (white rect, locked), `Linework` (graphic: outlines, connector lines,
  crescents, arrows, labels; this is the print), `XXX` (drill marks), `Jacks/Knobs` (jacks, knobs, LEDs, toggles
  only; preview only). Cal Arts panels add one `Mod` layer per modification fitted on that system. Page colour white,
  opacity 1, 12 unit grid (origin 12, empspacing 4) copied from the source namedview, no guides.

## Labels

- Label baseline is 36 below a jack or knob centre. Exceptions follow the photo (GATE OUT sits above its jack).
- When a connector line runs through a label, break the line around it: the upper segment stops 7.5 above the
  label's cap height, the lower one starts 5.5 below the baseline and ends about 4 above the next crescent. For a
  jack at row 4 and knob at y = 480 this gives label baseline 422.5, lines 392.6-406.5 and 428-444.5.
- Labels inside knob gaps (EQ frequencies, "1 X FADE 2", "-5 +5") are intentional when the photo has them.
- Keep every label at least 3.5 clear of its panel edge.

## Boxes

- Nest boxes: every sub-box starts at the panel top `T` and keeps the panel's side edges, so only one corner of a
  step curves away. Do not draw two boxes that touch end to end; their corners make a "Y" flare with a white wedge.
- New and redesigned panels: a box line that meets the panel's side curves up into it (radius 8.8898). Stock panels made
  by the builder have a square corner (radius 0) there; leave those as they are. `box()` accepts a radius per vertex.
- Steps (L shapes) sit at the midpoint between two columns.
- Box bottom is the last label baseline + 6 to 12 (about row + 42), so the next jack is at least 9 clear.
- Panels with a second stacked block (two slope generators, two phasers) draw the first block as a nested box and
  the second block's sub-box with its own top edge along the first box's bottom.

## Knobs, lines and rows

- Look at every knob in the photo: plain knob, crescent (`cres1`), or thin arc + crescent (`cres2`). Wrong arcs were
  the most common error.
- Connector lines must stop at a graphic's edge, never cross it. A line leaving a knob toward a jack must end at the
  outer edge of the knob's arc.
- A panel with fewer than eight rows spaces its controls evenly: first at row 0 (84), last at row 7 (588), the
  rest equally in between (Ring panel: 84, 184.8, 285.6, 386.4, 487.2, 588).
- Horizontal toggles: `toggle(x, y, 270)` puts the lever on the right, `toggle(x, y, 90)` on the left. Vertical
  toggles have labels above and below, or to the right in three lines (RISE / BOTH / FALL).
- Photos are small and slightly distorted: row pitches differ by a few units from the 72 grid. Stay on the grid
  unless the difference is large or the owner asked for it.

## Jack colours and layout conventions

- Follow the reference photo. In new or redesigned panels: black = audio (and bipolar outputs), blue = CV and
  unipolar outputs, red = gate / trigger. Audio jacks are black across the repo (not the 1973 silver).
- Serge convention for redesigns: outputs at the top, inputs just below the outputs (as on the VCFQ). Don't box input
  sections unless the owner asks.
- A switch that serves several knobs sits at the midpoint between them (Multi_Filter_LE HI/LO: midway between the four
  Q VCF knobs).
- Cal Arts era gap rule: where one line meets or connects to another, the line underneath stops a small gap short.
- The clean outline knob from the Cal Arts black panel artwork is the knob used everywhere in new work.

## Eras

- **Modern** = STS-style rounded boxes on aluminium (also SMMS metal overlays; metal does not by itself mean STS).
- **SMMS** = Serge Modular Music Systems printed paper faces: 1979 squared boxes, 1980 rounded boxes. Module name on
  top with "serge" or "SERGE MODULAR MUSIC..." under it.
- **Paperface** = the 1973-76 simpler line-art style on paper; black ink only, banana jacks, same drill sizes.
- **CGS** = Ken Stone's designs drawn in Serge style. Ken's own-style panels are not Serge format: skip them.
- **Cal Arts black Serge** FPD files are negatives: black ink printed in the negative space so the silver shows
  through as the graphics.

## Drill holes (mm)

Knob 7; small rotary switch (Tayda A-6659) 9; banana jack double-D, 8.33 across the round sides, 6.35 across the
flats, flats left and right (Cinch 108-09xx); toggle 6.35; 1/4" jack 9.5; LED 6.35 (5 mm with lens; 4.25 only for
the few custom modules with small LEDs); push button 7; mounting 3.2.

## Rendering and tooling

- `scripts/render_svg.sh` picks Firefox (Mac, needs the `MOZ_DISABLE_*_SANDBOX` variables), then Chrome (Linux
  sandbox), then rsvg (with the Futura -> Liberation Serif fontconfig alias so renders match the repo PNGs).
- Output naming: use the reference photo's file name (`Quad Slope.jpg` -> `Quad Slope.svg`, plus
  `Quad Slope_preview.png`). In the repo, names use underscores (`Multi_Filter_LE.svg`).

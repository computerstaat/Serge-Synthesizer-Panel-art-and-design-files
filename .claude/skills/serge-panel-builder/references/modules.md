# Modules built so far

The builder makes the stock modules below. Many repo panels (all eras, the Cal Arts set, CGS, Haible, the LE panels)
were drawn or edited later outside this script: for those, the repo SVG is the authority. Start from the repo file
and edit it, or add a panel function here that reproduces it before rebuilding.

`MODULES` in `scripts/build_serge.py` maps a module key to its panels. Column numbers are 1..7.

| Key | Output name used | Panels (columns) |
|---|---|---|
| `timegen` | (legacy, hand placed) | X Fader, Variable Q VCF, VC Timegen Osc, Smooth / Stepped Generator |
| `multifilter` | Multi Filter | `p_vsvcf(1,2)`, `p_vbwvcf(3,4)`, `p_vqvcf(5,6)`, `p_mixpro(7)` |
| `waveprocessor` | Wave Processor | `p_ring(1)`, `p_triple(2,3)`, `p_wavemult(4,5)`, `p_mixer(6)`, `p_xfader(7)` |
| `critter` | Critter | `p_precision(1,2)`, `p_dtg(3,4,bipolar=True)`, `p_vsvcf(5,6)`, `p_xfader(7)` |
| `mayhem` | Mayhem | `p_vcacomp(1)`, `p_dtg(2,3)`, `p_smooth(4,5)`, `p_random(6,7)` |
| `quadslope` | Quad Slope | `p_dusg(1,3)`, `p_scaling(4)`, `p_dusg(5,7)` |
| `stereomixer` | Stereo Mixer | `p_quadosc(1,2)`, `p_dtg(3,4)`, `p_dualvca(5)`, `p_stereomixer(6,7)` |
| `eqshift` | EQ Shift | `p_eq(1,2)`, `p_dualphaser(3,4)`, `p_audiomixer(5,6)`, `p_xfader(7)` |
| `creature` | Creature | `p_xfader(1)`, `p_vqvcf(2,3)`, `p_timegen(4,5)`, `p_smooth(6,7)` |

## Panel functions

`p_xfader`, `p_mixpro`, `p_vsvcf`, `p_vbwvcf`, `p_vqvcf`, `p_ring` (six equal rows), `p_triple`, `p_wavemult`,
`p_mixer`, `p_precision`, `p_dtg` (options: `bipolar`, LED colours), `p_smooth` (LED colours), `p_random`,
`p_vcacomp`, `p_dusg` (three columns, two generators, LED colours), `p_scaling`, `p_dualvca`, `p_quadosc`,
`p_stereomixer`, `p_eq`, `p_dualphaser`, `p_audiomixer`, `p_timegen`.

## Helpers inside build_serge.py

`jack(x,y,kind)` kind = black, blue, red, purple; `dot(x,y,color)` LED; `knob(x,y,angle,cres)` cres = `cres1`,
`cres2` or `None`; `toggle(x,y,rot)`; `tri(x,y,kind,rot)` arrows; `text`, `line`, `box(points, radii)`, `rbox`,
`outer`, `title`, `vc_knob` (jack + label + broken line + knob).

## Icon source ids (must exist in the source SVG)

| Use | id |
|---|---|
| blue jack | `g46558-0-6-5-3-8-8` |
| black jack | `g46548-2-1-0` |
| red jack | `g27` |
| LED dot | `path27` |
| knob | `switch46612-7-6-2-2-6-30` (anchor pair `switch46612-7-6-7`) |
| crescent | `path46344-1-8-8-2-3-0`; thin arc + crescent `g7285` |
| toggle | `g46124-8-9-5-0-8-0` |
| drill mark | `g46362-5-5` (centres), `g7498` (corners) |
| arrows | `g94-8` (left), `g94-7` (right), `g94` (down) |
| label style | the text reading `VC RATE` |

If the source is re-saved in Inkscape and the ids change, look up the new ids by position and update the `EX`
table at the top of the builder.

## Custom panels on Low-Gain boards (LE)

These M-Class panels keep the Serge look but put each control where a Low-Gain Electronics (LGE) I/O board needs it.
Only hole positions come from Low-Gain; never copy Low-Gain's panel art. Positions taken from photos must be checked
against the real boards before printing.

### Multi_Filter_LE (in the repo)

- Variable Q VCF section uses the Low-Gain LGE112 Q Filter layout (with LGE108 gain cells).
- Slope VCF section: the Q knob sits on the 1V/OCT row (row 4), not lower.
- Q VCF HI/LO toggle at the midpoint of the four Q VCF knobs (y = (R[6] + R[7]) / 2 = 552), HI label 24 above,
  LO 32 below.
- Pot numbers are printed on the panel.
- An early version had both of the above wrong (knob nudged down 10, toggle on the jack row). Fixed in the repo; the
  drill marks moved with them.

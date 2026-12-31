# Notes for Claude: Serge-format panel art

Panel artwork for Serge-format synth modules, plus a build page per module, real systems and old manuals. **This repo is
public and is also the website**, so nothing private goes in: no personal details, prices paid, order numbers or links to
private pages.

[`README.md`](README.md) has the folder layout, the SVG layers and the panel specs (sizes, drill holes). That is the one
master copy of the specs; don't repeat them elsewhere.

## Drawing or changing a panel

Use the skill in [`.claude/skills/serge-panel-builder`](.claude/skills/serge-panel-builder/SKILL.md) every time, also for a
small fix. It holds the layout rules, the check list and the publishing steps. The points most often missed:

- **Authentic Serge panels are drawn as printed.** Don't improve them, and leave later additions seen on a photo out.
- **A photo decides the era.** A module joins Paperface, SMMS or Modern only when a photo shows that it looks like that era.
- **New and redesigned panels:** outputs at the top, inputs just below them, knobs towards the bottom, rounded boxes, no
  box around the inputs unless asked.
- **Jack colours:** black = audio, blue = control voltage, red = pulses. No S-trig jacks.
- **Icons are copied, never redrawn.** Lines 4.2 units, labels Futura Medium Oblique, module names bold oblique.
- **One panel at a time.** Show a picture (before and after for a change) and wait for the owner's OK before publishing.
- **A correction applies everywhere.** Look for the same mistake on the rest of the panel, and add the rule to the skill.
- **Holes are exact.** Boards are laid out from these drill positions, so list every hole that moves, and by how much.
- **Cal Arts panels:** the standard artwork is black on white, for a black print on a silver panel. The `_Black` versions
  look like the original instrument. Make both from the same holes.

## Files not to edit by hand

`make_site.py` writes the HTML pages in the root, `systems/`, `documentation/`, `thumbs/` and the gallery blocks in the
READMEs. `Modules/_source/make_pages.py` writes `Modules/*.html` from `Modules/_source/modules.json`. Change the source and
run `python3 tools/make_site.py` (needs `markdown` and `Pillow`), then read the diff before committing.

## Publishing

- Straight to `main` once the panel is approved and the checks pass, no pull request. Pull first.
- Commit under the owner's name only, with no co-author, tool or session lines. The command is in the skill's
  [`repo-workflow.md`](.claude/skills/serge-panel-builder/references/repo-workflow.md).
- Follow `.gitignore`: what it leaves out stays out.

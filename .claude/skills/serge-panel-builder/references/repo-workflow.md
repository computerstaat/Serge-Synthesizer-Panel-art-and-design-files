# Publishing panels to the repo

This repo is public, and also the GitHub Pages site
https://computerstaat.github.io/Serge-Synthesizer-Panel-art-and-design-files/. Run `git pull` first: `main` moves often.

## Where files go

```
<Era>/Vector Graphics/<Category>/<Name>.svg     the artwork (Inkscape SVG, three layers)
<Era>/Images/<Category>/<Name>.png              preview PNG (rendered from the SVG, 1400 px wide for M-Class)
<Era>/Drill Templates/<Category>/<Name>.pdf     1:1 drill template
thumbs/<Era>/Images/<Category>/<Name>.jpg       gallery thumbnail (made by make_site.py)
Modern/<Category>_overview.png                  every panel of the category at the same height
Systems/<System>.md + Systems/Images/           real Serge systems; systems/<System>.html is generated
tools/data/module_holes.json                    hole data used by the website Panel builder
```

- Eras: `Modern`, `Paperface`, `SMMS/Paper` (and `SMMS/Metal_Overlay`), `CGS`. Categories: `Module`, `M-Class`,
  `Full Panel`, `Half Panel`, `Quarter Panel`.
- Names use underscores: `Multi_Filter_LE`. A panel still in progress gets `UNFINISHED` in its name
  (the Panel builder skips those).

## Never commit

- Anything `.gitignore` leaves out (`Other/` and the local build files among it). Never use `git add -f`.
- Panel art copied from Low-Gain, Prism Circuits or Elby, or makers' documents: link to them instead.
- Private notes: personal details, prices paid, order numbers, links to private chats or pages.

## Steps after a new or changed panel

1. Final SVG in `Vector Graphics/` (check the page size: M-Class 7.875in, modules 1/32" off each side).
2. Render the PNG to `Images/` with `scripts/render_svg.sh` (rsvg with the Futura alias, or Firefox on the Mac) so it
   matches the other PNGs.
3. Drill template PDF to `Drill Templates/`: every hole at its real diameter with centre cross-hairs, the artwork
   faint underneath, a 50 mm scale bar, and the page size of the neighbouring templates. Take the hole centres from the
   drill marks in the final SVG, and compare the result with an existing template of the same category.
4. Category overview (`Modern/<Category>_overview.png`): all previews at the same height, so widths compare truthfully.
   Add or replace only the new panel's tile.
5. Update `tools/data/module_holes.json` for single modules the Panel builder offers.
6. `python3 tools/make_site.py` to rebuild the site pages, thumbnails, READMEs and the gallery.
7. Update the era README tables if make_site.py doesn't.
8. `.fpd` files are not rebuilt here. If the artwork or a hole changed and the panel has one, say that it is out of date.

## Systems pages

Follow `Systems/CME_La_Jolla_1973.md` and `Systems/CalArts_Black_Serge.md`: a short intro (where, when, source of the
line-up), an `Era:` line, the whole-system image (`Systems/Images/<System>.jpg`, built from the repo artwork), a
"Photos of the real system" list linking the sources, a table of panel | modules (left to right) | PNG · SVG · Drill
links, and notes. Add a row to `Systems/README.md` (System, Era, Panels, Status). Build any missing module panels in
the right era first; a module joins an era only when a photo confirms it. If the source page doesn't say whether its
order is left to right, check the photos.

## Git

- Work goes straight to `main` once the owner has approved the panel and the checks pass; no pull request. Keep unrelated
  drafts out.
- Pull right before pushing, and commit only the files of this change. `make_site.py` rewrites many pages: read the diff
  and leave out anything unrelated.
- Commits carry the owner's name only, with no co-author, tool or session lines:
  `git -c user.name=computerstaat -c user.email=computerstaat@users.noreply.github.com commit ...`

# PDF pattern to Stitchy: conversion log

Recorded while converting the Dagmar Jacket (PetiteKnit, 15 pages) on 2026-12-14, so the same steps can later run behind an API.

## What the PDF contained
- Pages 1 to 8: pattern text as real text (extractable with PyMuPDF). Sizes written as `a (b) c (d) e (f) g (h) i (j)`, 10 sizes. Measurements in cm with inches in brackets.
- Page 9: chart key. Each symbol is a separate embedded image (38 x 40 px for 1-stitch symbols, 65 / 97 / 123 px wide for 2 / 3 / 4-stitch cables). The key text sits beside them as real text, so symbol images and their names can be paired by vertical position.
- Pages 10 to 13: charts as flat raster images (1337 x 2147 down to 847 x 353 px). No vector grid. The back yoke image is stored with non-square pixels (page rotation 270 plus a stretched bbox).
- The knitter's own marks (highlights, handwritten notes) are PDF annotations (Stamp), not part of the images, so the raw images are clean.
- Page 15: size table as text.

## Pipeline that worked
1. `fitz` (PyMuPDF): extract page text, list images per page, save each image with its bbox. Render pages at 110 dpi for a human check.
2. Key: pair each page 9 image with the text line at the same y. Map the pattern's names to Stitchy symbols by hand (`dagmar_key.json`). Pattern-specific terms differ from the standard (their C3B is a k2/p1 twist, Stitchy T3B).
3. Chart reading (`pdfchart.py`):
   - Grid lines: a thin-line filter (pixel darker than the pixels 4 px above and below) catches the light grey grid but not rows of purl dots or grey no-stitch fills. Union with "dark full-length line" detection for the bold outer and repeat boxes. Snap to a lattice at the median pitch; extend the lattice while a weak line exists one pitch beyond either end (thick borders over grey areas were missed otherwise).
   - Non-square pixels: if x and y pitch differ by more than 20 percent, resize the image so cells are square, then re-detect.
   - Cell classification, left to right per row: try every key template (resized to the cell pitch, width = span cells), score = IoU of dilated dark masks with the 2 px grid border cropped off. Multi-cell templates win at IoU >= 0.30 and occupy their span (Stitchy convention: cable head at the rightmost cell, `cx` continuations to its left). Single cells: flat grey = no stitch, no dark pixels = knit, template at >= 0.20 = that symbol, else a compact dark blob in the center = purl.
   - Scores seen: correct template 0.30 to 0.45, wrong templates 0.03 to 0.15. Direction (B vs F, R vs L) is reliable because the templates come from the pattern's own key.
   - Result on 6 charts: 0 to 6 unknown cells each (all at thick stair-step borders), everything else matched.
4. Repeat boxes and brackets are not read automatically. Found by hand from the bold lines and the caption ("Work a total of 3 times", "3 (4) 5 (6) ... times") and expanded in `build_dagmar.py` (`expand_cols`). Size-dependent repeat counts are taken from the caption's size list.
5. Composite charts (sleeve = moss + p2 + honeycomb + cables + honeycomb + p2 + moss, in the round) were assembled from the component charts for the chosen size. Decreases were not drawn; a counter tracks them.
6. Steps were written by hand from the text (19 steps), keeping the size groups verbatim so the app filters them, linking each to its chart or counter.
7. `lock.js` encrypts the result for hosting; the app decrypts with the passphrase.

## Time and manual effort
- About 2 hours including building the tooling. Rerunning on a similar PetiteKnit PDF should take minutes for the charts; steps and repeat boxes still need judgment.
- Manual decisions: symbol mapping (11 entries), repeat box expansion, size choice, which rows are done, step boundaries.

## What an API version would need
- Text: send pages 1 to 8 to the model, ask for steps in the Stitchy JSON shape with size groups preserved; ask for the sizes list, gauge, yarn, needles, and the pattern's abbreviation key with "how to work it" text.
- Key images: crop and send with their names; the model maps them to Stitchy symbols (B/F, R/L direction matters).
- Charts: run `pdfchart.py` server side (deterministic, no model). Send the ASCII result plus the chart caption to the model only to resolve repeat boxes, brackets, start arrows, RS/WS of row 1 and which rows belong to which size.
- Review screen in the app: show each chart with the source image beside it; let the user fix cells, set the repeat box and the first-row side.
- Cost estimate for this pattern: text about 8k tokens in, charts as ASCII about 6k, key images 11 small images. Well under one dollar per pattern.

## Known gaps
- Back yoke: the chart shows the first 34 increase rows; larger sizes continue "as established" beyond the chart (not generated).
- Charts that are photos or scans (skewed, uneven lighting) would need deskewing before the grid step.
- Charts drawn without grid lines, or with colored cells (colorwork), need the color-cluster path instead of templates (xlsx2stitchy.py does that for spreadsheets).

## Second pattern: Anthe (Moonstruck Knits), 2026-12-14
- Mosaic (slip stitch) colorwork shawl, one size, 8 pages. Text extractable; two charts as clean raster images (36 px cells), legend as vector drawings, repeat boxes as red vector rectangles on the page (not in the images). Mapped the red rects onto image columns through the image transform matrix.
- Chart rows carry two knitted rows each (RS + WS with one yarn, given by the side bars). `anthe/mosaic_chart.py` reads cell color, glyph presence and the bar; `build_anthe.py` expands each chart row into RS and WS app rows (worked color = knit, V = purl on WS, other color = sl / sl wyif), pads the triangle with no-stitch cells and expands the repeat box to the real stitch count. App gained `rowYarn` so the strip and row dots say which yarn to pick up.
- Gotcha: phantom white cells at row edges (the neighbor's grey border line). Fixed by requiring border lines on both sides, and by deriving each row's span from the exact top row (triangle loses one cell per side per row).
- Check that caught errors: drawn width of row 1 + repeats must equal the stitch count in the text (17 + 17 x 8 = 153, 37 + 12 x 30 = 397). Worth automating: solve for the repeat count from the text's stitch count and flag non-integers.
- Written-row sections (hurdle stitch, slip stitch ribbon) stay as text steps with a row counter; their widths change every row so a static chart did not seem useful. (Rule since changed: every chunk gets a chart, see check 23b in EXTRACTION_CHECKS.md.)
- About 50 minutes.

## Private step text
Steps written by hand from a pattern live in `<slug>_steps.private.json` next to the build script, never in the script (Moby, Dagmar Jacket, Anthe, Berroco Block 9). These files are gitignored, so keep your own copy: the scripts cannot run without them.

## Web test set (free patterns), 2026-12-15
Built with `webtest/build_webtest.py`; the source files are in `webtest/` (not committed: PDFs, saved web pages, PNGs and text are copyrighted).
- **Berroco Cable Craze Block 9** (PDF). Chart and key are vector drawings, so `pdfchart.py` had nothing to read until the page was rasterized at 200 dpi (`b9_p5_200.png`) and the two charts cropped to their label extents. Key templates were cut from the drawn key (purl dot, ktbl, 2/2 LC, 2/2 RC). Result 0 unknown cells on both charts. Chart A is sts 43 to 1 and chart B sts 87 to 44, so they are joined into one 87-st chart; the text says rows 1 to 21 once then rows 12 to 21 nine times, which needed a new chart field `repeatFrom` (the app restarts at that row after the first pass). Row 1 is a WS row (`wsFlip`, `rsFirst:false`). About 40 minutes, most of it the rasterize-and-crop step.
- **V&A 1940s jumper** (PDF of retyped text). No charts. Lines wrap mid-row and page numbers sit between rows, so the cleaner now (1) removes bare page numbers, (2) forces every `Nth row`, `Row N`, `Next row`, `Inc row`, `Cast off`, `Change to` and every section heading onto its own line, then (3) joins the remaining wraps. Sentence-ending periods are not a safe join rule because `sts.` and `tog.` end lines. The app's `normalizeNotation` turns `1st row` into `Row 1`, `m.1` into `yo`, `sl.1, k.1, p.s.s.o.` into `skp`, `k.2 tog.` into `k2tog`, `cast off` into `bind off`; added `k3tog`/`p3tog`/`sssk` to the decrease coloring and kept `1 st.` singular. 12 steps, all rows checkable. About 20 minutes.
- **Berroco Jenny** (PDF). Written garter, no rows numbered, so steps carry a row counter only. Headings (`Center Square:`) share a line with their text; the heading list is given by hand.
- **Knitty Pyropa** (HTML). Chart is a small raster with the key inside the image and a red repeat box; not converted yet. Needs key glyphs cut from the image and the red box read from pixels.
- DROPS and Purl Soho could not be fetched (403 / Cloudflare); try saving the PDF from a browser.

## Size-aware charts (2026-12-15)
Every chart whose shape, repeat count, row range or markers depend on size now carries `bySize: {sizeIdx: {packed, cols, rows, repeats, repeat, repeatFrom, repeatEvery, repeatOffset, rowRepeat, markers, note, ...}}` with one entry per size in `p.sizes`. The app (`applySize`) swaps the active copy in on import and whenever the size changes on the Project page, keeping progress. Rule for conversion scripts: write every size, and write every size-dependent field in every entry (a field missing from an entry is kept from the previous size). Written steps need nothing: they keep all size groups verbatim and are filtered at display time. So a project is extracted once and can be knitted in any size.

## Own pattern library, 2026-12-15
18 purchased PDFs converted in four parallel batches (PetiteKnit written + Moby cable charts; colorwork; textured charts; written-only), one folder each under `patterns/own/<slug>/` with `build_<slug>.py`, `NOTES.md` and the gitignored text, images and `.stitchy.json`. Shared helpers: `own/common.py`, `own/pk_written.py`, `own/build_lib.py`, `own/shot.py` (Playwright/headless seeded screenshot). Stock sizes came from the knitter's PDF highlights: render each page with and without annotations, diff, and vote on which position in every size group is marked. App changes forced by this set: four more size styles (bracket groups, slash lists, comma lists with brackets, 9-size alternating), prefixed round labels (`Yoke Rnd 1`), `1st rnd` and ranges in the normalizer, C10 cables, per-size charts (`bySize`), pdf.js page rendering (iOS frames show page 1 only), projects stored in IndexedDB (the 18 files total 3.8 MB, over the localStorage budget). Sirena and Porcelain were written but their batch stopped before the screenshot check. Each NOTES.md has the per-pattern detail.

## Setup numbers (2026-12-29)
Every converted project should carry `spec`, which the Get ready page uses: `{m100, finished:[cm per size], body:[[lo,hi] cm per size], ease (cm), measure:'chest'|'head'|'foot', len:{role:[metres per size]}}`. `m100` is the pattern yarn's metres per 100 g; for strands held together use 1/(1/a + 1/b). Leave out what the pattern does not state. For older files `autoSpec` in index.html reads these from the intro text; check its result under "The pattern's numbers".

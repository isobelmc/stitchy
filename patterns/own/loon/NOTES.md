# Loon Sweater (cm knits), 2026-12-15

**PDF**: 14 pages, text layer on all pages. Sizes written as plain comma lists of 9 numbers (`84, 94, 102, ...`), no brackets. Nine per-size colourwork charts on pages 9 to 13 as raster images (1300 to 1660 px wide, 21 to 23 px cells, non-uniform pitch because each image is pasted from two pieces). Chart is read from the top right (top-down sweater), flat (RS/WS), with a thick repeat box and M1R/M1L letters on stair-step increase rows at the bottom. Designer footer on every page.

**What worked**: `readloon.py` reads grid lines from the image (threshold 120, lines are 1 px and sometimes only 123 to 131 grey), keeps every detected line rather than a fixed pitch, extends the lattice to the image edges for the short stair-step rows, and marks a cell as present when its top and bottom lines exist. Letters are found as dark ink on either colour; left letter = M1L, right = M1R by position (glyph shape classification was unreliable). Repeat box = the pair of thick vertical lines whose distance equals the box width that the stitch count demands. All nine sizes pass the arithmetic: top width + (repeats - 1) x box = cast-on, bottom width + the same = the stated count after increases. One chart with `bySize` for 9 sizes, box expanded, markers on the increase rows.

**Failed first time**: 16 (grid pitch 21 then 23 within one image; light grid lines under the threshold; stair-step rows too short to register as lines), 17 (R vs L glyph shape unreliable, solved by position), 5 (plain comma lists are not a size style the app knows; the builder rewrites 9-item lists as `a (b, c, ...)`), 4 (page footer regex swallowed page 2 because the page 1 footer ends differently).

**Time**: about 35 minutes.

| Loon Sweater | cm knits, per-size raster colourwork charts, comma-list sizes | 9 charts (one per size) with repeat box and increase letters | pass | 16 (uneven pitch, faint lines, stair steps), 17 (R/L glyphs), 5 (comma-list sizes), 4 (footer) |

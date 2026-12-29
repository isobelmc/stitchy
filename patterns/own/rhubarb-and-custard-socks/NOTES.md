# Rhubarb and Custard Socks (zaneteknits), 2026-12-29

**PDF**: 9 pages, 3 sizes in `a (b, c)` style, real text, no annotations. One 8 x 8 two-colour chart on page 5, drawn twice as vectors (shaded = CC, then shaded = MC). Start lines per size: st 7, 1, 3. No knitter highlights, so the default size is the sample's (2).

**What worked**: the chart is read straight from the filled vector rectangles (`page.get_drawings()`), no rasterizing. The two drawings are exact inverses, which checks every cell. `bySize` draws the full round (56, 64, 72 sts) from each size's start st, `repeatEvery` 8 with an offset so the brackets match the chart's own sts 1 to 8. Text is cut by anchors; techniques are repeated in the step that uses them. The script recomputes the toe, gusset, short row, heel flap and leg counts for all sizes, and checks that the sole centre lands on st 8 and the chart restarts at st 2 after the gusset.

**Failed first time**: 5 (ordinals `7th (1st, 3rd) st` are not filtered; rewritten as `st 7 (1, 3)`), 10 (heel flap rows 2 on are whole blocks per size, kept as three "size X only" steps), 14 (the PDF names a "Chart B" that does not exist; and every "gusset" became a link because the app cut the heading `Gusset increases` down to `Gusset`. Renaming the step did not fix it; the app now takes the whole heading line), 23 (open-ended chart: set to 10 repeats, about 73 rounds at gauge; the knitter can raise it).

**Gusset chart**: built from the written rounds (sts between the markers only, 20, 24 or 28 rounds, widths 5 to 23, 27 or 31), with checks on every width and that the stripes line up. It is separate from the colourwork chart because the colourwork row at the start of the gusset depends on foot length. `followPlan` ties it to the written rounds. The heel flap is not charted (check 27).

**Yarn**: the designer's yards per size are stored on each yarn as `need` and shown on Overview; the app's own count is only used for the percentage. `again: true` on the second sock counts the written work twice. The app's rough estimate (3 stitch widths of yarn per stitch) still runs low; calibrate it against a weighed project before changing it.

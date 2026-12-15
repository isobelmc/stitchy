# Moby Sweater Man (PetiteKnit), 2026-12-15

**PDF**: 20 pages, text layer on 1 to 8, key as 13 small images on page 8, charts as raster images on pages 9 to 19 (two families: XS to L with 8-st cables, XL to 5XL with 10-st cables; back yoke split over two pages, shoulders and front yoke split over two pages, cables and sleeves on one page each). User highlights are PDF stamps (size read as L from the highlighted size positions; 32 of 32 groups agreed).

**What worked**: `mobyread.py` (key templates cropped to the inside of their drawn border, cable templates cut from the clean small charts, a window-only dilation score, a purl-vs-ktbl post-check on ink height, a one-column lookahead so a cable is not claimed early, mirror fill of the last unknown cells). All 15 chart images read with 0 unknown cells after those fixes. Stitch arithmetic for every size matched the text (body 204 to 308, shoulders 35 to 61, front yoke 102 to 154, sleeves 76 to 104). Every chart carries all 9 sizes in `bySize`; `applySize` swaps them (verified by seeding size XL).

**Failed first time** (EXTRACTION_CHECKS numbers): 17 (key images carry a 3 px border and padding, templates had to be cropped; cable key drawings are thicker than the chart strokes, chart-cut templates match far better); 16 (ktbl loops read as purl dots at 37 px cells because the dilated IoU favoured the dot; fixed with ink-height check); 16 (family B cable charts had a phantom 33rd column); 20 (10-st cables are not in the app's symbol table, drawn as the C8 glyph over 10 cells); 18 (back yoke odd rows are WS, rsFirst had to be false); 24 (two chart families per size group; chart choice is a size decision, stored per size); 22 (moss | cable | mock | cable | moss panels composed per size, working order reversed to image order).

**Open**: composite panels assume double moss starts k1 p1 on row 1 (pattern says "as established"); sleeve decreases counted, not drawn; TS turning stitch uses the slip glyph; file is 866 KB (the two 80-row composed panels per size are most of it).

**Time**: about 2 hours including the reader changes.

| Moby Sweater Man | PetiteKnit, key images, raster charts in two size families | 15 chart images, partial-page splits, repeat boxes, short rows as no-stitch | pass | 17 (key border crop, chart-cut cable templates), 16 (ktbl vs purl, phantom column), 20 (10-st cable glyph), 18 (WS first), 24 (size families) |

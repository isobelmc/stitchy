# Dagmar Sweater (PetiteKnit), 2026-12-15

**PDF**: 12 pages, text on 1 to 7, key as 14 images on page 7, charts as raster images on pages 8 to 10 (back yoke; right and left shoulder and front on one image; right cables, left cables, honeycomb). Same drawings as the Dagmar Jacket. No size highlight (user said L).

**What worked**: `pdfchart.py` unchanged with the page 7 key images mapped by their text order: yoke 82x50 (6 unknown, all at the stair edge), shoulder/front 88x51, cables 26x28, honeycomb 16x8, 0 unknown. Shoulders split at the no-stitch block (31 + 26 + 31), rows 1 to 29 per side with the edge 2 sts worked 3 (4) 5 (6) 7 (8) 9 (10) 11 (13) times; front rows 30 to 51 with the center 8-col box worked twice. Arithmetic asserted for all 10 sizes (pick up 35 to 55, front 104 to 144, sleeves 86 to 96). Sleeves composed per size as in the jacket. Written steps from the text via `pk_written.py` with sub-step splitting.

**Failed first time**: 19 (the front box count is not in the text; solved for from the stitch count, 2 not 3); 24 (step-to-chart links by text match needed `in` rather than `startswith` because sub-steps merge sentences); 23 (yoke chart shows 34 increase rows for every size; larger sizes continue uncharted, counter).

**Time**: about 35 minutes (jacket pipeline reused).

| Dagmar Sweater | PetiteKnit, same charts as the jacket | 5 raster charts, combined shoulder image, repeat boxes | pass | 19 (box count from arithmetic), 24 (link matching), 23 (uncharted increases) |

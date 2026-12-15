# Norma Blouse (My Favourite Things Knitwear)

## What the PDF contained
13 pages, text layer, 9 sizes `XS (S) M (L) XL (2XL) 3XL (4XL) 5XL` so every group ends on a bare number; three colours (A, B, C) written as `k1-A, k1-B`; rows and rounds as `1st row (RS):` / `1st rnd:`; the 20-round stripe repeat starts at a different round per size (`XS: Work rnds 9th – 16th once`).

## What worked
8 steps (Back, Left shoulder, Right shoulder, Yoke, Body, Sleeves, Neck, Finishing). `1st row` lines are normalised to `Row 1` and become checkboxes. `1st rnd` lines are NOT (the normaliser only handles `row`), so the yoke, body and sleeve rounds stay as text.

## What failed first time (EXTRACTION_CHECKS numbers)
5 (size style): the alternating regex requires the group to end with `(n)`, so with 9 sizes the last bare value is dropped (8 values against 9 sizes) and everything shows with a warning. 7: `1st rnd` not normalised. 13: per-size start round of the 20-round repeat is a table in prose; not resolved.

## Time
about 8 min

## Test matrix row
| Norma Blouse | MFT Knitwear, 9 alternating sizes ending on a bare number, 3-colour stripes | none | steps pass; size filter needs the trailing-number fix; `1st rnd` needs the normaliser | 5 (odd-count alternating), 7 (`1st rnd`), 13 (per-size start round) |

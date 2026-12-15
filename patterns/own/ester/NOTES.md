# Ester (Skappel Oslo), conversion notes, 2026-12-15

## What the PDF contained
- 10 pages, real text. Sizes S M L written as `214S 254M 270L` (letter suffix per number, sometimes split over lines in the intro). Measurements in cm only.
- Four colorwork charts drawn as vector dot grids on pages 7 and 8 (Pattern A 8x10, B 6x12, D 6x12, C 48x48) with size arrows under the charts ("Start body M", "Start sleeve L", "Mid") and "Change color" arrows beside rows 12 and 36 of Pattern C.
- Page 10 is a photo; no scans, no annotations.

## What worked
- Page render at 200 dpi, crop per chart, `pdfchart.grid` for the lattice, dot = dark blob in the cell center (threshold 0.25). All four charts read cleanly; Pattern A and the first and last rows of Pattern C were checked cell by cell against the page.
- Per-size start columns go into `bySize` as `repeatOffset` (one grid, six charts: A body, A sleeve, C body, C sleeve, C yoke, B, D) so the size switch moves the start arrow without re-extraction.
- Steps split on the pattern's own headings plus sentence anchors inside BODY and SLEEVES; raglan and sleeve-increase counters linked.

## What failed first time (EXTRACTION_CHECKS numbers)
- 5: the `214S 254M 270L` size style is not one the app filters. The build rewrites it to `214 (254, 270)`; the app should learn this style (not changed here, index.html is out of scope).
- 6: the sleeve cast-on for size L is missing in the PDF (`52S 54M Lstitches`); set to 60 from the count after the increase round (61).
- 9: the PDF's `US 8 / 6 mm` is a typo for the 6 mm needle (US 10); corrected in the text.

## Time
About 35 minutes.

## Test-matrix row
| Ester (Skappel Oslo) | Norwegian, sizes as `214S 254M 270L`, vector dot charts | 4 colorwork dot grids, per-size start arrows | pass | 5 (letter-suffixed size style), 6 (missing L count in PDF) |

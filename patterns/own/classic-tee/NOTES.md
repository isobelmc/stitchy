# The Classic Tee (Darling Jadore)

## What the PDF contained
14 pages, text layer, 9 sizes as a comma list with size M in brackets `96, 98, (98), 98, 100, 100, 104, 104, 106`; every page carries 7 decorative images (ignored); bullets `•` and `o` on their own lines; headings printed after their text at the bottom of each page (`PATTERN PT. 3`).

## What worked
7 steps, one per pattern page (Collar / neck, German short rows, Yoke / raglan increases, Sleeve division + body, Bottom ribbing, Sleeves, Blocking and care). Intro from the six NOTES pages.

## What failed first time (EXTRACTION_CHECKS numbers)
5 (size style): the comma list is not recognised (needs the comma-list regex). 9: rows are labelled `Neck Rnds 1-5:`, `Yoke Rnd 1 (and all odd-numbered rnds; An increase rnd):`, `Sleeve Cuff Rnds 11-13:`, which ROWDEF does not match (word prefix and `1-5` range), so no checkboxes. 8: section headings sit at the bottom of the page text, after the body.

## Time
about 8 min

## Test matrix row
| The Classic Tee | Darling Jadore, comma list with one bracketed size, prefixed row labels | none | steps pass; no row checkboxes; size filter needs the comma-list regex | 5 (comma-list style), 9 (prefixed row labels `Neck Rnds 1-5:`), 8 (heading after body) |

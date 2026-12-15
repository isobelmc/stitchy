# Groovy Tank (Emma Jaeger, Midsummer Knits)

## What the PDF contained
15 pages, text layer, 10 sizes written `1 (2, 3, 4) (5, 6, 7) (8, 9, 10)`; written only, no charts; size guide as a two-page table; stitch-count reference tables on pages 13 to 14; footer and hashtag on every page.

## What worked
8 steps by section heading (Body, Bust, Armholes & Neck Detailing, Right side of neckline, Strap, Left side of neckline, Finishing, Stitch Count Reference Guide). Rows (`Round 1 (WS):`) become checkboxes; the `Sizes 3-10 only` / `All Sizes` sub-headings and `Neckline section N` labels sit on their own lines.

## What failed first time (EXTRACTION_CHECKS numbers)
5 (size style): renderPattern's bracket-group regex stops after the first `(…)` group, so `176 (208, 240, 268) (300, 328, 360) (388, 420, 448)` reads as 4 values against 10 sizes and shows all values with a warning. Also the first value can be `-` (`- (-, 14, 17) …`). 9: the page footer and `#GroovyTank` line broke blocks until stripped. 11: the size-guide table flattens to one value per line (left in the intro as is).

## Time
about 10 min

## Test matrix row
| Groovy Tank | Emma Jaeger, multi-group sizes `a (b, c, d) (e, f, g) (h, i, j)` | none | steps pass; size filter needs the multi-group regex | 5 (multi-group style), 9 (footer lines) |

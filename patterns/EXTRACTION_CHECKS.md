# Pattern extraction: checks that run on every upload

The list every pattern goes through, in order, whether it is converted here by hand, by `Split into steps` in the app, or later by the Claude import. Each check has a pass condition; failures are shown to the user on the review screen, never fixed silently. Keep this file current as cases are added; the test matrix at the end is where new PDF types get logged.

## A. Document intake
1. Text layer present: pages with text are extracted; pages without (scans) are flagged for OCR. Pass: at least the instruction pages have text.
2. Page roles: cover, intro (sizes, materials, gauge, techniques, abbreviations), instructions, charts, schematic. Pass: every page has one role; chart pages are listed with their image sizes.
3. Annotations separated: user highlights and notes (PDF annotation layer) are kept out of the images and text. Pass: raw chart images contain no marks.

## B. Intro versus instructions
4. Blocks with no instruction vocabulary (CO, cast on, Row, k, p, sts, rep, pick up, bind off, join, decrease, increase, markers) go to Intro. Pass: the first instruction block starts the pattern text; cover prose, yarn tables and the abbreviation list are in Intro.
5. Sizes: the size list is found (e.g. `XXS (XS) S (M) ...`) and the group style is detected, `a (b, c)` or alternating `a (b) c (d)`. Pass: size count equals the group length in at least 90 percent of size groups; mismatches are listed.
6. Gauge, needles, yarn, finished measurements captured as fields. The designer's yardage goes on each yarn as `need` (one amount per size), so Overview shows it instead of the app's rough estimate. Finished and body sizes, ease and yarn thickness go in `spec` (see CONVERSION_NOTES, Setup numbers).
7. Abbreviations and the designer's own definitions (M1Lk, C3B meaning k2/p1 twist, special stitches) captured as a key with "how to work it" text, each mapped to a Stitchy symbol or marked as unknown (`unk`, drawn as a `?` stitch). A symbol is never guessed.

## C. Steps
8. Section headings become step titles (short line followed by instructions). Pass: no step titled `Step N`; a step without a heading gets its first sentence as its title.
9. Step boundaries fall on section headings, `Next row` / `Row N` groups, and "Next, work ..." references, not on PDF page breaks or line wraps.
10. Size groups inside steps keep the pattern's exact spelling so the app can filter to one size.
11. Measurements keep units, with the bracketed unit kept as the alternate (`34 cm [13½ in]`).
12. "At the same time", "until ... measures" and repeat counts are present verbatim (the app highlights them).

## D. Named stitch patterns and references
13. Every named section defined by rows (`Hurdle Pattern, tier 1`, `Slip Stitch Ribbon`, `Honeycomb cable`) is registered with its rows, including `Row 3 & 4: repeat Row 1 & 2` resolved to the rows it names.
14. Every reference (`work Row 1 to 6 of the Slip Stitch Ribbon`, `... once more`, `tier 1 then tier 2`) resolves to a registered pattern. Fuzzy match tolerates the designer's typos (`Slip Stich`) and punctuation in names (`Hurdle Pattern, tier 1`). Pass: zero unresolved references; each unresolved one is listed with the step it sits in.
15. Expanded rows are checkable one by one in the Work view; stitch counts stated after a reference (`; 169 sts`) are kept as a check value.

## E. Charts
16. Each chart image is read into cells: grid detected (pitch, origin, square cells after un-stretching), no-stitch cells, colors, symbols. Pass: unknown cells below 1 percent, all at borders.
17. Key symbols are matched from the pattern's own key images so direction (B/F, R/L) is right; the chart draws the pattern's own glyphs.
18. Chart orientation: row 1 position (bottom or top), first row side (RS or WS), in the round or flat, reading direction.
19. Repeat boxes and brackets: found (vector rectangles or bold lines), with their size-dependent repeat counts from captions (`work a total of 3 (4) 5 ... times`).
20. Stitch-count arithmetic: for row 1 of every chart, drawn width (minus increase cells) plus repeats times box width equals the stitch count stated in the text. Pass: an integer repeat count; this check caught both wrong box widths and phantom edge cells so far.
21. Mosaic and two-row charts: side bars give the yarn per chart row; each chart row expands to RS and WS rows; the other color's stitches become slips.
22. Composite sections (sleeve = moss + p2 + chart + chart + p2 + moss) are assembled for the chosen size when the text defines them.
23. Charts worked more than once get a repeat count; charts that continue "as established" beyond the drawn rows are flagged, and the pattern is drawn as it stands at that point.

## F. Links and structure
23b. **Every chunk of knitting has a chart**, even when the chart is plain, confusing or does not seem useful: some knitters follow a picture, not sentences. A chunk is one section (cuff, gusset, heel turn, yoke), usually several steps. If the pattern prints no chart for it, one is drawn from the written rows. Rows whose width changes are drawn at their real width with no-stitch cells around them, short rows end in a turn mark, repeats are drawn once with the count noted, "until it measures" gets a few rows plus the length as a note, and unclear stitches are `?`. Pass: the only steps without a chart have no knitting in them (blocking, weaving in, sewing).
24. Every step that names a chart is linked to it; steps that use several charts at once carry all of them (tabs in Work).
25. Every chart is linked from at least one step; orphan charts are listed.
26. Counters: a row counter per written section, a decrease counter where the text counts decreases, linked to the right steps. A counter used by one step gets its "of" from that step's repeat line in the knitter's size: name it "... repeats" to count passes, anything else counts rows.
27. Written sections keep their row list as well as their chart (23b), and the row numbers in both match, so the app can move them together.

## G. Output checks
28. Round trip: the generated project imports into the app with no console errors; every chart renders; every step opens.
29. Progress markers from the user (highlights, "I am on row 15") set the starting position.
30. Review screen: the user sees, per chart, the source image beside the parsed grid, the repeat box, row 1 side, and all flagged items from A to F, and must confirm before the project is saved.

## Test matrix (add one row per PDF tried)

| Pattern | Designer style | Charts | Result | Checks that failed first time |
| --- | --- | --- | --- | --- |
| Ski mountain sweater | spreadsheet, color fills | 5 colorwork grids in xlsx | pass | none (xlsx path) |
| Dagmar Jacket | PetiteKnit, key as images, charts as raster | 5 textured charts, repeat boxes | pass | 16 (grid pitch from dot rows), 20 (phantom edge cells), 24 (sleeve steps multi-chart) |
| Anthe | Moonstruck Knits, mosaic | 2 mosaic charts, red vector repeat boxes | pass | 14 (typo `Slip Stich`, comma in name), 13 (repeat rows), 20 (box width) |
| Berroco Cable Craze Block 9 | Berroco free PDF, cable chart drawn as vectors, key as vector glyphs | 2 cable charts (left and right halves of one 87-st row), partial row repeat (rows 12 to 21 x 9) | pass | 16 (vector chart: rasterize the page at 200 dpi first; crop to the label extents), 23 (partial repeat needed `repeatFrom`), 24 (two charts = one row, joined by hand) |
| V&A "off-duty" jumper (1940s) | retyped vintage text, no charts, UK notation | none | pass | 9 (PDF line wraps and page numbers broke rows; rows and headings must start their own line before joining), 7 (`m.1`, `sl.1, k.1, p.s.s.o.`, `cast off`, `1st row` need the notation normalizer), 15 (`k.3 tog.` not colored as a decrease until k3tog was added) |
| Berroco Jenny | written-only garter, five picked-up sections | none | pass (counter only) | 8 (`Center Square:` heading sat on the same line as its text), 26 (row counts like `knit 19 rows` are not yet turned into a counter target) |
| Knitty Pyropa | HTML page, lace chart as a 650 px image with the key inside the image and a red repeat box | 1 lace chart | not built yet | 17 (key glyphs must be cut from the chart image itself), 19 (red box is raster, not vector) |
| Chantal Sweater V-neck | Moreca Knit, slash sizes `a/b/c/d/e/f/g` | none | steps pass; size filter needs the slash regex | 5 (slash style), 9 (stitch breakdown lines) |
| The Classic Tee | Darling Jadore, comma list with one bracketed size, prefixed row labels | none | steps pass; no row checkboxes; size filter needs the comma-list regex | 5 (comma-list style), 9 (prefixed row labels `Neck Rnds 1-5:`), 8 (heading after body) |
| Dagmar Sweater | PetiteKnit, same charts as the jacket | 5 raster charts, combined shoulder image, repeat boxes | pass | 19 (box count from arithmetic), 24 (link matching), 23 (uncharted increases) |
| Ester (Skappel Oslo) | Norwegian, sizes as `214S 254M 270L`, vector dot charts | 4 colorwork dot grids, per-size start arrows | pass | 5 (letter-suffixed size style), 6 (missing L count in PDF) |
| Groovy Tank | Emma Jaeger, multi-group sizes `a (b, c, d) (e, f, g) (h, i, j)` | none | steps pass; size filter needs the multi-group regex | 5 (multi-group style), 9 (footer lines) |
| Home Camisole | Caidree, comma list with alternate sizes bracketed | none | steps pass; size filter needs the comma-list regex | 5 (comma-list style) |
| LASSE Hat | Paula_m, written only, per-size decrease blocks | none | pass | 8 (mid-paragraph headings), 10 (size branches as blocks), 9 (headers and footers) |
| Levitate Wrap | MFT Knitwear, 8 alternating sizes | none | pass | 9 (short imperative lines) |
| Lillehammer '94 | House of Yarn, vector symbol charts, 5 colours, Norwegian size lines | 6 diagrams in 2 drawings, size lines, 30-st and 8-st repeats | pass | 16 (vector paths, rotation, box edges), 19 (bracket rows from thick lines; 113 vs 115 rows), 22 (sleeve width changes), 9 (standalone headings) |
| Loon Sweater | cm knits, per-size raster colourwork charts, comma-list sizes | 9 charts (one per size) with repeat box and increase letters | pass | 16 (uneven pitch, faint lines, stair steps), 17 (R/L glyphs), 5 (comma-list sizes), 4 (footer) |
| Moby Sweater Man | PetiteKnit, key images, raster charts in two size families | 15 chart images, partial-page splits, repeat boxes, short rows as no-stitch | pass | 17 (key border crop, chart-cut cable templates), 16 (ktbl vs purl, phantom column), 20 (10-st cable glyph), 18 (WS first), 24 (size families) |
| Norma Blouse | MFT Knitwear, 9 alternating sizes ending on a bare number, 3-colour stripes | none | steps pass; size filter needs the trailing-number fix; `1st rnd` needs the normaliser | 5 (odd-count alternating), 7 (`1st rnd`), 13 (per-size start round) |
| Olga Sweater | PetiteKnit, written only, stripes and short rows | none | pass | 9 (row label and body on separate lines), 8 (step titles) |
| Sophie Hood | PetiteKnit, written only, one section | none | pass | 8 (single heading), 9 (paragraph merges) |
| A Thousand and One Suns Cowl | zaneteknits, one size, CMYK raster chart with numbering | 1 two-colour chart, repeat twice | pass | 1 (CMYK), 16 (lines under grey blocks), 8 (sentence boundaries), 19 (repeat count in text only) |
| Zipper Sweater Light Man | PetiteKnit, written only, raglan | none | pass | 9 (row label joins), 26 (stitch distributions stay prose) |
| Rhubarb and Custard Socks | zaneteknits, 3 sizes, toe-up socks, 8 x 8 vector chart drawn twice (inverse colours) | 1 two-colour chart, per-size start sts, one copy per sock | pass | 5 (ordinal size group), 10 (heel flap blocks per size), 14 (reference to a missing Chart B), 23 (open-ended repeat) |
| sirena | Cookie the Knitter, vector cable/lace charts with repeat boxes, 8 sizes | built, not verified (batch stopped on rate limit) | check in app before knitting | 28 |
| porcelain | leKnit, 25 small raster chart images with highlight marks, 6 sizes | built, not verified (batch stopped on rate limit) | check in app before knitting | 28 |

Types still untested: scanned PDFs; crochet. Everything else above has at least one converted example.

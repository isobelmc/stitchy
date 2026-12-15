# LASSE Hat (Paula_m, Susanne Müller), 2026-12-15

**PDF**: 5 pages, text only, no charts. Sizes `48-50 cm (51-53 cm) 54-56 cm (57-60 cm)` with the alternating bracket style in the text (`96 (104) 112 (120)`). Rounds 1 to 12 are written for all sizes, rounds 13 onward as four separate size blocks. Page header and footer repeat on every page.

**What worked**: generic text pipeline (`common.clean_text` + `steps_from_sections`); every round becomes a checkbox with the size filter working on the bracket groups. The four size-specific blocks are four steps titled "... size X only" with a leading sentence, since the app filters numbers inside a line but cannot hide whole blocks.

**Failed first time**: 8 (headings like "Join work to rnd" sit mid-paragraph and had to be listed by hand), 10 (whole-block size branches are not expressible as size groups), 9 (page header/footer lines inside the instructions).

**Time**: about 10 minutes.

| LASSE Hat | Paula_m, written only, per-size decrease blocks | none | pass | 8 (mid-paragraph headings), 10 (size branches as blocks), 9 (headers and footers) |

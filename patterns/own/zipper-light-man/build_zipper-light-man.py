#!/usr/bin/env python3
"""Zipper Sweater Light - Man (PetiteKnit): written-only top-down raglan with zipper, 8 sizes, stock L."""
import sys; sys.path.insert(0, '..')
from pk_written import *

H = ['PATTERN', 'Size guide', 'About raglan increases', 'Collar', 'Yoke', 'Body', 'Sleeves', 'Installing the zipper']
t = clean('zipper-light-man_text.txt', H)
secs = sections(t, H)
intro = '\n\n'.join(b if not h else f'{h}\n{b}' for h, b in secs if h in ('', 'PATTERN', 'Size guide', 'About raglan increases'))
WORK = ('Collar', 'Yoke', 'Body', 'Sleeves', 'Installing the zipper')
steps = []
for h, b in secs:
    if h in WORK:
        b = b.split('Mette Wendelboe Okkels')[0].strip()
        steps += substeps(h, b)
pattern = '\n\n'.join(f'{h}\n{b.split("Mette Wendelboe Okkels")[0].strip()}' for h, b in secs if h in WORK)
SIZES = ['XS', 'S', 'M', 'L', 'XL', '2XL', '3XL', '4XL']
p = project('zipper-sweater-light-man', 'Zipper Sweater Light Man', '#3B5B3A', SIZES, 3, intro, pattern, steps,
            [{'role': 'MC', 'name': 'Peer Gynt', 'hex': '#3B5B3A', 'yards': 0}],
            'Zipper Sweater Light - Man by Mette Wendelboe Okkels, PetiteKnit (purchased pattern)', 'https://www.petiteknit.com/products/zipper-sweater-light-man',
            yarn='Peer Gynt by Sandnes Garn, 750 (800) 850 (900) 950 (1000) 1050 (1050) g; 6 mm zipper 35 cm', weight='DK',
            needles='3 mm [US2½] 80 cm, 3.5 mm [US4] 80 cm, 4 mm [US6] 40/80/100 cm circulars; 4 mm and 3.5 mm DPNs',
            gauge='20 sts x 28 rows = 10 cm in stockinette on 4 mm after wash and blocking', source='PetiteKnit, Zipper Sweater Light - Man (English PDF)',
            notes='Written-only pattern. Raglan rounds and sleeve decreases are counted with the Rows counter.')
write(p, 'zipper-light-man.stitchy.json')
for s in steps: print('  ', s['title'], '|', s['text'][:70].replace('\n', ' / '))

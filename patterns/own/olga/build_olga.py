#!/usr/bin/env python3
"""Olga Sweater (PetiteKnit): written-only striped top-down sweater, 10 sizes, stock XL."""
import sys; sys.path.insert(0, '..')
from pk_written import *

H = ['PATTERN', 'Size guide', 'About increases and decreases', 'Back yoke', 'Left shoulder', 'Right shoulder', 'Front yoke', 'Body', 'Sleeves', 'Neck edge', 'Finishing', 'Abbreviations']
t = clean('olga_text.txt', H)
secs = sections(t, H)
intro = '\n\n'.join(b if not h else f'{h}\n{b}' for h, b in secs if h in ('', 'PATTERN', 'Size guide', 'About increases and decreases', 'Abbreviations') and 'COPYRIGHT' not in b)
intro = intro.split('Mette Wendelboe Okkels')[0].strip()
steps = []
for h, b in secs:
    if h in ('Back yoke', 'Left shoulder', 'Right shoulder', 'Front yoke', 'Body', 'Sleeves', 'Neck edge', 'Finishing'):
        steps += substeps(h, b)
pattern = '\n\n'.join(f'{h}\n{b}' for h, b in secs if h in ('Back yoke', 'Left shoulder', 'Right shoulder', 'Front yoke', 'Body', 'Sleeves', 'Neck edge', 'Finishing'))
SIZES = ['XXS', 'XS', 'S', 'M', 'L', 'XL', '2XL', '3XL', '4XL', '5XL']
p = project('olga-sweater', 'Olga Sweater', '#8C2F39', SIZES, 5, intro, pattern, steps,
            [{'role': 'Color 1 (dark)', 'name': 'Peer Gynt', 'hex': '#8C2F39', 'yards': 0}, {'role': 'Color 2 (light)', 'name': 'Peer Gynt', 'hex': '#E8DCC8', 'yards': 0}],
            'Olga Sweater by Mette Wendelboe Okkels, PetiteKnit (purchased pattern)', 'https://www.petiteknit.com/products/olga-sweater',
            yarn='Peer Gynt by Sandnes Garn, two colors', weight='DK', needles='4 mm [US6] circulars 40/60/80/100 cm, 3.5 mm [US4] circulars 40/80/100 cm, 3.5 and 4 mm DPNs',
            gauge='20 sts x 30 rows = 10 cm in stockinette on 4 mm', source='PetiteKnit, Olga Sweater (English PDF)',
            notes='Written-only pattern (stripes over 4 rows). Short rows and stripe changes are counted with the Rows counter.')
write(p, 'olga.stitchy.json')
for s in steps: print('  ', s['title'], '|', s['text'][:70].replace('\n', ' / '))

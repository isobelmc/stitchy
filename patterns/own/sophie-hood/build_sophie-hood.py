#!/usr/bin/env python3
"""Sophie Hood (PetiteKnit): garter hooded scarf with i-cord edges, 3 sizes, stock M."""
import sys; sys.path.insert(0, '..')
from pk_written import *

H = ['PATTERN', 'About increases and decreases', 'About changing yarn', 'Scarf', 'Finishing', 'Abbreviations']
t = clean('sophie-hood_text.txt', H)
secs = sections(t, H)
intro = '\n\n'.join(b if not h else f'{h}\n{b}' for h, b in secs if h in ('', 'PATTERN', 'About increases and decreases', 'About changing yarn', 'Abbreviations'))
intro = intro.split('Mette Wendelboe Okkels')[0].strip()
steps = []
for h, b in secs:
    if h in ('Scarf', 'Finishing'): steps += substeps(h, b, maxlen=700)
# give the scarf steps descriptive titles from their first sentence
for s in steps:
    if s['title'].startswith('Scarf'):
        first = s['text'].split('\n')[0]
        for key, name in [('Cast on', 'Scarf: cast on and i-cord edge'), ('Now work increases from the WS', 'Scarf: increases to full width'), ('Now the right side of the hood', 'Hood: right side, i-cord on hold'),
                          ('Now work decreases on every 4th', 'Hood: decreases every 4th row'), ('Now work decreases every 2nd', 'Hood: decreases every 2nd row'), ('Now work decreases on every row', 'Hood: decreases every row (to the point)'),
                          ('Continue working flat', 'Hood: left side, increases every row'), ('Now work increases every 2nd', 'Hood: increases every 2nd row'), ('Now work increases on every 4th', 'Hood: increases every 4th row'),
                          ('Now work flat, back and forth without', 'Hood: straight rows'), ('On the next row the resting', 'Hood: i-cord sts back on the needle'), ('Now work decreases from the WS', 'Scarf: decreases to the tip'), ('Work the last 6 rows', 'Scarf: last 6 rows and bind off')]:
            if first.startswith(key): s['title'] = name
pattern = '\n\n'.join(f'{h}\n{b}' for h, b in secs if h in ('Scarf', 'Finishing'))
p = project('sophie-hood', 'Sophie Hood', '#7A6C5D', ['S', 'M', 'L'], 1, intro, pattern, steps,
            [{'role': 'MC', 'name': '', 'hex': '#7A6C5D', 'yards': 0}],
            'Sophie Hood by Mette Wendelboe Okkels, PetiteKnit (purchased pattern)', 'https://www.petiteknit.com/products/sophie-hood',
            yarn='150 (200) 250 g Eco Cashmere Vintage by Gepard, or Alpakka Ull, Cashmere Charis, Snefnug or Isager Soft', weight='DK / light worsted held as given',
            needles='5 mm [US8] / 60 cm circular', gauge='17 sts x 30 rows = 10 cm in garter stitch on 5 mm', source='PetiteKnit, Sophie Hood (English PDF)',
            notes='Written-only. Every shaping block is its own step with its rows as checkboxes; count repeats with the Rows counter.')
write(p, 'sophie-hood.stitchy.json')
for s in steps: print('  ', s['title'], '|', s['text'][:70].replace('\n', ' / '))

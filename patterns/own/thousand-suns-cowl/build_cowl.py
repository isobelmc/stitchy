#!/usr/bin/env python3
"""A Thousand and One Suns Cowl (zaneteknits) -> Stitchy. One size; 54-st colourwork chart repeated twice around 108 sts, 53 rounds."""
import sys, re, numpy as np
from PIL import Image
sys.path.insert(0, '..')
from common import *
a = np.array(Image.open('chart_img35.png').convert('L')).astype(int)
X = np.linspace(37, 2062, 55); Y = np.linspace(32, 1714, 54)          # lattice from the detected outer lines and the 54 x 53 numbering
cells = []
for r in range(53):
    row = []
    for c in range(54):
        x0, x1 = int(X[c]) + 5, int(X[c + 1]) - 5; y0, y1 = int(Y[r]) + 4, int(Y[r + 1]) - 4
        row.append([1 if a[y0:y1, x0:x1].mean() < 170 else 0, ''])
    cells.append(row)
cells = cells[::-1]                                                   # row 1 at the bottom
open('chart_ascii.txt', 'w').write('\n'.join(''.join('#' if c[0] else '.' for c in r) for r in cells[::-1]))
assert sum(c[0] for c in cells[26]) > 35, "row 27 should be the long horizontal bar"
PAL = [{'name': 'MC', 'hex': '#C9CCD1'}, {'name': 'CC', 'hex': '#5B7FA6'}]
full = [r + [list(x) for x in r] for r in cells]                     # pattern repeats twice around
ch = chart('Colourwork chart (rounds 1 to 53)', full, PAL, inRound=True, rsFirst=True, wsFlip=False, repeatEvery=54,
           note='54-st pattern worked twice around the 108 sts. Catch the floats whenever a colour runs more than 4 to 5 sts.')
raw = open('text.txt').read()
raw = re.sub(r'©2022 zaneteknits / All rights reserved\..*?\n', '\n', raw)
raw = re.sub(r'(?m)^0\d\n', '', raw)
for ph in ['Knit 4 rounds.', 'Join CC and begin colourwork.', 'Cut CC and continue with MC']: raw = raw.replace(ph, '\n' + ph)
open('text_clean.txt', 'w').write(raw)
heads = ['INSTRUCTIONS', 'Knit 4 rounds.', 'Join CC and begin colourwork.', 'Cut CC and continue with MC', 'FINISHING', 'KEEPING IN TOUCH']
t = clean_text('text_clean.txt', headings=heads + ['Rounds 1-53:', 'Note:', 'Important:', 'Step 1:', 'Step 2:', 'Setup:', 'Mantra', 'Abbreviations', 'Kitchener stitch', 'Provisional Cast-on', 'Trapping floats', 'TECHNIQUES', 'SCHEMATICS'])
start = t.index('INSTRUCTIONS'); endi = t.index('KEEPING IN TOUCH')
intro = t[t.index('One size'):start].strip()
pattern = t[start:endi].strip()
steps = steps_from_sections(pattern, heads[:-1], strip=False, chart_for={'Join CC and begin colourwork.': ch['id']})
titles = {'INSTRUCTIONS': 'Provisional cast on', 'Knit 4 rounds.': 'Plain rounds', 'Join CC and begin colourwork.': 'Colourwork, rounds 1 to 53', 'Cut CC and continue with MC': 'Lining in MC', 'FINISHING': 'Finishing: graft and block'}
for st in steps:
    for k, v in titles.items():
        if st['title'].rstrip('.').lower() == k.rstrip(':.').lower(): st['title'] = v
    st['text'] = re.sub(r'^(INSTRUCTIONS|FINISHING)\s*', '', st['text']).strip()
p = project('A Thousand and One Suns Cowl', '#5B7FA6', intro, pattern, steps, [ch],
            [{'role': 'MC', 'name': 'Spincycle Wilder, Light Gray', 'hex': PAL[0]['hex'], 'yards': 200}, {'role': 'CC', 'name': 'Spincycle Nocturne, Thin Ice', 'hex': PAL[1]['hex'], 'yards': 115}],
            id='thousand-suns-cowl', sizes='One size', sizeIdx=0, needles='3.5 mm (US 4) circular 60 cm', gauge='22 sts x 28 rounds = 10 cm in colourwork, blocked',
            source='A Thousand and One Suns Cowl (PDF)', credit='A Thousand and One Suns Cowl by Zanete (zaneteknits), 2022 (purchased pattern, personal use only)', link='https://go.zaneteknits.com/athousandandonesuns-download',
            notes='Double-height cowl knit in the round, folded and grafted. The 54-st chart is drawn twice across so a round is 108 sts.')
write(p, 'thousand-suns-cowl.stitchy.json')

#!/usr/bin/env python3
"""The Loon Sweater by cm knits -> Stitchy. Nine per-size colorwork charts become one chart with bySize."""
import sys, re, json
sys.path.insert(0, '..')
from common import *
import readloon

SIZES = ['XXS', 'XS', 'S', 'M', 'L', 'XL', 'XXL', 'XXXL', 'XXXXL']
FILES = ['xxs', 'xs', 's', 'm', 'l', 'xl', 'xxl', 'xxxl', 'xxxxl']
REPS = [2, 2, 3, 3, 4, 4, 5, 5, 6]
CO = [84, 94, 102, 112, 122, 132, 142, 154, 164]; END = [86, 98, 106, 116, 128, 138, 148, 158, 168]
PAGE = [9, 9, 10, 10, 11, 11, 12, 12, 13]
PAL = [{'name': 'MC', 'hex': '#E8E2D4'}, {'name': 'CC', 'hex': '#2B2B2B'}]

def read_size(i):
    cells, xs, ys, rep, ty = readloon.read(f'chart_{FILES[i]}.png')
    ncol = len(cells[0])
    # expected row widths: the top row's width, +2 after every row that carries increase letters (chart is symmetric)
    w = sum(c is not None for c in cells[0]); widths = []
    for r in cells:
        widths.append(w)
        if any(c and c[1] for c in r): w += 2
    out = []
    for r, row in enumerate(cells):
        off = (ncol - widths[r]) // 2
        cells_r = []
        for c in range(ncol):
            if c < off or c >= off + widths[r]: cells_r.append([0, 'ns']); continue
            cell = row[c] or [0, '']          # a cell inside the expected extent that the line check missed: plain MC
            cells_r.append([cell[0], cell[1]])
        # increase letters: leftmost = M1L, rightmost = M1R (RS rows read right to left: k2, M1R ... M1L, k2)
        lets = [c for c in range(ncol) if cells_r[c][1] in ('m1l', 'm1r')]
        for c in lets: cells_r[c][1] = 'm1l' if c == min(lets) else 'm1r'
        out.append(cells_r)
    # repeat box: the pair of thick vertical lines whose distance equals the box width the stitch count demands
    import numpy as np
    from PIL import Image
    a = np.array(Image.open(f'chart_{FILES[i]}.png').convert('L')).astype(int); dark = a < 120
    thick = []
    for k, x in enumerate(xs):
        x = int(round(x)); wdt = sum(1 for dx in range(-4, 5) if 0 <= x + dx < a.shape[1] and dark[:, x + dx].mean() > 0.5)
        if wdt >= 2: thick.append(k)
    top = widths[0]; need = (CO[i] - top) // (REPS[i] - 1)
    assert (CO[i] - top) % (REPS[i] - 1) == 0, (SIZES[i], top, CO[i])
    pairs = [(p, q) for p in thick for q in thick if q - p == need]
    assert len(pairs) >= 1, (SIZES[i], thick, need)
    b0, b1 = pairs[0]
    # strip the no-stitch margin so the top row has no ns cells, then expand the box REPS times total
    full = []
    for row in out:
        left = row[:b0]; box = row[b0:b1]; right = row[b1:]
        full.append(left + box * REPS[i] + right)
    # trim columns that are ns in every row
    keep = [c for c in range(len(full[0])) if any(r[c][1] != 'ns' for r in full)]
    full = [[r[c] for c in keep] for r in full]
    assert sum(1 for c in full[0] if c[1] != 'ns') == CO[i], (SIZES[i], sum(1 for c in full[0] if c[1] != 'ns'), CO[i])
    assert sum(1 for c in full[-1] if c[1] != 'ns') == END[i]
    inc_rows = [r + 1 for r, row in enumerate(out) if any(c[1] in ('m1l', 'm1r') for c in row)]
    markers = [{'row': r, 'label': 'increase row: k2, M1R, work to 2 sts before the end, M1L, k2'} for r in inc_rows]
    note = f'{SIZES[i]}: chart on p. {PAGE[i]}, repeat box worked {REPS[i]} times total (expanded here). {CO[i]} sts at the top, {END[i]} after the increases. Read from the top right, flat: odd rows RS, even rows WS (purl, colours as charted).'
    return full, markers, note

variants = {}
for i in range(9):
    rows, markers, note = read_size(i)
    variants[i] = size_variant(rows, markers=markers, note=note, topDown=True, rsFirst=True, wsFlip=True, inRound=False)
    print(SIZES[i], 'ok', len(rows[0]), 'cols', len(rows), 'rows', len(markers), 'increase rows')
stock = 5
rows_stock, mk, nt = read_size(stock)
ch = chart('Loon colour chart', rows_stock, PAL, topDown=True, rsFirst=True, wsFlip=True, markers=mk, note=nt,
           key=[{'term': 'R', 'sym': 'm1r', 'desc': 'M1R, make 1 right (knitwise) following the colour chart'}, {'term': 'L', 'sym': 'm1l', 'desc': 'M1L, make 1 left (knitwise) following the colour chart'}])
ch['bySize'] = variants

# ---- text ----
raw = open('text.txt').read()
raw = re.sub(r'This pattern is for personal, non-commercial use only\.[^=]*?directions in this pattern(?: without permission)?\.\s*\d*\s*', '\n', raw, flags=re.S)
open('text_clean.txt', 'w').write(raw)
heads = ['Back Yoke:', 'Now begin the loon mural', 'Left shoulder:', 'Right Shoulder:', 'Attach neck:', 'Now, work the front yoke', 'Body:', 'Begin ribbing using 4.5mm needle:', 'Neck:', 'Arms (repeat on each side):', 'Weave in ends and block!']
t = clean_text('text_clean.txt', headings=heads)
t = comma_sizes_to_groups(t, 9)
start = t.index('Back Yoke:'); endi = t.index('Loon Colour Chart')
intro = t[t.index('The Loon Sweater was'):start].strip()
pattern = t[start:endi].strip()
intro = intro.replace('Pattern:\nAbbreviations:', 'Abbreviations:')
steps = steps_from_sections(pattern, heads, all_matches=True)
# name the repeated headings
seen = {}
for st in steps:
    k = st['title']; seen[k] = seen.get(k, 0) + 1
    if k == 'Now begin the loon mural': st['title'] = ('Back loon mural' if seen[k] == 1 else 'Front loon mural'); st['chartId'] = ch['id']; st['chartIds'] = [ch['id']]; st['text'] = 'Work the Loon colour chart (the app shows your size with the repeat box already expanded). ' + st['text']
    if k == 'Begin ribbing using 4.5mm needle': st['title'] = 'Body ribbing' if seen[k] == 1 else 'Sleeve ribbing'
    if k == 'Now, work the front yoke': st['title'] = 'Front yoke'; st['text'] = 'Work the front yoke ' + st['text']
    if k == 'Weave in ends and block!': st['title'] = 'Finishing'; st['text'] = 'Weave in ends and block!'
    if k == 'Arms (repeat on each side)': st['title'] = 'Arms (repeat on each side)'
p = project('Loon Sweater', '#4A6B5A', intro, pattern, steps, [ch],
            [{'role': 'MC', 'name': 'Main colour', 'hex': PAL[0]['hex'], 'yards': 0}, {'role': 'CC', 'name': 'Contrast colour', 'hex': PAL[1]['hex'], 'yards': 0}],
            id='loon-sweater', sizes=', '.join(SIZES), sizeIdx=stock, needles='4.5 mm circular or DPN', gauge='20 sts x 26 rows = 10 cm washed and blocked',
            source='The Loon Sweater (PDF)', credit='The Loon Sweater by cm knits (purchased pattern, personal use only)', link='',
            notes='Drop-shoulder, top down. The loon mural is worked flat on the back and again on the front; the chart has a version per size.')
write(p, 'loon.stitchy.json')

#!/usr/bin/env python3
"""Dagmar Sweater (PetiteKnit): same chart family as the Dagmar Jacket (patterns/build_dagmar.py). Charts read with
pdfchart.py and the key images from page 7; all 10 sizes stored (bySize), stock size L."""
import json, base64, io, re, time, random, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '../..'); sys.path.insert(0, '..')
import pdfchart as P
from pk_written import clean, sections, substeps, project, write, uid

B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
SYM_CODE = {'': '.', 'p': 'p', 'k2tog': '/', 'ssk': '\\', 'cdd': '^', 'm1l': 'l', 'm1r': 'r', 'kfb': 'v', 'yo': 'o', 'sl': '-', 'bo': '_', 'ns': '#', 'dup': 'x', 'steek': ':', 'cut': '!',
            'ktbl': 'A', 'ptbl': 'B', 'mb': 'C', 'k3tog': 'D', 'sssk': 'E', 'p2tog': 'F', 'slf': 'G', 'c2b': 'H', 'c2f': 'I', 'c3b': 'J', 'c3f': 'K', 'c4b': 'L', 'c4f': 'M', 'c6b': 'N', 'c6f': 'O',
            'c8b': 'P', 'c8f': 'Q', 't4b': 'R', 't4f': 'S', 't3b': 'T', 't3f': 'U', 'm1': 'W', 'ssp': 'Y', 'cx': 'Z', 'm1rp': '1', 'm1lp': '2', 'co': '3', 'etc': '~'}
pack = lambda rows: [''.join('0' + SYM_CODE[c[1]] for c in r) for r in rows]
key = json.load(open('dagmar_sweater_key.json'))
SIZES = ['XXS', 'XS', 'S', 'M', 'L', 'XL', '2XL', '3XL', '4XL', '5XL']; STOCK = 4
SH_N = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13]            # shoulder edge 2 sts worked n times
MOSS = [20, 21, 22, 23, 24, 25, 25, 25, 25, 25]     # sleeve moss each side
LAST_MOSS_KNIT = [False, True, False, True, False, True, True, True, True, True]
PICK = [35, 37, 39, 41, 43, 45, 47, 49, 51, 55]; SLEEVE = [86, 88, 90, 92, 94, 96, 96, 96, 96, 96]; FRONT = [104, 108, 112, 116, 120, 124, 128, 132, 136, 144]


def read(name):
    a = P.load(name); cols, rows, cells, top, unk = P.classify(a, key)
    print(f'  {name}: {cols}x{rows}, {unk} unknown')
    return [[[0, '' if s == '?' else s] for s in row] for row in reversed(top)]


def expand_cols(cells, x0, x1, times): return [r[:x0] + r[x0:x1] * times + r[x1:] for r in cells]


def chart(name, cells, **kw):
    c = dict(id=uid(), name=name, cols=len(cells[0]), rows=len(cells), inRound=False, rsFirst=True, topDown=False, repeatEvery=0, repeatOffset=0, showPct=True, repeats=1, repeat=1, repeatFrom=1, rowRepeat=0,
             palette=[{'name': 'Hjelholt Triple', 'hex': '#D9C9A8'}], markers=[], note='', prog={'row': 1, 'st': 0}, packed=pack(cells), wsFlip=True)
    c.update(kw); return c


def variant(cells, **kw):
    v = dict(packed=pack(cells), cols=len(cells[0]), rows=len(cells), repeats=1, repeat=1, repeatFrom=1, repeatEvery=0, repeatOffset=0, rowRepeat=0, markers=[], note='', inRound=False, rsFirst=True, topDown=False, wsFlip=True)
    v.update(kw); return v


def with_sizes(c, variants):
    c['bySize'] = {str(i): v for i, v in enumerate(variants)}
    for k, val in variants[STOCK].items(): c[k] = val
    return c


def data_url(png):
    im = Image.open(png).convert('L'); h = 28; im = im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
    im = Image.fromarray(np.array(im)).convert('1'); buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


KEY = [('knit', '', 'p7_img4.png', 'knit on RS, purl on WS'), ('purl', 'p', 'p7_img5.png', 'purl on RS, knit on WS'), ('no stitch', 'ns', 'p7_img6.png', 'no stitch'),
       ('CO', 'co', 'p7_img7.png', 'cast on a backward loop stitch'),
       ('M1Rk', 'm1r', 'p7_img8.png', 'lift bar back to front, knit it (RS) / purl it (WS)'), ('M1Lk', 'm1l', 'p7_img9.png', 'lift bar front to back, knit tbl (RS) / purl tbl (WS)'),
       ('M1Rp', 'm1rp', 'p7_img10.png', 'lift bar back to front, purl it (RS) / knit it (WS)'), ('M1Lp', 'm1lp', 'p7_img11.png', 'lift bar front to back, purl tbl (RS) / knit tbl (WS)'),
       ('C2B', 'c2b', 'p7_img12.png', 'sl 1 to cn back, k1, k1 from cn'), ('C2F', 'c2f', 'p7_img13.png', 'sl 1 to cn front, k1, k1 from cn'),
       ('C3B', 't3b', 'p7_img0.png', 'sl 1 to cn back, k2, p1 from cn'), ('C3F', 't3f', 'p7_img1.png', 'sl 2 to cn front, p1, k2 from cn'),
       ('C4B', 'c4b', 'p7_img2.png', 'sl 2 to cn back, k2, k2 from cn'), ('C4F', 'c4f', 'p7_img3.png', 'sl 2 to cn front, k2, k2 from cn')]
keylist = [dict(term=t, sym=s, desc=d, img=data_url(i)) for t, s, i, d in KEY]

print('reading charts')
yoke = read('p8_img1.png'); shf = read('p9_img1.png'); rc = read('p10_img1.png'); lc = read('p10_img3.png'); honey = read('p10_img4.png')
# yoke: bold box cols 37..45 worked 3 times
yoke_x = expand_cols(yoke, 37, 45, 3)
# shoulders: rows 1-29 either side of the no-stitch block (cols 31..56); front = rows 30-51 with the center box (cols 40..48) worked twice
ns0, ns1 = 31, 57
def shoulder(side, n):
    part = [r[:ns0] for r in shf[:29]] if side == 'left' else [r[ns1:] for r in shf[:29]]
    w = len(part[0]); return expand_cols(part, 0, 2, n) if side == 'left' else expand_cols(part, w - 2, w, n)
def front(n):
    a = expand_cols(shf[29:], 40, 48, 2); a = expand_cols(a, 0, 2, n); w = len(a[0]); return expand_cols(a, w - 2, w, n)
for i in range(10):
    assert len(shoulder('left', SH_N[i])[0]) == PICK[i], (SIZES[i], len(shoulder('left', SH_N[i])[0]), PICK[i])
    assert len(front(SH_N[i])[0]) == FRONT[i], (SIZES[i], len(front(SH_N[i])[0]), FRONT[i])
def sleeve(cables, size):
    m = MOSS[size]; rows = []
    for r in range(56):
        m1 = [[0, '' if (i + r) % 2 == 0 else 'p'] for i in range(m)][::-1]   # first st worked (rightmost) is a knit
        start = 0 if LAST_MOSS_KNIT[size] else 1
        m2 = [[0, '' if (i + r + start) % 2 == 0 else 'p'] for i in range(m)][::-1]
        h = honey[r % 8][8:16]; cb = cables[r % 28]
        rows.append(m2 + [[0, 'p'], [0, 'p']] + h + cb + h + [[0, 'p'], [0, 'p']] + m1)
    assert len(rows[0]) == SLEEVE[size]
    return rows

charts = [
    chart('Back yoke (rows 1 to 50, box x3)', yoke_x, markers=[{'row': 35, 'label': 'chart shows 34 increase rows; keep increasing to your size'}], note='All sizes. After the charted rows keep increasing after the first 3 and before the last 3 sts until your increase count is reached.'),
    with_sizes(chart('Left shoulder (rows 1 to 29)', shoulder('left', SH_N[STOCK]), rsFirst=False), [variant(shoulder('left', SH_N[i]), rsFirst=False, note=f'Size {SIZES[i]}: edge 2 sts worked {SH_N[i]} times; first row is WS; pick up {PICK[i]} sts.') for i in range(10)]),
    with_sizes(chart('Right shoulder (rows 1 to 29)', shoulder('right', SH_N[STOCK]), rsFirst=False), [variant(shoulder('right', SH_N[i]), rsFirst=False, note=f'Size {SIZES[i]}: edge 2 sts worked {SH_N[i]} times; first row is WS; pick up {PICK[i]} sts.') for i in range(10)]),
    with_sizes(chart('Front yoke (rows 30 to 51)', front(SH_N[STOCK]), rsFirst=True, markers=[{'row': 1, 'label': 'row 30: cast on 24 at the neck'}]), [variant(front(SH_N[i]), rsFirst=True, markers=[{'row': 1, 'label': 'row 30: cast on 24 at the neck'}], note=f'Size {SIZES[i]}: {FRONT[i]} sts; chart row 1 = pattern row 30.') for i in range(10)]),
    chart('Right cables (26 sts)', rc, rowRepeat=14), chart('Left cables (26 sts)', lc, rowRepeat=14), chart('Honeycomb cable (8 st repeat)', honey, repeatEvery=8),
    with_sizes(chart('Right sleeve (56 round cycle)', sleeve(rc, STOCK), inRound=True, rowRepeat=28), [variant(sleeve(rc, i), inRound=True, rowRepeat=28, markers=[{'row': 29, 'label': 'second cable repeat'}], note=f'Size {SIZES[i]}: {SLEEVE[i]} sts, moss {MOSS[i]} each side; decreases not drawn, use the counter.') for i in range(10)]),
    with_sizes(chart('Left sleeve (56 round cycle)', sleeve(lc, STOCK), inRound=True, rowRepeat=28), [variant(sleeve(lc, i), inRound=True, rowRepeat=28, markers=[{'row': 29, 'label': 'second cable repeat'}], note=f'Size {SIZES[i]}: {SLEEVE[i]} sts, moss {MOSS[i]} each side; decreases not drawn, use the counter.') for i in range(10)]),
]
for c in charts: c['key'] = keylist
by = {c['name'].split(' (')[0]: c['id'] for c in charts}

H = ['PATTERN', 'About gauge', 'Size guide', 'About charts', 'About increases', 'Cables', 'Back yoke', 'Left shoulder', 'Right shoulder', 'Front yoke', 'Body', 'Sleeves', 'Neck edge', 'Finishing']
t = clean('dagmar-sweater_text.txt', H)
secs = sections(t, H)
intro = '\n\n'.join(b if not h else f'{h}\n{b}' for h, b in secs if h in ('', 'PATTERN', 'About gauge', 'Size guide', 'About charts', 'About increases', 'Cables'))
WORK = ('Back yoke', 'Left shoulder', 'Right shoulder', 'Front yoke', 'Body', 'Sleeves', 'Neck edge', 'Finishing')
steps = []
for h, b in secs:
    if h in WORK:
        b = b.split('knit on RS, purl on WS')[0].strip()
        steps += substeps(h, b)
pattern = '\n\n'.join(f'{h}\n{b.split("knit on RS, purl on WS")[0].strip()}' for h, b in secs if h in WORK)
counters = [dict(id=uid(), name='Back yoke increase rows', count=0, target=0, linkTo=''), dict(id=uid(), name='Sleeve decrease rounds', count=0, target=0, linkTo=''), dict(id=uid(), name='Rounds since last decrease', count=0, target=7, linkTo='')]
counters[2]['linkTo'] = counters[1]['id']
LINK = [('Back yoke', 'following the chart on page 8', ['Back yoke'], 0), ('Back yoke', 'Now follow the charts on page 10', ['Right cables', 'Left cables', 'Honeycomb cable'], None),
        ('Left shoulder', '', ['Left shoulder'], None), ('Right shoulder', '', ['Right shoulder'], None), ('Front yoke', '', ['Front yoke', 'Right cables', 'Left cables', 'Honeycomb cable'], None),
        ('Body', '', ['Right cables', 'Left cables', 'Honeycomb cable'], None), ('Sleeves', 'Pick up and knit 86', ['Right sleeve', 'Right cables', 'Honeycomb cable'], None), ('Sleeves', 'Join in the round and work as follows', ['Right sleeve', 'Right cables', 'Honeycomb cable'], None),
        ('Sleeves', 'Continue as established', ['Right sleeve'], 2), ('Sleeves', 'Work the second sleeve', ['Left sleeve', 'Left cables', 'Honeycomb cable'], 2)]
for st in steps:
    for h, start, names, ci in LINK:
        if st['title'].startswith(h) and start in st['text']:
            st['chartIds'] = [by[n] for n in names]; st['chartId'] = st['chartIds'][0]
            if ci is not None: st['counterId'] = counters[ci]['id']
p = project('dagmar-sweater', 'Dagmar Sweater', '#B8893A', SIZES, STOCK, intro, pattern, steps, [{'role': 'MC', 'name': 'Hjelholt Triple', 'hex': '#D9C9A8', 'yards': 0}],
            'Dagmar Sweater by Mette Wendelboe Okkels, PetiteKnit (purchased pattern)', 'https://www.petiteknit.com/products/dagmar-sweater', charts=charts,
            yarn='Hjelholt Triple, 700 (700) 800 (800) 900 (900) 900 (900-1000) 1000 (1000) g', weight='Aran', needles='4.5 mm [US7] circulars 40/60/80/100 cm, 3.5 mm [US4] circulars 40/80/100 cm, 3.5 mm DPNs',
            gauge='18 sts x 24 rows = 10 cm in texture pattern on 4.5 mm (honeycomb 23 x 24)', source='PetiteKnit, Dagmar Sweater (English PDF)',
            notes='Charts read from the PDF images (same drawings as the Dagmar Jacket). Shoulders and sleeves carry all 10 sizes. The back yoke chart shows the first 34 increase rows for every size; larger sizes keep increasing as established and count them with the counter.')
p['counters'] = counters + p['counters']
write(p, 'dagmar-sweater.stitchy.json')
for s in steps: print('  ', s['title'][:50], '|', [c['name'].split(' (')[0] for c in charts if c['id'] in s['chartIds']])

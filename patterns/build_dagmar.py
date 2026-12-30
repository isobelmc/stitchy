#!/usr/bin/env python3
"""Build the Dagmar Jacket (PetiteKnit) Stitchy project from the PDF charts read by pdfchart.py.
Steps are written for all sizes using the pattern's "a (b) c (d)" groups so the app can filter to one size.
"""
import json, base64, io, re, time, random
import numpy as np
from PIL import Image
import pdfchart as P

B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
SYM_CODE = {'': '.', 'p': 'p', 'k2tog': '/', 'ssk': '\\', 'cdd': '^', 'm1l': 'l', 'm1r': 'r', 'kfb': 'v', 'yo': 'o', 'sl': '-', 'bo': '_', 'ns': '#', 'dup': 'x', 'steek': ':', 'cut': '!',
            'ktbl': 'A', 'ptbl': 'B', 'mb': 'C', 'k3tog': 'D', 'sssk': 'E', 'p2tog': 'F', 'slf': 'G', 'c2b': 'H', 'c2f': 'I', 'c3b': 'J', 'c3f': 'K', 'c4b': 'L', 'c4f': 'M', 'c6b': 'N', 'c6f': 'O',
            'c8b': 'P', 'c8f': 'Q', 't4b': 'R', 't4f': 'S', 't3b': 'T', 't3f': 'U', 'm1': 'W', 'ssp': 'Y', 'cx': 'Z', 'm1rp': '1', 'm1lp': '2', 'co': '3'}
uid = lambda: ''.join(random.choice(B36) for _ in range(7)) + format(int(time.time()), 'x')[-4:]
pack = lambda rows: [''.join('0' + SYM_CODE[c[1]] for c in r) for r in rows]

key = json.load(open('dagmar_key.json'))

def read(name):
    a = P.load(name); cols, rows, cells, top, unk = P.classify(a, key)
    cells = [[[0, '' if s == '?' else s] for s in row] for row in reversed(top)]
    print(f'  {name}: {cols}x{rows}, {unk} unknown')
    return cells

def expand_cols(cells, x0, x1, times):
    """repeat the column block [x0,x1) so it appears `times` times in total"""
    return [r[:x0] + r[x0:x1] * times + r[x1:] for r in cells]

def chart(name, cells, **kw):
    c = dict(id=uid(), name=name, cols=len(cells[0]), rows=len(cells), inRound=False, rsFirst=True, topDown=False, repeatEvery=0, showPct=True,
             palette=[{'name': 'Hjelholt Triple', 'hex': '#F3EEE6'}], markers=[], prog={'row': 1, 'st': 0}, packed=pack(cells), wsFlip=True)
    c.update(kw); return c

def data_url(png):
    im = Image.open(png).convert('L'); buf = io.BytesIO(); im.save(buf, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

# The pattern's own key, with the knitter's shorthand for how each cable is worked
KEY = [
    ('C2B', 'c2b', 'p9_img8.png', '1 to cn back, k1, k1 from cn'),
    ('C2F', 'c2f', 'p9_img9.png', '1 to cn front, k1, k1 from cn'),
    ('C3B', 't3b', 'p9_img10.png', '1B, k2, p1'),
    ('C3F', 't3f', 'p9_img11.png', '2F, p1, k2'),
    ('C4B', 'c4b', 'p9_img12.png', '2 to cn back, k2, k2 from cn'),
    ('C4F', 'c4f', 'p9_img13.png', '2 to cn front, k2, k2 from cn'),
    ('M1Rk', 'm1r', 'p9_img4.png', 'lift bar back to front, knit it (RS) / purl it (WS)'),
    ('M1Lk', 'm1l', 'p9_img5.png', 'lift bar front to back, knit tbl (RS) / purl tbl (WS)'),
    ('M1Rp', 'm1rp', 'p9_img6.png', 'lift bar back to front, purl it (RS) / knit it (WS)'),
    ('M1Lp', 'm1lp', 'p9_img7.png', 'lift bar front to back, purl tbl (RS) / knit tbl (WS)'),
    ('CO1', 'co', 'p9_img3.png', 'cast on 1 with a backward loop'),
]
keylist = [dict(term=t, sym=s, desc=d, img=data_url(i)) for t, s, i, d in KEY]

print('reading charts')
honey = read('p13_img4.png'); rc = read('p13_img1.png'); lc = read('p13_img2.png')
rs = read('p11_img0.png'); ls = read('p12_img0.png'); yoke = read('p10_img1.png')

SIZE = 3  # M, 4th size
# size-dependent repeat counts, in pattern order XXS..5XL
shoulder_times = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13][SIZE]
moss = [20, 21, 22, 23, 24, 25, 25, 25, 25, 25][SIZE]
last_moss_starts_knit = [False, True, False, True, False, True, True, True, True, True][SIZE]

# back yoke: bold repeat box worked 3 times in total
a = P.load('p10_img1.png'); xs, ys, px, py = P.grid(a); f = py / px
a2 = np.array(Image.fromarray(a).resize((int(round(a.shape[1] * f)), a.shape[0]))); xs, ys, px, py = P.grid(a2)
bold = [x for x in range(a2.shape[1]) if (a2[:, x] < 110).sum() > a2.shape[0] * 0.4]
inner = sorted(set(int(round((b - xs[0]) / px)) for b in bold if 5 < (b - xs[0]) / px < len(xs) - 6))
bx0, bx1 = inner[0], inner[-1]; print('  yoke repeat box columns', bx0, bx1)
yoke_x = expand_cols(yoke, bx0, bx1, 3)
# shoulders: the bracketed 2 edge stitches (moss) are worked `times` in total: right shoulder at the right edge, left shoulder at the left edge
rs_x = expand_cols(rs, len(rs[0]) - 2, len(rs[0]), shoulder_times)
ls_x = expand_cols(ls, 0, 2, shoulder_times)

# sleeve: moss | p2 | honeycomb 8 | cables 26 | honeycomb 8 | p2 | moss, in the round, 56 rounds (cables 28 x honeycomb 8 = lcm 56)
def sleeve(cables, name):
    rows = []
    for r in range(56):
        m1 = [[0, '' if (i + r) % 2 == 0 else 'p'] for i in range(moss)]
        start = 0 if last_moss_starts_knit else 1
        m2 = [[0, '' if (i + r + start) % 2 == 0 else 'p'] for i in range(moss)]
        h = honey[r % 8][8:16]; cb = cables[r % 28]  # the honeycomb image shows two 8-st repeats; use one
        rows.append(m1 + [[0, 'p'], [0, 'p']] + h + cb + h + [[0, 'p'], [0, 'p']] + m2)
    c = chart(name, rows, inRound=True, rowRepeat=28)
    c['markers'] = [{'row': 29, 'label': 'second cable repeat'}]
    return c

charts = [
    chart('Back yoke (rows 1-50, repeat box x3)', yoke_x, rsFirst=True, repeatEvery=0, markers=[{'row': 35, 'label': 'increases done (XXS); keep increasing to your count'}]),
    chart('Right shoulder / front', rs_x, rsFirst=False, markers=[{'row': 24, 'label': 'cast on 8 at the neck'}, {'row': 25, 'label': 'now the right front'}], prog={'row': 16, 'st': 0}),
    chart('Left shoulder / front', ls_x, rsFirst=False, markers=[{'row': 24, 'label': 'cast on 8 at the neck'}, {'row': 25, 'label': 'now the left front'}]),
    chart('Right cables (26 sts)', rc, rsFirst=True, rowRepeat=14),
    chart('Left cables (26 sts)', lc, rsFirst=True, rowRepeat=14),
    chart('Honeycomb cable (8 st repeat)', honey, rsFirst=True, repeatEvery=8),
    sleeve(rc, 'Right sleeve (one 56 round cycle)'),
    sleeve(lc, 'Left sleeve (one 56 round cycle)'),
]
for c in charts: c['key'] = keylist
by = {c['name'].split(' (')[0]: c['id'] for c in charts}
counters = [dict(id=uid(), name='Back yoke increase rows', count=0, target=0, linkTo=''),
            dict(id=uid(), name='Sleeve decrease rounds (of 12)', count=0, target=0, linkTo=''),
            dict(id=uid(), name='Rounds since last decrease', count=0, target=7, linkTo='')]
counters[2]['linkTo'] = counters[1]['id']

S = lambda title, text, chart='', counter='', done=False: dict(id=uid(), title=title, text=text, chartId=by.get(chart, ''), counterId=counter, done=done)
# the pattern's instructions stay on this Mac: *.private.json is gitignored
TEXT = json.load(open('dagmar_steps.private.json', encoding='utf8'))
steps = [
    S('Gauge swatch', TEXT['gauge-swatch'], 'Honeycomb cable', done=True),
    S('Back yoke: cast on', TEXT['back-yoke-cast-on'], done=True),
    S('Back yoke: increases', TEXT['back-yoke-increases'], 'Back yoke', counters[0]['id'], done=True),
    S('Back yoke: straight', TEXT['back-yoke-straight'], 'Right cables', done=True),
    S('Right shoulder', TEXT['right-shoulder'], 'Right shoulder / front'),
    S('Right front', TEXT['right-front'], 'Right shoulder / front'),
    S('Left shoulder', TEXT['left-shoulder'], 'Left shoulder / front'),
    S('Left front', TEXT['left-front'], 'Left shoulder / front'),
    S('Join for the body', TEXT['join-for-the-body']),
    S('Body', TEXT['body'], 'Right cables'),
    S('Body rib and bind off', TEXT['body-rib-and-bind-off']),
    S('Right sleeve', TEXT['right-sleeve'], 'Right sleeve'),
    S('Right sleeve decreases', TEXT['right-sleeve-decreases'], 'Right sleeve', counters[2]['id']),
    S('Right sleeve cuff', TEXT['right-sleeve-cuff']),
    S('Left sleeve', TEXT['left-sleeve'], 'Left sleeve', counters[2]['id']),
    S('Right front placket (buttonholes)', TEXT['right-front-placket-buttonholes']),
    S('Left front placket', TEXT['left-front-placket']),
    S('Neck edge', TEXT['neck-edge']),
    S('Finishing', TEXT['finishing']),
]

pattern = open('dagmar_text_1-8.txt').read()
pattern = re.sub(r'=+ PAGE \d+\n', '\n', pattern)
pattern = re.sub(r'\n \n', '\n\n', pattern)
pattern = re.sub(r'(?<![.:\n])\n(?!\n)', ' ', pattern)  # join wrapped lines inside paragraphs
pattern = re.sub(r'[ \t]+', ' ', pattern).strip()

intro_end = pattern.find('Back yoke The back yoke is worked')
if intro_end < 0: intro_end = pattern.find('Back yoke')
intro, pattern = (pattern[:intro_end].strip(), pattern[intro_end:].strip()) if intro_end > 0 else ('', pattern)
# steps that use several charts at once
for st in steps:
    if st['title'] in ('Body', 'Back yoke: straight'):
        st['chartIds'] = [by['Right cables'], by['Left cables'], by['Honeycomb cable']]
    elif st['title'] in ('Right sleeve', 'Right sleeve decreases'):
        st['chartIds'] = [by['Right sleeve'], by['Right cables'], by['Honeycomb cable']]
    elif st['title'] == 'Left sleeve':
        st['chartIds'] = [by['Left sleeve'], by['Left cables'], by['Honeycomb cable']]
    elif st['chartId']:
        st['chartIds'] = [st['chartId']]
    if st.get('chartIds'): st['chartId'] = st['chartIds'][0]
project = dict(id='dagmar-jacket', intro=intro, name='Dagmar Jacket', color='#2F5BE6', status='knitting', sizes='XXS, XS, S, M, L, XL, 2XL, 3XL, 4XL, 5XL', sizeIdx=SIZE, showAllSizes=False,
               yarn='Hjelholt Triple, 800 g (size M), 6 toggles 30 mm', needles='4.5 mm [US7], 4 mm [US6], 3.5 mm [US4] circulars; 4 mm DPNs', gauge='18 sts x 24 rows = 10 cm texture; 23 x 24 honeycomb',
               source='PetiteKnit, Dagmar Jacket (English PDF)', notes='Charts read from the PDF images with pdfchart.py. Back yoke repeat box expanded x3; shoulder edge sts expanded for size M (6 times). Sleeve charts composed for size M without the decreases: count those with the counter.',
               pattern=pattern, created='2026-12-14', steps=steps, charts=charts, counters=counters)
json.dump({'projects': [project]}, open('dagmar.stitchy.json', 'w'), separators=(',', ':'))
import os; print('wrote dagmar.stitchy.json', round(os.path.getsize('dagmar.stitchy.json') / 1024), 'KB;', len(charts), 'charts', len(steps), 'steps')

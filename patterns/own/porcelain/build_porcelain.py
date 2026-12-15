#!/usr/bin/env python3
"""Porcelain sweater (leKnit, Lene Holme Samsøe): top-down colorwork sweater, sizes (XXS/XS) XS/S (M) L (XL/2XL) 3XL.
Page 6 holds two charts (body, sleeve) drawn as a wide strip with per-size start/end outlines; the knitter repeats the
motif across. Here each band is read from the page render (annots off), then rebuilt per size at the exact stitch count
from the text, centered on the drawn chart, by tiling the motif at its period. Writes porcelain.stitchy.json."""
import json, re, sys, time, random, os
sys.path.insert(0, '..'); sys.path.insert(0, '../..')
import numpy as np
from PIL import Image
import pdfchart as P
from common import clean_text, project, uid, B36

SIZES = ['XXS/XS', 'XS/S', 'M', 'L', 'XL/2XL', '3XL']
STOCK = 1
MC, CC = '#F2EAE0', '#6E8FB5'

def read_x(name):
    a = np.array(Image.open(name + '_crop.png')); xs, ys, px, py = P.grid(a); rows = []
    for r in range(len(ys) - 1):
        row = []
        for c in range(len(xs) - 1):
            x0, x1 = int(xs[c]) + 3, int(xs[c + 1]) - 3; y0, y1 = int(ys[r]) + 3, int(ys[r + 1]) - 3
            row.append(1 if (a[y0:y1, x0:x1] < 110).mean() > 0.12 else 0)
        rows.append(row)
    print(f'  {name}: {len(rows[0])}x{len(rows)}'); return rows   # top first

def period(rows):
    """smallest horizontal period of the band (checked over the middle of the strip, away from the size outlines)"""
    w = len(rows[0]); lo, hi = w // 4, 3 * w // 4
    for p in range(2, 40):
        if all(r[c] == r[c + p] for r in rows for c in range(lo, hi - p)): return p
    return None

def window(rows, width, center=None):
    """`width` stitches centered on the drawn chart, continuing the motif at its period beyond the drawn edges"""
    w = len(rows[0]); p = period(rows); c0 = (w // 2 if center is None else center) - width // 2; out = []
    for r in rows:
        line = []
        for j in range(width):
            s = c0 + j
            while s < 0: s += p
            while s >= w: s -= p
            line.append([r[s], ''])
        out.append(line)
    return out

pack = lambda cells: [''.join(B36[c[0]] + '.' for c in r) for r in cells]
FIELDS = ['packed', 'cols', 'rows', 'repeats', 'repeat', 'repeatFrom', 'repeatEvery', 'repeatOffset', 'rowRepeat', 'markers', 'note', 'inRound', 'rsFirst', 'topDown', 'wsFlip']
def chart(name, band, widths, note, in_round=True, markers=None):
    c = dict(id=uid(), name=name, inRound=in_round, rsFirst=True, topDown=False, repeatEvery=0, repeatOffset=0, showPct=False, repeats=1, repeat=1, repeatFrom=1, rowRepeat=0, wsFlip=not in_round,
             palette=[{'name': 'MC', 'hex': MC}, {'name': 'CC', 'hex': CC}], markers=markers or [], prog={'row': 1, 'st': 0}, note=note, bySize={})
    for i, w in enumerate(widths):
        cells = window(band, w); v = dict(packed=pack(cells), cols=w, rows=len(cells), repeats=1, repeat=1, repeatFrom=1, repeatEvery=period(band), repeatOffset=0, rowRepeat=0,
                                          markers=markers or [], note=f'{note} Size {SIZES[i]}: {w} sts.', inRound=in_round, rsFirst=True, topDown=False, wsFlip=not in_round)
        c['bySize'][str(i)] = v
    for k in FIELDS: c[k] = c['bySize'][str(STOCK)][k]
    c['cells'] = None; del c['cells']
    return c

print('reading charts')
body = read_x('body'); sleeve = read_x('sleeve')
assert len(body) == 23 and len(sleeve) == 21
bodyA = body[19:23]; bodyB = body[4:19]; bodyC = body[0:4]
slB = sleeve[5:21]; slC = sleeve[0:3]
for n, b in [('body A', bodyA), ('body B', bodyB), ('body C', bodyC), ('sleeve B', slB), ('sleeve C', slC)]: print(f'  {n}: {len(b)} rows, period {period(b)}')

# stitch counts from the text (edge stitches excluded for the flat yoke chart)
A_W = [x - 2 for x in [101, 111, 121, 131, 141, 151]]
B_W = [196, 224, 238, 266, 280, 294]
C_W = [200, 220, 240, 260, 280, 300]
SB_W = [80, 84, 84, 88, 90, 94]
SC_W = [74, 78, 78, 82, 82, 86]
charts = [
    chart('Chart A, yoke (back and front, flat)', bodyA, A_W, 'Worked flat over the yoke stitches between the two edge stitches; knit the edge sts with both colors. The drawn chart shows the motif centered on the piece.', in_round=False),
    chart('Chart B, body (leaf motif, in the round)', bodyB, B_W, 'First alter the stitch count evenly so the 14-st motif fits (see the step), and change back on the last round.'),
    chart('Chart C, body (in the round)', bodyC, C_W, 'Lower body band.'),
    chart('Chart B, sleeve (lower pattern)', slB, SB_W, 'The first stitch of the round is at the right edge. Decrease 1 st each side of it on the two rounds the pattern tells you to (counter below).'),
    chart('Chart C, sleeve (top pattern)', slC, SC_W, 'Decrease 1 st each side of the first stitch on the first 2 rounds.'),
]
cid = {c['name'].split(' (')[0]: c['id'] for c in charts}

heads = ['Top of the back section', 'Top of front section', 'Left shoulder with shoulder seam:', 'Left shoulder with short rows:', 'Continuation of left shoulder', 'Right shoulder with shoulder seam:', 'Right shoulder with short rows:', 'Continuation of the right shoulder', 'Front section', 'Body', 'Sleeves', 'Neck band']
t = clean_text('porcelain_text.txt', drop=['© leKnit.com'], headings=heads)
t = re.sub(r'(?m)^\d\n', '', t)
cut = t.find('Top of the back section'); intro, pat = t[:cut].strip(), t[cut:].strip()
pat = pat[:pat.find('© Lene Holme')].strip()
def sec(h, nxt=None):
    i = pat.find(h); j = pat.find(nxt, i + 1) if nxt else len(pat)
    return pat[i + len(h):j].strip()
def step(title, text, *cn): ids = [cid[n] for n in cn]; return dict(id=uid(), title=title, text=text, chartId=ids[0] if ids else '', chartIds=ids, counterId='', done=False)
back = sec('Top of the back section', 'Top of front section')
b1, b2 = back.split('Work colorwork chart A.', 1)
steps = [
    step('Back: shoulders', b1.strip()),
    step('Back: chart A', 'Work colorwork chart A.' + b2.strip(), 'Chart A, yoke'),
    step('Front: left shoulder (choose seam or short rows)', sec('Top of front section', 'Continuation of left shoulder').strip()),
    step('Front: left shoulder continued', sec('Continuation of left shoulder', 'Right shoulder with shoulder seam:')),
    step('Front: right shoulder (choose seam or short rows)', sec('Right shoulder with shoulder seam:', 'Continuation of the right shoulder')),
    step('Front: right shoulder continued, join', sec('Continuation of the right shoulder', 'Front section')),
    step('Front: chart A and join', sec('Front section', 'Body'), 'Chart A, yoke'),
    step('Body: chart B', sec('Body', 'Work colorwork chart C.'), 'Chart B, body'),
    step('Body: chart C and rib', 'Work colorwork chart C. ' + sec('Work colorwork chart C.', 'Sleeves'), 'Chart C, body'),
    step('Sleeve 1: pick up and chart B', sec('Sleeves', 'Work colorwork chart C (= top pattern in sleeve chart).'), 'Chart B, sleeve'),
    step('Sleeve 1: chart C and cuff', 'Work colorwork chart C (= top pattern in sleeve chart). ' + sec('Work colorwork chart C (= top pattern in sleeve chart).', 'Neck band'), 'Chart C, sleeve'),
    step('Sleeve 2', 'Work the second sleeve the same way.', 'Chart B, sleeve', 'Chart C, sleeve'),
    step('Neck band', sec('Neck band')),
]
p = project('Porcelain sweater', '#6E8FB5', intro, pat, steps, charts,
            [{'role': 'MC', 'name': 'Tynn Peer Gynt 2641 + Tynn Silk Mohair 2511', 'hex': MC, 'yards': 0}, {'role': 'CC', 'name': 'Tynn Peer Gynt 6046 + Tynn Silk Mohair 6046', 'hex': CC, 'yards': 0}],
            sizes=', '.join(SIZES), source='leKnit, Porcelain sweater', credit='Porcelain sweater by Lene Holme Samsøe, leKnit (purchased pattern)', link='https://leknit.com',
            needles='3 mm and 4 mm (US3, US6) circulars 40 and 80/100 cm, DPNs', gauge='21 sts x 26 rows = 10 cm stockinette on 4 mm; 21 sts x 25 rows colorwork',
            notes='Charts rebuilt per size at the stitch count in the text, motif centered as drawn. The decreases beside the first stitch of the sleeve rounds are not drawn; use the counter.')
p['sizeIdx'] = STOCK
p['counters'].append(dict(id=uid(), name='Sleeve decreases', count=0, target=0, linkTo=''))
for s in p['steps']:
    if s['title'].startswith('Sleeve'): s['counterId'] = p['counters'][1]['id']
json.dump({'projects': [p]}, open('porcelain.stitchy.json', 'w'), separators=(',', ':'))
print('wrote porcelain.stitchy.json', round(os.path.getsize('porcelain.stitchy.json') / 1024), 'KB;', len(charts), 'charts', len(steps), 'steps')

#!/usr/bin/env python3
"""Ester (Skappel Oslo / Sister Act, design Dorthe Skappel): drop-shoulder-free raglan colorwork sweater, sizes S M L.
Charts are vector dot grids rendered at 200 dpi (p7_200.png, p8_200.png); this reads the grid with pdfchart.grid and
classifies each cell as main or contrast color by the dark blob in its center. Writes ester.stitchy.json."""
import json, re, sys, time, random, os
sys.path.insert(0, '..'); sys.path.insert(0, '../..')
import numpy as np
from PIL import Image
import pdfchart as P
from common import clean_text, project, uid, B36

SIZES = ['S', 'M', 'L']
STOCK = 1   # M
MC, CC = '#F3EBDD', '#E88AA6'   # placeholder colors until the knitter picks her yarns

def crop(pg, box, name):
    im = Image.open(f'p{pg}_200.png').convert('L'); s = im.width / 990
    x0, y0, x1, y1 = [int(v * s) for v in box]
    c = im.crop((x0 - 8, y0 - 8, x1 + 8, y1 + 8)); c.save(name); return np.array(c)

def read_dots(pg, box, name):
    a = crop(pg, box, name); xs, ys, px, py = P.grid(a)
    rows = []
    for r in range(len(ys) - 1):
        row = []
        for c in range(len(xs) - 1):
            x0, x1 = int(xs[c]), int(xs[c + 1]); y0, y1 = int(ys[r]), int(ys[r + 1])
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; hw, hh = (x1 - x0) // 4, (y1 - y0) // 4
            dark = (a[cy - hh:cy + hh, cx - hw:cx + hw] < 120).mean()
            row.append([1 if dark > 0.25 else 0, ''])
        rows.append(row)
    print(f'  {name}: {len(rows[0])}x{len(rows)}')
    return rows   # top row first

pack = lambda rows: [''.join(B36[c[0]] + '.' for c in r) for r in rows]

def chart(name, cells, note='', **kw):
    c = dict(id=uid(), name=name, cols=len(cells[0]), rows=len(cells), inRound=True, rsFirst=True, topDown=False, repeatEvery=len(cells[0]), repeatOffset=0,
             showPct=False, palette=[{'name': 'MC', 'hex': MC}, {'name': 'CC', 'hex': CC}], markers=[], prog={'row': 1, 'st': 0}, packed=pack(cells), note=note, repeats=1, repeat=1, repeatFrom=1, rowRepeat=0, wsFlip=False)
    c.update(kw); return c

def by_size(c, offsets, note_fn=None):
    """same grid for every size, the start column (repeat offset) differs; every size-dependent field written for every size"""
    c['bySize'] = {}
    for i, off in enumerate(offsets):
        v = {k: c[k] for k in ['packed', 'cols', 'rows', 'repeats', 'repeat', 'repeatFrom', 'repeatEvery', 'rowRepeat', 'markers', 'inRound', 'rsFirst', 'topDown', 'wsFlip']}
        v['repeatOffset'] = off; v['note'] = note_fn(SIZES[i], off) if note_fn else c['note']
        c['bySize'][str(i)] = v
    c['repeatOffset'] = offsets[STOCK]; c['note'] = c['bySize'][str(STOCK)]['note']
    return c

# chart column numbers run 1 at the right edge; "start at st N" = repeat offset N-1 from the right, which the app counts from the right in the round
def start_note(what, col): return lambda sz, off: f'{what}: start the round at chart stitch {col[sz]} (size {sz}), then repeat the {what.split()[0]} across.'

print('reading charts')
A = read_dots(7, (325, 745, 598, 997), 'chartA.png')
B = read_dots(7, (293, 388, 448, 636), 'chartB.png')
D = read_dots(7, (530, 388, 687, 636), 'chartD.png')
C = read_dots(8, (120, 192, 790, 735), 'chartC.png')
assert (len(A[0]), len(A)) == (8, 10) and (len(B[0]), len(B)) == (6, 12) and (len(D[0]), len(D)) == (6, 12) and (len(C[0]), len(C)) == (48, 48)
print('pattern A rows (top first):'); [print('   ', ''.join('#' if c[0] else '.' for c in r)) for r in A]

# start columns from the arrows under the charts (stitch numbers, counted from the right)
A_BODY = {'S': 1, 'M': 7, 'L': 3}; A_SLEEVE = {'S': 3, 'M': 2, 'L': 7}
C_BODY = {'S': 25, 'M': 15, 'L': 11}; C_SLEEVE = {'S': 45, 'M': 44, 'L': 41}
def offs(d): return [d[s] - 1 for s in SIZES]
charts = [
    by_size(chart('Pattern A, body (8 sts x 10 rounds)', A), offs(A_BODY), start_note('Pattern A on the body', A_BODY)),
    by_size(chart('Pattern C, body (48 sts x 48 rounds)', C, markers=[{'row': 12, 'label': 'change color (CC1 to CC2)'}, {'row': 36, 'label': 'change color'}]), offs(C_BODY), start_note('Pattern C on the body', C_BODY)),
    chart('Pattern B (6 sts, first 6 body sts)', B, note='Worked over the 6 stitches right after the colored marker stitch, once per round.'),
    chart('Pattern D (6 sts, last 6 body sts)', D, note='Worked over the last 6 stitches before the colored marker stitch, once per round.'),
    by_size(chart('Pattern A, sleeve (8 sts x 10 rounds)', A), offs(A_SLEEVE), start_note('Pattern A on the sleeve', A_SLEEVE)),
    by_size(chart('Pattern C, sleeve (48 sts x 48 rounds)', C, markers=[{'row': 12, 'label': 'change color'}, {'row': 36, 'label': 'change color'}]), offs(C_SLEEVE), start_note('Pattern C on the sleeve', C_SLEEVE)),
    by_size(chart('Pattern C, yoke (48 sts x 48 rounds)', C, markers=[{'row': 12, 'label': 'change color'}, {'row': 36, 'label': 'change color'}]), offs(C_BODY), start_note('Pattern C on the yoke', C_BODY)),
]
for c in charts: c['bySize'] = c.get('bySize') or {str(i): {k: c[k] for k in ['packed', 'cols', 'rows', 'repeats', 'repeat', 'repeatFrom', 'repeatEvery', 'repeatOffset', 'rowRepeat', 'markers', 'note', 'inRound', 'rsFirst', 'topDown', 'wsFlip']} for i in range(3)}
cid = {c['name'].split(' (')[0]: c['id'] for c in charts}

# text: "214S 254M 270L" becomes "214 (254, 270)" so the app can filter sizes
t = clean_text('ester_text.txt', headings=['BODY (= front and back):', 'SLEEVES', 'YOKE', 'RAGLAN SHAPING', 'NECK SHAPING', 'NECKBAND'])
t = t.replace('52S 54M Lstitches', '52S 54M 60L stitches')   # the PDF drops the L count; 61 after the increase round gives 60
t = re.sub(r'(\d+)\s*S\s+(\d+)\s*M\s+(\d+)\s*L\b', r'\1 (\2, \3)', t)
t = re.sub(r'\bUS 8 / 6 mm\b', 'US 10 / 6 mm', t)
cut = t.find('BODY (= front and back):'); intro, pat = t[:cut].strip(), t[cut:].strip()
intro = intro[:intro.find('Read this before starting')] + '\n\n' + intro[intro.find('Read this before starting'):]
pat = pat[:pat.find('Trenger du hjelp')].strip() if 'Trenger du hjelp' in pat else pat

def step(title, text, *chart_names):
    ids = [cid[n] for n in chart_names]
    return dict(id=uid(), title=title, text=text, chartId=ids[0] if ids else '', chartIds=ids, counterId='', done=False)
def section(h):
    m = re.search(r'(?m)^' + re.escape(h) + r'\s*', pat); e = len(pat)
    for h2 in ['BODY (= front and back):', 'SLEEVES', 'YOKE', 'RAGLAN SHAPING', 'NECK SHAPING', 'NECKBAND']:
        m2 = re.search(r'(?m)^' + re.escape(h2), pat)
        if m2 and m2.start() > m.end() - 1 and m2.start() < e: e = m2.start()
    return pat[m.end():e].strip()
body = section('BODY (= front and back):'); sl = section('SLEEVES')
body_rib, body_rest = body.split('Continue knitting with longer', 1); body_rest = 'Continue knitting with longer' + body_rest
body_A, body_BCD = body_rest.split('On the next row, knit Pattern B', 1); body_BCD = 'On the next row, knit Pattern B' + body_BCD
body_BCD, body_arm = body_BCD.split('Begin shaping armholes', 1); body_arm = 'Begin shaping armholes' + body_arm
sl_rib, sl_rest = sl.split('Knit 1 round, and, at the same time', 1); sl_rest = 'Knit 1 round, and, at the same time' + sl_rest
sl_inc, sl_pat = sl_rest.split('Knit Patterns A and C', 1); sl_pat = 'Knit Patterns A and C' + sl_pat
sl_pat, sl_arm = sl_pat.split('Now shape underarm', 1); sl_arm = 'Now shape underarm' + sl_arm
steps = [
    step('Body: cast on and rib', body_rib.strip()),
    step('Body: Pattern A', body_A.strip(), 'Pattern A, body'),
    step('Body: Patterns B, C and D to the armholes', body_BCD.strip(), 'Pattern C, body', 'Pattern B', 'Pattern D'),
    step('Body: armholes', body_arm.strip()),
    step('Sleeve 1: cuff', sl_rib.strip()),
    step('Sleeve 1: increase round', sl_inc.strip()),
    step('Sleeve 1: Patterns A and C with increases', sl_pat.strip(), 'Pattern A, sleeve', 'Pattern C, sleeve'),
    step('Sleeve 1: underarm', sl_arm.strip()),
    step('Sleeve 2', 'Make the second sleeve the same way (cuff, increase round, Patterns A and C with 5 increases, underarm).', 'Pattern A, sleeve', 'Pattern C, sleeve'),
    step('Yoke: join', section('YOKE')),
    step('Raglan shaping', section('RAGLAN SHAPING'), 'Pattern C, yoke'),
    step('Neck shaping', section('NECK SHAPING'), 'Pattern C, yoke'),
    step('Neckband and finishing', section('NECKBAND')),
]
p = project('Ester', '#E88AA6', intro, pat, steps, charts,
            [{'role': 'MC', 'name': 'Spinnvill, main color', 'hex': MC, 'yards': 0}, {'role': 'CC', 'name': 'Spinnvill, contrast color', 'hex': CC, 'yards': 0}],
            sizes='S, M, L', source='Skappel Oslo, Ester (Daydream collection 2023)', credit='Ester by Dorthe Skappel, Skappel Oslo / Sister Act AS (purchased pattern)', link='https://skappeloslo.com',
            needles='US 8 / 5 mm and US 10 / 6 mm, 40 and 80 cm circulars plus dpns', gauge='19 sts in pattern = 10 cm',
            notes='Size counts in this pattern are written "214S 254M 270L"; converted to "214 (254, 270)" so the app filters them. Sleeve cast-on for L is missing in the PDF, set to 60.')
p['sizeIdx'] = STOCK
p['counters'].append(dict(id=uid(), name='Raglan decrease rounds', count=0, target=20, linkTo=''))
p['counters'].append(dict(id=uid(), name='Sleeve increases', count=0, target=5, linkTo=''))
for s in p['steps']:
    if s['title'].startswith('Raglan'): s['counterId'] = p['counters'][1]['id']
    if 'increases' in s['title']: s['counterId'] = p['counters'][2]['id']
json.dump({'projects': [p]}, open('ester.stitchy.json', 'w'), separators=(',', ':'))
print('wrote ester.stitchy.json', round(os.path.getsize('ester.stitchy.json') / 1024), 'KB;', len(charts), 'charts', len(steps), 'steps')

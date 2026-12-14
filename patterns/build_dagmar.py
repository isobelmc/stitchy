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
steps = [
    S('Gauge swatch', '18 sts x 24 rows = 10 cm [4 in] in texture pattern on 4.5 mm [US7]. Honeycomb cable gauge is 23 sts x 24 rows. Swatch with the page 13 charts.', 'Honeycomb cable', done=True),
    S('Back yoke: cast on', 'CO 36 (36) 36 (36) 36 (36) 36 (36) 36 (36) sts on 4.5 mm [US7] / 60 cm. Purl 1 row. Next row is RS.', done=True),
    S('Back yoke: increases', 'Work back and forth following the back yoke chart. The chart shows the first 34 increase rows; after that keep increasing after the first 3 and before the last 3 sts on every row, pattern repeat across the center 92 sts, moss stitch at both sides, until 34 (36) 38 (40) 42 (44) 46 (48) 50 (54) increase rows are done. 104 (108) 112 (116) 120 (124) 128 (132) 136 (144) sts.', 'Back yoke', counters[0]['id'], done=True),
    S('Back yoke: straight', 'Edge 3 sts now in moss stitch. Continue in pattern (page 13 charts, no more increases) until the back yoke measures 31 (32) 33 (34) 35 (36) 36 (37) 37 (38) cm [12¼ (12½) 13 (13½) 13¾ (14¼) 14¼ (14½) 14½ (15) in] from the cast on. End on a WS row. ==Note which chart row you ended on==, the fronts must end on the same row. Break yarn, leave sts resting.', 'Right cables', done=True),
    S('Right shoulder', 'Pick up and knit 35 (37) 39 (41) 43 (45) 47 (49) 51 (55) sts along the right slanting edge of the back yoke, armhole to neck. First row is WS. Follow the right shoulder chart; the bracketed 2 sts at the right are worked 3 (4) 5 (6) 7 (8) 9 (10) 11 (13) times in total. On row 24 cast on 8 new sts at the neck with backward loops: 50 (52) 54 (56) 58 (60) 62 (64) 66 (70) sts.', 'Right shoulder / front'),
    S('Right front', 'Continue in pattern as established until the front measures 31 (32) 33 (34) 35 (36) 36 (37) 37 (38) cm [12¼ (12½) 13 (13½) 13¾ (14¼) 14¼ (14½) 14½ (15) in] from the pick up row. End on the same chart row as the back. Break yarn, leave sts resting.', 'Right shoulder / front'),
    S('Left shoulder', 'Pick up and knit 35 (37) 39 (41) 43 (45) 47 (49) 51 (55) sts along the left slanting edge, neck to armhole. First row is WS. Follow the left shoulder chart; the bracketed 2 sts at the left are worked 3 (4) 5 (6) 7 (8) 9 (10) 11 (13) times in total. On row 24 cast on 8 new sts at the neck: 50 (52) 54 (56) 58 (60) 62 (64) 66 (70) sts.', 'Left shoulder / front'),
    S('Left front', 'Continue as established until the front measures 31 (32) 33 (34) 35 (36) 36 (37) 37 (38) cm [12¼ (12½) 13 (13½) 13¾ (14¼) 14¼ (14½) 14½ (15) in]. End on the same chart row as the right front and the back. Do not break the yarn.', 'Left shoulder / front'),
    S('Join for the body', 'Row 1 (RS): work the left front, cast on 1 (1) 1 (1) 1 (3) 5 (7) 7 (7) sts for the underarm, work the back, cast on 1 (1) 1 (1) 1 (3) 5 (7) 7 (7) sts, work the right front. 206 (214) 222 (230) 238 (250) 262 (274) 282 (298) sts on 4.5 mm / 80 or 100 cm.'),
    S('Body', 'Work back and forth in pattern until the jacket measures 43 (45) 47 (49) 50 (51) 54 (57) 59 (61) cm [17 (17¾) 18½ (19¼) 19¾ (20) 21¼ (22½) 23¼ (24) in] mid back, or desired length. ==End with row 14 or 26 of the cable chart== (half or full repeat), on a WS row. On the last WS row work 2 sts together once on the back: 205 (213) 221 (229) 237 (249) 261 (273) 281 (297) sts.', 'Right cables'),
    S('Body rib and bind off', 'Change to 4 mm [US6]. Row 1 (RS): p1, *k1, p1* to end. Row 2 (WS): k1, *p1, k1* to end. Repeat until the rib measures 7 cm [2¾ in]. Then 2 rows double knitting: Row 1 (RS) *sl1 pw wyif, k1* to last st, sl1 wyif. Row 2 (WS) *k1, sl1 pw wyif* to last st, k1. Italian bind off.'),
    S('Right sleeve', 'Pick up and knit 86 (88) 90 (92) 94 (96) 96 (96) 96 (96) sts around the armhole on 4.5 mm, starting at the center underarm (about 2 sts per 3 rows on the sides, 1 st per backward loop). Join in the round: moss 20 (21) 22 (23) 24 (25) 25 (25) 25 (25) sts starting with a knit, p2, honeycomb 8, right cables 26, honeycomb 8, p2, moss the last 20 (21) 22 (23) 24 (25) 25 (25) 25 (25) sts starting with a purl (knit) purl (knit) purl (knit) knit (knit) knit (knit).', 'Right sleeve'),
    S('Right sleeve decreases', 'Continue until the sleeve measures 38 cm [15 in] from the underarm, AT THE SAME TIME decrease on every 7th round, 11 (12) 12 (12) 12 (12) 12 (12) 12 (12) times: p2tog, pattern to last 2 sts, p2tog. 64 (64) 66 (68) 70 (72) 72 (72) 72 (72) sts. End with a half or full cable repeat.', 'Right sleeve', counters[2]['id']),
    S('Right sleeve cuff', 'Change to 4 mm DPNs. 7 cm [2¾ in] of 1x1 rib (k1, p1), staggered against the moss stitch. Then 2 rounds double knitting: Rnd 1 *k1, sl1 pw wyif*. Rnd 2 *sl1 pw wyib, p1*. Italian bind off.'),
    S('Left sleeve', 'As the right sleeve with the left cables chart. Pick up 86 (88) 90 (92) 94 (96) 96 (96) 96 (96) sts, decrease every 7th round 11 (12) 12 (12) 12 (12) 12 (12) 12 (12) times, cuff 7 cm [2¾ in] rib, Italian bind off.', 'Left sleeve', counters[2]['id']),
    S('Right front placket (buttonholes)', 'On 3.5 mm [US4] pick up 1 st per row along the right front edge: 112, 122, 132, 142, 152 or 162 sts (or 10 more or less). First row is WS. Sts between buttonholes = (picked up sts - 12) / 5.\nRow 1 (WS): *k1, p1* to end, CO 1 backward loop at the end.\nRow 2 (RS): k1, *k1, p1* to end.\nRow 3 (WS): *k1, p1* to last st, p1.\nRow 4 (RS): k2, p1, *sl1 kw, k1, psso, yo, rib the calculated sts* 5 times.\nRows 5 and 7: as row 3. Row 6: as row 2.\nRow 8 (RS): *sl1 pw wyif, k1* to last st, sl1 wyif. Row 9 (WS): *k1, sl1 pw wyif* to last st, k1. Italian bind off.'),
    S('Left front placket', 'Pick up the same number of sts along the left front edge.\nRow 1 (WS): CO 1 backward loop and purl it, *p1, k1* to end.\nRow 2 (RS): *p1, k1* to last st, k1.\nRows 3, 5, 7 (WS): p1, *p1, k1* to end. Rows 4, 6: as row 2.\nRow 8 (RS): *sl1 pw wyif, k1* to last st, sl1 wyif. Row 9 (WS): *k1, sl1 pw wyif* to last st, k1. Italian bind off.'),
    S('Neck edge', 'On 3.5 mm pick up about 109 (109) 109 (109) 111 (111) 113 (113) 115 (115) sts (an odd number) along the neck and the placket tops.\nRow 1 (WS): CO 1 and purl it, *p1, k1* to last st, p1, CO 1.\nRow 2 (RS): k1, *k1, p1* to last 2 sts, k2.\nRow 3 (WS): p1, *p1, k1* to last 2 sts, p2.\nRow 4 (RS): k2, p1, sl1 kw, k1, psso, yo, rib to end.\nRows 5, 7: as row 3. Row 6: as row 2.\nRow 8 (RS): *sl1 pw wyif, k1* to last st, sl1 wyif. Row 9 (WS): *k1, sl1 pw wyif* to last st, k1. Italian bind off.'),
    S('Finishing', 'Weave in ends. Sew 6 toggles (30 mm) on the left placket opposite the buttonholes; the top one on the neck rib.'),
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

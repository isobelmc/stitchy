#!/usr/bin/env python3
"""Sirena Sweater (Cookie the Knitter): drop-shoulder cable sweater, sizes XS (S) M (L) XL (2XL) 3XL (4XL).
Charts are raster images, A and B split into two overlapping halves (2 shared columns). Read with sirena_read.py
(lattice refit + the pattern's own key), assembled here with the per-size moss-stitch margins and row ends.
Writes sirena.stitchy.json."""
import json, re, sys, time, random, os, base64, io
sys.path.insert(0, '..')
from PIL import Image
from common import clean_text, project, uid, B36
from sirena_read import read

SIZES = ['XS', 'S', 'M', 'L', 'XL', '2XL', '3XL', '4XL']
STOCK = 2   # M
YARN = '#9DB4A0'
SYM_CODE = {'': '.', 'p': 'p', 'k2tog': '/', 'ssk': '\\', 'cdd': '^', 'm1l': 'l', 'm1r': 'r', 'kfb': 'v', 'yo': 'o', 'sl': '-', 'bo': '_', 'ns': '#', 'dup': 'x', 'steek': ':', 'cut': '!',
            'ktbl': 'A', 'ptbl': 'B', 'mb': 'C', 'k3tog': 'D', 'sssk': 'E', 'p2tog': 'F', 'slf': 'G', 'c2b': 'H', 'c2f': 'I', 'c3b': 'J', 'c3f': 'K', 'c4b': 'L', 'c4f': 'M', 'c6b': 'N', 'c6f': 'O',
            'c8b': 'P', 'c8f': 'Q', 't4b': 'R', 't4f': 'S', 't3b': 'T', 't3f': 'U', 'm1': 'W', 'ssp': 'Y', 'cx': 'Z', 'm1rp': '1', 'm1lp': '2', 'co': '3', 'etc': '~'}
# the pattern's symbols -> Stitchy symbols (the key keeps the pattern's own glyph image and name)
MAP = {'12RC': 'c3b', '12LC': 'c3f', '21RC': 'c3b', '21LC': 'c3f', '21RpC': 't3b', '21LpC': 't3f', '212LC': 'c4f', '22LC': 'c4f', '22RC': 'c4b', '33RC': 'c6b', '33LC': 'c6f', '44RC': 'c8b', '44LC': 'c8f',
       'M1L': 'm1l', 'M1pL': 'm1lp', 'M1R': 'm1r', 'M1pR': 'm1rp', 'CO': 'co', 'DS': 'sl', 'p': 'p', '': '', 'cx': 'cx', 'ns': 'ns', '?': ''}
def data_url(png):
    im = Image.open(png).convert('L'); im = im.resize((max(1, im.width * 36 // im.height), 36)); buf = io.BytesIO(); im.save(buf, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
KEY = [('DS', 'DS', 'double stitch (German short row); counts as 1 st'), ('M1L', 'M1L', 'M1L increase'), ('M1pL', 'M1pL', 'M1pL increase (purl)'), ('M1R', 'M1R', 'M1R increase'), ('M1pR', 'M1pR', 'M1pR increase (purl)'), ('CO', 'CO', 'backwards loop cast on'),
       ('1/2 RC', '12RC', 'sl 2 to cn, hold at back, k1, k2 from cn (2/1 RC on WS)'), ('1/2 LC', '12LC', 'sl 1 to cn, hold at front, k2, k1 from cn (2/1 LC on WS)'), ('2/1 RC', '21RC', 'sl 1 to cn, hold at back, k2, k1 from cn'), ('2/1 LC', '21LC', 'sl 2 to cn, hold at front, k1, k2 from cn'),
       ('2/1 RpC', '21RpC', 'sl 1 to cn, hold at back, k2, p1 from cn'), ('2/1 LpC', '21LpC', 'sl 2 to cn, hold at front, p1, k2 from cn'), ('2/1/2 LC', '212LC', 'sl 3 to cn, hold at front, k2, k1 (the left-most st from cn), k2 from cn'),
       ('2/2 LC', '22LC', 'sl 2 to cn, hold at front, k2, k2 from cn (same on WS)'), ('2/2 RC', '22RC', 'sl 2 to cn, hold at back, k2, k2 from cn (same on WS)'), ('3/3 RC', '33RC', 'sl 3 to cn, hold at back, k3, k3 from cn'), ('3/3 LC', '33LC', 'sl 3 to cn, hold at front, k3, k3 from cn'),
       ('4/4 RC', '44RC', 'sl 4 to cn, hold at back, k4, k4 from cn'), ('4/4 LC', '44LC', 'sl 4 to cn, hold at front, k4, k4 from cn')]
keylist = [dict(term=t, sym=MAP[s], desc=d, img=data_url(f'key_{s}.png')) for t, s, d in KEY]

def grid(f):
    cols, rows, top, unk, _ = read(f); print(f'  {f}: {cols}x{rows}, {unk} unknown'); return top
def join(L, R, overlap=2):
    """left and right halves share `overlap` columns; rows aligned at the bottom, the taller half's extra top rows get no-stitch cells on the other side"""
    h = max(len(L), len(R)); out = []
    for i in range(h):
        l = L[len(L) - h + i] if len(L) - h + i >= 0 else ['ns'] * len(L[0])
        r = R[len(R) - h + i] if len(R) - h + i >= 0 else ['ns'] * len(R[0])
        out.append(l[:len(l) - overlap] + r)
    return out
def cells(top): return [[[0, MAP.get(s, '')] for s in row] for row in reversed(top)]   # row 1 first
pack = lambda cs: [''.join(B36[c[0]] + SYM_CODE[c[1]] for c in r) for r in cs]
def expand(cs, x0, x1, times): return [r[:x0] + r[x0:x1] * times + r[x1:] for r in cs]
def moss(width, rows, phase=0): return [[[0, 'p' if (c + r + phase) % 2 else ''] for c in range(width)] for r in range(rows)]
FIELDS = ['packed', 'cols', 'rows', 'repeats', 'repeat', 'repeatFrom', 'repeatEvery', 'repeatOffset', 'rowRepeat', 'markers', 'note', 'inRound', 'rsFirst', 'topDown', 'wsFlip']
def chart(name, per_size, note='', in_round=False, **kw):
    """per_size: list (one per size) of dicts with cells and any size-dependent fields"""
    c = dict(id=uid(), name=name, inRound=in_round, rsFirst=True, topDown=False, repeatEvery=0, repeatOffset=0, showPct=False, repeats=1, repeat=1, repeatFrom=1, rowRepeat=0, wsFlip=True,
             palette=[{'name': 'Merinocot + Alpaca', 'hex': YARN}], markers=[], prog={'row': 1, 'st': 0}, note=note, key=keylist, bySize={})
    c.update(kw)
    for i, v in enumerate(per_size):
        cs = v.pop('cells'); e = dict(packed=pack(cs), cols=len(cs[0]), rows=len(cs), repeats=c['repeats'], repeat=1, repeatFrom=c['repeatFrom'], repeatEvery=0, repeatOffset=0, rowRepeat=0, markers=list(c['markers']), note=note, inRound=in_round, rsFirst=True, topDown=False, wsFlip=c['wsFlip'])
        e.update(v); c['bySize'][str(i)] = e
    for k in FIELDS: c[k] = c['bySize'][str(STOCK)][k]
    return c

print('reading charts')
A = join(grid('p8_img1'), grid('p8_img0'))
B = join(grid('p9_img1'), grid('p9_img0'))
B = [[('p' if (i + c) % 2 else '') for c in range(2)] + r for i, r in enumerate(B)]   # the left moss box (2 cols) sits outside the grey lattice in the left half
CL = {'small': grid('p10_img1'), 'large': grid('p11_img1')}; CR = {'small': grid('p10_img0'), 'large': grid('p11_img0')}
DL = grid('p12_img1'); DR = grid('p12_img0')
print('  A', len(A[0]), 'x', len(A), ' B', len(B[0]), 'x', len(B), ' C', len(CL['small'][0]), 'x', len(CL['small']), ' D', len(DL[0]), 'x', len(DL))

# ---- chart A: back yoke with short rows. Label cells outside the triangle become no-stitch; each row's live cells run between its DS cells.
def triangle(top):
    out = []; mid = 53 - 2   # the join column (bold "work until here" line) in the combined grid
    for row in top:
        ds = [i for i, s in enumerate(row) if s == 'DS']
        lo = min([i for i in ds if i < mid], default=0); hi = max([i for i in ds if i >= mid], default=len(row) - 1)
        out.append(['ns' if (i < lo or i > hi) else s for i, s in enumerate(row)])
    return out
A = triangle(A)
A_END = [25, 27, 27, 29, 29, 31, 33, 37]; MOSS = [2, 4, 4, 6, 8, 10, 14, 18]
def chartA(size):
    end = A_END[size]; top = A[len(A) - end:]            # keep rows 1..end
    cs = cells(top)
    last = cs[-1]; mid = 53 - 2 + 0
    cs[-1] = [[0, 'ns'] if i < mid else c for i, c in enumerate(last)]   # the last row stops at the bold line
    w = len(cs[0]); cs = expand(cs, w - 2, w, MOSS[size] // 2); cs = expand(cs, 0, 2, MOSS[size] // 2)
    return dict(cells=cs, note=f'Size {SIZES[size]}: work rows 1 to {end}; the last row stops at the center line. {MOSS[size]} moss sts each side plus 2 edge sts (not charted).')
chart_A = chart('Chart A, back yoke (short rows)', [chartA(i) for i in range(8)], note='Rows 1 to 24/26 are German short rows; DS = double stitch. Edge stitches are not charted.', wsFlip=True)

# ---- chart B: 36-row cable panel; yokes flat with moss margins, body in the round (front + back).
B_YOKE = MOSS; B_BODY = [4, 6, 10, 12, 14, 20, 24, 28]
B_START_BACK = [9, 11, 11, 13, 13, 15, 17, 21]; B_END = [42, 42, 42, 46, 46, 46, 48, 52]
B_START_FRONT = [16, 16, 16, 16, 16, 18, 18, 18]; B_START_BODY = [8, 8, 8, 12, 12, 12, 14, 18]
def panelB(): return cells(B)[:]   # rows 1..36 incl. the 2-col moss boxes at both ends
def chartB_flat(size, start, end, who):
    cs = panelB(); w = len(cs[0]); cs = expand(cs, w - 2, w, B_YOKE[size] // 2); cs = expand(cs, 0, 2, B_YOKE[size] // 2)
    return dict(cells=cs, repeats=2, repeatFrom=1, note=f'Size {SIZES[size]}: {who} from row {start} to row {end} (rows above 36 continue from row 1 again). {B_YOKE[size]} moss sts each side plus 2 edge sts.')
def chartB_body(size):
    cs = panelB(); w = len(cs[0]); half = expand(expand(cs, w - 2, w, B_BODY[size] // 2), 0, 2, B_BODY[size] // 2)
    both = [r + r for r in half]
    return dict(cells=both, repeats=4, repeatFrom=1, note=f'Size {SIZES[size]}: front then back, {B_BODY[size]} moss sts each side of each cable panel; begin at row {B_START_BODY[size]} and continue round and round until the length is reached.')
chart_B_back = chart('Chart B, back yoke', [chartB_flat(i, B_START_BACK[i], B_END[i], 'back yoke') for i in range(8)], note='Cable panel over the yoke, worked flat.', repeats=2)
chart_B_front = chart('Chart B, front yoke', [chartB_flat(i, B_START_FRONT[i], B_END[i], 'front yoke') for i in range(8)], note='Cable panel over the front yoke, worked flat after joining the shoulders.', repeats=2)
chart_B_body = chart('Chart B, body (in the round)', [chartB_body(i) for i in range(8)], note='Front and back panels in one round.', in_round=True, repeats=4)

# ---- chart C: shoulders (left and right), small sizes XS to XL from page 10, large 2XL to 4XL from page 11.
C_END = [30, 30, 30, 30, 30, 32, 32, 32]; C_REP = [1, 2, 2, 3, 4, 4, 5, 6]
def chartC(size, side):
    top = (CL if side == 'left' else CR)['small' if size < 5 else 'large']; cs = cells(top)
    w = len(cs[0])
    if side == 'left': cs = expand(cs, 0, 2, C_REP[size])
    else: cs = expand(cs, w - 2, w, C_REP[size])
    return dict(cells=cs, note=f'Size {SIZES[size]}: work to row {C_END[size]}; the outer 2-st moss box repeats {C_REP[size]} times. The 5 cast-on cells at the neck are worked 3 times (15 sts) when the shoulders are joined.')
chart_CL = chart('Chart C, left shoulder', [chartC(i, 'left') for i in range(8)], note='Bottom row is the set-up (WS). Start at the arrow.')
chart_CR = chart('Chart C, right shoulder', [chartC(i, 'right') for i in range(8)], note='Bottom row is the set-up (WS). Start at the arrow.')

# ---- chart D: sleeves in the round: moss, panel, moss; rows: set-up, 1..16, then repeat rows 5..16
SL_W = [68, 68, 72, 74, 74, 78, 78, 80]
def chartD(size, top):
    cs = cells(top); w = len(cs[0]); side = (SL_W[size] - w) // 2
    full = [moss(side, 1, r)[0] + row + moss(SL_W[size] - w - side, 1, r)[0] for r, row in enumerate(cs)]
    return dict(cells=full, repeats=6, repeatFrom=6, note=f'Size {SIZES[size]}: {SL_W[size]} sts, {side} moss sts each side of the panel. Row 1 is the set-up row. Decrease every {[16, 16, 13, 11, 12, 9, 9, 9][size]}th row, {[5, 5, 6, 7, 6, 8, 8, 8][size]} times (counter).')
chart_DL = chart('Chart D, left sleeve', [chartD(i, DL) for i in range(8)], note='Rows 6 to 17 repeat.', in_round=True, repeats=6, repeatFrom=6)
chart_DR = chart('Chart D, right sleeve', [chartD(i, DR) for i in range(8)], note='Rows 6 to 17 repeat.', in_round=True, repeats=6, repeatFrom=6)
charts = [chart_A, chart_B_back, chart_CL, chart_CR, chart_B_front, chart_B_body, chart_DL, chart_DR]
cid = {c['name']: c['id'] for c in charts}

# ---- text
heads = ['Back yoke', 'Left shoulder', 'Right shoulder', 'Front yoke', 'Body', 'Sleeve', 'Neck band']
t = clean_text('sirena_text.txt', drop=['Copyright© 2024 by Cookie the Knitter. All rights reserved.'], headings=heads)
t = re.sub(r'(?m)^ of\n\d+\n12\n', '', t); t = re.sub(r'(?m)^\d+ of 12\n', '', t)
cut = t.find('Back yoke'); intro, pat = t[:cut].strip(), t[cut:cut + t[cut:].find('Swatch')].strip()
def sec(h, nxt=None):
    i = pat.find(h); j = pat.find(nxt, i + 1) if nxt else len(pat); return pat[i + len(h):j].strip()
def step(title, text, *cn): ids = [cid[n] for n in cn]; return dict(id=uid(), title=title, text=text, chartId=ids[0] if ids else '', chartIds=ids, counterId='', done=False)
back = sec('Back yoke', 'Left shoulder'); a, b = back.split('There are 2 edge stitches and', 1)
sleeve = sec('Sleeve', 'Neck band'); s1, s2 = sleeve.split('There are 58', 1)
steps = [
    step('Back yoke: cast on and chart A (short rows)', a.strip(), 'Chart A, back yoke (short rows)'),
    step('Back yoke: chart B', 'There are 2 edge stitches and' + b, 'Chart B, back yoke'),
    step('Left shoulder: chart C', sec('Left shoulder', 'Right shoulder'), 'Chart C, left shoulder'),
    step('Right shoulder: chart C', sec('Right shoulder', 'Front yoke'), 'Chart C, right shoulder'),
    step('Front yoke: join and chart B', sec('Front yoke', 'Body'), 'Chart B, front yoke'),
    step('Body: join and work in the round', sec('Body', 'Sleeve'), 'Chart B, body (in the round)'),
    step('Left sleeve: chart D with decreases', s1.strip(), 'Chart D, left sleeve'),
    step('Right sleeve: chart D with decreases', 'Work the right sleeve the same way with the right sleeve chart.', 'Chart D, right sleeve'),
    step('Sleeve cuffs', 'There are 58' + s2),
    step('Neck band', sec('Neck band')),
]
p = project('Sirena Sweater', '#9DB4A0', intro, pat, steps, charts,
            [{'role': 'MC', 'name': 'Merinocot (Lana Gatto) + Alpaca (Drops), held together', 'hex': YARN, 'yards': 0}],
            sizes=', '.join(SIZES), source='Cookie the Knitter, Sirena Sweater (2024)', credit='Sirena Sweater by Cookie the Knitter (purchased pattern)', link='https://cookietheknitter.com',
            needles='5.5 mm (US9) and 4.5 mm (US7) circulars and DPNs', gauge='16 sts x 24 rows = 10 cm in moss stitch on 5.5 mm, after blocking',
            notes='Charts read from the PDF images. Chart A and B halves were joined on their 2 shared columns. Check the first cable row of each chart against the PDF before relying on it.')
p['sizeIdx'] = STOCK
p['counters'].append(dict(id=uid(), name='Sleeve decreases', count=0, target=[5, 5, 6, 7, 6, 8, 8, 8][STOCK], linkTo=''))
for s in p['steps']:
    if 'sleeve' in s['title'].lower() and 'chart D' in s['title']: s['counterId'] = p['counters'][1]['id']
json.dump({'projects': [p]}, open('sirena.stitchy.json', 'w'), separators=(',', ':'))
print('wrote sirena.stitchy.json', round(os.path.getsize('sirena.stitchy.json') / 1024), 'KB;', len(charts), 'charts', len(steps), 'steps')
for c in charts: print('  ', c['name'], c['cols'], 'x', c['rows'])

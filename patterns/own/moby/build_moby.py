#!/usr/bin/env python3
"""Build the Moby Sweater Man (PetiteKnit) Stitchy project, all 9 sizes, from the PDF charts read by mobyread.py.
Two chart families in the PDF: sizes XS..L (24-st cables, C8) and XL..5XL (32-st cables, C10). Each app chart carries
bySize with every size's version; the top-level copy is the stock size (L)."""
import json, base64, io, re, time, random, os
import numpy as np
from PIL import Image
from mobyread import read, show, P

B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
SYM_CODE = {'': '.', 'p': 'p', 'k2tog': '/', 'ssk': '\\', 'cdd': '^', 'm1l': 'l', 'm1r': 'r', 'kfb': 'v', 'yo': 'o', 'sl': '-', 'bo': '_', 'ns': '#', 'dup': 'x', 'steek': ':', 'cut': '!',
            'ktbl': 'A', 'ptbl': 'B', 'mb': 'C', 'k3tog': 'D', 'sssk': 'E', 'p2tog': 'F', 'slf': 'G', 'c2b': 'H', 'c2f': 'I', 'c3b': 'J', 'c3f': 'K', 'c4b': 'L', 'c4f': 'M', 'c6b': 'N', 'c6f': 'O',
            'c8b': 'P', 'c8f': 'Q', 't4b': 'R', 't4f': 'S', 't3b': 'T', 't3f': 'U', 'm1': 'W', 'ssp': 'Y', 'cx': 'Z', 'm1rp': '1', 'm1lp': '2', 'co': '3', 'etc': '~'}
uid = lambda: ''.join(random.choice(B36) for _ in range(7)) + format(int(time.time()), 'x')[-4:]
pack = lambda rows: [''.join('0' + SYM_CODE[c[1]] for c in r) for r in rows]
MIR = {'c8b': 'c8f', 'c8f': 'c8b', 'c2b': 'c2f', 'c2f': 'c2b', 'm1r': 'm1l', 'm1l': 'm1r', 'c10b': 'c10f', 'c10f': 'c10b'}

SIZES = ['XS', 'S', 'M', 'L', 'XL', '2XL', '3XL', '4XL', '5XL']
STOCK = 3  # L
GROUP = [0, 0, 0, 0, 1, 1, 1, 1, 1]          # chart family per size
MOSS = [11, 13, 15, 19, 13, 17, 19, 23, 29]   # double moss sts each side of the yoke/body panels
SHOULDER_N = [5, 6, 7, 9, 6, 8, 9, 11, 14]     # edge 2 sts worked this many times in total
SLEEVE_MOSS = [26, 27, 30, 33, 32, 34, 34, 36, 36]
SLEEVE_PICK = [76, 78, 84, 90, 96, 100, 100, 104, 104]
CO = [102, 106, 110, 118, 122, 130, 134, 142, 154]
SHOULDER = [35, 37, 39, 43, 45, 49, 51, 55, 61]


def mirror_fix(top):
    """charts are left/right symmetric with cable directions flipped: fill unknown cells from their mirror"""
    W = len(top[0]); n = 0
    for r, row in enumerate(top):
        for c, s in enumerate(row):
            if s != '?': continue
            m = W - 1 - c; ms = row[m]
            if ms in ('', 'p', 'ktbl', 'sl', 'ns'): row[c] = ms; n += 1
            elif ms in MIR: row[c] = MIR[ms]; n += 1
            elif ms == 'cx':   # inside a mirrored cable: find its head to the right of m
                e = m
                while e < W and row[e] == 'cx': e += 1
                if e < W and row[e] in MIR:
                    span = e - m + 1
                    head = row[e]
                    # mirrored cable occupies W-1-e .. W-1-m
                    x0 = W - 1 - e
                    for j in range(span - 1): row[x0 + j] = 'cx'
                    row[x0 + span - 1] = MIR[head]; n += 1
    return n


def chart_cells(name):
    cells, top = read(name)
    n = mirror_fix(top)
    if n: print(f'    mirror-filled {n} cells')
    # the mock cable's "cross" lines are 2-st mock cables (right cross / left cross)
    if len(top[0]) == 33:   # family B cable charts carry a phantom last column (neighbor's border); the pattern says 32 sts
        top = [row[:32] for row in top]; print('    dropped phantom 33rd column')
    return [[[0, '' if s == '?' else s] for s in row] for row in reversed(top)]


def expand_cols(cells, x0, x1, times):
    return [r[:x0] + r[x0:x1] * times + r[x1:] for r in cells]


def widen_cables(cells):
    """family B charts draw C10 with the C8 head after 9 continuations already; nothing to do. kept for clarity"""
    return cells


def chart(name, cells, **kw):
    c = dict(id=uid(), name=name, cols=len(cells[0]), rows=len(cells), inRound=False, rsFirst=True, topDown=False, repeatEvery=0, repeatOffset=0, showPct=True,
             repeats=1, repeat=1, repeatFrom=1, rowRepeat=0, palette=[{'name': 'MC', 'hex': '#2E3A59'}], markers=[], note='', prog={'row': 1, 'st': 0}, packed=pack(cells), wsFlip=True)
    c.update(kw); return c


def variant(cells, **kw):
    v = dict(packed=pack(cells), cols=len(cells[0]), rows=len(cells), repeats=1, repeat=1, repeatFrom=1, repeatEvery=0, repeatOffset=0, rowRepeat=0, markers=[], note='', inRound=False, rsFirst=True, topDown=False, wsFlip=True)
    v.update(kw); return v


def with_sizes(c, variants):
    """variants: list of 9 variant dicts (one per size); the stock size's values are copied to the top level"""
    c['bySize'] = {str(i): v for i, v in enumerate(variants)}
    for k, val in variants[STOCK].items():
        if k == 'packed': c['cells_packed'] = val
        c[k] = val
    c['packed'] = variants[STOCK]['packed']; c.pop('cells_packed', None)
    return c


def data_url(png):
    im = Image.open(png).convert('L'); h = 28; im = im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
    im = Image.fromarray(np.array(im)).convert('1')   # fresh image: drops the PDF's embedded ICC profile (3.5 KB each)
    buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


KEY = [
    ('knit', '', None, 'knit on RS, purl on WS'),
    ('purl', 'p', 'p8_img1.png', 'purl on RS, knit on WS'),
    ('ktbl', 'ktbl', 'p8_img2.png', 'knit through the back loop on RS, purl tbl on WS'),
    ('TS', 'sl', 'p8_img3.png', 'turning stitch (German short row): the first st after a turn, worked as one st'),
    ('no stitch', 'ns', 'p8_img4.png', 'no stitch, skip'),
    ('M1R', 'm1r', 'p8_img5.png', 'lift the bar back to front, knit it'),
    ('M1L', 'm1l', 'p8_img6.png', 'lift the bar front to back, knit tbl'),
    ('Right cross', 'c2b', 'p8_img7.png', 'k2tog without dropping, knit the first st again, drop both'),
    ('Left cross', 'c2f', 'p8_img8.png', 'knit 2nd st tbl without dropping, k2tog tbl, drop both'),
    ('C8B (sizes XS to L)', 'c8b', 'p8_img9.png', 'sl 4 to cn, hold in BACK, k4, k4 from cn'),
    ('C8F (sizes XS to L)', 'c8f', 'p8_img10.png', 'sl 4 to cn, hold in FRONT, k4, k4 from cn'),
    ('C10B (sizes XL to 5XL)', 'c8b', 'p8_img11.png', 'sl 5 to cn, hold in BACK, k5, k5 from cn (drawn over 10 sts)'),
    ('C10F (sizes XL to 5XL)', 'c8f', 'p8_img12.png', 'sl 5 to cn, hold in FRONT, k5, k5 from cn (drawn over 10 sts)'),
]
keylist = [dict(term=t, sym=s, desc=d, **({'img': data_url(i)} if i else {})) for t, s, i, d in KEY]

print('reading charts')
fam = {}
for g, pages in enumerate([dict(yoke1='p9_img0.png', yoke2='p10_img0.png', sh='p13_img2.png', fy='p14_img1.png', rc='p17_img0.png', lc='p17_img3.png', rsl='p19_img1.png', lsl='p19_img4.png'),
                           dict(yoke1='p11_img0.png', yoke2='p12_img0.png', sh='p15_img1.png', fy='p16_img0.png', rc='p18_img0.png', lc='p18_img3.png', rsl='p19_img5.png', lsl='p19_img8.png')]):
    fam[g] = {k: chart_cells(v) for k, v in pages.items()}
mock = chart_cells('p17_img6.png')   # 16 cols, middle 8 worked 3 times -> 32
for g in fam:
    f = fam[g]
    # C10 cables in family B are read as c10b/c10f heads with 9 continuations; the app draws any cx run + head, use the C8 glyph
    for k, cells in f.items():
        for row in cells:
            for cell in row:
                if cell[1] == 'c10b': cell[1] = 'c8b'
                if cell[1] == 'c10f': cell[1] = 'c8f'


def moss_rows(n, nrows, offset=0):
    """double moss: rows 1-2 k1 p1, rows 3-4 p1 k1 (as the pattern defines it), n sts wide"""
    out = []
    for r in range(nrows):
        flip = ((r + offset) // 2) % 2
        out.append([[0, 'p' if ((i + flip) % 2) else ''] for i in range(n)])
    return out


def mock32():
    return expand_cols(mock, 4, 12, 3)


def cycle(cells, nrows):
    return [cells[r % len(cells)] for r in range(nrows)]


# ---- yoke charts (rows 1 to 61), per size family; center mock panel box x3
def yoke_cells(g):
    f = fam[g]; cells = f['yoke1'] + f['yoke2']
    W = len(cells[0]); mid = W // 2
    return expand_cols(cells, mid - 4, mid + 4, 3)


# ---- shoulders: left 27 cols (family A) / 35 (B), rows 1-31, edge 2 sts x n
def shoulder_cells(g, side, n):
    f = fam[g]; sh = f['sh'][:31]
    W = len(sh[0]); ns_cols = [i for i, cell in enumerate(sh[0]) if cell[1] == 'ns']
    x0, x1 = ns_cols[0], ns_cols[-1] + 1
    if side == 'left':
        part = [r[:x0] for r in sh]; return expand_cols(part, 0, 2, n)
    part = [r[x1:] for r in sh]; w = len(part[0]); return expand_cols(part, w - 2, w, n)


def front_cells(g, n):
    f = fam[g]; sh = f['sh'][31:]; fy = f['fy']
    W = len(sh[0]); mid = W // 2
    a = expand_cols(sh, mid - 4, mid + 4, 2)
    a = expand_cols(a, 0, 2, n); w = len(a[0]); a = expand_cols(a, w - 2, w, n)
    W2 = len(fy[0]); mid2 = W2 // 2
    b = expand_cols(fy, mid2 - 4, mid2 + 4, 3)
    b = expand_cols(b, 0, 2, n); w = len(b[0]); b = expand_cols(b, w - 2, w, n)
    assert len(a[0]) == len(b[0]), (len(a[0]), len(b[0]))
    return a + b


def panel_rows(g, size, order, nrows, flat=True):
    """moss | cable | mock32 | cable | moss in WORKING order (first worked = rightmost cell on a RS row);
    `order` = ('lc','rc') for the back, ('rc','lc') for the front. Image order is the reverse."""
    f = fam[g]; m = MOSS[size]
    c1 = cycle(f[order[0]], nrows); c2 = cycle(f[order[1]], nrows); mk = cycle(mock32(), nrows); mo = [r[::-1] for r in moss_rows(m, nrows)]
    return [mo[r] + c2[r] + mk[r] + c1[r] + mo[r] for r in range(nrows)]


def body_rows(g, size, nrows=80):
    front = panel_rows(g, size, ('rc', 'lc'), nrows); back = panel_rows(g, size, ('lc', 'rc'), nrows)
    return [front[r] + back[r] for r in range(nrows)]


def sleeve_rows(g, size, which, nrows=20):
    f = fam[g]; m = SLEEVE_MOSS[size]
    # in the round, read right to left: the first moss block (begins with a knit) sits at the RIGHT of the image,
    # the last block (begins with knit (purl) knit (purl) knit (knit) knit (knit) knit) at the LEFT; each block's first st is its rightmost cell
    mo1 = [r[::-1] for r in moss_rows(m, nrows)]; mo2 = [r[::-1] for r in moss_rows(m, nrows)]
    start_purl = [False, True, False, True, False, False, False, False, False][size]
    if start_purl: mo2 = [[[0, '' if c[1] == 'p' else 'p'] for c in r] for r in mo2]
    ch = cycle(f[which], nrows)
    return [mo2[r] + ch[r] + mo1[r] for r in range(nrows)]


print('building charts')
charts = []
Y = with_sizes(chart('Back yoke (rows 1 to 61)', yoke_cells(GROUP[STOCK]), rsFirst=False),
               [variant(yoke_cells(GROUP[i]), rsFirst=False, markers=[{'row': 5, 'label': 'rows 3 and 4 repeat with short rows (see step)'}], note=f'Size {SIZES[i]}: charted sts only; {MOSS[i]} double moss sts each side are not drawn.') for i in range(9)])
LS = with_sizes(chart('Left shoulder (rows 1 to 31)', shoulder_cells(GROUP[STOCK], 'left', SHOULDER_N[STOCK]), rsFirst=False),
                [variant(shoulder_cells(GROUP[i], 'left', SHOULDER_N[i]), rsFirst=False, note=f'Edge 2 sts worked {SHOULDER_N[i]} times for size {SIZES[i]}; first row is WS.') for i in range(9)])
RS = with_sizes(chart('Right shoulder (rows 1 to 31)', shoulder_cells(GROUP[STOCK], 'right', SHOULDER_N[STOCK]), rsFirst=False),
                [variant(shoulder_cells(GROUP[i], 'right', SHOULDER_N[i]), rsFirst=False, note=f'Edge 2 sts worked {SHOULDER_N[i]} times for size {SIZES[i]}; first row is WS.') for i in range(9)])
FY = with_sizes(chart('Front yoke (rows 32 to 71)', front_cells(GROUP[STOCK], SHOULDER_N[STOCK]), rsFirst=True),
                [variant(front_cells(GROUP[i], SHOULDER_N[i]), rsFirst=True, markers=[{'row': 1, 'label': 'row 32: cast on 18 at the neck, 2 increases'}], note=f'Rows 32 to 71 of the front yoke chart for size {SIZES[i]}; chart row 1 = pattern row 32.') for i in range(9)])
RC = with_sizes(chart('Right cable', fam[GROUP[STOCK]]['rc'], rsFirst=True, rowRepeat=0), [variant(fam[GROUP[i]]['rc'], rsFirst=True) for i in range(9)])
LC = with_sizes(chart('Left cable', fam[GROUP[STOCK]]['lc'], rsFirst=True), [variant(fam[GROUP[i]]['lc'], rsFirst=True) for i in range(9)])
MK = chart('Mock cable (32 sts)', mock32(), rsFirst=True)
BY = with_sizes(chart('Back yoke continued (one 80 row cycle)', panel_rows(GROUP[STOCK], STOCK, ('lc', 'rc'), 80), rsFirst=True),
                [variant(panel_rows(GROUP[i], i, ('lc', 'rc'), 80), rsFirst=True, note=f'Size {SIZES[i]}: {MOSS[i]} moss, left cable, mock cable 32, right cable, {MOSS[i]} moss. Flat, RS first.') for i in range(9)])
FC = with_sizes(chart('Front yoke continued (one 80 row cycle)', panel_rows(GROUP[STOCK], STOCK, ('rc', 'lc'), 80), rsFirst=True),
                [variant(panel_rows(GROUP[i], i, ('rc', 'lc'), 80), rsFirst=True, note=f'Size {SIZES[i]}: {MOSS[i]} moss, right cable, mock cable 32, left cable, {MOSS[i]} moss. Flat, RS first.') for i in range(9)])
SR = with_sizes(chart('Right sleeve (20 round cycle)', sleeve_rows(GROUP[STOCK], STOCK, 'rsl'), inRound=True, rsFirst=True),
                [variant(sleeve_rows(GROUP[i], i, 'rsl'), inRound=True, rsFirst=True, note=f'Size {SIZES[i]}: {SLEEVE_PICK[i]} sts picked up; decreases are not drawn, use the counter.') for i in range(9)])
SL = with_sizes(chart('Left sleeve (20 round cycle)', sleeve_rows(GROUP[STOCK], STOCK, 'lsl'), inRound=True, rsFirst=True),
                [variant(sleeve_rows(GROUP[i], i, 'lsl'), inRound=True, rsFirst=True, note=f'Size {SIZES[i]}: {SLEEVE_PICK[i]} sts picked up; decreases are not drawn, use the counter.') for i in range(9)])
charts = [Y, LS, RS, FY, BY, FC, SR, SL, RC, LC, MK]
for c in charts: c['key'] = keylist
# sanity: stitch counts for every size
for i in range(9):
    g = GROUP[i]; cw = 24 if g == 0 else 32
    body = 2 * (2 * MOSS[i] + 32 + 2 * cw)
    sh = len(LS['bySize'][str(i)]['packed'][0]) // 2
    fy = len(FY['bySize'][str(i)]['packed'][0]) // 2
    sl = len(SR['bySize'][str(i)]['packed'][0]) // 2
    print(f'  {SIZES[i]:>3}: body {body} (text {2 * CO[i]}), shoulder {sh} (text {SHOULDER[i]}), front yoke {fy} (text {CO[i]}), sleeve {sl} (text {SLEEVE_PICK[i]})')

# ---- text
t = open('moby_text.txt').read()
t = re.sub(r'=== PAGE \d+\n', '\n', t)
t = re.sub(r'\n\s*\d{1,2}\s*\n', '\n', t)
t = re.sub(r'[ \t]+\n', '\n', t)
t = re.sub(r'(?<![.:\n])\n(?!\n)', ' ', t)
t = re.sub(r'[ \t]+', ' ', t)
t = re.sub(r'\n{3,}', '\n\n', t).strip()
cut = t.find('Back yoke\nThe back yoke is worked')
if cut < 0: cut = t.find('Back yoke')
intro, pattern = t[:cut].strip(), t[cut:].strip()
pattern = pattern[:pattern.find('knit on RS, purl on WS')].strip() if 'knit on RS, purl on WS' in pattern else pattern

by = {c['name'].split(' (')[0]: c['id'] for c in charts}
counters = [dict(id=uid(), name='Short row repeats (rows 3 and 4)', count=0, target=0, linkTo=''),
            dict(id=uid(), name='Sleeve decrease rounds', count=0, target=0, linkTo=''),
            dict(id=uid(), name='Rounds since last sleeve decrease', count=0, target=0, linkTo='')]
counters[2]['linkTo'] = counters[1]['id']


def S(title, text, charts=(), counter='', done=False):
    ids = [by[c] for c in charts]
    return dict(id=uid(), title=title, text=text, chartId=ids[0] if ids else '', chartIds=ids, counterId=counter, done=done)


steps = [
    S('Gauge swatch', '20 sts x 28 rows = 10 x 10 cm [4 x 4 inches] in texture pattern on 4 mm [US6] needles after wash and blocking. Take care to wash the swatch before measuring, as the texture pattern can grow with wash.', ['Right cable']),
    S('Back yoke: cast on', 'Cast on 102 (106) 110 (118) 122 (130) 134 (142) 154 sts on a 4 mm [US6] / 60 or 80 cm [24 or 32 inches] circular needle. Break the working yarn. Slip the first 35 (37) 39 (43) 45 (49) 51 (55) 61 sts from the left needle to the right needle (without knitting them). Join new yarn and work 32 (32) 32 (32) 32 (32) 32 (32) 32 sts in pattern according to the first line of the back yoke chart until there are 35 (37) 39 (43) 45 (49) 51 (55) 61 sts left on the needle, turn. The next row is a RS row.', ['Back yoke']),
    S('Back yoke: short rows', 'Work back and forth in pattern according to the back yoke chart while working short rows (German short rows; the first stitch after a turn is a turning stitch, TS, and is part of the chart; there are more sts on the needle than the chart shows, work them in double moss stitch):\nRow 1 (RS): Work in charted pattern to the last 33 (35) 37 (41) 43 (47) 49 (53) 59 sts on the needle, turn.\nRow 2 (WS): Work in charted pattern to the last 33 (35) 37 (41) 43 (47) 49 (53) 59 sts on the needle, turn.\nRow 3 (RS): Work in charted pattern to 2 sts after the last RS turn (work the turning stitch, then 2 more sts), turn.\nRow 4 (WS): Work in charted pattern to 2 sts after the last WS turn, turn.\nWork Rows 1-4 once, then repeat Rows 3 and 4 another 15 (16) 17 (19) 20 (22) 23 (25) 28 times (on the last repeat you turn with 1 stitch left on the left needle). The next row is a RS row.', ['Back yoke'], counters[0]['id']),
    S('Back yoke: to row 61', 'Continue working back and forth (no more short rows) in the charted pattern, working double moss stitch as established across the sts that are not charted, through row 61 of the back yoke chart.', ['Back yoke']),
    S('Back yoke: straight', 'After row 61 work in pattern according to the cable charts until the work measures 23 (24) 26 (28) 30 (31.5) 32 (33) 35 cm [9 (9½) 10¼ (11) 11¾ (12½) 12½ (13) 13¾ inches] measured from the back of the neck:\nRow 1 (RS): Work 11 (13) 15 (19) 13 (17) 19 (23) 29 sts in double moss stitch, work 24 (24) 24 (24) 32 (32) 32 (32) 32 sts according to the Left cable chart, work 32 sts according to the Mock cable chart, work 24 (24) 24 (24) 32 (32) 32 (32) 32 sts according to the Right cable chart, work 11 (13) 15 (19) 13 (17) 19 (23) 29 sts in double moss stitch.\nRow 2 (WS): Work sts in pattern as established.\nEnd on a WS row and ==write down which row of each chart you ended on==. Break the yarn. Let the sts rest.', ['Back yoke continued', 'Left cable', 'Mock cable', 'Right cable']),
    S('Left shoulder', 'RS facing, pick up and knit the 35 (37) 39 (43) 45 (49) 51 (55) 61 sts furthest to the left along the back yoke cast-on edge, with a 4 mm [US6] / 60 cm [24 inches] circular needle. Pick up and knit between the sts, in the twisted knit stitch itself. The first row is a WS row. Work 31 rows back and forth according to the Left shoulder chart; the edge 2 sts are worked 5 (6) 7 (9) 6 (8) 9 (11) 14 times in total. There are now a total of 41 (43) 45 (49) 51 (55) 57 (61) 67 sts on the needles. Break the yarn and let the sts rest.', ['Left shoulder']),
    S('Right shoulder', 'RS facing, pick up and knit the 35 (37) 39 (43) 45 (49) 51 (55) 61 sts furthest to the right along the back yoke cast-on edge, the same way as for the left shoulder. The first row is a WS row. Work 31 rows back and forth according to the Right shoulder chart. There are now a total of 41 (43) 45 (49) 51 (55) 57 (61) 67 sts on the needles. Do not break the yarn.', ['Right shoulder']),
    S('Front: join the shoulders', 'Row 32 (RS): Work in pattern according to the chart across the right shoulder, cast on 18 (18) 18 (18) 18 (18) 18 (18) 18 sts using the backward loop method for the neck, work in pattern across the left shoulder (two increases are worked on this row). There are now a total of 102 (106) 110 (118) 122 (130) 134 (142) 154 sts on the needles. Continue in pattern according to the Front yoke chart through row 71.', ['Front yoke']),
    S('Front yoke: straight', 'Then work the rest of the front yoke in pattern as established:\nRow 1 (RS): Work 11 (13) 15 (19) 13 (17) 19 (23) 29 sts in double moss stitch, work 24 (24) 24 (24) 32 (32) 32 (32) 32 sts according to the Right cable chart, work 32 sts according to the Mock cable chart, work 24 (24) 24 (24) 32 (32) 32 (32) 32 sts according to the Left cable chart, work 11 (13) 15 (19) 13 (17) 19 (23) 29 sts in double moss stitch.\nRow 2 (WS): Work sts in pattern as established.\nWork Rows 1 and 2 until the front yoke is exactly 10 rows longer than the back yoke, counted from where sts were picked up for the shoulders (the shoulder measures approx. 26.5 (27.5) 29.5 (31.5) 33.5 (35) 35.5 (36.5) 38.5 cm [10½ (10¾) 11½ (12½) 13¼ (13¾) 14 (14¼) 15¼ inches] from the pick up), making sure the last row on the front is the same pattern row as the last row on the back. End on a WS row. Do not break the yarn.', ['Front yoke continued', 'Right cable', 'Mock cable', 'Left cable']),
    S('Body', 'Join the front and back yoke to form the body on a 4 mm [US6] / 80 or 100 cm [32 or 40 inches] circular needle: work in pattern across the front yoke sts, then across the back yoke sts. There are now a total of 204 (212) 220 (236) 244 (260) 268 (284) 308 sts on the needles. Join in the round and place a marker for the beginning of the round (under the right arm). Work in the round in pattern until the sweater measures 63 (64) 65 (66) 68 (69) 71 (72) 73 cm [24¾ (25¼) 25½ (26) 26¾ (27¼) 28 (28¼) 28¾ inches] measured from the cast on edge at the back of the neck, or desired length. Stretch the sweater to the correct width when measuring. Each round = the Front yoke continued chart row, then the Back yoke continued chart row (RS rows only, in the round).', ['Front yoke continued', 'Back yoke continued', 'Right cable', 'Mock cable', 'Left cable']),
    S('Body rib and bind off', 'Change to a 3.5 mm [US4] / 80 or 100 cm circular needle and work 6 cm [2¼ inches] in the round in 1 x 1 rib (k1, p1), staggered in relation to the moss stitch (work the sts the opposite of what they appear). Finish with 2 rounds of double knitting:\nRound 1: * K1, slip 1 stitch purl-wise with the yarn held in front *, repeat from * to * to end of round.\nRound 2: * Slip 1 stitch purl-wise with the yarn held in back, p1 *, repeat from * to * to end of round.\nBind off using the Italian bind-off technique.'),
    S('Right sleeve', 'Pick up and knit 76 (78) 84 (90) 96 (100) 100 (104) 104 sts from the RS along the armhole opening using a 4 mm [US6] needle, starting at the underarm (approx. 3 sts for every 4 rows). Work in the round: work the first 26 (27) 30 (33) 32 (34) 34 (36) 36 sts in double moss stitch beginning with a knit stitch, work the Sleeve chart across the center 24 (24) 24 (24) 32 (32) 32 (32) 32 sts, work the last 26 (27) 30 (33) 32 (34) 34 (36) 36 sts in double moss stitch beginning with a knit (purl) knit (purl) knit (knit) knit (knit) knit stitch.', ['Right sleeve']),
    S('Right sleeve: decreases', 'Continue as established until the sleeve measures 49 cm [19¼ inches] from the underarm, AT THE SAME TIME working decreases (k2tog or p2tog to fit the pattern) at the beginning and end of every 12th (12th) 10th (8th) 7th (6th) 6th (6th) 6th round a total of 10 (10) 12 (15) 17 (19) 19 (20) 20 times. There are now a total of 56 (58) 60 (60) 62 (62) 62 (64) 64 sts on the needle.', ['Right sleeve'], counters[2]['id']),
    S('Right sleeve: cuff', 'Change to a 3.5 mm [US4] needle and work 4 cm [1½ inches] in the round in 1 x 1 rib (k1, p1), staggered in relation to the moss stitch. Work 2 rounds in double knitting and bind off using the Italian bind-off technique as described for the body.'),
    S('Left sleeve', 'Work the other sleeve identically with the Left sleeve chart (the cables slant the opposite way): pick up 76 (78) 84 (90) 96 (100) 100 (104) 104 sts, decrease every 12th (12th) 10th (8th) 7th (6th) 6th (6th) 6th round 10 (10) 12 (15) 17 (19) 19 (20) 20 times until 49 cm [19¼ inches], 56 (58) 60 (60) 62 (62) 62 (64) 64 sts, 4 cm [1½ inches] rib, 2 rounds double knitting, Italian bind off.', ['Left sleeve'], counters[2]['id']),
    S('Neck edge', 'RS facing, pick up and knit 106 (106) 106 (108) 108 (108) 110 (110) 110 sts along the neck opening using a 3 mm [US2½] / 40 cm [16 inches] circular needle, starting and ending at the back of the neck (1 st in every st along the back and front, 4 sts for every 5 rows along the straight sides).\nRounds 1-7: Work in 1 x 1 rib (k1, p1).\nRound 8: * K1, slip 1 stitch purl-wise with the yarn held in front *, repeat from * to * to end of round.\nRound 9: * Slip 1 stitch purl-wise with the yarn held in back, p1 *, repeat from * to * to end of round.\nRound 10: * K1, slip 1 stitch purl-wise with the yarn held in front *, repeat from * to * to end of round.\nRounds 11-15: Work in 1 x 1 rib (k1, p1).'),
    S('Neck edge: fold and close', 'Fold the rib edge double and knit it together with the pick-up round while binding off: * Pick up a stitch from the round where stitches were picked up and place it on the left needle. Knit the picked up stitch together with the first stitch on the left needle. Pass the second stitch on the right needle over the stitch just knitted (bind off). Knit 1 stitch. Pass the second stitch on the right needle over the stitch just knitted. * Repeat from * to * to the end of the round, checking that each stitch is knitted together with the stitch directly below it. Weave in all ends.'),
]
for st in steps:
    if not st['counterId']: st['counterId'] = counters[0]['id'] if 'Short' in st['title'] else ''

project = dict(id='moby-sweater-man', name='Moby Sweater Man', color='#2E3A59', status='planned', sizes=', '.join(SIZES), sizeIdx=STOCK, showAllSizes=False,
               yarn='Peer Gynt by Sandnes Garn, 650 (700) 750 (800) 850 (900) 950 (1000) 1050 g', weight='DK (Peer Gynt / Peruvian Highland Wool)',
               needles='4 mm [US6] circulars 40, 60, 80 and/or 100 cm; 3.5 mm [US4] 80/100 cm; 3 mm [US2½] 40 cm; 4 mm and 3.5 mm DPNs; cable needle',
               gauge='20 sts x 28 rows = 10 cm in texture pattern on 4 mm after wash and blocking',
               source='PetiteKnit, Moby Sweater Man (English PDF)', credit='Moby Sweater Man by Mette Wendelboe Okkels, PetiteKnit (purchased pattern)', link='https://www.petiteknit.com/products/moby-sweater-man',
               notes='Charts read from the PDF chart images (two families: XS to L with 8-st cables, XL to 5XL with 10-st cables). Every chart holds all 9 sizes; the Project page size switches them. The 10-st cables are drawn with the C8 glyph over 10 cells. Composite charts (yoke continued, body, sleeves) assume the double moss starts with k1 p1 on row 1; check against your work. Sleeve decreases are not drawn: use the counters.',
               intro=intro, pattern=pattern, created=time.strftime('%Y-%m-%d'), steps=steps, charts=charts, counters=counters,
               yarns=[{'role': 'MC', 'name': 'Peer Gynt', 'hex': '#2E3A59', 'yards': 0}])
json.dump({'projects': [project]}, open('moby.stitchy.json', 'w'), separators=(',', ':'))
print('wrote moby.stitchy.json', round(os.path.getsize('moby.stitchy.json') / 1024), 'KB;', len(charts), 'charts', len(steps), 'steps')

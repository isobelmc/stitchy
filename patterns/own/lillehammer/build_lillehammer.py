#!/usr/bin/env python3
"""Lillehammer '94 jumper (Du Store Alpakka / House of Yarn, design Margaretha Finseth) -> Stitchy.
Diagrams are vector symbol charts read from the PDF paths (readlille.py); every chart carries all five sizes in bySize."""
import sys, re, numpy as np
sys.path.insert(0, '..')
from common import *
import readlille as R

SIZES = ['S', 'M', 'L', 'XL', 'XXL']; STOCK = 1
FRONT = [117, 131, 141, 151, 161]            # sts per front/back piece (cast on = 2x)
SLEEVE0 = [72, 74, 76, 78, 80]; SLEEVE1 = [96, 100, 104, 108, 112]
NECK = [112, 120, 120, 128, 128]
PAL = [{'name': 'Colour 1', 'hex': '#F2F0EA'}, {'name': 'Colour 2', 'hex': '#2B4C8C'}, {'name': 'Colour 3', 'hex': '#3DAE4A'}, {'name': 'Colour 4', 'hex': '#C8322B'}, {'name': 'Colour 5', 'hex': '#E8B227'}]
YARNS = [{'role': 'Colour 1', 'name': 'Sterk White 851', 'hex': PAL[0]['hex'], 'yards': 0}, {'role': 'Colour 2', 'name': 'Sterk Blue 815', 'hex': PAL[1]['hex'], 'yards': 0},
         {'role': 'Colour 3', 'name': 'Sterk Bright Green 903', 'hex': PAL[2]['hex'], 'yards': 0}, {'role': 'Colour 4', 'name': 'Sterk Red 828', 'hex': PAL[3]['hex'], 'yards': 0}, {'role': 'Colour 5', 'name': 'Sterk Golden Yellow 835', 'hex': PAL[4]['hex'], 'yards': 0}]
cell = lambda k: [(k or 1) - 1, '']

# ---- page 4: body diagram, displayed orientation (rows top->bottom, cols left->right) ----
grid, X, Y, tx, ty, p4 = R.read(3)
Y = Y[:np.searchsorted(Y, 800)]                                   # drop the stray line beyond the chart
nrow = len(X) - 1; ncol = len(Y) - 1
assert ncol == 161 and nrow == 111, (ncol, nrow)
disp = [[grid[r][c] for r in range(ncol)][::-1] for c in range(nrow)]  # displayed row = unrotated x index, displayed col = unrotated y descending
row_of = lambda x: int(round((x - X[0]) / 4.55)); col_of = lambda y: int(round((Y[-1] - y) / 4.55))
# size lines (thick, per side) -> front piece column range per size; verified: width equals the front stitch count
SIDE = {'S': (689.4, 156.8), 'M': (721.3, 125.0), 'L': (744.0, 102.2), 'XL': (766.8, 79.5), 'XXL': (789.6, 56.7)}
RANGE = {}
for i, s in enumerate(SIZES):
    a, b = col_of(SIDE[s][0]), col_of(SIDE[s][1]); assert b - a == FRONT[i], (s, a, b); RANGE[s] = (a, b)
R_II = (row_of(41.7), row_of(451.4)); R_BG = (row_of(451.4), row_of(478.7)); R_I = (row_of(478.7), nrow)
# Diagram II prints in Colours 1 and 2 only (checked against the rendered page); the PDF also carries hidden oval/ring objects there that never print
for r in range(R_II[0], R_II[1]):
    for c in range(ncol):
        if disp[r][c] in (3, 4, 5): disp[r][c] = 1
assert R_BG[1] - R_BG[0] == 6, R_BG
def body_rows(r0, r1, size):
    a, b = RANGE[size]; out = []
    for r in range(r0, r1):
        front = [cell(disp[r][c]) for c in range(a, b)]
        out.append(front + [list(x) for x in front])              # front then back, in the round
    return out[::-1]                                              # Stitchy row 1 = bottom of the printed diagram

# ---- page 5: sleeve / yoke diagrams (30-st repeats) and neck (8-st repeat) ----
g5, X5, Y5, tx5, ty5, p5 = R.read(4, x_range=(118, 332), y_range=(95, 635))
assert len(X5) - 1 == 30, len(X5)
r5 = lambda y: int(round((y - Y5[0]) / 6.67))
V_ROWS = (0, r5(418.9)); BGS_ROWS = (r5(418.9), r5(458.9)); IV_ROWS = (r5(458.9), r5(565.5)); III_ROWS = (r5(472.2), len(Y5) - 1)
assert BGS_ROWS[1] - BGS_ROWS[0] == 6
MID = 14                                                          # the mid-sleeve / mid-front arrow sits over column 14 of the 30
def tiled(rows_rng, width, centre_st, src=g5, period=30, mid=MID):
    """tile a repeat across `width` sts so chart column `mid` lands on stitch index `centre_st` (in the round, row 1 = bottom)"""
    out = []
    for r in range(*rows_rng):
        out.append([cell(src[r][(mid + (i - centre_st)) % period]) for i in range(width)])
    return out[::-1]
g6, X6, Y6, _, _, _ = R.read(4, x_range=(435, 520), y_range=(115, 228))
assert len(X6) - 1 == 8, len(X6)
VI_ROWS = (0, len(Y6) - 1)

def mk(name, fn, **kw):
    rows = fn(STOCK)
    c = chart(name, rows, PAL, inRound=True, rsFirst=True, wsFlip=False, **kw)
    c['bySize'] = {i: size_variant(fn(i), inRound=True, rsFirst=True, wsFlip=False, rowRepeat=kw.get('rowRepeat', 0), note=kw.get('note', ''), markers=kw.get('markers', [])) for i in range(5)}
    return c
charts = [
    mk('Diagram I (body)', lambda i: body_rows(*R_I, SIZES[i]), note='Bottom of the body diagram, one full round (front then back). Begin at the arrow for your size at each side marker.'),
    mk('Background (body)', lambda i: body_rows(*R_BG, SIZES[i]), rowRepeat=6, note='Repeat these 6 rounds until the piece measures 17 (19) 21 (24) 27 cm; finish after round 6.'),
    mk('Diagram II (body)', lambda i: body_rows(*R_II, SIZES[i]), note='Front then back, in the round. When 4 rounds remain, cast off the middle front sts for the neckline and continue flat (see the step).'),
    mk('Diagram III (yoke)', lambda i: tiled(III_ROWS, 2 * FRONT[i], (FRONT[i] - 1) // 2), note='30-st repeat centred on the middle of front and back (column 14 of the repeat = middle stitch); worked flat after the neck cast-offs.'),
    mk('Diagram IV (sleeve)', lambda i: tiled(IV_ROWS, SLEEVE0[i], 0), note='Centred on the marker stitch at the top of the sleeve. Increases (m1l after and m1r before the marker stitch) start at 8 cm; work the new sts into the pattern.'),
    mk('Background (sleeve)', lambda i: tiled(BGS_ROWS, SLEEVE0[i], 0), rowRepeat=6, note='Repeat until the sleeve measures 37 cm, finish after round 6. Drawn at the cuff width; keep adding the increase sts outward from the marker.'),
    mk('Diagram V (sleeve)', lambda i: tiled(V_ROWS, SLEEVE1[i], 0), note='Top of the sleeve at the final stitch count, centred on the marker stitch.'),
    mk('Diagram VI (neckline)', lambda i: tiled(VI_ROWS, NECK[i], 0, src=g6, period=8, mid=0), note='8-st repeat around the neck. Decrease 2 sts at each shoulder every 3rd round (count them on the counter).'),
]
for c in charts: print(c['name'], c['cols'], 'x', c['rows'])
names = {c['name']: c['id'] for c in charts}

# ---- text ----
raw = open('text.txt').read()
raw = raw.replace('Do you need inspiration for your next knitting project? Check out the website houseofyarn.no', '')
for ph in ['Work Diagram I.', 'Continue with Background until', 'Work Diagram II, then Diagram III', 'Work Diagram IV (count', 'Work Background until the sleeve', 'Work Diagram V.', 'Continue working with colour 2:', 'Work Diagram VI,']:
    raw = raw.replace(ph, '\n' + ph)
open('text_clean.txt', 'w').write(raw)
heads = ['BODY', 'Work Diagram I.', 'Continue with Background until', 'Work Diagram II, then Diagram III', 'SLEEVES', 'Work Diagram IV (count', 'Work Background until the sleeve', 'Work Diagram V.', 'Continue working with colour 2:', 'STEEKING AND ASSEMBLY', 'NECKLINE', 'LENGTH TIP']
t = clean_text('text_clean.txt', headings=heads, drop=['© House of Yarn AS'])
start = t.index('BODY\n'); tip = t.index('LENGTH TIP')
intro = t[t.index('DESIGN'):start].strip() + '\n\n' + t[tip:t.index('DIAGRAM', tip)].strip()
pattern = t[start:tip].strip()
chart_for = {'Work Diagram I.': names['Diagram I (body)'], 'Continue with Background until': names['Background (body)'], 'Work Diagram II, then Diagram III': [names['Diagram II (body)'], names['Diagram III (yoke)']],
             'Work Diagram IV (count': names['Diagram IV (sleeve)'], 'Work Background until the sleeve': names['Background (sleeve)'], 'Work Diagram V.': names['Diagram V (sleeve)'], 'NECKLINE': names['Diagram VI (neckline)']}
steps = steps_from_sections(pattern, heads[:-1], chart_for=chart_for, strip=False)
titles = {'BODY': 'Body: cast on and rib', 'Work Diagram I.': 'Body: Diagram I', 'Continue with Background until': 'Body: Background', 'Work Diagram II, then Diagram III': 'Yoke: Diagrams II and III, neckline', 'SLEEVES': 'Sleeves: cast on and rib',
          'Work Diagram IV (count': 'Sleeve: Diagram IV and increases', 'Work Background until the sleeve': 'Sleeve: Background', 'Work Diagram V.': 'Sleeve: Diagram V', 'Continue working with colour 2:': 'Sleeve: lining', 'STEEKING AND ASSEMBLY': 'Steeking and assembly', 'NECKLINE': 'Neckline: Diagram VI'}
for st in steps:
    for k, v in titles.items():
        if st['title'].lower() == k.strip(':.').lower() or st['title'] == k: st['title'] = v
    st['text'] = re.sub(r'^(BODY|SLEEVES|STEEKING AND ASSEMBLY|NECKLINE)\s*', '', st['text'])
p = project("Lillehammer '94 jumper", '#2B4C8C', intro, pattern, steps, charts, YARNS, id='lillehammer-94', sizes=', '.join(SIZES), sizeIdx=STOCK,
            needles='3 mm and 4 mm circulars and DPNs', gauge='22 sts x 27 rounds = 10 cm in colourwork on 4 mm', source='DSA 127-02 Lillehammer 94 jumper (PDF)',
            credit="Lillehammer '94 jumper by Margaretha Finseth, Du Store Alpakka / House of Yarn (purchased pattern, personal use only)", link='https://www.houseofyarn.no',
            notes='Norwegian drop-shoulder colourwork jumper with steeks. Body diagrams are drawn as one round (front then back) for your size; sleeve and neck diagrams are tiled from the 30-st and 8-st repeats.')
write(p, 'lillehammer.stitchy.json')

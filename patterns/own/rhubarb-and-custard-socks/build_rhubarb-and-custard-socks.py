#!/usr/bin/env python3
"""Rhubarb and Custard Socks (zaneteknits) -> Stitchy. Toe-up stranded socks, 3 sizes, one 8 x 8 colourwork chart drawn as vectors.
Reads the gitignored source.pdf next to this file; no pattern text lives here, only anchors. Run from this folder."""
import sys, re
sys.path.insert(0, '..')
import pymupdf
from common import *

SIZES = ['1 (7 in)', '2 (8 in)', '3 (9 in)']
STS = [56, 64, 72]; START = [7, 1, 3]; BEFORE_GUSSET = [40, 46, 52]
MC, CC = '#EBD2BC', '#C8608C'
doc = pymupdf.open('source.pdf')
pages = [''] + [re.sub(r'(?m)^(©2022 zaneteknits / All rights.*|0\d)[ \t]*\n', '', p.get_text()) for p in doc]

# ---------- chart: filled vector rectangles, two drawings of the same motif ----------
def read_chart(y_lo, y_hi):
    rects = [(q['rect'], q['fill']) for q in doc[4].get_drawings() if q['type'] == 'fs' and q['rect'].x1 < 240 and y_lo < q['rect'].y0 < y_hi]
    assert len(rects) == 64, len(rects)
    ys = sorted({round(r.y0) for r, _ in rects}); xs = sorted({round(r.x0) for r, _ in rects}); assert len(xs) == len(ys) == 8
    g = [[0] * 8 for _ in range(8)]
    for r, f in rects: g[ys.index(round(r.y0))][xs.index(round(r.x0))] = 1 if f[1] < .9 else 0
    dots = {(round(q['rect'].y0), round(q['rect'].x0)) for q in doc[4].get_drawings() if q['type'] == 'f' and q['rect'].x1 < 240 and 7 < q['rect'].width < 11 and y_lo < q['rect'].y0 < y_hi}
    assert len(dots) == sum(map(sum, g)), 'every shaded cell has a dot'
    return g
light, dark = read_chart(155, 270), read_chart(320, 435)          # light: shaded = CC; dark: shaded = MC
assert all(light[r][c] == 1 - dark[r][c] for r in range(8) for c in range(8)), 'both drawings must be the same fabric'
motif = light[::-1]                                                # row 1 at the bottom; column index 0 = st 8, 7 = st 1
print('\n'.join(''.join('#' if x else '.' for x in r) for r in light))
def full_round(i):
    """the whole round, drawn right to left from this size's first chart st"""
    seq = [(START[i] - 1 + n) % 8 + 1 for n in range(STS[i])]
    b = BEFORE_GUSSET[i]
    assert seq[b + 1] == 8 and seq[b + 3] == 2, 'st 8 is the sole centre, and the chart restarts at st 2 after the 3 gusset sts'
    return [[[row[8 - s], ''] for s in reversed(seq)] for row in motif]
def note(i):
    b = BEFORE_GUSSET[i]
    return (f'One full round of {STS[i]} sts, starting at chart st {START[i]}. The 8 rounds repeat for as long as you need: about 9 or 10 times at gauge. If you need more, raise the repeats in the chart settings. '
            f'Gusset and heel: sts 1 to {b} are before marker A and sts {b + 4} to {STS[i]} are after marker B. Skip sts {b + 1} to {b + 3}, the gusset replaces them.')
kw = lambda i: dict(inRound=True, rsFirst=True, wsFlip=False, repeatEvery=8, repeatOffset=(9 - START[i]) % 8, repeats=10, note=note(i))
PAL = [{'name': 'MC', 'hex': MC}, {'name': 'CC', 'hex': CC}]
def sized_chart(name):
    c = chart(name, full_round(1), [dict(x) for x in PAL], showPct=False, **kw(1))
    c['bySize'] = {str(i): size_variant(full_round(i), **kw(i)) for i in range(3)}
    return c
ch, ch2 = sized_chart('Colourwork chart, sock 1 (8 rounds)'), sized_chart('Colourwork chart, sock 2 (8 rounds)')

# ---------- gusset chart: the sts between markers A and B, one chart row per round, built from the written rounds ----------
def gusset_rounds(i):
    """each round right to left as (colour, symbol); M = 0, C = 1. The body of every round must knit each colour over itself (checked below)"""
    M, C = [0, ''], [1, '']; alt = lambda a, b, n: [list(x) for _ in range(n // 2) for x in (a, b)]
    out = [[M, [1, 'm1l'], M, [1, 'm1r'], M], [M, C, M, C, M]]
    for k in range(4 + [14, 18, 22][i]):
        w = len(out[-1]); r = k % 4
        if r == 0: row = [M, [0, 'm1l']] + alt(C, M, w - 3) + [C, [0, 'm1r'], M]
        elif r == 1: row = [M] + alt(M, C, w - 3) + [M, M]
        elif r == 2: row = [M, [1, 'm1l']] + alt(M, C, w - 3) + [M, [1, 'm1r'], M]
        else: row = alt(M, C, w - 1) + [M]
        assert len(row) == w + (2 if r in (0, 2) else 0), (k, w, len(row))
        out.append(row)
    return [[list(x) for x in r] for r in out]
def gusset_grid(i):
    rs = gusset_rounds(i); W = len(rs[-1]); assert W == [23, 27, 31][i] and len(rs) == [20, 24, 28][i]
    grid = []
    for r in rs:
        pad = (W - len(r)) // 2; assert (W - len(r)) % 2 == 0
        grid.append([[0, 'ns']] * pad + r[::-1] + [[0, 'ns']] * pad)
    for a, b in zip(grid[1:], grid[2:]):                              # every st that is not new and not the edge st keeps its column's colour
        for x in range(W):
            if a[x][1] != 'ns' and b[x][1] == '' and 0 < x < W - 1 and a[x - 1][1] != 'ns' and a[x + 1][1] != 'ns': assert a[x][0] == b[x][0], 'stripes must line up'
    return grid
def gkw(i):
    b = BEFORE_GUSSET[i]
    return dict(inRound=True, rsFirst=True, wsFlip=False, markers=[{'row': 3, 'label': 'rounds 1 to 4 start'}],
                note=f'Only the sts between markers A and B, on the sole: 5 sts growing to {[23, 27, 31][i]}. Each round: colourwork chart sts 1 to {b}, slip marker A, this chart, slip marker B, then colourwork chart sts {b + 4} to {STS[i]}. Tapping a row here also moves the written rounds and the counter.')
gch = chart('Gusset, sock 1 (between the markers)', gusset_grid(1), [dict(x) for x in PAL], showPct=False,
            key=[{'term': 'LLI', 'sym': 'm1l', 'desc': 'left lifted increase, in the colour shown'}, {'term': 'RLI', 'sym': 'm1r', 'desc': 'right lifted increase, in the colour shown'}], **gkw(1))
gch['bySize'] = {str(i): size_variant(gusset_grid(i), **gkw(i)) for i in range(3)}; gch['followPlan'] = True
for r in gusset_grid(1)[::-1]: print(''.join(' ' if c[1] == 'ns' else {'m1l': 'L', 'm1r': 'R'}.get(c[1], '#' if c[0] else '.') for c in r))

# ---------- stitch counts, recomputed from the instructions ----------
for i in range(3):
    assert 24 + 4 * (1 + [7, 9, 11][i]) == STS[i]
    gus = 5 + 4 + [14, 18, 22][i]; tot = STS[i] + 2 + 4 + [14, 18, 22][i]
    assert (tot, gus) == ([76, 88, 100][i], [23, 27, 31][i])
    tot += 8; gus += 8; assert (tot, gus) == ([84, 96, 108][i], [31, 35, 39][i])
    tot -= 6 + 4 * [5, 6, 7][i]; assert tot == [58, 66, 74][i]
    assert tot - 2 == STS[i]
print('stitch counts agree for all sizes')

# ---------- text ----------
START_LINE = r'(?:(?:Setup |Short )?(?:round|row)s? \d.*?:|Next (?:round|row)|Repeat |Step \d|Bind-off setup|To close gap|Note:|Last round|Bullet|•|You will turn|The rest of|Continue |Even number|Place m)'
def unwrap(t):
    out = []
    for l in (x.strip() for x in t.split('\n')):
        if not l: continue
        if out and not re.match(START_LINE, l, re.I):
            out[-1] = out[-1][:-1] + l if re.search(r'recom-$', out[-1]) else (out[-1] + l if out[-1].endswith('non-') else out[-1] + ' ' + l)
        else: out.append(l)
    return '\n'.join(re.sub(r'[ \t]+', ' ', l) for l in out)
def cut(pg, a, b=None):
    t = pages[pg]; assert a in t, (pg, a); s = t.index(a) + len(a)
    assert b is None or b in t[s:], (pg, b)
    return t[s:t.index(b, s) if b else len(t)]
def fix(t):
    n0 = len(re.findall(r'7th \(1st, 3rd\)\s+st\b', t))
    t = re.sub(r'(?:the )?7th \(1st, 3rd\)\s+st\b', 'st 7 (1, 3)', t); fix.starts += n0
    fix.chartb += t.count('Chart B to'); return t.replace('Chart B to', 'Chart to')
fix.starts = fix.chartb = 0
seg = lambda pg, a, b=None: fix(unwrap(cut(pg, a, b)))

judy1 = cut(4, "Judy's magic cast-on\nStep 1", None); judy = unwrap('Step 1' + judy1 + '\n' + cut(4, '', 'Tubular bind-off for 1x1 rib'))
tubular = seg(4, 'Tubular bind-off for 1x1 rib', 'INSTRUCTIONS')
jsr = seg(4, 'Japanese short rows', "Judy's magic cast-on\nStep 1")
rib = seg(4, '1x1 Twisted rib (in the round)', 'Japanese short rows')
toe = seg(4, 'Toe\n', 'st(s):'); toe_co, toe_inc = toe.split('Next round: (Needle 1)', 1); toe_inc = 'Next round: (Needle 1)' + toe_inc
rest_i = toe_co.index('The rest of')
p5 = pages[5]; grab = lambda rx: fix(unwrap(re.search(rx, p5).group(0)))
instep = grab(r'From here on[\s\S]*?Place m for BOR\.') + '\n' + grab(r'Next round:[\s\S]*?foot length\.')
gusset = seg(6, 'Gusset', 'Heel flap'); g_a, g_b = gusset.split('You will turn', 1); g_b = 'You will turn' + g_b
flap = seg(6, 'Heel flap', 'Size 1\n')
s1, s2 = seg(6, 'Size 1\n', 'Size 2\n'), seg(6, 'Size 2\n')
s3, alls = seg(7, 'Size 3\n', 'All Sizes'), seg(7, 'All Sizes', 'Leg')
leg, cuff, fin = seg(7, 'Leg', 'Cuff'), seg(7, 'Cuff', 'FINISHING'), seg(7, 'FINISHING')
assert fix.starts == 3 and fix.chartb == 1, (fix.starts, fix.chartb)

p2 = pages[2]
story = unwrap(cut(2, 'tubular bind-off.', 'Sizes\n')); sizes_t = cut(2, '', 'Fingering weight').strip().replace('•', '').replace('  ', ' ')
yarn_t = 'Fingering weight' + cut(2, 'Fingering weight', 'Yarn used in sample').replace('•', '').rstrip(); sample = unwrap('Yarn used in sample' + cut(2, 'Yarn used in sample', '32 sts'))
gauge_t = unwrap('32 sts' + cut(2, '32 sts', '2.25')); need_t = unwrap('2.25' + cut(2, '2.25', 'Stitch markers')); notions = unwrap('Stitch markers' + cut(2, 'Stitch markers', "Judy's"))
abbr = cut(3, 'Abbreviations\n', 'TECHNIQUES') + 'st(s):' + cut(4, 'st(s):', '1x1 Twisted rib (in the round)')
abbr_l = []
for l in (x.strip() for x in abbr.split('\n')):
    if re.match(r"^(BOR|brk|CC|CO|k|k1tbl|k2tog|LH|LLI|m|MC|p|p2tog|patt|RH|RLI|RLPI|RS|sl|sl1yo|slm|ssk|st\(s\)|WS|wyb|wyf|yo):", l): abbr_l.append(l)
    elif l and abbr_l: abbr_l[-1] += ' ' + l
assert len(abbr_l) == 27, len(abbr_l)
general = unwrap(cut(3, 'Intermediate.', 'cm\n'))
nums = lambda tbl, lab: re.findall(r'[\d.]+[½¾]?', pages[3][pages[3].index(lab, pages[3].index(tbl)) + len(lab):])[:3]
def meas(lab, short): a, b = nums('\ncm\n', lab), nums('\nin\n', lab); return f'{short}: {a[0]} ({a[1]}, {a[2]}) cm / {b[0]} ({b[1]}, {b[2]})”'
table = '\n'.join([meas('Foot circumference', 'Foot circumference'), meas('Foot length', 'Foot length'), meas('top of heel', 'Leg length from top of heel'), 'Intended ease: 0 cm / 0”'])
demos = {'First round after the cast-on': 'mdh-demo-castonr1', "Judy's magic cast-on": 'mdh-demo-caston', 'Closing a gap with k2tog': 'cpp-sr-k2tog', 'Tubular bind-off': 'tubular-bindoff'}
uris = {l.get('uri', '') for l in doc[3].get_links()}; assert all(any(u.endswith('/' + v) for u in uris) for v in demos.values())
demo_t = '\n'.join(f'{k}: https://go.zaneteknits.com/{v}' for k, v in demos.items()) + '\nClosing a gap with ssk: ' + next(u for u in uris if 'instagram' in u)
yds = [[int(x) for x in re.findall(r'\d+', m)] for m in re.findall(r'\d+ \(\d+, \d+\) yds', yarn_t)]   # MC then CC, one amount per size
assert len(yds) == 2 and all(len(y) == 3 for y in yds), yds
H = lambda *a: '\n\n'.join(a)
intro = H(story, 'Sizes\n' + sizes_t, 'Finished measurements\n' + table, 'Yarn\n' + yarn_t, sample, 'Gauge\n' + gauge_t, 'Needles\n' + need_t, 'Notions\n' + notions, 'Notes\n' + general,
          'Abbreviations\n' + '\n'.join(abbr_l), '1x1 twisted rib in the round\n' + rib, 'Japanese short rows\n' + jsr, "Judy's magic cast-on\n" + judy, 'Demo videos\n' + demo_t)

def step(title, text, charts=()):
    ids = [c['id'] for c in charts]
    return dict(id=uid(), title=title, text=text.strip(), chartId=ids[0] if ids else '', chartIds=ids, counterId='', done=False)
only = lambda i, t: f'Work this block only if you are making size {i}.\n\n' + t
steps = [
    step('Toe: cast on', toe_co[:rest_i].strip() + "\n\nJudy's magic cast-on\n" + judy),
    step('Toe: increases', toe_co[rest_i:].strip() + '\n' + toe_inc),
    step('Instep: start the colourwork', instep, [ch]),
    step('Gusset increases', g_a, [gch, ch]),
    step('Turn the heel: short rows', g_b + '\n\nJapanese short rows\n' + jsr, [ch]),
    step('Heel flap: row 1 (all sizes)', flap, [ch]),
    step('Heel flap from row 2: size 1 only', only(1, s1)), step('Heel flap from row 2: size 2 only', only(2, s2)), step('Heel flap from row 2: size 3 only', only(3, s3)),
    step('Back to the round (all sizes)', alls, [ch]),
    step('Leg', leg, [ch]),
    step('Cuff', cuff + '\n\n1x1 twisted rib in the round\n' + rib),
    step('Tubular bind-off', tubular),
    step('Finishing', fin),
    step('Second sock', 'Work the second sock the same way, from the toe. It has its own chart here, so the first sock keeps its place.', [ch2]),
]
pattern = '\n\n'.join(s['title'] + '\n' + s['text'] for s in steps[:-1])
for s in steps: assert 'zaneteknits /' not in s['text'] and s['text'], s['title']
p = project('Rhubarb and Custard Socks', CC, intro, pattern, steps, [ch, gch, ch2],
            [{'role': 'MC', 'name': '', 'hex': MC, 'yards': 0, 'need': yds[0]}, {'role': 'CC', 'name': '', 'hex': CC, 'yards': 0, 'need': yds[1]}],
            id='rhubarb-and-custard-socks', sizes=', '.join(SIZES), sizeIdx=1, yarn='Fingering', needles='2.25 to 2.5 mm (US 1 to 2) circular 40 to 60 cm, or DPNs', gauge='32 sts x 38 rows = 10 cm in colourwork, in the round, blocked',
            source='Rhubarb and Custard Socks (PDF)', credit='Rhubarb and Custard Socks by Zanete (zaneteknits), 2022 (purchased pattern, personal use only)', link='https://zaneteknits.com',
            notes='Changes from the PDF: (1) "7th (1st, 3rd) st" is written "st 7 (1, 3)" so the app can show only your size. (2) Gusset round 4 says "Chart B" in the PDF; there is only one chart, so it now says "Chart". (3) The PDF draws the chart twice (light and dark); both are the same fabric, so it is here once. The PDF notes mention leg increases, but the leg instructions have none.')
p['steps'][-1]['again'] = True                                      # counts the written work twice in the progress figures
for name, titles in [('Toe increase repeats', ['Toe: increases']), ('Gusset rounds', ['Gusset increases']), ('Heel flap repeats (rows 3 to 6)', ['Heel flap from row 2'])]:
    c = dict(id=uid(), name=name, count=0, target=0, linkTo=''); p['counters'].append(c)
    for s in p['steps']:
        if any(s['title'].startswith(t) for t in titles): s['counterId'] = c['id']
write(p, 'rhubarb-and-custard-socks.stitchy.json')

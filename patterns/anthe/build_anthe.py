#!/usr/bin/env python3
"""Build the Anthe shawl (Natasja Hornby, Moonstruck Knits) Stitchy project.
Mosaic charts: each chart row = RS row + WS row worked with one yarn; the other color's stitches are slipped.
"""
import json, re, time, random
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
SYM_CODE = {'': '.', 'p': 'p', 'k2tog': '/', 'ssk': '\\', 'cdd': '^', 'm1l': 'l', 'm1r': 'r', 'kfb': 'v', 'yo': 'o', 'sl': '-', 'bo': '_', 'ns': '#', 'dup': 'x', 'steek': ':', 'cut': '!',
            'ktbl': 'A', 'ptbl': 'B', 'mb': 'C', 'k3tog': 'D', 'sssk': 'E', 'p2tog': 'F', 'slf': 'G', 'c2b': 'H', 'c2f': 'I', 'c3b': 'J', 'c3f': 'K', 'c4b': 'L', 'c4f': 'M', 'c6b': 'N', 'c6f': 'O',
            'c8b': 'P', 'c8f': 'Q', 't4b': 'R', 't4f': 'S', 't3b': 'T', 't3f': 'U', 'm1': 'W', 'ssp': 'Y', 'cx': 'Z', 'm1rp': '1', 'm1lp': '2', 'co': '3'}
uid = lambda: ''.join(random.choice(B36) for _ in range(7)) + format(int(time.time()), 'x')[-4:]
pack = lambda rows: [''.join(B36[c[0]] + SYM_CODE[c[1]] for c in r) for r in rows]
PAL = [{'name': 'CC1 ochre', 'hex': '#D9A62B'}, {'name': 'CC2 black', 'hex': '#2B2B2B'}]

def mosaic_chart(name, data, box, extra_reps, start_sts):
    rows = data['rows']; bars = data['bars']; top = rows[0]
    f0, l0 = top['first'], top['last']; n = len(rows)
    app_rows = []; row_yarn = []
    # each chart row from the bottom (row 1) up; the triangle loses one cell per side per row going down
    specs = []
    for i in range(n - 1, -1, -1):           # i = index from the top; bottom chart row first
        first, last = f0 + i, l0 - i
        cells = rows[i]['cells'][first:last + 1]
        yarn = 1 if bars[i] else 0
        # expand the repeat box (absolute chart columns) so the row has the real stitch count
        b0, b1 = box[0] - first, box[1] - first
        cells = cells[:b0] + cells[b0:b1] * (extra_reps + 1) + cells[b1:]
        specs.append((cells, yarn))
    width = max(len(c) for c, _ in specs)
    for k, (cells, yarn) in enumerate(specs):
        pad = (width - len(cells)) // 2; padr = width - len(cells) - pad
        def conv(ws):
            out = [[0, 'ns']] * pad
            for j, c in enumerate(cells):
                col = 1 if c['dark'] else 0
                edge_l, edge_r = j == 0 or (j < 3 and c['glyph'] and j <= 2), j >= len(cells) - 3 and c['glyph']
                worked = col == yarn
                if c['glyph'] and (j == 2 or j == len(cells) - 3):  # the increase glyph is always the 3rd cell from each edge
                    sym = '' if ws else ('m1r' if j == 2 else 'm1l')
                elif not worked:
                    sym = 'slf' if ws else 'sl'
                else:
                    sym = ('p' if c['glyph'] else '') if ws else ''
                out.append([col, sym])
            return out + [[0, 'ns']] * padr
        app_rows.append(conv(False)); row_yarn.append(yarn)
        app_rows.append(conv(True)); row_yarn.append(yarn)
        if k == 0:
            live = len(cells) - 2
            print(f'  {name}: row 1 has {len(cells)} cells ({live} existing + incs), pattern says {start_sts}')
    c = dict(id=uid(), name=name, cols=width, rows=len(app_rows), inRound=False, rsFirst=True, topDown=False, repeatEvery=0, showPct=True,
             palette=PAL, markers=[], prog={'row': 1, 'st': 0}, packed=pack(app_rows), wsFlip=False, rowYarn=row_yarn,
             note='Mosaic: each chart row is a RS and a WS row with one yarn. Stitches of the other color are slipped purlwise (wyib on RS, wyif on WS). V = stockinette (purl on WS), plain = garter (knit on WS).')
    return c

band = json.load(open('band.json')); border = json.load(open('border.json'))
charts = [mosaic_chart('Mosaic Band (153 to 163 sts)', band, (12, 20), 17, 153),
          mosaic_chart('Mosaic Border (397 to 463 sts)', border, (37, 67), 12, 397)]
charts[0]['repeats'] = 2; charts[0]['repeat'] = 1  # the band is worked again in the repeat section
by = {c['name'].split(' (')[0]: c['id'] for c in charts}
counters = [dict(id=uid(), name='Row in current section', count=0, target=0, linkTo=''), dict(id=uid(), name='Stitches on needle', count=25, target=0, linkTo='')]
S = lambda title, text, chart='', counter='': dict(id=uid(), title=title, text=text, chartId=by.get(chart, ''), counterId=counter, done=False)
cnt = counters[0]['id']
# the pattern's instructions stay on this Mac: *.private.json is gitignored
TEXT = json.load(open('anthe_steps.private.json', encoding='utf8'))
steps = [
    S('Garter tab cast on', TEXT['garter-tab-cast-on'], '', cnt),
    S('First increases', TEXT['first-increases']),
    S('Hurdle Pattern, tier 1', TEXT['hurdle-pattern-tier-1'], '', cnt),
    S('Increases to shape the shawl', TEXT['increases-to-shape-the-shawl']),
    S('Hurdle Pattern, tier 2', TEXT['hurdle-pattern-tier-2'], '', cnt),
    S('Increases to shape the shawl', TEXT['increases-to-shape-the-shawl-2']),
    S('Slip Stitch Ribbon', TEXT['slip-stitch-ribbon'], '', cnt),
    S('Mosaic Band', TEXT['mosaic-band'], 'Mosaic Band'),
    S('After the band', TEXT['after-the-band'], '', cnt),
    S('Increases to shape the shawl', TEXT['increases-to-shape-the-shawl-3']),
    S('Repeat: ribbon, band, ribbon', TEXT['repeat-ribbon-band-ribbon'], 'Mosaic Band', cnt),
    S('Increases to shape the shawl', TEXT['increases-to-shape-the-shawl-4']),
    S('Border: ribbons before the mosaic', TEXT['border-ribbons-before-the-mosaic'], '', cnt),
    S('Mosaic Border', TEXT['mosaic-border'], 'Mosaic Border'),
    S('After the border', TEXT['after-the-border'], '', cnt),
    S('Picot bind off', TEXT['picot-bind-off']),
    S('Finishing', TEXT['finishing']),
]
pattern = open('anthe_text.txt').read()
pattern = re.sub(r'=+ PAGE \d+\n', '\n', pattern); pattern = re.sub(r'\n \n', '\n\n', pattern)
pattern = re.sub(r'(?<![.:;\n])\n(?!\n)', ' ', pattern); pattern = re.sub(r'[ \t]+', ' ', pattern).strip()
cut = pattern.find('GARTER TAB CAST ON')
intro, pattern = (pattern[:cut].strip(), pattern[cut:].strip()) if cut > 0 else ('', pattern)
for st in steps:
    if st['chartId']: st['chartIds'] = [st['chartId']]
project = dict(id='anthe-shawl', intro=intro, name='Anthe', color='#D98E00', status='planned', sizes='', sizeIdx=0, showAllSizes=False,
               yarn='Fingering: MC 500 m, CC1 385 m, CC2 330 m (sample: Jamieson\'s Spindrift)', needles='3.5 mm [US4] circular, 100 cm', gauge='Mosaic 20 sts x 52 rows; hurdle 20 sts x 36 rows = 10 cm, blocked',
               source='Natasja Hornby, Anthe (Moonstruck Knits, Oct 2020 v2)', notes='One size, 220 x 60 cm. Mosaic charts read from the PDF with mosaic_chart.py; repeat boxes expanded to the full stitch counts. Hurdle and ribbon sections are written rows (use the row counter).',
               pattern=pattern, created='2026-12-14', steps=steps, charts=charts, counters=counters)
json.dump({'projects': [project]}, open('anthe.stitchy.json', 'w'), separators=(',', ':'))
import os; print('wrote anthe.stitchy.json', round(os.path.getsize('anthe.stitchy.json') / 1024), 'KB;', [(c['cols'], c['rows']) for c in charts])

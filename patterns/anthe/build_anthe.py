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
steps = [
    S('Garter tab cast on', 'With MC, CO 3 sts. Work 38 rows in garter st (19 ridges). Next row (RS): turn 90 degrees clockwise, PU and k 19 sts (1 per ridge), turn 90 degrees clockwise, PU and k 3 sts in the CO edge; 25 sts. Next row (WS): k3, p to last 3 sts, k3.', '', cnt),
    S('First increases', 'Next row (RS): k3, (M1L, k1) to last 3 sts, M1R, k3; 45 sts.\nNext row (WS): k3, (k1, p1) to last 4 sts, k1, k3.\nNext row: k3, M1L, (p1, k1) to last 4 sts, p1, M1R, k3; 47 sts.\nNext row: k3, (p1, k1) to last 4 sts, p1, k3.'),
    S('Hurdle Pattern, tier 1', 'Row 1 (RS): k3, M1L, k to last 3 sts, M1R, k3; 49 sts.\nRow 2 (WS): k to end.\nRow 3: k3, M1L, (p1, k1) to last 4 sts, p1, M1R, k3; 51 sts.\nRow 4: k3, (p1, k1) to last 4 sts, p1, k3.\nRow 5: k3, M1pL, (k1, p1) to last 4 sts, k1, M1pR, k3; 53 sts.\nRow 6: k3, (k1, p1) to last 4 sts, k1, k3.', '', cnt),
    S('Increases to shape the shawl', 'Next row (RS): k3, M1L, k2, (k2, M1L, k1, M1L) to last 6 sts, k3, M1R, k3; 83 sts.\nNext row (WS): k to end.\nNext, work Row 3 to 6 of the Hurdle Pattern, tier 1; 87 sts.'),
    S('Hurdle Pattern, tier 2', 'Row 1 (RS): k3, M1L, k to last 3 sts, M1R, k3; 89 sts.\nRow 2 (WS): k to end.\nRow 3: k3, M1pL, (k1, p1) to last 4 sts, k1, M1pR, k3; 91 sts.\nRow 4: k3, (k1, p1) to last 4 sts, k1, k3.\nRow 5: k3, M1L, (p1, k1) to last 4 sts, p1, M1R, k3; 93 sts.\nRow 6: k3, (p1, k1) to last 4 sts, p1, k3.\nNext, work Row 1 to 6 of the Hurdle Pattern tier 1; 99 sts.', '', cnt),
    S('Increases to shape the shawl', 'Next row (RS): k3, M1L, (k1, M1L) three times, (k3, M1L) to last 9 sts, (k1, M1L) three times, k3, M1R, k3; 135 sts.\nNext row (WS): k to end.'),
    S('Slip Stitch Ribbon', 'Row 1 (RS): with CC1, k3, M1L, k to last 3 sts, M1R, k3; 137 sts.\nRow 2 (WS): k to end.\nRow 3: with CC2, k2, M1L, (sl1, k1) to last 3 sts, sl1, M1R, k2; 139 sts.\nRow 4: k3, (sl1, k1) to last 4 sts, sl1, k3. Break CC2.\nRows 5 and 6: repeat Rows 1 and 2; 141 sts.\nNext, with MC, work Row 1 to 4 of the Hurdle Pattern, tier 1; 145 sts.\nNext row (RS): k3, M1L, k to last 3 sts, M1R, k3; 147 sts. Next row (WS): k to end. Break MC.\nNext, work Row 1 to 6 of the Slip Stitch Ribbon; 153 sts. ==Do not break CC2.==', '', cnt),
    S('Mosaic Band', 'Work the Mosaic Band Chart; 163 sts. Each chart row is a RS row (right to left) and a WS row (left to right) with the yarn shown in the side bar; slip the other color purlwise (wyib on RS, wyif on WS). V = purl on WS, plain = knit on WS. The boxed 8 sts repeat 18 times across.', 'Mosaic Band'),
    S('After the band', 'Work Row 1 to 6 of the Slip Stitch Ribbon; 169 sts. Break CC2.\nWith MC, work Row 1 to 4 of the Hurdle Pattern, tier 1; 173 sts.\nNext row (RS): k3, M1L, k to last 3 sts, M1R, k3; 175 sts. Next row (WS): k to end.\nWork Row 1 to 6 of the Slip Stitch Ribbon; 181 sts. Break CC1 and CC2.\nWith MC, work Row 1 to 6 of the Hurdle Pattern tier 1 (187 sts), Row 1 to 6 of tier 2 (193 sts) and Row 1 to 6 of tier 1 once more (199 sts).', '', cnt),
    S('Increases to shape the shawl', 'Next row (RS): k3, M1L, k4, M1L, (k4, M1L, k3, M1L) to last 10 sts, k4, M1L, k3, M1R, k3; 255 sts.\nNext row (WS): k to end.'),
    S('Repeat: ribbon, band, ribbon', 'Work the directions from Slip Stitch Ribbon through the end of After the band once more (Slip Stitch Ribbon, Hurdle rows, ribbon, Mosaic Band, ribbon, Hurdle, ribbon, Hurdle tiers); 319 sts.', 'Mosaic Band', cnt),
    S('Increases to shape the shawl', 'Next row (RS): k3, M1L, k2, M1L, (k5, M1L, k6, M1L) to last 6 sts, k2, M1L, k1, M1R, k3; 379 sts.\nNext row (WS): k to end.'),
    S('Border: ribbons before the mosaic', 'Work Row 1 to 6 of the Slip Stitch Ribbon; 385 sts. Break CC2.\nWork Row 1 to 4 of the Hurdle Pattern, tier 1; 389 sts.\nNext row (RS): k3, M1L, k to last 3 sts, M1R, k3; 391 sts. Next row (WS): k to end. Break MC.\nWork Row 1 to 6 of the Slip Stitch Ribbon once more; 397 sts.', '', cnt),
    S('Mosaic Border', 'Work the Mosaic Border Chart; 463 sts. The boxed 30 sts repeat 13 times across. 33 chart rows = 66 knitted rows.', 'Mosaic Border'),
    S('After the border', 'Work Row 1 to 6 of the Slip Stitch Ribbon; 469 sts. Break CC2, attach MC.\nWork Row 1 to 4 of the Hurdle Pattern, tier 1; 473 sts.\nNext row (RS): k3, M1L, k to last 3 sts, M1R, k3; 475 sts. Next row (WS): k to end.\nWork Row 1 to 6 of the Slip Stitch Ribbon; 481 sts. Break CC1 and CC2.\nWork Row 1 to 4 of the Hurdle Pattern, tier 1; 485 sts.\nNext row (RS): k to end. Next row (WS): k to end.', '', cnt),
    S('Picot bind off', 'Step 1: CO 2 sts with a knitted cast on. Step 2: BO 7 sts. Step 3: slip the st on the RH needle back to the LH needle. Repeat Steps 1 to 3 until 1 st remains on the LH needle. Slip that st back to the LH needle, CO 2 sts and BO the 3 remaining sts for the last picot.'),
    S('Finishing', 'Weave in all ends. Wet block, preferably with blocking wires, to 220 cm [86.5 in] wingspan and 60 cm [23.5 in] deep.'),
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

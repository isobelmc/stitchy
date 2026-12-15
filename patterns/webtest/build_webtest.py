#!/usr/bin/env python3
"""Build Stitchy projects for the free web-test patterns: Berroco Cable Craze Block 9 (vector cable charts),
V&A 1940s jumper (written-only vintage), Berroco Jenny (written-only garter). Writes *.stitchy.json here."""
import json, re, sys, time, random, os
sys.path.insert(0, '..')
import pdfchart as P

B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
SYM_CODE = {'': '.', 'p': 'p', 'k2tog': '/', 'ssk': '\\', 'cdd': '^', 'm1l': 'l', 'm1r': 'r', 'kfb': 'v', 'yo': 'o', 'sl': '-', 'bo': '_', 'ns': '#', 'dup': 'x', 'steek': ':', 'cut': '!',
            'ktbl': 'A', 'ptbl': 'B', 'mb': 'C', 'k3tog': 'D', 'sssk': 'E', 'p2tog': 'F', 'slf': 'G', 'c2b': 'H', 'c2f': 'I', 'c3b': 'J', 'c3f': 'K', 'c4b': 'L', 'c4f': 'M', 'c6b': 'N', 'c6f': 'O',
            'c8b': 'P', 'c8f': 'Q', 't4b': 'R', 't4f': 'S', 't3b': 'T', 't3f': 'U', 'm1': 'W', 'ssp': 'Y', 'cx': 'Z', 'm1rp': '1', 'm1lp': '2', 'co': '3', 'etc': '~'}
uid = lambda: ''.join(random.choice(B36) for _ in range(7)) + format(int(time.time()), 'x')[-4:]
pack = lambda rows: [''.join(B36[c[0]] + SYM_CODE[c[1]] for c in r) for r in rows]

ROWSTART = r'(?:\d+(?:st|nd|rd|th) row|Rows? \d|Next row|Inc row|Dec row|Cast off|Change to)'
def clean_text(path, drop=(), headings=()):
    t = open(path).read()
    t = re.sub(r'=== PAGE \d+\n', '\n', t)
    t = re.sub(r'\n\d{1,2} ?\n', '\n', t)                 # bare page numbers
    for d in drop: t = t.replace(d, '')
    t = re.sub(r'[ \t]+\n', '\n', t)
    for h in headings: t = re.sub(r'(?m)^(' + re.escape(h) + r')', r'\n\n\1', t)   # headings start their own block
    t = re.sub(r'(?m)^(' + ROWSTART + r')', r'\n\1', t)        # rows start their own line
    t = re.sub(r'(?<!\n)\n(?!\n)', ' ', t)                  # join wrapped lines inside a block
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r' ?\n ?', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()

def steps_from_sections(text, headings, chart_for=None, counter=None):
    """split the pattern text at the given heading phrases (case-insensitive, start of block)"""
    out = []
    idx = []
    for h in headings:
        m = re.search(r'(?im)^\s*' + re.escape(h), text)
        if m: idx.append((m.start(), h))
    idx.sort()
    for i, (pos, h) in enumerate(idx):
        end = idx[i + 1][0] if i + 1 < len(idx) else len(text)
        body = text[pos:end].strip()
        body = re.sub(r'(?i)^' + re.escape(h) + r'[:.]?\s*', '', body).strip()
        out.append(dict(id=uid(), title=h.strip(':').title() if h.isupper() else h.strip(':'), text=body, chartId=(chart_for or {}).get(h, ''), counterId=counter or '', done=False))
    return out

def project(name, color, intro, pattern, steps, charts, yarns, **kw):
    p = dict(id=name.lower().replace(' ', '-'), name=name, color=color, status='planned', sizes=kw.get('sizes', ''), sizeIdx=0, showAllSizes=False,
             yarn='', credit=kw.get('credit', ''), link=kw.get('link', ''), needles=kw.get('needles', ''), gauge=kw.get('gauge', ''), source=kw.get('source', ''), notes=kw.get('notes', ''), intro=intro, pattern=pattern,
             created=time.strftime('%Y-%m-%d'), steps=steps, charts=charts, counters=[dict(id=uid(), name='Rows', count=0, target=0, linkTo='')], yarns=yarns)
    for s in p['steps']:
        if not s['counterId']: s['counterId'] = p['counters'][0]['id']
    return p

# ---------- Berroco Cable Craze Block 9 ----------
key = json.load(open('b9_key.json'))
def read_chart(png):
    a = P.load(png); cols, rows, cells, top, unk = P.classify(a, key)
    print(f'  {png}: {cols}x{rows}, {unk} unknown')
    return [[[0, '' if s == '?' else s] for s in row] for row in reversed(top)]
A = read_chart('b9_chartA.png'); B = read_chart('b9_chartB.png')
# chart B holds sts 87..44 (left), chart A sts 43..1 (right): one 87-stitch row
rows = [B[i] + A[i] for i in range(len(A))]
b9 = dict(id=uid(), name='Block 9 pattern (87 sts, rows 1-21)', cols=len(rows[0]), rows=len(rows), inRound=False, rsFirst=False, topDown=False, repeatEvery=0, showPct=False,
          palette=[{'name': 'C1', 'hex': '#6B2E3A'}], markers=[{'row': 12, 'label': 'repeat starts here (rows 12-21, 9 more times)'}], prog={'row': 1, 'st': 0}, packed=pack(rows), wsFlip=True,
          repeats=10, repeat=1, repeatFrom=12, key=[{'term': '2/2 LC', 'sym': 'c4f', 'desc': 'sl 2 to cn, hold in FRONT, k2, k2 from cn'}, {'term': '2/2 RC', 'sym': 'c4b', 'desc': 'sl 2 to cn, hold in BACK, k2, k2 from cn'}],
          note='Charts A and B joined into one 87-st row. Row 1 is a WS row (odd rows are WS, read left to right). Work rows 1-21 once, then rows 12-21 nine more times.')
t = clean_text('b9_text.txt', drop=['patternsupport@berroco.com', 'BERROCO.COM'])
intro_end = t.find('INSTRUCTIONS')
b9_intro, b9_pat = t[:intro_end].strip(), t[intro_end:].strip()
b9_steps = [dict(id=uid(), title='Cast on', text='With C1, cast on 87 sts.', chartId='', counterId='', done=False),
            dict(id=uid(), title='Block 9 pattern', text='Beginning on a WS row, work Rows 1 to 21 of the Block 9 Pattern once, then repeat Rows 12 to 21 nine times. Chart B is the left half of the row (sts 87 to 44), Chart A the right half (sts 43 to 1); the app joins them.', chartId=b9['id'], chartIds=[b9['id']], counterId='', done=False),
            dict(id=uid(), title='Bind off', text='Bind off purlwise on the next RS row.', chartId='', counterId='', done=False),
            dict(id=uid(), title='Finishing', text='Weave in all ends and block as desired.', chartId='', counterId='', done=False)]
pb9 = project('Berroco Cable Craze Block 9', '#6B2E3A', b9_intro, b9_pat, b9_steps, [b9], [{'role': 'C1', 'name': '', 'hex': '#6B2E3A', 'yards': 0}],
              source='Berroco Design Team, Cable Craze Blanket Block Nine (free pattern)', credit='Cable Craze Blanket: Block Nine by the Berroco Design Team, Berroco (free pattern, personal use only)', link='https://www.berroco.com/patterns/cable-craze-blanket-block-nine', gauge='', notes='Vector-drawn PDF chart read by rasterizing the page and matching the key glyphs.')
json.dump({'projects': [pb9]}, open('berroco-block9.stitchy.json', 'w'), separators=(',', ':'))

# ---------- V&A "off-duty" jumper, 1940s ----------
heads = ['To work the back', 'To shape the armholes', 'To slope the shoulders', 'The neck band', 'The front', 'The left front shoulder', 'The right front shoulder', 'The front neck band', 'The sleeves', 'The shoulder pads', 'The crochet buttons', 'To make up the jumper']
t = clean_text('vam_text.txt', headings=heads)
cut = t.find('To work the back')
vam_intro, vam_pat = t[:cut].strip(), t[cut:].strip()
vam_steps = steps_from_sections(vam_pat, heads)
pvam = project('Off-duty jumper (1940s)', '#587291', vam_intro, vam_pat, vam_steps, [], [{'role': 'MC', 'name': "Copley's Excelsior 2-ply Shetland", 'hex': '#A8B8C8', 'yards': 0}],
               source='V&A, 1940s knitting patterns (free)', credit='"When you are off-duty" jumper, 1940s pattern republished by the Victoria and Albert Museum (free, personal use only)', link='https://www.vam.ac.uk/articles/1940s-knitting-patterns', needles='No. 13 and No. 11 (UK), 2.25 mm and 3 mm', gauge='one 10-st pattern repeat to 1.25 in with No. 11 needles',
               notes='Written-only vintage pattern. Rows are "1st row", "3rd row"; m.1 = yarn over; sl.1, k.1, p.s.s.o. = skp. The app normalizes this notation.')
json.dump({'projects': [pvam]}, open('vam-jumper.stitchy.json', 'w'), separators=(',', ':'))

# ---------- Berroco Jenny potholder ----------
jh = ['Center Square', '2nd Section', '3rd Section', '4th Section', '5th Section', 'FINISHING']
t = clean_text('jenny_text.txt', drop=['www.berroco.com', 'patternsupport@berroco.com'], headings=jh)
cut = t.find('POTHOLDER')
j_intro, j_pat = t[:cut].strip(), t[cut:].strip()
j_steps = steps_from_sections(j_pat, jh)
j_steps[-1]['text'] = 'Weave in ends.'   # drop the diagram labels that follow
pj = project('Berroco Jenny potholder', '#C8724F', j_intro, j_pat, j_steps, [], [{'role': 'MC', 'name': '', 'hex': '#A67C52', 'yards': 0}, {'role': 'CC', 'name': '', 'hex': '#7B6BA8', 'yards': 0}],
             source='Berroco Jenny (free pattern)', credit='Jenny by Amy Christoffers, Berroco (free pattern, personal use only)', link='https://www.berroco.com/patterns/jenny', notes='Written-only garter stitch piece, five sections picked up in turn.')
json.dump({'projects': [pj]}, open('jenny.stitchy.json', 'w'), separators=(',', ':'))
for f in ['berroco-block9', 'vam-jumper', 'jenny']:
    print(f, round(os.path.getsize(f + '.stitchy.json') / 1024), 'KB')

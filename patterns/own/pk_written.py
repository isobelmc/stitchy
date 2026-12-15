"""Shared helpers for written-only PetiteKnit PDFs: text cleaning, heading split, step sub-splitting, project shell.
Pattern text is read from the gitignored <slug>_text.txt; nothing from the PDF is embedded here."""
import re, time, random, json, os

B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
uid = lambda: ''.join(random.choice(B36) for _ in range(7)) + format(int(time.time()), 'x')[-4:]
ROWSTART = r'(?:Rows? \d|Rounds? \d|Rnds? \d|Row \d|Next row|Dec row|Inc row)'
SUBSTEP = r'(?:Now |Change to |Continue |Pick up and knit|Join |Break the yarn|Work the other|Work the second|Place the|Then |Purl to end|Knit across 1 round|Work in the round|Work straight|Work back and forth|Divide |Fold |Using |Sew |Weave in)'


def clean(path, headings):
    t = open(path).read()
    t = re.sub(r'=== PAGE \d+\n', '\n', t)
    t = re.sub(r'\n\s*\d{1,2}\s*\n', '\n', t)                       # bare page numbers
    t = re.sub(r'_{10,}\s*\n', '\n', t)
    t = re.sub(r'[ \t]+\n', '\n', t)
    for h in headings: t = re.sub(r'(?m)^(' + re.escape(h) + r')\s*$', r'\n\n\1\n', t)
    t = re.sub(r'(?m)^(' + ROWSTART + r')', r'\n\1', t)             # rows start their own line
    t = re.sub(r'(?m)^(' + SUBSTEP + r')', r'\n\1', t)              # sub-steps start their own paragraph
    t = re.sub(r':\n(?=[A-Z*(])', ': ', t)                         # "Row 1 (RS):\nKnit" -> one line
    t = re.sub(r'(?<!\n)\n(?!\n)', ' ', t)                          # join wrapped lines
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r' ?\n ?', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()


def sections(text, headings):
    """[(heading, body)] in document order; text before the first heading is returned under ''"""
    idx = []
    for h in headings:
        m = re.search(r'(?m)^' + re.escape(h) + r'\s*$', text)
        if m: idx.append((m.start(), m.end(), h))
    idx.sort()
    out = []
    if idx and idx[0][0] > 0: out.append(('', text[:idx[0][0]].strip()))
    for i, (s, e, h) in enumerate(idx):
        end = idx[i + 1][0] if i + 1 < len(idx) else len(text)
        out.append((h, text[e:end].strip()))
    return out


def substeps(title, body, maxlen=900):
    """split a long section into steps at sub-step paragraphs; each step keeps its rows together"""
    paras = [p for p in body.split('\n\n') if p.strip()]
    steps = []; cur = []; curlen = 0
    def flush():
        if cur: steps.append('\n'.join(cur))
    for p in paras:
        starts_sub = re.match(SUBSTEP, p) is not None
        is_row = re.match(ROWSTART, p) is not None
        if cur and starts_sub and not is_row and curlen > 250:
            flush(); cur = []; curlen = 0
        cur.append(p); curlen += len(p)
        if curlen > maxlen and not is_row:
            flush(); cur = []; curlen = 0
    flush()
    out = []
    for i, s in enumerate(steps):
        first = re.sub(r'\s*\(?see video.*$', '', s.split('\n')[0])
        short = first if len(first) <= 44 else first[:44].rsplit(' ', 1)[0] + '…'
        t = title if len(steps) == 1 else f'{title}: {short[0].lower() + short[1:]}'
        out.append(dict(id=uid(), title=t, text=s, chartId='', chartIds=[], counterId='', done=False))
    return out


def project(slug, name, color, sizes, stock, intro, pattern, steps, yarns, credit, link, **kw):
    counters = [dict(id=uid(), name='Rows', count=0, target=0, linkTo='')]
    for s in steps:
        if not s['counterId']: s['counterId'] = counters[0]['id']
    p = dict(id=slug, name=name, color=color, status='planned', sizes=', '.join(sizes), sizeIdx=stock, showAllSizes=False,
             yarn=kw.get('yarn', ''), weight=kw.get('weight', ''), needles=kw.get('needles', ''), gauge=kw.get('gauge', ''), source=kw.get('source', ''),
             credit=credit, link=link, notes=kw.get('notes', ''), intro=intro, pattern=pattern, created=time.strftime('%Y-%m-%d'),
             steps=steps, charts=kw.get('charts', []), counters=counters, yarns=yarns)
    return p


def write(p, out):
    json.dump({'projects': [p]}, open(out, 'w'), separators=(',', ':'))
    print('wrote', out, round(os.path.getsize(out) / 1024), 'KB;', len(p['charts']), 'charts', len(p['steps']), 'steps; sizes', p['sizes'], 'stock', p['sizeIdx'])

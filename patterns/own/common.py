"""Shared helpers for the own-pattern builders (copied from webtest/build_webtest.py so each builder stays short)."""
import json, re, time, random, os
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
SYM_CODE = {'': '.', 'p': 'p', 'k2tog': '/', 'ssk': '\\', 'cdd': '^', 'm1l': 'l', 'm1r': 'r', 'kfb': 'v', 'yo': 'o', 'sl': '-', 'bo': '_', 'ns': '#', 'dup': 'x', 'steek': ':', 'cut': '!',
            'ktbl': 'A', 'ptbl': 'B', 'mb': 'C', 'k3tog': 'D', 'sssk': 'E', 'p2tog': 'F', 'slf': 'G', 'c2b': 'H', 'c2f': 'I', 'c3b': 'J', 'c3f': 'K', 'c4b': 'L', 'c4f': 'M', 'c6b': 'N', 'c6f': 'O',
            'c8b': 'P', 'c8f': 'Q', 't4b': 'R', 't4f': 'S', 't3b': 'T', 't3f': 'U', 'm1': 'W', 'ssp': 'Y', 'cx': 'Z', 'm1rp': '1', 'm1lp': '2', 'co': '3', 'etc': '~'}
uid = lambda: ''.join(random.choice(B36) for _ in range(7)) + format(int(time.time()), 'x')[-4:]
def pack(rows):
    return [''.join(B36[c[0]] + SYM_CODE[c[1]] for c in r) for r in rows]

ROWSTART = r'(?:\d+(?:st|nd|rd|th) row|Rows? \d|Rounds? \d|Rnds? \d|Next row|Next rnd|Next round|Inc row|Dec row|Cast off|Change to)'
def clean_text(path, drop=(), headings=(), footer=None):
    t = open(path).read()
    t = re.sub(r'=== PAGE \d+\n', '\n', t)
    if footer: t = re.sub(footer, '\n', t)
    t = re.sub(r'\n\d{1,2} ?\n', '\n', t)                 # bare page numbers
    for d in drop: t = t.replace(d, '')
    t = re.sub(r'[ \t]+\n', '\n', t)
    for h in headings:
        t = re.sub(r'(?m)^(' + re.escape(h) + r')[ \t]*\n', r'\1\n\n', t)   # a heading alone on its line keeps its break
        t = re.sub(r'(?m)^(' + re.escape(h) + r')', r'\n\n\1', t)
    t = re.sub(r'(?m)^(' + ROWSTART + r')', r'\n\1', t)
    t = re.sub(r'(?<!\n)\n(?!\n)', ' ', t)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r' ?\n ?', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()

def steps_from_sections(text, headings, chart_for=None, counter=None, all_matches=False, strip=True):
    """split the pattern text at the heading phrases; a heading may map to a chart id (or list) via chart_for"""
    idx = []
    for h in headings:
        for m in re.finditer(r'(?im)^\s*' + re.escape(h), text):
            idx.append((m.start(), h))
            if not all_matches: break
    idx.sort()
    out = []
    for i, (pos, h) in enumerate(idx):
        end = idx[i + 1][0] if i + 1 < len(idx) else len(text)
        body = text[pos:end].strip()
        if strip: body = re.sub(r'(?i)^' + re.escape(h) + r'[:.]?\s*', '', body).strip()
        ch = (chart_for or {}).get(h, '')
        st = dict(id=uid(), title=h.strip(':').title() if h.isupper() else h.strip(':'), text=body, chartId=ch if isinstance(ch, str) else ch[0], counterId=counter or '', done=False)
        if isinstance(ch, list): st['chartIds'] = ch
        out.append(st)
    return out

def project(name, color, intro, pattern, steps, charts, yarns, **kw):
    p = dict(id=kw.get('id') or name.lower().replace(' ', '-'), name=name, color=color, status='planned', sizes=kw.get('sizes', ''), sizeIdx=kw.get('sizeIdx', 0), showAllSizes=False,
             yarn=kw.get('yarn', ''), credit=kw.get('credit', ''), link=kw.get('link', ''), needles=kw.get('needles', ''), gauge=kw.get('gauge', ''), source=kw.get('source', ''), notes=kw.get('notes', ''), intro=intro, pattern=pattern,
             created=time.strftime('%Y-%m-%d'), steps=steps, charts=charts, counters=[dict(id=uid(), name='Rows', count=0, target=0, linkTo='')], yarns=yarns)
    for s in p['steps']:
        if not s['counterId']: s['counterId'] = p['counters'][0]['id']
    return p

def write(p, path):
    json.dump({'projects': [p]}, open(path, 'w'), separators=(',', ':'))
    print('wrote', path, round(os.path.getsize(path) / 1024), 'KB;', len(p['charts']), 'charts', len(p['steps']), 'steps; sizes', p['sizes'])

def chart(name, rows, palette, **kw):
    c = dict(id=uid(), name=name, cols=len(rows[0]), rows=len(rows), inRound=kw.get('inRound', False), rsFirst=kw.get('rsFirst', True), topDown=kw.get('topDown', False), wsFlip=kw.get('wsFlip', True),
             repeatEvery=kw.get('repeatEvery', 0), repeatOffset=kw.get('repeatOffset', 0), rowRepeat=kw.get('rowRepeat', 0), showPct=kw.get('showPct', True), palette=palette, markers=kw.get('markers', []),
             prog={'row': 1, 'st': 0}, packed=pack(rows), repeats=kw.get('repeats', 1), repeat=1, repeatFrom=kw.get('repeatFrom', 1), note=kw.get('note', ''))
    if kw.get('key'): c['key'] = kw['key']
    return c

SIZE_FIELDS = ['cols', 'rows', 'repeats', 'repeat', 'repeatFrom', 'repeatEvery', 'repeatOffset', 'rowRepeat', 'markers', 'note', 'inRound', 'rsFirst', 'topDown', 'wsFlip']
def size_variant(rows, **kw):
    """one bySize entry: every size-dependent field is written so switching sizes never leaves a stale value"""
    v = dict(packed=pack(rows), cols=len(rows[0]), rows=len(rows), repeats=kw.get('repeats', 1), repeat=1, repeatFrom=kw.get('repeatFrom', 1), repeatEvery=kw.get('repeatEvery', 0), repeatOffset=kw.get('repeatOffset', 0),
             rowRepeat=kw.get('rowRepeat', 0), markers=kw.get('markers', []), note=kw.get('note', ''), inRound=kw.get('inRound', False), rsFirst=kw.get('rsFirst', True), topDown=kw.get('topDown', False), wsFlip=kw.get('wsFlip', True))
    return v

def comma_sizes_to_groups(text, n):
    """'84, 94, 102, ... (9 numbers)' -> '84 (94, 102, ...)' so the app's size filter recognises plain comma lists"""
    num = r'\d+(?:[.,]\d+)?'
    pat = re.compile(r'(?<![\d(,])(' + num + r')(?:,\s*(' + num + r')){' + str(n - 1) + r'}(?![,\d])')
    def rep(m):
        vals = re.findall(num, m.group(0))
        if len(vals) != n: return m.group(0)
        return vals[0] + ' (' + ', '.join(vals[1:]) + ')'
    return pat.sub(rep, text)

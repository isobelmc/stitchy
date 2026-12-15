#!/usr/bin/env python3
"""Shared helpers for building Stitchy projects from extracted PDF text (written-only patterns).
Pattern text never lives in the build scripts: they read the gitignored <slug>_text.txt next to them."""
import json, re, time, random, os

B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
uid = lambda: ''.join(random.choice(B36) for _ in range(7)) + format(int(time.time()), 'x')[-4:]

ROWSTART = r'(?:\d+(?:st|nd|rd|th)(?:\s*[–-]\s*\d+(?:st|nd|rd|th))? (?:rows?|rnds?)|Rows? \d|Rnds? \d|Rounds? \d|Next (?:row|rnd|round)|Inc row|Dec row|Set-?up (?:row|rnd|round)|Cast off|Change to|Work rows?|Work rnds?|Work rounds?|Repeat rows?|Repeat rnds?|Now you have|You have now|You now have|Sizes? [\dXSML])'

def clean_text(path, drop=(), headings=(), page_numbers=True, bullets=False, footer=None, starts=''):
    """starts: extra regex alternatives (pattern-specific sub-headings) that must begin their own line before wraps are joined"""
    t = open(path).read()
    t = re.sub(r'=== PAGE \d+\n', '\n', t)
    if footer: t = re.sub(footer, '', t)
    if page_numbers: t = re.sub(r'\n\d{1,2} ?\n', '\n', t)              # bare page numbers
    for d in drop: t = t.replace(d, '')
    if bullets:
        t = re.sub(r'\n[•○●] ?\n', '\n\n', t)                            # bullet glyph on its own line
        t = re.sub(r'\n[o○] (?=\S)', '\n\n', t)                          # sub-bullets
    t = re.sub(r'[ \t]+\n', '\n', t)
    for h in headings: t = re.sub(r'(?m)^(' + re.escape(h) + r')[ \t]*$', r'\n\n\1\n', t)   # headings become their own block
    rs = ROWSTART + (('|' + starts) if starts else '')
    t = re.sub(r'(?m)^(' + rs + r')', r'\n\1', t)                  # rows start their own line
    t = re.sub(r'(?<!\n)\n(?!\n)', ' ', t)                               # join wrapped lines inside a block
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r' ?\n ?', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()

def steps_from_sections(text, headings, titles=None):
    """split at the heading phrases (each must sit at the start of a line); titles maps heading -> display title"""
    idx = []
    for h in headings:
        m = re.search(r'(?im)^' + re.escape(h) + r'[ \t]*$', text)
        if m: idx.append((m.start(), h))
        else: print('  heading not found:', h)
    idx.sort()
    out = []
    for i, (pos, h) in enumerate(idx):
        end = idx[i + 1][0] if i + 1 < len(idx) else len(text)
        body = text[pos:end].strip()
        body = re.sub(r'(?i)^' + re.escape(h) + r'[:.]?\s*', '', body).strip()
        title = (titles or {}).get(h) or (h.title() if h.isupper() else h.strip(':.'))
        out.append(dict(id=uid(), title=title, text=body, chartId='', counterId='', done=False))
    return out

def project(name, color, intro, pattern, steps, yarns, sizes='', size_idx=0, **kw):
    pid = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    p = dict(id=pid, name=name, color=color, status='planned', sizes=sizes, sizeIdx=size_idx, showAllSizes=False,
             yarn=kw.get('yarn', ''), credit=kw.get('credit', ''), link=kw.get('link', ''), needles=kw.get('needles', ''), gauge=kw.get('gauge', ''),
             source=kw.get('source', ''), notes=kw.get('notes', ''), intro=intro, pattern=pattern, created=time.strftime('%Y-%m-%d'),
             steps=steps, charts=[], counters=[dict(id=uid(), name='Rows', count=0, target=0, linkTo='')], yarns=yarns)
    for s in p['steps']:
        if not s['counterId']: s['counterId'] = p['counters'][0]['id']
    return p

def write(p, slug):
    out = f'{slug}.stitchy.json'
    json.dump({'projects': [p]}, open(out, 'w'), separators=(',', ':'))
    print(f'wrote {out} {round(os.path.getsize(out)/1024)} KB, {len(p["steps"])} steps, sizes {p["sizes"]!r} idx {p["sizeIdx"]}')
    for s in p['steps']: print('   ', s['title'], '|', len(s['text']), 'chars')

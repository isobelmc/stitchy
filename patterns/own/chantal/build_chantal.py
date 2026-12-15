#!/usr/bin/env python3
import sys, re; sys.path.insert(0, '..'); from build_lib import *
H = ['YOKE', 'BODY', 'SLEEVES', 'NECKLINE', 'FINISHING']
t = clean_text('chantal_text.txt', headings=H, starts=r'For sizes [^\n]*:|Note: |You have:|\d x \d')
t = re.sub(r'\n{3,}', '\n\n', t)
cut = t.index('\nYOKE\n')
intro, pat = t[:cut].strip(), t[cut:].strip()
pat = pat.split('\nReselling or distributing')[0].strip()
steps = steps_from_sections(pat, H)
p = project('Chantal Sweater V-neck', '#5B7F9E', intro, pat, steps, [{'role': 'MC', 'name': 'Cashmere Klassik, Gepard Garn', 'hex': '#8FA8BD', 'yards': 0}],
            sizes='XS, S, M, L, XL, 2XL, 3XL', size_idx=2,
            credit='Chantal Sweater V-neck (v1.06) by Moreca Knit (purchased pattern)', link='https://morecaknit.com',
            needles='4.5 mm (US 7) circular 40/60/80 cm; 3 mm (US 2.5) for rib', gauge='26 sts x 40 rows = 10 cm in slip stitch pattern on 4.5 mm', yarn='Cashmere Klassik (25 g = 105 m)',
            notes='Sizes written with slashes: 91/93/93/95/99/101/101 sts.')
write(p, 'chantal')

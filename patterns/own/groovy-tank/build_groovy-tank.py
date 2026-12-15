#!/usr/bin/env python3
import sys, re; sys.path.insert(0, '..'); from build_lib import *
H = ['Body', 'Bust', 'Armholes & Neck Detailing', 'Right side of neckline', 'Strap', 'Left side of neckline', 'Finishing', 'Stitch Count Reference Guide']
t = clean_text('groovy-tank_text.txt', headings=H, footer=r'© Emma Jaeger 2025\. For personal use only and may not be distributed\. ?\n| +#GroovyTank ?\n', starts=r'Sizes? [^\n]{0,14} only|All Sizes|Neckline section \d|Notes? about |Strap decrease round|Setup round')
t = re.sub(r'\n{3,}', '\n\n', t)
cut = t.index('\nBody\n')
intro, pat = t[:cut].strip(), t[cut:].strip()
steps = steps_from_sections(pat, H)
p = project('Groovy Tank', '#7B4FA8', intro, pat, steps, [{'role': 'MC', 'name': 'fingering (Hedgehog Fibres Sock or similar)', 'hex': '#6A3FA0', 'yards': 0}],
            sizes='1, 2, 3, 4, 5, 6, 7, 8, 9, 10', size_idx=3,
            credit='Groovy Tank by Emma Jaeger, Midsummer Knits (purchased pattern)', link='https://www.midsummerknits.com',
            needles='US 1 (2.25 mm) circular', gauge='40 sts x 48 rows = 4 in in 2x2 rib unstretched (30 sts slightly stretched)', yarn='fingering',
            notes='Sizes written as 1 (2, 3, 4) (5, 6, 7) (8, 9, 10). Rows are called Rounds even when worked flat after the neckline split.')
write(p, 'groovy-tank')

#!/usr/bin/env python3
import sys, re; sys.path.insert(0, '..'); from build_lib import *
H = ['BACK', 'RIGHT FRONT', 'LEFT FRONT', 'BODY', 'FRONT EDGE AND RIBBON', 'Front edge', 'Bottom edge of the cardigan.', 'Right ribbon', 'Left ribbon', 'SLEEVES', 'FINISHING']
t = clean_text('levitate-wrap_text.txt', headings=H, starts=r'NOTE! |TIP! |Work as follows:|Continue as follows:|Now |Repeat (?:the following|1st)|Pick up and knit|Break the yarn|Your (?:work|sleeve) now|Join (?:in|to)|Purl 1 r|Finish with|Then, |Begin (?:with|by|picking)|All stitches|Work \d+ rnds|Purl 1 rnd|First, |K2tog tbl a total')
t = re.sub(r'\n{3,}', '\n\n', t)
cut = t.index('BEGIN YOUR WORK HERE')
intro, pat = t[:cut].strip(), t[cut + len('BEGIN YOUR WORK HERE'):].strip()
pat = pat.split('\nMy Favourite Things Knitwear ©')[0].strip()
steps = steps_from_sections(pat, H, titles={'FRONT EDGE AND RIBBON': 'Front edge and ribbon (about)', 'Bottom edge of the cardigan.': 'Bottom edge of the cardigan'})
p = project('Levitate Wrap', '#A8A090', intro, pat, steps,
            [{'role': 'MC', 'name': 'Isager Eco Soft + Trio 1 held together', 'hex': '#CFC6B4', 'yards': 0}],
            sizes='XS, S, M, L, XL, 2XL, 3XL, 4XL', size_idx=2,
            credit='Levitate Wrap by My Favourite Things Knitwear (purchased pattern)', link='https://www.myfavouritethings-knitwear.com',
            needles='6 mm (US 10), 5 mm (US 8), 4 mm (US 6) circulars', gauge='15 sts x 22 rows = 10 cm in stocking stitch on 6 mm', yarn='Eco Soft + Trio 1, two strands held',
            notes='Eight sizes XS (S) M (L) XL (2XL) 3XL (4XL). Stock size M; change it on the Project page.')
write(p, 'levitate-wrap')

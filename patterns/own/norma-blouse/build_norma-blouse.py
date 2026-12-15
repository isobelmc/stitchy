#!/usr/bin/env python3
import sys, re; sys.path.insert(0, '..'); from build_lib import *
H = ['BACK', 'LEFT SHOULDER', 'RIGHT SHOULDER', 'YOKE', 'BODY', 'SLEEVES', 'NECK', 'FINISHING']
t = clean_text('norma-blouse_text.txt', headings=H, starts=r'Sizes [^\n]{0,24}:?$|Neckline increases$|XS-S, 4XL-5XL$|M-3XL$|(?:XS|S|M|L|XL|2XL|3XL|4XL|5XL)(?: ?[–-] ?(?:S|L|XL|2XL|3XL|4XL|5XL))?: Work|In sizes |NOTE! |TIP! |Continue with|Begin with|Pick up and knit|Now, |Break the yarn|The sts are divided|Work in ribbing|Work \*k1')
t = re.sub(r'\n{3,}', '\n\n', t)
cut = t.index('BEGIN YOUR WORK HERE')
intro, pat = t[:cut].strip(), t[cut + len('BEGIN YOUR WORK HERE'):].strip()
pat = pat.split('\nMy Favourite Things Knitwear ©')[0].strip()
steps = steps_from_sections(pat, H)
p = project('Norma Blouse', '#2F6B5E', intro, pat, steps,
            [{'role': 'A', 'name': 'Tvinni + Silk Mohair (Isager)', 'hex': '#E8E2D6', 'yards': 0}, {'role': 'B', 'name': 'Tvinni + Soft Silk Mohair (Isager)', 'hex': '#2B2B2B', 'yards': 0}, {'role': 'C', 'name': 'Tvinni + Soft Silk Mohair (Isager)', 'hex': '#9A7B5A', 'yards': 0}],
            sizes='XS, S, M, L, XL, 2XL, 3XL, 4XL, 5XL', size_idx=4,
            credit='Norma Blouse by My Favourite Things Knitwear (purchased pattern)', link='https://www.myfavouritethings-knitwear.com',
            needles='4 mm (US 6), 3 mm (US 2.5), 2.5 mm (US 1.5) circulars', gauge='20 sts x 27 rows = 10 cm in stocking stitch on 4 mm', yarn='3 strands held: 2 x Tvinni + 1 x Silk Mohair',
            notes='Nine sizes written as XS (S) M (L) XL (2XL) 3XL (4XL) 5XL, so every group ends on a bare number. Rows and rounds are written 1st row / 1st rnd. Stripe sequence rnds 1 to 20 repeats; the start round varies by size.')
write(p, 'norma-blouse')

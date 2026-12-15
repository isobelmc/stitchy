#!/usr/bin/env python3
import sys, re; sys.path.insert(0, '..'); from build_lib import *
H = ['Front left triangle', 'Front right triangle', 'Join the front', 'Back right triangle (see schematic below)', 'Back left triangle (see schematic below)', 'Join the back', 'Body', 'Neckline Edging', 'Armhole Edging', 'Finish']
t = clean_text('home-camisole_text.txt', headings=H)
t = t.replace('\nPATTERN\n', '\n\nPATTERN\n\n')
cut = t.index('PATTERN\n')
intro, pat = t[:cut].strip(), t[cut + len('PATTERN'):].strip()
pat = pat.split('\nThis pattern remains property')[0].strip()
steps = steps_from_sections(pat, H, titles={'Back right triangle (see schematic below)': 'Back right triangle', 'Back left triangle (see schematic below)': 'Back left triangle'})
p = project('Home Camisole', '#B88A6A', intro, pat, steps, [{'role': 'MC', 'name': 'Cardiff Cashmere Classic', 'hex': '#D9C7B8', 'yards': 0}],
            sizes='XXS, XS, S, M, L, XL, 2XL, 3XL, 4XL, 5XL', size_idx=6,
            credit='Home Camisole by Sabina Harnage, Caidree (purchased pattern)', link='https://www.caidree.com',
            needles='US 6 (4.0 mm) 24 in circular; US 4 (3.5 mm) for i-cord', gauge='22 sts x 32 rows = 10 cm in stockinette', yarn='light DK',
            notes='Sizes written as XXS, (XS), S, (M), L, (XL), 2XL, (3XL), 4XL, (5XL): a comma list where every second size sits in brackets.')
write(p, 'home-camisole')

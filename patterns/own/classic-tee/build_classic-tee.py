#!/usr/bin/env python3
"""The Classic Tee (Darling Jadore): one pattern part per page (pages 8 to 14), decorative images ignored."""
import sys, re, json; sys.path.insert(0, '..'); from build_lib import *
raw = open('classic-tee_text.txt').read()
pages = re.split(r'=== PAGE \d+\n', raw)[1:]
def clean_page(s):
    s = re.sub(r'\n(?:PATTERN|NOTES) ?\n(?:PT\. \d ?\n)?', '\n', s)
    s = re.sub(r'\nPT\. \d ?\n', '\n', s)
    s = re.sub(r'\n\d{1,2} ?\n', '\n', s)
    s = re.sub(r'\n[•] ?\n', '\n\n', s)
    s = re.sub(r'\no (?=\S)', '\n\n', s)
    s = re.sub(r'[ \t]+\n', '\n', s)
    for h in ['COLLAR / NECK', 'GERMAN SHORT ROWS', 'YOKE / RAGLAN INCREASES', 'SLEEVE DIVISION + BODY', 'BOTTOM RIBBING', 'SLEEVES', 'BLOCKING, CARE, + OTHER NOTES', 'SIZING TIP', 'SIZING + DIMENSIONS', 'METHOD + OTHER', 'GAUGE', 'SUPPLIES', 'RECOMMENDED BUT NOT REQUIRED', 'ABBREVIATIONS + STITCH GLOSSARY: 1/2', 'ABBREVIATIONS + STITCH GLOSSARY: 2/2']:
        s = re.sub(r'(?m)^' + re.escape(h) + r' ?$\n?', '\n', s)
    s = re.sub(r'(?m)^(' + ROWSTART + r'|(?:Neck|Yoke|Sleeves?(?: Cuff)?|Bottom Ribbing) Rnds? \d[^:]*:|Sleeve Division \+ Body Step \d:|Sleeves Setup:|Setup:|Step \d|Next:)', r'\n\1', s)
    s = re.sub(r'(?<!\n)\n(?!\n)', ' ', s)
    s = re.sub(r'[ \t]+', ' ', s); s = re.sub(r' ?\n ?', '\n', s); s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()
intro = '\n\n'.join(clean_page(p) for p in pages[1:7])
parts = [('Collar / neck', 7), ('German short rows', 8), ('Yoke / raglan increases', 9), ('Sleeve division + body', 10), ('Bottom ribbing', 11), ('Sleeves', 12), ('Blocking, care and other notes', 13)]
steps = []
for title, i in parts:
    body = clean_page(pages[i])
    for h in ['COLLAR / NECK', 'GERMAN SHORT ROWS', 'YOKE / RAGLAN INCREASES', 'SLEEVE DIVISION + BODY', 'BOTTOM RIBBING', 'SLEEVES', 'BLOCKING, CARE, + OTHER NOTES']:
        body = re.sub(r'(?m)^' + re.escape(h) + r'\s*$\n?', '', body)
    body = body.split('© 2022 DarlingJadore')[0].strip()
    steps.append(dict(id=uid(), title=title, text=body, chartId='', counterId='', done=False))
pat = '\n\n'.join(f'{s["title"].upper()}\n{s["text"]}' for s in steps)
p = project('The Classic Tee', '#C9A27E', intro, pat, steps, [{'role': 'MC', 'name': 'Baby Bee Sweet Delight (DK)', 'hex': '#C8A27A', 'yards': 0}],
            sizes='XS, S, M, L, XL, 2XL, 3XL, 4XL, 5XL', size_idx=2,
            credit='The Classic Tee by Darling Jadore (purchased pattern)', link='https://darlingjadore.com',
            needles='US 6 (4.0 mm) circular 16, 24, 36 in', gauge='21 sts x 27.5 rounds = 4 in in stockinette', yarn='DK, category 3',
            notes='Sizes written as a comma list with size M in brackets: 96, 98, (98), 98, 100, 100, 104, 104, 106.')
write(p, 'classic-tee')

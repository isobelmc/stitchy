#!/usr/bin/env python3
"""LASSE Hat (Paula_m / Susanne Müller) -> Stitchy. Written-only ribbed hat, four head sizes; no charts."""
import sys, re
sys.path.insert(0, '..')
from common import *
raw = open('text.txt').read()
raw = re.sub(r'_{10,}\s*', '\n', raw)
raw = re.sub(r'© Paula_m I Susanne Müller I 2018\s*Page\s*\n\d\s*', '\n', raw)
raw = re.sub(r'(?m)^PATTERN\nLASSE Hat\n', '', raw)
raw = raw.replace('Instagram: @paulastrickt', '').replace('#paulastrickt #lassehat', '').replace('© Paula_m I Susanne Müller I 2018', '')
for ph in ['Join work to rnd', 'After finishing the 2 set-up rnds', 'Place stitch markers on the last rnd', 'After rnd 12 decrease according to the hat size as follows:', 'Cut yarn generously']:
    raw = raw.replace(ph, '\n' + ph)
open('text_clean.txt', 'w').write(raw)
heads = ['INSTRUCTIONS', 'Join work to rnd', 'After finishing the 2 set-up rnds', 'Place stitch markers on the last rnd', 'DECREASES', 'Head circumference 48 - 50 cm:', 'Head circumference 51 - 53 cm:', 'Head circumference 54 - 56 cm:', 'Head circumference 57 - 60 cm:', 'Cut yarn generously', 'FINISHING', 'EXPLANATIONS & ABBREVIATIONS']
t = clean_text('text_clean.txt', headings=heads + ['Set-up row 1:', 'Set-up row 2:', 'Set-up rnd 1:', 'Set-up rnd 2:', 'All sizes:', 'Tip', 'Tip for beginners:'])
start = t.index('INSTRUCTIONS'); endi = t.index('EXPLANATIONS & ABBREVIATIONS')
intro = t[:start].strip() + '\n\n' + t[endi:].strip()
pattern = t[start:endi].strip()
steps = steps_from_sections(pattern, heads[:-1], strip=False)
titles = {'INSTRUCTIONS': 'Cast on and set-up rows', 'Join work to rnd': 'Join and set-up rounds', 'After finishing the 2 set-up rnds': 'Ribbing', 'Place stitch markers on the last rnd': 'Place markers',
          'DECREASES': 'Decreases, rounds 1 to 12 (all sizes)', 'Head circumference 48 - 50 cm:': 'Decreases from round 13: size 48 to 50 cm only', 'Head circumference 51 - 53 cm:': 'Decreases from round 13: size 51 to 53 cm only',
          'Head circumference 54 - 56 cm:': 'Decreases from round 13: size 54 to 56 cm only', 'Head circumference 57 - 60 cm:': 'Decreases from round 13: size 57 to 60 cm only', 'Cut yarn generously': 'Close the top', 'FINISHING': 'Finishing'}
for st in steps:
    for k, v in titles.items():
        if st['title'].lower() == k.strip(':').lower(): st['title'] = v
    st['text'] = re.sub(r'^(INSTRUCTIONS|DECREASES|FINISHING)\s*', '', st['text']).strip()
    st['text'] = re.sub(r'^Head circumference [\d\s\-]+cm:\s*', '', st['text']).strip()
    if 'only' in st['title']: st['text'] = 'Work this block only if you are making the ' + st['title'].split(': ')[1] + '.\n\n' + st['text']
p = project('Lasse Hat', '#8C5A3C', intro, pattern, steps, [], [{'role': 'MC', 'name': 'Lang Yarns Merino 120, 511 cognac', 'hex': '#8C5A3C', 'yards': 0}],
            id='lasse-hat', sizes='48-50 cm, 51-53 cm, 54-56 cm, 57-60 cm', sizeIdx=1, needles='US 4 (3.5 mm) circular 50 or 60 cm + DPNs', gauge='31 sts x 33 rows = 10 cm in ribbing, unstretched',
            source='LASSE Hat (PDF)', credit='LASSE Hat by Paula_m (Susanne Müller) (purchased pattern, personal use only)', link='https://www.instagram.com/paulastrickt',
            notes='Ribbed hat in the round, Italian cast on, k2tog/ssk crown decreases. Written only; rounds 13 onward differ by size and are kept as four blocks, work only the block for your size.')
write(p, 'lasse-hat.stitchy.json')

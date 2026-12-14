#!/usr/bin/env python3
"""Read a mosaic (slip stitch) colorwork chart image: dark / white cells, V glyphs, edge increases,
and the side bars that give each chart row's yarn. Each chart row = one RS row and one WS row.
usage: mosaic_chart.py image.png --x0 116 --y0 13 --pitch 36 --rows 33 [--box 37 67]
"""
import argparse, json, sys
import numpy as np
from PIL import Image

def read(path, x0, y0, pitch, nrows, bar_left=(44, 82), bar_right=None):
    a = np.array(Image.open(path).convert('L')); H, W = a.shape
    ncols = (W - x0) // pitch
    rows = []  # top to bottom
    for r in range(nrows):
        y = y0 + r * pitch; cells = []
        for c in range(ncols):
            x = x0 + c * pitch
            cell = a[y:y + pitch, x:x + pitch]
            if cell.size == 0: continue
            inner = cell[9:-9, 9:-9]; border = np.concatenate([cell[0:2].ravel(), cell[-2:].ravel(), cell[:, 0:2].ravel(), cell[:, -2:].ravel()])
            # a real white cell has grey border lines on both its left and right sides; a phantom cell only has the neighbor's
            left = cell[:, 0:3].mean() < 245; right = cell[:, -3:].mean() < 245
            exists = inner.mean() < 200 or (left and right)
            if not exists: cells.append(None); continue
            dark = inner.mean() < 128
            # a glyph is a set of pixels contrasting with the cell fill
            contrast = (inner > 128).mean() if dark else (inner < 128).mean()
            cells.append({'dark': bool(dark), 'glyph': bool(contrast > 0.04)})
        # trim to existing span
        idx = [i for i, c in enumerate(cells) if c is not None]
        # drop the right bar: anything after the first gap that follows the chart cells
        if idx:
            j = idx[0]
            while j < len(cells) and cells[j] is not None: j += 1
            cells = cells[:j]; idx = [i for i in idx if i < j]
        rows.append({'first': idx[0] if idx else None, 'last': idx[-1] if idx else None, 'cells': cells})
    # bars: left bar column
    bars = []
    for r in range(nrows):
        y = y0 + r * pitch
        lb = a[y + 6:y + pitch - 6, bar_left[0] + 6:bar_left[1] - 6].mean()
        bars.append(bool(lb < 128))
    return rows, bars, ncols

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('png'); ap.add_argument('--x0', type=int, required=True); ap.add_argument('--y0', type=int, required=True)
    ap.add_argument('--pitch', type=int, required=True); ap.add_argument('--rows', type=int, required=True); ap.add_argument('--box', type=int, nargs=2); ap.add_argument('-o')
    a = ap.parse_args()
    rows, bars, ncols = read(a.png, a.x0, a.y0, a.pitch, a.rows)
    out = []
    for i, r in enumerate(rows):
        n = a.rows - i; line = ''
        for c in r['cells']:
            if c is None: line += ' '
            else: line += ('#' if c['dark'] else '.') if not c['glyph'] else ('X' if c['dark'] else 'v')
        width = (r['last'] - r['first'] + 1) if r['first'] is not None else 0
        print(f'{2*n-1:3d} {"CC2" if bars[i] else "CC1"} w={width:3d} first={r["first"]} {line}')
    if a.o:
        json.dump({'rows': rows, 'bars': bars, 'ncols': ncols, 'box': a.box}, open(a.o, 'w'))

if __name__ == '__main__':
    main()

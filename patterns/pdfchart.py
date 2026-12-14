#!/usr/bin/env python3
"""Read a raster knitting chart (PNG extracted from a PDF) into Stitchy cells by
template matching each cell against the pattern's own key images.

usage: python3 pdfchart.py chart.png --key key.json [--rot 0|90|-90] [--cols N --rows N] [--ascii] [-o out.json]

key.json: [{"img":"p9_img4.png","sym":"m1r","span":1}, ...]  (sym = Stitchy symbol id)
Output: {"cols","rows","rows_text":[...], "cells":[[ [0,sym], ... ] ... ]} with row 1 first (bottom of the chart).
"""
import argparse, json, sys
import numpy as np
from PIL import Image

def load(name, rot=0):
    im = Image.open(name).convert('L')
    if rot: im = im.rotate(rot, expand=True)
    return np.array(im)

def lines(sums, n, frac):
    idx = [i for i in range(len(sums)) if sums[i] > n * frac]
    out = []
    for x in idx:
        if out and x - out[-1][-1] <= 2: out[-1].append(x)
        else: out.append([x])
    return [sum(g) / len(g) for g in out]

def thin_h(a, k=4, d=10):
    """pixels that are darker than both the pixel k above and k below: horizontal thin lines"""
    out = np.zeros_like(a, dtype=bool)
    out[k:-k] = (a[k:-k].astype(int) < a[:-2 * k].astype(int) - d) & (a[k:-k].astype(int) < a[2 * k:].astype(int) - d)
    return out

def grid(a, thr=228, frac=0.5):
    """Return regular grid positions (xs, ys) inferred from the light grid lines."""
    H, W = a.shape
    dark = a < 110  # bold outer box / repeat box lines are thick, the thin filter can miss them
    h = sorted(set(lines(thin_h(a).sum(1), W, frac)) | set(lines(dark.sum(1), W, 0.5)))
    v = sorted(set(lines(thin_h(a.T).T.sum(0), H, frac)) | set(lines(dark.sum(0), H, 0.5)))
    # merge near-duplicates
    def merge(ls):
        out = []
        for x in ls:
            if out and x - out[-1] <= 3: out[-1] = (out[-1] + x) / 2
            else: out.append(x)
        return out
    h = merge(h); v = merge(v)
    def regular(ls):
        d = np.diff(ls); m0 = float(np.median(d)); pitch = float(np.median([x for x in d if x > 0.6 * m0 and x < 1.4 * m0]))
        # lattice from the first line at the median pitch; snap to a detected line when one is close.
        # Rows of purl dots or grey no-stitch areas produce spurious / missing lines, the lattice ignores both.
        n = int(round((ls[-1] - ls[0]) / pitch)); out = [ls[0]]
        for i in range(1, n + 1):
            want = out[-1] + pitch
            near = [x for x in ls if abs(x - want) < pitch * 0.3]
            out.append(min(near, key=lambda x: abs(x - want)) if near else want)
        # extend the lattice outward while a weaker line exists one pitch beyond either end (thick borders over grey areas)
        weak = set(lines_weak)
        def near(p): return any(abs(x - p) < pitch * 0.3 for x in weak)
        while near(out[0] - pitch): out.insert(0, out[0] - pitch)
        while near(out[-1] + pitch): out.append(out[-1] + pitch)
        return np.array(out), pitch
    lines_weak = lines((a < 160).sum(0), H, 0.25); xs, px = regular(v)
    lines_weak = lines((a < 160).sum(1), W, 0.25); ys, py = regular(h)
    return xs, ys, px, py

def binar(a, thr=150):
    return (a < thr)

def cell_img(a, xs, ys, r_top, c0, span, px, py):
    """pixels of a window spanning `span` cells starting at column index c0 on grid row index r_top (0 = top)."""
    x0 = int(round(xs[c0])); x1 = int(round(xs[c0 + span])); y0 = int(round(ys[r_top])); y1 = int(round(ys[r_top + 1]))
    return a[y0:y1, x0:x1]

def prep_template(path, w, h):
    t = np.array(Image.open(path).convert('L').resize((w, h), Image.BILINEAR))
    return binar(t)

def dilate(m):
    out = m.copy()
    out[1:] |= m[:-1]; out[:-1] |= m[1:]; out[:, 1:] |= m[:, :-1]; out[:, :-1] |= m[:, 1:]
    return out

def score(win, tpl):
    """IoU of dark masks after cropping the 2px border (grid lines)."""
    if win.shape != tpl.shape:
        tpl = np.array(Image.fromarray(tpl.astype(np.uint8) * 255).resize((win.shape[1], win.shape[0]))) > 127
    w = dilate(binar(win)[2:-2, 2:-2]); t = dilate(tpl[2:-2, 2:-2])
    inter = (w & t).sum(); union = (w | t).sum()
    if union == 0: return 1.0 if w.sum() == 0 else 0.0
    return inter / union

def classify(a, key, rot=0, ascii_out=False, thr_match=0.3, thr_single=0.2):
    xs, ys, px, py = grid(a)
    if abs(px - py) / max(px, py) > 0.2:
        # non-square pixels (PDF stored the image stretched): resize so cells are square, then re-detect
        f = py / px
        a = np.array(Image.fromarray(a).resize((int(round(a.shape[1] * f)), a.shape[0]), Image.BILINEAR))
        xs, ys, px, py = grid(a)
    cols = len(xs) - 1; rows = len(ys) - 1
    # templates resized to the cell pitch for each span
    tpls = []
    for k in key:
        span = k.get('span', 1)
        tpls.append((k['sym'], span, prep_template(k['img'], int(round(px * span)), int(round(py)))))
    tpls.sort(key=lambda t: -t[1])  # widest first
    out_rows = []  # top to bottom
    for r in range(rows):
        row = [None] * cols
        c = 0
        while c < cols:
            best = None
            for sym, span, tpl in tpls:
                if c + span > cols: continue
                win = cell_img(a, xs, ys, r, c, span, px, py)
                if win.size == 0: continue
                s = score(win, tpl)
                if best is None or s > best[0]: best = (s, sym, span)
            win1 = cell_img(a, xs, ys, r, c, 1, px, py)
            m = max(3, int(round(min(px, py) * 0.16)))
            inner = win1[m:-m, m:-m]
            if best and best[0] >= thr_match and best[2] > 1:
                row[c + best[2] - 1] = best[1]  # head at the rightmost cell of the span
                for j in range(best[2] - 1): row[c + j] = 'cx'
                c += best[2]; continue
            # single cell heuristics first (fast, robust)
            mean = inner.mean(); darkfrac = binar(inner).mean()
            if 120 < mean < 215 and inner.std() < 25: row[c] = 'ns'
            elif darkfrac < 0.01: row[c] = ''
            elif best and best[0] >= thr_single and best[2] == 1: row[c] = best[1]
            else:
                # fallback: purl dot = compact dark blob near center
                h, w = inner.shape; cy, cx = h // 2, w // 2
                center = binar(inner[cy - h // 4: cy + h // 4, cx - w // 4: cx + w // 4]).mean()
                row[c] = 'p' if center > 0.2 and darkfrac < 0.12 else '?'
            c += 1
        out_rows.append(row)
    cells = [[[0, s if s != '?' else ''] for s in row] for row in reversed(out_rows)]  # row 1 first
    unknown = sum(s == '?' for row in out_rows for s in row)
    return cols, rows, cells, out_rows, unknown

GLYPH = {'': '.', 'p': '•', 'ns': '#', 'cx': '-', 'co': 'u', 'm1r': 'R', 'm1l': 'L', 'm1rp': 'r', 'm1lp': 'l',
         'c2b': '2', 'c2f': '2', 't3b': '3', 't3f': '3', 'c4b': '4', 'c4f': '4', '?': '?'}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('png'); ap.add_argument('--key', required=True); ap.add_argument('--rot', type=int, default=0)
    ap.add_argument('--ascii', action='store_true'); ap.add_argument('-o', '--out'); a = ap.parse_args()
    key = json.load(open(a.key)); img = load(a.png, a.rot)
    cols, rows, cells, top_rows, unknown = classify(img, key)
    print(f'{a.png}: {cols} cols x {rows} rows, {unknown} unknown cells', file=sys.stderr)
    if a.ascii:
        for i, row in enumerate(top_rows):
            print(f'{rows - i:3d} ' + ''.join(GLYPH.get(s, '?') for s in row))
    if a.out:
        json.dump({'cols': cols, 'rows': rows, 'cells': cells}, open(a.out, 'w'))

if __name__ == '__main__':
    main()

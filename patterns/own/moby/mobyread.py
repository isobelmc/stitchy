"""chart reading helpers for Moby: key templates cropped from the PDF key, a stroke-tolerant score, purl/ktbl post-check"""
import sys, json, numpy as np
sys.path.insert(0, '../..')
import pdfchart as P
from PIL import Image
key = json.load(open('moby_key.json'))
def score2(win, tpl):
    if win.shape != tpl.shape: tpl = np.array(Image.fromarray(tpl.astype(np.uint8) * 255).resize((win.shape[1], win.shape[0]))) > 127
    w = P.binar(win)[2:-2, 2:-2]; t = tpl[2:-2, 2:-2]
    if win.shape[1] > win.shape[0] * 1.5: w = P.dilate(w); t = P.dilate(t)   # wide cable templates: keep both dilated
    else: w = P.dilate(w)                                                     # single cells: dilate the window only
    inter = (w & t).sum(); union = (w | t).sum()
    return 1.0 if union == 0 and w.sum() == 0 else (0.0 if union == 0 else inter / union)
P.score = score2
G = {'': '.', 'p': '•', 'ktbl': 'Q', 'sl': 'T', 'm1r': 'R', 'm1l': 'L', 'c2b': '>', 'c2f': '<', 'cx': '-', 'c8b': 'B', 'c8f': 'F', 'c10b': 'b', 'c10f': 'f', '?': '?', 'ns': '#'}
def classify2(a, thr_match=0.22, thr_single=0.2):
    """pdfchart.classify with two changes: a lower cable threshold (thin strokes in the big charts) and a one-column
    lookahead so a cable is not claimed one cell early by a window that merely overlaps it"""
    xs, ys, px, py = P.grid(a)
    if abs(px - py) / max(px, py) > 0.2:
        f = py / px; a = np.array(Image.fromarray(a).resize((int(round(a.shape[1] * f)), a.shape[0]), Image.BILINEAR)); xs, ys, px, py = P.grid(a)
    cols = len(xs) - 1; rows = len(ys) - 1
    tpls = sorted([(k['sym'], k.get('span', 1), P.prep_template(k['img'], int(round(px * k.get('span', 1))), int(round(py)))) for k in key], key=lambda t: -t[1])
    def best_at(r, c):
        best = None
        for sym, span, tpl in tpls:
            if c + span > cols: continue
            win = P.cell_img(a, xs, ys, r, c, span, px, py)
            if win.size == 0: continue
            s = P.score(win, tpl)
            if best is None or s > best[0]: best = (s, sym, span)
        return best
    out_rows = []
    for r in range(rows):
        row = [None] * cols; c = 0
        while c < cols:
            best = best_at(r, c)
            if best and best[2] > 1 and best[0] >= thr_match:
                nxt = best_at(r, c + 1) if c + 1 < cols else None
                if nxt and nxt[2] > 1 and nxt[0] > best[0] + 0.05: best = None   # the real start is one cell on
            win1 = P.cell_img(a, xs, ys, r, c, 1, px, py); m = max(3, int(round(min(px, py) * 0.16))); inner = win1[m:-m, m:-m]
            if best and best[0] >= thr_match and best[2] > 1:
                row[c + best[2] - 1] = best[1]
                for j in range(best[2] - 1): row[c + j] = 'cx'
                c += best[2]; continue
            mean = inner.mean(); darkfrac = P.binar(inner).mean()
            if 120 < mean < 215 and inner.std() < 25: row[c] = 'ns'
            elif darkfrac < 0.01: row[c] = ''
            elif best and best[0] >= thr_single and best[2] == 1: row[c] = best[1]
            else:
                h, w = inner.shape; cy, cx = h // 2, w // 2
                center = P.binar(inner[cy - h // 4: cy + h // 4, cx - w // 4: cx + w // 4]).mean()
                row[c] = 'p' if center > 0.2 and darkfrac < 0.12 else '?'
            c += 1
        out_rows.append(row)
    return a, xs, ys, px, py, cols, rows, out_rows
def read(name, rot=0):
    a, xs, ys, px, py, cols, rows, top = classify2(P.load(name, rot))
    unk = sum(s == '?' for r in top for s in r)
    # post-check: a "purl" whose ink is tall is a ktbl loop that lost to the dot template
    fixed = 0
    for r in range(rows):
        for c in range(cols):
            if top[r][c] != 'p': continue
            win = P.cell_img(a, xs, ys, r, c, 1, px, py); m = max(3, int(round(min(px, py) * 0.16))); inner = P.binar(win[m:-m, m:-m])
            yy = np.where(inner.any(1))[0]
            if len(yy) and (yy[-1] - yy[0]) > inner.shape[0] * 0.55: top[r][c] = 'ktbl'; fixed += 1
    cells = [[[0, '' if s == '?' else s] for s in row] for row in reversed(top)]
    print(f'  {name}: {cols}x{rows}, {unk} unknown, {fixed} purl->ktbl fixes')
    return cells, top
def show(top): return '\n'.join(''.join(G.get(s, 'x') for s in r) for r in top)

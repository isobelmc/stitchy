"""Sirena chart reader. pdfchart.grid finds the pitch but can lock onto the wrong phase (a bold repeat-box edge half a cell
from the real lines), so the lattice phase is re-fitted to the real grid lines here; the grey lines are then stripped
and pdfchart.classify runs with the key cut from the pattern's own legend."""
import sys, json; sys.path.insert(0, '../..')
import numpy as np
from PIL import Image
import pdfchart as P
KEY = json.load(open('sirena_key.json'))
_d0 = P.dilate
def _d3(m):
    for _ in range(3): m = _d0(m)   # long thin cable strokes need a fatter mask for a stable IoU
    return m
P.dilate = _d3
SH = {'12RC': '>', '12LC': '<', '21RC': ')', '21LC': '(', '21RpC': ']', '21LpC': '[', '212LC': 'W', '22LC': 'L', '22RC': 'R', '33RC': '3', '33LC': 'E', '44RC': '4', '44LC': 'F', 'M1L': 'l', 'M1pL': 'm', 'M1R': 'r', 'M1pR': 'n', 'CO': 'o', 'DS': 'D', 'p': '-', '': '.', 'cx': '=', 'ns': '#', '?': '?'}
def lattice(dark, pitch0, axis):
    """real grid lines along `axis`: local maxima of the dark profile, then pitch and phase fitted by least squares
    (pdfchart.grid's pitch can be 0.3 px off, which drifts half a cell over 50 columns)."""
    prof = dark.mean(axis=0) if axis == 'x' else dark.mean(axis=1)
    n = len(prof); thr = max(0.02, prof.max() * 0.2)
    peaks = [i for i in range(1, n - 1) if prof[i] >= thr and prof[i] >= prof[i - 1] and prof[i] >= prof[i + 1]]
    merged = []
    for p in peaks:
        if merged and p - merged[-1][-1] <= 3: merged[-1].append(p)
        else: merged.append([p])
    pos = np.array([np.mean(m) for m in merged])
    if len(pos) < 3: return []
    d = np.diff(pos); pitch = np.median(d[(d > pitch0 * 0.7) & (d < pitch0 * 1.3)]) if ((d > pitch0 * 0.7) & (d < pitch0 * 1.3)).any() else pitch0
    idx = [0]
    for dd in d: idx.append(idx[-1] + int(round(dd / pitch)))
    idx = np.array(idx); A = np.vstack([idx, np.ones(len(idx))]).T
    # drop positions that do not sit on the lattice (labels, brackets) and refit
    for _ in range(2):
        pitch, phase = np.linalg.lstsq(A, pos, rcond=None)[0]
        ok = np.abs(phase + idx * pitch - pos) < pitch * 0.25
        if ok.all(): break
        pos, idx = pos[ok], idx[ok]; A = A[ok]
    lines = [phase + k * pitch for k in range(int(idx.min()), int(idx.max()) + 1)]
    # bold black edges (repeat boxes, chart borders) are not grey: extend while the next cell band still holds content
    pass
    for _ in range(3):
        lo, hi = lines[0] - pitch, lines[-1] + pitch
        if lo >= 0 and BOLD[axis](int(lo)) > 0.3: lines.insert(0, lo)
        if hi < len(prof) and BOLD[axis](int(hi)) > 0.3: lines.append(hi)
    return lines
def read(f, thr_match=0.3, thr_single=0.2, crop=None):
    a = P.load(f + '.png')
    if crop: a = a[crop[1]:crop[3], crop[0]:crop[2]]
    xs0, ys0, px, py = P.grid(a); dark = (a >= 110) & (a <= 140)   # the grid lines are 1 px of exactly mid grey; glyphs are black
    blk = a < 100; global CONTENT
    CONTENT = None; global BOLD
    # a bold black line (chart border, repeat box) at this position: fraction of the image length that is black within +-2 px
    BOLD = {'x': lambda x: blk[:, max(0, x - 2):x + 3].any(axis=1).mean(), 'y': lambda y: blk[max(0, y - 2):y + 3, :].any(axis=0).mean()}
    xs = lattice(dark, px, 'x'); ys = lattice(dark, py, 'y'); px = xs[1] - xs[0]; py = ys[1] - ys[0]
    b = a.copy()
    for x in xs:
        x = int(round(x)); sl = b[:, max(0, x - 1):x + 2]; sl[sl > 90] = 255
    for y in ys:
        y = int(round(y)); sl = b[max(0, y - 1):y + 2, :]; sl[sl > 90] = 255
    g = P.grid; P.grid = lambda a, **k: (xs, ys, px, py)
    try: cols, rows, cells, top, unk = P.classify(b, KEY, thr_match=thr_match, thr_single=thr_single)
    finally: P.grid = g
    return cols, rows, top, unk, (xs, ys)
def ascii(top): return '\n'.join(''.join(SH.get(s, '?') for s in r) for r in top)
if __name__ == '__main__':
    for f in sys.argv[1:]:
        cols, rows, top, unk, _ = read(f); open(f + '_ascii.txt', 'w').write(ascii(top)); print(f, cols, rows, 'unknown', unk)

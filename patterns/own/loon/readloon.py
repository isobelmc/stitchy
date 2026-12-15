import numpy as np
from PIL import Image
import sys
def read(path):
    a=np.array(Image.open(path).convert('L')).astype(int)
    H,W=a.shape
    dark=a<120
    # vertical lines: columns with many dark pixels
    cs=dark.sum(0); rs=dark.sum(1)
    def groups(sums,thr):
        idx=[i for i in range(len(sums)) if sums[i]>thr]; out=[]
        for x in idx:
            if out and x-out[-1][-1]<=2: out[-1].append(x)
            else: out.append([x])
        return out
    vg=groups(cs,H*0.15); hg=groups(rs,W*0.15)
    xs=[sum(g)/len(g) for g in vg]; ys=[sum(g)/len(g) for g in hg]
    thickx=[sum(g)/len(g) for g in vg if len(g)>=3]
    thicky=[sum(g)/len(g) for g in hg if len(g)>=4]
    px=np.median(np.diff(xs)); py=np.median(np.diff(ys))
    # regularize lattice
    def lattice(ls,p):
        # keep every detected line; fill gaps that are a whole number of pitches
        out=[ls[0]]
        for x in ls[1:]:
            n=int(round((x-out[-1])/p))
            for k in range(1,n): out.append(out[-1]+(x-out[-1])/(n-k+1))
            out.append(x)
        return out
    xs=lattice(xs,px); ys=lattice(ys,py)
    # extend the lattice to the image edges (stair-step rows at the bottom are too short to register as lines)
    while xs[0]-px>=0: xs.insert(0,xs[0]-px)
    while xs[-1]+px<=W-1: xs.append(xs[-1]+px)
    ncol=len(xs)-1; nrow=len(ys)-1
    cells=[]
    for r in range(nrow):
        y0,y1=int(ys[r]),int(ys[r+1]); row=[]
        for c in range(ncol):
            x0,x1=int(xs[c]),int(xs[c+1])
            # cell exists if its bottom and top border lines are dark across most of the width
            m=2
            ln=a<200
            bot=ln[y1-1:y1+2, x0+m:x1-m].any(0).mean(); top=ln[y0-1:y0+2, x0+m:x1-m].any(0).mean()
            if min(bot,top)<0.45: row.append(None); continue
            inner=a[y0+4:y1-3, x0+4:x1-3]
            med=np.median(inner); txt=(inner<60).mean()
            color=1 if med<215 else 0
            sym=''
            if txt>0.04:
                # letter R or L: crop to the glyph, then look at the top 60 percent of its right half (R has its bowl there, L has nothing)
                b=inner<60; b[:, :2]=False; b[:, -2:]=False; b[:2]=False; b[-2:]=False; yy,xx=np.nonzero(b); g=b[yy.min():yy.max()+1, xx.min():xx.max()+1]
                h,w=g.shape; right_top=g[:int(h*0.6), w//2:].mean()
                sym='m1r' if right_top>0.15 else 'm1l'
            row.append((color,sym))
        cells.append(row)
    # repeat box columns: thick vertical lines
    rep=[min(range(ncol+1),key=lambda i:abs(xs[i]-t)) for t in thickx]
    return cells,xs,ys,rep,thicky
if __name__=='__main__':
    cells,xs,ys,rep,ty=read(sys.argv[1])
    print(len(cells[0]),'cols',len(cells),'rows','thick x at col idx',rep)
    for r in cells: print(''.join('.' if c is None else ('#' if c[0] else (c[1][2].upper() if c[1] else ' ')) for c in r)+'|')

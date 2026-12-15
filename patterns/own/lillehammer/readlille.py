"""Read the Lillehammer vector diagrams straight from the PDF drawing paths (unrotated page space).
Glyphs: white filled square = Colour 1, two diagonal lines (X) = Colour 2, black oval = Colour 3, small stroked circle = Colour 4, black square = Colour 5.
Returns grid[row][col] in DISPLAYED orientation (row 0 = top of the printed diagram, col 0 = left)."""
import fitz, numpy as np, collections
PDF='/Users/isobelmcewen/Downloads/New Folder With Items/houseofyarn-5666503-355-127-02_dsa_lillehammer_94_genser_oppskrift_en_rev2.pdf'
SYM={None:'?',1:' ',2:'x',3:'o',4:'.',5:'#'}
def merge(vals,tol=1.5):
    vals=sorted(vals); out=[[vals[0]]]
    for v in vals[1:]:
        if v-out[-1][-1]<tol: out[-1].append(v)
        else: out.append([v])
    return [float(np.mean(o)) for o in out]
def read(pg, x_range=None, y_range=None):
    d=fitz.open(PDF); p=d[pg]
    hl=[]; vl=[]; glyphs=[]
    for x in p.get_drawings():
        r=x['rect']; w=x.get('width') or 0; items=''.join(i[0] for i in x['items']); typ=x['type']
        if typ=='s' and items=='re' and 20<r.width<200 and 20<r.height<200:          # a stroked box: its four edges are grid lines too
            hl.append((r.y0, w, r.x0, r.x1)); hl.append((r.y1, w, r.x0, r.x1)); vl.append((r.x0, w, r.y0, r.y1)); vl.append((r.x1, w, r.y0, r.y1)); continue
        if typ=='s' and items=='l' and (r.width>40 or r.height>40):
            if r.height<1: hl.append(((r.y0+r.y1)/2, w, r.x0, r.x1))
            elif r.width<1: vl.append(((r.x0+r.x1)/2, w, r.y0, r.y1))
            continue
        if r.width>10 or r.height>10: continue
        c=((r.x0+r.x1)/2,(r.y0+r.y1)/2)
        if x_range and not (x_range[0]<=c[0]<=x_range[1]): continue
        if y_range and not (y_range[0]<=c[1]<=y_range[1]): continue
        if typ=='f' and items=='re' and x.get('fill')==(1.0,1.0,1.0): glyphs.append((c,1))
        elif typ=='s' and items=='l' and 2<r.width<8: glyphs.append((c,'x'))
        elif typ=='f' and items=='cccc' and x.get('fill')==(0.0,0.0,0.0): glyphs.append((c,3))
        elif typ=='s' and items=='cccc' and r.width<4: glyphs.append((c,4))
        elif typ=='f' and items=='re' and x.get('fill')==(0.0,0.0,0.0): glyphs.append((c,5))
    if x_range: vl=[v for v in vl if x_range[0]-1<=v[0]<=x_range[1]+1]; hl=[h for h in hl if h[2]<x_range[1] and h[3]>x_range[0]]
    if y_range: hl=[h for h in hl if y_range[0]-1<=h[0]<=y_range[1]+1]; vl=[v for v in vl if v[2]<y_range[1] and v[3]>y_range[0]]
    X=np.array(merge([v[0] for v in vl])); Y=np.array(merge([h[0] for h in hl]))
    nc=len(X)-1; nr=len(Y)-1
    grid=[[None]*nc for _ in range(nr)]; xc=collections.Counter()
    for (cx,cy),k in glyphs:
        if not (X[0]<=cx<=X[-1] and Y[0]<=cy<=Y[-1]): continue
        c=int(np.searchsorted(X,cx)-1); r=int(np.searchsorted(Y,cy)-1)
        if k=='x': xc[(r,c)]+=1
        elif k==1:
            if grid[r][c] is None: grid[r][c]=1
        else: grid[r][c]=k
    for (r,c),n in xc.items():
        if n>=2: grid[r][c]=2        # an X always wins: the PDF carries hidden oval/ring objects over X cells that never print
    thick_x=[v[0] for v in vl if v[1]>=0.6]; thick_y=[h[0] for h in hl if h[1]>=0.6]
    return grid, X, Y, merge(thick_x) if thick_x else [], merge(thick_y) if thick_y else [], p
def show(grid, rows=None, cols=None):
    rs=grid if rows is None else grid[rows[0]:rows[1]]
    for r in rs: print(''.join(SYM[c] for c in (r if cols is None else r[cols[0]:cols[1]])))

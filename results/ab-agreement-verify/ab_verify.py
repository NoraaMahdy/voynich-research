#!/usr/bin/env python3
"""ab_verify.py - verify the reader-A/reader-B agreement numbers and measure the line bands.

    python3 ab_verify.py letters.csv letters-b.csv --imgdir . [--json out.json]

Inputs: letters.csv, letters-b.csv (branch letters-a-20261228 @ 9251680, hashes below) and the
four page images f21r/f39r/f55v/f5v.jpg (branch protocol-boxes-20261228, hashes below).
The pairing routine is heldout_stats.py v3.13 match_lines(), copied verbatim so the published
662/198 reproduces exactly. Nothing in the data is changed: no label, box or line is edited.
"""
import csv, sys, json, math, argparse, collections
import numpy as np
from PIL import Image

NAMES = ['c','9','o','8','4','a','H','2','w','u','d']
NC = 'NC'

def load(p):
    out=[]
    for r in csv.DictReader(open(p,newline='')):
        lab=r['label'].strip()
        out.append(dict(page=r['page'].strip(),line=int(r['line']),idx=int(r['idx']),label=lab,
                        base=lab.rstrip('?'),x0=int(r['x0']),x1=int(r['x1']),conf=r['conf'].strip()))
    return out

def by_line(rows):
    d=collections.defaultdict(list)
    for r in rows: d[(r['page'],r['line'])].append(r)
    for k in d: d[k].sort(key=lambda r:r['idx'])
    return d

def match_lines(a,b):
    """verbatim from heldout_stats.py v3.13 (max cardinality, then min total |centre diff|)."""
    if not a or not b: return [],list(a),list(b)
    widths=sorted(r['x1']-r['x0'] for r in a)
    tol2=2*0.6*widths[len(widths)//2]
    A=sorted(a,key=lambda r:r['x0']+r['x1']); B=sorted(b,key=lambda r:r['x0']+r['x1'])
    ca=[r['x0']+r['x1'] for r in A]; cb=[r['x0']+r['x1'] for r in B]
    n,m=len(A),len(B)
    best=[[(0,0)]*(m+1) for _ in range(n+1)]
    for i in range(n-1,-1,-1):
        for j in range(m-1,-1,-1):
            cand=best[i+1][j] if best[i+1][j]>=best[i][j+1] else best[i][j+1]
            d=abs(ca[i]-cb[j])
            if d<=tol2:
                mm,cc=best[i+1][j+1]; alt=(mm+1,cc-d)
                if alt>cand: cand=alt
            best[i][j]=cand
    pairs,i,j=[],0,0
    while i<n and j<m:
        d=abs(ca[i]-cb[j]); mm,cc=best[i+1][j+1]
        if d<=tol2 and (mm+1,cc-d)==best[i][j]: pairs.append((A[i],B[j])); i+=1; j+=1
        elif best[i][j]==best[i+1][j]: i+=1
        else: j+=1
    ua={id(x) for x,_ in pairs}; ub={id(y) for _,y in pairs}
    return pairs,[r for r in a if id(r) not in ua],[r for r in b if id(r) not in ub]

def wilson(k,n,z=1.96):
    if n==0: return (None,None)
    p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return (max(0.0,c-h),min(1.0,c+h))

def isolated(rows,r):
    for s in rows:
        if s is r: continue
        if min(r['x1'],s['x1'])-max(r['x0'],s['x0'])>0: return False
    return True

def ceiling(a,b,tol):
    A=sorted(a,key=lambda r:r['x0']+r['x1']); B=sorted(b,key=lambda r:r['x0']+r['x1'])
    n,m=len(A),len(B); best=[[0]*(m+1) for _ in range(n+1)]
    for i in range(n-1,-1,-1):
        for j in range(m-1,-1,-1):
            v=max(best[i+1][j],best[i][j+1])
            if abs((A[i]['x0']+A[i]['x1'])-(B[j]['x0']+B[j]['x1']))<=tol and A[i]['base']==B[j]['base']:
                v=max(v,1+best[i+1][j+1])
            best[i][j]=v
    return best[0][0]

def valleys(img_path, y0, y1, x0=250, x1=2280, thr=115):
    a=np.asarray(Image.open(img_path).convert('L'),dtype=np.uint8)
    win=(a[y0:y1,x0:x1]<thr)
    frac=win.mean(axis=1)
    sm=np.convolve(frac,np.ones(5)/5,mode='same'); med=float(np.median(sm))
    vals=[(i+y0,sm[i]) for i in range(2,len(sm)-2) if sm[i]<=sm[i-1] and sm[i]<=sm[i+1] and sm[i]<0.4*med]
    keep=[]
    for y,v in sorted(vals,key=lambda t:t[1]):
        if all(abs(y-y2)>=25 for y2,_ in keep): keep.append((y,v))
    return sorted(y for y,_ in keep), med

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('--imgdir',default=None); ap.add_argument('--json',default=None)
    g=ap.parse_args()
    A=load(g.a); B=load(g.b); LA,LB=by_line(A),by_line(B)
    keys=sorted(LA)
    pairs={k:match_lines(LA[k],LB[k])[0] for k in keys}
    allp=[(k,x,y) for k in keys for x,y in pairs[k]]
    res={}
    def summary(ps,label):
        n=len(ps); ag=sum(1 for k,x,y in ps if x['base']==y['base'])
        bn=[(k,x,y) for k,x,y in ps if x['base']!=NC and y['base']!=NC]
        agb=sum(1 for k,x,y in bn if x['base']==y['base'])
        lo,hi=wilson(ag,n); lob,hio=wilson(agb,len(bn))
        print('%-26s pairs %4d agree %3d raw %.4f [%.3f,%.3f] | bothnamed %3d agree %3d cond %.4f [%.3f,%.3f]'
              %(label,n,ag,ag/n,lo,hi,len(bn),agb,agb/len(bn) if bn else 0,lob,hio))
        return dict(label=label,pairs=n,agree=ag,raw=ag/n,raw_ci=[lo,hi],both_named=len(bn),agree_named=agb,
                    cond=(agb/len(bn) if bn else None),cond_ci=[lob,hio])
    print('== baseline (must equal 662 / 198 = 0.2991)')
    res['all']=summary(allp,'ALL 20 lines')
    ua=sum(len(match_lines(LA[k],LB[k])[1]) for k in keys); ub=sum(len(match_lines(LA[k],LB[k])[2]) for k in keys)
    print('   unlinked: A %d / %d, B %d / %d'%(ua,len(A),ub,len(B)))
    res['unlinked']={'A':ua,'B':ub,'A_total':len(A),'B_total':len(B)}
    print('\n== band alignment (ink valleys vs the internal band boundaries)')
    band=[]
    if g.imgdir:
        for pg in ['f21r','f39r','f55v','f5v']:
            bounds=[]
            # boundaries come from the data's own line bands, taken from boxes.csv when present
            try:
                br=[r for r in csv.DictReader(open('boxes.csv')) if r['page']==pg]
                br=sorted(br,key=lambda r:int(r['line']))
                bounds=[int(r['ybot']) for r in br[:-1]]
                y0=max(0,int(br[0]['ytop'])-120); y1=int(br[-1]['ybot'])+120
            except FileNotFoundError:
                bounds=[]; y0=0; y1=0
            v,med=valleys('%s/%s.jpg'%(g.imgdir,pg),y0,y1)
            for b in bounds:
                d=min(abs(b-y) for y in v) if v else None
                print('   %-5s boundary %4d -> nearest ink valley %s px  (valleys %s)'%(pg,b,d,v))
                band.append(dict(page=pg,boundary=b,nearest_valley_px=d,valleys=v))
    res['bands']=band
    print('\n== by page')
    res['pages']=[summary([p for p in allp if p[0][0]==pg],'page '+pg) for pg in ['f21r','f39r','f55v','f5v']]
    print('\n== stratification by band quality (f21r 5 + f5v L0-L2 = clean; rest straddles)')
    clean={('f21r',i) for i in range(5)}|{('f5v',i) for i in range(3)}
    res['clean']=summary([p for p in allp if p[0] in clean],'clean band (8 lines)')
    res['straddle']=summary([p for p in allp if p[0] not in clean],'straddling band (12)')
    print('\n== within f5v (only page with both)')
    res['f5v_clean']=summary([p for p in allp if p[0] in {('f5v',0),('f5v',1),('f5v',2)}],'f5v clean (3)')
    res['f5v_straddle']=summary([p for p in allp if p[0] in {('f5v',3),('f5v',4)}],'f5v straddling (2)')
    print('\n== unlinked composition')
    for nm,L in (('A',LA),('B',LB)):
        unl=[]
        for k in keys:
            linked=set()
            for x,y in pairs[k]: linked.add(id(x)); linked.add(id(y))
            unl+=[r for r in L[k] if id(r) not in linked]
        nc=sum(1 for r in unl if r['base']==NC)
        ov=sum(1 for r in unl if not isolated(L[(r['page'],r['line'])],r))
        ni=sum(1 for r in unl if r['base']!=NC and isolated(L[(r['page'],r['line'])],r))
        print('   %s unlinked %d: NC %d (%.1f%%), overlapping a neighbour %d (%.1f%%), named+isolated %d'
              %(nm,len(unl),nc,100*nc/len(unl),ov,100*ov/len(unl),ni))
        res['unlinked_'+nm]={'unlinked':len(unl),'nc':nc,'overlapping':ov,'named_isolated':ni}
    print('\n== ceiling for any pairing at the protocol tolerance (0.6 x median width)')
    tot=sum(ceiling(LA[k],LB[k],2*0.6*sorted(r['x1']-r['x0'] for r in LA[k])[len(LA[k])//2]) for k in keys)
    print('   max agreements %d of 662 = %.4f'%(tot,tot/662)); res['ceiling']={'agree':tot,'of':662,'share':tot/662}
    print('\n== both readers confident (conf=c) and both named')
    bc=[(k,x,y) for k,x,y in allp if x['conf']=='c' and y['conf']=='c' and x['base']!=NC and y['base']!=NC]
    print('   %d pairs, agree %d = %.4f'%(len(bc),sum(1 for k,x,y in bc if x['base']==y['base']),
          sum(1 for k,x,y in bc if x['base']==y['base'])/len(bc)))
    res['both_confident']={'pairs':len(bc),'agree':sum(1 for k,x,y in bc if x['base']==y['base'])}
    if g.json: json.dump(res,open(g.json,'w'),indent=1)
    return 0

if __name__=='__main__':
    sys.exit(main())

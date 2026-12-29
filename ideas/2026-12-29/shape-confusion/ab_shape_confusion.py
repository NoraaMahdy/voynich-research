#!/usr/bin/env python3
"""ab_shape_confusion.py - per-shape disagreement table on the official A/B pairing.

    python3 ab_shape_confusion.py letters.csv letters-b.csv [--json out.json]

Pairing = heldout_stats.py v3.13 match_lines(), copied verbatim (the published 662/198 pairing).
No label, box or line is changed. Everything below is a count over those 662 pairs.
"""
import csv, sys, json, math, argparse, collections

NC='NC'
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
    if not a or not b: return [],list(a),list(b)
    widths=sorted(r['x1']-r['x0'] for r in a); tol2=2*0.6*widths[len(widths)//2]
    A=sorted(a,key=lambda r:r['x0']+r['x1']); B=sorted(b,key=lambda r:r['x0']+r['x1'])
    ca=[r['x0']+r['x1'] for r in A]; cb=[r['x0']+r['x1'] for r in B]
    n,m=len(A),len(B); best=[[(0,0)]*(m+1) for _ in range(n+1)]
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

ap=argparse.ArgumentParser(); ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('--json')
g=ap.parse_args()
A=load(g.a); B=load(g.b); LA,LB=by_line(A),by_line(B)
pairs=[(x,y) for k in sorted(LA) for x,y in match_lines(LA[k],LB[k])[0]]
both=[(x,y) for x,y in pairs if x['base']!=NC and y['base']!=NC]
dis=[(x,y) for x,y in both if x['base']!=y['base']]
ag=[(x,y) for x,y in both if x['base']==y['base']]
print('pairs %d | both named %d | agree %d | disagree %d (%.4f)'%(len(pairs),len(both),len(ag),len(dis),len(dis)/len(both)))
ca=collections.Counter(x['base'] for x,y in both); cb=collections.Counter(y['base'] for x,y in both)
same=collections.Counter(x['base'] for x,y in ag)
names=['c','9','o','8','4','H','2']
n=len(both); nd=len(dis)
rows=[]
print('\n%-3s %6s %6s %6s %8s %8s %8s %7s %7s'%('nm','A_n','B_n','same','disA','rateA','shareA','sh_dis','ratio'))
for s in names:
    a=ca[s]; b=cb[s]; sm=same[s]; d=a-sm
    lo,hi=wilson(d,a) if a else (None,None)
    rows.append(dict(name=s,A_n=a,B_n=b,same=sm,disA=d,rateA=(d/a if a else None),rateA_ci=[lo,hi],
                     share_app=a/n,share_dis=d/nd,ratio=((d/nd)/(a/n) if a and nd else None)))
    db=b-sm
    rows[-1]['disB']=db; rows[-1]['rateB']=(db/b if b else None); rows[-1]['rateB_ci']=list(wilson(db,b) if b else (None,None))
    print('%-3s %6d %6d %6d %8d %7.3f %8.3f %7.3f %7.3f   B: dis %3d rate %6.3f'%(s,a,b,sm,d,(d/a if a else 0),a/n,(d/nd if nd else 0),((d/nd)/(a/n) if a and nd else 0),db,(db/b if b else 0)))
print('total %d  %d  %d  %d'%(n,sum(cb.values()),len(ag),nd))
# uniform-rate expectation: if every shape disagreed at the same rate (189/304)
rate=nd/n
chi=0.0
print('\nchi-square vs one common disagreement rate (%.4f):'%rate)
for r in rows:
    exp=r['A_n']*rate
    if exp>0: chi+=(r['disA']-exp)**2/exp
    print('   %-3s obs %3d exp %6.1f'%(r['name'],r['disA'],exp))
print('   chi2 %.2f on 6 df (7 shapes) -> %s'%(chi,'rates differ' if chi>12.59 else 'no evidence rates differ (p>0.05)'))
# within-five vs with H/2
five={'c','9','o','8','4'}
infive=[(x,y) for x,y in both if x['base'] in five and y['base'] in five]
cross=[(x,y) for x,y in both if not (x['base'] in five and y['base'] in five)]
infive_dis=sum(1 for x,y in infive if x['base']!=y['base'])
cross_dis=sum(1 for x,y in cross if x['base']!=y['base'])
print('\npairs both in {c,9,o,8,4}: %d, disagreements %d = %.4f'%(len(infive),infive_dis,infive_dis/len(infive)))
print('pairs touching H or 2:      %d, disagreements %d = %.4f'%(len(cross),cross_dis,cross_dis/len(cross) if cross else 0))
print('share of the 304 that are both-in-five: %.4f ; share of the 189 disagreements inside the five: %.4f'
      %(len(infive)/n,infive_dis/nd))
# per-shape confusion: where each A-shape went
print('\nwhere each A shape went (A -> B), counts:')
for s in names:
    c=collections.Counter(y['base'] for x,y in both if x['base']==s)
    top=', '.join('%s:%d'%(k,v) for k,v in c.most_common())
    print('   %-3s %s'%(s,top))
if g.json:
    json.dump(dict(pairs=len(pairs),both_named=n,agree=len(ag),disagree=nd,
                   per_shape=rows,chi2=chi,df=6,
                   in_five=dict(pairs=len(infive),disagreements=infive_dis),
                   touching_H2=dict(pairs=len(cross),disagreements=cross_dis)),open(g.json,'w'),indent=1)

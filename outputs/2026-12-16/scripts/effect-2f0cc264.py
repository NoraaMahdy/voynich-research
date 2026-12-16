import json, collections, math, random, statistics
src=open('/downloads/gen/context_test.py').read().split("if __name__")[0]
ns={}; exec(src,ns)
rows=ns['parse'](); toks=ns['build'](rows)
stems=collections.Counter(x['stem'] for x in toks)
ends=collections.defaultdict(set)
for x in toks: ends[x['stem']].add(x['ending'])
keep={s for s in stems if stems[s]>=10 and len(ends[s])>=2}
by=collections.defaultdict(list)
for x in toks:
    if x['stem'] in keep: by[x['stem']].append(x)
groups=list(by.values())
print('stems',len(groups),'tokens',sum(len(g) for g in groups))
def loo_acc(groups, cov):
    hit=0; n=0
    for g in groups:
        gg=[x for x in g if x[cov] is not None]
        if len(gg)<2: continue
        for i,x in enumerate(gg):
            rest=[y for j,y in enumerate(gg) if j!=i]
            # conditional distribution on the covariate value, fallback to stem-level
            same=[y['ending'] for y in rest if y[cov]==x[cov]]
            pool=same if same else [y['ending'] for y in rest]
            pred=collections.Counter(pool).most_common(1)[0][0]
            hit += (pred==x['ending']); n+=1
    return round(100.0*hit/n,2), n
for cov in ('stem_only','section','prevfam','pos','relbin'):
    if cov=='stem_only':
        hit=0;n=0
        for g in groups:
            for i,x in enumerate(g):
                rest=[y['ending'] for j,y in enumerate(g) if j!=i]
                pred=collections.Counter(rest).most_common(1)[0][0]
                hit+=(pred==x['ending']); n+=1
        print('%-10s LOO accuracy %.2f%% (n=%d)'%(cov,100.0*hit/n,n))
    else:
        a,n=loo_acc(groups,cov); print('%-10s LOO accuracy %.2f%% (n=%d)'%(cov,a,n))
# ending share by section for the two biggest stems
for s in ('ch','qok','sh'):
    if s not in by: continue
    t=collections.defaultdict(collections.Counter)
    for x in by[s]: t[x['section']][x['ending']]+=1
    print(s, {k:dict(v) for k,v in t.items()})

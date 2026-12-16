import collections,random,statistics,json,re
src=open('/downloads/gen/section_hand.py').read().split("\nif __name__=='__main__':")[0]
ns={}; exec(src,ns)
rows=ns['parse']()
N=20000
lines=[]; tot=0
for r in rows:
    if not r['tokens']: continue
    lines.append(r); tot+=len(r['tokens'])
    if tot>=N: break
print('lines %d, tokens %d'%(len(lines),sum(len(r['tokens']) for r in lines)),flush=True)
ev=[]  # (line_idx, pos, n_tokens, tok, section, hand)
per_line=[]
for li,r in enumerate(lines):
    T=r['tokens']; c=0
    for i in range(len(T)-1):
        if T[i]==T[i+1]:
            ev.append((li,i,len(T),T[i],r['section'],r['hand'])); c+=1
    per_line.append(c)
print('immediate repeats: %d in %d lines'%(len(ev),len(lines)),flush=True)
cnt=collections.Counter(per_line)
print('lines with 0 repeats: %d (%.1f%%), 1: %d, 2+: %d, max in one line: %d'%(
    cnt[0],100.0*cnt[0]/len(lines),cnt[1],sum(v for k,v in cnt.items() if k>=2),max(per_line)),flush=True)
srt=sorted(per_line,reverse=True); top10=int(len(lines)*0.1)
print('share of repeats in top 10%% of lines: %.1f%%'%(100.0*sum(srt[:top10])/max(1,len(ev))),flush=True)
# position within line
pos=collections.Counter()
for li,i,L,t,s,h in ev:
    f=i/(L-1) if L>1 else 0
    pos['first third' if f<1/3 else ('last third' if f>=2/3 else 'middle')]+=1
print('position of repeat inside line:',dict(pos),flush=True)
# by section / hand
sec=collections.Counter(); sect=collections.Counter(); hand=collections.Counter(); handt=collections.Counter()
for li,r in enumerate(lines):
    sect[r['section']]+=len(r['tokens']); handt[r['hand']]+=len(r['tokens'])
for li,i,L,t,s,h in ev:
    sec[s]+=1; hand[h]+=1
print('by section (repeats per 1000 tokens):',{k:round(1000.0*sec[k]/sect[k],2) for k in sect},flush=True)
print('by hand (repeats per 1000 tokens):',{k:round(1000.0*hand[k]/handt[k],2) for k in handt},flush=True)
# what repeats
same2=sum(1 for li,i,L,t,s,h in ev if t[-2:]==t[-2:])
tail=collections.Counter(t[-3:] for li,i,L,t,s,h in ev)
head=collections.Counter(t[:2] for li,i,L,t,s,h in ev)
print('\ntop repeated tokens:',collections.Counter(t for li,i,L,t,s,h in ev).most_common(12),flush=True)
print('top tails of repeated tokens:',tail.most_common(8),flush=True)
print('top heads of repeated tokens:',head.most_common(8),flush=True)
# controls: italian, german with 20-token lines
for name,path in (('italian','/downloads/corpus_italian-74c8343b.txt'),('german','/downloads/corpus_german-b35734d1.txt')):
    w=ns['lang_words'](path)[:N]
    L2=[w[i:i+20] for i in range(0,len(w),20)]
    c=0
    for T in L2:
        for i in range(len(T)-1):
            if T[i]==T[i+1]: c+=1
    pc=[sum(1 for i in range(len(T)-1) if T[i]==T[i+1]) for T in L2]
    s=sorted(pc,reverse=True); t10=max(1,int(len(L2)*0.1))
    print('%s: %d immediate repeats in %d lines (20-token lines); top10%% lines hold %.1f%%; max/line %d'%(
        name,c,len(L2),100.0*sum(s[:t10])/max(1,c),max(pc)),flush=True)
json.dump({'repeats':len(ev),'lines':len(lines),'per_line':per_line},open('/downloads/gen/localrep.json','w'))

import sys, json
from collections import Counter
sys.path.insert(0,'/downloads/scripts')
from invariants import su, load_zl
words=load_zl('/downloads/ZL3b-n-7b351ee4.txt')
pairs=[(''.join(u[:2]),''.join(u[-2:])) for u in (su(w) for w in words) if len(u)>=4]
cp=Counter(p for p,s in pairs); cs=Counter(s for p,s in pairs)
topP=[p for p,_ in cp.most_common(20)]; topS=[s for s,_ in cs.most_common(15)]
cc=Counter(pairs)
M=[[cc[(p,s)] for s in topS] for p in topP]
tot=sum(sum(r) for r in M)
print('rows',len(topP),'cols',len(topS),'cells with words',sum(1 for r in M for v in r if v>0),'of',len(topP)*len(topS))
print('words in matrix',tot,'of',len(pairs),'=',round(100*tot/len(pairs),2),'%')
json.dump({'topP':topP,'topS':topS,'M':M,'total':tot,'n':len(pairs)},open('/downloads/work/matrix.json','w'),ensure_ascii=False)
print('topP',topP); print('topS',topS)

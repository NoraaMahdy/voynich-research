#!/usr/bin/env python3
"""Concept split A vs B. Lock: lock.md (2026-12-22). One run."""
import collections, csv, hashlib, json, re
from pathlib import Path
import numpy as np
from scipy.stats import chi2_contingency

HOME = Path.home(); RN = HOME/"workspace/research_notes"
OUTDIR = RN/"sys-concept-split-ab-20261222"
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha(Path(p).read_bytes())
print("BPS-1 SCHEMA HASH:", sha_file(HOME/"workspace/user/files/bps1-schema-v5.json"))
assert sha_file(HOME/"workspace/user/files/bps1-schema-v5.json")=="33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076"
COMPOUNDS=("cth","ckh","cph","cfh","ch","sh")
def clean_ms(text):
    text=re.sub(r"<[^>]*>","",text); text=re.sub(r"\{[^}]*\}","",text)
    text=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",text); text=re.sub(r"@\d+;?","",text)
    text=re.sub(r"[.,\-]"," ",text); text=re.sub(r"[^A-Za-z ]","",text)
    return [w for w in text.split() if w]
def units_of(word):
    out,i=[],0
    while i<len(word):
        for c in COMPOUNDS:
            if word.startswith(c,i): out.append(c); i+=len(c); break
        else: out.append(word[i]); i+=1
    return out

page_L={}; rows=[]
for line in (HOME/"workspace/voynich/test13/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
    mh=re.match(r"<(f[^.>]+)>\s+<!([^>]*)>",line)
    if mh:
        mL=re.search(r"\$L=([AB])\b",mh.group(2))
        page_L[mh.group(1)]=mL.group(1) if mL else None
        continue
    m=re.match(r"<([^,>]+),([^>]+)>\s*(.*)",line)
    if m:
        locus,typ,raw=m.groups(); words=clean_ms(raw)
        if typ in ("@P0","+P0") and len(words)>=4:
            page=locus.split(".")[0]
            rows.append({"locus":locus,"words":words,"page":page,
                         "word_units":[units_of(w) for w in words]})
assert len(rows)==3690 and sum(len(r["words"]) for r in rows)==32396
for r in rows: r["L"]=page_L.get(r["page"])
page_section={}
with (HOME/"workspace/user/files/section-map-pages-ab568f6e.csv").open(newline="",encoding="utf-8") as f:
    for rec in csv.DictReader(f): page_section[rec["page"]]=rec["section"]
for r in rows: r["section"]=page_section[r["page"]]

# original v22 split, verified by reserved hash
by_section=collections.defaultdict(list)
for idx,r in enumerate(rows): by_section[r["section"]].append(idx)
split_of={}
for section,idxs in by_section.items():
    ordered=sorted(idxs,key=lambda i:(sha((rows[i]["locus"]+"42").encode()),i))
    sec_words=sum(len(rows[i]["words"]) for i in idxs)
    n_res=0 if sec_words<200 else (3*len(idxs)+10)//20
    reserved,remaining=ordered[:n_res],ordered[n_res:]
    n_learn=(7*len(remaining)+5)//10
    for i in reserved: split_of[i]="reserved"
    for i in remaining[:n_learn]: split_of[i]="learning"
    for i in remaining[n_learn:]: split_of[i]="selection"
res_loci=sorted(rows[i]["locus"] for i in range(len(rows)) if split_of[i]=="reserved")
assert sha(("\n".join(res_loci)+"\n").encode())=="0ac0864a7dce50ed603ce197b3ec00aa256f8e698fea2249c6f3ac865a3eaba5"

counts={}
for lab in ("A","B",None):
    idx=[i for i,r in enumerate(rows) if r["L"]==lab]
    counts[lab or "unknown"]={"pages":len(set(rows[i]["page"] for i in idx)),
        "lines":len(idx),"words":sum(len(rows[i]["words"]) for i in idx),
        "learning":sum(1 for i in idx if split_of[i]=="learning"),
        "selection":sum(1 for i in idx if split_of[i]=="selection"),
        "reserved":sum(1 for i in idx if split_of[i]=="reserved")}
print("counts",json.dumps(counts))

def a3(learn_idx,res_idx):
    freq=collections.Counter(w for i in learn_idx for w in rows[i]["words"])
    types=sorted([w for w,n in freq.items() if n>=5])
    ctx_vocab=[w for w,_ in freq.most_common(200)]
    ctx_index={w:j for j,w in enumerate(ctx_vocab)}
    def context_matrix(idxs):
        M={w:np.zeros(len(ctx_vocab)) for w in types}
        for i in idxs:
            ws=rows[i]["words"]
            for j,w in enumerate(ws):
                if w not in M: continue
                for k in (j-1,j+1):
                    if 0<=k<len(ws) and ws[k] in ctx_index: M[w][ctx_index[ws[k]]]+=1
        return M
    def norm_vec(v):
        s=v.sum()
        return v if s==0 else np.log1p(v/s*100)
    learn_ctx=context_matrix(learn_idx)
    X=np.array([norm_vec(learn_ctx[w]) for w in types]); K=50
    rng=np.random.default_rng(42)
    centers=[X[rng.integers(len(X))]]
    for _ in range(K-1):
        d=np.min([np.sum((X-c)**2,axis=1) for c in centers],axis=0)
        probs=d/d.sum() if d.sum()>0 else np.ones(len(X))/len(X)
        centers.append(X[rng.choice(len(X),p=probs)])
    C=np.array(centers)
    for _ in range(100):
        dist=np.sum((X[:,None,:]-C[None,:,:])**2,axis=2); lab=np.argmin(dist,axis=1)
        newC=np.array([X[lab==k].mean(axis=0) if np.any(lab==k) else C[k] for k in range(K)])
        if np.allclose(newC,C): C=newC; break
        C=newC
    lab=np.argmin(np.sum((X[:,None,:]-C[None,:,:])**2,axis=2),axis=1)
    cluster_of={w:int(lab[i]) for i,w in enumerate(types)}
    n_clusters=len(set(lab.tolist()))
    res_ctx=context_matrix(res_idx)
    res_freq=collections.Counter(w for i in res_idx for w in rows[i]["words"])
    present=[w for w in types if res_freq.get(w,0)>0 and res_ctx[w].sum()>0]
    res_lab={w:int(np.argmin(np.sum((C-norm_vec(res_ctx[w]))**2,axis=1))) for w in present}
    same_learn=same_both=0
    for a_i in range(len(present)):
        for b_i in range(a_i+1,len(present)):
            a,b=present[a_i],present[b_i]
            if cluster_of[a]==cluster_of[b]:
                same_learn+=1
                if res_lab[a]==res_lab[b]: same_both+=1
    stability=same_both/same_learn if same_learn else 0.0
    sections=sorted(set(rows[i]["section"] for i in res_idx))
    table=np.zeros((K,len(sections)),dtype=int)
    for i in res_idx:
        s=sections.index(rows[i]["section"])
        for w in rows[i]["words"]:
            if w in cluster_of: table[cluster_of[w],s]+=1
    table_nz=table[table.sum(axis=1)>0]
    # drop zero columns for chi2 validity, as scipy requires positive expected
    table_nz=table_nz[:,table_nz.sum(axis=0)>0]
    chi2,p,dof,_=chi2_contingency(table_nz)
    return {"types":len(types),"clusters":n_clusters,"stability":stability,
            "same_learn_pairs":same_learn,"same_both_pairs":same_both,
            "chi2_p":float(p),"present_types":len(present),
            "a3_pass":bool(stability>=0.6 and 20<=n_clusters<=200 and p<0.01)}

def subset_idx(page_label):
    out={}
    for lab in ("A","B"):
        idx=[i for i,r in enumerate(rows) if page_label.get(r["page"])==lab]
        out[lab]=([i for i in idx if split_of[i]=="learning"],
                  [i for i in idx if split_of[i]=="reserved"])
    return out

raw=[]
res={}
for lab,(li,ri) in subset_idx(page_L).items():
    res[lab]=a3(li,ri); print(lab,json.dumps(res[lab]))
    raw.append({"tag":f"concept_{lab}","seed":42,"score":repr(res[lab]["stability"]),
                "map_sha256":sha(("\n".join(rows[i]["locus"] for i in li+ri)+"\n").encode())})

# shuffle control: permute A/B page labels, seeds 1..20
pages_ab=[p for p,v in page_L.items() if v in ("A","B")]
labels=[page_L[p] for p in pages_ab]
diffs=[]
for seed in range(1,21):
    rng=np.random.default_rng(seed); perm=list(labels); rng.shuffle(perm)
    pl=dict(page_L); pl.update(dict(zip(pages_ab,perm)))
    st={}
    for lab,(li,ri) in subset_idx(pl).items():
        st[lab]=a3(li,ri)["stability"]
        raw.append({"tag":f"shuffle_{lab}","seed":seed,"score":repr(st[lab]),
                    "map_sha256":sha((",".join(perm)+f"|{seed}|{lab}").encode())})
    diffs.append(abs(st["A"]-st["B"])); print("shuffle",seed,st,"diff",diffs[-1])

obs_diff=abs(res["A"]["stability"]-res["B"]["stability"])
summary={"counts":counts,"A":res["A"],"B":res["B"],
 "stability_diff_A_minus_B":res["A"]["stability"]-res["B"]["stability"],
 "abs_diff":obs_diff,"shuffle_diffs":diffs,
 "shuffle_max":max(diffs),"shuffle_mean":sum(diffs)/len(diffs),
 "obs_exceeds_all_shuffle":bool(obs_diff>max(diffs)),
 "a3_differs":bool(res["A"]["a3_pass"]!=res["B"]["a3_pass"])}
summary["verdict"]=("DIFFERENCE" if (summary["a3_differs"] or summary["obs_exceeds_all_shuffle"])
                    else "NO_DIFFERENCE_SHOWN")
with (OUTDIR/"raw_results.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=["tag","seed","score","map_sha256"]); w.writeheader(); w.writerows(raw)
(OUTDIR/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
print("raw_rows",len(raw),"raw_sha256",sha_file(OUTDIR/"raw_results.csv"))
print("summary_sha256",sha_file(OUTDIR/"summary.json"))

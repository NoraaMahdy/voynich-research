#!/usr/bin/env python3
"""تشغيل تسجيل phase-reset-delta1-prereg-20261218 كاملًا ببواباته بترتيبها.
عدد تغييرات البوابات اليوم واحد. قابل للاستئناف لكل صعود."""
import ast, collections, csv, hashlib, json, math, re, statistics, struct
import subprocess, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
print("BPS-1 SCHEMA HASH: 33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076", flush=True)

# ---------- بوابات K3/A2/A3 والملف الخام (تعريفات المواصفة المستقبلية 2026-12-16) ----------
def gate_k3_a2(gap1,gap2,diff1,diff2):
    """عتبة 0.02 لو الفجوتين أكبر من 0.04، و0.01 لو فجوة أصغر من 0.04 أو تساويها.
    K3 تضرب لو الفرقين أصغر من العتبة أو يساووها: INVALID-K3 مع مراجعة بشرية،
    A2 ساقطة، وA3 ما تتحسبش. A2 تنجح فقط لو K3 ما ضربتش."""
    threshold=0.02 if (gap1>0.04 and gap2>0.04) else 0.01
    fires=diff1<=threshold and diff2<=threshold
    return dict(fires=fires,threshold=threshold,a2_pass=not fires,
                verdict="INVALID-K3 مع مراجعة بشرية" if fires else None)
def gate_a3(rate_percent,coverage_percent,chain,y95_percent):
    """A3: معدل لا يقل عن max(50%, max(Y95)+2σ) وتغطية لا تقل عن 50% وسلسلة لا تقل عن 20.
    σ انحراف عيني بمقام n-1 لقيم Y95 غير المقربة."""
    if len(y95_percent)!=95: raise ValueError("A3 needs exactly 95 Y values")
    sigma=statistics.stdev(y95_percent); limit=max(50.0,max(y95_percent)+2*sigma)
    ok=rate_percent>=limit and coverage_percent>=50 and chain>=20
    return dict(ok=ok,limit=limit,sigma=sigma,
                verdict="قبول ناجح" if ok else "INVALID-A3")
def entropy_stats(word_symbol_lists):
    flat=[s for w in word_symbol_lists for s in w]
    cnt=collections.Counter(flat); n=len(flat)
    h0=-sum((c/n)*math.log2(c/n) for c in cnt.values())
    pairs=[(w[i],w[i+1]) for w in word_symbol_lists for i in range(len(w)-1)]
    pc=collections.Counter(pairs); first=collections.Counter(a for a,b in pairs)
    h1w=-sum((c/len(pairs))*math.log2(c/first[a]) for (a,b),c in pc.items())
    return h0,h1w
def raw_row(rec):
    return dict(tag=f"{rec['dataset']}-L{rec['length']}-{rec['id']}",seed=rec["seed"],
                score=rec["selection_score"],
                map_sha256=hashlib.sha256(bytes(rec["map"])).hexdigest())
def write_raw(records,path):
    rows=[raw_row(r) for r in sorted({r["id"]:r for r in records}.values(),key=lambda r:r["id"])]
    with open(path,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["tag","seed","score","map_sha256"]); w.writeheader(); w.writerows(rows)
    return rows
def synthetic_checks():
    checks=[]
    def ck(name,cond): checks.append((name,bool(cond)))
    # K3: تساوي الفرقين بالعتبة يضرب ويوقف، وA3 ما تتحسبش
    called=[]
    def flow(k3in):
        called.clear(); called.append("K3_A2")
        g=gate_k3_a2(*k3in)
        if g["fires"]: return g["verdict"],list(called),g
        called.append("A3"); a=gate_a3(60.0,55.0,25,[40.0]*95)
        return a["verdict"],list(called),g
    v,trace,g=flow((0.05,0.06,0.02,0.02))
    ck("k3_diff_equality_fires_invalid_k3",v=="INVALID-K3 مع مراجعة بشرية" and g["fires"] and not g["a2_pass"])
    ck("k3_equality_a3_not_computed",trace==["K3_A2"])
    v,trace,g=flow((0.04,0.06,0.01,0.01))
    ck("k3_gap_eq_004_threshold_001",g["threshold"]==0.01 and g["fires"] and trace==["K3_A2"])
    v,trace,g=flow((0.04,0.06,0.015,0.001))
    ck("k3_gap_eq_004_above_001_passes_to_a3",g["threshold"]==0.01 and not g["fires"] and g["a2_pass"] and trace==["K3_A2","A3"] and v=="قبول ناجح")
    v,trace,g=flow((0.05,0.06,0.021,0.001))
    ck("k3_one_diff_above_threshold_passes",g["threshold"]==0.02 and not g["fires"] and trace==["K3_A2","A3"])
    ck("k3_both_below_threshold_fires",gate_k3_a2(0.05,0.06,0.019,0.0)["fires"])
    # A3: كل شرط لوحده والحد الحاكم
    ck("a3_all_pass",gate_a3(60.0,55.0,25,[40.0]*95)["ok"])
    ck("a3_fail_rate",not gate_a3(49.9,55.0,25,[40.0]*95)["ok"])
    ck("a3_fail_coverage",not gate_a3(60.0,49.9,25,[40.0]*95)["ok"])
    ck("a3_fail_chain",not gate_a3(60.0,55.0,19,[40.0]*95)["ok"])
    ck("a3_boundaries_pass",gate_a3(50.0,50.0,20,[40.0]*95)["ok"])
    y95=[49.0]+[47.0]*47+[49.0]*47; a=gate_a3(0.0,100.0,99,y95)
    ck("a3_limit_formula",abs(a["limit"]-max(50.0,49.0+2*a["sigma"]))<1e-12 and not a["ok"])
    ck("a3_at_limit_passes",gate_a3(a["limit"],50.0,20,y95)["ok"])
    ck("a3_fail_verdict_invalid_a3",gate_a3(0.0,0.0,0,[40.0]*95)["verdict"]=="INVALID-A3")
    # الملف الخام: صف لكل صعود بالحقول الأربعة
    import tempfile,os
    recs=[dict(id=2,dataset="ciphered",length=5,seed=222,selection_score=-2.5,map=[1,2,3]),
          dict(id=1,dataset="manuscript",length=6,seed=111,selection_score=-3.5,map=[3,2,1]),
          dict(id=1,dataset="manuscript",length=6,seed=111,selection_score=-3.5,map=[3,2,1])]
    with tempfile.TemporaryDirectory() as td:
        p=os.path.join(td,"raw.csv"); rows=write_raw(recs,p)
        text=open(p,encoding="utf-8").read().strip().splitlines()
    ck("raw_one_row_per_ascent",len(rows)==2 and len(text)==3)
    ck("raw_header_fields",text[0]=="tag,seed,score,map_sha256")
    ck("raw_row_values",rows[0]["tag"]=="manuscript-L6-1" and rows[0]["seed"]==111
       and rows[0]["score"]==-3.5 and rows[0]["map_sha256"]==hashlib.sha256(bytes([3,2,1])).hexdigest())
    ck("raw_sorted_by_id",[r["tag"] for r in rows]==["manuscript-L6-1","ciphered-L5-2"])
    # entropy تعريف H0/H1w
    h0,h1w=entropy_stats([[0,1],[0,1]])
    ck("entropy_h0_h1w",abs(h0-1.0)<1e-12 and abs(h1w-0.0)<1e-12)
    return checks
if "--synthetic" in sys.argv:
    _checks=synthetic_checks(); _failed=[n for n,ok in _checks if not ok]
    for _n,_ok in _checks: print(f"{'PASS' if _ok else 'FAIL'} {_n}",flush=True)
    print(f"synthetic {len(_checks)-len(_failed)}/{len(_checks)} failed={_failed}",flush=True)
    print("real_ascents=0 manuscript_runs=0",flush=True)
    raise SystemExit(1 if _failed else 0)

HOME=Path.home(); HERE=Path(__file__).resolve().parent
DATA=HERE/"voynich-italian-periodic-phase-reset-delta1-run-20261218-data"; DATA.mkdir(exist_ok=True)
ITALIAN="abcdefghilmnopqrstuvz"; IT={c:i for i,c in enumerate(ITALIAN)}
COMPOUNDS=("cth","ckh","cph","cfh","ch","sh")
CONTROL_UNITS=["a_A","a_B","b","c_A","c_B","d","e_A","e_B","f","g","h","i_A","i_B","l_A","l_B","m","n_A","n_B","o_A","o_B","p","q","r_A","r_B","s_A","s_B","t_A","t_B","u","v","z"]
DUPLICATED=set("aeionrtslc"); SHIFTS=[19,8,11,2,8]
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_text(t): return sha(t.encode())
# نواة المحرك المقيد المسجلة من سكربت K1 بنفس النص
k1src=(HERE/"voynich-italian-periodic-k1-real-control-20261217.py").read_text(encoding="utf-8")
C_SRC=[n.value.value for n in ast.parse(k1src).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="C_SRC"][0]
(DATA/"kernel.c").write_text(C_SRC,encoding="utf-8")
subprocess.run(["gcc","-O3","-march=native","-fno-math-errno","-o",str(DATA/"kernel"),str(DATA/"kernel.c"),"-lm"],check=True)
print("kernel sha",sha(C_SRC.encode()),flush=True)

def clean_words(text):
    text=re.sub(r"<[^>]*>","",text); text=re.sub(r"\{[^}]*\}","",text)
    text=re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",text)
    text=re.sub(r"@\d+;?","",text); text=re.sub(r"[.,\-]"," ",text)
    text=re.sub(r"[^A-Za-z ]","",text)
    return [w for w in text.split() if w]
def units_of(word):
    out,i=[],0
    while i<len(word):
        for c in COMPOUNDS:
            if word.startswith(c,i): out.append(c); i+=len(c); break
        else: out.append(word[i]); i+=1
    return out
def ctx_code(prev):
    if not prev: return 0
    if len(prev)==1: return 1+prev[0]
    if len(prev)==2: return 22+prev[0]*21+prev[1]
    return 463+prev[0]*441+prev[1]*21+prev[2]
def build_model(lines,delta):
    counts=collections.Counter(); totals=collections.Counter()
    for line in lines:
        for w in line:
            ids=[IT[c] for c in w]
            for i,c in enumerate(ids):
                cd=ctx_code(ids[max(0,i-3):i]); counts[(cd,c)]+=1; totals[cd]+=1
    logp=[0.0]*(9724*21)
    for cd in range(9724):
        den=totals.get(cd,0)+21*delta
        for c in range(21): logp[cd*21+c]=math.log2((counts.get((cd,c),0)+delta)/den)
    return logp
def word_bits(dec,logp):
    return sum(logp[ctx_code(dec[max(0,i-3):i])*21+dec[i]] for i in range(len(dec)))

zl=HOME/"workspace/voynich/test13/ZL3b-n.txt"; rows=[]
for line in zl.read_text(encoding="utf-8").splitlines():
    m=re.match(r"<([^,>]+),([^>]+)>\s*(.*)",line)
    if m:
        locus,typ,raw=m.groups(); words=clean_words(raw)
        if typ in ("@P0","+P0") and len(words)>=4:
            rows.append(dict(locus=locus,words=words,word_units=[units_of(w) for w in words],page=locus.split(".")[0]))
unit_counts=collections.Counter(u for r in rows for w in r["word_units"] for u in w)
UNIT_LIST=sorted(unit_counts); UIDX={u:i for i,u in enumerate(UNIT_LIST)}
preflight=(len(rows),sum(len(r["words"]) for r in rows),sum(unit_counts.values()))
assert preflight==(3690,32396,146741) and len(UNIT_LIST)==31, preflight
page_section={}
with (HOME/"workspace/user/files/section-map-pages-ab568f6e.csv").open(newline="",encoding="utf-8") as f:
    for rec in csv.DictReader(f): page_section[rec["page"]]=rec["section"]
by_section=collections.defaultdict(list)
for idx,r in enumerate(rows): by_section[page_section[r["page"]]].append(idx)
split_of={}
for section,idxs in by_section.items():
    ordered=sorted(idxs,key=lambda i:(sha_text(rows[i]["locus"]+"42"),rows[i]["locus"]))
    sec_words=sum(len(rows[i]["words"]) for i in idxs)
    n_res=0 if sec_words<200 else (3*len(idxs)+10)//20
    rest=ordered[n_res:]; n_learn=(7*len(rest)+5)//10
    for i in ordered[:n_res]: split_of[i]=2
    for i in rest[:n_learn]: split_of[i]=0
    for i in rest[n_learn:]: split_of[i]=1
ms_words=[(li,tuple(UIDX[u] for u in wu)) for li,r in enumerate(rows) for wu in r["word_units"]]
ms_split=[split_of[li] for li,_ in ms_words]
assert sum(len(u) for (li,u),s in zip(ms_words,ms_split) if s==1)==37597

dante_path=HOME/"workspace/user/files/dante_petrocchi_commedia_clean_D-aa74330e.txt"
manzoni_path=HOME/"workspace/user/files/manzoni_1840_clean_D-76233f8f.txt"
assert sha(dante_path.read_bytes())=="a14cf6079a71b2c97c6819ee7c4978de2b11415fda34675503e20294f7a26cd1"
assert sha(manzoni_path.read_bytes())=="cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678"
dante_lines=[l.split() for l in dante_path.read_text(encoding="utf-8").splitlines()]
manzoni_lines=[l.split() for l in manzoni_path.read_text(encoding="utf-8").splitlines()]
logp=build_model(dante_lines,1.0); model_bytes=struct.pack("<%dd"%len(logp),*logp)
(DATA/"model_dante.bin").write_bytes(model_bytes)
def normalize_word(w):
    w=unicodedata.normalize("NFD",w.lower())
    return "".join(c for c in w if unicodedata.category(c)!="Mn")
freq=HOME/"workspace/goals/voynich-language-solution-nightly-reading-work/hidden_files/v24-run/inputs/it_full.txt"
real,seen=[],[]
seen=set()
for line in freq.read_text(encoding="utf-8",errors="replace").splitlines():
    parts=line.split()
    if not parts: continue
    w=normalize_word(parts[0])
    if w and all(c in IT for c in w) and w not in seen:
        seen.add(w); real.append(w)
        if len(real)>=20000: break
assert len(real)==20000
(DATA/"words.txt").write_text("\n".join(real)+"\n",encoding="utf-8")
real_set=set(real)

# مشفّر بطور مصفّر عند حدود الكلمة
cidx={u:i for i,u in enumerate(CONTROL_UNITS)}
ci_words=[]; ci_truth=[]; gl=0
for li,line in enumerate(manzoni_lines):
    for w in line:
        units=[]
        for pi,ch in enumerate(w):
            if ch in DUPLICATED:
                variant=hashlib.sha256((str(gl)+"42").encode()).digest()[-1]%2
                name=f"{ch}_{'B' if variant else 'A'}"
            else: name=ch
            units.append((cidx[name]+SHIFTS[pi%5])%31); gl+=1
        ci_words.append((li,tuple(units))); ci_truth.append(w)
assert gl==1017617
N=len(manzoni_lines); n_res=(3*N+10)//20; n_learn_c=(7*(N-n_res)+5)//10
ordered=sorted(range(N),key=lambda i:(sha_text(str(i)+"42"),i)); csplit={}
for i in ordered[:n_res]: csplit[i]=2
for i in ordered[n_res:n_res+n_learn_c]: csplit[i]=0
for i in ordered[n_res+n_learn_c:]: csplit[i]=1
ci_split=[csplit[li] for li,_ in ci_words]

def scrambled(c):
    out=[]
    for i,(li,ids) in enumerate(ms_words):
        arr=list(ids)
        if len(arr)>=2:
            orig=list(arr)
            for k in range(len(arr)-1,0,-1):
                h=hashlib.sha256(f"42|control|{c}|word|{i}|{k}".encode()).digest()
                r=int.from_bytes(h[:8],"big")%(k+1); arr[k],arr[r]=arr[r],arr[k]
            if arr==orig and len(set(arr))>1: arr=arr[1:]+arr[:1]
        out.append((li,tuple(arr)))
    return out

DATASETS={"manuscript":(ms_words,ms_split),"ciphered":(ci_words,ci_split)}
for c in range(1,101): DATASETS[f"control{c}"]=(scrambled(c),ms_split)

def cells_of(units,L): return tuple((pi%L)*31+u for pi,u in enumerate(units))
PREP={}
def prep(ds,L):
    if (ds,L) in PREP: return PREP[(ds,L)]
    words,splits=DATASETS[ds]
    types=collections.Counter(cells_of(u,L) for (li,u),s in zip(words,splits) if s==0)
    sel=collections.Counter(cells_of(u,L) for (li,u),s in zip(words,splits) if s==1)
    n_learn=sum(cnt*len(c) for c,cnt in types.items()); n_sel=sum(cnt*len(c) for c,cnt in sel.items())
    cellcnt=[0]*(L*31)
    for cells,cnt in types.items():
        for c in cells: cellcnt[c]+=cnt
    multiset=[]
    for ch in ITALIAN: multiset+=[IT[ch]]*(2 if ch in DUPLICATED else 1)
    ranked=sorted(multiset,key=lambda x:(-logp[x],x)); base=[0]*(L*31)
    for p in range(L):
        cs=sorted(range(p*31,(p+1)*31),key=lambda c:(-cellcnt[c],c))
        for c,letter in zip(cs,ranked): base[c]=letter
    tp=DATA/f"types_{ds}_L{L}.bin"
    with open(tp,"wb") as f:
        f.write(struct.pack("<i",len(types)))
        for cells,cnt in types.items():
            f.write(struct.pack("<ii",cnt,len(cells))); f.write(struct.pack("<%dH"%len(cells),*cells))
    (DATA/f"base_{ds}_L{L}.bin").write_bytes(bytes(base))
    PREP[(ds,L)]=(types,sel,n_learn,n_sel,base)
    return PREP[(ds,L)]

def ascent_seed(j): return int.from_bytes(hashlib.sha256(f"42|ascent|{j}".encode()).digest()[:8],"big")
def run_ascent(job):
    j,ds,L=job; out_path=DATA/f"ascent_{j:04d}.json"
    if out_path.exists(): return json.loads(out_path.read_text(encoding="utf-8"))
    types,sel,n_learn,n_sel,base=prep(ds,L)
    seeds=[int.from_bytes(hashlib.sha256(f"42|constrained|{j}|freq|{r}".encode()).digest()[:8],"big") for r in range(1,101)]
    sp=DATA/f"seeds_{j:04d}.bin"; sp.write_bytes(struct.pack("<100Q",*seeds))
    out=subprocess.run([str(DATA/"kernel"),str(L),"10",str(n_learn),str(DATA/"model_dante.bin"),
                        str(DATA/"words.txt"),str(DATA/f"types_{ds}_L{L}.bin"),str(sp),
                        str(DATA/f"base_{ds}_L{L}.bin")],capture_output=True,text=True,check=True).stdout
    (DATA/f"out_{j:04d}.txt").write_text(out,encoding="utf-8")
    lines=out.splitlines(); best=[l for l in lines if l.startswith("BEST")][0]
    mult=[l for l in lines if l.startswith("MULTCHECK")][0]; bp=best.split()
    mp=[int(x) for x in best.split(" map ")[1].split(",")]
    sel_bits=sum(cnt*word_bits([mp[c] for c in cells],logp) for cells,cnt in sel.items())
    rec=dict(id=j,dataset=ds,length=L,seed=ascent_seed(j),j_value=float(bp[4]),hits=int(bp[6]),
             multcheck=mult,selection_bits=sel_bits,selection_denominator=n_sel,
             selection_score=sel_bits/n_sel,n_learn=n_learn,map=mp)
    tmp=out_path.with_suffix(".tmp"); tmp.write_text(json.dumps(rec),encoding="utf-8"); tmp.replace(out_path)
    print(f"ascent {j} {ds} L{L} sel {rec['selection_score']:.6f}",flush=True)
    return rec
def run_jobs(jobs):
    # تجهيز الأنواع قبل التوازي
    for j,ds,L in jobs: prep(ds,L)
    with ProcessPoolExecutor(max_workers=4) as ex: return list(ex.map(run_ascent,jobs))
def choose(scan):
    table=[]
    for L in range(1,13):
        recs=[r for r in scan if r["length"]==L]
        best=sorted(recs,key=lambda r:(-r["selection_bits"],r["seed"],r["id"]))[0]
        bic=best["selection_bits"]-0.5*(L*31)*math.log2(best["n_learn"])
        table.append(dict(length=L,best_id=best["id"],selection_bits=best["selection_bits"],
                          denominator=best["selection_denominator"],score=best["selection_score"],bic=bic))
    return max(table,key=lambda r:(r["bic"],-r["length"]))["length"],table
def best_final(finals):
    return sorted(finals,key=lambda r:(-r["selection_score"],r["seed"],r["id"]))[0]

ALL_RECORDS=[]
def main():
    global ALL_RECORDS
    summary=dict(spec="phase-reset-delta1-prereg-20261218",gate_changes_today=1,
                 delta_label="اختيار δ تساوي 1.0 اختيار بعد رؤية نتيجة تشخيص التنعيم",
                 oldcode_sensitivity="حساسية — كود قديم، بلا حكم",
                 preflight=preflight,gates=[])
    # مسح ونهائيات المخطوط والمشفّر (لازمين قبل K1)
    ms_scan=run_jobs([(1+(L-1)*5+i,"manuscript",L) for L in range(1,13) for i in range(5)]); ALL_RECORDS+=ms_scan
    ms_len,ms_table=choose(ms_scan); summary["ms_length"]=ms_len; summary["ms_bic"]=ms_table
    ms_extra=run_jobs([(61+i,"manuscript",ms_len) for i in range(15)]); ALL_RECORDS+=ms_extra
    ms_finals=[r for r in ms_scan if r["length"]==ms_len]+ms_extra
    ci_scan=run_jobs([(76+(L-1)*5+i,"ciphered",L) for L in range(1,13) for i in range(5)]); ALL_RECORDS+=ci_scan
    ci_len,ci_table=choose(ci_scan); summary["ci_length"]=ci_len; summary["ci_bic"]=ci_table
    ci_extra=run_jobs([(136+i,"ciphered",ci_len) for i in range(15)]); ALL_RECORDS+=ci_extra
    ci_finals=[r for r in ci_scan if r["length"]==ci_len]+ci_extra
    ms_best=best_final(ms_finals); ci_best=best_final(ci_finals)
    summary["ms_best"]={k:v for k,v in ms_best.items() if k!="map"}
    summary["ci_best"]={k:v for k,v in ci_best.items() if k!="map"}
    # K1
    x_num=x_den=0
    for (li,units),truth in zip(ci_words,ci_truth):
        cells=cells_of(units,ci_len)
        for c,ch in zip(cells,truth):
            x_den+=1
            if ITALIAN[ci_best["map"][c]]==ch: x_num+=1
    k1=ci_len in (5,10,15) and x_num/x_den>=0.90
    summary["gates"].append(dict(gate="K1",pass_=k1,x_num=x_num,x_den=x_den,ci_length=ci_len))
    if not k1: summary["verdict"]="STOP-K1"; finish(summary); return
    # صلاحية التنعيم على فك أفضل مخطوط في الاختيار
    dec_words=[]
    for (li,units),s in zip(ms_words,ms_split):
        if s==1: dec_words.append([ms_best["map"][c] for c in cells_of(units,ms_len)])
    sm={}
    for alt in (0.1,10.0):
        lp_alt=build_model(dante_lines,alt); diffs=[]
        for dec in dec_words:
            for i in range(len(dec)):
                cd=ctx_code(dec[max(0,i-3):i])
                diffs.append(lp_alt[cd*21+dec[i]]-logp[cd*21+dec[i]])
        mean=statistics.fmean(diffs); thr=0.5*statistics.stdev(diffs)/math.sqrt(len(diffs))
        sm[str(alt)]=dict(mean=mean,threshold=thr,n=len(diffs),pass_=mean<=thr)
    sm_ok=all(v["pass_"] for v in sm.values())
    summary["gates"].append(dict(gate="smoothing",pass_=sm_ok,alternatives=sm))
    if not sm_ok: summary["verdict"]="INVALID-smoothing"; finish(summary); return
    # Y
    y_words=[w for (li,u),w,s in zip(ci_words,ci_truth,ci_split) if s==1]
    y_num=sum(1 for w in y_words if w in real_set); y_den=len(y_words)
    y_ok=y_num/y_den>=0.70
    summary["gates"].append(dict(gate="Y",pass_=y_ok,y_num=y_num,y_den=y_den))
    if not y_ok: summary["verdict"]="INVALID-Y"; finish(summary); return
    # K2 متماثلة: بار 6..100 كل واحد 20، معايرة 1..5 كل واحد 20 (تسجيل فقط)
    bar_jobs=[]; j=151
    for c in range(6,101):
        for i in range(20): bar_jobs.append((j,f"control{c}",ms_len)); j+=1
    bar=run_jobs(bar_jobs); ALL_RECORDS+=bar
    cal_jobs=[]
    for c in range(1,6):
        for i in range(20): cal_jobs.append((j,f"control{c}",ms_len)); j+=1
    cal=run_jobs(cal_jobs); ALL_RECORDS+=cal
    bar_bests=[]
    for c in range(6,101):
        recs=[r for r in bar if r["dataset"]==f"control{c}"]
        bar_bests.append(best_final(recs)["selection_score"])
    bar_q=sorted(bar_bests,reverse=True)[4]
    above=sum(1 for b in bar_bests if b>=ms_best["selection_score"])
    k2=ms_best["selection_score"]>bar_q
    summary["gates"].append(dict(gate="K2",pass_=k2,manuscript_max=ms_best["selection_score"],
                                 bar_q=bar_q,bar_above_or_equal=above,bar_den=95,
                                 calibration_bests=[best_final([r for r in cal if r["dataset"]==f"control{c}"])["selection_score"] for c in range(1,6)]))
    if not k2: summary["verdict"]="لا إشارة فوق الضجيج عند K2"; finish(summary); return
    # K3/A2: فرقا H0/H1w بين فك أفضل خريطة على النص الكامل والمخطوط، وفجوتاهما بين دانتي والمخطوط
    def decode_word(units,rec):
        return "".join(ITALIAN[rec["map"][c]] for c in cells_of(units,rec["length"]))
    ms_unit_words=[list(u) for li,u in ms_words]
    dec_words=[decode_word(u,ms_best) for li,u in ms_words]
    dante_words=[w for line in dante_lines for w in line]
    ms_h0,ms_h1w=entropy_stats(ms_unit_words)
    dec_h0,dec_h1w=entropy_stats([list(w) for w in dec_words])
    it_h0,it_h1w=entropy_stats([list(w) for w in dante_words])
    gap1,gap2=abs(it_h0-ms_h0),abs(it_h1w-ms_h1w)
    diff1,diff2=abs(dec_h0-ms_h0),abs(dec_h1w-ms_h1w)
    k3=gate_k3_a2(gap1,gap2,diff1,diff2)
    summary["gates"].append(dict(gate="K3_A2",pass_=not k3["fires"],a2_pass=k3["a2_pass"],
        ms_h0=ms_h0,ms_h1w=ms_h1w,dec_h0=dec_h0,dec_h1w=dec_h1w,it_h0=it_h0,it_h1w=it_h1w,
        gap1=gap1,gap2=gap2,diff1=diff1,diff2=diff2,threshold=k3["threshold"],fires=k3["fires"]))
    if k3["fires"]: summary["verdict"]=k3["verdict"]; finish(summary); return
    # A3 أخيرًا على المحجوزة بس
    held_lines=[i for i in range(len(rows)) if split_of[i]==2]
    held_decoded=[[decode_word(tuple(UIDX[u] for u in wu),ms_best) for wu in rows[i]["word_units"]]
                  for i in held_lines]
    flat=[w for line in held_decoded for w in line]
    r_num=sum(1 for w in flat if w in real_set); r_den=len(flat); rate=100.0*r_num/r_den
    types={w for w in flat}; cov_num=len(types & real_set); coverage=100.0*cov_num/len(types)
    chain=best_chain=0
    for line in held_decoded:
        chain=0
        for w in line:
            chain=chain+1 if w in real_set else 0
            best_chain=max(best_chain,chain)
    y95=[]
    for c in range(6,101):
        rec=best_final([r for r in bar if r["dataset"]==f"control{c}"])
        words,splits=DATASETS[f"control{c}"]
        sel_words=[decode_word(u,rec) for (li,u),s in zip(words,splits) if s==1]
        y95.append(100.0*sum(1 for w in sel_words if w in real_set)/len(sel_words))
    a3=gate_a3(rate,coverage,best_chain,y95)
    summary["gates"].append(dict(gate="A3",pass_=a3["ok"],rate_num=r_num,rate_den=r_den,rate=rate,
        cov_num=cov_num,cov_den=len(types),coverage=coverage,chain=best_chain,
        y95=y95,sigma=a3["sigma"],limit=a3["limit"]))
    summary["verdict"]=a3["verdict"]; finish(summary)
def finish(summary):
    raw_path=DATA/"raw_results.csv"; rows=write_raw(ALL_RECORDS,raw_path)
    summary["raw_file"]=str(raw_path); summary["raw_rows"]=len(rows)
    summary["raw_sha256"]=sha(raw_path.read_bytes())
    (DATA/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=1),encoding="utf-8")
    print(json.dumps({k:summary.get(k) for k in ("verdict","ms_length","ci_length")},ensure_ascii=False),flush=True)
    for g in summary["gates"]: print(g,flush=True)
if __name__=="__main__": main()

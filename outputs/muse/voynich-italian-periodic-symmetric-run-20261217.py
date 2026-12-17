#!/usr/bin/env python3
"""تشغيل الصعودات الحقيقية الـ2112 بK2 متماثلة — الدوري الإيطالي — المواصفة المستقبلية الواحدة.
قرارا نورا 2026-12-16: INVALID-K3 مع مراجعة بشرية؛ فجوة 0.04 بالضبط عتبتها
0.01 وفرق يساوي العتبة بالضبط ضرب K3. قابل للاستئناف: كل صعود في ملف JSON.
"""
import collections, csv, hashlib, json, math, re, statistics, struct, subprocess
import sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

print("BPS-1 SCHEMA HASH: 33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076", flush=True)
HOME = Path.home(); HERE = Path(__file__).resolve().parent
DATA = HERE / "voynich-italian-periodic-symmetric-run-20261217-data"
OLD = HERE / "voynich-italian-periodic-delta001-run-20261217-data"
K1DATA = HERE / "voynich-italian-periodic-k1-real-control-20261217-data"
DATA.mkdir(exist_ok=True)
ITALIAN = "abcdefghilmnopqrstuvz"; IT = {c: i for i, c in enumerate(ITALIAN)}
COMPOUNDS = ("cth", "ckh", "cph", "cfh", "ch", "sh")
CONTROL_UNITS = ["a_A","a_B","b","c_A","c_B","d","e_A","e_B","f","g","h","i_A","i_B","l_A","l_B","m","n_A","n_B","o_A","o_B","p","q","r_A","r_B","s_A","s_B","t_A","t_B","u","v","z"]
DUPLICATED = set("aeionrtslc"); SHIFTS = [19, 8, 11, 2, 8]
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_text(t): return sha(t.encode())

C_SRC = r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
static int n, Lglob;
static uint8_t *unit_, *pos_, *split_;
static int32_t *gidx_;
static double *logp;
static uint8_t *map_;
static uint64_t splitmix64(uint64_t *x){
    uint64_t z = (*x += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}
static int phase_of(int i){ return (int)(gidx_[i] % Lglob); }
static int letter_at(int i,int cp,int cu,int cl){
    if(cl>=0 && phase_of(i)==cp && unit_[i]==cu) return cl;
    return map_[phase_of(i)*31 + unit_[i]];
}
static double score_pos(int i,int cp,int cu,int cl){
    int cur = letter_at(i,cp,cu,cl); int p = pos_[i]; int ctx;
    if(p==0) ctx=0;
    else if(p==1) ctx=1+letter_at(i-1,cp,cu,cl);
    else if(p==2) ctx=1+21+letter_at(i-2,cp,cu,cl)*21+letter_at(i-1,cp,cu,cl);
    else ctx=1+21+441+letter_at(i-3,cp,cu,cl)*441+letter_at(i-2,cp,cu,cl)*21+letter_at(i-1,cp,cu,cl);
    return logp[ctx*21+cur];
}
int main(int argc,char**argv){
    printf("BPS-1 SCHEMA HASH: 33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076\n");
    if(argc!=5){fprintf(stderr,"usage: ascent dataset model L seed\n");return 2;}
    Lglob=atoi(argv[3]); uint64_t seed=strtoull(argv[4],NULL,10);
    FILE*f=fopen(argv[1],"rb"); if(!f){perror("dataset");return 2;}
    if(fread(&n,4,1,f)!=1) return 2;
    unit_=malloc(n); pos_=malloc(n); split_=malloc(n); gidx_=malloc(4*(size_t)n);
    if(fread(unit_,1,n,f)!=(size_t)n) return 2;
    if(fread(pos_,1,n,f)!=(size_t)n) return 2;
    if(fread(split_,1,n,f)!=(size_t)n) return 2;
    if(fread(gidx_,4,n,f)!=(size_t)n) return 2;
    fclose(f);
    logp=malloc(sizeof(double)*9724*21);
    f=fopen(argv[2],"rb"); if(!f){perror("model");return 2;}
    if(fread(logp,sizeof(double),9724*21,f)!=9724*21) return 2;
    fclose(f);
    map_=malloc(Lglob*31);
    uint64_t state=seed;
    const uint64_t limit=(UINT64_MAX/21)*21;
    for(int p=0;p<Lglob;p++) for(int u=0;u<31;u++){
        uint64_t raw; do{ raw=splitmix64(&state); }while(raw>=limit);
        map_[p*31+u]=(uint8_t)(raw%21);
    }
    long n_learn=0,n_sel=0;
    for(int i=0;i<n;i++){ if(split_[i]==0)n_learn++; else if(split_[i]==1)n_sel++; }
    int groups=Lglob*31;
    int *counts=calloc(groups,sizeof(int));
    for(int i=0;i<n;i++) if(split_[i]==0) counts[phase_of(i)*31+unit_[i]]++;
    int *starts=malloc(sizeof(int)*(groups+1)); starts[0]=0;
    for(int g=0;g<groups;g++) starts[g+1]=starts[g]+counts[g];
    int *occ=malloc(sizeof(int)*(starts[groups]>0?starts[groups]:1));
    int *fill=malloc(sizeof(int)*groups); memcpy(fill,starts,sizeof(int)*groups);
    for(int i=0;i<n;i++) if(split_[i]==0){int g=phase_of(i)*31+unit_[i]; occ[fill[g]++]=i;}
    int *visited=calloc(n,sizeof(int)); int visit_token=0;
    int *affected=malloc(sizeof(int)*n);
    for(int sweep=1;sweep<=200;sweep++){
        double gain=0;
        for(int p=0;p<Lglob;p++) for(int u=0;u<31;u++){
            int g=p*31+u, na=0; visit_token++;
            for(int oi=starts[g];oi<starts[g+1];oi++){
                int i=occ[oi];
                for(int d=0;d<=3;d++){
                    int j=i+d; if(j>=n) break; if(pos_[j]<d) break;
                    if(split_[j]!=0) continue;
                    if(visited[j]!=visit_token){visited[j]=visit_token; affected[na++]=j;}
                }
            }
            double old_sum=0;
            for(int a=0;a<na;a++) old_sum+=score_pos(affected[a],-1,-1,-1);
            int cur=map_[g], best_letter=0; double best_delta=-1e100;
            for(int cand=0;cand<21;cand++){
                double delta;
                if(cand==cur) delta=0;
                else{ double ns=0;
                    for(int a=0;a<na;a++) ns+=score_pos(affected[a],p,u,cand);
                    delta=ns-old_sum; }
                if(delta>best_delta){best_delta=delta; best_letter=cand;}
            }
            map_[g]=(uint8_t)best_letter; gain+=best_delta;
        }
        double tl=0,ts=0;
        for(int i=0;i<n;i++){
            if(split_[i]==0) tl+=score_pos(i,-1,-1,-1);
            else if(split_[i]==1) ts+=score_pos(i,-1,-1,-1);
        }
        const char* reason="";
        if(gain<=0) reason="gain_le_zero";
        else if(gain/(double)n_learn<1e-6) reason="gain_per_nlearn_below_1e-6";
        else if(sweep>=200) reason="max_sweeps";
        printf("curve\t%d\t%.17g\t%.17g\t%ld\t%.17g\t%ld\t%s\n",
               sweep,gain,tl,n_learn,ts,n_sel,reason);
        fflush(stdout);
        if(reason[0]) break;
    }
    printf("map");
    for(int i=0;i<Lglob*31;i++) printf("\t%d",map_[i]);
    printf("\n");
    return 0;
}
'''

def clean_words(text):
    text = re.sub(r"<[^>]*>", "", text); text = re.sub(r"\{[^}]*\}", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;?", "", text); text = re.sub(r"[.,\-]", " ", text)
    text = re.sub(r"[^A-Za-z ]", "", text)
    return [w for w in text.split() if w]
def units_of(word):
    out, i = [], 0
    while i < len(word):
        for c in COMPOUNDS:
            if word.startswith(c, i): out.append(c); i += len(c); break
        else: out.append(word[i]); i += 1
    return out
def ctx_code(prev):
    if not prev: return 0
    if len(prev) == 1: return 1 + prev[0]
    if len(prev) == 2: return 22 + prev[0] * 21 + prev[1]
    return 463 + prev[0] * 441 + prev[1] * 21 + prev[2]
def build_model(dante_lines, delta, order=4):
    nctx = {3: 463, 4: 9724, 5: 204205}[order]
    counts = collections.Counter(); totals = collections.Counter()
    def code(prev):
        c = 0
        for k, x in enumerate(prev): c += (x + 1) * (21 ** (len(prev) - 1 - k)) if False else 0
        # ترميز تاريخي: أطوال 0..3 بأكواد ctx_code؛ للرتب الأخرى ترميز عام
        if order == 4: return ctx_code(prev)
        base = sum(21 ** i for i in range(len(prev)))
        v = 0
        for x in prev: v = v * 21 + x
        return base + v
    for line in dante_lines:
        for w in line:
            ids = [IT[c] for c in w]
            for i, c in enumerate(ids):
                cd = code(ids[max(0, i - (order - 1)):i])
                counts[(cd, c)] += 1; totals[cd] += 1
    logp = [0.0] * (nctx * 21)
    for cd in range(nctx):
        denom = totals.get(cd, 0) + 21 * delta
        for c in range(21):
            logp[cd * 21 + c] = math.log2((counts.get((cd, c), 0) + delta) / denom)
    return logp, code

# ---------- تحميل المدخلات الحقيقية ----------
zl = HOME / "workspace/voynich/test13/ZL3b-n.txt"
rows = []
for line in zl.read_text(encoding="utf-8").splitlines():
    m = re.match(r"<([^,>]+),([^>]+)>\s*(.*)", line)
    if m:
        locus, typ, raw = m.groups(); words = clean_words(raw)
        if typ in ("@P0", "+P0") and len(words) >= 4:
            rows.append(dict(locus=locus, type=typ, words=words,
                             word_units=[units_of(w) for w in words],
                             page=locus.split(".")[0]))
unit_counts = collections.Counter(u for r in rows for w in r["word_units"] for u in w)
UNIT_LIST = sorted(unit_counts); UIDX = {u: i for i, u in enumerate(UNIT_LIST)}
assert len(rows) == 3690 and sum(len(r["words"]) for r in rows) == 32396
assert sum(unit_counts.values()) == 146741 and len(UNIT_LIST) == 31
page_section = {}
with (HOME / "workspace/user/files/section-map-pages-ab568f6e.csv").open(newline="", encoding="utf-8") as f:
    for rec in csv.DictReader(f): page_section[rec["page"]] = rec["section"]
for r in rows: r["section"] = page_section[r["page"]]
by_section = collections.defaultdict(list)
for idx, r in enumerate(rows): by_section[r["section"]].append(idx)
split_of = {}
for section, idxs in by_section.items():
    ordered = sorted(idxs, key=lambda i: (sha_text(rows[i]["locus"] + "42"), rows[i]["locus"]))
    sec_words = sum(len(rows[i]["words"]) for i in idxs)
    n_res = 0 if sec_words < 200 else (3 * len(idxs) + 10) // 20
    rest = ordered[n_res:]; n_learn = (7 * len(rest) + 5) // 10
    for i in ordered[:n_res]: split_of[i] = 2
    for i in rest[:n_learn]: split_of[i] = 0
    for i in rest[n_learn:]: split_of[i] = 1
def membership_hash(idxs):
    return sha_text("\n".join(sorted(rows[i]["locus"] for i in idxs)) + "\n")
split_hashes = {name: membership_hash([i for i in range(len(rows)) if split_of[i] == k])
                for name, k in (("learn", 0), ("selection", 1), ("heldout", 2))}
assert split_hashes == {
 "learn": "417c7dbaff748da0cb51cac85bb6c346771dbb14cc01b2f807fb7dccd583f416",
 "selection": "a703a8a0e898066c4229e9391af1201418f30cde11f8715d9357c78351bc1fab",
 "heldout": "0ac0864a7dce50ed603ce197b3ec00aa256f8e698fea2249c6f3ac865a3eaba5"}, split_hashes
positions = []; word_global = 0
for li, r in enumerate(rows):
    for wu in r["word_units"]:
        for pi, u in enumerate(wu):
            positions.append(dict(unit=UIDX[u], global_=len(positions), pos=pi,
                                  line=li, word=word_global, split=split_of[li]))
        word_global += 1
assert len(positions) == 146741
word_unit_ids = [[UIDX[u] for u in wu] for r in rows for wu in r["word_units"]]

dante_path = HOME / "workspace/user/files/dante_petrocchi_commedia_clean_D-aa74330e.txt"
manzoni_path = HOME / "workspace/user/files/manzoni_1840_clean_D-76233f8f.txt"
assert sha(dante_path.read_bytes()) == "a14cf6079a71b2c97c6819ee7c4978de2b11415fda34675503e20294f7a26cd1"
assert sha(manzoni_path.read_bytes()) == "cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678"
dante_lines = [l.split() for l in dante_path.read_text(encoding="utf-8").splitlines()]
manzoni_lines = [l.split() for l in manzoni_path.read_text(encoding="utf-8").splitlines()]
assert sum(len(x) for x in dante_lines) == 101602
assert sum(len(x) for x in manzoni_lines) == 222056
logp, _ = build_model(dante_lines, 0.01)
model_bytes = struct.pack("<%dd" % len(logp), *logp)
print("model delta0.01 sha", sha(model_bytes), flush=True)
(DATA / "model_delta0.01.bin").write_bytes(model_bytes)

# ضابط مانزوني المشفّر
cidx = {u: i for i, u in enumerate(CONTROL_UNITS)}
cipher_positions = []; manzoni_letters = []; gl = 0
for li, line in enumerate(manzoni_lines):
    for w in line:
        for pi, ch in enumerate(w):
            if ch in DUPLICATED:
                variant = hashlib.sha256((str(gl) + "42").encode()).digest()[-1] % 2
                name = f"{ch}_{'B' if variant else 'A'}"
            else: name = ch
            cipher_positions.append(dict(unit=(cidx[name] + SHIFTS[gl % 5]) % 31,
                                         global_=gl, pos=pi, line=li, split=None))
            manzoni_letters.append(ch); gl += 1
N = len(manzoni_lines); n_res = (3 * N + 10) // 20; n_learn_c = (7 * (N - n_res) + 5) // 10
ordered_lines = sorted(range(N), key=lambda i: (sha_text(str(i) + "42"), i))
cipher_split = {}
for i in ordered_lines[:n_res]: cipher_split[i] = 2
for i in ordered_lines[n_res:n_res + n_learn_c]: cipher_split[i] = 0
for i in ordered_lines[n_res + n_learn_c:]: cipher_split[i] = 1
for p in cipher_positions: p["split"] = cipher_split[p["line"]]

def scrambled_units(c):
    new = []; rotations = 0
    for i, ids in enumerate(word_unit_ids):
        arr = list(ids)
        if len(arr) >= 2:
            orig = list(arr)
            for k in range(len(arr) - 1, 0, -1):
                h = hashlib.sha256(f"42|control|{c}|word|{i}|{k}".encode()).digest()
                r = int.from_bytes(h[:8], "big") % (k + 1)
                arr[k], arr[r] = arr[r], arr[k]
            if arr == orig and len(set(arr)) > 1:
                arr = arr[1:] + arr[:1]; rotations += 1
        new.extend(arr)
    return new, rotations

def write_dataset(path, pos_list):
    with open(path, "wb") as f:
        f.write(struct.pack("<i", len(pos_list)))
        f.write(bytes(p["unit"] for p in pos_list))
        f.write(bytes(min(p["pos"], 255) for p in pos_list))
        f.write(bytes(p["split"] for p in pos_list))
        f.write(struct.pack("<%di" % len(pos_list), *[p["global_"] for p in pos_list]))
    return path
datasets = {"manuscript": write_dataset(DATA / "manuscript.bin", positions),
            "ciphered": write_dataset(DATA / "ciphered.bin", cipher_positions)}
rotations = {}
for c in range(1, 101):
    new_units, rot = scrambled_units(c); rotations[c] = rot
    pos = [dict(p, unit=new_units[p["global_"]]) for p in positions]
    datasets[f"control{c}"] = write_dataset(DATA / f"scrambled_{c}.bin", pos)

# قائمة الكلمات
def normalize_word(w):
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in w if unicodedata.category(c) != "Mn")
freq = HOME / "workspace/goals/voynich-language-solution-nightly-reading-work/hidden_files/v24-run/inputs/it_full.txt"
real_words, seen = [], set()
for line in freq.read_text(encoding="utf-8", errors="replace").splitlines():
    parts = line.split()
    if not parts: continue
    w = normalize_word(parts[0])
    if w and all(c in IT for c in w) and w not in seen:
        seen.add(w); real_words.append(w)
        if len(real_words) >= 20000: break
assert len(real_words) == 20000 and real_words[-1] == "sorrida", real_words[-1]
assert sha_text("\n".join(real_words) + "\n") == "7d46cd6b35a095750ce85b82ecafb2bab1beb028d841d46e5643538c671ca9e7"
real_set = set(real_words)
# بوابة ما قبل التشغيل: هاشات وبصمات قبل أي صعود
bps = HOME / "workspace/user/files/bps1-schema-v5.json"
assert sha(bps.read_bytes()) == "33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076"
gate_text = "\n".join(f"{u}\t{unit_counts[u]}" for u in UNIT_LIST) + "\n" + "totals\t" + "\t".join(map(str,[len(rows),32396,146741,31,114345])) + "\n"
gate_hash = sha_text(gate_text)
print("preflight gate_hash", gate_hash, flush=True)

# ---------- محرك C ----------
(DATA / "ascent.c").write_text(C_SRC, encoding="utf-8")
subprocess.run(["gcc", "-O3", "-o", str(DATA / "ascent"), str(DATA / "ascent.c"), "-lm"], check=True)
def seed_for(j):
    return int.from_bytes(hashlib.sha256(f"42|ascent|{j}".encode()).digest()[:8], "big")
def map_hash(mp, length, names):
    text = "\n".join(f"{p}\t{names[u]}\t{mp[p * 31 + u]}"
                     for p in range(length) for u in range(31)) + "\n"
    return sha_text(text)
REUSED = set(range(1, 57)) | {113}
def run_ascent(job):
    j, role, length, ds_key, control = job
    out_path = DATA / f"ascent_{j:03d}.json"
    if out_path.exists():
        return json.loads(out_path.read_text(encoding="utf-8"))
    if j in REUSED:
        rec = json.loads((OLD / f"ascent_{j:03d}.json").read_text(encoding="utf-8"))
        assert rec["id"] == j and rec["role"] == role and rec["length"] == length
        assert rec["control"] == control and rec["seed"] == seed_for(j)
        assert rec["n_selection"] == 37597
        tmp = out_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec), encoding="utf-8"); tmp.replace(out_path)
        print(f"ascent {j} {role} L={length} reused sel={rec['score_selection']:.6f}", flush=True)
        return rec
    out = subprocess.run([str(DATA / "ascent"), str(datasets[ds_key]),
                          str(DATA / "model_delta0.01.bin"), str(length), str(seed_for(j))],
                         capture_output=True, text=True, check=True)
    lines = out.stdout.strip().splitlines()
    assert lines[0].startswith("BPS-1 SCHEMA HASH: 33d94ca8")
    curve, mp = [], None
    for ln in lines[1:]:
        parts = ln.split("\t")
        if parts[0] == "curve":
            curve.append(dict(sweep=int(parts[1]), gain=float(parts[2]),
                              learn_bits=float(parts[3]), n_learn=int(parts[4]),
                              selection_bits=float(parts[5]), n_selection=int(parts[6]),
                              stop_reason=parts[7] if len(parts) > 7 else ""))
        elif parts[0] == "map":
            mp = [int(x) for x in parts[1:]]
    names = CONTROL_UNITS if ds_key == "ciphered" else UNIT_LIST
    last = curve[-1]
    rec = dict(id=j, role=role, length=length, seed=seed_for(j), control=control,
               dataset=ds_key, curve=curve, sweeps=len(curve),
               stop_reason=last["stop_reason"],
               learn_bits=last["learn_bits"], n_learn=last["n_learn"],
               selection_bits=last["selection_bits"], n_selection=last["n_selection"],
               score_learning=last["learn_bits"] / last["n_learn"],
               score_selection=last["selection_bits"] / last["n_selection"],
               map=mp, map_hash=map_hash(mp, length, names))
    tmp = out_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec), encoding="utf-8"); tmp.replace(out_path)
    print(f"ascent {j} {role} L={length} sweeps={len(curve)} sel={rec['score_selection']:.6f}", flush=True)
    return rec
def run_jobs(jobs):
    with ThreadPoolExecutor(max_workers=4) as ex:
        return sorted(ex.map(run_ascent, jobs), key=lambda r: r["id"])
def choose_length(scan, n_learn):
    table = []
    for L in range(1, 13):
        group = [r for r in scan if r["length"] == L]; assert len(group) == 3
        best = min(group, key=lambda r: (-r["score_selection"], r["seed"], r["id"]))
        table.append(dict(length=L, best_id=best["id"], selection_bits=best["selection_bits"],
                          n_selection=best["n_selection"], score=best["score_selection"],
                          bic=best["selection_bits"] - 0.5 * (L * 31) * math.log2(n_learn)))
    chosen = min(table, key=lambda r: (-r["bic"], r["length"]))
    return chosen["length"], table
def best_final(finals):
    return min(finals, key=lambda r: (-r["score_selection"], r["length"], r["seed"], r["id"]))

# ---------- الصعودات ----------
jobs = [(i + 1, "ms_sweep", L, "manuscript", None)
        for i, L in enumerate([L for L in range(1, 13) for _ in range(3)])]
scan = run_jobs(jobs)
def load_k1(j):
    a = json.loads((K1DATA / f"ascent_{j:03d}.json").read_text(encoding="utf-8"))
    return dict(id=a["id"], role=a["role"], length=a["length"], seed=a["seed"],
                control=None, dataset="ciphered", curve=[], sweeps=a["sweeps"],
                stop_reason="constrained", learn_bits=None, n_learn=a["n_learn"],
                selection_bits=a["selection_bits"], n_selection=a["selection_denominator"],
                score_learning=None, score_selection=a["selection_score"],
                map=a["map"], map_hash=a["map_hash"])
scan += [load_k1(j) for j in range(57, 93)]
ms_scan = [r for r in scan if r["role"] == "ms_sweep"]
ci_scan = [r for r in scan if r["role"] == "cipher_sweep"]
ms_length, ms_bic = choose_length(ms_scan, ms_scan[0]["n_learn"])
ci_length, ci_bic = choose_length(ci_scan, ci_scan[0]["n_learn"])
print("chosen lengths manuscript", ms_length, "ciphered", ci_length, flush=True)
jobs = [(37 + i, "ms_final", ms_length, "manuscript", None) for i in range(20)]
jobs += [(113 + (c - 6) * 20 + rep, "bar", ms_length, f"control{c}", c)
         for c in range(6, 101) for rep in range(20)]
jobs += [(2013 + (c - 1) * 20 + rep, "calib", ms_length, f"control{c}", c)
         for c in range(1, 6) for rep in range(20)]
rest = run_jobs(jobs) + [load_k1(j) for j in range(93, 113)]
all_results = sorted(scan + rest, key=lambda r: r["id"])
assert len(all_results) == 2112 and [r["id"] for r in all_results] == list(range(1, 2113))
ms_best = best_final([r for r in rest if r["role"] == "ms_final"])
ci_best = best_final([r for r in rest if r["role"] == "cipher_final"])
bar = [r for r in rest if r["role"] == "bar"]
assert len(bar) == 1900
bar_best = [min((r for r in bar if r["control"] == c),
                key=lambda r: (-r["score_selection"], r["seed"], r["id"]))
            for c in range(6, 101)]
assert len(bar_best) == 95
calib = [r for r in rest if r["role"] == "calib"]
print("2112 ascents complete (1999 new + 113 reused incl 56 recorded K1)", flush=True)

# ---------- فك وتقييم ----------
def decode_letters(pos_list, rec):
    L, mp = rec["length"], rec["map"]
    return [ITALIAN[mp[(p["global_"] % L) * 31 + p["unit"]]] for p in pos_list]
def decoded_words(pos_list, rec, split=None):
    letters = decode_letters(pos_list, rec); words, cur = [], []
    for p, ch in zip(pos_list, letters):
        if split is not None and p["split"] != split:
            if cur: words.append("".join(cur)); cur = []
            continue
        if p["pos"] == 0 and cur: words.append("".join(cur)); cur = []
        cur.append(ch)
    if cur: words.append("".join(cur))
    return words
def rate_of(words):
    hits = sum(1 for w in words if w in real_set)
    return hits, len(words), (100.0 * hits / len(words) if words else 0.0)
def entropy_stats(word_symbol_lists):
    flat = [s for w in word_symbol_lists for s in w]
    cnt = collections.Counter(flat); n = len(flat)
    h0 = -sum((c / n) * math.log2(c / n) for c in cnt.values())
    pairs = [(w[i], w[i + 1]) for w in word_symbol_lists for i in range(len(w) - 1)]
    pc = collections.Counter(pairs); first = collections.Counter(a for a, b in pairs)
    h1w = -sum((c / len(pairs)) * math.log2(c / first[a]) for (a, b), c in pc.items())
    return h0, h1w

gates = []  # (name, verdict_or_None, details dict)
# K1
ci_letters = decode_letters(cipher_positions, ci_best)
x_num = sum(1 for a, b in zip(ci_letters, manzoni_letters) if a == b)
x_den = len(manzoni_letters); x_pct = 100.0 * x_num / x_den
k1_ok = ci_length in (5, 10, 15) and x_pct >= 90
gates.append(("K1", k1_ok, dict(cipher_length=ci_length, x_num=x_num, x_den=x_den, x_pct=x_pct)))
verdict = None
if not k1_ok: verdict = "STOP-K1"
# smoothing
smooth = None
if verdict is None:
    letters = [ms_best["map"][(p["global_"] % ms_length) * 31 + p["unit"]] for p in positions]
    def per_char(delta):
        lp, _ = build_model(dante_lines, delta); out = []
        for i, p in enumerate(positions):
            if p["split"] != 1: continue
            prev = letters[max(0, i - min(3, p["pos"])):i]
            out.append(lp[ctx_code(prev) * 21 + letters[i]])
        return out
    base_sc = per_char(0.01); smooth = {}
    for d in (0.001, 0.1):
        sc = per_char(d); diffs = [a - b for a, b in zip(sc, base_sc)]
        se = statistics.stdev(diffs) / math.sqrt(len(diffs))
        smooth[str(d)] = dict(bits=sum(sc), n=len(sc), score=sum(sc) / len(sc),
                              se_diff=se, threshold=se / 2, improvement=sum(diffs) / len(diffs))
    smooth["base"] = dict(bits=sum(base_sc), n=len(base_sc), score=sum(base_sc) / len(base_sc))
    bad = [d for d in ("0.001", "0.1") if smooth[d]["improvement"] > smooth[d]["threshold"]]
    gates.append(("smoothing", not bad, smooth))
    if bad: verdict = "INVALID-smoothing"
# DELTA
delta_info = None
if verdict is None:
    pairs = []
    for c in range(1, 6):
        scores = sorted(r["score_selection"] for r in calib if r["control"] == c)
        pairs.append((scores[-1], statistics.median(scores)))
    values = [mx - md for mx, md in pairs]
    delta = sum(values) / len(values); drange = max(values) - min(values)
    delta_info = dict(pairs=pairs, values=values, delta=delta, range=drange, half=delta / 2)
    gates.append(("DELTA", not drange > delta / 2, delta_info))
    if drange > delta / 2: verdict = "INVALID-DELTA"
# Y
y_info = None
if verdict is None:
    y_num, y_den, y_pct = rate_of(decoded_words(cipher_positions, ci_best, split=1))
    y_info = dict(num=y_num, den=y_den, pct=y_pct)
    gates.append(("Y", y_pct >= 70, y_info))
    if y_pct < 70: verdict = "STOP-Y"
# K2
k2_info = None
if verdict is None:
    bar_scores = sorted((r["score_selection"] for r in bar_best), reverse=True)
    bar_q = bar_scores[4]
    k2_info = dict(bar_q=bar_q, bar_q_bits=bar_q * bar_best[0]["n_selection"],
                   n_selection=bar_best[0]["n_selection"],
                   manuscript_max=ms_best["score_selection"],
                   ms_bits=ms_best["selection_bits"],
                   bar_best_ids=[r["id"] for r in bar_best],
                   bar_best_scores=[r["score_selection"] for r in bar_best],
                   margin=ms_best["score_selection"] - bar_q)
    gates.append(("K2", ms_best["score_selection"] > bar_q, k2_info))
    if not ms_best["score_selection"] > bar_q: verdict = "لا إشارة فوق الضجيج"
# K3/A2
k3_info = None
if verdict is None:
    ms_unit_words = [[UIDX[u] for u in wu] for r in rows for wu in r["word_units"]]
    dec_words = decoded_words(positions, ms_best)
    dante_words = [w for line in dante_lines for w in line]
    ms_h0, ms_h1w = entropy_stats(ms_unit_words)
    dec_h0, dec_h1w = entropy_stats([list(w) for w in dec_words])
    it_h0, it_h1w = entropy_stats([list(w) for w in dante_words])
    gap1, gap2 = abs(it_h0 - ms_h0), abs(it_h1w - ms_h1w)
    diff1, diff2 = abs(dec_h0 - ms_h0), abs(dec_h1w - ms_h1w)
    threshold = 0.02 if (gap1 > 0.04 and gap2 > 0.04) else 0.01
    fires = diff1 <= threshold and diff2 <= threshold
    k3_info = dict(ms_h0=ms_h0, ms_h1w=ms_h1w, dec_h0=dec_h0, dec_h1w=dec_h1w,
                   it_h0=it_h0, it_h1w=it_h1w, gap1=gap1, gap2=gap2,
                   diff1=diff1, diff2=diff2, threshold=threshold, fires=fires)
    gates.append(("K3_A2", not fires, k3_info))
    if fires: verdict = "INVALID-K3 مع مراجعة بشرية"
# A3
a3_info = None
if verdict is None:
    held_lines = [i for i in range(len(rows)) if split_of[i] == 2]
    pos_by_line = collections.defaultdict(list)
    for p in positions: pos_by_line[p["line"]].append(p)
    held_decoded = [decoded_words(pos_by_line[i], ms_best) for i in held_lines]
    flat = [w for line in held_decoded for w in line]
    r_num, r_den, rate = rate_of(flat)
    types = {w for w in flat}; cov_num = len(types & real_set)
    coverage = 100.0 * cov_num / len(types)
    chain = best_chain = 0
    for line in held_decoded:
        chain = 0
        for w in line:
            chain = chain + 1 if w in real_set else 0
            best_chain = max(best_chain, chain)
    y95 = []
    for r in bar_best:
        new_units, _ = scrambled_units(r["control"])
        pos = [dict(p, unit=new_units[p["global_"]]) for p in positions]
        y95.append(rate_of(decoded_words(pos, r, split=1))[2])
    sigma = statistics.stdev(y95); limit = max(50.0, max(y95) + 2 * sigma)
    a3_info = dict(rate_num=r_num, rate_den=r_den, rate=rate, cov_num=cov_num,
                   cov_den=len(types), coverage=coverage, chain=best_chain,
                   y95=y95, sigma=sigma, limit=limit)
    ok = rate >= limit and coverage >= 50 and best_chain >= 20
    gates.append(("A3", ok, {k: v for k, v in a3_info.items() if k != "y95"}))
    verdict = "قبول ناجح" if ok else "فشل قبول نهائي"

# ---------- حساسية د8: إعادة تسجيل ----------
def rescore_selection(rec, logp_alt, code_fn, order, boundary=False):
    L, mp = rec["length"], rec["map"]
    letters = [mp[(p["global_"] % L) * 31 + p["unit"]] for p in positions]
    total, n = 0.0, 0
    for i, p in enumerate(positions):
        if p["split"] != 1: continue
        if boundary:
            # سياق يعبر حدود الكلمة جوه السطر بس
            start = i
            while start > 0 and positions[start - 1]["line"] == p["line"] and i - start < 3:
                start -= 1
            prev = letters[start:i]
        else:
            prev = letters[max(0, i - min(order - 1, p["pos"])):i]
        total += logp_alt[code_fn(prev) * 21 + letters[i]]; n += 1
    return total, n
sensitivity = {}
for name, order, boundary in (("3gram", 3, False), ("5gram", 5, False), ("boundary", 4, True)):
    lp_alt, code_fn = build_model(dante_lines, 0.01, order=order)
    def score_of(rec):
        bits, n = rescore_selection(rec, lp_alt, code_fn, order, boundary)
        return bits, n, bits / n
    sweep_alt = []
    for L in range(1, 13):
        group = [r for r in ms_scan if r["length"] == L]
        scored = [(score_of(r), r) for r in group]
        (bits, n, sc), best = min(scored, key=lambda t: (-t[0][2], t[1]["seed"], t[1]["id"]))
        sweep_alt.append(dict(length=L, best_id=best["id"], bits=bits, n=n, score=sc,
                              bic=bits - 0.5 * (L * 31) * math.log2(best["n_learn"])))
    chosen_alt = min(sweep_alt, key=lambda r: (-r["bic"], r["length"]))["length"]
    finals_alt = [score_of(r) for r in rest if r["role"] == "ms_final"]
    ms_max_alt = max(s for _, _, s in finals_alt)
    bar_alt = sorted((max(score_of(r)[2] for r in bar if r["control"] == c)
                      for c in range(6, 101)), reverse=True)
    sensitivity[name] = dict(chosen_length=chosen_alt, manuscript_max=ms_max_alt,
                             bar_q=bar_alt[4],
                             k2_margin=ms_max_alt - bar_alt[4],
                             bic_table=sweep_alt)

summary = dict(verdict=verdict, ms_length=ms_length, ci_length=ci_length,
               ms_bic=ms_bic, ci_bic=ci_bic,
               ms_best={k: ms_best[k] for k in ("id", "length", "seed", "selection_bits",
                        "n_selection", "score_selection", "learn_bits", "n_learn",
                        "score_learning", "sweeps", "stop_reason", "map_hash")},
               ci_best={k: ci_best[k] for k in ("id", "length", "seed", "selection_bits",
                        "n_selection", "score_selection", "sweeps", "stop_reason", "map_hash")},
               gates=[(n, ok) for n, ok, _ in gates],
               gate_details={n: d for n, _, d in gates},
               rotations_total=sum(rotations.values()),
               sensitivity={k: {kk: vv for kk, vv in v.items() if kk != "bic_table"}
                            for k, v in sensitivity.items()},
               sensitivity_bic={k: v["bic_table"] for k, v in sensitivity.items()})
(DATA / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=1))
print("VERDICT", verdict)

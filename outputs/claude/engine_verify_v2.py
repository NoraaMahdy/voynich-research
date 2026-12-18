#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
engine_verify.py -- step 1 of the run order (engine verification BEFORE any work on the manuscript).
Usage : python3 engine_verify.py DIR      (DIR contains cicero_catilinam.txt and caesar_gallic.txt)
Needs : python3, numpy, gcc (the hill-climb core is a small C library compiled at start-up)
Nothing here touches ZL3b.

Recorded decisions used : LATIN_ALPHABET=24 (k=7), CONTROL_KEY=ROMA, control text=Cicero,
                          training corpus=Caesar, extracted length 4 is the passing length.
Choices NOT in the spec (declared, printed again at run time):
  C1 24 letters = classical 21 + k,y,z (j and w excluded)
  C2 stream = words separated by one space symbol; spaces are context only, never scored, never encrypted
  C3 model = char 4-gram P(letter | previous 3 stream chars) with hierarchical Dirichlet back-off smoothing
     (order 3 backs off to 2, 1, 0; one concentration beta), beta chosen on the last 10% of Caesar itself
     from {0.25,0.5,1,2,4}.   [v1 used plain Lidstone add-alpha and FAILED: see engine_verify_out_v1.txt]
  C4 Vigenere shift of key letter = its index in the sorted 24-letter alphabet, applied mod 31 on the
     index of the 31-unit alphabet; key phase = index of the letter in the letter stream (spaces skipped)
  C5 split by word index, contiguous: learn 59.5% / selection 25.5% / test 15%
  C6 length chosen by BIC = loglik_nats(learn, best seed) - (31*P/2)*ln(n_learn_units), P in 1..12
  C7 seeds = int(sha256("42:"+tag)) mod 2**32 ; initial map uniform over the 24 letters
  C8 copy choice A/B = int(sha256(str(position)+"42")) mod 2, position = 0-based index in the letter stream
"""
import sys, os, math, time, random, hashlib, ctypes, subprocess, tempfile
from collections import Counter
import numpy as np

L = "abcdefghiklmnopqrstuvxyz"; assert len(L) == 24
LI = {c: i for i, c in enumerate(L)}
SP = 24; NU = 31; KREP = 7; KEY = "ROMA"

CSRC = r'''
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static double contrib(int t,int T,const int8_t*d,const int32_t*sym,const double*lp,const double*lp2){
  if(t<0||t>=T||sym[t]<0) return 0.0;
  double s=0;
  if(t>=3){ int ctx=(d[t-3]*25+d[t-2])*25+d[t-1]; s+=lp[ctx*24+d[t]]; }
  if(t+3<T){ int ctx=(d[t+3]*25+d[t+2])*25+d[t+1]; s+=lp2[ctx*24+d[t]]; }
  return s; }
static double score_all(int T,const int8_t*d,const int32_t*sym,const double*lp,const double*lp2){
  double s=0; for(int t=0;t<T;t++) s+=contrib(t,T,d,sym,lp,lp2); return s; }
int ascent(int T,const int32_t*sym,const int32_t*ph,int P,int32_t*map,const double*lp,const double*lp2,
           int max_sweeps,double tol,int8_t*dec,double*out){
  int K=P*31, nl=0;
  for(int t=0;t<T;t++){ if(sym[t]>=0){ dec[t]=(int8_t)map[ph[t]*31+sym[t]]; nl++; } else dec[t]=24; }
  int*cnt=calloc(K+1,sizeof(int)); int*lst=malloc((nl+1)*sizeof(int));
  int*mark=calloc(T,sizeof(int)); int*aff=malloc((8*nl+8)*sizeof(int)); int*fill=malloc(K*sizeof(int));
  for(int t=0;t<T;t++) if(sym[t]>=0) cnt[ph[t]*31+sym[t]+1]++;
  for(int k=0;k<K;k++) cnt[k+1]+=cnt[k];
  memcpy(fill,cnt,K*sizeof(int));
  for(int t=0;t<T;t++) if(sym[t]>=0){ int k=ph[t]*31+sym[t]; lst[fill[k]++]=t; }
  int stamp=0, sweeps=0;
  for(int sw=0; sw<max_sweeps; sw++){
    double prev=score_all(T,dec,sym,lp,lp2);
    for(int p=0;p<P;p++) for(int s=0;s<31;s++){
      int k=p*31+s, a=cnt[k], b=cnt[k+1]; if(b==a) continue;
      stamp++; int na=0;
      for(int j=a;j<b;j++){ int i=lst[j];
        for(int o=-3;o<=3;o++){ int t=i+o; if(t>=0 && t<T && sym[t]>=0 && mark[t]!=stamp){ mark[t]=stamp; aff[na++]=t; } } }
      double best=-1e300; int bx=0;
      for(int x=0;x<24;x++){
        for(int j=a;j<b;j++) dec[lst[j]]=(int8_t)x;
        double sc=0;
        for(int q=0;q<na;q++){ int t=aff[q]; sc+=contrib(t,T,dec,sym,lp,lp2); }
        if(sc>best){ best=sc; bx=x; }
      }
      for(int j=a;j<b;j++) dec[lst[j]]=(int8_t)bx; map[k]=bx;
    }
    double cur=score_all(T,dec,sym,lp,lp2); sweeps++;
    double gain=cur-prev;
    if(gain<=0 || gain/(2.0*nl)<tol) break;
  }
  out[0]=score_all(T,dec,sym,lp,lp2); out[1]=nl; out[2]=sweeps;
  free(cnt); free(lst); free(mark); free(aff); free(fill);
  return sweeps;
}
'''

def build_lib():
    d = tempfile.mkdtemp(); c = os.path.join(d, "eng.c"); so = os.path.join(d, "eng.so")
    open(c, "w").write(CSRC)
    subprocess.check_call(["gcc", "-O2", "-shared", "-fPIC", "-o", so, c])
    lib = ctypes.CDLL(so)
    I32 = np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS")
    I8 = np.ctypeslib.ndpointer(np.int8, flags="C_CONTIGUOUS")
    F64 = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
    lib.ascent.argtypes = [ctypes.c_int, I32, I32, ctypes.c_int, I32, F64, F64, ctypes.c_int, ctypes.c_double, I8, F64]
    lib.ascent.restype = ctypes.c_int
    return lib

def setup_models(train_words, beta=4.0):
    global LP2
    c_all = codes(train_words)
    lp = np.ascontiguousarray(make_lp(counts(c_all), beta).reshape(-1))
    LP2 = np.ascontiguousarray(make_lp(counts(c_all[::-1]), beta).reshape(-1))
    return lp

def seed(tag): return int(hashlib.sha256(("42:" + tag).encode()).hexdigest(), 16) % (2 ** 32)
def sha(b): return hashlib.sha256(b).hexdigest()

def load(path):
    raw = open(path, "rb").read(); txt = raw.decode("ascii").strip()
    assert set(txt) <= set(L + " "), "character outside the 24-letter alphabet"
    return raw, txt

# ---------- language model ----------
def codes(words):
    c = [SP] * 3
    for i, w in enumerate(words):
        if i: c.append(SP)
        c += [LI[ch] for ch in w]
    return np.array(c, dtype=np.int64)

def counts(c):
    t = np.arange(3, len(c)); t = t[c[t] < 24]
    ctx = (c[t - 3] * 25 + c[t - 2]) * 25 + c[t - 1]
    return np.bincount(ctx * 24 + c[t], minlength=25 ** 3 * 24).reshape(25 ** 3, 24).astype(np.float64)

def make_lp(cnt3, b):
    cnt2 = cnt3.reshape(25, 625, 24).sum(0); cnt1 = cnt2.reshape(25, 25, 24).sum(0); cnt0 = cnt1.sum(0)
    p0 = (cnt0 + 0.5) / (cnt0.sum() + 0.5 * 24)
    p1 = (cnt1 + b * p0) / (cnt1.sum(1, keepdims=True) + b)
    p1x = np.tile(p1, (25, 1))                       # index (c2*25+c1) -> row c1
    p2 = (cnt2 + b * p1x) / (cnt2.sum(1, keepdims=True) + b)
    p2x = np.tile(p2, (25, 1))                       # index (c3*625 + c2*25+c1) -> row (c2*25+c1)
    p3 = (cnt3 + b * p2x) / (cnt3.sum(1, keepdims=True) + b)
    return np.log2(p3)

def heldout_bits(lp, c):
    t = np.arange(3, len(c)); t = t[c[t] < 24]
    ctx = (c[t - 3] * 25 + c[t - 2]) * 25 + c[t - 1]
    return -lp[ctx, c[t]].sum() / len(t)

# ---------- control encoding ----------
def encode(words):
    letters = "".join(words); n = len(letters); fr = Counter(letters)
    rep = sorted(sorted(L), key=lambda ch: (-fr[ch], ch))[:KREP]
    units = []
    for ch in L: units += [ch + "A", ch + "B"] if ch in rep else [ch]
    assert len(units) == NU
    uidx = {u: i for i, u in enumerate(units)}
    shifts = [LI[ch.lower()] for ch in KEY]
    sym = np.zeros(n, np.int32); tru = np.zeros(n, np.int8); ab = Counter()
    for k, ch in enumerate(letters):
        if ch in rep:
            cp = int(sha(((str(k) + "42")).encode()), 16) % 2; u = ch + "AB"[cp]; ab[(ch, "AB"[cp])] += 1
        else: u = ch
        sym[k] = (uidx[u] + shifts[k % len(KEY)]) % NU; tru[k] = LI[ch]
    return letters, rep, units, shifts, sym, tru, ab, fr

def stream(ws, k0, sym_all, tru_all):
    sym = [-1] * 3; kk = [-1] * 3; tr = [SP] * 3; k = k0
    for wi, w in enumerate(ws):
        if wi: sym.append(-1); kk.append(-1); tr.append(SP)
        for _ in w: sym.append(int(sym_all[k])); kk.append(k); tr.append(int(tru_all[k])); k += 1
    return np.array(sym, np.int32), np.array(kk, np.int64), np.array(tr, np.int8)

LP2 = None
def ascent(lib, S, P, sd, lp, init=None, max_sweeps=200, tol=1e-6):
    sym, kk, tr = S
    ph = (kk % P).astype(np.int32); ph[kk < 0] = -1
    if init is None:
        rg = random.Random(sd); mp = np.array([rg.randrange(24) for _ in range(P * NU)], np.int32)
    else: mp = init.copy()
    dec = np.zeros(len(sym), np.int8); out = np.zeros(3)
    lib.ascent(len(sym), sym, ph, P, mp, lp, LP2, max_sweeps, tol, dec, out)
    m = sym >= 0
    return dict(map=mp, bits=out[0], n=int(out[1]), sweeps=int(out[2]), per=out[0] / (2.0 * out[1]),
                acc=float((dec[m] == tr[m]).mean()), dec=dec)

def main():
    D = sys.argv[1] if len(sys.argv) > 1 else "."
    t00 = time.time(); lib = build_lib()
    print("ENGINE VERIFICATION (step 1) -- control = Cicero, key = ROMA, training = Caesar")
    print("gcc:", subprocess.check_output(["gcc", "--version"]).decode().splitlines()[0])
    print("numpy:", np.__version__, "| python:", sys.version.split()[0])
    # corpora
    rc, tc = load(os.path.join(D, "cicero_catilinam.txt")); rs, ts = load(os.path.join(D, "caesar_gallic.txt"))
    for nm, r, t in (("cicero_catilinam.txt", rc, tc), ("caesar_gallic.txt", rs, ts)):
        print("%s: bytes=%d words=%d letters=%d sha256(raw)=%s sha256(stripped)=%s"
              % (nm, len(r), len(t.split()), len(t.replace(" ", "")), sha(r), sha(t.encode())))
    print("LATIN_ALPHABET (24):", " ".join(L)); print("spaces: context only; |A|=%d, k=%d" % (NU, KREP))
    # model
    cw = ts.split(); c_all = codes(cw); cut = int(0.9 * len(cw))
    c_tr, c_ho = codes(cw[:cut]), codes(cw[cut:]); cnt_tr = counts(c_tr)
    res = {a: float(heldout_bits(make_lp(cnt_tr, a), c_ho)) for a in (0.25, 0.5, 1.0, 2.0, 4.0)}
    alpha = min(res, key=res.get)
    print("SMOOTHING: hierarchical Dirichlet back-off; held-out bits/char on last 10%% of Caesar: %s -> beta=%g"
          % ({a: round(v, 4) for a, v in res.items()}, alpha))
    lp = make_lp(counts(c_all), alpha); lp = np.ascontiguousarray(lp.reshape(-1))
    global LP2
    rev = c_all[::-1]
    LP2 = np.ascontiguousarray(make_lp(counts(rev), alpha).reshape(-1))
    print("MODEL: 4-gram over %d Caesar stream chars; LP fwd sha256=%s ; LP rev sha256=%s" % (len(c_all), sha(lp.tobytes()), sha(LP2.tobytes())))
    # control encoding
    words = tc.split(); letters, rep, units, shifts, sym, tru, ab, fr = encode(words)
    print("\nREPEATED LETTERS (top %d by frequency in Cicero itself, printed before the run): %s"
          % (KREP, " ".join("%s(%d)" % (ch, fr[ch]) for ch in rep)))
    print("UNITS (31):", " ".join(units)); print("KEY %s -> shifts %s (index in 24-letter alphabet), mod 31" % (KEY, shifts))
    print("A/B DISTRIBUTION (SHA256(position+\"42\") mod 2):")
    for ch in sorted(rep): print("  %s: A=%d B=%d" % (ch, ab[(ch, "A")], ab[(ch, "B")]))
    n = len(words); b1, b2 = int(0.595 * n), int(0.85 * n)
    spl = {"learn": words[:b1], "sel": words[b1:b2], "test": words[b2:]}
    k0 = {"learn": 0, "sel": len("".join(words[:b1])), "test": len("".join(words[:b2]))}
    S = {k: stream(spl[k], k0[k], sym, tru) for k in spl}; Sall = stream(words, 0, sym, tru)
    nl = {k: int((S[k][0] >= 0).sum()) for k in S}
    print("SPLIT (contiguous, by word index): learn %d words/%d letters | selection %d/%d | test %d/%d"
          % (len(spl["learn"]), nl["learn"], len(spl["sel"]), nl["sel"], len(spl["test"]), nl["test"]))
    # known-answer sanity: the TRUE map must score high and be stable under the ascent
    tm = np.array([LI[units[(s_ - shifts[p_]) % NU][0]] for p_ in range(len(KEY)) for s_ in range(NU)], np.int32)
    sa = ascent(lib, S["learn"], len(KEY), 0, lp, init=tm, max_sweeps=0)
    sb = ascent(lib, S["learn"], len(KEY), 0, lp, init=tm, max_sweeps=200)
    print("SANITY (true map, P=4, learn): score %.4f bits/ch acc %.4f | ascent started AT the true map: score %.4f acc %.4f sweeps %d"
          % (sa["per"], sa["acc"], sb["per"], sb["acc"], sb["sweeps"]))
    # scan
    print("\nLENGTH SCAN P=1..12, 3 seeds each (36 ascents), learn split, per-char score = bits/letter")
    print(" P |   seed0     seed1     seed2  | spread | BIC(nats)   | sel bits/ch | sweeps")
    best = {}; rows = {}
    for P in range(1, 13):
        runs = [ascent(lib, S["learn"], P, seed("scan:P%d:s%d" % (P, j)), lp) for j in range(3)]
        b = max(runs, key=lambda r: r["bits"]); pers = [r["per"] for r in runs]
        bic = b["bits"] * math.log(2) - (NU * P / 2.0) * math.log(nl["learn"])
        sel = ascent(lib, S["sel"], P, 0, lp, init=b["map"], max_sweeps=0)["per"]
        rows[P] = dict(bic=bic, spread=max(pers) - min(pers), sel=sel, runs=runs)
        print("%2d | %9.4f %9.4f %9.4f | %6.4f | %11.1f | %11.4f | %s"
              % (P, pers[0], pers[1], pers[2], rows[P]["spread"], bic, sel, [r["sweeps"] for r in runs]))
    Pbic = max(rows, key=lambda p: rows[p]["bic"]); Psel = max(rows, key=lambda p: rows[p]["sel"])
    print("CHOSEN by BIC: P=%d | best selection score at P=%d | CONTROL_BAR (a) extracted length 4: %s"
          % (Pbic, Psel, "PASS" if Pbic == 4 else "FAIL"))
    # final 20 ascents at the BIC-chosen length
    P = Pbic; fin = [ascent(lib, S["learn"], P, seed("final:P%d:s%d" % (P, j)), lp) for j in range(20)]
    pf = np.array([r["per"] for r in fin]); bf = max(fin, key=lambda r: r["bits"])
    print("\nFINAL 20 ASCENTS at P=%d: learn bits/ch max=%.4f median=%.4f min=%.4f spread(max-min)=%.4f"
          % (P, pf.max(), np.median(pf), pf.min(), pf.max() - pf.min()))
    print("  per-ascent:", " ".join("%.4f" % x for x in pf))
    rec = {k: ascent(lib, S[k], P, 0, lp, init=bf["map"], max_sweeps=0) for k in S}
    ra = ascent(lib, Sall, P, 0, lp, init=bf["map"], max_sweeps=0)
    print("\nRECOVERY (best-of-20 map, letter accuracy vs true Cicero): learn %.4f | selection %.4f | TEST(15%%) %.4f | whole text %.4f"
          % (rec["learn"]["acc"], rec["sel"]["acc"], rec["test"]["acc"], ra["acc"]))
    print("  (a) recovery >= 99%%: %s on test split, %s on whole text"
          % ("PASS" if rec["test"]["acc"] >= 0.99 else "FAIL", "PASS" if ra["acc"] >= 0.99 else "FAIL"))
    r4 = rows[4]
    print("  (b) 3-seed spread at P=4 (learn bits/char) = %.4f -> %s (threshold 0.3)"
          % (r4["spread"], "PASS" if r4["spread"] < 0.3 else "FAIL"))
    print("      3-seed spread at chosen P=%d = %.4f ; 20-ascent spread = %.4f" % (P, rows[P]["spread"], pf.max() - pf.min()))
    print("      3 seeds at P=4, accuracy on learn split: %s" % " ".join("%.4f" % r["acc"] for r in r4["runs"]))
    m = Sall[0] >= 0; dec_txt = "".join(L[x] if x < 24 else " " for x in ra["dec"][3:])
    true_txt = "".join(L[x] if x < 24 else " " for x in Sall[2][3:])
    tw = len(spl["test"]); print("\nTEST SPLIT sample (first 40 words) decoded vs true:")
    off = len(" ".join(words[:b2])) + 1
    print("  dec :", dec_txt[off:off + 260]); print("  true:", true_txt[off:off + 260])
    print("\nELAPSED %.1fs" % (time.time() - t00))

if __name__ == "__main__":
    main()

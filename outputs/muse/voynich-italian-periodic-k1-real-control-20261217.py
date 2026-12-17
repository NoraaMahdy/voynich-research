#!/usr/bin/env python3
"""K1 وحده على الضابط المشفّر الحقيقي — النسخة المستقبلية 2026-12-17.
قرارا نورا 2026-12-16: INVALID-K3 مع مراجعة بشرية؛ فجوة 0.04 بالضبط
عتبتها 0.01 وفرق يساوي العتبة بالضبط ضرب K3. صعودات مشفّر بس،
مقيدة بالتعددية بند 5أ، ولا بوابة بعد K1. قابل للاستئناف لكل صعود.
"""
import collections, hashlib, json, math, struct, subprocess, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

print("BPS-1 SCHEMA HASH: 33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076", flush=True)
HOME = Path.home(); HERE = Path(__file__).resolve().parent
DATA = HERE / "voynich-italian-periodic-k1-real-control-20261217-data"
DATA.mkdir(exist_ok=True)
ITALIAN = "abcdefghilmnopqrstuvz"; IT = {c: i for i, c in enumerate(ITALIAN)}
CONTROL_UNITS = ["a_A","a_B","b","c_A","c_B","d","e_A","e_B","f","g","h","i_A","i_B","l_A","l_B","m","n_A","n_B","o_A","o_B","p","q","r_A","r_B","s_A","s_B","t_A","t_B","u","v","z"]
DUPLICATED = set("aeionrtslc"); SHIFTS = [19, 8, 11, 2, 8]
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_text(t): return sha(t.encode())

# نواة C معممة من نواة قفل m4 (طول دورة معامل، خلايا uint16)
C_SRC = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
static const char *ALPHA="abcdefghilmnopqrstuvz";
static double *logp; static double LAM; static int Lglob, NCELL;
typedef struct{int cnt,len,hit;uint64_t klo,khi;double score;unsigned char dec[24];unsigned short cells[24];} Type;
static Type *types; static int ntypes;
typedef struct{int ti;uint32_t posmask;uint32_t partners;uint64_t clo,chi;} Occ;
static Occ **cell_occ; static int *cell_n;
static uint64_t pow9_[9];
#define HSIZE 65536
static uint64_t h_lo[HSIZE],h_hi[HSIZE]; static char hused[HSIZE];
#define BBITS (1u<<18)
static uint64_t bloom[BBITS/64];
static uint64_t mix64(uint64_t x){x^=x>>33;x*=0xff51afd7ed558ccdULL;x^=x>>33;x*=0xc4ceb9fe1a85ec53ULL;x^=x>>33;return x;}
static unsigned long hmix(uint64_t lo,uint64_t hi){return mix64(lo^hi*0x9E3779B97F4A7C15ULL)&(HSIZE-1);}
static uint64_t bloom_hash(uint64_t lo,uint64_t hi){uint64_t h=lo+hi*0x9E3779B97F4A7C15ULL;h^=h>>29;h*=0xBF58476D1CE4E5B9ULL;h^=h>>32;return h;}
static void bloom_add(uint64_t lo,uint64_t hi){uint64_t h=bloom_hash(lo,hi);unsigned b1=h&(BBITS-1),b2=(h>>20)&(BBITS-1);bloom[b1>>6]|=1ULL<<(b1&63);bloom[b2>>6]|=1ULL<<(b2&63);}
static int in_list_h(uint64_t lo,uint64_t hi,uint64_t h){unsigned b1=h&(BBITS-1),b2=(h>>20)&(BBITS-1);
 if(!(bloom[b1>>6]&(1ULL<<(b1&63))))return 0; if(!(bloom[b2>>6]&(1ULL<<(b2&63))))return 0;
 unsigned long hh=hmix(lo,hi);while(hused[hh]){if(h_lo[hh]==lo&&h_hi[hh]==hi)return 1;hh=(hh+1)&(HSIZE-1);}return 0;}
static int in_list_key(uint64_t lo,uint64_t hi){return in_list_h(lo,hi,bloom_hash(lo,hi));}
static void bloom_prefetch(uint64_t h){unsigned b1=h&(BBITS-1),b2=(h>>20)&(BBITS-1);
 __builtin_prefetch(&bloom[b1>>6],0,1);__builtin_prefetch(&bloom[b2>>6],0,1);}
static int ctx_code(const unsigned char*p,int n){if(n==0)return 0;if(n==1)return 1+p[0];if(n==2)return 22+p[0]*21+p[1];return 463+p[0]*441+p[1]*21+p[2];}
static double word_score(const unsigned char*dec,int len){double s=0;for(int i=0;i<len;i++){int st=i-3;if(st<0)st=0;s+=logp[ctx_code(dec+st,i-st)*21+dec[i]];}return s;}
static uint64_t sm_next(uint64_t*st){*st+=0x9E3779B97F4A7C15ULL;uint64_t z=*st;z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL;z=(z^(z>>27))*0x94D049BB133111EB;return z^(z>>31);}
static unsigned char *curmap;
static double curJ,curScore; static long curHits;
static void refresh_all(void){curScore=0;curHits=0;for(int t=0;t<ntypes;t++){Type*T=&types[t];T->klo=0;T->khi=0;for(int i=0;i<T->len;i++){T->dec[i]=curmap[T->cells[i]];if(i<9)T->klo+=(uint64_t)(T->dec[i]+1)*pow9_[i];else T->khi+=(uint64_t)(T->dec[i]+1)*pow9_[i-9];}T->hit=in_list_key(T->klo,T->khi);T->score=word_score(T->dec,T->len);curScore+=T->cnt*T->score;curHits+=(long)T->cnt*T->hit;}curJ=curScore+LAM*curHits;}
static __attribute__((always_inline)) inline double delta_ds(Type*T,uint32_t pos_a,uint32_t pos_b,int La,int Lb){
 uint32_t m=pos_a|pos_b; uint32_t aff=(m|(m<<1)|(m<<2)|(m<<3));
 aff&=((1u<<T->len)-1);
 int idxn[24],idxo[24],nn=0;
 while(aff){int i=__builtin_ctz(aff);aff&=aff-1;
  int nlet=((pos_a>>i)&1)?Lb:(((pos_b>>i)&1)?La:T->dec[i]);
  int co,cn;
  if(i>=3){
   int a0=T->dec[i-3],a1=T->dec[i-2],a2=T->dec[i-1];
   co=463+a0*441+a1*21+a2;
   int b0=((pos_a>>(i-3))&1)?Lb:(((pos_b>>(i-3))&1)?La:a0);
   int b1=((pos_a>>(i-2))&1)?Lb:(((pos_b>>(i-2))&1)?La:a1);
   int b2=((pos_a>>(i-1))&1)?Lb:(((pos_b>>(i-1))&1)?La:a2);
   cn=463+b0*441+b1*21+b2;
  }else if(i==2){
   co=22+T->dec[0]*21+T->dec[1];
   int b0=(pos_a&1)?Lb:((pos_b&1)?La:T->dec[0]);
   int b1=((pos_a>>1)&1)?Lb:(((pos_b>>1)&1)?La:T->dec[1]);
   cn=22+b0*21+b1;
  }else if(i==1){
   co=1+T->dec[0];
   int b0=(pos_a&1)?Lb:((pos_b&1)?La:T->dec[0]);
   cn=1+b0;
  }else{co=0;cn=0;}
  idxn[nn]=cn*21+nlet;idxo[nn]=co*21+T->dec[i];nn++;}
 for(int j=0;j<nn;j++){__builtin_prefetch(&logp[idxn[j]],0,1);__builtin_prefetch(&logp[idxo[j]],0,1);}
 double ds=0;
 for(int j=0;j<nn;j++)ds+=logp[idxn[j]]-logp[idxo[j]];
 return ds;}
static void apply_cell(int c,int letter){
 int old=curmap[c];curmap[c]=letter;
 for(int k=0;k<cell_n[c];k++){if(k+16<cell_n[c])__builtin_prefetch(&types[cell_occ[c][k+16].ti]);Occ*O=&cell_occ[c][k];Type*T=&types[O->ti];
  curScore-=T->cnt*T->score;curHits-=(long)T->cnt*T->hit;
  int d=letter-old;
  uint64_t nlo=(uint64_t)((int64_t)T->klo+(int64_t)d*(int64_t)O->clo);
  uint64_t nhi=(uint64_t)((int64_t)T->khi+(int64_t)d*(int64_t)O->chi);
  uint64_t bh=bloom_hash(nlo,nhi);bloom_prefetch(bh);
  double ds=delta_ds(T,O->posmask,0,old,letter);
  uint32_t m=O->posmask;while(m){int i=__builtin_ctz(m);m&=m-1;T->dec[i]=(unsigned char)letter;}
  T->score+=ds;
  T->klo=nlo;T->khi=nhi;
  T->hit=in_list_h(nlo,nhi,bh);
  curScore+=T->cnt*T->score;curHits+=(long)T->cnt*T->hit;}
 curJ=curScore+LAM*curHits;}
static void occ_of(Type*T,int c,uint32_t*pos,uint64_t*clo,uint64_t*chi){
 uint32_t p=0;uint64_t lo=0,hi=0;
 for(int i=0;i<T->len;i++)if(T->cells[i]==c){p|=1u<<i;if(i<9)lo+=pow9_[i];else hi+=pow9_[i-9];}
 *pos=p;*clo=lo;*chi=hi;}
static double swap_delta(int a,int b){
 int La=curmap[a],Lb=curmap[b]; if(La==Lb)return 0;
 double total=0;
 for(int side=0;side<2;side++){
  int c=side?b:a; int other=side?a:b;
  for(int k=0;k<cell_n[c];k++){if(k+16<cell_n[c])__builtin_prefetch(&types[cell_occ[c][k+16].ti]);Occ*O=&cell_occ[c][k];Type*T=&types[O->ti];
   if(side==1&&((O->partners>>(a%31))&1u))continue;
   uint32_t pos_c=O->posmask,pos_o=0;uint64_t clo_c=O->clo,chi_c=O->chi,clo_o=0,chi_o=0;
   if((O->partners>>(other%31))&1u)occ_of(T,other,&pos_o,&clo_o,&chi_o);
   uint32_t pos_a,pos_b;uint64_t clo_a,chi_a,clo_b,chi_b;
   if(side==0){pos_a=pos_c;clo_a=clo_c;chi_a=chi_c;pos_b=pos_o;clo_b=clo_o;chi_b=chi_o;}
   else{pos_b=pos_c;clo_b=clo_c;chi_b=chi_c;pos_a=pos_o;clo_a=clo_o;chi_a=chi_o;}
   int dd=Lb-La;
   uint64_t nlo=(uint64_t)((int64_t)T->klo+(int64_t)dd*((int64_t)clo_a-(int64_t)clo_b));
   uint64_t nhi=(uint64_t)((int64_t)T->khi+(int64_t)dd*((int64_t)chi_a-(int64_t)chi_b));
   uint64_t bh=bloom_hash(nlo,nhi);bloom_prefetch(bh);
   double ds=delta_ds(T,pos_a,pos_b,La,Lb);
   total+=T->cnt*((in_list_h(nlo,nhi,bh)-T->hit)*LAM+ds);}}
 return total;}
static int ascent(long n_learn,int*sweeps_out,long*moves_out){
 long moves=0;
 for(int sweep=1;sweep<=200;sweep++){double gain=0;
  for(int p=0;p<Lglob;p++)for(int u1=0;u1<31;u1++)for(int u2=u1+1;u2<31;u2++){
   int a=p*31+u1,b=p*31+u2; if(curmap[a]==curmap[b])continue;
   double d=swap_delta(a,b);
   if(d>0){int La=curmap[a],Lb=curmap[b];apply_cell(a,Lb);apply_cell(b,La);gain+=d;moves++;}}
  *sweeps_out=sweep;*moves_out=moves;
  if(gain<=0||gain/(double)n_learn<1e-6){refresh_all();return sweep;}}
 refresh_all();*moves_out=moves;return 200;}
int main(int argc,char**argv){
 printf("BPS-1 SCHEMA HASH: 33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076\n");
 Lglob=atoi(argv[1]); NCELL=Lglob*31; LAM=atof(argv[2]); long n_learn=atol(argv[3]);
 pow9_[0]=1;for(int i=1;i<9;i++)pow9_[i]=pow9_[i-1]*22;
 FILE*f=fopen(argv[4],"rb");logp=malloc(9724*21*sizeof(double));if(fread(logp,sizeof(double),9724*21,f)!=9724*21)return 1;fclose(f);
 f=fopen(argv[5],"r");char line[64];
 while(fgets(line,sizeof line,f)){int n=strlen(line);while(n&&(line[n-1]=='\n'||line[n-1]=='\r'))line[--n]=0;if(!n)continue;
  if(n>23)continue;
  uint64_t lo=0,hi=0;for(int i=0;i<n;i++){const char*p=strchr(ALPHA,line[i]);if(i<9)lo+=(uint64_t)((p-ALPHA)+1)*pow9_[i];else hi+=(uint64_t)((p-ALPHA)+1)*pow9_[i-9];}
  unsigned long h=hmix(lo,hi);while(hused[h])h=(h+1)&(HSIZE-1);hused[h]=1;h_lo[h]=lo;h_hi[h]=hi;bloom_add(lo,hi);}
 fclose(f);
 f=fopen(argv[6],"rb");if(fread(&ntypes,4,1,f)!=1)return 1;types=calloc(ntypes,sizeof(Type));
 for(int t=0;t<ntypes;t++){if(fread(&types[t].cnt,4,1,f)!=1)return 1;if(fread(&types[t].len,4,1,f)!=1)return 1;if(types[t].len>23)return 2;if(fread(types[t].cells,2,types[t].len,f)!=(size_t)types[t].len)return 1;}fclose(f);
 cell_occ=malloc(NCELL*sizeof(Occ*));cell_n=calloc(NCELL,sizeof(int));
 int *last=calloc(NCELL,sizeof(int));for(int c=0;c<NCELL;c++)last[c]=-1;
 for(int t=0;t<ntypes;t++){Type*T=&types[t];for(int i=0;i<T->len;i++){int c=T->cells[i];if(last[c]!=t){last[c]=t;cell_n[c]++;}}}
 for(int c=0;c<NCELL;c++){cell_occ[c]=malloc((cell_n[c]?cell_n[c]:1)*sizeof(Occ));cell_n[c]=0;last[c]=-1;}
 int *occpos=malloc(NCELL*sizeof(int));
 for(int t=0;t<ntypes;t++){Type*T=&types[t];
  uint32_t pmask[12]={0};for(int i=0;i<T->len;i++){int c=T->cells[i];pmask[c/31]|=1u<<(c%31);}
  for(int i=0;i<T->len;i++){int c=T->cells[i];
   if(last[c]!=t){last[c]=t;occpos[c]=cell_n[c]++;Occ*O=&cell_occ[c][occpos[c]];O->ti=t;O->posmask=0;O->clo=0;O->chi=0;O->partners=pmask[c/31];}
   Occ*O=&cell_occ[c][occpos[c]];O->posmask|=1u<<i;if(i<9)O->clo+=pow9_[i];else O->chi+=pow9_[i-9];}}
 uint64_t seeds[100];f=fopen(argv[7],"rb");if(fread(seeds,8,100,f)!=100)return 1;fclose(f);
 unsigned char *basemap=malloc(NCELL);f=fopen(argv[8],"rb");if(fread(basemap,1,NCELL,f)!=(size_t)NCELL)return 1;fclose(f);
 int basecnt[12][21]={{0}};for(int p=0;p<Lglob;p++)for(int u=0;u<31;u++)basecnt[p][basemap[p*31+u]]++;
 unsigned char *bestmap=malloc(NCELL);double bestJ=-1e100;int bestSrc=-1,bestSweeps=0;long bestMoves=0,bestHits=0;
 curmap=malloc(NCELL);
 int jitter[5]={0,4,8,16,24}; int mult_ok=0;
 static unsigned char cache_init[100][372]; static unsigned char cache_final[100][372];
 static double cache_J0[100],cache_J[100],cache_score[100];
 static long cache_hits[100],cache_moves[100]; static int cache_sweeps[100]; int ncache=0;
 for(int r=0;r<100;r++){uint64_t st=seeds[r];memcpy(curmap,basemap,NCELL);int s=jitter[r%5];
  for(int k=0;k<s;k++){int p=(int)(sm_next(&st)%Lglob);int u1=(int)(sm_next(&st)%31);int u2;do{u2=(int)(sm_next(&st)%31);}while(u2==u1);
   unsigned char tmp=curmap[p*31+u1];curmap[p*31+u1]=curmap[p*31+u2];curmap[p*31+u2]=tmp;}
  int ci=-1;for(int q=0;q<ncache;q++)if(memcmp(cache_init[q],curmap,NCELL)==0){ci=q;break;}
  double J0;int sw;long mv;
  if(ci>=0){memcpy(curmap,cache_final[ci],NCELL);refresh_all();
   J0=cache_J0[ci];sw=cache_sweeps[ci];mv=cache_moves[ci];
   curJ=cache_J[ci];curScore=cache_score[ci];curHits=cache_hits[ci];}
  else{unsigned char initmap[372];memcpy(initmap,curmap,NCELL);
   refresh_all();J0=curJ;ascent(n_learn,&sw,&mv);
   memcpy(cache_init[ncache],initmap,NCELL);memcpy(cache_final[ncache],curmap,NCELL);
   cache_J0[ncache]=J0;cache_J[ncache]=curJ;cache_score[ncache]=curScore;
   cache_hits[ncache]=curHits;cache_sweeps[ncache]=sw;cache_moves[ncache]=mv;ncache++;}
  int cnt[12][21]={{0}};for(int p=0;p<Lglob;p++)for(int u=0;u<31;u++)cnt[p][curmap[p*31+u]]++;
  if(memcmp(basecnt,cnt,sizeof basecnt)==0)mult_ok++;
  printf("start %d jitter %d J0 %.6f J %.6f score %.6f hits %ld sweeps %d moves %ld\n",r+1,s,J0,curJ,curScore,curHits,sw,mv);fflush(stdout);
  if(r==0){printf("RAWBASE J %.10f score %.10f hits %ld sweeps %d moves %ld map ",curJ,curScore,curHits,sw,mv);
   for(int c=0;c<NCELL;c++)printf("%d%s",curmap[c],c<NCELL-1?",":"\n");fflush(stdout);}
  if(curJ>bestJ){bestJ=curJ;bestSrc=r+1;bestSweeps=sw;bestMoves=mv;bestHits=curHits;memcpy(bestmap,curmap,NCELL);}}
 printf("MULTCHECK %d / 100\n",mult_ok);
 printf("BEST src %d J %.10f hits %ld sweeps %d moves %ld map ",bestSrc,bestJ,bestHits,bestSweeps,bestMoves);
 for(int c=0;c<NCELL;c++)printf("%d%s",bestmap[c],c<NCELL-1?",":"\n");
 return 0;}
'''

def ctx_code(prev):
    if not prev: return 0
    if len(prev) == 1: return 1 + prev[0]
    if len(prev) == 2: return 22 + prev[0] * 21 + prev[1]
    return 463 + prev[0] * 441 + prev[1] * 21 + prev[2]

def build_model(lines, delta=0.1):
    counts = collections.Counter(); totals = collections.Counter()
    for line in lines:
        for w in line:
            ids = [IT[c] for c in w]
            for i, c in enumerate(ids):
                cd = ctx_code(ids[max(0, i - 3):i])
                counts[(cd, c)] += 1; totals[cd] += 1
    logp = [0.0] * (9724 * 21)
    for cd in range(9724):
        den = totals.get(cd, 0) + 21 * delta
        for c in range(21):
            logp[cd * 21 + c] = math.log2((counts.get((cd, c), 0) + delta) / den)
    return logp

def word_bits(dec, logp):
    return sum(logp[ctx_code(dec[max(0, i - 3):i]) * 21 + dec[i]]
               for i in range(len(dec)))

# مدخلات
spec = HERE / "voynich-italian-periodic-future-spec-20261217.md"
pipe = HERE / "voynich-italian-periodic-future-pipeline-20261217.py"
assert sha(spec.read_bytes()) == "41504dafc5f226d88a317bff2db4a443735f5bf1dae0c475a4daae218a0d4122"
assert sha(pipe.read_bytes()) == "7bb09a0a8f967b599acabe5d96314064e26c6e003ee19c4f2b4b9482c90fd8fc"
dante_path = HOME / "workspace/user/files/dante_petrocchi_commedia_clean_D-aa74330e.txt"
manzoni_path = HOME / "workspace/user/files/manzoni_1840_clean_D-76233f8f.txt"
assert sha(dante_path.read_bytes()) == "a14cf6079a71b2c97c6819ee7c4978de2b11415fda34675503e20294f7a26cd1"
assert sha(manzoni_path.read_bytes()) == "cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678"
bps = HOME / "workspace/user/files/bps1-schema-v5.json"
assert sha(bps.read_bytes()) == "33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076"
dante_lines = [l.split() for l in dante_path.read_text(encoding="utf-8").splitlines()]
manzoni_lines = [l.split() for l in manzoni_path.read_text(encoding="utf-8").splitlines()]
logp = build_model(dante_lines)
model_bytes = struct.pack("<%dd" % len(logp), *logp)
assert sha(model_bytes) == "844af4ee73d6f8ef25ebe47660bb44b7a90ec1799266c9925e8c09a8c2d13f3d"
(DATA / "model_dante.bin").write_bytes(model_bytes)

def normalize_word(w):
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in w if unicodedata.category(c) != "Mn")
freq = HOME / "workspace/goals/voynich-language-solution-nightly-reading-work/hidden_files/v24-run/inputs/it_full.txt"
real, seen = [], set()
for line in freq.read_text(encoding="utf-8", errors="replace").splitlines():
    parts = line.split()
    if not parts: continue
    w = normalize_word(parts[0])
    if w and all(c in IT for c in w) and w not in seen:
        seen.add(w); real.append(w)
        if len(real) >= 20000: break
assert len(real) == 20000
assert sha(("\n".join(real) + "\n").encode()) == "7d46cd6b35a095750ce85b82ecafb2bab1beb028d841d46e5643538c671ca9e7"
(DATA / "words.txt").write_text("\n".join(real) + "\n", encoding="utf-8")

# الضابط الحقيقي: كلمات (سطر، مواضع عالمية، وحدات، أصل)
cidx = {u: i for i, u in enumerate(CONTROL_UNITS)}
words = []; gl = 0
for li, line in enumerate(manzoni_lines):
    for w in line:
        gls, units = [], []
        for ch in w:
            if ch in DUPLICATED:
                variant = hashlib.sha256((str(gl) + "42").encode()).digest()[-1] % 2
                name = f"{ch}_{'B' if variant else 'A'}"
            else:
                name = ch
            units.append((cidx[name] + SHIFTS[gl % 5]) % 31)
            gls.append(gl); gl += 1
        words.append((li, tuple(gls), tuple(units), w))
assert gl == 1017617
N = len(manzoni_lines); n_res = (3 * N + 10) // 20
n_learn_lines = (7 * (N - n_res) + 5) // 10
ordered = sorted(range(N), key=lambda i: (sha_text(str(i) + "42"), i))
split = {}
for i in ordered[:n_res]: split[i] = 2
for i in ordered[n_res:n_res + n_learn_lines]: split[i] = 0
for i in ordered[n_res + n_learn_lines:]: split[i] = 1
print(f"lines learn {n_learn_lines} selection {N-n_res-n_learn_lines} heldout {n_res}", flush=True)

def cells_of(word, L):
    return tuple((g % L) * 31 + u for g, u in zip(word[1], word[2]))

def prep(L):
    types = collections.Counter(cells_of(w, L) for w in words if split[w[0]] == 0)
    sel_types = collections.Counter(cells_of(w, L) for w in words if split[w[0]] == 1)
    n_learn = sum(cnt * len(c) for c, cnt in types.items())
    n_sel = sum(cnt * len(c) for c, cnt in sel_types.items())
    cellcnt = [0] * (L * 31)
    for cells, cnt in types.items():
        for c in cells: cellcnt[c] += cnt
    multiset = []
    for ch in ITALIAN: multiset += [IT[ch]] * (2 if ch in DUPLICATED else 1)
    ranked = sorted(multiset, key=lambda x: (-logp[x], x))
    base = [0] * (L * 31)
    for p in range(L):
        cells_sorted = sorted(range(p * 31, (p + 1) * 31),
                              key=lambda c: (-cellcnt[c], c))
        for c, letter in zip(cells_sorted, ranked): base[c] = letter
    tp = DATA / f"types_L{L}.bin"
    with open(tp, "wb") as f:
        f.write(struct.pack("<i", len(types)))
        for cells, cnt in types.items():
            f.write(struct.pack("<ii", cnt, len(cells)))
            f.write(struct.pack("<%dH" % len(cells), *cells))
    (DATA / f"base_L{L}.bin").write_bytes(bytes(base))
    return types, sel_types, n_learn, n_sel, base

PREP = {L: prep(L) for L in range(1, 13)}

# تجميع النواة
(DATA / "kernel.c").write_text(C_SRC, encoding="utf-8")
subprocess.run(["gcc", "-O3", "-o", str(DATA / "kernel"), str(DATA / "kernel.c"), "-lm"],
               check=True)
print("kernel sha", sha(C_SRC.encode()),
      "bin sha", sha((DATA / "kernel").read_bytes()), flush=True)

def run_kernel(L, n_learn, types_path, seeds_path, base_path):
    out = subprocess.run([str(DATA / "kernel"), str(L), "10", str(n_learn),
                          str(DATA / "model_dante.bin"), str(DATA / "words.txt"),
                          str(types_path), str(seeds_path), str(base_path)],
                         capture_output=True, text=True, check=True)
    return out.stdout

# فحص تكافؤ عند L=5 على مدخلات تحقق m1 المحفوظة
def equivalence():
    done = DATA / "equiv_out_m1.txt"
    if done.exists():
        out = done.read_text(encoding="utf-8")
        best = [l for l in out.splitlines() if l.startswith("BEST")][0]
        ok = ("MULTCHECK 100 / 100" in out and
              best.startswith("BEST src 3 J -510514.2038539280 hits 118001 sweeps 16 moves 721"))
        print("equivalence L5 m1 reused", ok, best[:80], flush=True)
        assert ok
        return dict(best_line=best, match=True, reused=True)
    src = Path("/tmp/k1conval_types_m1.bin").read_bytes()
    off = 0; ntypes = struct.unpack_from("<i", src, off)[0]; off += 4
    conv = DATA / "equiv_types_m1.bin"
    with open(conv, "wb") as f:
        f.write(struct.pack("<i", ntypes))
        for _ in range(ntypes):
            cnt, ln = struct.unpack_from("<ii", src, off); off += 8
            cells = list(src[off:off + ln]); off += ln
            f.write(struct.pack("<ii", cnt, ln))
            f.write(struct.pack("<%dH" % ln, *cells))
    out = run_kernel(5, 615031, conv, "/tmp/k1conval_seeds_m1.bin",
                     "/tmp/k1conval_base_m1.bin")
    (DATA / "equiv_out_m1.txt").write_text(out, encoding="utf-8")
    best = [l for l in out.splitlines() if l.startswith("BEST")][0]
    old = [l for l in Path("/tmp/k1conval_out_m1.txt").read_text().splitlines()
           if l.startswith("BEST")][0]
    ok = best == old and "MULTCHECK 100 / 100" in out
    print("equivalence L5 m1", ok, best[:80], flush=True)
    assert ok
    return dict(best_line=best, match=True)

EQUIV = equivalence()

def ascent_seed(j):
    return int.from_bytes(hashlib.sha256(f"42|ascent|{j}".encode()).digest()[:8], "big")

def run_ascent(job):
    j, role, L = job
    out_path = DATA / f"ascent_{j:03d}.json"
    if out_path.exists():
        return json.loads(out_path.read_text(encoding="utf-8"))
    types, sel_types, n_learn, n_sel, base = PREP[L]
    seeds = [int.from_bytes(hashlib.sha256(
        f"42|constrained|{j}|freq|{r}".encode()).digest()[:8], "big")
        for r in range(1, 101)]
    sp = DATA / f"seeds_{j:03d}.bin"
    sp.write_bytes(struct.pack("<100Q", *seeds))
    out = run_kernel(L, n_learn, DATA / f"types_L{L}.bin", sp, DATA / f"base_L{L}.bin")
    (DATA / f"out_{j:03d}.txt").write_text(out, encoding="utf-8")
    lines = out.splitlines()
    best = [l for l in lines if l.startswith("BEST")][0]
    raw = [l for l in lines if l.startswith("RAWBASE")][0]
    mult = [l for l in lines if l.startswith("MULTCHECK")][0]
    bp = best.split(); rp = raw.split()
    mp = [int(x) for x in best.split(" map ")[1].split(",")]
    sel_bits = sum(cnt * word_bits([mp[c] for c in cells], logp)
                   for cells, cnt in sel_types.items())
    rec = dict(id=j, role=role, length=L, seed=ascent_seed(j),
               best_src=int(bp[2]), j_value=float(bp[4]), hits=int(bp[6]),
               sweeps=int(bp[8]), moves=int(bp[10]),
               raw_j=float(rp[2]), multcheck=mult,
               selection_bits=sel_bits, selection_denominator=n_sel,
               selection_score=sel_bits / n_sel, n_learn=n_learn,
               learn_types=len(types), map=mp,
               map_hash=sha_text("\n".join(
                   f"{p}\t{u}\t{mp[p*31+u]}" for p in range(L) for u in range(31)) + "\n"),
               out_hash=sha(out.encode()))
    tmp = out_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec), encoding="utf-8")
    tmp.replace(out_path)
    print(f"ascent {j} {role} L{L} J {rec['j_value']:.3f} "
          f"sel {rec['selection_score']:.6f}", flush=True)
    return rec

def main():
    sweep_jobs = [(57 + i, "cipher_sweep", 1 + i // 3) for i in range(36)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        sweep = list(ex.map(run_ascent, sweep_jobs))
    bic_table = []
    for L in range(1, 13):
        recs = [r for r in sweep if r["length"] == L]
        best = max(recs, key=lambda r: r["selection_bits"])
        n_learn = recs[0]["n_learn"]
        bic = best["selection_bits"] - 0.5 * (L * 31) * math.log2(n_learn)
        bic_table.append(dict(length=L, best_id=best["id"],
                              selection_bits=best["selection_bits"],
                              denominator=best["selection_denominator"],
                              score=best["selection_score"], bic=bic,
                              n_learn=n_learn))
    chosen = max(bic_table, key=lambda r: (r["bic"], -r["length"]))["length"]
    print("chosen cipher length", chosen, flush=True)
    final_jobs = [(93 + i, "cipher_final", chosen) for i in range(20)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        finals = list(ex.map(run_ascent, final_jobs))
    best_final = sorted(finals, key=lambda r: (-r["selection_score"],
                                               r["length"], r["seed"], r["id"]))[0]
    mp = best_final["map"]
    x_num = 0; x_den = 0
    for w in words:
        cells = cells_of(w, chosen)
        for c, ch in zip(cells, w[3]):
            x_den += 1
            if ITALIAN[mp[c]] == ch: x_num += 1
    x_pct = 100.0 * x_num / x_den
    cells_ok = None
    if chosen % 5 == 0:
        true5 = [IT[CONTROL_UNITS[(u - SHIFTS[p]) % 31].split("_")[0]]
                 for p in range(5) for u in range(31)]
        true = [true5[(p % 5) * 31 + u] for p in range(chosen) for u in range(31)]
        cells_ok = sum(1 for a, b in zip(mp, true) if a == b)
    k1_ok = chosen in (5, 10, 15) and x_pct >= 90.0
    summary = dict(verdict="PASS-K1" if k1_ok else "STOP-K1",
                   chosen_length=chosen, x_num=x_num, x_den=x_den, x_pct=x_pct,
                   cells_ok=cells_ok, cells_den=chosen * 31,
                   bic_table=bic_table, best_final={k: v for k, v in best_final.items() if k != "map"},
                   best_map=mp, equivalence=EQUIV,
                   sweep_ids=[r["id"] for r in sweep],
                   final_ids=[r["id"] for r in finals],
                   multcheck_all=all(r["multcheck"] == "MULTCHECK 100 / 100"
                                     for r in sweep + finals))
    (DATA / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
    print(json.dumps({k: summary[k] for k in
                      ("verdict", "chosen_length", "x_num", "x_den", "x_pct",
                       "cells_ok", "multcheck_all")}, ensure_ascii=False), flush=True)

if __name__ == "__main__":
    main()

import re, collections, random, json

raw = open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace').read().splitlines()

def clean_line(t):
    # IVTFF markup
    t = re.sub(r'<!.*?>', ' ', t)        # comments
    t = re.sub(r'<\$>', ' ', t)
    t = re.sub(r'<%>', ' ', t)
    t = re.sub(r'@\d+;', ' ', t)          # inline codes
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)   # [a:b] -> a
    t = re.sub(r'\{[^}]*\}', '', t)       # {..} delete
    t = re.sub(r'<[^>]*>', ' ', t)        # <..> delete
    t = re.sub(r'[\d]', ' ', t)
    t = t.replace(',', '.').replace('-', '.').replace('?', '.').replace('!', '.')
    t = t.replace('=', ' ')
    return t

lines = []
for ln in raw:
    if ln.startswith('#'):
        continue
    m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
    if not m:
        continue
    tag, body = m.group(1), m.group(2)
    if re.match(r'^f\d+[rv]\d*$', tag):   # page-level marker line, no text
        continue
    if 'H' in tag or 'S' in tag:
        pass
    body = clean_line(body)
    words = [w for w in re.split(r'[.\s]+', body) if w]
    words = [w for w in words if re.fullmatch(r"[A-Za-z']+", w)]
    if words:
        lines.append(words)

allw = [w for ln in lines for w in ln]
N = len(allw)
freq = collections.Counter(allw)
print("lines", len(lines), "tokens", N, "types", len(freq))

# adjacent identical pairs / runs
pairs = collections.Counter()
triples = collections.Counter()
runs = collections.Counter()
npair = ntri = 0
for ln in lines:
    i = 0
    while i < len(ln):
        j = i
        while j + 1 < len(ln) and ln[j+1] == ln[i]:
            j += 1
        runlen = j - i + 1
        if runlen >= 2:
            pairs[ln[i]] += 1
            npair += 1
            if runlen >= 3:
                triples[ln[i]] += 1
                ntri += 1
            runs[runlen] += 1
        i = j + 1

print("adjacent identical pairs:", npair, "| distinct words involved:", len(pairs))
print("runs of length>=3:", ntri, "| run length histogram:", dict(sorted(runs.items())))
print("top repeated-adjacent words:", pairs.most_common(15))

# explicit queries
for w in ['daiin','chol','ol','or','ar','y','s','qokaiin','sho']:
    print(f"  {w}: freq={freq.get(w,0)} adjpairs={pairs.get(w,0)} triples={triples.get(w,0)}")

# expected under unigram independence
exp = sum((c/N)**2 for c in freq.values()) * (N - len(lines))
print("expected adjacent identical pairs under unigram model:", round(exp,1), "observed:", npair, "ratio:", round(npair/exp,3) if exp else None)

# top-144 words: do they repeat adjacently?
top = [w for w,_ in freq.most_common(144)]
top_rep = [w for w in top if pairs.get(w,0) > 0]
print("top-144 words that appear in an adjacent repeat:", len(top_rep), "/144")
print("which:", top_rep)

# same-line vs cross-line: are repeats ever across a line break?
cross = 0
for a,b in zip(allw, allw[1:]):
    pass
# shuffled control preserving line lengths
random.seed(7)
shuf_pairs = 0
pool = allw[:]
random.shuffle(pool)
idx = 0
for ln in lines:
    seg = pool[idx:idx+len(ln)]; idx += len(ln)
    for k in range(len(seg)-1):
        if seg[k] == seg[k+1]:
            shuf_pairs += 1
print("shuffled control adjacent identical pairs:", shuf_pairs)
json.dump({"tokens":N,"types":len(freq),"adj_pairs":npair,"runs3":ntri,"expected":exp,
           "pairs":pairs.most_common(30),"top144_with_repeat":len(top_rep)},
          open('/tmp/rep.json','w'), ensure_ascii=False, indent=1)

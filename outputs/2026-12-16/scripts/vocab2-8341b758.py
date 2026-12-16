import re, json, sys
from collections import Counter
sys.path.insert(0, '/downloads')
import importlib.util
spec = importlib.util.spec_from_file_location('inv', '/downloads/invariants-9778ffbf.py')
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
su = inv.su

zl = []
for line in open('/downloads/ZL3b-n-7b351ee4.txt', encoding='utf-8', errors='replace'):
    m = re.match(r"^<([^>]+)>\s*(.*)$", line)
    if not m:
        continue
    tag, body = m.groups()
    if not re.search(r"(?:^|,)(@P0|\+P0)(?:$|,)", tag):
        continue
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body); b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b); b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b); b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
    w = " ".join(b.split()).split()
    if len(w) >= 4:
        zl.extend(''.join(su(x)) for x in w)


def latin_words(path):
    t = open(path, encoding='utf-8', errors='replace').read().lower()
    m = re.search(r"\*\*\* ?START OF[^\n]*\n(.*?)\*\*\* ?END OF", t, re.S)
    if m:
        t = m.group(1)
    t = t.replace('w', 'uu').replace('j', 'i').replace('k', 'c')
    t = ''.join(c if c in 'abcdefghilmnopqrstuvxyz' else ' ' for c in t)
    return t.split()


def stats(tokens, label):
    c = Counter(tokens)
    hap = sum(1 for v in c.values() if v == 1)
    lens = Counter(len(t) for t in tokens)
    tot = sum(lens.values())
    return {'label': label, 'tokens': len(tokens), 'types': len(c),
            'type_token': round(len(c) / max(1, len(tokens)), 4),
            'hapax_types': hap, 'hapax_pct_of_types': round(100 * hap / max(1, len(c)), 1),
            'mean_len': round(sum(L * n for L, n in lens.items()) / tot, 3),
            'p_len_le3': round(100 * sum(n for L, n in lens.items() if L <= 3) / tot, 1),
            'p_len_ge7': round(100 * sum(n for L, n in lens.items() if L >= 7) / tot, 1)}


N = len(zl)
rows = [stats(zl, 'ZL3b')]
for path, name in [('/downloads/voynich-kinnison/pg18837_latin_source.txt.txt', 'Pliny (Gutenberg)'),
                   ('/downloads/rep/voynich_replication/data/research/corpora/antidotarium_nicolai_latin_vandenberg1917.txt', 'Antidotarium'),
                   ('/downloads/rep/voynich_replication/data/research/corpora/cato_agri_norm.txt', 'Cato')]:
    try:
        ws = latin_words(path)
    except Exception as e:
        rows.append({'label': name, 'error': str(e)})
        continue
    rows.append(stats(ws[:N], name + ' (same tokens)'))
    rows.append({'label': name + ' (available tokens)', 'tokens': len(ws), 'types': len(Counter(ws))})

curve = []
for n in (2000, 4000, 8000, 16000, 32000):
    a = Counter(zl[:n])
    b = Counter(latin_words('/downloads/voynich-kinnison/pg18837_latin_source.txt.txt')[:n])
    curve.append({'n': n, 'zl_types': len(a), 'lat_types': len(b),
                  'zl_hapax_pct': round(100 * sum(1 for v in a.values() if v == 1) / len(a), 1),
                  'lat_hapax_pct': round(100 * sum(1 for v in b.values() if v == 1) / len(b), 1)})
out = {'rows': rows, 'curve': curve}
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open('/downloads/gen/vocab_cmp.json', 'w'), ensure_ascii=False, indent=1)

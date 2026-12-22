# -*- coding: utf-8 -*-
"""4.6 — full EVA character inventory from ZL3b: count, share, positional distribution."""
import re, json, csv
from collections import Counter

def rows(path):
    out = []
    for ln in open(path, encoding='utf-8', errors='replace'):
        if ln.startswith('#'):
            continue
        m = re.match(r"^<([^>]+)>\s*(.*)$", ln)
        if not m:
            continue
        b = m.group(2)
        b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", b)
        b = re.sub(r"\{[^}]*\}", "", b); b = re.sub(r"<[^>]*>", "", b)
        b = re.sub(r"@\d+;?", "", b); b = re.sub(r"\d+", "", b)
        b = re.sub(r"[.,\-]", " ", b)
        b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
        t = b.split()
        if t: out.append(t)
    return out

R = rows('inputs/ZL3b-n.txt')
cnt = Counter(); init = Counter(); med = Counter(); fin = Counter()
for line in R:
    for w in line:
        for i, ch in enumerate(w):
            cnt[ch] += 1
            if len(w) == 1: med[ch] += 1
            elif i == 0: init[ch] += 1
            elif i == len(w) - 1: fin[ch] += 1
            else: med[ch] += 1
total = sum(cnt.values())
recs = []
for ch, c in cnt.most_common():
    recs.append(dict(char=ch, count=c, share=round(c / total, 6),
                     word_initial=init[ch], word_medial=med[ch], word_final=fin[ch],
                     p_initial=round(init[ch] / c, 4), p_medial=round(med[ch] / c, 4),
                     p_final=round(fin[ch] / c, 4)))
with open('outputs/2026-12-22/4.6-letter-table/letters.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(recs[0].keys())); w.writeheader(); w.writerows(recs)
print(json.dumps(dict(lines=len(R), words=sum(len(l) for l in R), chars_total=total,
                      distinct=len(cnt), top=recs[:12]), ensure_ascii=False, indent=1))

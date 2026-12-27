#!/usr/bin/env python3
"""reader_compare.py (v3.3) - compare two readers, with success rates.

usage: python3 reader_compare.py readerA.csv readerB.csv [tol_px]
CSV columns: page,line,idx,x0,x1,label (label optional).
Per (page,line): internal boundaries are x1 of every segment except the last,
sorted by x0. Optimal matching within tol_px (default 10): max matched
count, then min total |diff|. Label pairs are one-to-one by descending IoU.
Prints JSON: matched/unmatched boundaries, mean |diff| of matched,
segment-count difference, label agreement over IoU>0.5 segment pairs.
"""
import csv, json, sys, collections


def load(path):
    lines = collections.defaultdict(list)
    for r in csv.DictReader(open(path, newline='')):
        lines[(r['page'].strip(), int(r['line']))].append(
            dict(x0=int(r['x0']), x1=int(r['x1']), label=(r.get('label') or '').strip()))
    for k in lines:
        lines[k].sort(key=lambda s: s['x0'])
    return lines


def boundaries(segs):
    return [s['x1'] for s in segs[:-1]]


def optimal_match(ba, bb, tol):
    """Max-cardinality matching within tol, then min total |diff|.
    Min-cost max-flow (successive shortest paths); returns list of diffs.
    Replaces greedy nearest, which can strand a boundary that had a match
    (A=[10,20], B=[0,19], tol=10: greedy matches 1, optimal matches 2)."""
    na, nb = len(ba), len(bb)
    # nodes: 0=source, 1..na A, na+1..na+nb B, last=sink
    N = na + nb + 2
    SRC, SNK = 0, N - 1
    graph = [[] for _ in range(N)]  # edge: [to, cap, cost, rev_index]

    def add(u, v, cap, cost):
        graph[u].append([v, cap, cost, len(graph[v])])
        graph[v].append([u, 0, -cost, len(graph[u]) - 1])

    for i in range(na):
        add(SRC, 1 + i, 1, 0)
    for j in range(nb):
        add(1 + na + j, SNK, 1, 0)
    for i, x in enumerate(ba):
        for j, y in enumerate(bb):
            if abs(x - y) <= tol:
                add(1 + i, 1 + na + j, 1, abs(x - y))
    diffs = []
    while True:
        dist = [None] * N; dist[SRC] = 0
        prev = [None] * N
        for _ in range(N):
            changed = False
            for u in range(N):
                if dist[u] is None:
                    continue
                for ei, e in enumerate(graph[u]):
                    if e[1] and (dist[e[0]] is None or dist[u] + e[2] < dist[e[0]]):
                        dist[e[0]] = dist[u] + e[2]; prev[e[0]] = (u, ei); changed = True
            if not changed:
                break
        if dist[SNK] is None:
            break
        v = SNK
        while v != SRC:
            u, ei = prev[v]
            e = graph[u][ei]
            e[1] -= 1; graph[v][e[3]][1] += 1
            v = u
        diffs.append(dist[SNK])
    return diffs


def compare(a_path, b_path, tol=10):
    A, B = load(a_path), load(b_path)
    keys = sorted(set(A) | set(B))
    matched = unmatched_a = unmatched_b = 0
    diffs = []
    seg_a = seg_b = 0
    label_pairs = label_agree = 0
    per_line = {}
    for k in keys:
        sa, sb = A.get(k, []), B.get(k, [])
        seg_a += len(sa); seg_b += len(sb)
        ba, bb = boundaries(sa), boundaries(sb)
        line_diffs = optimal_match(ba, bb, tol)
        m = len(line_diffs)
        matched += m; diffs += line_diffs
        unmatched_a += len(ba) - m
        unmatched_b += len(bb) - m
        # label pairing one-to-one by descending IoU, so one segment cannot
        # inflate the agreement count through several overlapping partners
        cand = []
        for i, s in enumerate(sa):
            for j, t in enumerate(sb):
                inter = max(0, min(s['x1'], t['x1']) - max(s['x0'], t['x0']))
                union = max(s['x1'], t['x1']) - min(s['x0'], t['x0'])
                if union and inter / union > 0.5 and s['label'] and t['label']:
                    cand.append((-(inter / union), i, j))
        used_a, used_b = set(), set()
        for _, i, j in sorted(cand):
            if i in used_a or j in used_b:
                continue
            used_a.add(i); used_b.add(j)
            label_pairs += 1
            label_agree += (sa[i]['label'] == sb[j]['label'])
        per_line['%s_L%d' % k] = dict(segments_a=len(sa), segments_b=len(sb),
                                      boundaries_a=len(ba), boundaries_b=len(bb), matched=m)
    return dict(tol_px=tol, lines=len(keys), segments_a=seg_a, segments_b=seg_b,
                segment_count_diff=seg_b - seg_a,
                boundaries_matched=matched, boundaries_unmatched_a=unmatched_a,
                boundaries_unmatched_b=unmatched_b,
                mean_abs_diff_matched=(sum(diffs) / len(diffs) if diffs else None),
                label_pairs=label_pairs, label_agree=label_agree,
                boundary_success_rate=(2*matched/(2*matched+unmatched_a+unmatched_b)
                    if (2*matched+unmatched_a+unmatched_b) else None),
                label_success_rate=(label_agree/label_pairs if label_pairs else None),
                success_rate=(2*label_agree/(seg_a+seg_b) if (seg_a+seg_b) else None),
                per_line=per_line)


if __name__ == '__main__':
    tol = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    print(json.dumps(compare(sys.argv[1], sys.argv[2], tol), ensure_ascii=False, indent=1, sort_keys=True))

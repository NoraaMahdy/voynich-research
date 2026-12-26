"""table.py - build the visual shape table (one row per cluster) as PNG.
Usage: python3 table.py OUTDIR clusters.csv --tag NAME [--min 3] [--per 8]
"""
import sys, os, csv, json, collections
from PIL import Image, ImageDraw
import shape_lib as S

outdir, csvp = sys.argv[1], sys.argv[2]
tag = sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else 'table'
MIN = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 3
PER = int(sys.argv[sys.argv.index('--per') + 1]) if '--per' in sys.argv else 8
base = os.path.dirname(csvp)
rows = list(csv.DictReader(open(csvp)))
for r in rows:
    if not (r.get('path') and os.path.exists(r['path'])):
        r['path'] = os.path.join(base, 'units', r['file'])
feats = [S.features(r['path']) for r in rows]
by = collections.defaultdict(list)
for i, r in enumerate(rows):
    by[int(r['cluster'])].append(i)
order = sorted(by.items(), key=lambda kv: -len(kv[1]))
pages = sorted({r['page'] for r in rows})

CELL, MED, LEFT = 72, 96, 250
per_sheet = 10
sheets = []
for s0 in range(0, len(order), per_sheet):
    chunk = [(c, m) for c, m in order[s0:s0+per_sheet] if len(m) >= MIN]
    if not chunk:
        continue
    W = LEFT + PER * CELL + 20
    H = 30 + len(chunk) * (MED + 8)
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    d.text((6, 8), f'{tag}: shape table — medoid + up to {PER} examples (left: cluster id, count, pages)', fill='black')
    for ri, (c, mem) in enumerate(chunk):
        y = 30 + ri * (MED + 8)
        med = S.medoid(mem, feats)
        others = [i for i in mem if i != med][:PER]
        src = Image.open(rows[med]['path']).convert('L')
        src.thumbnail((MED, MED))
        im.paste(src.convert('RGB'), (6, y))
        pg = sorted({rows[i]['page'] for i in mem})
        d.text((6, y + MED - 10), f'c{c}', fill='red')
        d.text((LEFT - 200, y + 8), f'c{c}  n={len(mem)}', fill='black')
        d.text((LEFT - 200, y + 26), f'pages={len(pg)}: ' + ','.join(pg), fill='black')
        d.text((LEFT - 200, y + 44), f'{len(mem)/len(rows)*100:.1f}% of units', fill='black')
        for k, i in enumerate(others):
            t = Image.open(rows[i]['path']).convert('L')
            t.thumbnail((CELL - 4, CELL - 4))
            im.paste(t.convert('RGB'), (LEFT + k * CELL, y + 10))
        d.line([(0, y + MED + 4), (W, y + MED + 4)], fill=(210, 210, 210))
    fn = os.path.join(outdir, f'{tag}-sheet{s0//per_sheet+1}.png')
    im.save(fn)
    sheets.append(fn)
print(json.dumps({'sheets': sheets, 'clusters_total': len(order),
                  'clusters_shown': sum(1 for c, m in order if len(m) >= MIN)}, ensure_ascii=False))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يختار عينة الصفحات النصية من بذرة مثبتة، ويكتب sample.csv.
البذرة = sha256 على بايتات seed.txt زي ما هي (نص أمر نورا، من غير تطبيع).
الاختيار = random.Random(int(hash,16)).sample(pages_sorted_alphabetic, 4)، وكل صفحة ٥ سطور (٠–٤).
مفيش قراءة ومفيش إحداثيات هنا: السطور بترقم بس، والصناديق بتتحدد بعدين من الصورة.
"""
import csv, hashlib, random, os

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, 'text-pages.csv')
SEED = os.path.join(HERE, 'seed.txt')
OUT = os.path.join(HERE, 'sample.csv')

N_PAGES = 4
LINES_PER_PAGE = 5

def main():
    seed_bytes = open(SEED, 'rb').read()
    h = hashlib.sha256(seed_bytes).hexdigest()
    seed_int = int(h, 16)
    rows = list(csv.DictReader(open(PAGES, encoding='utf-8')))
    elig = sorted(r['page'] for r in rows if r['eligible'] == 'yes')
    chosen = random.Random(seed_int).sample(elig, N_PAGES)
    lines = [(p, k) for p in chosen for k in range(LINES_PER_PAGE)]
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['page', 'line'])
        for p, k in lines:
            w.writerow([p, k])
    print('seed.txt bytes: %d' % len(seed_bytes))
    print('seed sha256: %s' % h)
    print('seed int: %d' % seed_int)
    print('eligible pages: %d' % len(elig))
    print('eligible list: %s' % ', '.join(elig))
    print('chosen pages (%d): %s' % (N_PAGES, ', '.join(chosen)))
    print('lines per page: %d' % LINES_PER_PAGE)
    print('sample rows: %d' % len(lines))
    print('sample rows: %s' % ' '.join('%s/%d' % (p, k) for p, k in lines))
    print('sha256(sample.csv) = %s' % hashlib.sha256(open(OUT, 'rb').read()).hexdigest())
    print('sha256(seed.txt) = %s' % hashlib.sha256(seed_bytes).hexdigest())

if __name__ == '__main__':
    main()

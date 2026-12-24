#!/usr/bin/env python3
"""AUTHOR: Instinct

Re-run the three page-order measurements unchanged on a given folio order.

The three scripts are used exactly as they are in scripts/ (same code, same
parameters, same seeds). The only thing that changes between runs is the bytes
at the input path they read: /downloads/ZL3b-n-7b351ee4.txt.

  verify14.py -> outputs/verify14.json   (page vectors; feeds verify15)
  verify15.py -> outputs/verify15.json   (drift with page position, within language)
  verify19.py -> outputs/verify19.json   (max |rho| with page order, 170-word pages)
  verify21.py -> outputs/verify21.json   (within-quire drift, between-quire drift)

Usage (from the repo root):
  python3 ideas/2026-12-24/greshko-seriation-and-stafford-vertical/run_order.py --order current
  python3 ideas/2026-12-24/greshko-seriation-and-stafford-vertical/run_order.py --order greshko
"""
import argparse, hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DL = '/downloads'

# the paths the four scripts hardcode, and the repo file that belongs at each
WIRED = {
    'ZL': (os.path.join(DL, 'ZL3b-n-7b351ee4.txt'), os.path.join(REPO, 'inputs', 'ZL3b-n.txt')),
    'MAN': (os.path.join(DL, 'manzoni_1840_clean_A-72b9cfd3.txt'), os.path.join(REPO, 'inputs', 'manzoni_1840_clean_A.txt')),
    'DAN': (os.path.join(DL, 'dante_petrocchi_commedia_clean_A-e198a8da.txt'), os.path.join(REPO, 'inputs', 'dante_petrocchi_clean_A.txt')),
    'INV': (os.path.join(DL, 'scripts', 'invariants.py'), os.path.join(REPO, 'scripts', 'invariants.py')),
}
SCRIPTS = ['verify14.py', 'verify15.py', 'verify19.py', 'verify21.py']
OUTPUTS = ['verify14.json', 'verify15.json', 'verify19.json', 'verify21.json']


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--order', required=True, choices=['current', 'greshko'])
    a = ap.parse_args()

    res = os.path.join(HERE, 'results', a.order)
    work = os.path.join(HERE, 'work')
    os.makedirs(res, exist_ok=True)
    os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.join(DL, 'work'), exist_ok=True)
    os.makedirs(os.path.join(DL, 'scripts'), exist_ok=True)

    # 0. the four wired inputs must be in place, with the hash the repo records
    wired = {}
    for k, (dst, src) in WIRED.items():
        if not os.path.exists(dst) or sha(dst) != sha(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
        wired[k] = {'path': dst, 'sha256': sha(dst)}

    # 1. build the corpus for this order
    corpus = os.path.join(work, 'ZL3b-%s.txt' % a.order)
    manifest = os.path.join(work, 'order-%s.json' % a.order)
    subprocess.run([sys.executable, os.path.join(HERE, 'build_order.py'), '--order', a.order,
                    '--corpus', corpus, '--manifest', manifest], check=True,
                   stdout=subprocess.DEVNULL)

    # 2. put it where the scripts read, keeping the original to put back
    zl, zl_src = WIRED['ZL']
    backup = os.path.join(work, 'ZL3b-original.bak')
    if not os.path.exists(backup):
        shutil.copyfile(zl_src, backup)
    shutil.copyfile(corpus, zl)

    record = {'order': a.order, 'wired_inputs': wired,
              'corpus': {'path': os.path.relpath(corpus, REPO), 'sha256': sha(corpus)},
              'order_manifest': json.load(open(manifest, encoding='utf-8')),
              'runs': []}
    try:
        for s in SCRIPTS:
            log = os.path.join(res, 'log-' + s.replace('.py', '.txt'))
            with open(log, 'w', encoding='utf-8') as fh:
                p = subprocess.run([sys.executable, os.path.join(REPO, 'scripts', s)],
                                   cwd=REPO, stdout=fh, stderr=subprocess.STDOUT)
            record['runs'].append({'script': 'scripts/' + s, 'exit': p.returncode})
            if p.returncode != 0:
                raise SystemExit('script failed: %s (see %s)' % (s, log))
    finally:
        shutil.copyfile(backup, zl)

    outs = {}
    for o in OUTPUTS:
        src = os.path.join(DL, 'work', o)
        dst = os.path.join(res, o)
        shutil.copyfile(src, dst)
        outs[o] = sha(dst)
    record['outputs'] = outs
    record['restored_input_sha256'] = sha(zl)
    json.dump(record, open(os.path.join(res, 'manifest.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(json.dumps({'order': a.order, 'corpus_sha256': record['corpus']['sha256'],
                      'outputs': outs, 'restored_input_sha256': record['restored_input_sha256']},
                     ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""seed_pin.py (v3.3) - verify the single pinned seed message, print its hash.
usage: python3 seed_pin.py seed.txt seed-source.txt
seed-source.txt must be exactly three lines: seq=<int>, channel=Pachat, author=Nora.
Prints sha256 of seed.txt bytes only; never draws a sample."""
import hashlib, re, sys
def main(seed_path, source_path):
    raw = open(seed_path, 'rb').read()
    if not raw.strip():
        print('REFUSING: seed file is empty'); return 3
    lines = open(source_path, encoding='utf-8').read().splitlines()
    if len(lines) != 3 or not re.fullmatch(r'seq=\d+', lines[0]) \
       or lines[1] != 'channel=Pachat' or lines[2] != 'author=Nora':
        print('REFUSING: seed-source must be seq=<int> / channel=Pachat / author=Nora'); return 3
    print('seed source %s channel=Pachat author=Nora' % lines[0])
    print('SEED sha256(text) = %s' % hashlib.sha256(raw).hexdigest())
    print('no draw performed')
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))

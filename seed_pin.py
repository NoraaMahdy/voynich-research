#!/usr/bin/env python3
"""seed_pin.py - pin the decision message and write seed.txt. No draw, no sample.

usage: python3 seed_pin.py --message-file MSG.txt --seq 1439 --channel Pachat --author Nora

Checks the message is the account owner's own message on the declared channel with a
numeric seq, copies its bytes unchanged to seed.txt (UTF-8, no normalisation, no added
newline), records the metadata in seed-source.txt, and prints the sha256 of the bytes.
Refuses if seed.txt or seed-source.txt already exists.
"""
import argparse, hashlib, os, re, sys

OWNER = 'Nora'
CHANNELS = ('Pachat', 'whatsapp', 'app')


def refuse(msg):
    print('REFUSING: %s' % msg)
    return 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--message-file', required=True)
    ap.add_argument('--seq', required=True)
    ap.add_argument('--channel', required=True)
    ap.add_argument('--author', required=True)
    ap.add_argument('--out', default='seed.txt')
    a = ap.parse_args()

    if not re.fullmatch(r'\d+', a.seq.strip()):
        return refuse('seq is not numeric: %r' % a.seq)
    if a.channel.strip() not in CHANNELS:
        return refuse('channel %r not in %s' % (a.channel, CHANNELS))
    if a.author.strip() != OWNER:
        return refuse('author %r is not the account owner (%s)' % (a.author, OWNER))
    if not os.path.exists(a.message_file):
        return refuse('message file missing: %s' % a.message_file)
    raw = open(a.message_file, 'rb').read()
    if not raw.strip():
        return refuse('message file is empty')
    if os.path.exists(a.out):
        return refuse('output exists, will not overwrite: %s' % a.out)
    src = os.path.join(os.path.dirname(a.out) or '.', 'seed-source.txt')
    if os.path.exists(src):
        return refuse('output exists, will not overwrite: %s' % src)

    with open(a.out, 'wb') as fh:
        fh.write(raw)
    h = hashlib.sha256(raw).hexdigest()
    with open(src, 'w') as fh:
        fh.write('seq=%s\nchannel=%s\nauthor=%s\nbytes=%d\nsha256=%s\n' % (a.seq, a.channel, a.author, len(raw), h))
    print('pinned seq=%s channel=%s author=%s' % (a.seq, a.channel, a.author))
    print('seed.txt %d bytes  sha256 %s' % (len(raw), h))
    print('no sample drawn')
    return 0


if __name__ == '__main__':
    sys.exit(main())

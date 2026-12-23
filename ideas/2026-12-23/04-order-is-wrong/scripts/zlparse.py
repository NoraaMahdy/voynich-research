"""Shared read-only parser for the ZL3b-n IVTFF transcription (never writes to inputs/)."""
import re, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
ZL = os.path.join(ROOT, 'inputs', 'ZL3b-n.txt')

HDR = re.compile(r'^<(f[0-9]+[rv][0-9]*)>\s*<!([^>]*)>')
LOC = re.compile(r'^<(f[0-9]+[rv][0-9]*)\.([0-9]+),([^>]*)>\s*(.*)$')

def clean_words(body):
    b = re.sub(r'<![^>]*>', '', body)
    b = re.sub(r'<[^>]*>', '', b)
    b = re.sub(r'\{([^}]*)\}', r'\1', b)
    b = re.sub(r'\[([^:\]]*):([^\]]*)\]', r'\1', b)
    b = re.sub(r'\[([^\]]*)\]', r'\1', b)
    b = re.sub(r'@[0-9]+;?', '', b)
    return b.replace('\u2019', "'")

def parse(zl=ZL):
    cur = None
    out = []
    for raw in open(zl, encoding='utf-8', errors='replace'):
        line = raw.rstrip('\n')
        m = HDR.match(line)
        if m:
            tags = dict(re.findall(r'\$([A-Z])=([^\s>]+)', m.group(2)))
            cur = dict(folio=m.group(1), quire=tags.get('Q'), page=tags.get('P'),
                       leafpos=tags.get('F'), bifolio=tags.get('B'),
                       lang=tags.get('L'), hand=tags.get('H'), illus=tags.get('I'))
            continue
        m = LOC.match(line)
        if m and cur:
            body = clean_words(m.group(4)).strip()
            if not body:
                continue
            words = [w for w in re.split(r'[.,;=\s]+', body) if w]
            words = [w for w in words if not re.fullmatch(r'[!?*&+$#@%^~`|\\/<>\[\]{}()"\'-]*', w)]
            if not words:
                continue
            rec = dict(cur)
            rec['line'] = int(m.group(2))
            rec['locus_tag'] = m.group(3)
            rec['words'] = words
            out.append(rec)
    return out

def folio_key(f):
    m = re.match(r'f([0-9]+)([rv])([0-9]*)', f)
    return (int(m.group(1)), 0 if m.group(2) == 'r' else 1, m.group(3))

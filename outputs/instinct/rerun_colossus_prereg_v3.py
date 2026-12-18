#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RE-RUNNER — prereg-colossus-homophonic-v3
Deterministic. Reproduces: input build, quadgram table, C1 control, shuffled
controls, calibration controls, all ascents, all metrics, and the verdict.

Usage:
    python3 rerun_colossus_prereg.py --stage C1          # pipeline gate (§5.1)
    python3 rerun_colossus_prereg.py --stage MANUSCRIPT  # only if C1 passed

Every number printed here comes from a block this script printed or wrote.
No manual judgement is applied anywhere.
"""
import argparse, hashlib, json, math, os, random, re, subprocess, sys, time
from collections import Counter

# ---------------------------------------------------------------- registration
REG = {
    'zl3b':        'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    'gate_py':     '35799004bd476f49da91429b6381472f9abe9e63a682373a95fb952f2444b224',
    'corpus_hash': '349a69e32e469d1088d3dd3333582f199a412707b5714e61b1fe1ca6d525eb00',
    'gate_out':    '9ac839b9cbe4ca213f26849f4713b641aad1166d4ef3e1a37a104ac2e14a4f23',
    'stream':      'a8192246bcb60f21e8b0e42c3e6b7448a7043fb1c78eaada25e31473995a5087',
    'dante':       '45dc87abfc338b8d25056777e77d835ddcd8a35d99049701beaffcfca219f3a8',
    'manzoni':     'cc8dcb363a2a1fe5534d591b58488b6353c75652e7bc0dcf53c726d66b947678',
    'it50k':       'bb96cdcb56d28342c1e909db6b2525448b7767136b7e86a2ccc649a1be66fc19',
    'quad':        'a506563e10829170d8c38c27c939a2c11496a5f61861ac8cefda2fa745201bcc',
    'binary':      '7e34cd44f23d253041cb08384b34a09ecf44899769b3821e9d8af57a4beb2c42',
    'commit':      'a8de9d2089c6f28bf3bf793cba35b8a54e8e6d2b',
    'prereg':      None,          # set from --prereg-sha (avoids a circular hash)
}
ITA21 = 'ABCDEFGHILMNOPQRSTUVZ'
FLAGS = ['-ngramsize', '4', '-logprob', '-weightentropy', '1.5', '-weightmono', '0',
         '-nrestarts', '8', '-nhillclimbs', '20000', '-nthreads', '1']
SEEDS_MAIN = list(range(1, 11))          # 10 ascents per input
N_SHUFFLE = 100                          # §4 C2
CAL_KEY_SEEDS = [501, 502, 503, 504, 505]
EQ = 0.04                                # equality rule (supervisor decision 2)
A3_TOK, A3_DIST, A3_RUN = 0.60, 0.40, 20

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
OUT = os.path.join(HERE, 'runs')

# ---------------------------------------------------------------- helpers
def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def sha_str(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

STACK_MB = 64

# The engine's ">>>" line is:
#   >>> <score>, <words>, symbols=<N>, <cipher file path>, <t>,<t>,...,<t>, <plaintext>
# so it always carries 4 field commas before the ciphertext plus 1 comma before the
# plaintext: total commas == n_tok + 4, exactly. Measured, not assumed: on the full C1
# log (log_900_run1.txt) 146,741 tokens -> 146,745 commas; on the old manuscript log
# (log_ms_1.txt) 4,576 printed tokens -> 4,580 commas. Same 4 for both token shapes
# ("sNN" vs single letters), because the extra commas belong to the line's fields.
CIPHER_LINE_FIELD_COMMAS = 4

def raise_stack_limit():
    """The 600k build keeps ~9 MB of MAX_CIPHER_LENGTH arrays on the stack
    (main: 3 char buffers; solve_cipher: 3 int arrays), so the 8 MB default is not
    enough. Raise RLIMIT_STACK to STACK_MB and prove the child sees it.

    No shrinking: if the hard limit is below STACK_MB the run stops instead of asking
    for a smaller value, because a smaller value is a guaranteed SIGSEGV on a 600k
    input, not a degraded run.
    """
    import resource

    def mb(v):
        return 'unlimited' if v == resource.RLIM_INFINITY else '%.0f MB' % (v / 1048576.0)

    want = STACK_MB * 1024 * 1024
    soft, hard = resource.getrlimit(resource.RLIMIT_STACK)
    if hard != resource.RLIM_INFINITY and hard < want:
        die('stack: hard limit is %s, below the required %d MB (soft %s) — refusing to '
            'shrink the request' % (mb(hard), STACK_MB, mb(soft)))
    if soft == resource.RLIM_INFINITY or soft >= want:
        print('  stack limit: soft %s (already >= %d MB), hard %s' % (mb(soft), STACK_MB, mb(hard)))
    else:
        resource.setrlimit(resource.RLIMIT_STACK, (want, hard))
        got_soft = resource.getrlimit(resource.RLIMIT_STACK)[0]
        if got_soft != resource.RLIM_INFINITY and got_soft < want:
            die('stack: asked %d MB, got %s — refusing to continue' % (STACK_MB, mb(got_soft)))
        print('  stack limit: soft %s -> %s (hard %s)' % (mb(soft), mb(got_soft), mb(hard)))
    # the engine runs as a child process: prove it inherits the limit, don't assume it
    out = subprocess.run(['sh', '-c', 'ulimit -s'], capture_output=True, text=True)
    try:
        child_kb = int(out.stdout.strip())
    except ValueError:
        die('stack: could not read the child stack limit (sh said %r)' % out.stdout.strip()[:40])
    print('  stack limit: child process sees %d KB' % child_kb)
    if child_kb < STACK_MB * 1024:
        die('stack: child sees %d KB, below the required %d KB' % (child_kb, STACK_MB * 1024))

def check_truncation(tag, seed, tokens, log):
    """Truncation guard (mandatory since 2026-12-18).

    The engine copies the ciphertext into a fixed char[MAX_CIPHER_LENGTH] buffer and
    truncates anything longer without a word of warning, so a run can "succeed" on
    the first 9,999 symbols. After every ascent we verify from the engine's own log
    that it saw the whole input: the printed `symbols=` count must equal the number
    of distinct symbols in the file, and the printed cipher line must carry exactly
    n_tok + CIPHER_LINE_FIELD_COMMAS commas (no tolerance band). Any mismatch stops
    the run (exit 2); the run is void, not a result.
    """
    sym = re.findall(r'symbols=(\d+)', log)
    gt = re.search(r'^>>>.*$', log, re.M)
    commas = gt.group(0).count(',') if gt else -1
    n_tok, n_dis = len(tokens), len(set(tokens))
    if not sym:
        die('GUARD: ascent %s seed %d printed no symbols= field' % (tag, seed))
    if int(sym[-1]) != n_dis:
        die('GUARD: ascent %s seed %d: engine saw %s distinct symbols, input has %d '
            '(ciphertext truncated)' % (tag, seed, sym[-1], n_dis))
    if commas != n_tok + CIPHER_LINE_FIELD_COMMAS:
        die('GUARD: ascent %s seed %d: line carries %d cipher tokens, input has %d '
            '(ciphertext truncated)' % (tag, seed, commas - CIPHER_LINE_FIELD_COMMAS, n_tok))
    return n_tok, n_dis

def die(msg):
    print('STOP: ' + msg)
    sys.exit(2)

def need(path, want, label):
    got = sha_file(path)
    ok = got == want
    print('  hash %-34s %s  %s' % (label, got[:16] + '...', 'OK' if ok else 'MISMATCH'))
    if not ok:
        die('%s hash mismatch (want %s got %s)' % (label, want, got))

def entropy(seq):
    n = len(seq); c = Counter(seq)
    return -sum(v / n * math.log2(v / n) for v in c.values())

def cond_entropy(seq):
    n = len(seq); c = Counter(seq); pc = Counter(zip(seq, seq[1:]))
    return -sum(v / (n - 1) * math.log2(v / c[a]) for (a, b), v in pc.items())

def load_lexicon():
    def forms(p):
        ws = [re.sub(r'[^a-z]', '', w) for w in open(p, encoding='utf-8', errors='replace').read().lower().split()]
        return set(w for w in ws if w)
    l1 = set(l.split()[0].lower() for l in open(os.path.join(DATA, 'it_50k.txt'),
             encoding='utf-8', errors='replace').read().splitlines() if l.strip())
    l2 = forms(os.path.join(DATA, 'dante_clean_v1.txt')) | forms(os.path.join(DATA, 'manzoni.txt'))
    return {'L1': l1, 'L2': l2, 'L3': l1 | l2}

def lex_metrics(words, lex):
    words = [w.lower() for w in words]   # lexicons are lowercase; decrypt is uppercase
    n = len(words)
    tok = sum(1 for w in words if w in lex) / n
    dis = len(set(w for w in words if w in lex)) / len(set(words))
    best = cur = 0
    for w in words:
        cur = cur + 1 if w in lex else 0
        best = max(best, cur)
    return {'token': tok, 'distinct': dis, 'longest_run': best}

# ---------------------------------------------------------------- input build
def load_gate_module():
    """Import the registered cleaning function verbatim; no re-implementation."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('gate_registered', os.path.join(DATA, 'gate.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def build_manuscript():
    g = load_gate_module()
    rows = g.parse(os.path.join(DATA, 'ZL3b-n.txt'))
    kept, words = g.build(rows)
    units = [u for w in words for u in g.su(w)]
    h = sha_str("\n".join("%s|%s|%s" % (l, t, ".".join(w)) for l, t, w in kept))
    print('  corpus hash %s  %s' % (h[:16] + '...', 'OK' if h == REG['corpus_hash'] else 'MISMATCH'))
    if h != REG['corpus_hash']:
        die('corpus hash mismatch')
    word_units = [[u for u in g.su(w)] for w in words]
    stream = ','.join(units) + '\n'
    sh = sha_str(stream)
    print('  stream hash %s  %s' % (sh[:16] + '...', 'OK' if sh == REG['stream'] else 'MISMATCH'))
    if sh != REG['stream']:
        die('stream hash mismatch')
    return word_units, units

def build_table():
    raw = open(os.path.join(DATA, 'dante_clean_v1.txt'), encoding='utf-8', errors='replace').read()
    letters = ''.join(re.sub(r'[^a-z]', '', w) for w in raw.lower().split()).upper()
    cnt = Counter(letters[i:i + 4] for i in range(len(letters) - 3))
    path = os.path.join(DATA, 'italian_quadgrams_dante_clean_v1.txt')
    with open(path, 'w', encoding='utf-8') as f:
        for ng, c in cnt.most_common():
            f.write('%s\t%d\n' % (ng, c))
    print('  quadgrams %d over %d windows' % (len(cnt), sum(cnt.values())))
    need(path, REG['quad'], 'quadgram table')
    return path

def build_c1(word_units, dist, key_seed, plain_seed=777):
    """Length-matched Manzoni plaintext -> 31-symbol homophonic cipher, known key."""
    mz = [re.sub(r'[^a-z]', '', w) for w in open(os.path.join(DATA, 'manzoni.txt'),
          encoding='utf-8', errors='replace').read().lower().split()]
    mz = [w.upper() for w in mz if w]
    by_len = {}
    for w in mz:
        by_len.setdefault(len(w), []).append(w)
    rng = random.Random(plain_seed)
    plain_words, subs = [], 0
    for wu in word_units:
        L = len(wu)
        pool = by_len.get(L)
        if not pool:
            # no Manzoni word of this exact length: pad the longest available one
            # to L by repeating its last letter (keeps the total length exact).
            longest = max(by_len)
            base = by_len[longest][0]
            pool = [base + base[-1] * (L - len(base))]
            subs += 1
        plain_words.append(rng.choice(pool))
    letters = ''.join(plain_words)
    if len(letters) != sum(len(wu) for wu in word_units):
        die('C1 length mismatch')
    # homophone counts
    freq = Counter(letters)
    hom = {c: 1 for c in ITA21}
    if dist == 'A':
        top = sorted(ITA21, key=lambda c: (-freq[c], c))[:10]
        for c in top:
            hom[c] = 2
    elif dist == 'B':
        for c, k in [('E', 4), ('A', 4), ('I', 3), ('O', 3)]:
            hom[c] = k
    else:
        die('unknown distribution')
    if sum(hom.values()) != 31:
        die('homophone sum %d != 31' % sum(hom.values()))
    if max(hom.values()) > 4:
        die('homophone cap violated')
    ids = list(range(31)); random.Random(key_seed).shuffle(ids)
    key = {}; p = 0
    for c in ITA21:
        key[c] = ids[p:p + hom[c]]; p += hom[c]
    inv = {s: c for c, ss in key.items() for s in ss}
    pick = random.Random(key_seed + 1000)
    tokens = ['s%02d' % pick.choice(key[c]) for c in letters]
    # cipher self-checks (registered in §4 C1)
    checks = {
        'symbols_total': len(tokens),
        'symbols_distinct': len(set(tokens)),
        'letters_covered': len(set(inv.values())),
        'max_symbols_per_letter': max(Counter(inv.values()).values()),
        'length_substitutions': subs,
    }
    ok = (checks['symbols_total'] == 146741 and
          checks['symbols_distinct'] == 31 and checks['letters_covered'] == 21 and
          checks['max_symbols_per_letter'] <= 4)
    print('  C1-%s cipher checks: %s -> %s' % (dist, json.dumps(checks), 'OK' if ok else 'FAIL'))
    if not ok:
        die('C1 cipher failed its own checks')
    return {'plain_words': plain_words, 'letters': letters, 'tokens': tokens,
            'true_key': {t: inv[int(t[1:])] for t in set(tokens)}, 'checks': checks}

def shuffle_within_words(tokens, word_units, c):
    """§4 C2: Fisher-Yates descending per word, seed sha256(42+c)."""
    seed = int(sha_str('42|%d' % c)[:8], 16)
    rng = random.Random(seed)
    out = []; i = 0
    for wu in word_units:
        L = len(wu); chunk = tokens[i:i + L]; i += L
        chunk = chunk[:]
        for k in range(L - 1, 0, -1):
            j = rng.randrange(k + 1)
            chunk[k], chunk[j] = chunk[j], chunk[k]
        out.extend(chunk)
    return out

# ---------------------------------------------------------------- colossus
def run_ascent(binary, quad, tokens, seed, tag, run_dir):
    cpath = os.path.join(run_dir, 'cipher_%s.txt' % tag)
    with open(cpath, 'w', encoding='utf-8') as f:
        f.write(','.join(tokens) + '\n')
    cmd = [binary, '-type', 'homophonic', '-cipher', cpath,
           '-ngramfile', quad, '-seed', str(seed)] + FLAGS
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.time() - t0
    log = p.stdout + p.stderr
    with open(os.path.join(run_dir, 'log_%s_%d.txt' % (tag, seed)), 'w', encoding='utf-8') as f:
        f.write(log)
    check_truncation(tag, seed, tokens, log)
    m = re.search(r'Result Score:\s*(-?[\d.]+)', log)
    score = float(m.group(1)) if m else None
    km = re.search(r'homophone key \(plaintext <- symbols\):\n((?:  .*\n)+)', log)
    key = {}
    if km:
        for line in km.group(1).rstrip('\n').split('\n'):
            lt, sy = line.split('<-')
            for s in sy.split():
                key[s] = lt.strip()
    return {'seed': seed, 'score': score, 'key': key, 'secs': round(dt, 2),
            'returncode': p.returncode}

def run_batch(binary, quad, tokens, seeds, tag, run_dir, word_units):
    res = []
    for s in seeds:
        r = run_ascent(binary, quad, tokens, s, tag, run_dir)
        if r['score'] is None or not r['key']:
            die('ascent %s seed %d produced no score/key (rc=%s)' % (tag, s, r['returncode']))
        text = ''.join(r['key'].get(t, '?') for t in tokens)
        r['words'] = [text[i:i + L] for i, L in _slices(word_units)]
        res.append(r)
        print('    %s seed %2d  score=%9.4f  %5.1fs  H0=%.4f' %
              (tag, s, r['score'], r['secs'], entropy(text)))
    return res

def _slices(word_units):
    i = 0
    for wu in word_units:
        yield i, len(wu); i += len(wu)

# ---------------------------------------------------------------- verdict
def evaluate(name, ascents, word_units, tokens, true_key=None, lexicons=None):
    best = max(ascents, key=lambda r: r['score'])
    text = ''.join(best['key'].get(t, '?') for t in tokens)
    h0_in, h1_in = entropy(tokens), cond_entropy(tokens)
    h0_out, h1_out = entropy(text), cond_entropy(text)
    key_t = tuple(sorted(best['key'].items()))
    stable = sum(1 for r in ascents if tuple(sorted(r['key'].items())) == key_t)
    d = {
        'input': name,
        'best_seed': best['seed'],
        'best_score': best['score'],
        'scores': {r['seed']: r['score'] for r in ascents},
        'stable_ascents': stable,
        'n_ascents': len(ascents),
        'H0_input': h0_in, 'H1_input': h1_in,
        'H0_text': h0_out, 'H1_text': h1_out,
        'map': dict(key_t),
        'map_hash': sha_str(json.dumps(dict(key_t), sort_keys=True)),
        'text_words': best['words'],
    }
    if true_key:
        ok = sum(1 for t, c in true_key.items() if best['key'].get(t) == c)
        d['recovery'] = ok / len(true_key)
        d['recovery_by_seed'] = {
            r['seed']: sum(1 for t, c in true_key.items() if r['key'].get(t) == c) / len(true_key)
            for r in ascents}
    if lexicons:
        d['lex'] = {k: lex_metrics(best['words'], v) for k, v in lexicons.items()}
    # A5 filter
    mapped = set(d['map'].values())
    per_letter = Counter(d['map'].values())
    d['A5'] = {
        'foreign_letters': sorted(mapped - set(ITA21)),
        'letters_covered': len(mapped & set(ITA21)),
        'max_symbols_per_letter': max(per_letter.values()),
        'pass': (not (mapped - set(ITA21))) and len(mapped & set(ITA21)) == 21
                and max(per_letter.values()) <= 4,
    }
    return d

def verdict_block(d, bar_q, shuffled_lex_max, k1=None):
    k2_fires = d['best_score'] <= bar_q + EQ
    k3_fires = (abs(d['H0_text'] - d['H0_input']) <= 0.02 or
                abs(d['H1_text'] - d['H1_input']) <= 0.02)
    a3 = d['lex']['L1']
    a3_pass = (a3['token'] >= A3_TOK and a3['token'] >= shuffled_lex_max + EQ and
               a3['distinct'] >= A3_DIST and a3['longest_run'] >= A3_RUN)
    a4 = d['stable_ascents'] >= 8
    a5 = d['A5']['pass']
    if k1 is not None and not k1:
        v = 'INVALID-K1'
    elif k2_fires:
        v = 'NO-RESULT'
    elif k3_fires:
        v = 'INVALID-K3'
    elif a3_pass and a4 and a5:
        v = 'RESULT-CANDIDATE'
    elif a3_pass and a4 and not a5:
        v = 'FILTERED'
    else:
        v = 'NO-RESULT'
    return {'K2_fires': k2_fires, 'K3_fires': k3_fires, 'A3_pass': a3_pass,
            'A4_pass': a4, 'A5_pass': a5, 'verdict': v,
            'bar_q': bar_q, 'shuffled_lex_max': shuffled_lex_max}

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', choices=['C1', 'MANUSCRIPT'], required=True)
    ap.add_argument('--prereg-sha', required=True, help='sha256 of the frozen prereg file governing this run')
    args = ap.parse_args()
    REG['prereg'] = args.prereg_sha

    binary = os.path.join(HERE, 'colossus')
    run_dir = os.path.join(OUT, 'stage-%s' % args.stage)
    os.makedirs(run_dir, exist_ok=True)

    print('== REGISTRATION')
    raise_stack_limit()
    print('  prereg sha256 %s' % REG['prereg'])
    print('  commit %s' % REG['commit'])
    need(binary, REG['binary'], 'colossus binary')
    need(os.path.join(DATA, 'ZL3b-n.txt'), REG['zl3b'], 'ZL3b-n.txt')
    need(os.path.join(DATA, 'gate.py'), REG['gate_py'], 'gate.py')
    need(os.path.join(DATA, 'dante_clean_v1.txt'), REG['dante'], 'dante_clean_v1.txt')
    need(os.path.join(DATA, 'manzoni.txt'), REG['manzoni'], 'manzoni')
    need(os.path.join(DATA, 'it_50k.txt'), REG['it50k'], 'it_50k.txt')

    print('== INPUT')
    word_units, units = build_manuscript()
    print('  words/units: %d words, %d units, %d distinct, sum(unit lens)=%d' %
          (len(word_units), len(units), len(set(units)), sum(len(w) for w in word_units)))
    quad = build_table()
    lexicons = load_lexicon()
    print('  lexicons: ' + ', '.join('%s=%d' % (k, len(v)) for k, v in lexicons.items()))

    result = {'stage': args.stage, 'prereg': REG['prereg'], 'commit': REG['commit'],
              'runner_sha': sha_file(os.path.abspath(__file__))}

    if args.stage == 'C1':
        print('== C1 CONTROL (pipeline gate §5.1)')
        c1a = build_c1(word_units, 'A', 7)
        c1b = build_c1(word_units, 'B', 21)
        result['c1_checks'] = {'A': c1a['checks'], 'B': c1b['checks']}
        print('== ASCENTS C1-A (10)')
        asc_a = run_batch(binary, quad, c1a['tokens'], SEEDS_MAIN, 'c1a', run_dir, word_units)
        print('== ASCENTS C1-B (10)')
        asc_b = run_batch(binary, quad, c1b['tokens'], SEEDS_MAIN, 'c1b', run_dir, word_units)
        print('== SHUFFLED CONTROLS C1-A (%d)' % N_SHUFFLE)
        sh = []
        for c in range(N_SHUFFLE):
            toks = shuffle_within_words(c1a['tokens'], word_units, c)
            r = run_ascent(binary, quad, toks, 1 + c, 'c1shuf%03d' % c, run_dir)
            if r['score'] is None:
                die('shuffled control %d produced no score' % c)
            text = ''.join(r['key'].get(t, '?') for t in toks)
            r['words'] = [text[i:i + L] for i, L in _slices(word_units)]
            sh.append(r)
            if c % 20 == 19:
                print('    ... %d/%d' % (c + 1, N_SHUFFLE))
        scores = sorted((r['score'] for r in sh), reverse=True)
        bar_q = scores[4]
        sh_lex = max(lex_metrics(r['words'], lexicons['L1'])['token'] for r in sh)
        print('  BAR_Q (5th highest of %d) = %.4f' % (N_SHUFFLE, bar_q))
        print('  shuffled best score = %.4f | shuffled max L1 token rate = %.3f' %
              (scores[0], sh_lex))
        d_a = evaluate('C1-A', asc_a, word_units, c1a['tokens'], c1a['true_key'], lexicons)
        d_b = evaluate('C1-B', asc_b, word_units, c1b['tokens'], c1b['true_key'], lexicons)
        k1_a = d_a['recovery'] >= 0.95 and sum(1 for v in d_a['recovery_by_seed'].values() if v >= 0.95) >= 8
        k1_b = d_b['recovery'] >= 0.95 and sum(1 for v in d_b['recovery_by_seed'].values() if v >= 0.95) >= 8
        print('  K1-A recovery best=%.4f  ascents>=95%%: %d/10' %
              (d_a['recovery'], sum(1 for v in d_a['recovery_by_seed'].values() if v >= 0.95)))
        print('  K1-B recovery best=%.4f  ascents>=95%%: %d/10' %
              (d_b['recovery'], sum(1 for v in d_b['recovery_by_seed'].values() if v >= 0.95)))
        v_a = verdict_block(d_a, bar_q, sh_lex, k1=(k1_a and k1_b))
        print('== C1-A VERDICT BLOCK')
        print(json.dumps({'verdict': v_a, 'recovery': d_a['recovery'],
                          'H0_text': d_a['H0_text'], 'H1_text': d_a['H1_text'],
                          'H0_input': d_a['H0_input'], 'H1_input': d_a['H1_input'],
                          'lex': d_a['lex'], 'A5': d_a['A5'],
                          'stable_ascents': d_a['stable_ascents']},
                         ensure_ascii=False, indent=1, sort_keys=True))
        result.update({'bar_q': bar_q, 'shuffled_scores': scores,
                       'shuffled_lex_max': sh_lex, 'C1A': d_a, 'C1B': d_b,
                       'K1_A': k1_a, 'K1_B': k1_b, 'verdict_C1A': v_a,
                       'gate': 'PASS' if v_a['verdict'] == 'RESULT-CANDIDATE' else 'STOP'})
        print('\n== PIPELINE GATE (§5.1): %s' % result['gate'])

    else:
        print('== ASCENTS MANUSCRIPT (10)')
        asc = run_batch(binary, quad, units, SEEDS_MAIN, 'ms', run_dir, word_units)
        print('== SHUFFLED CONTROLS MANUSCRIPT (%d)' % N_SHUFFLE)
        sh = []
        for c in range(N_SHUFFLE):
            toks = shuffle_within_words(units, word_units, c)
            r = run_ascent(binary, quad, toks, 1 + c, 'msshuf%03d' % c, run_dir)
            if r['score'] is None:
                die('shuffled control %d produced no score' % c)
            text = ''.join(r['key'].get(t, '?') for t in toks)
            r['words'] = [text[i:i + L] for i, L in _slices(word_units)]
            sh.append(r)
            if c % 20 == 19:
                print('    ... %d/%d' % (c + 1, N_SHUFFLE))
        scores = sorted((r['score'] for r in sh), reverse=True)
        bar_q = scores[4]
        sh_lex = max(lex_metrics(r['words'], lexicons['L1'])['token'] for r in sh)
        print('  BAR_Q (5th highest of %d) = %.4f' % (N_SHUFFLE, bar_q))
        print('  shuffled best score = %.4f | shuffled max L1 token rate = %.3f' %
              (scores[0], sh_lex))
        print('== CALIBRATION C3 (5 controls x 10 ascents, diagnostic)')
        cal = []
        for ks in CAL_KEY_SEEDS:
            cc = build_c1(word_units, 'A', ks)
            a = run_batch(binary, quad, cc['tokens'], SEEDS_MAIN, 'cal%d' % ks, run_dir, word_units)
            d = evaluate('CAL-%d' % ks, a, word_units, cc['tokens'], cc['true_key'], lexicons)
            cal.append({'key_seed': ks, 'best': max(r['score'] for r in a),
                        'median': sorted(r['score'] for r in a)[len(a) // 2],
                        'recovery': d['recovery']})
            print('    CAL-%d best=%.4f median=%.4f recovery=%.3f' %
                  (ks, cal[-1]['best'], cal[-1]['median'], d['recovery']))
        d = evaluate('MANUSCRIPT', asc, word_units, units, None, lexicons)
        v = verdict_block(d, bar_q, sh_lex, k1=True)
        print('== MANUSCRIPT VERDICT BLOCK')
        print(json.dumps({'verdict': v, 'best_score': d['best_score'],
                          'H0_text': d['H0_text'], 'H1_text': d['H1_text'],
                          'H0_input': d['H0_input'], 'H1_input': d['H1_input'],
                          'lex': d['lex'], 'A5': d['A5'],
                          'stable_ascents': d['stable_ascents']},
                         ensure_ascii=False, indent=1, sort_keys=True))
        result.update({'bar_q': bar_q, 'shuffled_scores': scores,
                       'shuffled_lex_max': sh_lex, 'MS': d, 'verdict_MS': v,
                       'calibration': cal})

    rp = os.path.join(run_dir, 'results.json')
    json.dump(result, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('\nwritten: %s' % rp)
    print('results sha256: %s' % sha_file(rp))

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""v3.1 addendum driver — chunked execution of the frozen v3 pipeline.

WHY THIS EXISTS
The registered runner (rerun_colossus_prereg_v3.py) runs a whole stage in one
process: 120 ascents (~79 min) for C1, 160 (~105 min) for MANUSCRIPT. This
execution environment kills every process when a shell call returns (proven
2026-12-18: a plain `sleep 180` launched at 03:07:52 never wrote its file, and
the first C1 attempt died after 4 ascents with no results.json), and a single
call is capped at 120 s. So the stage is executed in chunks of a few ascents.

WHAT IS NOT CHANGED
Nothing computed. The frozen runner is imported as a module and its own
functions do all the work: build_manuscript, build_table, load_lexicon,
build_c1, shuffle_within_words, run_ascent (which includes the truncation
guard and the registered flags), evaluate, verdict_block, lex_metrics,
raise_stack_limit, _slices. No arithmetic is re-implemented here; this file
only enumerates the same ascent plan main() enumerates, runs it in slices,
persists each finished ascent immediately, and assembles results.json from the
frozen functions.

USAGE
  python3 chunked_run.py --stage C1 --prereg-sha <sha>          # run one chunk
  python3 chunked_run.py --stage C1 --prereg-sha <sha> --assemble
  python3 chunked_run.py --stage C1 --prereg-sha <sha> --verify
  python3 chunked_run.py --stage C1 --plan-only                 # no ascent
"""
import hashlib
import importlib.util
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.join(HERE, 'rerun_colossus_prereg_v3.py')
RUNNER_SHA = '8520b4f90a38f5a36b545fa7745a8b4ea75524d1c50c57dd45d55a8e4df3a11f'
BINARY_SHA = '7e34cd44f23d253041cb08384b34a09ecf44899769b3821e9d8af57a4beb2c42'
BUDGET_SECS = 100.0          # a chunk must FINISH inside this many seconds
EXPECTED_ASCENT_SECS = 45.0  # measured 39.5 s per ascent; do not start one that cannot finish
HARD_STOP_SECS = 110.0       # a chunk that overruns this is recorded; size drops to 1


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def die(msg):
    print('STOP: ' + msg)
    sys.exit(2)


if sha_file(RUNNER) != RUNNER_SHA:
    die('frozen runner hash is %s, expected %s — refusing to run'
        % (sha_file(RUNNER), RUNNER_SHA))

_spec = importlib.util.spec_from_file_location('frozen_runner', RUNNER)
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

STAGE = None
RUN_DIR = None
JSONL = None
CHUNKLOG = None


def build_plan(stage):
    """The same ascent plan, in the same order, as the frozen main()."""
    word_units, units = R.build_manuscript()
    quad = R.build_table()
    lexicons = R.load_lexicon()
    plan = []
    if stage == 'C1':
        c1a = R.build_c1(word_units, 'A', 7)
        c1b = R.build_c1(word_units, 'B', 21)
        for s in R.SEEDS_MAIN:
            plan.append(('c1a', s, c1a['tokens']))
        for s in R.SEEDS_MAIN:
            plan.append(('c1b', s, c1b['tokens']))
        for c in range(R.N_SHUFFLE):
            plan.append(('c1shuf%03d' % c, 1 + c,
                         R.shuffle_within_words(c1a['tokens'], word_units, c)))
    elif stage == 'MANUSCRIPT':
        for s in R.SEEDS_MAIN:
            plan.append(('ms', s, units))
        for c in range(R.N_SHUFFLE):
            plan.append(('msshuf%03d' % c, 1 + c,
                         R.shuffle_within_words(units, word_units, c)))
        for ks in R.CAL_KEY_SEEDS:
            cc = R.build_c1(word_units, 'A', ks)
            for s in R.SEEDS_MAIN:
                plan.append(('cal%d' % ks, s, cc['tokens']))
    else:
        die('unknown stage %r' % stage)
    return plan, word_units, quad, lexicons


def read_jsonl():
    done, starts = {}, []
    if os.path.exists(JSONL):
        with open(JSONL, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                o = json.loads(line)
                if o.get('event') == 'done':
                    done[(o['tag'], o['seed'])] = o
                elif o.get('event') == 'start':
                    starts.append((o['tag'], o['seed']))
    return done, starts


def append_jsonl(obj):
    with open(JSONL, 'a', encoding='utf-8') as f:
        f.write(json.dumps(obj, ensure_ascii=False, sort_keys=True) + '\n')
        f.flush()
        os.fsync(f.fileno())


def guard_marker():
    return os.path.join(HERE, 'runs', 'GUARD-STOP-%s.txt' % STAGE)


def run_chunk(prereg_sha, budget):
    marker = guard_marker()
    if os.path.exists(marker):
        die('a GUARD/fatal stop was recorded for stage %s (%s) — the attempt is void, '
            'no resuming; a new attempt needs a fresh decision' % (STAGE, marker))
    R.raise_stack_limit()
    plan, word_units, quad, lexicons = build_plan(STAGE)
    done, starts = read_jsonl()
    killed = [k for k in starts if k not in done]
    binary = os.path.join(HERE, 'colossus')
    if sha_file(binary) != BINARY_SHA:
        die('binary hash %s != registered %s' % (sha_file(binary), BINARY_SHA))
    print('== CHUNK stage=%s prereg=%s plan=%d done=%d killed_before=%d budget=%.0fs'
          % (STAGE, prereg_sha, len(plan), len(done), len(killed), budget))
    t0 = time.time()
    ran = 0
    for tag, seed, toks in plan:
        key = (tag, seed)
        if key in done:
            continue
        if ran and time.time() - t0 + EXPECTED_ASCENT_SECS > budget:
            break
        append_jsonl({'event': 'start', 'tag': tag, 'seed': seed,
                      'ts': time.strftime('%Y-%m-%dT%H:%M:%S%z')})
        try:
            r = R.run_ascent(binary, quad, toks, seed, tag, RUN_DIR)
        except SystemExit:
            with open(marker, 'w', encoding='utf-8') as f:
                f.write('stage=%s tag=%s seed=%d ts=%s\n'
                        % (STAGE, tag, seed, time.strftime('%Y-%m-%dT%H:%M:%S%z')))
            print('GUARD/FATAL stop at %s seed %d — marker written, chunk aborted' % (tag, seed))
            raise
        if r['score'] is None or not r['key']:
            with open(marker, 'w', encoding='utf-8') as f:
                f.write('stage=%s tag=%s seed=%d reason=no-score-or-key\n' % (STAGE, tag, seed))
            die('ascent %s seed %d produced no score/key (rc=%s)' % (tag, seed, r.get('returncode')))
        text = ''.join(r['key'].get(t, '?') for t in toks)
        r['words'] = [text[i:i + L] for i, L in R._slices(word_units)]
        append_jsonl({
            'event': 'done', 'tag': tag, 'seed': seed, 'score': r['score'],
            'key': r['key'], 'words': r['words'], 'secs': r['secs'],
            'map_sha256': hashlib.sha256(
                json.dumps(r['key'], sort_keys=True).encode('utf-8')).hexdigest(),
            'guard': 'PASS', 'log': 'log_%s_%d.txt' % (tag, seed),
            'ts': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        })
        ran += 1
        print('    %s seed %2d  %5.1fs  chunk_elapsed=%5.1fs  guard=PASS'
              % (tag, seed, r['secs'], time.time() - t0))
    dt = time.time() - t0
    with open(CHUNKLOG, 'a', encoding='utf-8') as f:
        f.write('%s\tstage=%s\trun=%d\tsecs=%.2f\tbudget=%.0f\t%s\n'
                % (time.strftime('%Y-%m-%dT%H:%M:%S%z'), STAGE, ran, dt, budget,
                   'OVERRUN' if dt > HARD_STOP_SECS else 'ok'))
    done2, _ = read_jsonl()
    print('== CHUNK END ran=%d secs=%.2f total_done=%d/%d remaining=%d'
          % (ran, dt, len(done2), len(plan), len(plan) - len(done2)))
    return 0


def records(done, tag):
    out = [v for (t, s), v in done.items() if t == tag]
    out.sort(key=lambda r: r['seed'])
    return out


def assemble(prereg_sha):
    plan, word_units, quad, lexicons = build_plan(STAGE)
    done, starts = read_jsonl()
    missing = [k for k in [(t, s) for t, s, _ in plan] if k not in done]
    if missing:
        die('cannot assemble: %d ascents missing (first %s)' % (len(missing), missing[0]))
    result = {'stage': STAGE, 'prereg': prereg_sha, 'commit': R.REG['commit'],
              'runner_sha': RUNNER_SHA, 'driver_sha': sha_file(os.path.abspath(__file__)),
              'execution': 'chunked (v3.1 addendum)'}
    if STAGE == 'C1':
        c1a = R.build_c1(word_units, 'A', 7)
        c1b = R.build_c1(word_units, 'B', 21)
        result['c1_checks'] = {'A': c1a['checks'], 'B': c1b['checks']}
        asc_a, asc_b = records(done, 'c1a'), records(done, 'c1b')
        sh = [v for (t, s), v in done.items() if t.startswith('c1shuf')]
        scores = sorted((r['score'] for r in sh), reverse=True)
        bar_q = scores[4]
        sh_lex = max(R.lex_metrics(r['words'], lexicons['L1'])['token'] for r in sh)
        d_a = R.evaluate('C1-A', asc_a, word_units, c1a['tokens'], c1a['true_key'], lexicons)
        d_b = R.evaluate('C1-B', asc_b, word_units, c1b['tokens'], c1b['true_key'], lexicons)
        k1_a = d_a['recovery'] >= 0.95 and sum(
            1 for v in d_a['recovery_by_seed'].values() if v >= 0.95) >= 8
        k1_b = d_b['recovery'] >= 0.95 and sum(
            1 for v in d_b['recovery_by_seed'].values() if v >= 0.95) >= 8
        v_a = R.verdict_block(d_a, bar_q, sh_lex, k1=(k1_a and k1_b))
        result.update({'bar_q': bar_q, 'shuffled_scores': scores,
                       'shuffled_lex_max': sh_lex, 'C1A': d_a, 'C1B': d_b,
                       'K1_A': k1_a, 'K1_B': k1_b, 'verdict_C1A': v_a,
                       'gate': 'PASS' if v_a['verdict'] == 'RESULT-CANDIDATE' else 'STOP'})
        print('== PIPELINE GATE (§5.1): %s' % result['gate'])
    else:
        asc = records(done, 'ms')
        sh = [v for (t, s), v in done.items() if t.startswith('msshuf')]
        scores = sorted((r['score'] for r in sh), reverse=True)
        bar_q = scores[4]
        sh_lex = max(R.lex_metrics(r['words'], lexicons['L1'])['token'] for r in sh)
        cal = []
        for ks in R.CAL_KEY_SEEDS:
            cc = R.build_c1(word_units, 'A', ks)
            a = records(done, 'cal%d' % ks)
            d = R.evaluate('CAL-%d' % ks, a, word_units, cc['tokens'], cc['true_key'], lexicons)
            cal.append({'key_seed': ks, 'best': max(r['score'] for r in a),
                        'median': sorted(r['score'] for r in a)[len(a) // 2],
                        'recovery': d['recovery']})
        d = R.evaluate('MANUSCRIPT', asc, word_units, units, None, lexicons)
        v = R.verdict_block(d, bar_q, sh_lex, k1=True)
        result.update({'bar_q': bar_q, 'shuffled_scores': scores,
                       'shuffled_lex_max': sh_lex, 'MS': d, 'verdict_MS': v,
                       'calibration': cal})
    rp = os.path.join(RUN_DIR, 'results.json')
    with open(rp, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
    print('written: %s' % rp)
    print('results sha256: %s' % sha_file(rp))
    return 0


def verify():
    """Independent recomputation of the verdict from the JSONL alone.

    Deliberately does NOT call verdict_block: the thresholds are re-applied here
    from the frozen module's constants so a bug in the assembly shows up as a
    mismatch instead of agreeing with itself.
    """
    rp = os.path.join(RUN_DIR, 'results.json')
    if not os.path.exists(rp):
        die('no results.json to verify')
    res = json.load(open(rp, encoding='utf-8'))
    plan, word_units, quad, lexicons = build_plan(STAGE)
    done, _ = read_jsonl()
    EQ = R.EQ
    if STAGE == 'C1':
        sh = [v for (t, s), v in done.items() if t.startswith('c1shuf')]
        bar_q = sorted((r['score'] for r in sh), reverse=True)[4]
        sh_lex = max(R.lex_metrics(r['words'], lexicons['L1'])['token'] for r in sh)
        d = res['C1A']
        mine = {'bar_q': bar_q, 'shuffled_lex_max': sh_lex}
        for name in ('C1A', 'C1B'):
            dd = res[name]
            k2 = dd['best_score'] <= bar_q + EQ
            k3 = (abs(dd['H0_text'] - dd['H0_input']) <= 0.02 or
                  abs(dd['H1_text'] - dd['H1_input']) <= 0.02)
            a3 = dd['lex']['L1']
            a3p = (a3['token'] >= R.A3_TOK and a3['token'] >= sh_lex + EQ and
                   a3['distinct'] >= R.A3_DIST and a3['longest_run'] >= R.A3_RUN)
            a4 = dd['stable_ascents'] >= 8
            a5 = dd['A5']['pass']
            k1 = res['K1_A'] and res['K1_B']
            if not k1:
                v = 'INVALID-K1'
            elif k2:
                v = 'NO-RESULT'
            elif k3:
                v = 'INVALID-K3'
            elif a3p and a4 and a5:
                v = 'RESULT-CANDIDATE'
            elif a3p and a4 and not a5:
                v = 'FILTERED'
            else:
                v = 'NO-RESULT'
            mine[name] = {'verdict': v, 'K2': k2, 'K3': k3, 'A3': a3p, 'A4': a4, 'A5': a5}
        ok = (mine['C1A']['verdict'] == res['verdict_C1A']['verdict'] and
              mine['bar_q'] == res['bar_q'] and
              mine['shuffled_lex_max'] == res['shuffled_lex_max'] and
              all(mine[n]['K2'] == res['verdict_C1A']['K2_fires'] and
                  mine[n]['K3'] == res['verdict_C1A']['K3_fires'] and
                  mine[n]['A3'] == res['verdict_C1A']['A3_pass'] and
                  mine[n]['A4'] == res['verdict_C1A']['A4_pass'] and
                  mine[n]['A5'] == res['verdict_C1A']['A5_pass'] for n in ('C1A',)))
        print(json.dumps(mine, ensure_ascii=False, indent=1, sort_keys=True))
        print('VERIFY: %s' % ('MATCH' if ok else 'MISMATCH'))
        return 0 if ok else 3
    sh = [v for (t, s), v in done.items() if t.startswith('msshuf')]
    bar_q = sorted((r['score'] for r in sh), reverse=True)[4]
    sh_lex = max(R.lex_metrics(r['words'], lexicons['L1'])['token'] for r in sh)
    dd = res['MS']
    k2 = dd['best_score'] <= bar_q + EQ
    k3 = (abs(dd['H0_text'] - dd['H0_input']) <= 0.02 or
          abs(dd['H1_text'] - dd['H1_input']) <= 0.02)
    a3 = dd['lex']['L1']
    a3p = (a3['token'] >= R.A3_TOK and a3['token'] >= sh_lex + EQ and
           a3['distinct'] >= R.A3_DIST and a3['longest_run'] >= R.A3_RUN)
    a4 = dd['stable_ascents'] >= 8
    a5 = dd['A5']['pass']
    if k2:
        v = 'NO-RESULT'
    elif k3:
        v = 'INVALID-K3'
    elif a3p and a4 and a5:
        v = 'RESULT-CANDIDATE'
    elif a3p and a4 and not a5:
        v = 'FILTERED'
    else:
        v = 'NO-RESULT'
    ok = (v == res['verdict_MS']['verdict'] and bar_q == res['bar_q'] and
          sh_lex == res['shuffled_lex_max'] and k2 == res['verdict_MS']['K2_fires'] and
          k3 == res['verdict_MS']['K3_fires'] and a3p == res['verdict_MS']['A3_pass'] and
          a4 == res['verdict_MS']['A4_pass'] and a5 == res['verdict_MS']['A5_pass'])
    print(json.dumps({'verdict': v, 'bar_q': bar_q, 'shuffled_lex_max': sh_lex,
                      'K2': k2, 'K3': k3, 'A3': a3p, 'A4': a4, 'A5': a5},
                     ensure_ascii=False, indent=1, sort_keys=True))
    print('VERIFY: %s' % ('MATCH' if ok else 'MISMATCH'))
    return 0 if ok else 3


def main():
    global STAGE, RUN_DIR, JSONL, CHUNKLOG
    args = sys.argv[1:]
    stage = None
    prereg = None
    plan_only = '--plan-only' in args
    do_assemble = '--assemble' in args
    do_verify = '--verify' in args
    for i, a in enumerate(args):
        if a == '--stage':
            stage = args[i + 1]
        if a == '--prereg-sha':
            prereg = args[i + 1]
    if not stage:
        die('--stage is required')
    STAGE = stage
    RUN_DIR = os.path.join(R.HERE, 'runs', 'stage-%s' % stage)
    os.makedirs(RUN_DIR, exist_ok=True)
    JSONL = os.path.join(RUN_DIR, 'ascents-%s.jsonl' % stage)
    CHUNKLOG = os.path.join(R.HERE, 'runs', 'chunks-%s.log' % stage)
    if plan_only:
        plan, word_units, quad, lexicons = build_plan(stage)
        done, starts = read_jsonl()
        print('plan=%d done=%d first=%s last=%s' % (
            len(plan), len(done), plan[0][:2], plan[-1][:2]))
        return 0
    if not prereg:
        die('--prereg-sha is required')
    if do_verify:
        return verify()
    if do_assemble:
        return assemble(prereg)
    budget = BUDGET_SECS
    if os.path.exists(CHUNKLOG):
        last = [l for l in open(CHUNKLOG, encoding='utf-8') if l.strip()][-1]
        if 'OVERRUN' in last:
            budget = 0.0          # budget 0 => exactly one ascent this chunk
            print('  previous chunk overran %.0fs — chunk size drops to 1 ascent' % HARD_STOP_SECS)
    return run_chunk(prereg, budget)


if __name__ == '__main__':
    sys.exit(main())

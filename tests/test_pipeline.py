"""Tests for exec_code/pipeline.py.

Run: python3 -m unittest discover -s exec_code/tests -v
"""
import json, os, sys, tempfile, unittest
from argparse import Namespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import pipeline as P  # noqa: E402


class SyntheticKnownAnswer(unittest.TestCase):
    def test_bands_and_units(self):
        tmp = tempfile.mkdtemp()
        img = os.path.join(tmp, 'syn.png')
        truth = P.make_synthetic(img)
        res = P.segment_page(img, [0, 0, 300, 210], P.load_params(), 'syn')
        self.assertEqual(len(res['bands']), truth['bands'])
        self.assertEqual(len(res['units']), truth['units'])
        self.assertGreaterEqual(res['symbols'], 1)

    def test_deterministic(self):
        tmp = tempfile.mkdtemp()
        img = os.path.join(tmp, 'syn.png')
        P.make_synthetic(img)
        p = P.load_params()
        a = P.segment_page(img, [0, 0, 300, 210], p, 'syn')
        b = P.segment_page(img, [0, 0, 300, 210], p, 'syn')
        self.assertEqual([(u['x0'], u['x1'], u['symbol']) for u in a['units']],
                         [(u['x0'], u['x1'], u['symbol']) for u in b['units']])


class GateMath(unittest.TestCase):
    def rows(self, pairs):
        return [{'page': 'p', 'line': i, 'manual_count': m, 'auto_count': a,
                 'delta': a - m, 'exact': int(a == m), 'boundary_f1': 0.0}
                for i, (m, a) in enumerate(pairs)]

    def test_perfect(self):
        s = P.gate_summary(self.rows([(10, 10)] * 10), 10, P.load_params())
        self.assertEqual(s['accuracy'], 1.0)
        self.assertEqual(s['verdict'], 'PASS')

    def test_low_accuracy_fails(self):
        s = P.gate_summary(self.rows([(10, 12)] * 9 + [(10, 10)]), 10, P.load_params())
        self.assertAlmostEqual(s['accuracy'], 0.1)
        self.assertEqual(s['verdict'], 'FAIL')

    def test_low_coverage_fails(self):
        s = P.gate_summary(self.rows([(10, 10)] * 3), 10, P.load_params())
        self.assertEqual(s['accuracy'], 1.0)
        self.assertEqual(s['verdict'], 'FAIL')  # 3/10 matched < 0.80 coverage

    def test_empty(self):
        s = P.gate_summary([], 10, P.load_params())
        self.assertEqual(s['accuracy'], 0.0)
        self.assertEqual(s['verdict'], 'FAIL')


class Symbols(unittest.TestCase):
    def feat(self, bits, aspect=1.0, fill=0.5, holes=0):
        return {'bits': bits, 'nbits': 8, 'aspect': aspect, 'fill': fill, 'holes': holes,
                'sym_v': 1.0, 'sym_h': 1.0, 'cy': 0.5, 'cx': 0.5}

    def test_same_shape_one_id(self):
        units = [{'features': self.feat(0b10101010)}, {'features': self.feat(0b10101010)}]
        self.assertEqual(P.assign_symbols(units, P.load_params()), 1)
        self.assertEqual([u['symbol'] for u in units], [1, 1])

    def test_different_shape_new_id(self):
        units = [{'features': self.feat(0b10101010)},
                 {'features': self.feat(0b01010101, aspect=3.0, fill=0.9, holes=2)}]
        self.assertEqual(P.assign_symbols(units, P.load_params()), 2)
        self.assertEqual([u['symbol'] for u in units], [1, 2])


class Refusals(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        P.write_json(os.path.join(self.tmp, 'gate.json'),
                     {'verdict': 'FAIL', 'accuracy': 0.02, 'threshold': 0.8, 'matched_lines': 40})

    def test_compare_refuses_below_gate(self):
        code = P.cmd_compare(Namespace(out=self.tmp))
        self.assertEqual(code, 3)
        ref = json.load(open(os.path.join(self.tmp, 'refusal.json')))
        self.assertEqual(ref['status'], 'refused')

    def test_compare_refuses_without_gate(self):
        code = P.cmd_compare(Namespace(out=tempfile.mkdtemp()))
        self.assertEqual(code, 2)

    def test_blind_refuses_below_gate(self):
        code = P.cmd_blind(Namespace(out=self.tmp))
        self.assertEqual(code, 3)
        ref = json.load(open(os.path.join(self.tmp, 'blind', 'refusal.json')))
        self.assertEqual(ref['status'], 'refused')
        self.assertTrue(any('gate' in r for r in ref['reasons']))


class Fingerprints(unittest.TestCase):
    def test_every_output_file_is_listed(self):
        out = os.path.join(os.path.dirname(HERE), 'out')
        fp_path = os.path.join(out, 'fingerprints.json')
        if not os.path.exists(fp_path):
            self.skipTest('no run yet')
        fp = json.load(open(fp_path))
        listed = set(fp['outputs'])
        for sub in ('bands', 'units', 'symbols'):
            d = os.path.join(out, sub)
            if not os.path.isdir(d):
                continue
            for name in os.listdir(d):
                self.assertIn(sub + '/' + name, listed)
        for name in ('gate.json', 'run.json'):
            self.assertIn(name, listed)


if __name__ == '__main__':
    unittest.main()

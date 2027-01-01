from itertools import product
import unittest

from reads import Source
from switch import prepare, verify
from witness import Probe, Rejected


def paths(bits):
    return tuple(tuple(Probe(Source("e" * 64, f"q{j}.py"), not bits[j])
                       for j in range(i, i + 4)) for i in range(0, len(bits), 4))


def clean(delta, names):
    return dict.fromkeys(names, False)


class SwitchTest(unittest.TestCase):
    def test_all_inputs_and_hints(self):
        for n in (1, 2):
            for bits in product((False, True), repeat=4 * n):
                panel = paths(bits)
                truth = tuple((a and b) or (c and d) for a, b, c, d in
                              zip(bits[::4], bits[1::4], bits[2::4], bits[3::4]))
                advice = prepare(panel, clean)
                self.assertEqual(advice.sources, n)
                self.assertEqual(len(advice.batches), n)
                expected = bits[0] if n == 1 else (not bits[6] if bits[0] else bits[4])
                self.assertEqual(advice.hint, str(int(expected)))
                for hint in ("0", "1"):
                    seen = set()

                    def inspect(delta, names):
                        self.assertTrue(seen.isdisjoint(names))
                        seen.update(names)
                        self.assertLessEqual(len(seen), 3 * n)
                        return clean(delta, names)

                    try:
                        result = verify(panel, hint, inspect)
                    except Rejected:
                        self.assertNotEqual(hint, advice.hint)
                        continue
                    self.assertEqual(result.passed, truth)
                    self.assertLessEqual(len(result.batches), 3)
                    self.assertEqual(sum(map(len, result.batches)), len(seen))

    def test_last_position_required(self):
        for last in (False, True):
            p = paths((False,) * 4 + (True, False, True, last))
            self.assertEqual(prepare(p, clean).hint, "1")
            checked = verify(p, "1", clean)
            self.assertIn((1, 3), checked.batches[-1])
            self.assertEqual(checked.passed, (False, last))

    def test_odd_aliases(self):
        source = Source("1" * 64, "shared.py")
        p = ((Probe(source), Probe(source, True)) * 2,
             (Probe(source),) * 4,
             (Probe(source, True),) * 4)
        advice = prepare(p, clean)
        self.assertEqual(advice.sources, 1)
        self.assertEqual(advice.hint, "00")
        checked = verify(p, advice.hint, clean)
        self.assertEqual(checked.sources, 1)
        self.assertEqual(checked.passed, (False, True, False))

    def test_inputs(self):
        p = paths((False,) * 8)
        for hint in ("", "00", 1, "a"):
            with self.assertRaises(Rejected):
                verify(p, hint, None)
        for invalid in ((), p * 2049, ((),)):
            with self.assertRaises(ValueError):
                prepare(invalid, None)
        with self.assertRaises(ValueError):
            prepare(p, lambda d, n: dict.fromkeys(n, 0))
        with self.assertRaises(ValueError):
            verify(p, "1", lambda d, n: {})

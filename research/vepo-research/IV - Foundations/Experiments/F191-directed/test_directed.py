from random import Random
import unittest

from directed import _decode, _encode, _layout, prepare, verify
from reads import Source
from witness import Probe, Rejected


LABELS = [1, 1] + [j for j in range(2, 16) for _ in range(3)]


def syndrome(active):
    value = 0
    for i in active:
        value ^= LABELS[i]
    return value


def panel(bits):
    return tuple(tuple(Probe(Source("b" * 64, f"p{4*i+j}.py"), not value)
                       for j, value in enumerate(row)) for i, row in enumerate(bits))


class DirectedTest(unittest.TestCase):
    def test_rank_intervals_and_basis(self):
        size = 0
        for skip in range(16):
            free, solutions = _layout(skip)
            forbidden = {i for i, x in enumerate(LABELS) if x == skip}
            pivots = set(range(44)) - set(free) - forbidden
            self.assertEqual(len(pivots), 4)
            self.assertEqual(len(free), 40 - len(forbidden))
            self.assertEqual(set(solutions), set(range(16)))
            for v, indices in solutions.items():
                self.assertTrue(set(indices) <= pivots)
                self.assertEqual(syndrome(indices), v)
            prefix = "0" if not skip else ("1000" if skip == 1 else f"1{skip:04b}")
            width = 42 - len(prefix)
            self.assertEqual(int(prefix, 2) << width, size)
            size += 1 << width
            for x in [0, (1 << width) - 1] + [1 << j for j in range(width)]:
                hint = prefix + format(x, f"0{width}b")
                active, flag = _decode(hint)
                self.assertEqual(syndrome(active), skip)
                self.assertFalse(active & forbidden)
                self.assertEqual(_encode(active, skip, flag), hint)
        self.assertEqual(size, 1 << 42)

    def test_all_corrections(self):
        def read(delta, names):
            return dict.fromkeys(names, False)

        for j in range(44):
            for bit in (False, True):
                paths = panel([(False, i == j, bit, True) for i in range(44)])
                advice = prepare(paths, read)
                self.assertEqual(advice.batches[1], ((j, 2),))
                self.assertEqual(advice.sources, 45)
                self.assertEqual(_decode(advice.hint), (set(), int(bit)))
                self.assertEqual(verify(paths, advice.hint, read).passed, (bit,) * 44)

    def test_arbitrary_hints(self):
        rng = Random(191)
        for _ in range(100):
            bits = [tuple(bool(rng.getrandbits(1)) for _ in range(4)) for _ in range(44)]
            truth = tuple((a and b) or (c and d) for a, b, c, d in bits)
            paths = panel(bits)
            seen = set()

            def read(delta, names):
                self.assertTrue(seen.isdisjoint(names))
                seen.update(names)
                return dict.fromkeys(names, False)

            advice = prepare(paths, read)
            self.assertLessEqual(len(seen), 45)
            for hint in (advice.hint, format(rng.getrandbits(42), "042b")):
                seen.clear()
                try:
                    result = verify(paths, hint, read)
                except Rejected:
                    self.assertNotEqual(hint, advice.hint)
                else:
                    self.assertEqual(result.passed, truth)
                    self.assertEqual(len(seen), result.sources)
                self.assertLessEqual(len(seen), 132)

    def test_rejection(self):
        rows = panel([(False, True, True, False)] * 44)
        for hint in ("0" * 41, "0" * 43, "x" * 42, None):
            with self.assertRaises(Rejected):
                verify(rows, hint, None)
        with self.assertRaises(Rejected):
            verify(rows, "0" * 42, lambda d, names: dict.fromkeys(names, False))
        with self.assertRaises(ValueError):
            prepare(rows[:-1], None)
        with self.assertRaises(ValueError):
            prepare(rows, lambda d, names: {})

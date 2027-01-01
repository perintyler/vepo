from itertools import product
import unittest

from reads import Source
from witness import Probe, Rejected, length, prepare, verify


def panel(x, a):
    def step(i, j, bit):
        return Probe(Source("a"*64, f"check_{i}_{j}.py"), bool(bit))

    return tuple(tuple(step(i, j, bit) for j, bit in enumerate(
        (s, u ^ s, u ^ s ^ 1, 0, 1))) for i, (s, u) in enumerate(zip(x, a)))


def clean(delta, names):
    return dict.fromkeys(names, False)


class Witness(unittest.TestCase):
    def test_last_position(self):
        x = [int(i in (0, 4, 13)) for i in range(14)]
        a = [int(i in (11, 12)) for i in range(14)]
        paths = panel(x, a)
        hint = prepare(paths, clean).hint
        self.assertEqual(hint, "00000000011")
        reply = verify(paths, hint, clean)
        self.assertEqual(reply.states, tuple(zip(x, a, a)))
        self.assertEqual(tuple(map(len, reply.batches)), (27, 16))
        for i in (11, 12):
            wrong = a.copy()
            wrong[i] ^= 1
            with self.assertRaises(Rejected):
                verify(panel(x, wrong), hint, clean)
        with self.assertRaises(Rejected):
            verify(paths, hint[:-1] + "0", clean)

    def test_zero_syndrome(self):
        for x, expected in (("0", ""), ("0101", "101"), ("11001", "100")):
            paths = panel(tuple(map(int, x)), [1]*len(x))
            worker = prepare(paths, clean)
            self.assertEqual(worker.hint, expected)
            result = verify(paths, worker.hint, clean)
            self.assertEqual(worker.states, result.states)
            self.assertIn((4 if len(x) == 5 else 0, 3), result.batches[1])
            self.assertIn((4 if len(x) == 5 else 0, 4), result.batches[1])

    def test_exhaustive_centers(self):
        for x in product(range(2), repeat=4):
            for a in product(range(2), repeat=5):
                paths = panel(x + (1,), a)
                worker = prepare(paths, clean)
                success = []
                for v in range(8):
                    hint = format(v, "03b")
                    try:
                        reply = verify(paths, hint, clean)
                    except Rejected:
                        continue
                    self.assertEqual(reply.states, tuple(zip(x + (1,), a, a)))
                    self.assertEqual(tuple(map(len, reply.batches)), (9, 7))
                    success.append(hint)
                self.assertEqual(success, [worker.hint])

    def test_named_cache(self):
        p = Probe(Source("a"*64, "s.py"))
        q = Probe(Source("b"*64, "s.py"))
        paths = ((p, p, q, q, p),)
        calls = []

        def inspect(delta, names):
            calls.append((delta, names))
            return {"s.py": delta == "a"*64}

        result = verify(paths, "", inspect)
        self.assertEqual(result.states, ((1, 0, 0),))
        self.assertEqual(calls, [(c*64, ("s.py",)) for c in "ab"])

    def test_invalid(self):
        for t in (True, 0, 4097):
            with self.assertRaises(ValueError):
                length(t)
        paths = panel((0, 1), (1, 0))
        for hint in ("", "00", 0, "2", "١"):
            with self.assertRaises(Rejected):
                verify(paths, hint, self.fail)
        for row in ((Probe(Source("main", "x.py")),)*5,
                    (Probe(Source("a"*64, "../x.py")),)*5, paths[0][:-1]):
            with self.assertRaises(ValueError):
                prepare((row,), self.fail)
        for bad in ({}, {"x.py": False}, {"check_0_0.py": 0}):
            with self.assertRaises(ValueError):
                verify(paths[:1], "", lambda d, p: bad)

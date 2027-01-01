from dataclasses import replace
import unittest

from change_point import Wave, Trace, capacity, locate, audit


def ids(n):
    return tuple(f"{i:064x}" for i in range(n + 1))


def probe(values):
    def different(request):
        return tuple(values[int(i, 16)] != values[int(j, 16)] for i, j in request)
    return different


class ChangePointTests(unittest.TestCase):
    def test_positions_and_truncations(self):
        # At most 16 transitions per two-wave case and 5 comparisons per trace.
        self.assertLessEqual(2 * (64*136*48 + 20000), 1500000)
        for b in range(1, 5):
            for e in range(2, 2*b+1):
                for length in (1, 3, 5, 7):
                    w = Wave(b, e, length), Wave(1, 2, 1)
                    cap = capacity(w)
                    self.assertLessEqual(cap, 16)
                    with self.assertRaises(ValueError):
                        locate(ids(cap+1), w, lambda pairs: self.fail("probed"))
                    for n in range(1, cap+1):
                        history = ids(n)
                        for i in range(n):
                            values = (False,)*(i+1) + (True,)*(n-i)
                            result = locate(history, w, probe(values))
                            self.assertEqual(result.index, i)
                            self.assertEqual(audit(history, w, result), history[i:i+2])

    def test_overlap_only_and_skips(self):
        w = Wave(4, 6, 3), Wave(1, 2, 1)
        self.assertEqual(capacity(w), 11)
        trace = locate(ids(3), w, probe("0001"))
        self.assertEqual(trace.batches, (((0, 3, True), (2, 3, True)), ()))
        self.assertEqual(locate(ids(2), w, probe("011")).batches[0], ())
        self.assertEqual(locate(ids(1), (), None), Trace(ids(1), 0, ()))
        big = 10**40
        huge = Wave(big, big, big), Wave(1, 2, 1)
        self.assertEqual(locate(ids(3), huge, probe("0011")).index, 1)

    def test_false_promise(self):
        w = Wave(3, 6, 6), Wave(1, 2, 1)
        # The endpoints sampled by round one alone cannot see this extra excursion.
        history = ids(12)
        actual = "0100000000001"
        trace = locate(history, w, probe(actual))
        self.assertEqual(trace, locate(history, w, probe("0000000000001")))
        self.assertEqual(audit(history, w, trace), history[-2:])

    def test_validation(self):
        for bad in ((Wave(0, 2, 3),), (Wave(2, 1, 3),), (Wave(2, 2, True),), []):
            with self.assertRaises(ValueError):
                capacity(bad)
        w = (Wave(2, 4, 2),)
        for history in (ids(0), ids(0)*2, ("a", "b"), list(ids(2))):
            with self.assertRaises(ValueError):
                locate(history, w, None)
        for answer in ((), (0, 1), [True, True], (False, False, True)):
            with self.assertRaises(ValueError):
                locate(ids(4), w, lambda pairs: answer)
        with self.assertRaises(ValueError):
            locate(ids(3), w, lambda pairs: (False, False))

    def test_independent_audit(self):
        h = ids(4)
        w = (Wave(2, 4, 2),)
        a = Trace(h, 1, (((0, 2, True), (1, 3, True)),))
        self.assertEqual(audit(h, w, a), h[1:3])
        for forged in (replace(a, index=2), replace(a, history=h[::-1]),
                       replace(a, batches=(((1, 3, True),),)),
                       replace(a, batches=(((0, 1, True), (0, 1, False)),)),
                       replace(a, batches=(((0, 3, True),),))):
            with self.assertRaises(ValueError):
                audit(h, w, forged)
        for limit in (Wave(2, 3, 2), Wave(1, 4, 2)):
            with self.assertRaises(ValueError):
                audit(h, (limit,), a)

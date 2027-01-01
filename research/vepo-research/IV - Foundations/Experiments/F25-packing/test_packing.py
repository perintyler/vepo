import unittest

from packing import acquire, pack


class Packing(unittest.TestCase):
    def test_nonexchange(self):
        self.assertIsNotNone(pack([6, 5, 5, 5, 4], 5))
        self.assertIsNone(pack([5]*5, 5))
        self.assertIsNone(pack([6]*5+[5]*6, 6))
        self.assertEqual(pack([1], 0), ((0,),))
        with self.assertRaises(ValueError):
            pack([0], 2)

    def test_payload(self):
        for sizes in [(2,), (3, 2), (2, 2, 2)]:
            pool = set(range(sum(sizes)))
            possible = [set()]
            i = 0
            for k in sizes:
                group = set(range(i, i+k))
                possible.extend(group-{j} for j in group)
                i += k
            for lost in possible:
                trace = []

                def probe(paths):
                    trace.append(paths)
                    return None if lost & paths else {j: j % 2 for j in paths}

                bad, labels = acquire(sizes, 4, probe)
                self.assertEqual(lost, bad)
                self.assertEqual(labels, {j: j % 2 for j in pool-lost})
                self.assertLessEqual(len(trace), 4)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            acquire([2], 1, lambda paths: self.fail("no probe expected"))
        with self.assertRaises(ValueError):
            acquire([2], 2, lambda paths: {})
        with self.assertRaises(ValueError):
            acquire([1], 2, lambda paths: None)

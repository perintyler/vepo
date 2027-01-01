from unittest import TestCase, main

from outages import Unsupported, acquire, design


def trials(paths, failures):
    plan = design(paths, failures)
    scenarios = {frozenset(x) for x in failures} | {frozenset()}
    worst = 0
    for lost in scenarios:
        tape = []

        def fetch(keys):
            tape.append(keys)
            if lost.intersection(keys):
                return None
            return {k: (k, 0) for k in keys}

        result = acquire(plan, fetch)
        expected = lost, {k: (k, 0) for k in paths if k not in lost}
        if result != expected:
            raise AssertionError((plan, lost, tape, result))
        worst = max(worst, len(tape))
    return worst


class TestOutages(TestCase):
    def test_tree(self):
        for h in range(1, 8):
            n = 1 << h
            family = [range(i, i + size) for j in range(h+1) for size in [1 << j]
                      for i in range(0, n, size)]
            self.assertLessEqual(trials(range(n), family), h+2)

    def test_sparse(self):
        paths = ("a", "b", "c", "d", "e", "f")
        groups = ["abc", "a", "a", "d", "", "abcde"]
        self.assertLessEqual(trials(paths, groups), 4)
        self.assertEqual(trials(paths, []), 1)

    def test_reject(self):
        with self.assertRaises(Unsupported):
            design(range(3), [(0, 1), (1, 2)])
        with self.assertRaises(Unsupported):
            design(range(3), [(4,)])
        with self.assertRaises(Unsupported):
            acquire(design(range(3), [[1]]), lambda q: {})
        with self.assertRaises(Unsupported):
            acquire(design(range(3), [[1]]), lambda q: None)


if __name__ == "__main__":
    main()

import itertools
import random
import unittest

from menus import Menu, menu


def oracle(gains, clauses, credit, anchor):
    n = len(gains)
    scores = {}
    for x in range(1 << n):
        if all(any((x >> (abs(i) - 1) & 1) == (i > 0) for i in c) for c in clauses):
            scores[x] = sum(g for j, g in enumerate(gains) if x >> j & 1)
    candidates = []
    for states in itertools.product((0, 1, 2), repeat=n):
        low = sum(1 << j for j, s in enumerate(states) if s == 1)
        free = sum(1 << j for j, s in enumerate(states) if s == 2)
        high = low | free
        if anchor is not None and (low & ~anchor or anchor & ~high):
            continue
        worst = float("inf")
        enabled = free
        while low | enabled in scores:
            worst = min(worst, scores[low | enabled])
            if not enabled:
                reward = worst + credit * free.bit_count()
                candidates.append((reward, free.bit_count(), -high, -low, worst))
                break
            enabled = (enabled - 1) & free
    if candidates:
        reward, _, h, l, worst = max(candidates)
        return Menu(-l, -h, worst, reward)


class MenuTests(unittest.TestCase):
    def test_exhaustive(self):
        rng = random.Random(710)
        for n in range(2, 8):
            for _ in range(18):
                clauses = []
                for _ in range(rng.randrange(2 * n)):
                    c = rng.sample(range(1, n + 1), rng.randint(2, min(3, n)))
                    for j in range(rng.randrange(1, len(c))):
                        c[j] *= -1
                    clauses.append(c)
                gains = [rng.randint(-4, 5) for _ in range(n)]
                credit = rng.randrange(6)
                anchor = rng.choice([None, rng.getrandbits(n)])
                self.assertEqual(menu(gains, clauses, credit, anchor=anchor),
                                 oracle(gains, clauses, credit, anchor))

    def test_anchor_cost(self):
        rules = [(-1, 2), (-1, 3)]
        self.assertEqual(menu([3, 0, 0], rules, 2), Menu(0, 6, 0, 4))
        self.assertEqual(menu([3, 0, 0], rules, 2, anchor=7), Menu(7, 7, 3, 3))
        self.assertIsNone(menu([3, 0, 0], rules, 2, anchor=1))

    def test_fixed(self):
        rules = [(-1, 2)]
        self.assertIsNone(menu([1, 1], rules, 8, on=1, off=2))
        self.assertIsNone(menu([1, 1], rules, 8, anchor=3, off=1))
        self.assertEqual(menu([1, 1], rules, 8, off=1), Menu(0, 2, 0, 8))
        self.assertEqual(menu([1, 1], rules, 8, on=1), Menu(3, 3, 2, 2))
        with self.assertRaises(ValueError):
            menu([1, 1], rules, 1, on=1, off=1)

    def test_snapshot_aliases(self):
        from line_edits import Family, compile_family
        from menus import count_snapshots

        # The first insertion and last deletion cancel on repeated lines.
        a = [b"a\n"]
        f = Family([("p", -1, []), ("p", 1, a), ("p", 0, a),
                    ("p", -2, a), ("p", 2, [])], [None, None], [1, -1], (), 0)
        m = menu(f.gains, [], 2)
        self.assertEqual(count_snapshots(f, m), 3)
        f = compile_family({"p": b"hello\nend"}, {"p": b"hello\nnew", "q": b"x"})
        m = menu(f.gains, f.clauses, 10)
        self.assertEqual(count_snapshots(f, m), 4)
        with self.assertRaises(OverflowError):
            count_snapshots(f, m, limit=1)

    def test_union_of_long_prefixes(self):
        from line_edits import compile_family
        from menus import count_snapshots

        prefix = b"same\n" * 1500
        f = compile_family({"p": prefix + b"end"}, {"p": prefix + b"other"},
                           whole_files=True)
        self.assertEqual(count_snapshots(f, menu(f.gains, [], 1)), 2)

    def test_bounds(self):
        m = menu([-1, 7, 1], [(-1, 2), (-2, 1)], 20)
        self.assertEqual(m, Menu(3, 7, 6, 26))
        self.assertEqual(m.select(4), 7)
        with self.assertRaises(ValueError):
            m.select(1)
        for bad in [[(-1, 1)], [(-1, 4)], [(1, 2)], [(False, 1)]]:
            with self.assertRaises(ValueError):
                menu([1, 2], bad, 1)


if __name__ == "__main__":
    unittest.main()

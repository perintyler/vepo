import unittest
from fractions import Fraction

from chain_inspection import Menu, inspect, price, propose


class ChainInspectionTests(unittest.TestCase):
    def test_all_tickets_and_tapes(self):
        for n in range(1, 5):
            menu = propose(n, tickets=8)
            bound = price(menu)
            for tape in range(1 << (2*n)):
                total = 0
                a = tape % (1 << n)
                b = tape >> n
                edges = {(i, j) for i in range(n) for j in range(i+1)
                         if (a >> i) & (b >> j) & 1}
                for ticket in range(8):
                    seen = set()

                    def probe(batch):
                        self.assertTrue(batch)
                        self.assertTrue(seen.isdisjoint(batch))
                        seen.update(batch)
                        return tuple(bool((a if side == "A" else b) >> i & 1)
                                     for side, i in batch)

                    out = inspect(n, menu, ticket, probe, budget=bound.hard_limit)
                    self.assertEqual(out.reads, len(seen))
                    self.assertLessEqual(out.batches, 3)
                    self.assertLessEqual(out.reads, bound.hard_limit)
                    total += out.reads
                    for side, mask, changed in (("A", out.unchanged_a, a),
                                                ("B", out.unchanged_b, b)):
                        self.assertEqual(mask, sum(1 << i for s, i in seen
                                                  if s == side and not changed >> i & 1))
                    if edges:
                        self.assertIn(out.witness, edges)
                        self.assertTrue(set(zip("AB", out.witness)) <= seen)
                    else:
                        self.assertIsNone(out.witness)
                        for i in range(n):
                            for j in range(i+1):
                                self.assertTrue((out.unchanged_a >> i |
                                                 out.unchanged_b >> j) & 1)
                self.assertLessEqual(Fraction(total, 8), bound.expected_upper)

    def test_exact_large_certificate(self):
        costs = price(propose(12000, tickets=8192))
        self.assertLess(costs.expected_upper, Fraction(8*12000, 7))
        self.assertGreater(costs.hard_limit, costs.expected_upper)

    def test_equal_index_closure(self):
        menu = Menu(6, ((1, 3), (2, 3)))
        trace = []

        def probe(batch):
            trace.append(batch)
            return tuple(i == 0 for side, i in batch)

        out = inspect(6, menu, 0, probe, budget=8)
        self.assertEqual(out.witness, (0, 0))
        self.assertEqual(trace[1], tuple(("A", i) for i in range(5)))

    def test_reject_before_dispatch(self):
        m = Menu(6, ((1, 3), (2, 3)))
        for menu in (Menu(5, ((1, 2),)), Menu(6, ((1, 4),)), Menu(6, ()),
                     Menu(6, ((1, 1), (2, 3))), Menu(6, ((True, 1),))):
            with self.assertRaises(ValueError):
                inspect(6, menu, 0, self.fail, budget=12)
        for ticket, budget in ((2, 12), (True, 12), (0, 7)):
            with self.assertRaises(ValueError):
                inspect(6, m, ticket, self.fail, budget=budget)
        with self.assertRaises(ValueError):
            propose(6, tickets=3)

    def test_incomplete_batch(self):
        menu = Menu(1, ((0, 0),))
        for reply in ((False,), (1, 0), None, [False, True]):
            with self.assertRaises(ValueError):
                inspect(1, menu, 0, lambda batch: reply, budget=2)

"""Check global menu coverage, lower certificates and exact transient overlays."""

from itertools import combinations
from random import Random
from unittest import TestCase

from atomic_groups import Groups
from order_blocks import Work
from overlay_menu import Overlay, bill, candidates, dominates, prepare
from products import bits


class MenuTests(TestCase):
    def test_duplicate_and_cycle(self):
        main = "crates/vepo-cli/src/main.rs"
        extra = "crates/support/src/extra.rs"
        old = {main: (b"fn a(){leaf()} fn b(){leaf()} fn leaf(){a()} "
                      b"fn main(){a(); b()}"),
               extra: b"fn leaf(){ghost()} fn ghost(){}"}
        target = {main: old[main], extra: b"fn ghost(){}"}
        service = Overlay(old, old, target)
        answer = service.answer(["a", "b"])
        self.assertEqual(answer["reached"], 3)
        self.assertEqual(answer["overlay"], [extra])
        self.assertEqual(answer["overlay_bytes"], len(target[extra]))
        self.assertEqual(service.answer([])["overlay"], [])
        with self.assertRaises(ArithmeticError):
            service.verify(1, {main: 0, extra: 0})
        for names in (["missing"], ["a", "a"]):
            with self.assertRaises(ValueError):
                service.answer(names)

    def test_empty(self):
        service = Overlay({}, {}, {})
        self.assertEqual(service.summary()["minimum_bounds"], [1, 1])
        self.assertEqual(service.answer([])["overlay_bytes"], 0)
        with self.assertRaises(ValueError):
            service.check_base(1)

    def test_disjoint_preferences(self):
        g = Groups(["a", "b"], [(-2, 1)])
        terms = [(0, 1, 4, 1), (2, 0, 2, 2)]
        bases, deleted, witnesses = prepare(g, terms, 2, Work())
        self.assertEqual(bases, [0, 3])
        self.assertFalse(deleted)
        self.assertEqual(witnesses, {0: 1, 3: 2})
        self.assertEqual(min(bill(terms, 3, x) for x in bases), 2)

    def test_immune_savings(self):
        g = Groups(["a", "b"], [(-2, 1)])
        terms = [(0, 1, 4, 1), (1, 0, 5, 2)]
        self.assertEqual(prepare(g, terms, 1, Work())[:2], ([3], [(0, 3)]))
        terms[1] = (1, 2, 5, 2)
        self.assertFalse(dominates(3, 0, terms, Work()))
        self.assertLess(bill(terms, 3, 0), bill(terms, 3, 3))

    def test_incomplete_certificate(self):
        g = Groups(list("abc"), [])
        terms = [(1 << (2*i), 2 << (2*i), 1, 1 << i) for i in range(3)]
        bases, _, witnesses = prepare(g, terms, 6, Work())
        self.assertEqual(len(bases), 8)
        self.assertFalse(witnesses)
        for x in bases:
            m = sum((1 if x >> i & 1 else 2) << (2*i) for i in range(3))
            self.assertEqual([y for y in bases if bill(terms, m, y) == 0], [x])

    def test_bounded(self):
        g = Groups(list(range(12)), [])
        with self.assertRaises(OverflowError):
            candidates(g, [(1, 2, 1, b) for b in g.pred], Work())

    def test_small(self):
        rng = Random(218)
        for _ in range(80):
            n, k = rng.randrange(1, 8), rng.randrange(1, 8)
            g = Groups(list(range(k)), [(-j, i) for i, j in combinations(range(1, k+1), 2)
                                        if not rng.randrange(4)])
            terms = [(rng.getrandbits(n), rng.getrandbits(n), rng.randrange(6), b)
                     for b in g.pred]
            bases, deleted, witnesses = prepare(g, terms, n, Work())
            legal = [x for x in range(1 << k) if not any(g.pred[b] & ~x for b in bits(x))]
            self.assertTrue(set(bases) <= set(legal))
            for m in range(1 << n):
                costs = {x: bill(terms, m, x) for x in legal}
                self.assertEqual(min(map(costs.get, bases)), min(costs.values()))
                for y, x in deleted:
                    self.assertLessEqual(costs[x], costs[y])
            winning = [{y for y in legal if bill(terms, m, y) == bill(terms, m, x)}
                       for x, m in witnesses.items()]
            for a, b in combinations(winning, 2):
                self.assertFalse(a & b)

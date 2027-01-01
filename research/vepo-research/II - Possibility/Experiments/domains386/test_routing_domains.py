import unittest
from types import SimpleNamespace

from routing_domains import Domains, Work, discover, isolated, signatures


class TestDomains(unittest.TestCase):
    def setUp(self):
        ids = set(range(1, 5))
        self.edge = frozenset({1, 2, 3})
        self.router = SimpleNamespace(
            labels={i: {i} for i in ids}, rep={i: i for i in ids}, expand=set,
            clauses=[(-1, 2, 4), (-2, 3, 4), (-3, 1, 4)], basis=[self.edge])

    def test_isolation(self):
        r = self.router
        self.assertEqual(isolated(r, set(), self.edge, Work()), self.edge)
        with self.assertRaises(ValueError):
            isolated(r, {4}, set(r.labels), Work())
        with self.assertRaises(ValueError):
            isolated(r, set(), {1, 2, 4}, Work())
        r.labels[3] = {1}
        with self.assertRaises(ValueError):
            isolated(r, set(), self.edge, Work())

    def test_missing_support(self):
        r = self.router
        discover(r.labels, r.clauses, Work(), width=2, forbidden=r.basis, augment=True)
        for forbidden in ([], [{1, 2, 3, 4}], [set()], [{9}]):
            with self.assertRaises(ValueError):
                discover(r.labels, r.clauses, Work(), width=2, forbidden=forbidden, augment=True)

    def test_containment(self):
        unsafe = Domains.obstruction
        self.assertEqual(unsafe(self.router, {1, 2, 3, 4}), 0)
        self.assertIsNone(unsafe(self.router, {1, 2, 4}))
        with self.assertRaises(ValueError):
            unsafe(self.router, {0})

    def test_duality(self):
        edges = [frozenset([1, 2, 3]), frozenset([1, 4, 5]), frozenset([2, 3, 4, 5])]
        sets = signatures(edges, Work())
        self.assertEqual(len(sets), 8)
        self.assertEqual(set(signatures(sets, Work())), set(edges))
        self.assertEqual(signatures([], Work()), [frozenset()])
        for m in range(32):
            allowed = {i + 1 for i in range(5) if m >> i & 1}
            self.assertEqual(not any(e <= allowed for e in edges),
                             any(s.isdisjoint(allowed) for s in sets))


if __name__ == "__main__":
    unittest.main()

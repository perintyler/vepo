"""Sequential audits and replay of already known equality results."""

from random import Random
import unittest

from probe import audit_once


class AuditTests(unittest.TestCase):
    def test_exact(self):
        rng = Random(0)
        self.assertTrue(audit_once(0, 0, lambda _: True, rng.randrange).exact)
        self.assertFalse(audit_once(5, 1, lambda _: False, rng.randrange).accept)
        q = audit_once(4, 1, None, None, known={0: False, 1: False})
        self.assertEqual((q.accept, q.probes, q.exact), (False, 0, True))

    def test_shuffle(self):
        known = {0: True, 3: False, 6: True, 15: True}
        seen = set()

        def same(m):
            self.assertNotIn(m, known)
            self.assertNotIn(m, seen)
            seen.add(m)
            return True

        q = audit_once(4, 1, same, Random(4).randrange, known=known, odds=10**9)
        self.assertTrue(q.accept and q.exact)
        self.assertEqual(len(seen), q.probes)

    def test_cap(self):
        q = audit_once(12, 255, lambda _: True, Random(0).randrange, limit=2)
        self.assertIsNone(q.accept)
        self.assertEqual(q.probes, 2)
        r = audit_once(12, 255, lambda _: True, Random(1).randrange)
        self.assertTrue(r.accept)
        self.assertFalse(r.exact)

    def test_contradiction(self):
        with self.assertRaises(ValueError):
            audit_once(4, 1, None, None, known={i: i > 1 for i in range(16)})
        with self.assertRaises(ValueError):
            audit_once(4, 2, None, None)
        with self.assertRaises(ValueError):
            audit_once(3, 0, lambda _: 1, Random(4).randrange)

    def test_huge_cube(self):
        q = audit_once(256, 0, lambda _: True, Random(8).randrange)
        self.assertTrue(q.accept)
        self.assertEqual(q.probes, 17)

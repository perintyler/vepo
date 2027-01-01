from itertools import product
from random import Random
import unittest

from triad_plan import TriadPlan


class TriadTests(unittest.TestCase):
    def check_state(self, bits):
        counts = tuple(sum(bits[i:i+3]) for i in range(0, len(bits), 3))
        plan = TriadPlan(counts)
        first = tuple(bits[x] ^ bits[y] for x, y in plan.pairs)
        ids = plan.sites(first)
        second = tuple(bits[x] for x in ids)
        self.assertEqual(plan.decode(first, second), bits)
        mixed = [c in (1, 2) for c in counts]
        triples = sum(sum(mixed[i:i+3]) == 3 for i in range(0, len(counts), 3))
        self.assertEqual(len(first), 3 * triples)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(first)+len(second), 2*sum(mixed)-triples)
        return counts, first, second

    def test_every_transcript(self):
        valid = {self.check_state(bits) for bits in product((0, 1), repeat=9)}
        self.assertEqual(len(valid), 512)
        for counts in product(range(4), repeat=3):
            plan = TriadPlan(counts)
            for first in product((0, 1), repeat=len(plan.pairs)):
                for second in product((0, 1), repeat=len(plan.sites(first))):
                    if (counts, first, second) not in valid:
                        with self.assertRaises(ValueError):
                            plan.decode(first, second)

    def test_multiple_blocks_and_tails(self):
        rng = Random(462)
        for groups in range(64):
            self.check_state(tuple(rng.randrange(2) for _ in range(3*groups)))

    def test_prefixes(self):
        plan = TriadPlan((1, 1, 1))
        for first in ((1, 0, 1), (1, 1, 1)):
            self.assertEqual(plan.sites(first), (0, 1))
            with self.assertRaises(ValueError):
                plan.decode(first, (1, 1))
        with self.assertRaises(ValueError):
            plan.decode((1, 1, 1), (0, 0))

    def test_stale_but_consistent(self):
        plan = TriadPlan((1, 1, 1))
        old = (1, 0, 0, 0, 1, 0, 0, 1, 0)
        new = (0, 1, 0, 1, 0, 0, 1, 0, 0)
        first = tuple(old[a] ^ old[b] for a, b in plan.pairs)
        self.assertEqual(first, (1, 1, 1))
        replies = tuple(new[i] for i in plan.sites(first))
        self.assertEqual(plan.decode(first, replies), new)
        self.assertNotEqual(new, old)

    def test_input_validation(self):
        for bad in ([1], (4,), (True,), (-1,), (1.0,)):
            with self.assertRaises(ValueError):
                TriadPlan(bad)
        plan = TriadPlan((1,))
        for bad in ([0, 0], (0,), (False, 0), (0, -1), (1, 1)):
            with self.assertRaises(ValueError):
                plan.decode((), bad)
        for bad in ((1,), [], (False, 1, 0)):
            with self.assertRaises(ValueError):
                TriadPlan((2, 1, 1)).sites(bad)

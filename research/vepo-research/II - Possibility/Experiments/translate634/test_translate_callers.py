"""Small exhaustive and adversarial checks for maximal caller translation."""

from collections import Counter
from itertools import combinations
from random import Random
from types import SimpleNamespace
import unittest

from attached_rules import TRUE
from caller_decoder import Decoder, Tests
from caller_frontier import Frontier
from caller_projection import Projection
from caller_support import advice, differences, schedule
from nearest_policy import synthesize
from order_blocks import Work
from policy_graph import relation
from translate_callers import Translator


def maximal(order, edges):
    legal = {m for m in range(1 << len(order)) if all(e & ~m for e in edges)}
    return {m for m in legal if all(m | b not in legal for b in order if not m & b)}


def policy(order, weights, before, after):
    source = Frontier(order, before, Work())
    target = Frontier(order, after, Work())
    result = synthesize(source, target, weights, Work())
    graph, hist = relation(source, target, weights, result, Work())
    return Decoder(source, target, graph), hist, graph


class TranslationTests(unittest.TestCase):
    def test_outside_antichain(self):
        decoder, _, _ = policy([1, 2], {1: 1, 2: 1}, [3], [3])
        for value in (0, 3, 4, -1, True):
            with self.assertRaises(ValueError):
                decoder.translate(value)
        for index in (-1, 2, True):
            with self.assertRaises(ValueError):
                decoder.source.select(index)
        self.assertEqual([decoder.source.select(i) for i in range(2)], [2, 1])

    def test_archive_and_twins(self):
        labels = {0: (1, TRUE), 1: (1, TRUE), 2: (2, TRUE)}
        p = Projection({1, 2, 3}, [(-1, 3), (-3, -2)], labels)
        self.assertEqual(p.group[0], p.group[1])
        self.assertTrue(p.witness({0, 1}, Work())[3])
        self.assertFalse(p.witness({2}, Work())[3])
        for invalid in ({0}, {0, 1, 2}):
            with self.assertRaises(ValueError):
                p.witness(invalid, Work())

    def test_conflicting_advice(self):
        links = {1: {2}, 2: {1}, 4: {8}, 8: {4}}
        self.assertEqual(advice(links, Work()).bit_count(), 2)
        with self.assertRaises(ValueError):
            tuple(schedule(links, 1, Work()))

    def test_depth(self):
        # Three essential extra bits, but one address bit selects one of two data bits.
        keys = (1, 2, 4, 8)
        one = sum(1 << i for i in range(16) if i & (8 if i & 2 else 4))
        depth, _ = Tests().compile(keys, 65535 ^ one, one, Work())
        self.assertEqual(depth, 2)

    def test_joint_translation(self):
        p = SimpleNamespace(a=SimpleNamespace(source={1, 2, 3}, gates={}),
                            chunks=[("", i, i+1, TRUE) for i in range(3)], mapping="fixture")
        old = SimpleNamespace(problem=p, older={0, 1}, newer={2}, clauses=[(-1, -2, -3)])
        new = SimpleNamespace(problem=p, older={0, 1}, newer={2},
                              clauses=old.clauses + [(-1, -2)])
        index = Translator(old, new)
        self.assertEqual(index.histogram, {0: 2, 2: 1})
        for i in range(index.source.total):
            a, b, j = index.select(i)
            self.assertEqual(len(a), 2)
            self.assertIn(b, [{0, 2}, {1, 2}])
            self.assertIn(j, range(2))
            index.before.witness(a, Work())
            index.after.witness(b, Work())

    def test_exhaustive(self):
        rng = Random(634)
        for _ in range(60):
            n = rng.randrange(2, 7)
            order = [1 << i for i in range(n)]
            rng.shuffle(order)
            weights = {t: rng.randrange(1, 5) for t in order}

            def edges():
                return {sum(rng.sample(order, rng.randint(2, n))) for _ in range(rng.randrange(9))}

            first = edges()
            second = first | edges()
            decoder, hist, graph = policy(order, weights, first, second)
            inputs = maximal(order, first)
            targets = maximal(order, second)
            self.assertEqual(decoder.source.total, len(inputs))
            self.assertEqual(decoder.target.total, len(targets))
            counts = Counter()
            values = {}
            for x in inputs:
                def objective(y):
                    return (sum(weights[t] for t in order if (x ^ y) & t),
                            tuple(not (x ^ y) & t for t in order))

                y = min(targets, key=objective)
                self.assertEqual(decoder.source.select(decoder.source.rank(x)), x)
                self.assertEqual(decoder.translate(x), y)
                counts[objective(y)[0]] += 1
                values[x] = y
            self.assertEqual(counts, hist)
            learned = differences(graph, order, Work())
            for i in order:
                diffs = {x ^ z for x, z in combinations(inputs, 2)
                         if not (x ^ z) & i and (values[x] ^ values[z]) & i}
                self.assertEqual(learned[i], {s for s in diffs
                                              if not any(t != s and not t & ~s for t in diffs)})


if __name__ == "__main__":
    unittest.main()

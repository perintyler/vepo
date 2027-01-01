"""Differential tests and limits for the dictionary verifier."""

from collections import Counter
from itertools import product
from random import Random
import unittest
from unittest.mock import patch

from dictionaries import source_graph
from dictionary_proof import certify, independent, possible_reads
from guarded_reach import Diagram, clamp, digit, labels, union


def direct(graph, masks, root, value):
    seen = {root}
    todo = [root]
    while todo:
        for v, t in graph[todo.pop()]:
            if v not in seen and (not t or bool(value & digit(abs(t))) == (t > 0)):
                seen.add(v)
                todo.append(v)
    return union(masks[u] for u in seen)


def evaluate(d, node, value):
    while node > 1:
        i, lo, hi = d.nodes[node]
        node = hi if digit(i) & value else lo
    return node


class DictionaryTests(unittest.TestCase):
    def test_reinsert_empty(self):
        def fixture(files, stats):
            self.assertEqual(files, {"old": [b"before"], "new": [b"after"]})
            return {b"main": 1}, {1: {"old": [((b"before",), 1)], "new": [((b"after",), 0)]}}

        with patch("dictionaries.observe", fixture):
            ids, graph, masks = source_graph({"old": b"before"}, {"new": b"after"}, Counter())
        self.assertEqual((ids, graph, masks), ({b"main": 0}, [[(0, -2)]], [3]))

    def test_differential_reach(self):
        rng = Random(10001)
        for n in range(2, 7):
            for _ in range(16):
                masks = [rng.randrange(1 << n) for _ in range(5)]
                graph = []
                for m in masks:
                    signs = [0] + [s*i for s in (-1, 1) for i in labels(m)]
                    graph.append([(rng.randrange(5), rng.choice(signs))
                                  for _ in range(rng.randrange(5))])
                d = Diagram(n)
                primary, reached = d.reveals(0, graph, masks)
                delta = d.exceptions(graph, masks, primary, reached)
                possible = dict(possible_reads(d, graph, masks, (1, 2), (1 << n)-1))
                traces = set()
                for x in range(1 << n):
                    actual = [direct(graph, masks, u, x) for u in range(5)]
                    a = actual[0]
                    traces.add((a, a & x))
                    self.assertEqual(a, sum(evaluate(d, v, x) << i for i, v in enumerate(primary)))
                    for b, mask in enumerate(actual):
                        diff = sum(j for j, v in delta[b].items() if evaluate(d, v, x))
                        self.assertEqual(mask & ~a, diff)
                        for i in labels(mask):
                            self.assertTrue(possible[digit(i)][b] >> (x & 3) & 1)
                self.assertEqual(d.moment(primary), len(traces))

    def test_repeated_guard_and_cycle(self):
        d = Diagram(2)
        # Shared guard prevents any secondary exception between the first roots.
        g = [[(2, 1)], [(2, 1)], [(0, 0)]]
        m = [1, 1, 2]
        terms, reached = d.reveals(0, g, m)
        self.assertEqual(d.moment(terms), 3)
        self.assertEqual(d.exceptions(g, m, terms, reached)[1], {})
        for y in [0, 1]:
            f, _ = d.reveals(0, clamp(d, g, 1, y), m)
            self.assertEqual(d.moment(f, fixed_count=1), 1+y)

    def test_completion_or_reject(self):
        args = ({b"main": 0, b"other": 1}, [[], []], [1, 2])
        self.assertEqual(certify(Diagram(2), *args, {2: 1}, False, Counter()), (2, 0))
        with self.assertRaises(AssertionError):
            certify(Diagram(2), *args, {2: 0}, False, Counter())

    def test_pointwise_rank_is_insufficient(self):
        # Primary adaptively reads one payload digit, leaving two unknown.
        # Even though the missing rows always have rank two, the same desired
        # triple is missed on every branch.
        wanted = [0, 0, 1]
        for x, y in product(range(2), repeat=2):
            values = [x, y, x ^ y]
            absent = next(i for i in range(3) if wanted[i] != values[i])
            read = (absent+1) % 3
            self.assertTrue(independent({1: 1, 2: 2, 4: 3}, 7 ^ (1 << read), 3, Counter()))
            for t in (0, 1):
                values[read] = t
                self.assertNotEqual(wanted, values)

    def test_six_against_four(self):
        # Primary reads two bits after a shared base bit. Secondary reads
        # two other bits and a third only when its first bit is one.
        for shared in [False, True]:
            traces, covered = set(), set()
            for s, a, b, c in product(range(2), repeat=4):
                traces.add((s if shared else 0, c, a, b if c else 0))
                if c == s ^ a ^ b:
                    covered.add((s if shared else 0, c, a, b if c else 0))
            self.assertEqual(len(traces - covered), 4 if shared else 0)

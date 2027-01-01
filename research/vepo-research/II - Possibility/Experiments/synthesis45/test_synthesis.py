"""Small exhaustive checks for exact and interrupted source synthesis."""

import random
import unittest

from alignment import Budget, best, project
from line_edits import _lines, compile_family
from synthesis import _solve, synthesize


def scalar(word, target):
    row = list(range(len(target) + 1))
    for a in word:
        nxt = [row[0] + 1]
        for i, b in enumerate(target):
            nxt.append(min(nxt[-1] + 1, row[i + 1] + 1, row[i] + 2 * (a != b)))
        row = nxt
    return row[-1]


def legal(mask, clauses):
    return all(any(bool(mask >> (abs(v) - 1) & 1) == (v > 0) for v in c)
               for c in clauses)


class SynthesisTests(unittest.TestCase):
    def test_empty_and_target_only(self):
        result = synthesize({}, {}, {"a": b"\nend"})
        self.assertTrue(result.exact)
        self.assertEqual(result.upper, 2)
        self.assertEqual(result.mask, 0)

    def test_empty_word_and_final_newline(self):
        a = {"a": b"x\nx\ny", "drop": b"a"}
        b = {"a": b"y\n", "add": b"b"}
        t = {"a": b"y\n", "drop": b"a"}
        result = synthesize(a, b, t)
        self.assertEqual((result.lower, result.upper), (0, 0))
        self.assertEqual(compile_family(a, b).materialize(result.mask), t)

    def test_actual_rule(self):
        b = {"a": b"foo();\n", "b": b"fn foo() {}\n"}
        result = synthesize({}, b, {"a": b"foo();\n"})
        self.assertEqual((result.unrestricted, result.lower, result.upper), (0, 1, 1))

    def test_limits(self):
        with self.assertRaises(ValueError):
            synthesize({}, {}, {}, max_nodes=-1)
        with self.assertRaises(OverflowError):
            synthesize({}, {}, {"a": b"\n" * 15001})
        with self.assertRaises(OverflowError):
            Budget().charge(15000, 100000, 10000, 100000)
        r = synthesize({}, {"a": b"x"}, {"a": b"x"}, max_nodes=0)
        self.assertEqual((r.nodes, r.lower, r.upper), (0, 0, 1))

    def test_repeated_records_and_join_at_zero(self):
        sites = [(1, [[0], []]), (2, [[], [1]]), (0, [[0] * 80])]
        for target in ([], [0] * 80, [1] + [0] * 80):
            costs = {}
            budget = Budget()
            value = project(sites, target, 3, costs, budget)
            score, k = best(sites, target, 0, 0, budget)
            self.assertEqual(value, score)
            seq = [t for b, w in sites for t in w[bool(k & b)]]
            self.assertEqual(scalar(seq, target), score)

    def test_small_mixed_rules(self):
        rng = random.Random(4501)

        def word(size):
            return [rng.randrange(2) for _ in range(rng.randrange(size + 1))]

        cuts = masks = cells = 0
        branched = partial = False
        for case in range(160):
            n = 2 + case % 6
            paths = {p: [] for p in range(1 + case % 2)}
            targets = {p: word(7) for p in paths}
            for i in range(n):
                paths[i % len(paths)].append((1 << i, [word(3), word(3)]))
            rules = []
            for _ in range(rng.randrange(1, 2 * n + 1)):
                a, b, *tail = rng.sample(range(1, n + 1), min(n, rng.choice([2, 3])))
                rules.append(tuple(sorted([-a, b] + [x * rng.choice([-1, 1]) for x in tail])))
            values = {}
            for k in range(1 << n):
                masks += 1
                if legal(k, rules):
                    values[k] = 0
                    for p, sites in paths.items():
                        seq = [t for b, w in sites for t in w[bool(k & b)]]
                        cells += len(seq) * len(targets[p])
                        values[k] += scalar(seq, targets[p])
            optimum = min(values.values())
            for limit in (1, 2, 256):
                r = _solve(n, rules, paths, targets, limit, Budget())
                cuts += r.nodes
                self.assertLessEqual(r.lower, optimum)
                self.assertEqual(r.upper, values[r.mask])
                if limit == 256:
                    self.assertTrue(r.exact)
                branched |= r.nodes > 1
                partial |= r.nodes == 2 and not r.exact
        self.assertTrue(branched and partial)
        self.assertLess(max(cuts, masks), 15000)
        self.assertLess(cells, 3000000)

    def test_compiler_against_enumeration(self):
        rng = random.Random(4502)
        pool = [b"", b"f();\n", b"fn f() {}\n", b"y", b"\n", b"f();\nx"]
        for _ in range(50):
            a, b, t = [{str(i): rng.choice(pool) for i in range(4)} for _ in range(3)]
            family = compile_family(a, b)
            self.assertLessEqual(len(family.gains), 6)
            values = {}
            for k in range(1 << len(family.gains)):
                if legal(k, family.clauses):
                    out = family.materialize(k)
                    values[k] = sum(scalar(_lines(out.get(p, b"")), _lines(t[p])) for p in t)
            r = synthesize(a, b, t, max_nodes=128)
            self.assertTrue(r.exact)
            self.assertEqual(min(values.values()), values[r.mask])
            self.assertEqual(r.upper, values[r.mask])


if __name__ == "__main__":
    unittest.main()

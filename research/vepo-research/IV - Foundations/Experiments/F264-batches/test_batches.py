import unittest
from itertools import permutations, product

from batches import discover, plan
from passing import Panel
from reordering import Schedule


def oracle(a, word, calls):
    expected = {frozenset(word[:i]) for i in range(len(word) + 1)}

    def check(orders):
        calls.append(len(orders))
        return tuple((frozenset(w[:w.index("|")]) ^ set(a)) in expected for w in orders)
    return check


class BatchTests(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(plan(1, 0, budget=0), ())
        self.assertEqual(plan(1, 1, audit=True)[0].work, 1)
        self.assertEqual(plan(8, 1)[0].work, 11440)
        with self.assertRaises(ValueError):
            plan(8, 1, audit=True)
        for args in [(True, 1), (0, 1), (9, 1), (1, -1), (2, False)]:
            with self.assertRaises(ValueError):
                plan(*args)
        for kwargs in [dict(width=True), dict(audit=1), dict(budget=15001),
                       dict(width=5), dict(budget=9)]:
            with self.assertRaises(ValueError):
                plan(3, 2, **kwargs)
        self.assertEqual([b.work for b in plan(3, 2, width=6, budget=10)], [6, 4])

    def test_preflight(self):
        def never(_):
            self.fail("callback before validation")
        for a, b, gate in [(("x",), ("x",), "|"), (("x",), ("y",), "x"),
                           (("x",), (), "|"), (["x"], ("y",), "|")]:
            with self.assertRaises(ValueError):
                discover(a, b, gate, never, 1)
        with self.assertRaises(ValueError):
            discover(tuple("abc"), tuple("def"), "|", never, 1, width=14)

    def test_bad_answers(self):
        for replies in [(), (1,) * 4, [True] * 4, (False,) * 4,
                        (True,) * 4, (True, True, False, False)]:
            with self.assertRaises(ValueError):
                discover(("a", "b"), ("c", "d"), "|", lambda _: replies, 1)

    def test_incompatible_hits(self):
        a, b = tuple("abc"), tuple("def")

        def incompatible(orders):
            return tuple((set(w[:w.index("|")]) ^ set(a)) in
                         (set("a"), set("bcd"), set("abcde")) for w in orders)

        with self.assertRaisesRegex(ValueError, "nested"):
            discover(a, b, "|", incompatible, 1)

    def test_audit_catches_lock(self):
        a, b = ("a", "b"), ("c", "d")
        regular = oracle(a, "acbd", [])

        def locked(orders):
            return tuple(ok and (("b" in w[:w.index("|")]) != ("c" in w[:w.index("|")]))
                         for w, ok in zip(orders, regular(orders)))

        result = discover(a, b, "|", locked, 1)
        self.assertFalse(result.audited)
        possible = Panel(a + b, ("|",), result.passed).strongest()
        self.assertFalse(possible.plan(*result.passed[:2]).connected)
        with self.assertRaisesRegex(ValueError, "no passing"):
            discover(a, b, "|", locked, 1, audit=True)

    def test_hidden_orders(self):
        for n in (1, 2, 3):
            a, b = tuple("abc"[:n]), tuple("def"[:n])
            for u, v in product(permutations(a), permutations(b)):
                word = sum(zip(u, v), ())
                rules = tuple(((x, y), ("|",)) if i % 2 == 0 else (("|",), (x, y))
                              for i, (x, y) in enumerate(zip(word, word[1:])))
                actual = Schedule(a + b + ("|",), ("|",), rules)
                for audit, rounds in product((False, True), range(1, n + 1)):
                    calls = []
                    result = discover(a, b, "|", oracle(a, word, calls), rounds, audit=audit)
                    self.assertEqual(result.word, word)
                    self.assertEqual(result.audited, audit)
                    self.assertEqual(calls, [layer.work for layer in result.batches])
                    self.assertLessEqual(len(calls), rounds)
                    self.assertTrue(actual.verify(*result.passed[:2], result.route))
                    if audit:
                        self.assertEqual(len(result.passed), 2 * n + 1)

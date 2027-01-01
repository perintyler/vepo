import unittest
from itertools import permutations, product

from line_order import END, START, Hunk
from line_plan import compile_history

A, B, X = (0, 1), (0, 2), (0, 3)


def direct(word, jobs):
    """Independent ordered list interpreter, single-hunk packets."""
    names = [START, *(t for t, _ in word), END]
    data = dict(word)
    for j, (h,) in jobs:
        if h.span[0] not in names:
            return None
        k = names.index(h.span[0])
        if tuple(names[k:k+len(h.span)]) != h.span:
            return None
        fresh = {(j, i): line for i, line in enumerate(h.payload)}
        data.update(fresh)
        names[k+h.lo:k+h.hi] = fresh.keys()
    return tuple((t, data[t]) for t in names[1:-1])


class PlanTests(unittest.TestCase):
    def test_dormant_guard(self):
        plan = compile_history([(1, [Hunk((A, B), 1, 1, (b'x',))]),
                                (2, [Hunk((A, (1, 0), B), 1, 2)])])
        self.assertEqual(list(plan.splices()), [])
        self.assertEqual(plan.required, {(A, B)})
        self.assertIsNone(plan.apply(((A, b'a'), (X, b'x'), (B, b'b'))))
        word = ((A, b'a'), (B, b'b'))
        self.assertEqual(plan.apply(word), word)
        self.assertIsNone(compile_history([(2, [Hunk((A, (1, 0), B), 1, 2)])]))

    def test_original_labels_survive(self):
        plan = compile_history([(7, [Hunk((A, B), 1, 1, (b'1', b'2'))]),
                                (4, [Hunk(((7, 0), (7, 1), B), 1, 2, (b'3',))])])
        self.assertEqual(list(plan.splices()), [((A, B), (((7, 0), b'1'), ((4, 0), b'3')))])
        self.assertEqual(plan.apply(((A, b'a'), (B, b'b'))),
                         ((A, b'a'), ((7, 0), b'1'), ((4, 0), b'3'), (B, b'b')))

    def test_impossible_word(self):
        for links in [[(A, B), (B, A)], [(START, END), (A, B)],
                      [(A, B), (X, B)], [(A, X), (A, B)], [(B, START)]]:
            self.assertIsNone(compile_history([(1, [Hunk(edge, 1, 1) for edge in links])]))

    def test_simultaneous(self):
        hunks = [Hunk((START, A, B), 1, 2, (b'n',)), Hunk((A, B, END), 1, 2)]
        self.assertIsNone(compile_history([(4, hunks)]))
        separate = [Hunk((START, A, X), 1, 2, (b'n',)), Hunk((X, B, END), 1, 2)]
        pair = compile_history([(4, separate)])
        self.assertEqual(pair.apply(((A, b'a'), (X, b'p'), (B, b'b'))),
                         (((4, 0), b'n'), (X, b'p')))
        self.assertEqual(len(list(pair.splices())), 2)
        plan = compile_history([(4, hunks[:1]), (5, [Hunk(((4, 0), B, END), 1, 2)])])
        self.assertEqual(plan.apply(((A, b'a'), (B, b'b'))), (((4, 0), b'n'),))
        self.assertEqual(list(plan.splices()), [((START, A, B, END), (((4, 0), b'n'),))])

    def test_all_applicable_orders_agree(self):
        words = [tuple((t, b'x') for t in row) for n in range(4)
                 for row in permutations((A, B, X), n)]
        options = [Hunk((A, B), 1, 1, (b'v',)), Hunk((START, A), 1, 1, (b'z',)),
                   Hunk((A, B), 1, 1), Hunk((START, A, B), 1, 2),
                   Hunk((B, END), 1, 1), Hunk((A, (1, 0), B), 1, 2)]
        for triple in product(options, repeat=3):
            results = set()
            for order in permutations(enumerate(triple, 1)):
                jobs = [(j, [h]) for j, h in order]
                plan = compile_history(jobs)
                if plan is not None:
                    results.add(plan)
                for word in words:
                    self.assertEqual(direct(word, jobs), plan.apply(word) if plan else None)
            self.assertLessEqual(len(results), 1)


if __name__ == '__main__':
    unittest.main()

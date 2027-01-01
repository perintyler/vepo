import unittest

from stairs import backward, certify, combine, lower


def fork(n, sync):
    parents, masks = [], {}

    def step(row):
        j = len(parents)
        parents.append(tuple(row))
        for i, m in row.items():
            masks[i, j] = m
        return j

    root = -1
    for _ in range(n):
        a = b = root
        for _ in range(n):
            a = step({a: 1})
            b = step({b: 2})
        root = step({a: 2, b: 1})
        if sync:
            root = step({root: 3})
    return parents, masks, dict.fromkeys(masks, 1)


class Budget(unittest.TestCase):
    def test_stages(self):
        for n in range(2, 9):
            graph = fork(n, True)
            work = n*(n+2)
            self.assertEqual(lower(*graph, 3, jobs=False)[0], ((work, 3*n-2),))
            self.assertEqual(lower(*graph, 3)[0], ((work, n*(n+1)),))

    def test_no_sync(self):
        for n in range(2, 10, 2):
            graph = fork(n, False)
            work = n*(n+1)
            for instance in (graph, backward(*graph)):
                self.assertEqual(lower(*instance, 3)[0], ((work, 2*n-1),))

    def test_budget(self):
        a = ((1, 5), (7, 1))
        b = ((2, 4), (9, 0))
        self.assertEqual(combine(a, b, max), ((2, 5), (7, 4), (9, 1)))
        self.assertEqual(combine(a, b, min), ((1, 5), (2, 4), (7, 1), (9, 0)))

    def test_missing(self):
        graph = [(-1,)], {(-1, 0): 1}, {(-1, 0): 3}
        self.assertEqual(certify(*graph, 1, [(0,)])[0], ())
        self.assertEqual(certify(*graph, 3, [])[0], ((3, 3),))
        with self.assertRaises(ValueError):
            certify(*graph, 3, [(0,)])

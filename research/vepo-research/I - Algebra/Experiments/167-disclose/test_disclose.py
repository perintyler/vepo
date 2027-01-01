from unittest import TestCase
from disclose import decode, probes, separate, summarize


class Context(TestCase):
    def test_directed(self):
        a = {(i, (i+1) % 3): 1 for i in range(3)}
        b = {(v, u): n for (u, v), n in a.items()}
        for q in (1, 2, 3, 4):
            x, y = summarize(3, q, a), summarize(3, q, b)
            self.assertEqual(separate(x, y) is None, q < 3)
            self.assertEqual(decode(3, q, [x.cost(h) for h in probes(3, q)]), x)

    def test_undirected(self):
        a = {(0, 1): 1, (1, 0): 1}
        b = {(0, 0): 2}
        for q in (1, 2, 3):
            x, y = summarize(2, q, a), summarize(2, q, b)
            self.assertEqual(x == y, q == 1)
            self.assertEqual(x+y, summarize(2, q, a | b))

from unittest import TestCase

from fanout import Counts, Deadlines, hub, replicated


class Fanout(TestCase):
    def test_prices(self):
        d, a = replicated(5, 7)
        z = Deadlines(d, a, range(len(d)))
        self.assertEqual(z.counts(), Counts(55, 7, 13, 20))
        self.assertEqual(len(z.changes(range(len(d)))), 55)

    def test_none(self):
        self.assertEqual(Deadlines([1, 2], [0, 1], [0, 1]).counts(), (0, 0, 0, 0))

    def test_counter(self):
        d, a = hub(100, 100)
        z = Deadlines(d, a, range(len(d)))
        self.assertEqual(z.counts().directed, 10400)
        self.assertEqual(z.counts().forced, 400)
        self.assertGreater(10400**2, len(d)*400**2)

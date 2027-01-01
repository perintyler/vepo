import unittest

from passing import Panel, design, parity
from reordering import Route, Schedule


class PanelTests(unittest.TestCase):
    def test_design(self):
        for m in (2, 5, 16):
            for h in (1, 2, 3, 6):
                free = tuple(str(i) for i in range(m))
                chain = tuple("abcdef"[:h])
                rows = design(free, chain)
                self.assertIsNone(Panel(free, chain, rows).obstruction())
                self.assertLessEqual(len(rows), min(h+1, (m-1).bit_length()+1))

    def test_opposite(self):
        free, chain = tuple("ab"), ("t",)
        rows = (tuple("atb"), tuple("bta"))
        panel = Panel(free, chain, rows)
        obstruction = panel.obstruction()
        self.assertFalse(obstruction.route.connected)
        model = panel.strongest()
        result = model.plan(*rows)
        self.assertFalse(result.connected)
        self.assertTrue(model.verify(*rows, result))

    def test_boundary(self):
        for word in ("tab", "abt", "atuvb", "tuvab", "abtuv"):
            chain = tuple(x for x in word if x not in "ab")
            rows = (tuple(word),)
            bad = Panel(tuple("ab"), chain, rows).obstruction()
            self.assertIsNotNone(bad)
            model = Schedule(tuple(word), chain, bad.forbidden)
            self.assertTrue(model.verify(rows[0], rows[0], Route(True, ())))
            self.assertTrue(model.verify(bad.start, bad.target, bad.route))
            self.assertFalse(bad.route.connected)

    def test_unused_internal_gap(self):
        free, chain = tuple("ab"), tuple("tuv")
        rows = tuple(map(tuple, ("tabuv", "tbauv", "tuvab", "tuvba")))
        self.assertIsNotNone(Panel(free, chain, rows).obstruction())

    def test_given_endpoints_can_still_connect(self):
        rows = (tuple("tab"), tuple("tba"))
        panel = Panel(tuple("ab"), ("t",), rows)
        self.assertIsNone(panel.obstruction())
        self.assertEqual(panel.strongest().plan(*rows), Route(True, (1,)))
        larger = Panel(tuple("ab"), tuple("tu"), (tuple("tuab"), tuple("tuba")))
        self.assertIsNotNone(larger.obstruction())
        self.assertTrue(larger.strongest().plan(*larger.passed).connected)

    def test_parity(self):
        free, chain = tuple("abcd"), tuple("tu")
        rows = tuple(parity(free, chain, mask) for mask in (0, 1, 2))
        self.assertIsNone(Panel(free, chain, rows).obstruction())
        self.assertIsNotNone(Panel(free, chain, rows[:-1]).obstruction())

    def test_limits(self):
        for free, chain, passed in (
            (("a",), ("t",), (tuple("at"),)),
            (tuple("ab"), (), (tuple("ab"),)),
            (tuple("ab"), ("t",), ()),
            (tuple("ab"), tuple("tu"), (tuple("abut"),)),
            (tuple("ab"), ("t",), (tuple("aat"),)),
        ):
            with self.assertRaises(ValueError):
                Panel(free, chain, passed)
        for mask in (True, -1, 4):
            with self.assertRaises(ValueError):
                parity(tuple("abc"), ("t",), mask)
        free = tuple(str(i) for i in range(20))
        with self.assertRaisesRegex(ValueError, "limit"):
            Panel(free, tuple("tu"), (free + tuple("tu"),)).strongest()

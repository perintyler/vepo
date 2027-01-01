"""Constructed challenges plus an integrity check against the historical log."""
import unittest

import nextcheck as nc


class Checks(unittest.TestCase):
    initial = {"A": "AttributeError", "AB": "pass"}

    def test_green_B_does_not_exonerate_A(self):
        green = dict(self.initial, B="pass")
        self.assertEqual(len(nc.actions(green, nc.attribution)), 2)
        self.assertEqual(nc.actions(dict(green, base="pass"), nc.attribution),
                         ["flag A as a regression"])
        self.assertEqual(nc.actions(dict(green, base="AttributeError"), nc.attribution),
                         ["track the failure as pre-existing"])

    def test_unavailable_control(self):
        pick, worst, _ = nc.choose(self.initial, nc.attribution, ["B"])
        self.assertIsNone(pick)
        self.assertEqual(worst, {"B": 2})

    def test_no_guaranteed_repair_comparison(self):
        self.assertIsNone(nc.choose(self.initial, nc.repair, ["base", "B"])[0])
        self.assertEqual(nc.choose(dict(self.initial, base="AttributeError"),
                                   nc.repair, ["B"])[0], "B")

    def test_inconclusive_control(self):
        a, b = sorted(nc.TESTS)
        good = dict(executed=True, expected="x", actual="x",
                    observed={"upstream": {a: "pass", b: "pass"}})
        for bad in [dict(good, executed=False), dict(good, actual="wrong"), {},
                    dict(good, observed={"upstream": {a: "pass"}}),
                    dict(good, observed={"upstream": {a: "pass", b: "AttributeError"}}),
                    dict(good, observed={"upstream": {a: "ImportError", b: "ImportError"}})]:
            self.assertEqual(nc.reveal(self.initial, nc.attribution, ["base"], {"base": bad}),
                             "base=inconclusive -> unresolved")

    def test_archived_replay(self):
        rows = nc.archive()
        self.assertEqual({v: nc.classify(rows[v]) for v in self.initial}, self.initial)
        for policy, view, expected in [(nc.attribution, "base", "AttributeError"),
                                       (nc.split, "B", "pass")]:
            self.assertEqual(nc.choose(self.initial, policy, ["B", "base"])[0], view)
            self.assertEqual(nc.classify(rows[view]), expected)


if __name__ == "__main__":
    unittest.main()

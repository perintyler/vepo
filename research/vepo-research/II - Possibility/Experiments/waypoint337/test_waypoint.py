from collections import defaultdict
import unittest

from waypoint import CONTROL, Routes, replay, verify_times


class Fixture:
    # Bit 1 and the control share a file. Turning bit 2 off deletes its file.
    rep = {1: 1, 2: 2, CONTROL: CONTROL}
    paths = ["a", "b"]
    streams = [[(0, b"base"), (-1, b"old"), (CONTROL, b"new")], [(2, b"b")]]

    @staticmethod
    def validate(model):
        if model[1] and not (model[2] or model[CONTROL]):
            raise ValueError("clause failed")

    def materialize(self, model):
        self.validate(model)
        result = {"a": b"base" + (b"" if model[1] else b"old")
                  + (b"new" if model[CONTROL] else b"")}
        if model[2]:
            result["b"] = b"b"
        return result


class TestWaypoint(unittest.TestCase):
    def setUp(self):
        r = self.routes = Routes.__new__(Routes)
        r.atlas = Fixture()
        r.variables = set(r.atlas.rep)
        r.labels = defaultdict(set, {1: {0}, 2: {1}, CONTROL: {0}})
        self.rows = [(-1, 2, CONTROL)]
        codes = {"off": "bac", "on": "bca", "dual": "abc"}
        r.orders = {mode: verify_times(code, r.labels, self.rows, mode)
                    for mode, code in codes.items()}

    def test_bad_order(self):
        for mode, code in [("on", "bac"), ("off", "bca"), ("dual", "cba"),
                           ("on", "abcx"), ("dual", "xax")]:
            with self.assertRaises(ValueError):
                verify_times(code, self.routes.labels, self.rows, mode)
        with self.assertRaises(ValueError):
            verify_times("a", {1: set(range(9))}, [], "on")

    def test_all_pairs(self):
        r = self.routes
        good = [set(), {2}, {CONTROL}, {1, 2}, {1, CONTROL},
                {2, CONTROL}, {1, 2, CONTROL}]
        for x in good:
            moves, stop = r.waypoint(x)
            replay(r, set(), moves, r.variables, (stop, x))
            for y in good:
                replay(r, x, r.between(x, y), y)
            self.assertEqual(r.between(x, x), [])
        self.assertEqual(list(r.patches({2}, [{2}])), [(frozenset(), {"b": None})])

    def test_rejections(self):
        r = self.routes
        for move in (set(), {1}, {9000}):
            with self.assertRaises(ValueError):
                list(r.patches(set(), [move]))
        with self.assertRaises(ValueError):
            r.waypoint({1})
        with self.assertRaises(ValueError):
            replay(r, set(), [{2}], {2}, (1, set()))


if __name__ == "__main__":
    unittest.main()

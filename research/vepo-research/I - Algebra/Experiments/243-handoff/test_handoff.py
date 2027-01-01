import json
import unittest

from handoff import Problem


class Handoff(unittest.TestCase):
    def test_roundtrip(self):
        p = Problem(4, [0, 1], [[0, 2], [1, 3]], 4)
        data = json.loads(json.dumps(p.compile()))
        z = p.check(data)
        self.assertEqual((z.lower, z.upper), (1, 1))
        for patch in [dict(upper=0), dict(groups=[]), dict(groups=[[[0, 2]]]),
                      dict(extra=[[0, 3]]), dict(extra=[]), dict(upper=True),
                      dict(lower=[[0, 3]]), dict(extra=[[0, 1], [1, 0]])]:
            with self.assertRaises(ValueError):
                p.check(dict(data, **patch))

    def test_gap(self):
        p = Problem(6, [0, 1, 2], [(i, j+3) for i in range(3) for j in range(3) if i != j])
        data = p.compile()
        self.assertIsNone(data["groups"])
        z = p.check(data)
        self.assertEqual((z.lower, z.upper, len(z.signals)), (2, 2, 3))
        self.assertTrue(z.ready(5, 0, z.label(3)))
        self.assertFalse(z.ready(5, 0, z.label(2)))

    def test_scope(self):
        with self.assertRaises(ValueError):
            Problem(2, [0], [[1, 0]])
        p = Problem(0, [], [])
        self.assertEqual(p.check(p.compile()).upper, 0)

    def test_open(self):
        p = Problem(4, [0, 1], [(0, 2), (1, 3)], 3)
        z = p.check(p.compile())
        self.assertEqual((z.lower, z.upper), (1, 2))

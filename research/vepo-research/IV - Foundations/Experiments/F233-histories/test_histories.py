import json
import unittest
from unittest.mock import patch

from histories import Checkpoint, History, Need, collisions, plan, verify
from reads import Source


class HistoryTest(unittest.TestCase):
    def test_tradeoff(self):
        vertices = [(i, j) for i in range(3) for j in range(4)]
        parents = tuple(tuple(u for u, (i, a) in enumerate(vertices)
                              if a != b and (i != j or u < v))
                        for v, (j, b) in enumerate(vertices))
        req = ((),) * 12 + parents
        needs = tuple(Need((12 + i,), (i,)) for i in range(12))
        self.assertIsNone(plan(req, needs, 2))
        for limit, cost in ((3, 12), (4, 4)):
            self.assertEqual(verify(req, needs, limit, plan(req, needs, limit)), cost)

    def test_cycle(self):
        req = ((), (), (), (2,), (0,), (1,))
        needs = tuple(Need((3+i,), (i,)) for i in range(3))
        for i in range(3):
            pair = needs[:i] + needs[i+1:]
            self.assertIsNotNone(plan(req, pair, 1))
        self.assertIsNone(plan(req, needs, 1))
        self.assertEqual(verify(req, needs, 2, plan(req, needs, 2)), 3)

    def test_nested(self):
        req = ((2,), (0,), ())
        needs = (Need((), (2,)), Need((0,), (1,)), Need((1,), ()))
        solution = plan(req, needs, 1)
        self.assertEqual(solution[0].order, (2, 0, 1))
        self.assertEqual(verify(req, needs, 1, solution), 3)
        self.assertEqual(plan(req, (), 0), ())
        self.assertIsNone(plan(req, needs, 0))

    def test_bad_model(self):
        for req, needs in ((((1,), (0,)), ()), (((False,),), ()),
                           (((), (0,)), (Need((1,), (0,)),)),
                           (((),), (Need((0, 0), ()),)),
                           (((),), (Need((), ()),) * 13)):
            with self.assertRaises(ValueError):
                plan(req, needs, 2)

    def test_bad_witness(self):
        req = ((), (0,))
        needs = (Need((0,), (1,)), Need((0,), (1,)))
        good = Checkpoint(1, (0, 1))
        with patch("histories.subprocess.check_output") as read:
            for h in (History((1, 0), (good,)), History((0,), (good,)),
                      History((0, 1), (Checkpoint(0, (0, 1)),)),
                      History((0, 1), (Checkpoint(1, (0,)),)),
                      History((0, 1), (good, good))):
                with self.assertRaises(ValueError):
                    verify(req, needs, 1, (h,))
                s = Source('a' * 64, 'a.py')
                with self.assertRaises(ValueError):
                    collisions(req, needs, 1, (h,), ((s, s), (s, s)))
            read.assert_not_called()

    def test_sources(self):
        a, b = (Source("f" * 64, s) for s in ("a.py", "b.py"))
        req = ((), ())
        needs = (Need((0,), (1,)), Need((0, 1), ()))
        args = req, needs, 1, plan(req, needs, 1)

        def receipt(cmd):
            path = cmd[3]
            code = ("class Thing: pass\ndef _hidden(): pass" if path == "a.py"
                    else "async def Thing(): pass\nclass _hidden: pass")
            return json.dumps(dict(delta_id=a.delta, path=path, executable=False, content=code))

        with patch("histories.subprocess.check_output", side_effect=receipt) as read:
            result = collisions(*args, ((b, a), (b, a)))
            self.assertEqual(result, (("Thing",), ("Thing",)))
            self.assertEqual(read.call_count, 2)
        with patch("histories.subprocess.check_output", return_value="{}") as read:
            with self.assertRaises(ValueError):
                collisions(*args, ((b, a), (b, Source(a.delta, "../b.py"))))
            read.assert_not_called()
            with self.assertRaises(ValueError):
                collisions(*args, ((b, a), (b, a)))

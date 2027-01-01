import unittest

from reordering import Route, Schedule


class ScheduleTests(unittest.TestCase):
    def test_detour(self):
        s, t = tuple("xytuv"), tuple("uvtxy")
        model = Schedule(s, ("t",), ((("x", "u"), ("t",)), (("t",), ("y", "v"))))
        path = model.plan(s, t, shortest=True)
        self.assertTrue(path.connected)
        self.assertEqual(len(path.swaps), 10)
        self.assertTrue(model.verify(s, t, path))

    def test_greedy_trap(self):
        s, t = tuple("xytuv"), tuple("tuvyx")
        model = Schedule(s, tuple("tuv"), ((("y", "u"), ("x", "v")),))
        greedy = model.plan(s, t)
        best = model.plan(s, t, shortest=True)
        self.assertTrue(model.verify(s, t, greedy))
        self.assertTrue(model.verify(s, t, best))
        self.assertEqual(len(best.swaps), 7)
        self.assertGreater(len(greedy.swaps), 7)

    def test_stuck_after_prefix(self):
        s, t = tuple("zxty"), tuple("ytxz")
        model = Schedule(s, ("t",), ((("t",), ("x", "y")), (("x", "y"), ("t",))))
        result = model.plan(s, t, shortest=True)
        self.assertFalse(result.connected)
        self.assertTrue(result.swaps)
        self.assertTrue(model.verify(s, t, result))
        self.assertFalse(model.verify(s, t, Route(False, ())))
        self.assertFalse(model.verify(s, t, Route(True, result.swaps)))

    def test_pure_precedence(self):
        s, t = tuple("abc"), tuple("cab")
        model = Schedule(s, (), ((("b",), ("a",)),))
        self.assertEqual(model.plan(s, t), Route(True, (1, 0)))
        with self.assertRaises(ValueError):
            model.verify(s, t, Route(True, (0, 0, 1, 0)))
        self.assertFalse(model.verify(s, t, Route(False, ())))

    def test_initial_and_terminal(self):
        for rule in (((), ("a",)), (("a",), ())):
            with self.assertRaises(ValueError):
                Schedule(("a",), (), (rule,)).plan(("a",), ("a",))

    def test_malformed(self):
        for args in (((),), (("a", "a"),), (("x",), ("y",)),
                     (tuple("abc"), (), ((("a",), ("a",)),)),
                     (tuple("abc"), (), ((("a", "b"), ("c",)),))):
            with self.assertRaises(ValueError):
                Schedule(*args)
        s = tuple("abc")
        model = Schedule(s, tuple("bc"))
        with self.assertRaises(ValueError):
            model.plan(s, tuple("acb"))
        with self.assertRaises(ValueError):
            model.verify(s, s, Route(True, (1,)))
        for i in (-1, 2, True):
            with self.assertRaises(ValueError):
                model.verify(s, s, Route(True, (i,)))

    def test_exact_limit(self):
        extra = tuple(str(i) for i in range(8))
        s, t = tuple("xytuv") + extra, tuple("uvtxy") + extra
        model = Schedule(s, ("t",), ((("x", "u"), ("t",)), (("t",), ("y", "v"))))
        self.assertTrue(model.verify(s, t, model.plan(s, t)))
        with self.assertRaisesRegex(ValueError, "12 actions"):
            model.plan(s, t, shortest=True)

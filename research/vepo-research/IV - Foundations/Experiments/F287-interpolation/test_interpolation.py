import unittest

from interpolation import interpolate


class InterpolationTests(unittest.TestCase):
    def test_release_and_priority(self):
        self.assertEqual(interpolate((4, 3), 3, ((1, 2), (0, 2), (2, 3))).word,
                         (1, 1, 0, 0, 1, 0, 0))
        self.assertEqual(interpolate((4, 3), 4, ((0, 2), (3, 2))).word,
                         (1, 1, 0, 0, 0, 1, 0))

    def test_missing_letters(self):
        left, right = (0, 1, 1), (2, 1, 1)
        for p in (left, right):
            self.assertIsNotNone(interpolate((2, 2, 2), 3, (p,)).word)
        plan = interpolate((2, 2, 2), 3, (right, left))
        self.assertEqual(plan.conflict, (left, right))
        self.assertIsNone(plan.word)

    def test_endpoints(self):
        self.assertEqual(interpolate((1, 3), 2).conflict, ((0, 0), (1, 3)))
        self.assertEqual(interpolate((2, 3), 2, ((1, 0),)).conflict, ((1, 0), (2, 3)))
        self.assertEqual(interpolate((2, 2), 2, ((2, 0),)).conflict, ((0, 0), (2, 0)))
        self.assertEqual(interpolate((3,), 1, ((2,), (2,), (0,))).word, (0, 0, 0))
        self.assertEqual(interpolate((1, 3), 99, ((0, 3),)).word, (1, 1, 1, 0))

    def test_repeated_ranks(self):
        points = ((0, 1), (1, 0))
        self.assertEqual(interpolate((2, 2), 3, points).conflict, points)
        self.assertEqual(interpolate((2, 2), 3, (points[0],) * 2),
                         interpolate((2, 2), 3, (points[0],)))

    def test_many_chains(self):
        lengths = (3,) * 200
        plan = interpolate(lengths, 200, ((2,) * 200,))
        self.assertEqual(plan.word, tuple(range(200)) * 3)

    def test_validation(self):
        for args in [
            ((), 3), ((True,), 2), ((1, 1), 1), ((100001,), 1),
            ((1, 1), 2.0), ((1,), 1, []), ((1,), 1, ((False,),)),
            ((1, 2), 3, ((1, 0), (0, 1), (2, 0))),
            ((1, 1), 2, ((1,),)), ((1,) * 1000, 1000, ((0,) * 1000,) * 499),
        ]:
            with self.assertRaises(ValueError):
                interpolate(*args)

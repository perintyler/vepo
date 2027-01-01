from fractions import Fraction
import unittest

from offsets import Job, choose


def coverage(groups):
    size = max(max(group) for group in groups) + 1
    return [Job(f"{j}.{i}", str(j), tuple(int(i == k) for k in range(size)))
            for j, group in enumerate(groups) for i in (-1, *group)]


class OffsetTests(unittest.TestCase):
    def test_cache(self):
        jobs = [Job("a", "A", (1, 2)), Job("b", "A", (1, 3)),
                Job("c", "B", (0, 0)), Job("d", "B", (0, 1)),
                Job("e", "B", (Fraction(1, 2), 4))]
        d = choose(jobs, 1, cached=["a", "b", "c"])
        self.assertEqual((d.jobs, d.cached_rank, d.upper), (("e",), 1, 1))
        self.assertEqual(d.contrasts[0].value({"e": -4, "c": 6}), -10)
        self.assertEqual(d.contrasts[0].row, (Fraction(1, 2), 4))
        self.assertEqual(choose(jobs, 1).upper, 0)

    def test_elimination(self):
        jobs = [Job("x", "A", (0, 0)), Job("y", "A", (1, 1)),
                Job("z", "A", (1, 0))]
        self.assertEqual(len(choose(jobs, 3).contrasts), 2)
        self.assertEqual(choose(jobs, 0, cached=["x", "y", "z"]).cached_rank, 2)

    def test_greedy_limits(self):
        for groups, k, gain, optimum in [
            ([(0, 2), (0, 1), (2, 3)], 6, 3, 4),
            ([(0, 1, 3, 4), (0, 1, 2), (3, 4, 5)], 8, 5, 6),
        ]:
            d = choose(coverage(groups), k)
            self.assertLessEqual(len(d.jobs), k)
            self.assertEqual(len(d.contrasts), gain)
            self.assertEqual(d.upper, optimum)

    def test_validation(self):
        a = Job("a", "A", (0,))
        for jobs in ([a, a], [a, Job("x", "B", (1, 0))],
                     [Job("x", "", (0,))], [Job("x", "A", (0.0,))]):
            with self.assertRaises(ValueError):
                choose(jobs, 1)
        for cached in (["bad"], "a"):
            with self.assertRaises(ValueError):
                choose([a], 1, cached=cached)
        with self.assertRaises(ValueError):
            choose([], True)
        self.assertEqual(choose([], 100).upper, 0)

import unittest
from fractions import Fraction as F

from split_policy import policy_round, policy_width


def gap(test, x, h):
    def f(t):
        p = test.prior_one
        return max(2*((1-p)*(1-t)*a + p*t*b) for a, b in test.actions)

    return (f(x-h) + f(x+h) - 2*f(x)) / 4


class PolicyTests(unittest.TestCase):
    def test_all_branches(self):
        for n in (7, 16, 23):
            h = F(1, 2*n)
            centers = tuple((2*i+1)*h for i in range(n))
            noise = h/(4*(n+1))
            for actions in (2, 4, 9, n+1):
                for rounds in (1, 2, 3):
                    q = policy_width(n, h, noise, actions, rounds)
                    todo = [(centers, rounds)]
                    while todo:
                        current, left = todo.pop()
                        self.assertGreater(left, 0)
                        wave = policy_round(current, h, noise, actions, q)
                        self.assertLessEqual(len(wave.tests), q)
                        self.assertTrue(all(len(t.actions) <= actions for t in wave.tests))
                        groups = {}
                        for x in current:
                            values = tuple(gap(t, x, h) for t in wave.tests)
                            groups.setdefault(values, []).append(x)
                        for values, group in groups.items():
                            for err in (noise, -noise):
                                observed = tuple(v + err for v in values)
                                self.assertEqual(wave.narrow(observed), tuple(group))
                            if len(group) > 1:
                                todo.append((tuple(group), left-1))

    def test_large_count_and_singleton(self):
        n = 2**128
        h = F(1, 2*n)
        noise = h/(4*(n+1))
        self.assertEqual(policy_width(n, h, noise, n+1, 1), 128)
        self.assertEqual(policy_width(n, h, noise, 2, 1), n)
        self.assertEqual(policy_width(1, h, noise, 2, 1), 0)
        self.assertEqual(policy_round((h,), h, noise, 2, 0).narrow(()), (h,))

    def test_impossible_responses(self):
        h = F(1, 8)
        centers = (h, 3*h, 5*h, 7*h)
        wave = policy_round(centers, h, h/20, 2, 4)
        # Each individual zero is possible. Exactly one worker must be active.
        with self.assertRaises(ValueError):
            wave.narrow((0,)*4)
        with self.assertRaises(ValueError):
            wave.narrow((0,)*3)
        with self.assertRaises(ValueError):
            wave.narrow((0, 0, 1, 0))

    def test_invalid(self):
        h = F(1, 8)
        for centers, width in (((), 1), ((h, 2*h), 2), ((h, 3*h), True),
                               ((h, 3*h), 1), ((h, 3*h), 0), ((0,), 1)):
            with self.assertRaises(ValueError):
                policy_round(centers, h, h/20, 2, width)
        for n, noise, actions, rounds in ((5, h/40, 2, 1), (1, h, 2, 1),
                                         (2, h/20, 1, 2), (3, h/20, 2, 0)):
            with self.assertRaises(ValueError):
                policy_width(n, h, noise, actions, rounds)

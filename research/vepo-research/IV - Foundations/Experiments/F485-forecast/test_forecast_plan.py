from fractions import Fraction as F
from itertools import product
import unittest

from forecast_plan import forecast, leading_losses


def exhaustive(p, q, fp, fn, b, w, unit, fee):
    """Independent oracle enumerating ordered replies without merging states."""
    choices = [(p * fn, 0, "stay"), ((1 - p) * fp, 0, "move")]
    if b:
        for k in range(1, w + 1):
            price = fee + k * unit
            for votes in product((0, 1), repeat=k):
                y = sum(votes)
                one = p * q**y * (1 - q)**(k - y)
                zero = (1 - p) * q**(k - y) * (1 - q)**y
                value, _, _ = exhaustive(one / (one + zero), q, fp, fn, b - 1, w, unit, fee)
                price += (one + zero) * value
            choices.append((price, k, "ask"))
    return min(choices, key=lambda choice: choice[:2])


class ForecastTests(unittest.TestCase):
    def test_ordered_replies(self):
        for p, q, costs, b, fee in product(
            (F(1, 5), F(1, 2), F(2, 3)), (F(3, 4), F(4, 5)),
            ((64, 16), (12, 60)), (0, 1, 2), (0, F(3, 2)),
        ):
            unit = F(2, 3)
            plan = forecast(p, q, *costs, batches=b, width=3, worker=unit, setup=fee)
            self.assertEqual((plan.cost, plan.width, plan.action),
                             exhaustive(p, q, *costs, b, 3, unit, fee))

    def test_asymmetric(self):
        plan = forecast(F(1, 2), F(3, 4), 64, 16, batches=2, width=3)
        self.assertEqual((plan.action, plan.width, plan.cost), ("ask", 1, F(107, 16)))
        self.assertEqual((plan.after(0).action, plan.after(0).cost), ("stay", 4))
        next_batch = plan.after(1)
        self.assertEqual((next_batch.width, next_batch.cost), (3, F(59, 8)))
        self.assertEqual([next_batch.after(i).action for i in range(4)],
                         ["stay", "stay", "move", "move"])
        for count in (-1, 2, False, F(1)):
            with self.assertRaises(ValueError):
                plan.after(count)
        with self.assertRaises(ValueError):
            plan.after(0).after(0)

    def test_placement_and_no_work(self):
        self.assertEqual(leading_losses(13, 48, 35, 2), (10752, 2688))
        self.assertEqual(leading_losses(3, 6, 1, 3), (120, 0))
        self.assertEqual(leading_losses(1, 6, 3, 1), (F(184, 3), F(32, 3)))
        for p, a in ((0, "stay"), (1, "move"), (F(1, 2), "stay")):
            for b, w in ((1, 0), (0, 1), (2, 4)):
                node = forecast(p, F(3, 4), 2, 2, batches=b, width=w, setup=2)
                self.assertEqual((node.width, node.action), (0, a))

    def test_ties(self):
        # Symmetric losses make an even last vote unhelpful.
        rule = forecast(F(1, 2), F(3, 4), 20, 20, batches=1, width=2, worker=0)
        self.assertEqual(rule.width, 1)
        rule = forecast(F(1, 2), F(3, 4), 4, 4, batches=1, width=1)
        self.assertEqual(rule.action, "stay")

    def test_reject(self):
        good = dict(prior=F(1, 2), accuracy=F(3, 4), false_move=1, missed_move=2,
                    batches=1, width=1)
        for key, value in (("prior", 2), ("accuracy", 1), ("accuracy", F(1, 2)),
                           ("setup", -1), ("worker", -1), ("batches", True),
                           ("width", 513), ("false_move", -2), ("width", -1)):
            with self.assertRaises(ValueError):
                forecast(**(good | {key: value}))
        with self.assertRaises(TypeError):
            forecast(**(good | {"prior": 0.5}))
        for args in ((0, 1, 2, 1), (1, 2, 3, 4), (1, 2, 3, True)):
            with self.assertRaises(ValueError):
                leading_losses(*args)

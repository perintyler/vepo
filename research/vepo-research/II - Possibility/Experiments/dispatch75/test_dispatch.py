import random
import unittest
from collections import Counter

from acquisition import Catalog, Planner
from dispatch import _separate, dispatch


class DispatchTests(unittest.TestCase):
    def test_opposite_losses(self):
        # A loses on w or x. B loses on y and z. Supersets matter.
        minimal = [1, 2]
        full = [i for i in range(16) if i & 3 and i.bit_count() <= 2]
        self.assertEqual(_separate(15, minimal, [12], Counter()).bit_count(), 1)
        self.assertEqual(_separate(15, full, [12], Counter()).bit_count(), 2)
        self.assertIsNone(_separate(1, [2], [4], Counter()))

    def test_routing(self):
        names = "abcde"
        cat = Catalog({}, {p: b"a" for p in names}, {}, {p: [0, 1] for p in names})
        keys = [(p, 1) for p in names]
        planner = Planner(cat, keys)
        left, right = keys[:4], keys[1:]
        self.assertIsNone(dispatch(planner, (left, right), 8, 4))
        policy = dispatch(planner, (left, right), 4, 4)
        self.assertEqual(policy.first, ())
        self.assertEqual(policy.recover(policy.identity, [], left[2:]).volume, 4)
        for invalid in [left[:1], left + left[:1], keys, [(1, 1)], [("a", True)]]:
            with self.assertRaises(ValueError):
                policy.recover(policy.identity, [], invalid)
        with self.assertRaises(ValueError):
            policy.next_batch("wrong", [])
        with self.assertRaises(ValueError):
            policy.next_batch(policy.identity, keys)
        for bad in [[left], [left, left], [left, right + right[:1]]]:
            with self.assertRaises(ValueError):
                dispatch(planner, bad, 4, 4)
        with self.assertRaises(ValueError):
            dispatch(planner, [left, right], 4, 33)

    def test_choice_changes(self):
        # Both schedules include a and b. One optional path can replace
        # only one of them under the price ceiling.
        old = {"a": b"fn f() {}\n", "b": b"fn g() {}\n"}
        new = {"c": old["a"], "d": old["b"]}
        cat = Catalog(old, new, {}, {p: [0, 1] for p in "abcd"})
        keys = [("a", 0), ("b", 0), ("c", 1), ("d", 1)]
        planner = Planner(cat, keys)
        self.assertEqual(len(cat.boxes), 2)
        policy = dispatch(planner, [keys[:3], keys[:2] + keys[3:]], 4, 2, failures=1)
        self.assertEqual(len(policy.first), 1)
        probe, = policy.first
        self.assertIn(probe, keys[:2])
        other = keys[1 - keys.index(probe)]
        for received, available in [([], other), ([probe], probe)]:
            next_keys = policy.next_batch(policy.identity, received)
            extra = keys[3 - keys.index(available)]
            self.assertEqual(set(next_keys), {other, extra})
            confirmed = [extra] if received else next_keys
            product = policy.recover(policy.identity, received, confirmed)
            self.assertEqual(product.volume, 4)
        with self.assertRaises(ValueError):
            policy.recover(policy.identity, [], [other])

    def test_empty(self):
        planner = Planner(Catalog({}, {}, {}, {}), [])
        self.assertIsNone(dispatch(planner, [[], []], 2, 0))
        policy = dispatch(planner, [[], []], 1, 0)
        self.assertEqual(policy.recover(policy.identity, [], []).decode(0), 0)

    def test_all_first_sets(self):
        rng = random.Random(7501)
        for _ in range(100):
            common = (1 << rng.randrange(1, 8)) - 1
            full = [i for i in range(common + 1) if i.bit_count() <= 2]
            a, b = [rng.choices(full, k=rng.randrange(6)) for _ in range(2)]
            best = min((m.bit_count() for m in range(common + 1)
                        if not {x & m for x in a} & {y & m for y in b}), default=None)
            got = _separate(common, a, b, Counter())
            self.assertEqual(None if got is None else got.bit_count(), best)


if __name__ == "__main__":
    unittest.main()

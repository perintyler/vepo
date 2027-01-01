from unittest import TestCase

from safe_batch import capacity, maximum_batch


class TestSafeBatch(TestCase):
    def test_extrema_and_geometry(self):
        self.assertEqual(capacity(7, 4), 3)
        self.assertEqual(capacity(8, 4), 2)
        self.assertEqual(capacity(24, 24), 24)
        for args in [(0, 0), (4, 5), (1, True)]:
            with self.assertRaises(ValueError):
                capacity(*args)
        star = [bytes([1 << i]) for i in range(5)]
        self.assertEqual(len(maximum_batch([star], 1, 4)), 1)
        self.assertEqual(len(maximum_batch([star], 1, 5)), 5)

    def test_three_arms(self):
        texts = [b"110000", b"001100", b"000011",
                 b"100000", b"001000", b"000010", b"000000"]
        result = maximum_batch([texts], 6, 4)
        self.assertEqual({p.text for p in result}, set(texts[:3]))

    def test_masks_and_aliases(self):
        sites = [[b"", b""], [b"0", b"1"], [b"0", b"1"]]
        for k, expect in [(1, 1), (2, 2), (3, 2), (4, 4)]:
            self.assertEqual(len(maximum_batch(sites, 2, k)), expect)
        found = maximum_batch(iter(sites), 2, 2, masks=iter([b"1", b"01"]))
        self.assertEqual({p.text for p in found}, {b"10", b"11"})
        self.assertEqual(maximum_batch([], 0, 1)[0].choices, ())
        with self.assertRaises(ValueError):
            maximum_batch(sites, 2, 3, masks=[b"1", b"01"])

import unittest

from B import render, windows


class WindowsTests(unittest.TestCase):
    def test_merges_overlaps_and_cheap_gaps(self):
        source = "a\nb\nc\nd\n"
        self.assertEqual(windows(source, [(4, 4), (1, 1), (1, 2)], 2), ((1, 4),))
        self.assertEqual(windows(source, [(4, 4), (1, 1)], 1), ((1, 1), (4, 4)))

    def test_cost_uses_utf8_and_keeps_terminators(self):
        source = "é\nx\nz"
        self.assertEqual(windows(source, [(1, 1), (3, 3)], 1), ((1, 1), (3, 3)))
        self.assertEqual(render(source, ((1, 2), (3, 3))), ((0, 3, "é\nx\n"), (4, 5, "z")))

    def test_empty_and_adjacent_spans(self):
        self.assertEqual(windows("", [], 0), ())
        self.assertEqual(windows("a\nb", [(1, 1), (2, 2)], 0), ((1, 2),))


if __name__ == "__main__":
    unittest.main()

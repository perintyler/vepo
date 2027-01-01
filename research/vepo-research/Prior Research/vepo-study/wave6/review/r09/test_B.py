import unittest

from B import render, windows


class WindowTests(unittest.TestCase):
    def test_empty_request(self):
        self.assertEqual(windows("a\n", [], 0), ())
        self.assertEqual(render("a\n", ()), ())

    def test_unordered_overlapping_duplicate_and_adjacent_spans(self):
        source = "0\n1\n2\n3\n4\n5\n6\n"
        spans = [(4, 5), (1, 3), (2, 4), (2, 4), (7, 7)]
        self.assertEqual(windows(source, spans, 0), ((1, 5), (7, 7)))

    def test_gaps_below_equal_to_and_above_overhead(self):
        source = "a\n\nb\né\nc\nlong\nd"
        spans = [(1, 1), (3, 3), (5, 5), (7, 7)]
        self.assertEqual(windows(source, spans, 3), ((1, 5), (7, 7)))
        self.assertEqual(windows(source, spans, 2), ((1, 3), (5, 5), (7, 7)))

    def test_render_uses_character_offsets_and_keeps_line_endings(self):
        source = "é\r\n🦉\u2028x\ry"
        self.assertEqual(
            render(source, ((1, 2), (4, 4))),
            ((0, 5, "é\r\n🦉\u2028"), (7, 8, "y")),
        )


if __name__ == "__main__":
    unittest.main()

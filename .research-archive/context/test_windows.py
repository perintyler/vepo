import unittest

from windows import render, windows


class WindowsTests(unittest.TestCase):
    def test_byte_cost_and_fewer_windows_on_tie(self):
        source = "a\r\n😀\nb\nX\u2028c"
        spans = [(5, 5), (3, 3), (1, 1), (3, 3)]
        self.assertEqual(windows(source, spans, 4), ((1, 1), (3, 5)))
        self.assertEqual(windows(source, spans, 5), ((1, 5),))

    def test_overlap_and_adjacency(self):
        self.assertEqual(
            windows("1\n2\n3\n4\n5", [(3, 4), (1, 2), (2, 5)], 0),
            ((1, 5),),
        )

    def test_render_character_offsets_and_terminators(self):
        source = "é\r\n😀\u2028x"
        self.assertEqual(render(source, ((2, 3),)), ((3, 6, "😀\u2028x"),))
        self.assertEqual(render(source, ()), ())
        self.assertEqual(windows(source, [], 9), ())

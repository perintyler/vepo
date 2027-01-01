import unittest

from D import locate, translate


class LocateTests(unittest.TestCase):
    def test_empty_and_unique(self):
        self.assertEqual(locate("abcde", ["bc", "e"]), (1, 4))
        self.assertEqual(locate("abc", []), ())

    def test_repeated_and_overlapping_occurrences(self):
        self.assertEqual(locate("aaaa", ["aa", "aa"]), (0, 2))

    def test_ambiguous_or_impossible(self):
        for text, anchors in (("aaaa", ["a"]), ("ab", ["a", "a"]),
                              ("", ["x"])):
            with self.subTest(text=text, anchors=anchors):
                with self.assertRaises(ValueError):
                    locate(text, anchors)

    def test_empty_anchor(self):
        with self.assertRaises(ValueError):
            locate("abc", [""])


class TranslateTests(unittest.TestCase):
    def test_relocates_as_group(self):
        self.assertEqual(translate("aa|bb", "x aa|bb y", [(0, 2), (3, 5)]),
                         ((2, 4), (5, 7)))

    def test_validates_ranges(self):
        for spans in ([(0, 0)], [(0, 6)], [(2, 3), (1, 2)],
                      [(0, 2), (1, 3)], [(False, 1)], [(0, 1.0)]):
            with self.subTest(spans=spans):
                with self.assertRaises(ValueError):
                    translate("abcde", "abcde", spans)

    def test_equal_text_can_still_be_ambiguous(self):
        with self.assertRaises(ValueError):
            translate("abcabc", "abcabc", [(0, 3)])


if __name__ == "__main__":
    unittest.main()

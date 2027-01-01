import unittest

from anchors import locate, translate


class LocateTests(unittest.TestCase):
    def test_joint_uniqueness_with_overlapping_occurrences(self):
        self.assertEqual(locate("aaaa", ["aa", "aa"]), (0, 2))
        self.assertEqual(locate("😀xx😀", ["😀", "xx", "😀"]), (0, 1, 3))
        self.assertEqual(locate("aaaa", []), ())
        for anchors in ([""], ["aa", "a"], ["aaa", "aa"]):
            with self.subTest(anchors=anchors), self.assertRaises(ValueError):
                locate("aaaa", anchors)

    def test_repetitive_text(self):
        self.assertEqual(locate("a" * 100000, ["a" * 50] * 2000), tuple(range(0, 100000, 50)))

    def test_translate_checks_ambiguity_and_ranges(self):
        self.assertEqual(translate("ébc", "😀é--bc", [(0, 1), (1, 3)]), ((1, 2), (4, 6)))
        self.assertEqual(translate("", "", []), ())
        for spans in ([(0, 1)], [(True, 2)], [(0, 1.0)], [(0, 0)], [(1, 3), (0, 1)], [(0, 9)]):
            with self.subTest(spans=spans), self.assertRaises(ValueError):
                translate("aaa", "aaa", spans)

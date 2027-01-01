import unittest

from D import locate, translate


class LocateTests(unittest.TestCase):
    def test_empty_anchors(self):
        self.assertEqual(locate("text", []), ())
        with self.assertRaises(ValueError):
            locate("text", [""])

    def test_repeated_anchors_can_have_unique_joint_placement(self):
        self.assertEqual(locate("ababa", ["aba", "ba"]), (0, 3))
        self.assertEqual(locate("x" * 100_000, ["x" * 25] * 4_000), tuple(range(0, 100_000, 25)))

    def test_impossible_or_ambiguous_placements(self):
        for text, anchors in (
            ("ababa", ["aba", "aba"]),
            ("ab", ["b", "a"]),
            ("ababa", ["aba"]),
            ("aba-a", ["a", "b"]),
            ("ababa", ["ab", "a"]),
        ):
            with self.subTest(text=text, anchors=anchors):
                with self.assertRaises(ValueError):
                    locate(text, anchors)


class TranslateTests(unittest.TestCase):
    def test_joint_relocation_and_code_point_offsets(self):
        self.assertEqual(
            translate("🌱é", "x🌱🌱é", [(0, 1), (1, 2)]),
            ((1, 2), (3, 4)),
        )
        self.assertEqual(translate("🌱é", "", []), ())

    def test_unchanged_text_still_requires_uniqueness(self):
        with self.assertRaises(ValueError):
            translate("xyx", "xyx", [(0, 1)])

    def test_invalid_ranges(self):
        for spans in (
            [(0, 0)],
            [(-1, 1)],
            [(0, 4)],
            [(2, 3), (0, 1)],
            [(0, 2), (1, 3)],
            [(False, 1)],
            [(0, True)],
            [(0.0, 1)],
            [(0, 1, 2)],
        ):
            with self.subTest(spans=spans):
                with self.assertRaises(ValueError):
                    translate("abc", "abc", spans)


if __name__ == "__main__":
    unittest.main()

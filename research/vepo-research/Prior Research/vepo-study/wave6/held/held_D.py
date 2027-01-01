import itertools
import unittest

from D import locate, translate


def placements(text, anchors, minimum=0):
    if not anchors:
        yield ()
        return
    anchor = anchors[0]
    for index in range(minimum, len(text) - len(anchor) + 1):
        if text[index:index + len(anchor)] == anchor:
            for suffix in placements(text, anchors[1:], index + len(anchor)):
                yield (index,) + suffix


def binary_words(max_length):
    return [
        "".join(letters)
        for length in range(max_length + 1)
        for letters in itertools.product("ab", repeat=length)
    ]


class LocateTests(unittest.TestCase):
    def test_unique_joint_placement_with_individual_ambiguity(self):
        self.assertEqual(locate("aaaaa", ["aa", "aa", "a"]), (0, 2, 4))
        self.assertEqual(locate("abxab", ["ab", "x", "ab"]), (0, 2, 3))
        self.assertEqual(locate("aaXaa", ["aa", "Xaa"]), (0, 2))
        self.assertEqual(locate("🙂e\u0301🇦🙂", ["e\u0301", "🇦🙂"]), (1, 3))
        self.assertEqual(locate("abc", []), ())
        self.assertEqual(locate("", []), ())

    def test_rejects_empty_impossible_and_ambiguous(self):
        cases = [
            ("abc", [""]),
            ("abc", ["a", ""]),
            ("abc", ["z"]),
            ("abc", ["b", "a"]),
            ("abc", ["ab", "bc"]),
            ("aaa", ["aa"]),
            ("aaaaa", ["aa", "aa"]),
            ("abXab", ["X", "b", "b"]),
            ("ababX", ["ab", "X"]),
            ("Xabab", ["X", "ab"]),
        ]
        for text, anchors in cases:
            snapshot = anchors[:]
            with self.subTest(text=text, anchors=anchors):
                with self.assertRaises(ValueError):
                    locate(text, anchors)
                self.assertEqual(anchors, snapshot)

    def test_exhaustive_small_placements(self):
        small_anchors = binary_words(2)[1:]
        requests = [
            list(anchors)
            for count in range(4)
            for anchors in itertools.product(small_anchors, repeat=count)
        ]
        for text in binary_words(6):
            for anchors in requests:
                actual_placements = list(placements(text, anchors))
                if len(actual_placements) == 1:
                    self.assertEqual(locate(text, anchors), actual_placements[0], (text, anchors))
                else:
                    with self.assertRaises(ValueError, msg=(text, anchors)):
                        locate(text, anchors)

    def test_large_repeated_texts(self):
        anchor = "a" * 40
        anchors = [anchor] * 2500
        original_anchors = anchors[:]
        repeated = anchor * len(anchors)
        expected = tuple(range(1, len(repeated) + 1, len(anchor)))
        self.assertEqual(locate("#" + repeated + "#", anchors), expected)
        with self.assertRaises(ValueError):
            locate(repeated + "a", anchors)
        with self.assertRaises(ValueError):
            locate(repeated[1:], anchors)
        self.assertEqual(anchors, original_anchors)


class TranslateTests(unittest.TestCase):
    def test_moves_code_point_spans_together(self):
        old = "🙂e\u0301_α🙂"
        current = "α🙂☀e\u0301/α🙂"
        spans = [(1, 3), (4, 6)]
        self.assertEqual(translate(old, current, spans), ((3, 5), (6, 8)))
        self.assertEqual(spans, [(1, 3), (4, 6)])
        self.assertEqual(translate("some", "", []), ())
        self.assertEqual(translate("", "current", []), ())
        self.assertEqual(translate("aaaa", "aaaa", [(0, 2), (2, 4)]), ((0, 2), (2, 4)))
        with self.assertRaises(ValueError):
            translate("aaaa", "aaaa", [(1, 3)])

    def test_invalid_ranges(self):
        bad_spans = [
            [(-1, 2)],
            [(0, 5)],
            [(4, 5)],
            [(3, 2)],
            [(2, 2)],
            [(2, 4), (0, 2)],
            [(0, 3), (2, 4)],
            [(0, 2), (0, 2)],
            [(False, 2)],
            [(0, True)],
            [(0, 2.0)],
            [("0", 2)],
        ]
        for spans in bad_spans:
            snapshot = spans[:]
            with self.subTest(spans=spans):
                with self.assertRaises(ValueError):
                    translate("abcd", "abcd", spans)
                self.assertEqual(spans, snapshot)
        with self.assertRaises(ValueError):
            translate("", "", [(0, 1)])

    def test_exhaustive_small_translations(self):
        texts = binary_words(4)
        for old in texts:
            possible_spans = list(itertools.combinations(range(len(old) + 1), 2))
            span_lists = [
                list(spans)
                for count in range(3)
                for spans in itertools.combinations(possible_spans, count)
                if all(first[1] <= second[0] for first, second in zip(spans, spans[1:]))
            ]
            for spans in span_lists:
                anchors = [old[start:end] for start, end in spans]
                for current in texts:
                    starts = list(placements(current, anchors))
                    case = (old, current, spans)
                    if len(starts) != 1:
                        with self.assertRaises(ValueError, msg=case):
                            translate(old, current, spans)
                    else:
                        expected = tuple(
                            (start, start + len(anchor))
                            for start, anchor in zip(starts[0], anchors)
                        )
                        self.assertEqual(translate(old, current, spans), expected, case)

    def test_large_adjacent_spans(self):
        old = "a" * 100_000
        spans = [(start, start + 25) for start in range(0, len(old), 25)]
        expected = tuple((start + 1, end + 1) for start, end in spans)
        self.assertEqual(translate(old, "é" + old + "🙂", spans), expected)


if __name__ == "__main__":
    unittest.main()

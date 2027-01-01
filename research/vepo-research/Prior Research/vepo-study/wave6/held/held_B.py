import random
import unittest

from B import render, windows


def exhaustive_cover(lines, spans, overhead):
    required = sorted({
        index for first, last in spans for index in range(first, last + 1)
    })
    if not required:
        return ()

    best_rank = None
    best_cover = ()
    for breaks in range(1 << (len(required) - 1)):
        cover = []
        first = required[0]
        for index, (left, right) in enumerate(zip(required, required[1:])):
            if breaks & (1 << index):
                cover.append((first, left))
                first = right
        cover.append((first, required[-1]))
        if any(left + 1 == right for (_, left), (right, _) in zip(cover, cover[1:])):
            continue
        cost = sum(
            overhead + len("".join(lines[first - 1:last]).encode("utf-8"))
            for first, last in cover
        )
        rank = (cost, len(cover))
        if best_rank is None or rank < best_rank:
            best_rank = rank
            best_cover = tuple(cover)
    return best_cover


class WindowsTests(unittest.TestCase):
    def check_windows(self, lines, spans, overhead, expected):
        source = "".join(lines)
        saved = spans[:]
        actual = windows(source, spans, overhead)
        self.assertEqual(actual, expected)
        self.assertEqual(spans, saved)
        rendered = render(source, actual)
        expected_render = tuple(
            (
                sum(map(len, lines[:first - 1])),
                sum(map(len, lines[:last])),
                "".join(lines[first - 1:last]),
            )
            for first, last in expected
        )
        self.assertEqual(rendered, expected_render)
        for start, end, text in rendered:
            self.assertEqual(text, source[start:end])

    def test_empty_requests(self):
        self.check_windows([], [], 0, ())
        self.check_windows(["before\r\n", "after"], [], 10**30, ())

    def test_overlaps_duplicates_adjacency_and_required_boundaries(self):
        lines = ["unused\n", "x\r", "y\r\n", "z\n", "u\n", "gap\n", "v\n", "unused"]
        spans = [(7, 7), (3, 4), (2, 3), (2, 3), (5, 5), (3, 3)]
        self.check_windows(lines, spans, 0, ((2, 5), (7, 7)))
        self.check_windows(lines, spans, 3, ((2, 5), (7, 7)))
        self.check_windows(lines, spans, 4, ((2, 7),))
        self.check_windows(lines, spans, 10**30, ((2, 7),))

    def test_utf8_break_even_and_character_offsets(self):
        lines = ["prefix\r\n", "α\r\n", "🙂\r", "e\u0301\n", "é",]
        spans = [(4, 5), (2, 2)]
        self.check_windows(lines, spans, 4, ((2, 2), (4, 5)))
        self.check_windows(lines, spans, 5, ((2, 5),))

    def test_splitlines_separators_and_trailing_terminator(self):
        lines = [
            "\r\n", "a\n", "b\r", "c\v", "d\f", "e\x1c", "f\x1d",
            "g\x1e", "h\x85", "i\u2028", "j\u2029",
        ]
        spans = [(11, 11), (1, 1), (3, 4), (6, 7), (9, 9)]
        expected = ((1, 1), (3, 4), (6, 7), (9, 9), (11, 11))
        self.check_windows(lines, spans, 0, expected)
        self.check_windows(lines, spans, 4, ((1, 11),))
        self.assertEqual(render("ab\r\n🙂\u2028z", ((2, 3),)), (
            (4, 7, "🙂\u2028z"),
        ))

    def test_small_cases_against_exhaustive_partition_oracle(self):
        rng = random.Random(589)
        for case in range(108):
            count = rng.randrange(1, 10)
            lines = [
                rng.choice(("", "x", "é", "漢字", "🙂", "  "))
                + rng.choice(("\n", "\r\n", "\x1c", "\u2028"))
                for _ in range(count)
            ]
            if case % 2:
                lines[-1] = rng.choice(("x", "🙂", "  "))
            spans = []
            for _ in range(rng.randrange(10)):
                first = rng.randint(1, count)
                spans.append((first, rng.randint(first, count)))
            overhead = rng.randrange(14)
            expected = exhaustive_cover(lines, spans, overhead)
            with self.subTest(case=case):
                self.check_windows(lines, spans, overhead, expected)

    def test_large_sparse_cover_and_render(self):
        count = 100000
        line = "é\r\n"
        source = line * count
        expected = tuple((line_no, line_no) for line_no in range(1, count, 2))
        spans = list(reversed(expected)) * 2
        separated = windows(source, spans, 3)
        self.assertTrue(separated == expected, "Incorrect sparse cover for 100,000 spans")
        self.assertEqual(windows(source, spans, 4), ((1, count - 1),))
        self.assertTrue(spans == list(reversed(expected)) * 2, "Changed the input spans")
        rendered = render(source, separated)
        expected_render = tuple(
            (len(line) * (line_no - 1), len(line) * line_no, line)
            for line_no, _ in expected
        )
        self.assertTrue(rendered == expected_render, "Incorrect character offsets for sparse cover")


if __name__ == "__main__":
    unittest.main()

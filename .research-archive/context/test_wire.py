import itertools
import random
import unittest

from windows import render
from wire import compact, encode


class WireTests(unittest.TestCase):
    def test_exhaustive_cuts(self):
        rng = random.Random(1237)
        for _ in range(150):
            count = rng.randint(1, 8)
            lines = []
            for i in range(count):
                if i:
                    lines.append(rng.choice(['"', '🌱', 'x', '\t', '\\']) * rng.randint(0, 18) + '\r\n')
                lines.append("name = 3\n")
            source = "".join(lines)
            spans = [(i, i) for i in range(1, len(lines) + 1, 2)]

            def cost(rows):
                return len(encode(rows)), len(rows)

            def choices():
                for cuts in itertools.product([False, True], repeat=count - 1):
                    start = 1
                    windows = []
                    for j, cut in enumerate(cuts):
                        if cut:
                            windows.append((start, 2 * j + 1))
                            start = 2 * j + 3
                    windows.append((start, len(lines)))
                    yield render(source, windows)

            self.assertEqual(cost(compact(source, spans)), min(map(cost, choices())))

    def test_no_required_lines(self):
        self.assertEqual(compact("a\nb", []), ())

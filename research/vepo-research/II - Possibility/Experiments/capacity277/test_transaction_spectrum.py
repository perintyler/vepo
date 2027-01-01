"""Independent explicit reachability oracles for rule sensitivity."""

from collections import Counter
from itertools import combinations, product
import random
import unittest

from order_blocks import Work
from transaction_spectrum import distribution, spectrum


def explicit(n, width, cells, mask):
    def legal(x):
        for (i, j), row in cells.items():
            h = row.get((x[i], x[j]))
            if h == 0 or (h or 0) & mask:
                return False
        return True

    pending = {x for x in product(range(width), repeat=n) if legal(x)}
    seen = {pending.pop()}
    for k in range(1, n + 1):
        stack = list(seen)
        while stack:
            x = stack.pop()
            new = {y for y in pending if sum(a != b for a, b in zip(x, y)) <= k}
            pending -= new
            stack.extend(new)
            seen.update(new)
        if not pending:
            return k
    raise AssertionError("all points should connect")


class SpectrumTests(unittest.TestCase):
    def test_repeated_rows_and_declaration_move(self):
        p = b"fn target() {}\n"
        q = b"fn caller() {\n    target();\n    target();\n    target(); target();\n}\n"
        old, new = {"p.rs": p, "q.rs": q}, {"q.rs": q + p}
        for donors in ([old, new], [new, old, old]):
            out = spectrum(donors)
            self.assertEqual((out["records"], out["groups"]), (2, [2]))
            self.assertEqual(out["histogram"], {1: 1, 2: 3})

    def test_unrestricted(self):
        for donors in ([{}], [{"x": b""}, {}], [{"x": b"f();"}, {"y": b"z"}]):
            self.assertEqual(spectrum(donors)["histogram"], {1: 1})
        out = spectrum([{"x": b"fn f() {}\nf();"}, {}])
        self.assertEqual((out["ignored"], out["histogram"]), (1, {1: 1}))

    def test_relaxation_adds_island(self):
        cells = {(i, (i + 1) % 3): {(0, 0): 1, (0, 2): 0, (1, 0): 0}
                 for i in range(3)}
        self.assertEqual(explicit(3, 3, cells, 1), 1)
        self.assertEqual(explicit(3, 3, cells, 0), 2)
        out = distribution([7] * 3, cells, 1, Work())
        self.assertEqual(out["histogram"], {1: 1, 2: 1})

    def test_seeded_masks(self):
        rng = random.Random(277)
        for _ in range(100):
            n, width = rng.randint(2, 4), rng.randint(2, 3)
            cells = {ij: {ab: rng.randrange(16) for ab in product(range(width), repeat=2)
                          if ab[0] != ab[1] and not rng.randrange(3)}
                     for ij in combinations(range(n), 2)}
            expected = Counter(explicit(n, width, cells, m) for m in range(16))
            out = distribution([(1 << width) - 1] * n, cells, 4, Work())
            self.assertEqual({k: w << out["ignored"] for k, w in out["histogram"].items()},
                             expected)

    def test_limits(self):
        with self.assertRaises(ValueError):
            spectrum([])
        with self.assertRaises(ValueError):
            spectrum([{}] * 17)
        with self.assertRaises(ValueError):
            spectrum([{"p": b"fn f() {}", "u": b"f();"},
                      {"q": b"fn f() {}", "u": b"f();"}, {}])
        with self.assertRaises(OverflowError):
            distribution([3] * 13, {(i, i + 1): {(0, 1): 1, (1, 0): 1}
                                    for i in range(12)}, 1, Work())


if __name__ == "__main__":
    unittest.main()

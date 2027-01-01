import unittest

from decoder import Decoder
from line_edits import Family, compile_family


class DecoderTests(unittest.TestCase):
    def check_family(self, old, new, **kwargs):
        family = compile_family(old, new, **kwargs)
        decoder = Decoder(family)
        for x in range(decoder.count):
            output = family.materialize(x)
            self.assertEqual(decoder.decode(output), x)
            self.assertEqual(decoder.read_promised(output), x)
        return decoder

    def test_partial_lines_and_absence(self):
        a = {"x": b"x\na", "y": b"remove", "empty": b"", "same": b"same"}
        b = {"x": b"x\nab", "z": b"add", "same": b"same"}
        self.check_family(a, b, whole_files=True)
        self.check_family(a, b)
        self.check_family({}, {})

    def test_invalid_output(self):
        d = self.check_family({"x": b"a\nold"}, {"x": b"a\nnew"})
        for y in ({}, {"x": b""}, {"x": b"a\nold!"}, {"x": b"a\nnot"},
                  {"x": b"b\nold"}, {"x": b"a\nold", "extra": b"!"}):
            with self.assertRaises(ValueError):
                d.decode(y)

    def test_long_gap_and_popularity(self):
        for n in [5, 205]:
            a = b"a\n" * n + b"b\nx"
            b = b"a\n" * (n + 1) + b"b\ny"
            d = self.check_family({"x": a}, {"x": b})
            self.assertEqual(d.count, 4)

    def test_reject_ambiguous_untrusted_blocks(self):
        rows = [("f", -1, []), ("f", 1, [b"a\n"]), ("f", 0, [b"a\n"]),
                ("f", -2, []), ("f", 2, [b"a\n"])]
        f = Family(rows, [], [1, 1], (), 0)
        self.assertEqual(f.materialize(1), f.materialize(2))
        with self.assertRaises(ValueError):
            Decoder(f)
        with self.assertRaises(ValueError):
            Decoder(Family(rows[:1], [], [1], (), 0))


if __name__ == "__main__":
    unittest.main()

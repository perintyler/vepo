import unittest

from edits import plan


class PlanTests(unittest.TestCase):
    def test_exact_path_precedes_basename_and_edits_are_simultaneous(self):
        sources = {"f": "😀x", "dir/f": "x", "a/g": "abc"}
        self.assertEqual(
            plan(sources, [("f", "😀", "x"), ("g", "b", "y"), ("f", "x", "!")]),
            (("a/g", "ayc"), ("f", "x!")),
        )
        self.assertEqual(sources["f"], "😀x")
        self.assertEqual(plan(sources, []), ())

    def test_rejects_unknown_and_ambiguous_paths(self):
        sources = {"a/f": "abc", "b/f": "abc"}
        for path in ("f", "./a/f", "F", "missing"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                plan(sources, [(path, "a", "b")])

    def test_rejects_invalid_edits(self):
        cases = [
            ("aaaa", [("aaa", "x")]),
            ("abc", [("x", "a")]),
            ("abc", [("", "x")]),
            ("abc", [("b", "b")]),
            ("abc", [("b", "x"), ("b", "y")]),
            ("abc", [("ab", "x"), ("bc", "y")]),
            ("abc", [("a", "ab"), ("b", "")]),
        ]
        for source, edits in cases:
            with self.subTest(source=source, edits=edits), self.assertRaises(ValueError):
                plan({"file": source}, [("file", old, new) for old, new in edits])

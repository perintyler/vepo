import unittest

from C import plan


class PlanTests(unittest.TestCase):
    def test_adjacent_edits_use_original_text_and_sort_by_canonical_path(self):
        sources = {"z.txt": "xy", "dir/a.txt": "🙂xy", "untouched": "xy"}
        requests = [("z.txt", "x", "z"), ("a.txt", "y", ""), ("dir/a.txt", "x", "y")]
        self.assertEqual(plan(sources, requests), (("dir/a.txt", "🙂y"), ("z.txt", "zy")))
        self.assertEqual(sources, {"z.txt": "xy", "dir/a.txt": "🙂xy", "untouched": "xy"})
        self.assertEqual(
            requests,
            [("z.txt", "x", "z"), ("a.txt", "y", ""), ("dir/a.txt", "x", "y")],
        )

    def test_exact_path_takes_priority_over_ambiguous_basename(self):
        sources = {"name": "root", "a/name": "nested"}
        self.assertEqual(plan(sources, [("name", "root", "changed")]), (("name", "changed"),))

    def test_invalid_path_is_rejected(self):
        sources = {"src/a/name": "old", "src/b/name": "old", "src/Case": "old"}
        for path in ("name", "a/name", "./src/a/name", "case", "missing"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                plan(sources, [(path, "old", "new")])

    def test_invalid_edits_are_rejected(self):
        cases = (
            ("abc", [("", "new")]),
            ("abc", [("abc", "abc")]),
            ("abc", [("missing", "new")]),
            ("ababa", [("aba", "new")]),
            ("abc", [("ab", "x"), ("bc", "y")]),
            ("abc", [("ab", "x"), ("ab", "x")]),
            ("abb", [("a", "ab"), ("bb", "b")]),
        )
        for original, edits in cases:
            with self.subTest(original=original, edits=edits), self.assertRaises(ValueError):
                plan({"file": original}, [("file", old, new) for old, new in edits])

    def test_no_requests(self):
        self.assertEqual(plan({"file": "text"}, []), ())

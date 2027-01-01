import unittest

from C import plan


class PlanTests(unittest.TestCase):
    def test_simultaneous_adjacent_edits_and_sorting(self):
        self.assertEqual(
            plan({"z/f": "ab", "a/f": "😀xy"},
                 [("f", "x", "X"), ("z/f", "a", "A"), ("f", "y", "Y")]),
            (("a/f", "😀XY"), ("z/f", "Ab")),
        )

    def test_exact_path_precedes_basename(self):
        self.assertEqual(plan({"x": "abc", "d/x": "def"}, [("x", "a", "A")]),
                         (("x", "Abc"),))

    def test_overlapping_occurrences_are_rejected(self):
        with self.assertRaises(ValueError):
            plan({"f": "aaaa"}, [("f", "aa", "b")])

    def test_overlapping_requests_are_rejected(self):
        with self.assertRaises(ValueError):
            plan({"f": "abcd"}, [("f", "ab", "X"), ("f", "bc", "Y")])

    def test_path_resolution_and_edit_errors(self):
        cases = [
            ({"a/f": "x", "b/f": "y"}, [("f", "x", "z")]),
            ({"f": "x"}, [("missing", "x", "z")]),
            ({"f": "x"}, [("f", "", "z")]),
            ({"f": "x"}, [("f", "y", "z")]),
            ({"f": "x"}, [("f", "x", "x")]),
        ]
        for sources, requests in cases:
            with self.subTest(sources=sources, requests=requests):
                with self.assertRaises(ValueError):
                    plan(sources, requests)

    def test_duplicate_interval_and_final_noop_rejected(self):
        for requests in [
            [("f", "a", "x"), ("f", "a", "y")],
            [("f", "a", "b"), ("f", "b", "a")],
        ]:
            with self.subTest(requests=requests), self.assertRaises(ValueError):
                plan({"f": "ab"}, requests)

    def test_empty_requests(self):
        self.assertEqual(plan({"f": "text"}, []), ())


if __name__ == "__main__":
    unittest.main()

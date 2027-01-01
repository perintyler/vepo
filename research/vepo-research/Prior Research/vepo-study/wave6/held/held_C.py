import itertools
import unittest

from C import plan


def oracle(sources, requests):
    edits = {}
    for path, old, new in requests:
        if path not in sources:
            matches = [
                key for key in sources
                if "/" not in path and key.split("/")[-1] == path
            ]
            if len(matches) != 1:
                raise ValueError
            path = matches[0]
        if not old or old == new:
            raise ValueError
        original = sources[path]
        starts = [
            index for index in range(len(original))
            if original.startswith(old, index)
        ]
        if len(starts) != 1:
            raise ValueError
        edits.setdefault(path, []).append((starts[0], len(old), new))

    result = []
    for path, changes in sorted(edits.items()):
        starts = {}
        covered = set()
        for start, length, new in changes:
            positions = set(range(start, start + length))
            if positions & covered:
                raise ValueError
            covered.update(positions)
            starts[start] = new
        original = sources[path]
        edited = "".join(
            starts.get(index, "" if index in covered else character)
            for index, character in enumerate(original)
        )
        if edited == original:
            raise ValueError
        result.append((path, edited))
    return tuple(result)


class PlanTests(unittest.TestCase):
    def test_empty_and_sorted_touched_paths(self):
        self.assertEqual(plan({}, []), ())
        sources = {
            "z/main.py": "early late",
            "Middle/a.py": "ç\r\n",
            "a.py": "A!",
            "unused.py": "leave alone",
        }
        requests = [
            ("main.py", "late", "second"),
            ("Middle/a.py", "ç\r\n", "e\u0301\n"),
            ("a.py", "A", "first"),
            ("z/main.py", "early", "one"),
        ]
        source_snapshot = sources.copy()
        request_snapshot = requests[:]
        expected = (
            ("Middle/a.py", "e\u0301\n"),
            ("a.py", "first!"),
            ("z/main.py", "one second"),
        )
        self.assertEqual(plan(sources, requests), expected)
        self.assertEqual(sources, source_snapshot)
        self.assertEqual(requests, request_snapshot)

    def test_path_resolution(self):
        sources = {
            "a.py": "root",
            "src/a.py": "src",
            "lib/a.py": "lib",
            "src/deep/unique.py": "unique",
            "src/Unique.py": "upper",
        }
        self.assertEqual(plan(sources, [("a.py", "root", "R")]), (("a.py", "R"),))
        self.assertEqual(
            plan(sources, [("Unique.py", "upper", "U"), ("unique.py", "unique", "L")]),
            (("src/Unique.py", "U"), ("src/deep/unique.py", "L")),
        )
        cases = [
            (sources, "./a.py", "root"),
            (sources, "src/../a.py", "root"),
            (sources, "src//a.py", "src"),
            (sources, "/src/a.py", "src"),
            (sources, "deep/unique.py", "unique"),
            (sources, "UNIQUE.py", "upper"),
            (sources, "missing.py", "root"),
            ({"src/a.py": "src", "lib/a.py": "lib"}, "a.py", "src"),
        ]
        for files, path, old in cases:
            with self.subTest(path=path), self.assertRaises(ValueError):
                plan(files, [(path, old, "ok")])

    def test_edits_use_original_and_allow_adjacency(self):
        sources = {"dir/file": "ABC"}
        self.assertEqual(
            plan(sources, [("dir/file", "B", "Z"), ("file", "A", "BB"), ("file", "C", "")]),
            (("dir/file", "BBZ"),),
        )
        with self.assertRaises(ValueError):
            plan(sources, [("file", "A", "X"), ("file", "X", "Y")])
        with self.assertRaises(ValueError):
            plan(sources, [("file", "A", "BC"), ("file", "BC", "Z"), ("file", "Z", "X")])

    def test_rejections_preserve_arguments(self):
        cases = [
            ("aaa", [("f", "aa", "X")]),
            ("ab-ab", [("f", "ab", "X")]),
            ("abc", [("f", "", "X")]),
            ("abc", [("f", "z", "X")]),
            ("abc", [("f", "a", "a"), ("f", "b", "B")]),
            ("abc", [("f", "ab", "X"), ("f", "bc", "Y")]),
            ("abc", [("f", "abc", "X"), ("f", "b", "Y")]),
            ("abc", [("f", "a", "A"), ("dir/f", "a", "A")]),
            ("ab", [("f", "a", "ab"), ("f", "b", "")]),
        ]
        for original, requests in cases:
            sources = {"dir/f": original}
            request_snapshot = requests[:]
            with self.subTest(original=original, requests=requests):
                with self.assertRaises(ValueError):
                    plan(sources, requests)
                self.assertEqual(sources, {"dir/f": original})
                self.assertEqual(requests, request_snapshot)

        with self.assertRaises(ValueError):
            plan(
                {"a": "ab", "b": "c"},
                [("a", "a", "ab"), ("b", "c", "C"), ("a", "b", "")],
            )

    def test_exhaustive_small_edits(self):
        old_choices = ("", "a", "b", "aa", "ab", "ba", "bb")
        new_choices = ("", "a", "b", "aa")
        candidates = list(itertools.product(("file",), old_choices, new_choices))
        request_lists = [
            list(edits)
            for count in range(3)
            for edits in itertools.product(candidates, repeat=count)
        ]
        for length in range(6):
            for letters in itertools.product("ab", repeat=length):
                original = "".join(letters)
                sources = {"dir/file": original}
                for requests in request_lists:
                    try:
                        expected = oracle(sources, requests)
                    except ValueError:
                        with self.assertRaises(ValueError, msg=(original, requests)):
                            plan(sources, requests)
                    else:
                        self.assertEqual(plan(sources, requests), expected, (original, requests))

    def test_many_edits_and_basename_resolutions(self):
        tokens = [f"<{index:05}>" for index in range(5000)]
        sources = {f"dir-{index % 11}/file-{index}": "<old>" for index in range(5000)}
        sources["bulk/file"] = "|".join(tokens)
        requests = [(f"file-{index}", "<old>", str(index)) for index in reversed(range(5000))]
        requests.extend(("file", token, "*") for token in reversed(tokens))
        expected = sorted(
            [(f"dir-{index % 11}/file-{index}", str(index)) for index in range(5000)]
            + [("bulk/file", "|".join("*" for _ in tokens))]
        )
        self.assertEqual(plan(sources, requests), tuple(expected))


if __name__ == "__main__":
    unittest.main()

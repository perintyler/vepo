import copy
import json
import subprocess
import unittest
from unittest.mock import patch

from context_edit import apply, excerpts, packet, prepare, read, suggest


PIN = "a" * 64
CURRENT = "b" * 64


class ContextEditTests(unittest.TestCase):
    def test_declaration_uses_only_first_two_physical_lines(self):
        source = "#!python\r# comment\r# coding: latin-1\rentry = 'é'\r"
        compile(source.encode(), "sample.py", "exec")
        self.assertEqual(excerpts(source, ["entry"], 0)[0][2], "entry = 'é'\r")

    def setUp(self):
        self.reads = {}
        self.ref_id = PIN
        self.edit_calls = []
        env = patch.dict("os.environ", {"VEPO_BIN": "mock-vepo"})
        subprocess_call = patch("context_edit.subprocess.check_output", side_effect=self.vepo)
        env.start()
        self.cli = subprocess_call.start()
        self.addCleanup(env.stop)
        self.addCleanup(subprocess_call.stop)

    def add_file(self, path, content, *, pin=PIN, executable=False):
        self.reads[pin, path] = {
            "delta_id": pin,
            "path": path,
            "content": content,
            "executable": executable,
        }

    def vepo(self, argv, *, input):
        self.assertEqual(argv[0], "mock-vepo")
        if argv[1] == "syntax":
            self.assertEqual(argv[2:4], ["--json", "--delta"])
            row = {"delta_id": argv[4], "status": "clean",
                   "files": [{"path": path, "issue": None, "digest": "c" * 64}
                             for path in argv[5:]]}
            return json.dumps({"results": [row]}).encode()
        if argv[1] == "read":
            _, _, pin, path, output = argv
            self.assertIsNone(input)
            self.assertEqual(output, "--json")
            return json.dumps(self.reads[pin, path]).encode()
        self.assertEqual(argv, [
            "mock-vepo", "edit", "reviewed", "--expected-delta-id", PIN, "--batch", "-",
        ])
        self.edit_calls.append(json.loads(input))
        if self.ref_id != PIN:
            raise subprocess.CalledProcessError(1, argv, stderr=b"STALE_READ")
        return b"Updated reviewed"

    def test_read_checks_delta_path_and_pin_before_use(self):
        self.add_file("entry.py", "entry = 1\n")
        for invalid in ("a" * 63, "A" * 64, "ref", None):
            with self.subTest(pin=invalid), self.assertRaises(ValueError):
                read(invalid, "entry.py")
        for invalid in ("../entry.py", "x//entry.py", "/entry.py", "x\\entry.py", "entry.txt"):
            with self.subTest(path=invalid), self.assertRaises(ValueError):
                read(PIN, invalid)
        self.cli.assert_not_called()
        for key, bad in (("delta_id", CURRENT), ("path", "different.py")):
            original = self.reads[PIN, "entry.py"].copy()
            self.reads[PIN, "entry.py"][key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                read(PIN, "entry.py")
            self.reads[PIN, "entry.py"] = original

    def test_prepare_revalidates_serialized_packet_and_rejects_tampering(self):
        self.add_file("entry.py", "entry = 1\nhidden = 2\n")
        requests = [("entry.py", "entry = 1", "entry = 4")]
        original = json.loads(json.dumps(packet(PIN, {"entry.py": ["entry"]}, 0)))
        self.assertEqual(prepare(original, requests), [{
            "path": "entry.py", "expected_digest": "c" * 64, "content": "entry = 4\nhidden = 2\n",
        }])
        for field, bad in enumerate((1, 11, "hidden = 2\n")):
            tampered = copy.deepcopy(original)
            tampered["windows"]["entry.py"][0][field] = bad
            with self.subTest(field=field), self.assertRaises(ValueError):
                apply("reviewed", tampered, requests)
        self.assertEqual(self.edit_calls, [])

    def test_gaps_and_hidden_duplicates_bound_scope(self):
        source = "first = 1\nhidden = 2\nlast = 3\n"
        self.add_file("pkg/entry.py", source)
        bundle = packet(PIN, {"pkg/entry.py": ["first", "last"]}, 0)
        self.assertEqual(bundle["windows"]["pkg/entry.py"], (
            (0, 10, "first = 1\n"), (21, 30, "last = 3\n"),
        ))
        for old in ("hidden = 2", source):
            with self.subTest(old=old), self.assertRaisesRegex(ValueError, "visible"):
                prepare(bundle, [("entry.py", old, "value = 8\n")])

        source = "shown = 'unique'\nhidden = 'unique'\n"
        self.add_file("duplicate.py", source)
        bundle = packet(PIN, {"duplicate.py": ["shown"]}, 0)
        with self.assertRaises(ValueError):
            prepare(bundle, [("duplicate.py", "unique", "updated")])

    def test_overhead_can_deliberately_expose_a_gap_at_the_cost_tie(self):
        source = "first = 1\nhidden = 2\nlast = 3\n"
        self.add_file("entry.py", source)
        bundle = packet(PIN, {"entry.py": ["first", "last"]}, len("hidden = 2\n"))
        self.assertEqual(bundle["windows"]["entry.py"], ((0, len(source), source),))
        self.assertEqual(prepare(bundle, [("entry.py", "hidden = 2", "hidden = 4")]), [
            {"path": "entry.py", "expected_digest": "c" * 64, "content": source.replace("hidden = 2", "hidden = 4")},
        ])

    def test_scope_rejects_ambiguous_basename_and_paths_outside_packet(self):
        for path in ("left/entry.py", "right/entry.py", "outside.py"):
            self.add_file(path, "entry = 1\n")
        bundle = packet(PIN, {"left/entry.py": ["entry"], "right/entry.py": ["entry"]})
        for path in ("entry.py", "outside.py", "./left/entry.py"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                apply("reviewed", bundle, [(path, "entry = 1", "entry = 2")])
        self.assertEqual(self.edit_calls, [])
        self.assertEqual(prepare(bundle, [("left/entry.py", "entry = 1", "entry = 2")]), [
            {"path": "left/entry.py", "expected_digest": "c" * 64, "content": "entry = 2\n"},
        ])

    def test_invalid_python_in_any_file_prevents_the_entire_edit_command(self):
        self.add_file("first.py", "first = 1\n")
        self.add_file("second.py", "second = 2\n")
        bundle = packet(PIN, {"first.py": ["first"], "second.py": ["second"]})
        with self.assertRaises(SyntaxError):
            apply("reviewed", bundle, [
                ("first.py", "first = 1", "first = 2"),
                ("second.py", "second = 2", "return 2"),
            ])
        self.assertEqual(self.edit_calls, [])

    def test_apply_sends_one_guarded_batch_for_both_modes(self):
        self.add_file("bin/entry.py", "#!/usr/bin/env python3\r\nentry = 'é'\r\n", executable=True)
        self.add_file("other.py", "other = 3\n")
        bundle = packet(PIN, {"other.py": ["other"], "bin/entry.py": ["entry"]})
        requests = [("other.py", "3", "4"), ("entry.py", "entry = 'é'", "entry = '😀'")]
        expected = [
            {"path": "bin/entry.py", "expected_digest": "c" * 64, "content": "#!/usr/bin/env python3\r\nentry = '😀'\r\n"},
            {"path": "other.py", "expected_digest": "c" * 64, "content": "other = 4\n"},
        ]
        self.assertEqual(apply("reviewed", bundle, requests), b"Updated reviewed")
        self.assertEqual(self.edit_calls, [expected])

    def test_stale_command_is_neither_retried_nor_rebased(self):
        self.add_file("entry.py", "entry = 1\n")
        bundle = packet(PIN, {"entry.py": ["entry"]})
        self.ref_id = CURRENT
        requests = [("entry.py", "entry = 1", "entry = 2")]
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            apply("reviewed", bundle, requests)
        self.assertEqual(failure.exception.stderr, b"STALE_READ")
        self.assertEqual(len(self.edit_calls), 1)
        self.assertEqual(self.cli.call_count, 5)
        self.assertEqual(self.ref_id, CURRENT)

    def test_suggest_returns_character_ranges_and_never_writes(self):
        source = "first = 1\r\n# é\r\nlast = 2\r\n"
        self.add_file("entry.py", source)
        self.add_file("entry.py", "# 😀\r\n" + source, pin=CURRENT)
        bundle = packet(PIN, {"entry.py": ["first", "last"]}, 0)
        shift = len("# 😀\r\n")
        self.assertEqual(suggest(bundle, CURRENT), {
            "original": PIN,
            "current": CURRENT,
            "suggested_ranges": {"entry.py": tuple(
                (start + shift, end + shift) for start, end, _ in bundle["windows"]["entry.py"]
            )},
        })
        anchor = "first = 1\r\n"
        self.add_file("entry.py", anchor + source, pin=CURRENT)
        with self.assertRaises(ValueError):
            suggest(bundle, CURRENT)
        self.assertEqual(self.edit_calls, [])

    def test_packet_requires_integer_character_ranges(self):
        self.add_file("entry.py", "entry = 1\n")
        bundle = json.loads(json.dumps(packet(PIN, {"entry.py": ["entry"]})))
        bundle["windows"]["entry.py"][0][0] = False
        bundle["windows"]["entry.py"][0][1] = 10.0
        with self.assertRaises(ValueError):
            prepare(bundle, [("entry.py", "entry = 1", "entry = 2")])

    def test_write_validation_uses_actual_utf8_bytes(self):
        self.add_file("entry.py", "# coding: ascii\nentry = 'x'\n")
        bundle = packet(PIN, {"entry.py": ["entry"]})
        with self.assertRaises((SyntaxError, ValueError)):
            apply("reviewed", bundle, [("entry.py", "'x'", "'é'")])
        self.assertEqual(self.edit_calls, [])

    def test_utf8_bom_source_can_be_read_and_preserved(self):
        self.add_file("entry.py", "\ufeffentry = 1\n")
        bundle = packet(PIN, {"entry.py": ["entry"]}, 0)
        self.assertEqual(prepare(bundle, [("entry.py", "entry = 1", "entry = 2")]), [
            {"path": "entry.py", "expected_digest": "c" * 64, "content": "\ufeffentry = 2\n"},
        ])

    def test_multiline_decorator_opening_is_in_excerpt(self):
        source = "@(\n    decorator\n)\ndef entry():\n    pass\n"
        self.add_file("entry.py", source)
        bundle = packet(PIN, {"entry.py": ["entry"]}, 0)
        self.assertEqual(bundle["windows"]["entry.py"], ((0, len(source), source),))

    def test_extra_splitlines_separator_does_not_grant_whole_file_scope(self):
        self.add_file("entry.py", "entry = 1\n# \u2028 separator\nhidden = 2\n")
        bundle = packet(PIN, {"entry.py": ["entry"]}, 0)
        self.assertEqual(bundle["windows"]["entry.py"], ((0, 10, "entry = 1\n"),))
        with self.assertRaises(ValueError):
            prepare(bundle, [("entry.py", "hidden = 2", "hidden = 4")])


if __name__ == "__main__":
    unittest.main()

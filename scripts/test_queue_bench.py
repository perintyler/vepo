"""Tests of the queue benchmark's selection, isolation and accounting rules."""

import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import queue_bench as bench
import queue_report as report
import queue_verify as verifier


class Search(unittest.TestCase):
    def test_budget_and_immutable_order(self):
        source = "PCXYAB"
        trials = list(bench.candidates(source, "AB", 21))
        self.assertEqual(len(trials), 21)
        self.assertEqual(trials.index("PCAB") + 1, 16)
        self.assertTrue(all(len(x) > 2 for x in trials))
        self.assertEqual(list(bench.candidates(source, "PCXYA", 21)), [])
        self.assertEqual(list(bench.candidates(source, "", 1)), ["CXYAB"])

    def test_confirm_and_replay_are_charged(self):
        b = bench.Batch.__new__(bench.Batch)
        b.labels = "PXCa"
        b.command = ["test"]
        b.ids = {k: "id-" + k for k in b.labels}
        output = json.dumps({"accepted": ["id-a"], "landed_oid": None, "solo_failures": {}})
        with (
            patch.object(b, "vepo", return_value=(3, output)) as queue,
            patch.object(b, "verify", side_effect=[False, False, True, True]) as checks,
        ):
            self.assertEqual(b.queue(True), "PCa")
            self.assertEqual(b.authoritative, "a")
            self.assertEqual(
                [c.args[0] for c in checks.call_args_list], ["PXCa", "XCa", "PCa", "PCa"]
            )
            self.assertNotIn("--land", queue.call_args.args)
        with (
            patch.object(b, "vepo", return_value=(3, output)),
            patch.object(b, "verify", return_value=True),
            self.assertRaisesRegex(RuntimeError, "did not reproduce"),
        ):
            b.queue(True)

    def test_flake_votes_and_audit(self):
        with tempfile.TemporaryDirectory() as d:
            spec = Path(d) / "trial.json"
            spec.write_text(json.dumps({"case": "flake4", "labels": "abcd", "round": 0}))
            with (
                patch.object(verifier, "time") as clock,
                patch.object(verifier, "identify", return_value="abcd"),
                patch.object(
                    verifier, "execute", side_effect=lambda _, inject: (not inject, "example")
                ),
            ):
                # Give the ledger both zero and fractional durations on every platform.
                clock.monotonic.side_effect = [0, 0, 1, 1.25, 2, 2, 3, 3.25, 4, 4, 5, 5.25]
                self.assertEqual(verifier.main(spec), 0)
                self.assertEqual(verifier.main(spec), 0)
            events = [json.loads(r) for r in spec.with_suffix(".jsonl").read_text().splitlines()]
            self.assertEqual([e["pass"] for e in events], [False, True, True, True, True, False])
            self.assertEqual([e["seconds"] for e in events], [0, 0.25] * 3)
            record = {
                "case": "flake4",
                "method": "bisect",
                "labels": "abcd",
                "selected": "abcd",
                "checks": 3,
                "total": 6,
                "runs": events,
                "trial": 0,
                "ok": True,
                "select_s": 1,
                "wall_s": 2,
            }
            report.validate(record)
            events[0]["pass"] = True
            with self.assertRaises(ValueError):
                report.validate(record)

    def test_unexpected_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a").write_text("0")
            spec = {
                "base": verifier.manifest(root),
                "edits": {"A": ["a", verifier.digest(b"1")]},
                "case": "fixture6",
            }
            with patch.object(Path, "cwd", return_value=root):
                self.assertEqual(verifier.identify(spec), "")
                (root / "a").write_text("1")
                self.assertEqual(verifier.identify(spec), "A")
                (root / "a").write_text("2")
                with self.assertRaises(ValueError):
                    verifier.identify(spec)

    def test_modes_and_link_replacements_are_not_content_edits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target"
            target.write_bytes(b"1")
            patch_path = root / "a"
            patch_path.write_bytes(b"0")
            patch_path.chmod(0o755)
            spec = {
                "base": verifier.manifest(root),
                "edits": {"A": ["a", verifier.digest(b"1")]},
                "case": "fixture6",
            }
            with patch.object(Path, "cwd", return_value=root):
                patch_path.write_bytes(b"1")
                self.assertEqual(verifier.identify(spec), "A")
                patch_path.chmod(0o644)
                with self.assertRaisesRegex(ValueError, "unexpected tree"):
                    verifier.identify(spec)
                patch_path.unlink()
                patch_path.symlink_to("target")
                with self.assertRaisesRegex(ValueError, "unexpected tree"):
                    verifier.identify(spec)

    def test_records_link_bytes_without_following_directories_or_broken_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "loop").symlink_to(".")
            (root / "missing").symlink_to("not-found")
            self.assertEqual(verifier.manifest(root), {
                "loop": "120000:" + verifier.digest(b"."),
                "missing": "120000:" + verifier.digest(b"not-found"),
            })

    def test_includes_hidden_and_unexpected_paths_in_jinja_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path in (".git/config", ".vepo/index", "tests/__pycache__/test.pyc"):
                (root / path).parent.mkdir(parents=True)
                (root / path).write_text("ignored")
            self.assertEqual(verifier.manifest(root), {})
            spec = {"case": "clean4", "base": {}, "edits": {}}
            with patch.object(Path, "cwd", return_value=root):
                for path in (
                    ".vepo-slot-notes", "tests/.hidden/file", "unexpected.py", "tests/__pycache__/source.py"
                ):
                    with self.subTest(path=path):
                        (root / path).parent.mkdir(parents=True, exist_ok=True)
                        (root / path).write_text("unexpected")
                        with self.assertRaisesRegex(ValueError, "unexpected tree"):
                            verifier.identify(spec)
                        (root / path).unlink()

    def test_passing_suite_cannot_change_mode_during_verification(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            entry = root / "check.py"
            entry.write_text("ok")
            entry.chmod(0o644)
            path = root.parent / "fixture.json"
            path.write_text(json.dumps({
                "base": verifier.manifest(root), "case": "fixture6", "edits": {},
            }))

            def passing_check(*args):
                entry.chmod(0o755)
                return True, "fixture"

            with (
                patch.object(Path, "cwd", return_value=root),
                patch.object(verifier, "execute", side_effect=passing_check),
                self.assertRaisesRegex(ValueError, "unexpected tree"),
            ):
                verifier.main(path)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX FIFO")
    def test_unsupported_leaf_rejected_without_reading(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            os.mkfifo(root / "pipe")
            with self.assertRaisesRegex(ValueError, "unsupported tree entry"):
                verifier.manifest(root)

    def test_missing_audit_and_failed_audit(self):
        row = {
            "case": "single4",
            "method": "queue",
            "labels": "abXc",
            "selected": "abc",
            "accepted": "abc",
            "runs": [
                {"set": s, "pass": ok, "seconds": 1}
                for s, ok in [("abXc", False), ("abc", True), ("abc", True)]
            ],
            "checks": 2,
            "total": 3,
            "ok": True,
            "select_s": 2,
            "wall_s": 3,
        }
        report.validate(row)
        row["runs"][-1]["pass"] = False
        with self.assertRaises(ValueError):
            report.validate(row)
        row["ok"] = False
        report.validate(row)
        row["runs"].pop()
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_refuse_noise_and_partial_matrix(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "runs.jsonl").write_text("")
            for noisy in (True, False):
                (root / "load.json").write_text(json.dumps({"noisy": noisy}))
                with self.assertRaises(ValueError):
                    report.load(root)


def clean_row():
    labels = report.CASES["clean4"]
    return {
        "case": "clean4",
        "selected": labels,
        "labels": labels,
        "method": "queue",
        "accepted": labels,
        "checks": 1,
        "total": 2,
        "select_s": 1,
        "wall_s": 2,
        "ok": True,
        "runs": [{"set": labels, "pass": True, "seconds": 1} for _ in range(2)],
    }


class QueueReportTests(unittest.TestCase):
    def test_wall_time_must_exceed_selection_time(self):
        row = clean_row()
        row["wall_s"] = row["select_s"]
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_audit_cannot_supply_the_only_success(self):
        row = clean_row()
        row["runs"][0]["pass"] = False
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_flake_schedule_shifts_with_trial_and_requires_complete_batches(self):
        labels = report.CASES["flake4"]
        row = dict(clean_row(), case="flake4", selected=labels, labels=labels,
                   accepted=labels, trial=1, checks=3, total=6)
        row["runs"] = [
            {"set": labels, "pass": i != 4, "injected": i == 4, "seconds": 1}
            for i in range(6)
        ]
        report.validate(row)
        # The next observation is on schedule but cannot complete a batch of three.
        row["runs"].append(dict(row["runs"][-1]))
        row.update(checks=4, total=7)
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_legacy_row_and_large_json_integers(self):
        row = clean_row()
        report.validate(row)
        row.update(select_s=10**500, wall_s=10**500 + 1)
        row["runs"][0]["seconds"] = 10**500
        report.validate(row)

    def test_timing_fields_require_finite_numbers(self):
        for key in ("select_s", "wall_s", "seconds"):
            for value in (True, "1", None, float("nan"), float("inf"), float("-inf")):
                with self.subTest(key=key, value=value):
                    row = clean_row()
                    target = row["runs"][0] if key == "seconds" else row
                    target[key] = value
                    with self.assertRaises(ValueError):
                        report.validate(row)

    def test_missing_required_fields(self):
        for key in clean_row():
            with self.subTest(key=key):
                row = clean_row()
                del row[key]
                with self.assertRaises(ValueError):
                    report.validate(row)
        for key in ("set", "pass", "seconds"):
            with self.subTest(key=key):
                row = clean_row()
                del row["runs"][0][key]
                with self.assertRaises(ValueError):
                    report.validate(row)

    def test_invalid_runs(self):
        for runs in (None, 2, [None, None], [{"set": 0}, {}]):
            with self.subTest(runs=runs), self.assertRaises(ValueError):
                report.validate(dict(clean_row(), runs=runs))

    def test_typed_fields(self):
        for key, value in (
            ("checks", True), ("checks", 1.0), ("total", 2.0), ("ok", 1),
            ("trial", -1), ("trial", True), ("trial", 0.0),
        ):
            with self.subTest(key=key, value=value):
                row = clean_row()
                row[key] = value
                with self.assertRaises(ValueError):
                    report.validate(row)
        row = clean_row()
        row["runs"][0]["injected"] = 0
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_flake_requires_injected_and_trial(self):
        labels = report.CASES["flake4"]
        row = clean_row()
        row.update(case="flake4", selected=labels, labels=labels, accepted=labels, trial=0, checks=3, total=6)
        row["runs"] = [
            {"set": labels, "pass": i % 5 != 0, "injected": i % 5 == 0, "seconds": 1}
            for i in range(6)
        ]
        report.validate(row)
        for key in ("trial", "injected"):
            with self.subTest(key=key):
                malformed = copy.deepcopy(row)
                del (malformed if key == "trial" else malformed["runs"][0])[key]
                with self.assertRaises(ValueError):
                    report.validate(malformed)

    def test_load_requires_queue_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "load.json").write_text(json.dumps({"noisy": False}))
            for method, missing in (("queue", "strict_exit"), ("rescue", "strict_exit"),
                                    ("rescue", "accepted"), ([], None)):
                row = dict(clean_row(), trial=0, method=method, strict_exit=0)
                if missing:
                    del row[missing]
                (path / "runs.jsonl").write_text(json.dumps(row))
                with self.subTest(method=method, missing=missing):
                    with self.assertRaisesRegex(ValueError, "metadata" if missing else "method"):
                        report.load(path)

    def test_load_requires_trial_on_every_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "load.json").write_text(json.dumps({"noisy": False}))
            for item in (clean_row(), None, 5, False, [], "trial"):
                (path / "runs.jsonl").write_text(json.dumps(item) + "\n")
                with self.subTest(item=item), self.assertRaisesRegex(ValueError, "trial"):
                    report.load(path)


if __name__ == "__main__":
    unittest.main()

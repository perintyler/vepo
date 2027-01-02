"""Tests of `queue_land.queue_then_land`: which vepo commands it runs, in what order, and what
it reports. No vepo binary is needed; the command runner is replaced by a script of replies."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import queue_land

REPO = Path("/repo")
HEAD = "1111111111111111111111111111111111111111"
BRANCH = "refs/heads/main"
COMMIT = "2222222222222222222222222222222222222222"


A, B, C, CANDIDATE = [char * 64 for char in "abcd"]


def queue_reply(accepted, rc=0, pinned_head=HEAD, **extra):
    report = {"accepted": accepted, "pinned_head": pinned_head, "pinned_branch": BRANCH,
              "accepted_delta_ids": [name * 64 for name in (accepted or [])], **extra}
    return (rc, json.dumps(report), "", 10.0)


LANDED = (0, json.dumps({"commit_oid": COMMIT}), "", 4.0)


def composed(pins, **extra):
    report = {"delta_id": CANDIDATE, "pinned_delta_ids": pins, "base_oid": HEAD, "clean": True, **extra}
    return (0, json.dumps(report), "", 2.0)


class Runner:
    """Stands in for `queue_land._run`: hands out `replies` in order and records each argv."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []

    def __call__(self, argv, repo, env):
        self.calls.append([str(a) for a in argv])
        if not self.replies:
            raise AssertionError(f"unexpected command: {argv}")
        return self.replies.pop(0)

    def run(self, deltas, **kwargs):
        with patch.object(queue_land, "_run", self):
            result = queue_land.queue_then_land("vepo", deltas, ["sh", "test.sh"], REPO, {}, **kwargs)
        assert not self.replies, f"commands not run: {len(self.replies)}"
        return result


class QueueThenLand(unittest.TestCase):
    def test_never_calls_queue_with_land(self):
        runner = Runner(queue_reply(["a", "b"]), composed([A, B]), LANDED)
        runner.run(["a", "b"], strict=True, include_new=True)
        queue = runner.calls[0]
        self.assertEqual(queue, ["vepo", "queue", "--json", "--strict", "a", "b", "--", "sh", "test.sh"])
        for flag in ("--land", "--delete", "-m"):
            self.assertNotIn(flag, queue[: queue.index("--")])

    def test_jobs_only_limits_queue_workers(self):
        runner = Runner(queue_reply(["a", "b"]), composed([A, B]), LANDED)
        runner.run(["a", "b"], strict=True, jobs=2)
        self.assertEqual(
            runner.calls[0],
            ["vepo", "queue", "--json", "--strict", "--jobs", "2", "a", "b", "--", "sh", "test.sh"],
        )
        for call in runner.calls[1:]:
            self.assertNotIn("--jobs", call)

    def test_expected_pins_cover_rejected_inputs_and_ordered_selection(self):
        expected = {"a": A, "b": B, "c": C}
        runner = Runner(queue_reply(["a", "c"], solo_failed=["b"], input_delta_ids=expected),
                        composed([A, C]), LANDED)
        res = runner.run(["a", "b", "c"], expected_pins=expected)
        self.assertEqual((res.rc, res.landed_oid), (0, COMMIT))
        for reply in (
            queue_reply(["a", "c"]),
            queue_reply(["a", "c"], input_delta_ids={"a": A, "c": C}),
            queue_reply(["a", "c"], input_delta_ids={**expected, "b": A}),
            queue_reply(["a", "c"], input_delta_ids={**expected, "x": A}),
            queue_reply(["a", "c"], input_delta_ids=expected, accepted_delta_ids=[C, A]),
            queue_reply(["c", "a"], input_delta_ids=expected, accepted_delta_ids=[C, A]),
            queue_reply(["a"], input_delta_ids=expected, accepted_delta_ids=[B]),
            queue_reply([], input_delta_ids={**expected, "b": C}),
        ):
            runner = Runner(reply)
            res = runner.run(["a", "b", "c"], expected_pins=expected)
            self.assertEqual((res.rc, res.stage, res.landed_oid), (1, "queue", None))
            self.assertEqual(len(runner.calls), 1)

    def test_expected_pins_must_name_every_input_with_a_full_id(self):
        for expected in ({"a": A}, {"a": A, "b": B[:12]}):
            runner = Runner(queue_reply(["a"], input_delta_ids=expected))
            res = runner.run(["a", "b"], expected_pins=expected)
            self.assertEqual((res.rc, res.stage), (1, "queue"))

    def test_expected_solo_exits_allow_only_structural_conflicts(self):
        runner = Runner(queue_reply(["a"], solo_failed=["b"], solo_failures={"b": {"exit_code": 23}},
                                    incompatible=[{"delta": "c", "exit_code": None}]), LANDED)
        res = runner.run(["a", "b", "c"], expected_solo_exits={"b": 23})
        self.assertEqual((res.rc, res.landed_oid), (0, COMMIT))
        runner = Runner(queue_reply(["a"], solo_failed=[], solo_failures={}, incompatible=[]), LANDED)
        self.assertEqual(runner.run(["a"], expected_solo_exits={}).landed_oid, COMMIT)

    def test_bad_solo_exits_and_incomplete_partitions_stop_before_compose(self):
        conflict = {"delta": "d", "exit_code": None}
        valid = dict(solo_failed=["b"], solo_failures={"b": {"exit_code": 23}}, incompatible=[conflict])
        for changes in (
            {"solo_failed": ["d"]}, {"solo_failed": ["b", "b"]}, {"solo_failed": None},
            {"solo_failures": {}}, {"solo_failures": {"b": {"exit_code": 23}, "d": {}}},
            {"solo_failures": {"b": None}}, {"solo_failures": {"b": {}}},
            {"solo_failures": {"b": {"exit_code": 1}}}, {"solo_failures": {"b": {"exit_code": 23.0}}},
            {"incompatible": None}, {"incompatible": []}, {"incompatible": [conflict, conflict]},
            {"incompatible": [{"delta": "x", "exit_code": None}]},
            {"incompatible": [{"delta": "a", "exit_code": None}]},
            {"incompatible": [{"delta": "b", "exit_code": None}]},
            {"incompatible": [{"delta": "d"}]}, {"incompatible": [{"delta": "d", "exit_code": 2}]},
            {"incompatible": [None]},
        ):
            with self.subTest(changes=changes):
                runner = Runner(queue_reply(["a", "c"], **{**valid, **changes}))
                res = runner.run(["a", "b", "c", "d"], expected_solo_exits={"b": 23})
                self.assertEqual((res.rc, res.stage, res.landed_oid), (1, "queue", None))
                self.assertIn("unexpected queue outcomes", res.stderr)
                self.assertEqual(len(runner.calls), 1)

    def test_empty_selection_still_requires_expected_failures(self):
        runner = Runner(queue_reply([], solo_failed=[], solo_failures={}, incompatible=[]))
        res = runner.run(["a"], expected_solo_exits={"a": 23})
        self.assertEqual((res.rc, res.stage), (1, "queue"))

    def test_one_accepted_delta_lands_directly(self):
        runner = Runner(queue_reply(["a"], solo_failed=["b"]), LANDED)
        res = runner.run(["a", "b"])
        self.assertEqual(
            runner.calls[1],
            ["vepo", "land", A, "--json", "-m", queue_land.DEFAULT_MESSAGE, "--expected-head", HEAD,
             "--expected-branch", BRANCH, "--expected-delta-id", A],
        )
        self.assertEqual((res.rc, res.stage, res.accepted, res.landed_oid), (0, "land", ["a"], COMMIT))
        self.assertEqual(res.report["solo_failed"], ["b"])
        self.assertEqual((res.queue_ms, res.land_ms, res.total_ms), (10.0, 4.0, 14.0))
        self.assertFalse(res.publication_verified)
        self.assertFalse(res.summary()["publication_verified"])

    def test_land_uses_the_accepted_revision_and_leaves_moving_names_alone(self):
        # The accepted name "a" could already point elsewhere before queue returns.
        runner = Runner(queue_reply(["a"], accepted_delta_ids=[B]), LANDED)
        res = runner.run(["a"], include_new=True, message="msg")
        self.assertEqual(
            runner.calls[1],
            ["vepo", "land", B, "--json", "-m", "msg", "--expected-head", HEAD,
             "--expected-branch", BRANCH, "--expected-delta-id", B, "--include-new"],
        )
        self.assertEqual(res.candidate_id, B)

    def test_several_accepted_deltas_are_composed_then_landed_without_creating_or_deleting_refs(self):
        runner = Runner(queue_reply(["a", "c"]), composed([A, C]), LANDED)
        res = runner.run(["a", "b", "c"])
        self.assertEqual(runner.calls[1], ["vepo", "compose", A, C, "--json", "--fail-on-conflict"])
        self.assertEqual(
            runner.calls[2],
            ["vepo", "land", CANDIDATE, "--json", "-m", queue_land.DEFAULT_MESSAGE, "--expected-head", HEAD,
             "--expected-branch", BRANCH, "--expected-delta-id", CANDIDATE],
        )
        self.assertEqual((res.rc, res.stage, res.landed_oid), (0, "land", COMMIT))
        self.assertEqual((res.queue_ms, res.land_ms), (10.0, 6.0))
        self.assertEqual(res.summary()["accepted_delta_ids"], [A, C])
        self.assertEqual(res.summary()["candidate_id"], CANDIDATE)
        self.assertFalse(res.publication_verified)

    def test_invalid_or_missing_pins_fail_closed(self):
        legacy = (0, json.dumps({"accepted": ["a"], "pinned_head": HEAD}), "", 1.0)
        for reply in (legacy, queue_reply(["a"], pinned_head=None), queue_reply(["a"], pinned_head="main"),
                      queue_reply(["a"], accepted_delta_ids=[A[:12]]), queue_reply(["a"], accepted_delta_ids="a"),
                      queue_reply(["a", "b"], accepted_delta_ids=[A]), queue_reply(None), queue_reply(["x"]),
                      queue_reply(["a", "a"])):
            runner = Runner(reply)
            res = runner.run(["a", "b"])
            self.assertEqual((res.rc, res.stage, res.landed_oid), (1, "queue", None))
            self.assertEqual(len(runner.calls), 1)

    def test_missing_or_detached_branch_blocks_publication(self):
        missing = (0, json.dumps({"accepted": ["a"], "accepted_delta_ids": [A], "pinned_head": HEAD}), "", 1.0)
        for reply in (missing, queue_reply(["a"], pinned_branch=None), queue_reply(["a"], pinned_branch="main"),
                      queue_reply(["a"], pinned_branch="refs/tags/main"), queue_reply(["a"], pinned_branch="refs/heads/")):
            res = Runner(reply).run(["a"])
            self.assertEqual((res.rc, res.stage, res.landed_oid), (1, "queue", None))
            self.assertIn("pinned_branch", res.stderr)

    def test_shadowed_reordered_or_unconfirmed_inputs_block_landing(self):
        for reply in (composed([C, B]), composed([B, A]), composed([A, B], clean=False),
                      composed([A, B], base_oid=COMMIT), composed([A, B], delta_id="queue-landed"),
                      (0, "bad json", "", 1.0)):
            runner = Runner(queue_reply(["a", "b"]), reply)
            res = runner.run(["a", "b"])
            self.assertEqual((res.rc, res.stage, res.landed_oid), (1, "compose", None))
            self.assertEqual(len(runner.calls), 2)

    def test_a_failed_or_empty_queue_lands_nothing(self):
        for reply in (queue_reply(["a"], rc=3), queue_reply([], rc=1), queue_reply([])):
            runner = Runner(reply)
            res = runner.run(["a", "b"], strict=True)
            self.assertEqual(len(runner.calls), 1)
            self.assertEqual((res.rc, res.stage, res.landed_oid), (reply[0], "queue", None))
            self.assertEqual(res.land_ms, 0.0)

    def test_a_queue_without_a_json_report_is_a_failure(self):
        # `vepo queue --land` itself answers like this: exit 6 and no report.
        for rc, out, want in ((6, "", 6), (0, "not json", 1), (0, "[]", 1)):
            runner = Runner((rc, out, "VERIFIED_LAND_UNAVAILABLE", 1.0))
            res = runner.run(["a"])
            self.assertEqual((res.rc, res.stage, res.accepted), (want, "queue", []))
            self.assertIn("VERIFIED_LAND_UNAVAILABLE", res.stderr)
            self.assertIn("printed no JSON report", res.stderr)

    def test_a_failed_compose_stops_before_the_land(self):
        runner = Runner(queue_reply(["a", "b"]), (2, "", "conflict in f.py", 3.0))
        res = runner.run(["a", "b"])
        self.assertEqual(len(runner.calls), 2)
        self.assertEqual((res.rc, res.stage, res.landed_oid, res.land_ms), (2, "compose", None, 3.0))
        self.assertIn("conflict in f.py", res.stderr)

    def test_a_failed_land_is_reported_and_drops_nothing(self):
        runner = Runner(queue_reply(["a", "b"]), composed([A, B]), (4, "", "HEAD is x, not the expected y", 5.0))
        res = runner.run(["a", "b"])
        self.assertEqual(len(runner.calls), 3)
        self.assertEqual((res.rc, res.stage, res.landed_oid), (4, "land", None))
        self.assertIn("not the expected", res.stderr)

    def test_a_land_that_reports_no_commit_is_a_failure(self):
        for out in ("", "{}", "[]", json.dumps({"commit_oid": None})):
            runner = Runner(queue_reply(["a", "b"]), composed([A, B]), (0, out, "", 5.0))
            res = runner.run(["a", "b"])
            self.assertEqual(len(runner.calls), 3, out)
            self.assertEqual((res.rc, res.stage, res.landed_oid), (1, "land", None), out)
            self.assertIn("reported no commit_oid", res.stderr)


if __name__ == "__main__":
    unittest.main()

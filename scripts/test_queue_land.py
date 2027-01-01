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

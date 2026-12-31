"""Tests of `queue_land.queue_then_land`: which vepo commands it runs, in what order, and what
it reports. No vepo binary is needed; the command runner is replaced by a script of replies."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import queue_land

REPO = Path("/repo")
HEAD = "1111111111111111111111111111111111111111"
COMMIT = "2222222222222222222222222222222222222222"


def queue_reply(accepted, rc=0, pinned_head=HEAD, **extra):
    report = {"accepted": accepted, "pinned_head": pinned_head, **extra}
    return (rc, json.dumps(report), "", 10.0)


LANDED = (0, json.dumps({"commit_oid": COMMIT}), "", 4.0)
OK = (0, "", "", 2.0)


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
        runner = Runner(queue_reply(["a", "b"]), OK, LANDED, OK)
        runner.run(["a", "b"], strict=True, delete=True, include_new=True)
        queue = runner.calls[0]
        self.assertEqual(queue, ["vepo", "queue", "--json", "--strict", "a", "b", "--", "sh", "test.sh"])
        for flag in ("--land", "--delete", "-m"):
            self.assertNotIn(flag, queue[: queue.index("--")])

    def test_one_accepted_delta_lands_directly(self):
        runner = Runner(queue_reply(["a"], solo_failed=["b"]), LANDED)
        res = runner.run(["a", "b"])
        self.assertEqual(
            runner.calls[1],
            ["vepo", "land", "a", "--json", "-m", queue_land.DEFAULT_MESSAGE, "--expected-head", HEAD],
        )
        self.assertEqual((res.rc, res.stage, res.accepted, res.landed_oid), (0, "land", ["a"], COMMIT))
        self.assertEqual(res.report["solo_failed"], ["b"])
        self.assertEqual((res.queue_ms, res.land_ms, res.total_ms), (10.0, 4.0, 14.0))
        self.assertFalse(res.publication_verified)
        self.assertFalse(res.summary()["publication_verified"])

    def test_one_accepted_delta_is_deleted_only_on_request(self):
        runner = Runner(queue_reply(["a"]), LANDED)
        runner.run(["a"], delete=True, include_new=True, message="msg")
        self.assertEqual(
            runner.calls[1],
            ["vepo", "land", "a", "--json", "-m", "msg", "--expected-head", HEAD, "--delete", "--include-new"],
        )

    def test_several_accepted_deltas_are_composed_then_landed(self):
        runner = Runner(queue_reply(["a", "c"]), OK, LANDED)
        res = runner.run(["a", "b", "c"])
        ref = queue_land.COMPOSED_REF
        self.assertEqual(runner.calls[1], ["vepo", "compose", "a", "c", "--as", ref, "--fail-on-conflict"])
        # The composed ref is temporary and always dropped by the land; the inputs are kept.
        self.assertEqual(
            runner.calls[2],
            ["vepo", "land", ref, "--json", "-m", queue_land.DEFAULT_MESSAGE, "--expected-head", HEAD, "--delete"],
        )
        self.assertEqual((res.rc, res.stage, res.landed_oid), (0, "land", COMMIT))
        self.assertEqual((res.queue_ms, res.land_ms), (10.0, 6.0))

    def test_delete_drops_the_composed_inputs_after_the_land(self):
        runner = Runner(queue_reply(["a", "c"]), OK, LANDED, (0, "", "dropped", 1.0))
        res = runner.run(["a", "b", "c"], delete=True)
        self.assertEqual(runner.calls[3], ["vepo", "drop", "a", "c"])
        self.assertEqual((res.rc, res.land_ms), (0, 7.0))
        self.assertIn("dropped", res.stderr)

        failing = Runner(queue_reply(["a", "c"]), OK, LANDED, (1, "", "busy", 1.0))
        res = failing.run(["a", "c"], delete=True)
        self.assertEqual((res.rc, res.landed_oid), (1, COMMIT))

    def test_no_head_pin_without_a_pinned_head(self):
        runner = Runner(queue_reply(["a"], pinned_head=None), LANDED)
        runner.run(["a"])
        self.assertNotIn("--expected-head", runner.calls[1])

    def test_a_failed_or_empty_queue_lands_nothing(self):
        for reply in (queue_reply(["a"], rc=3), queue_reply([], rc=1), queue_reply([]), queue_reply(None)):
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
        res = runner.run(["a", "b"], delete=True)
        self.assertEqual(len(runner.calls), 2)
        self.assertEqual((res.rc, res.stage, res.landed_oid, res.land_ms), (2, "compose", None, 3.0))
        self.assertIn("conflict in f.py", res.stderr)

    def test_a_failed_land_is_reported_and_drops_nothing(self):
        runner = Runner(queue_reply(["a", "b"]), OK, (4, "", "HEAD is x, not the expected y", 5.0))
        res = runner.run(["a", "b"], delete=True)
        self.assertEqual(len(runner.calls), 3)
        self.assertEqual((res.rc, res.stage, res.landed_oid), (4, "land", None))
        self.assertIn("not the expected", res.stderr)

    def test_a_land_that_reports_no_commit_is_a_failure(self):
        for out in ("", "{}", "[]", json.dumps({"commit_oid": None})):
            runner = Runner(queue_reply(["a", "b"]), OK, (0, out, "", 5.0))
            res = runner.run(["a", "b"], delete=True)
            self.assertEqual(len(runner.calls), 3, out)
            self.assertEqual((res.rc, res.stage, res.landed_oid), (1, "land", None), out)
            self.assertIn("reported no commit_oid", res.stderr)


if __name__ == "__main__":
    unittest.main()

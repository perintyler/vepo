"""Negative and atomic controls for the inert migration verifier."""

import json
from pathlib import Path
import unittest

from visit_route import REFS, Work, replay, versions


def plan(*rows, fragments=None):
    return dict(refs=REFS, batches=list(rows), fragments=fragments or {})


class VisitTests(unittest.TestCase):
    def test_paths_are_part_of_the_signature(self):
        old = {"old/d.rs": b"fn ping() {}\n", "old/m.rs": b"ping();\n"}
        new = {"new/d.rs": old["old/d.rs"], "new/m.rs": old["old/m.rs"]}
        with self.assertRaises(ValueError):
            replay(old, new, plan([0, 2], [1, 3]), Work())
        result = replay(old, new, plan([0, 1, 2, 3]), Work())
        self.assertEqual(result["obligations"], 2)

    def test_modules(self):
        root = "crates/demo/src/"
        files = {root+"lib.rs": b"mod x;\n", root+"x.rs": b"mod y;\n",
                 root+"x/y/mod.rs": b"fn y() {}\n"}
        self.assertEqual(replay({}, files, plan([2], [1], [0]), Work())["writes"], 3)
        with self.assertRaises(ValueError):
            replay({}, files, plan([0], [1], [2]), Work())
        with self.assertRaises(ValueError):
            replay({}, dict(files, **{root+"x/mod.rs": b"// duplicate\n"}),
                   plan([0, 1, 2, 3]), Work())

    def test_three_visits(self):
        old, new = {"a": b"1\n2\n"}, {"a": b"2\n3\n4\n"}
        spans = {"0": [[-1, 2], [0, 2], [2, 2], [3, 2]]}
        states = []
        result = replay(old, new, plan([0], [0], [0], fragments=spans), Work(), states.append)
        self.assertEqual(states, [old, {"a": b"2\n"}, {"a": b"2\n3\n"}, new])
        self.assertEqual(result["revisited"], 1)
        spans["0"][0][0] = -2
        with self.assertRaises(ValueError):
            replay(old, new, plan([0], [0], [0], fragments=spans), Work())

    def test_malformed_slices(self):
        pair = [b"a\n", b"b\n"]
        for spans in ([[0, 2]], [[1, 2]], [[1, 1], [2, 1], [-1, 2]],
                      [[1, 2], [-3, 2]], [[True, 2], [-2, 2]]):
            with self.assertRaises(ValueError):
                versions(pair, spans, 2, Work())

    def test_invalid_indices_and_refs(self):
        for row in ([0, 0], [True], [-1], [1], []):
            with self.assertRaises(ValueError):
                replay({}, {"a": b"x"}, plan(row), Work())
        with self.assertRaises(ValueError):
            replay({}, {"a": b"x"}, dict(plan([0]), refs=REFS[::-1]), Work())

    def test_packaged_visits(self):
        record = json.loads(Path(__file__).with_name("visits.json").read_bytes())
        self.assertEqual(record["refs"], REFS)
        self.assertEqual(len(record["batches"]), 21)
        self.assertEqual(sum(map(len, record["batches"])), 165)
        self.assertEqual(len(record["fragments"]), 13)

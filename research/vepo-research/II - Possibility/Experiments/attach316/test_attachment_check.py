"""Controls for explicit path observations in attached Rust files."""

import json
from pathlib import Path
import unittest

from attachment_check import REFS, check, modules, records


ROOT = "crates/vepo-demo/src/"


def plan(*batches):
    return dict(refs=REFS, fragments={}, batches=list(batches))


class AttachmentTests(unittest.TestCase):
    def test_present_but_detached(self):
        old = {ROOT+"lib.rs": b"mod caller;\n", ROOT+"caller.rs": b"// no use\n"}
        new = {ROOT+"lib.rs": b"mod caller;\nmod foo;\n",
               ROOT+"caller.rs": b"use crate::foo::Item;\n",
               ROOT+"foo.rs": b"pub struct Item;\n"}
        # Sorted indices are caller, foo, lib.
        with self.assertRaisesRegex(ValueError, "batch 2, .*detached vepo_demo::foo"):
            check(old, new, plan([1], [0], [2]))
        good = check(old, new, plan([1], [0, 2]))
        self.assertEqual(good["prefix_keys"], 1)
        self.assertEqual(good["attachments"], [2, 2, 3])
        self.assertEqual(good["total_bytes"], sum(map(len, new.values())))
        self.assertEqual(good["peak_bytes"], len(new[ROOT+"lib.rs"]) + len(new[ROOT+"caller.rs"]))

    def test_nested_external_and_detached_use(self):
        new = {"crates/app/src/main.rs": b"mod entry;\n",
               "crates/app/src/entry.rs": b"use vepo_demo::foo::bar::Item;\n",
               ROOT+"lib.rs": b"mod foo;\n", ROOT+"foo.rs": b"mod bar;\n",
               ROOT+"foo/bar.rs": b"pub struct Item;\n"}
        table = modules(new)
        rec, = records("crates/app/src/entry.rs", new["crates/app/src/entry.rs"], table)
        self.assertEqual(rec[2], ("vepo_demo", "foo", "bar"))
        self.assertEqual(rec[3:], (False, True))
        self.assertEqual(check({}, new, plan([0], [2, 3, 4], [1]))["prefix_keys"], 1)
        with self.assertRaisesRegex(ValueError, "detached vepo_demo::foo::bar"):
            check({}, new, plan([0, 1], [2, 3, 4]))

    def test_syntax_limits(self):
        names = {("vepo_demo", "foo"): ROOT+"foo.rs"}
        buf = b"// crate::foo::x\nuse crate ::foo::x;\n"
        key, = records(ROOT+"lib.rs", buf, names)
        self.assertFalse(key[-1])
        self.assertEqual(key[1], b"// crate::foo::x\n")

    def test_ambiguous_target(self):
        data = {ROOT+"lib.rs": b"mod x;\n", ROOT+"x.rs": b"// x\n",
                ROOT+"x/mod.rs": b"// x\n"}
        with self.assertRaises(ValueError):
            modules(data)

    def test_attached_plan(self):
        route = json.loads(Path(__file__).with_name("attached.json").read_bytes())
        self.assertEqual(len(route["fragments"]), 15)
        self.assertEqual(sum(map(len, route["batches"])), 167)

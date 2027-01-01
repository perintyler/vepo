#!/usr/bin/env python3
"""Check Vepo source and composition laws in a disposable Git repository."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


class Fixture:
    def __init__(self, root, binary):
        self.repo = root / "repo"
        self.repo.mkdir()
        self.binary = binary
        self.env = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith(("VEPO_", "GIT_"))
        }
        for name in ("config", "cache", "tmp"):
            (root / name).mkdir()
        self.env.update({
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z",
            "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
            "VEPO_INDEX_DIR": str(root / "cache"),
            "XDG_CONFIG_HOME": str(root / "config"),
            "XDG_CACHE_HOME": str(root / "cache"),
            "TMPDIR": str(root / "tmp"),
        })
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Vepo Law Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.filemode", "true")
        self.base_files = {
            "ancestry.txt": "root\n",
            "a.txt": "a0\n",
            "c.txt": "c0\n",
            "tool.sh": "#!/bin/sh\necho original\n",
            "copy.sh": "#!/bin/sh\necho original\n",
            "raw.txt": "tool.sh",
            "logic.py": "def provide():\n    return {'old': 7, 'new': 7}\n",
            "consumer.py": "from logic import provide\n\nprint(provide()['old'])\n",
            "imports.ts": (
                'import { one } from "./one";\nimport { two } from "./two";\n\n'
                "export const stay = 0;\n"
            ),
            "symbols.ts": "export function a() { return 1; }\n\nexport function b() { return 2; }\n",
            "vepo.toml": 'merge_fallback = "off"\n',
        }
        for path, content in self.base_files.items():
            (self.repo / path).write_text(content, encoding="utf-8")
        (self.repo / "tool.sh").chmod(0o755)
        (self.repo / "link").symlink_to("tool.sh")
        self.git("add", ".")
        self.git("commit", "-qm", "Base for Vepo laws")
        self.base = self.git("rev-parse", "HEAD").stdout.strip()
        self.vepo("init")
        self.results = {}

    def run(self, *args, stdin=None, status=0):
        result = subprocess.run(
            args, cwd=self.repo, env=self.env, text=True, encoding="utf-8",
            input=stdin, capture_output=True, timeout=30, check=False,
        )
        if result.returncode != status:
            raise AssertionError(
                f"{args[1:]} exited {result.returncode}, expected {status}\n"
                f"stdout={result.stdout}\nstderr={result.stderr}"
            )
        return result

    def git(self, *args, **options):
        return self.run("git", "-C", str(self.repo), *args, **options)

    def vepo(self, *args, **options):
        return self.run(str(self.binary), "-C", str(self.repo), *args, **options)

    def op(self, name):
        output = self.vepo("op", "log", "--ref", name, "-l", "1", "--json").stdout
        return next(iter(json.loads(output)), None)

    def head(self, name):
        return self.op(name)["new_delta_id"]

    def new(self, name):
        self.vepo("new", name)
        return self.head(name)

    def fork(self, name, parent):
        self.vepo("fork", parent, name)
        return self.head(name)

    def edit(self, name, path, content):
        self.vepo(
            "edit", name, path, "--stdin", "--expected-delta-id", self.head(name),
            stdin=content,
        )
        return self.head(name)

    def compose(self, name, *inputs, clean=True):
        self.vepo("compose", *inputs, "--as", name)
        assert (self.conflicts(name) == []) == clean, name
        return self.head(name)

    def conflicts(self, name):
        return json.loads(self.vepo("conflicts", name, "--json").stdout)

    def read_json(self, name, path):
        return json.loads(self.vepo("read", name, path, "--json").stdout)

    def read(self, name, path):
        result = self.read_json(name, path)
        return result["content"], result["executable"]

    def content(self, name, path):
        return self.read(name, path)[0]

    def source(self, name):
        paths = self.vepo("ls", name).stdout.splitlines()
        # This deliberately mirrors read --json, erasing link kind.
        return {path: self.read(name, path) for path in paths}

    def verdict(self, law, **evidence):
        self.results[law] = evidence


def history_and_composition(f):
    root = f.new("root-proposal")
    ancestor = f.edit("root-proposal", "ancestry.txt", "inherited\n")
    assert f.fork("a", ancestor) == ancestor
    a = f.edit("a", "a.txt", "a1\n")
    assert f.fork("b", ancestor) == ancestor
    b = f.edit("b", "ancestry.txt", "root\n")
    c_empty = f.new("c")
    c = f.edit("c", "c.txt", "c1\n")
    f.new("a-copy")
    f.edit("a-copy", "ancestry.txt", "inherited\n")
    a_copy = f.edit("a-copy", "a.txt", "a1\n")
    assert a != a_copy
    assert f.source(a) == f.source(a_copy)
    assert f.vepo("diff", a, "--ops-only").stdout.splitlines()[1:] == (
        f.vepo("diff", a_copy, "--ops-only").stdout.splitlines()[1:]
    )

    ab = f.compose("ab", a, b)
    ba = f.compose("ba", b, a)
    a_copy_b = f.compose("a-copy-b", a_copy, b)
    assert f.content(ab, "ancestry.txt") == "root\n"
    assert f.content(a_copy_b, "ancestry.txt") == "inherited\n"
    assert f.source(ab) == f.source(ba)
    assert ab != ba
    f.verdict("operation_summary_and_source_equivalence_is_not_compose_congruence",
              ancestor=ancestor, a=a, a_copy=a_copy, b=b, ab=ab, a_copy_b=a_copy_b,
              ab_value="root", a_copy_b_value="inherited")
    f.verdict("permutation_preserves_source_but_not_revision_here", ab=ab, ba=ba)

    abc_left = f.compose("abc-left", ab, c)
    bc = f.compose("bc", b, c)
    abc_right = f.compose("abc-right", a, bc)
    abc_flat = f.compose("abc-flat", a, b, c)
    expected = f.source(abc_left)
    assert expected["ancestry.txt"] == ("root\n", False)
    expected["ancestry.txt"] = ("inherited\n", False)
    assert f.content(abc_right, "ancestry.txt") == "root\n"
    assert f.source(abc_flat) == expected
    with_empty = f.compose("ab-inputs-plus-empty", a, b, c_empty)
    assert f.content(with_empty, "ancestry.txt") == "inherited\n"
    f.verdict("all_clean_n_way_flattening_fails",
              a=a, b=b, c=c, ab=ab, bc=bc, left=abc_left, right=abc_right,
              flat=abc_flat, empty_input=c_empty, flat_with_empty=with_empty,
              differing_path="ancestry.txt",
              left_and_right_value="root", flat_value="inherited")

    assert f.compose("same-a", a, a) == a
    assert f.compose("ancestor-a", root, ancestor, a) == a
    assert f.compose("ancestor-a-reverse", a, ancestor, root) == a
    f.verdict("identical_id_and_simple_chain_fast_forward", root=root, ancestor=ancestor, a=a)

    f.fork("history", a)
    newer = f.edit("history", "a.txt", "a2\n")
    undone_op = f.op("history")["id"]
    f.vepo("undo", str(undone_op), "--ref", "history")
    assert f.read_json("history", "a.txt")["delta_id"] == a
    assert f.content(newer, "a.txt") == "a2\n"
    redo = f.vepo("redo", "history").stdout.strip()
    assert "Nothing to redo" in redo
    undo_transition = f.op("history")["id"]
    f.vepo("undo", str(undo_transition), "--ref", "history")
    assert f.read_json("history", "a.txt")["delta_id"] == newer
    blocked = f.vepo(
        "edit", "history", "a.txt", "--stdin", "--expected-delta-id", a,
        stdin="discarded\n", status=1,
    )
    assert "STALE_READ" in blocked.stderr
    assert f.read_json("history", "a.txt")["delta_id"] == newer
    f.verdict("ref_undo_and_revision_guard", original=a, newer=newer, undone_op=undone_op,
              undo_transition=undo_transition, redo_result=redo)



def binary_associativity(f):
    # Pairwise history roots: AB share H, AC share M, BC share K.
    f.new("lca-h")
    h = f.edit("lca-h", "ancestry.txt", "one\n")
    m = f.new("lca-m")
    f.new("lca-k")
    k = f.edit("lca-k", "ancestry.txt", "two\n")
    f.fork("m-for-c", m)
    f.edit("m-for-c", "padding-m.txt", "first\n")
    m_for_c = f.edit("m-for-c", "padding-m.txt", "second\n")
    f.fork("k-for-b", k)
    for step in range(1, 5):
        k_for_b = f.edit("k-for-b", "padding-k.txt", f"{step}\n")

    a = f.compose("binary-a", h, m)
    construction = f.compose("binary-b", h, k_for_b, clean=False)
    conflict, = f.conflicts(construction)
    f.vepo("resolve", "binary-b", conflict["id"], "--drop")
    b = f.head("binary-b")
    c = f.compose("binary-c", m_for_c, k)
    assert [f.content(head, "ancestry.txt") for head in (a, b, c)] == [
        "one\n", "root\n", "two\n"
    ]
    assert all(f.conflicts(head) == [] for head in (a, b, c))

    ab = f.compose("binary-ab", a, b)
    bc = f.compose("binary-bc", b, c)
    left = f.compose("binary-left", ab, c)
    right = f.compose("binary-right", a, bc)
    assert f.content(ab, "ancestry.txt") == f.content(bc, "ancestry.txt") == "root\n"
    assert f.content(left, "ancestry.txt") == "two\n"
    assert f.content(right, "ancestry.txt") == "root\n"
    f.verdict("binary_associativity_fails_with_all_compositions_clean", h=h, m=m, k=k,
              a=a, b=b, c=c, ab=ab, bc=bc, left=left, right=right,
              pairwise_ancestor_distance_sums={"h": 3, "m": 4, "k": 7},
              left_value="two", right_value="root")


def paths_and_modes(f):
    f.new("parent-leaf")
    parent = f.edit("parent-leaf", "fresh", "leaf\n")
    f.new("child-leaf")
    child = f.edit("child-leaf", "fresh/nested", "nested\n")
    rejected = f.vepo("compose", parent, child, "--as", "impossible", status=1)
    assert "path conflict" in rejected.stderr
    assert f.op("impossible") is None
    f.verdict("distinct_literal_paths_can_refuse_before_ref_publication",
              parent=parent, child=child, error=rejected.stderr.strip())

    f.new("move")
    f.vepo("mv", "move", "tool.sh", "moved.sh")
    moved = f.head("move")
    f.new("outside-edit")
    outside = f.edit("outside-edit", "tool.sh", "#!/bin/sh\necho changed\n")
    moved_edit = f.compose("moved-edit", moved, outside)
    assert f.read(moved_edit, "moved.sh") == ("#!/bin/sh\necho changed\n", True)
    assert "tool.sh" not in f.source(moved_edit)

    recreation = f.edit("move", "tool.sh", "new identity\n")
    moved_recreated = f.compose("moved-recreated", recreation, outside)
    assert f.read(moved_recreated, "tool.sh") == ("new identity\n", False)
    assert f.read(moved_recreated, "moved.sh") == ("#!/bin/sh\necho changed\n", True)
    f.verdict("move_routes_external_edits_and_keeps_local_recreation_separate",
              rename=moved, outside=outside, routed=moved_edit, recreation=recreation,
              combined=moved_recreated, recreated_exec=False, routed_exec=True)

    assert f.read("root-proposal", "link") == f.read("root-proposal", "raw.txt") == ("tool.sh", False)
    assert f.content("root-proposal", "tool.sh") == f.content("root-proposal", "copy.sh")
    assert f.read("root-proposal", "tool.sh")[1] is True
    assert f.read("root-proposal", "copy.sh")[1] is False
    f.new("link-edit")
    old = f.head("link-edit")
    refusal = f.vepo("edit", "link-edit", "link", "--stdin", stdin="tool.sh", status=1)
    assert "symlink" in refusal.stderr
    assert f.head("link-edit") == old
    f.vepo("rm", "link-edit", "link")
    regular = f.edit("link-edit", "link", "tool.sh")
    assert f.source(old) == f.source(regular)
    before_grep = f.vepo("grep", old, "tool.sh").stdout
    after_grep = f.vepo("grep", regular, "tool.sh").stdout
    assert before_grep != after_grep, (before_grep, after_grep)
    out = json.loads(f.vepo("export", regular, "--branch", "fixture-link", "--json").stdout)
    assert out["pushed"] is False
    before = f.git("ls-tree", f.base, "--", "link").stdout
    after = f.git("ls-tree", out["commit"], "--", "link").stdout
    assert before.startswith("120000 blob ")
    assert after.startswith("100644 blob ")
    assert before.split()[2] == after.split()[2]
    f.verdict("byte_mode_reads_can_hide_link_kind_that_grep_and_export_distinguish",
              original=old, regular=regular, export=out["commit"],
              base_tree_entry=before.strip(), export_tree_entry=after.strip(),
              before_grep=before_grep.splitlines(), after_grep=after_grep.splitlines())

    (f.repo / "tool.sh").chmod(0o644)
    f.git("add", "tool.sh")
    f.git("commit", "-qm", "Change executable bit only")
    tip = f.git("rev-parse", "HEAD").stdout.strip()
    newer = f.new("new-base")
    assert f.content("root-proposal", "tool.sh") == f.content(newer, "tool.sh")
    assert f.read("root-proposal", "tool.sh")[1] is True and f.read(newer, "tool.sh")[1] is False
    mismatch = f.vepo("compose", outside, newer, "--as", "different-bases", status=1)
    assert "base" in mismatch.stderr.lower()
    assert f.op("different-bases") is None
    f.vepo("rebase", "outside-edit", "--onto", tip)
    rebased = f.head("outside-edit")
    assert f.conflicts(rebased) == []
    assert f.read(rebased, "tool.sh") == ("#!/bin/sh\necho changed\n", False)
    f.verdict("pin_modes_and_explicit_rebase", old_base=f.base, new_base=tip,
              old_edit=outside, rebased=rebased, old_exec=True, new_exec=False)


def semantics(f):
    f.new("import-a")
    a = f.edit("import-a", "imports.ts", f.base_files["imports.ts"].replace("{ one }", "{ one, helper }"))
    f.new("import-b")
    b = f.edit("import-b", "imports.ts", f.base_files["imports.ts"].replace("{ two }", "{ two, helper }"))
    conflicted = f.compose("binding-conflict", a, b, clean=False)
    conflicts = f.conflicts(conflicted)
    assert len(conflicts) == 1
    conflict = conflicts[0]
    assert conflict["key"] == "import:local:helper"
    assert f.content(conflicted, "imports.ts") == f.base_files["imports.ts"]
    assert not any(marker in f.content(conflicted, "imports.ts")
                   for marker in ("<<<<<<<", "=======", ">>>>>>>"))
    f.fork("binding-drop", conflicted)
    f.vepo("resolve", "binding-drop", conflict["id"], "--drop")
    dropped = f.head("binding-drop")
    assert f.conflicts(dropped) == []
    assert f.source(dropped) == f.source(conflicted)
    resolution = next(index for index, side in enumerate(conflict["sides"])
                      if side["delta_id"] == a)
    f.vepo("resolve", "binding-conflict", conflict["id"], "--side", str(resolution))
    chosen = f.head("binding-conflict")
    assert f.conflicts(chosen) == []
    assert f.content(chosen, "imports.ts") == f.content(a, "imports.ts")
    f.verdict("conflict_is_separate_data_and_resolution_is_contextual",
              a=a, b=b, conflicted=conflicted, conflict_id=conflict["id"],
              conflict_key=conflict["key"], dropped=dropped, chosen=chosen)

    f.new("body-a")
    one = f.edit("body-a", "symbols.ts",
                 f.base_files["symbols.ts"].replace("return 1", "return 10"))
    f.new("body-b")
    two = f.edit("body-b", "symbols.ts",
                 f.base_files["symbols.ts"].replace("return 2", "return 20"))
    assert "[T1] symbols.ts :: decl:a#body" in f.vepo("diff", one, "--ops-only").stdout
    assert "[T1] symbols.ts :: decl:b#body" in f.vepo("diff", two, "--ops-only").stdout
    body_ab = f.compose("body-ab", one, two)
    body_ba = f.compose("body-ba", two, one)
    expected = f.base_files["symbols.ts"].replace("return 1", "return 10").replace(
        "return 2", "return 20"
    )
    assert f.content(body_ab, "symbols.ts") == f.content(body_ba, "symbols.ts") == expected
    f.verdict("distinct_declaration_body_replacements_commute_here",
              a=one, b=two, ab=body_ab, ba=body_ba)

    f.new("producer")
    producer = f.edit("producer", "logic.py", "def provide():\n    return {'old': 7}\n")
    f.new("consumer")
    consumer = f.edit("consumer", "consumer.py", "from logic import provide\n\nprint(provide()['new'])\n")
    both = f.compose("both", producer, consumer)
    for label, target, exit_code in (
        ("producer", producer, 0), ("consumer", consumer, 0), ("both", both, 1)
    ):
        location = f.repo.parent / label
        location.mkdir()
        for path in ("logic.py", "consumer.py"):
            (location / path).write_text(f.content(target, path), encoding="utf-8")
        outcome = f.run("python3", "-E", "-s", str(location / "consumer.py"), status=exit_code)
        if exit_code:
            assert "KeyError: 'new'" in outcome.stderr
        else:
            assert outcome.stdout == "7\n"
    f.verdict("clean_disjoint_source_composition_does_not_imply_runtime_compatibility",
              producer=producer, consumer=consumer, combined=both,
              individual_output="7", combined_error="KeyError: 'new'")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", required=True, type=Path, help="path to the Vepo binary to check")
    args = parser.parse_args()
    binary = args.vepo.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="vepo-delta-law-") as location:
        fixture = Fixture(Path(location), binary)
        history_and_composition(fixture)
        binary_associativity(fixture)
        paths_and_modes(fixture)
        semantics(fixture)
        print(json.dumps({"git_base": fixture.base, "checks": fixture.results}, indent=2))


if __name__ == "__main__":
    main()

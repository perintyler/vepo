#!/usr/bin/env python3
"""Crate selection for scripts/check.sh.

Runs from the workspace root with the base revision as its argument. Honors CHECK_ALL_FLAG
and the newline-separated CHECK_CHANGED_FILES override. Prints:
  COUNT=<number of changed paths, when selecting by path>
  CLIPPY=<crates to lint>
  TEST=<crates to test: changed crates plus their workspace dependents>
  WHY=<one reason per line>
"""
import json
import os
import subprocess
import sys


def command_output(*args):
    result = subprocess.run(args, stdout=subprocess.PIPE)
    if result.returncode:
        sys.exit(result.returncode if result.returncode > 0 else 128 - result.returncode)
    return result.stdout


force_all = "whole workspace requested" if os.environ.get("CHECK_ALL_FLAG") else None
override = os.environ.get("CHECK_CHANGED_FILES")
if force_all:
    changed = []
elif override:
    paths = [path for path in override.split("\n") if path]
    print(f"COUNT={len(paths)}")
    changed = [path for path in paths if path.strip()]
else:
    # Working tree vs base covers commits since base plus staged and unstaged edits.
    tracked = command_output("git", "diff", "--name-only", "--no-renames", "-z", sys.argv[1], "--")
    untracked = command_output("git", "ls-files", "--others", "--exclude-standard", "-z")
    paths = set(tracked.split(b"\0")) | set(untracked.split(b"\0"))
    paths.discard(b"")
    print(f"COUNT={len(paths)}")
    changed = [os.fsdecode(path) for path in sorted(paths)]

meta = json.loads(command_output("cargo", "metadata", "--format-version", "1", "--no-deps"))
root = os.path.realpath(".")
pkgs = {p["name"]: p for p in meta["packages"]}
dir_to_name = {}
for name, p in pkgs.items():
    d = os.path.relpath(os.path.dirname(os.path.realpath(p["manifest_path"])), root)
    dir_to_name[d] = name

# Paths that can affect every crate.
ALL_TRIGGERS_EXACT = {
    "Cargo.toml",
    "Cargo.lock",
    "vepo.toml",
    "scripts/check.sh",
    "scripts/check-select.py",
}
# Files outside crates/ that vepo-cli compiles in or that its integration tests execute or read:
# the two launchers (tests/e2e.rs, tests/qa_pipelines.rs, include_str! in src/setup.rs) and the
# interface spec, whose Appendix A tests/spec_surface.rs checks against the binary. CI makes the
# same exception for the spec in its docs-only filter (.github/workflows/ci.yml).
FILES_USED_BY_CLI = {
    "scripts/vepo-wt": "its tests run this script",
    "scripts/vepo-codex": "its tests run this script",
    "docs/INTERFACE_SPEC.md": "tests/spec_surface.rs checks it against the binary",
    "schemas/v1/interface.schema.json": "tests/schema_validation.rs validates outputs against it",
}
ALL_TRIGGER_PREFIXES = (".github/workflows/", ".cargo/", "rust-toolchain")

direct, reasons = set(), []
for path in changed:
    # Keep control characters and undecodable bytes out of the line-based output.
    display_path = path if path.isprintable() else repr(path)
    if path in ALL_TRIGGERS_EXACT or path.startswith(ALL_TRIGGER_PREFIXES):
        force_all = force_all or f"{display_path} changed"
        continue
    parts = path.split("/")
    if len(parts) >= 3 and parts[0] == "crates":
        d = "/".join(parts[:2])
        if d in dir_to_name:
            direct.add(dir_to_name[d])
            reasons.append(f"{display_path} -> {dir_to_name[d]}")
        else:
            force_all = force_all or f"{display_path} is in an unknown crate directory"
    elif path in FILES_USED_BY_CLI and "vepo-cli" in pkgs:
        direct.add("vepo-cli")
        reasons.append(f"{display_path} -> vepo-cli ({FILES_USED_BY_CLI[path]})")
    # anything else (other docs, markdown): no Rust effect, formatting only

if force_all:
    clippy = test = sorted(pkgs)
    reasons = [force_all + ": all crates"]
else:
    # Reverse dependency closure inside the workspace (all dependency kinds).
    rdeps = {n: set() for n in pkgs}
    for n, p in pkgs.items():
        for dep in p["dependencies"]:
            if dep["name"] in pkgs:
                rdeps[dep["name"]].add(n)
    closure = set(direct)
    todo = list(direct)
    while todo:
        cur = todo.pop()
        for r in rdeps[cur]:
            if r not in closure:
                closure.add(r)
                todo.append(r)
    clippy = sorted(direct)
    test = sorted(closure)
    if direct:
        extra = sorted(closure - direct)
        if extra:
            reasons.append("tests also cover dependents: " + ", ".join(extra))
    else:
        reasons = ["no Rust crate changed: formatting check only"]

print("CLIPPY=" + " ".join(clippy))
print("TEST=" + " ".join(test))
for r in reasons[:20]:
    print("WHY=" + r)
if len(reasons) > 20:
    print("WHY=... and %d more" % (len(reasons) - 20))

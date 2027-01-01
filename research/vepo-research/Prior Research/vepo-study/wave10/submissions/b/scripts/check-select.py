#!/usr/bin/env python3
"""Crate selection for scripts/check.sh.

Reads NUL-terminated paths from stdin, with an empty record followed by
`cargo metadata --format-version 1 --no-deps` JSON. Uses CHECK_ALL_FLAG and
ROOT_DIR from the environment and prints:
  COUNT=<changed path count>
  CLIPPY=<crates to lint>
  TEST=<crates to test: changed crates plus their workspace dependents>
  WHY=<one reason per line>
"""
import json
import os
import sys

records = sys.stdin.buffer.read().split(b"\0")
if len(records) < 2 or records[-2]:
    # The producer failed before writing the empty record. Bash's pipefail reports its status.
    sys.exit(0)

paths = records[:-2]
if not os.environ.get("CHECK_CHANGED_FILES"):
    paths = sorted(set(paths))
meta = json.loads(records[-1].decode("utf-8"))
root = os.path.realpath(os.environ["ROOT_DIR"])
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
# Scripts that vepo-cli's integration tests execute or read.
SCRIPTS_RUN_BY_CLI_TESTS = {"scripts/vepo-wt", "scripts/vepo-codex"}
ALL_TRIGGER_PREFIXES = (".github/workflows/", ".cargo/", "rust-toolchain")

direct, reasons = set(), []
force_all = "whole workspace requested" if os.environ.get("CHECK_ALL_FLAG") else None
for raw_path in paths:
    path = os.fsdecode(raw_path)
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
    elif path in SCRIPTS_RUN_BY_CLI_TESTS and "vepo-cli" in pkgs:
        direct.add("vepo-cli")
        reasons.append(f"{display_path} -> vepo-cli (its tests run this script)")
    # anything else (docs, markdown): no Rust effect, formatting only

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

print("COUNT=" + str(len(paths)))
print("CLIPPY=" + " ".join(clippy))
print("TEST=" + " ".join(test))
for r in reasons[:20]:
    print("WHY=" + r)
if len(reasons) > 20:
    print("WHY=... and %d more" % (len(reasons) - 20))

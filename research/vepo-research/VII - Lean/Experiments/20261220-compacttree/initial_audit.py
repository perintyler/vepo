"""Replay every proof from fresh object files. Requires Python 3.13 and Lean 4.37.1."""
import argparse
from collections import Counter
from graphlib import TopologicalSorter
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def inventory(root):
    # This corpus uses plain namespace blocks and single-module imports.
    deps, names = {}, []
    for path in sorted(root.glob("*.lean")):
        text = path.read_text()
        deps[path.stem] = re.findall(r"^import (\w+)$", text, re.M)
        stack = []
        for line in text.splitlines():
            if line.startswith("namespace "):
                stack.append(line.split()[1])
            elif line.startswith("end "):
                assert stack.pop() == line.split()[1], (path, line)
            elif line.startswith("theorem "):
                names.append(".".join(stack + [line.split()[1]]))
        assert not stack, path
    assert deps and names and len(set(names)) == len(names)
    order = TopologicalSorter(deps).static_order()
    return [n for n in order if n != "Std"], names


def audit(root, lean):
    pin = (root / "lean-toolchain").read_text().strip()
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    print(pin, version, flush=True)
    assert pin == "leanprover/lean4:v4.37.1" and "version 4.37.1," in version
    modules, theorems = inventory(root)
    with tempfile.TemporaryDirectory(prefix="vepo-lean-") as where:
        work = Path(where)
        env = dict(os.environ, LEAN_PATH=where, LEAN_NUM_THREADS="2")
        for name in modules:
            print("checking", name, flush=True)
            subprocess.run([lean, "-DwarningAsError=true", "-R", root,
                            "-o", work / (name+".olean"), root / (name+".lean")],
                           check=True, env=env)
        program = "".join(f"import {name}\n" for name in modules)
        program += "".join(f"#print axioms {name}\n" for name in theorems)
        proc = subprocess.run([lean, "-DwarningAsError=true", "--stdin"], input=program,
                              text=True, env=env, stdout=subprocess.PIPE)
        print(proc.stdout, end="")
        proc.check_returncode()
        counts = Counter()
        lines = proc.stdout.splitlines()
        for name, line in zip(theorems, lines, strict=True):
            assert line.startswith(repr(name) + " "), (name, line)
            if line.endswith("does not depend on any axioms"):
                counts["none"] += 1
            else:
                axioms = line.split("depends on axioms: [")[1].removesuffix("]").split(", ")
                assert set(axioms) <= {"propext", "Quot.sound", "Classical.choice"}, line
                counts.update(axioms)
        print("audited", len(modules), "modules", len(theorems), "theorems", dict(counts))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run with Python assertions enabled")
    base = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--proofs", type=Path, default=base / "Proofs")
    ap.add_argument("--lean", default=str(Path.home() / "repos/vepo-research/VII - Lean/lean"))
    ap.add_argument("--examples", action="store_true", help="also run finite and disposable CLI fixtures")
    args = ap.parse_args()
    audit(args.proofs.resolve(), args.lean)
    if args.examples:
        for script in ("small", "pairs", "shared", "erasure", "hidden", "certificates",
                       "waves", "fixture", "native", "cuts", "issues"):
            print("checking", script, flush=True)
            subprocess.run([sys.executable, "-B", base / (script+".py")], check=True)

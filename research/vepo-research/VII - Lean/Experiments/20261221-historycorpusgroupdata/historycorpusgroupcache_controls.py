"""Replay the grouped cache comparisons controls together using a fresh shared dependency build."""
from importlib import import_module
from pathlib import Path
import os
import subprocess
import tempfile

CONTROLS = (
    "historycorpusgroups_menu_control",
    "historycorpusgroups_columns_control",
    "historycorpusgroups_bits_control",
    "historycorpusgroups_width_control",
    "historycorpusgroups_native_control",
    "historycorpusgroupcache_site_control",
    "historycorpusgroupcache_dense_control",
    "historycorpusgroupcache_width_control",
    "historycorpusgroupcache_transfer_control",
    "historycorpusgroupcache_native_control",
)


def execute(where, source):
    lean = Path.home() / "repos/vepo-research/VII - Lean/lean"
    env = dict(os.environ, LEAN_PATH=str(where), LEAN_NUM_THREADS="2")
    code = "import GroupTransfer\nopen Envelope Envelope.HistoryGroupPanel Envelope.GroupCache Cache\n" + source
    result = subprocess.run([lean, "-DwarningAsError=true", "--stdin"], input=code, text=True,
                            capture_output=True, env=env, timeout=45)
    if result.returncode:
        raise RuntimeError(result.stdout[-2000:], result.stderr[-1000:])
    return result.stdout.splitlines()


def replay(where, build=True, names=CONTROLS):
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    if build:
        proof = Path(__file__).resolve().parent / "Proofs"
        lean = Path.home() / "repos/vepo-research/VII - Lean/lean"
        env = dict(os.environ, LEAN_PATH=str(where), LEAN_NUM_THREADS="2")
        from hashlib import sha256
        import audit
        from library import Library
        lib = Library(proof)
        modules = lib.plan(["Envelope.GroupCache.checked"])
        if "GroupTransfer" not in modules:
            raise RuntimeError("Replay plan is missing GroupTransfer")
        snapshot = where / "Proofs"
        snapshot.mkdir()
        for filename in ["lean-toolchain", *(m + ".lean" for m in modules)]:
            data = (proof / filename).read_bytes()
            assert sha256(data).digest() == lib.digests[filename]
            (snapshot / filename).write_bytes(data)
        pin = (snapshot / "lean-toolchain").read_text().strip()
        version = subprocess.check_output([lean, "--version"], text=True).strip()
        assert pin == "leanprover/lean4:v4.37.1" and "version 4.37.1," in version
        print(pin, version, flush=True)
        order, exports = audit.inventory(snapshot)
        assert set(order) == set(modules) and "Envelope.GroupCache.checked" in exports
        for name in order:
            print("checking", name, flush=True)
            subprocess.run([lean, "-DwarningAsError=true", "-R", snapshot, "-o",
                            where / (name + ".olean"), snapshot / (name + ".lean")],
                           env=env, check=True)
        program = "".join(f"import {name}\n" for name in order)
        program += "".join(f"#print axioms {name}\n" for name in exports)
        output = subprocess.check_output([lean, "-DwarningAsError=true", "--stdin"],
                                         input=program, text=True, env=env)
        print(output, end="")
        counts = audit.axiom_counts(exports, output)
        print("audited", len(order), "modules", len(exports), "theorems", dict(counts))
    for name in names:
        print("Checking", name, flush=True)
        import_module(name).run(where, False)
    print("Passed", len(names), "controls")


if __name__ == "__main__":
    import sys
    names = sys.argv[1:] or CONTROLS
    if any(name not in CONTROLS for name in names):
        raise ValueError(names)
    with tempfile.TemporaryDirectory(prefix="historycorpusgroupcache-controls-") as root:
        replay(Path(root), names=names)

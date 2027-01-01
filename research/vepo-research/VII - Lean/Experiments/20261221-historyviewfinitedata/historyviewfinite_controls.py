"""Replay the finite adaptive comparison controls together using a fresh shared dependency build."""
from importlib import import_module
from pathlib import Path
import os
import subprocess
import tempfile

CONTROLS = (
    "historyviewfocus_narrow_control",
    "historyviewfocus_coverage_control",
    "historyviewfocus_split_control",
    "historyviewfocus_merge_control",
    "historyviewfocus_native_control",
    "historyviewstatic_key_control",
    "historyviewstatic_route_control",
    "historyviewstatic_transfer_control",
    "historyviewstatic_law_control",
    "historyviewstatic_native_control",
    "historyviewbasis_question_control",
    "historyviewbasis_exist_control",
    "historyviewbasis_strict_control",
    "historyviewbasis_calibrate_control",
    "historyviewbasis_native_control",
    "historyviewfinite_keys_control",
    "historyviewfinite_pair_control",
    "historyviewfinite_law_control",
    "historyviewfinite_test_control",
    "historyviewfinite_native_control",
)


def execute(where, source):
    lean = Path.home() / "repos/vepo-research/VII - Lean/lean"
    env = dict(os.environ, LEAN_PATH=str(where), LEAN_NUM_THREADS="2")
    code = "import ViewFiniteExample\nopen Envelope Envelope.HistoryFiniteComparison Envelope.HistoryClassBasis Envelope.HistoryBranchMask Envelope.HistoryTripleSample Envelope.HistoryBranchPool Envelope.HistoryBranchClass Envelope.HistoryBranchCorpus Envelope.HistoryAdaptiveSample\n" + source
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
        modules = lib.plan(["Envelope.HistoryFiniteComparison.noTransfer"])
        if "ViewFiniteExample" not in modules:
            raise RuntimeError("Replay plan is missing ViewFiniteExample")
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
        assert set(order) == set(modules) and "Envelope.HistoryFiniteComparison.noTransfer" in exports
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
    with tempfile.TemporaryDirectory(prefix="historyviewfinite-controls-") as root:
        replay(Path(root), names=names)

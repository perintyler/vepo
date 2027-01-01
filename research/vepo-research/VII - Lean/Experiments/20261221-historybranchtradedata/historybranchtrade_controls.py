"""Replay the joint question and symbol budgets controls together using a fresh shared dependency build."""
from importlib import import_module
from pathlib import Path
import os
import subprocess
import tempfile

CONTROLS = (
    "historybranchjoint_pair_control",
    "historybranchjoint_one_control",
    "historybranchjoint_word_control",
    "historybranchjoint_budget_control",
    "historybranchjoint_native_control",
    "historybranchjointlength_gap_control",
    "historybranchjointlength_counts_control",
    "historybranchjointlength_min_control",
    "historybranchjointlength_perm_control",
    "historybranchjointlength_native_control",
    "historybranchsymbols_selected_control",
    "historybranchsymbols_flips_control",
    "historybranchsymbols_tips_control",
    "historybranchsymbols_cost_control",
    "historybranchsymbols_native_control",
    "historybranchtrade_front_control",
    "historybranchtrade_menus_control",
    "historybranchtrade_path_control",
    "historybranchtrade_trade_control",
    "historybranchtrade_native_control",
)


def execute(where, source):
    lean = Path.home() / "repos/vepo-research/VII - Lean/lean"
    env = dict(os.environ, LEAN_PATH=str(where), LEAN_NUM_THREADS="2")
    code = "import BranchTradeLaw\nopen Envelope Envelope.HistoryBranchTrade Envelope.HistoryBranchPool\n" + source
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
        modules = lib.plan(["Envelope.HistoryBranchTrade.law"])
        if "BranchTradeLaw" not in modules:
            raise RuntimeError("Replay plan is missing BranchTradeLaw")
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
        assert set(order) == set(modules) and "Envelope.HistoryBranchTrade.law" in exports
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
    with tempfile.TemporaryDirectory(prefix="historybranchtrade-controls-") as root:
        replay(Path(root), names=names)

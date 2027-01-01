"""Replay the fork queries controls together using a fresh shared dependency build."""
from importlib import import_module
from pathlib import Path
import os
import subprocess
import tempfile

CONTROLS = (
    "forkbit_single_control",
    "forkbit_tree_control",
    "forkbit_fixed_control",
    "forkbit_adaptive_control",
    "forkbit_native_control",
)


def execute(where, source):
    lean = Path.home() / "repos/vepo-research/VII - Lean/lean"
    env = dict(os.environ, LEAN_PATH=str(where), LEAN_NUM_THREADS="2")
    code = "import ForkPopulation\nopen Envelope Envelope.AuditWalk Envelope.WalkLayers Envelope.ForkTests\n" + source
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
        done = {"Std"}

        def compile_unit(name):
            if name in done:
                return
            source = proof / (name + ".lean")
            for line in source.read_text().splitlines():
                if line.startswith("import "):
                    compile_unit(line.split()[1])
            subprocess.run([lean, "-DwarningAsError=true", "-R", proof, "-o",
                            where / (name + ".olean"), source],
                           env=env, check=True, stdout=subprocess.DEVNULL)
            done.add(name)

        compile_unit("ForkPopulation")
        print("Fresh dependency build", len(done)-1, "modules")
    for name in names:
        print("Checking", name, flush=True)
        import_module(name).run(where, False)
    print("Passed", len(names), "controls")


if __name__ == "__main__":
    import sys
    names = sys.argv[1:] or CONTROLS
    if any(name not in CONTROLS for name in names):
        raise ValueError(names)
    with tempfile.TemporaryDirectory(prefix="forkbit-controls-") as root:
        replay(Path(root), names=names)

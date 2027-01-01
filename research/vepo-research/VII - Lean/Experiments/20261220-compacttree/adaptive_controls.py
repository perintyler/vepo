"""Replay the adaptive pinning controls together using a fresh shared dependency build."""
from importlib import import_module
from pathlib import Path
import os
import subprocess
import tempfile

CONTROLS = (
    "adaptive_plan_control",
    "adaptive_fixed_control",
    "adaptive_union_control",
    "adaptive_hit_control",
    "adaptive_spectrum_control",
    "adaptive_compact_control",
)


def replay(where, build=True):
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

        compile_unit("AdaptiveCompact")
        print("Fresh dependency build", len(done)-1, "modules")
    for name in CONTROLS:
        print("Checking", name, flush=True)
        import_module(name).run(where, False)
    print("Passed", len(CONTROLS), "controls")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="adaptive-controls-") as root:
        replay(Path(root))

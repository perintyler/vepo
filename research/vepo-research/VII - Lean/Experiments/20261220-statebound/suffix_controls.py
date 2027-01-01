"""Replay the suffix-key controls together using a fresh shared dependency build."""
from importlib import import_module
from pathlib import Path
import os
import subprocess
import tempfile

CONTROLS = (
    "suffix_row_control",
    "suffix_site_control",
    "suffix_corner_control",
    "suffix_component_control",
    "suffix_capacity_control",
    "suffix_bound_control",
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

        compile_unit("SuffixComponents")
        compile_unit("SuffixStates")
        print("Fresh dependency build", len(done)-1, "modules")
    for name in CONTROLS:
        print("Checking", name, flush=True)
        import_module(name).run(where, False)
    print("Passed", len(CONTROLS), "controls")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="suffix-controls-") as root:
        replay(Path(root))

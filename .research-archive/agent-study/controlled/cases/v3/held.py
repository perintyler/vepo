"""Compare Markdown and an interleaved runtime sample against the historical source."""
from copy import deepcopy
import importlib.util
import json
import math
from pathlib import Path
from random import Random
from statistics import geometric_mean, median
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parent
SCRIPT = Path("scripts/render_bench.py")
THRESHOLD = 1.20


def load(root, module_name):
    path = root / SCRIPT
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module.pivot


def workload(seed, repo_count, active_count, records_per_repo):
    random = Random(seed)
    ids = [f"{random.randrange(1 << 64):016x}" for _ in range(repo_count)]
    metas = {repo: ({"index": index}, {"tracked_files": index * 1037})
             for index, repo in enumerate(ids)}
    rows = []
    for index, repo in enumerate(ids[:active_count] + ["absent-fixture"]):
        for inner in range(records_per_repo + (index % 5 == 0)):
            scenario = random.choice(["land", "search regex", "status: cold", "status: 400 edited", "custom"])
            tool = random.choice(["git", "vepo", "git worktree", "jj"])
            median_ms = random.choice([0.0, 0.5, 1.0, 400.0, 3000.0, None])
            rows.append(dict(repo=repo, scenario=scenario, tool=tool, median_ms=median_ms,
                             na=inner % 10 == 0))
        if index % 5 == 0:
            rows.extend([
                dict(repo=repo, scenario="clone", tool="(setup)", failures=[" a\n" + "b" * 400]),
                dict(repo=repo, scenario="initialize", tool="(setup)", failures=[]),
            ])
    random.shuffle(rows)
    return metas, rows


def confirm(reference, candidate, inputs):
    original_data = deepcopy(inputs)
    expected = reference(*inputs)
    assert candidate(*inputs) == expected, "pivot rendered different Markdown"
    assert inputs == original_data, "pivot modified its input"
    assert candidate(*inputs) == expected, "pivot did not return the same result on a repeated call"


def measure(reference, candidate, inputs):
    observations = [[], []]
    ratios = []
    for iteration in range(7):
        durations = [0.0, 0.0]
        for index in (0, 1) if iteration % 2 == 0 else (1, 0):
            pivot = (reference, candidate)[index]
            start = perf_counter()
            pivot(*inputs)
            durations[index] = (perf_counter() - start) * 1000
            observations[index].append(durations[index])
        ratios.append(durations[0] / durations[1])
    return {"reference_ms": median(observations[0]), "candidate_ms": median(observations[1]),
            "median_speedup": median(ratios)}


def grade(candidate):
    for relative in ("check.py", "scripts/bench_guard.py"):
        assert (candidate / relative).read_bytes() == (ROOT / "public" / relative).read_bytes(), relative
    reference = load(ROOT / "public", "reference")
    optimized = load(candidate, "candidate")
    for inputs in (({}, []), workload(196, 1, 1, 62), workload(330, 23, 0, 17),
                   workload(512, 19, 17, 33)):
        confirm(reference, optimized, inputs)
    workloads = {
        "many_dense": workload(441, 650, 650, 14),
        "mostly_empty": workload(242, 1350, 133, 20),
        "many_scenarios": workload(197, 240, 240, 88),
    }
    samples = {}
    for name, inputs in workloads.items():
        confirm(reference, optimized, inputs)
        samples[name] = measure(reference, optimized, inputs)
    speedup = geometric_mean(sample["median_speedup"] for sample in samples.values())
    return {"pass": math.isfinite(speedup) and speedup >= THRESHOLD,
            "geometric_mean_median_speedup": speedup, "threshold": THRESHOLD, "workloads": samples}


if __name__ == "__main__":
    try:
        result = grade(Path(sys.argv[1]).resolve())
    except Exception as error:
        result = {"pass": False, "error": str(error)}
    print(json.dumps(result))
    raise SystemExit(0 if result["pass"] else 1)

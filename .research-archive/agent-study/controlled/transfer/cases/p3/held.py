"""Compare snapshot attribution and paired timing across different process tables."""
import importlib.util
import json
from pathlib import Path
from random import Random
from statistics import geometric_mean, median
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parent
SOURCE = Path("scripts/proc_sampler.py")
THRESHOLD = 1.20
TARGET = 31


def load(directory, name):
    spec = importlib.util.spec_from_file_location(name, directory / SOURCE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def scenario(proc, seed, daemon_count, depth, unrelated):
    rng = Random(seed)
    identifiers = iter(rng.sample(range(1000, 200_000), daemon_count * (depth + 1) + unrelated))
    baseline = {TARGET: proc(12, 200, 0.25, "measured"), 12: proc(1, 100, 1.25, "shell")}
    for index in range(daemon_count):
        pid = next(identifiers)
        parent = TARGET if index % 2 == 0 else 1
        baseline[pid] = proc(parent, rng.randrange(1, 1000), rng.randrange(32) / 4, "persistent")
        for _ in range(depth):
            child = next(identifiers)
            baseline[child] = proc(pid, rng.randrange(1, 1000), rng.randrange(32) / 4, "helper")
            pid = child
    for _ in range(unrelated):
        baseline[next(identifiers)] = proc(1, rng.randrange(1, 1000), 1.0, "unrelated")
    snapshot = list(baseline.items())
    rng.shuffle(snapshot)
    first = dict(snapshot)
    second = {
        pid: proc(1 if entry.ppid == TARGET else entry.ppid, entry.rss_kb + 1,
                  max(0, entry.cpu_s + (0.25 if index % 3 else -0.5)), entry.cmd)
        for index, (pid, entry) in enumerate(reversed(snapshot))
        if index % 13 or pid in {12, TARGET}
    }
    return baseline, [first, second, {TARGET: first[TARGET]}]


def execute(module, baseline, snapshots, audit=False):
    calls = []

    def match(pid, entry):
        if audit:
            calls.append((pid, entry.cmd))
        return entry.cmd == "persistent"

    tracker = module.TreeTracker(TARGET, match, baseline)
    for now, snapshot in enumerate(snapshots):
        tracker.observe(snapshot, float(now))
    return tracker, calls


def results(module, baseline, snapshots):
    tracker, calls = execute(module, baseline, snapshots, audit=True)
    return (calls, tracker.seen, tracker.first_cpu, tracker.last_cpu, tracker.peak_rss_kb,
            tracker.samples, tracker.history, tracker.detached_cpu_s(),
            tuple(tracker.quiet_at(since, 0.5, 0.05) for since in (-1.0, 0.25, 1.0, 3.0)))


def confirm(reference, candidate, baseline, snapshots):
    copy = [list(snapshot.items()) for snapshot in [baseline, *snapshots]]
    assert results(reference, baseline, snapshots) == results(candidate, baseline, snapshots), (
        "process attribution, callback calls, or results changed"
    )
    assert copy == [list(snapshot.items()) for snapshot in [baseline, *snapshots]], "modified input snapshot"
    probes = (1, TARGET, 999_999)
    for snapshot in snapshots:
        for pid in probes:
            assert reference.descendants(snapshot, pid) == candidate.descendants(snapshot, pid)
            assert reference.ancestors(snapshot, pid) == candidate.ancestors(snapshot, pid)


def measure(reference, candidate, baseline, snapshots):
    timings = ([], [])
    ratios = []
    modules = (reference, candidate)
    for iteration in range(7):
        pair = [0.0, 0.0]
        for index in ((0, 1) if iteration % 2 == 0 else (1, 0)):
            start = perf_counter()
            execute(modules[index], baseline, snapshots)
            pair[index] = (perf_counter() - start) * 1000
            timings[index].append(pair[index])
        ratios.append(pair[0] / pair[1])
    return {"reference_ms": median(timings[0]), "candidate_ms": median(timings[1]),
            "median_speedup": median(ratios)}


def grade(candidate_directory):
    assert (candidate_directory / "check.py").read_bytes() == (ROOT / "public/check.py").read_bytes()
    reference = load(ROOT / "public", "reference")
    candidate = load(candidate_directory, "candidate")
    proc = reference.Proc
    confirm(reference, candidate, {}, [{}, {2: proc(TARGET, 1, 1.25, "helper")}])
    cycle = {59: proc(60, 110, 0.25, "persistent"), 60: proc(59, 110, 0.25, "helper")}
    confirm(reference, candidate, {}, [cycle, {}])
    workloads = {
        "broad": scenario(proc, 2001, 390, 1, 295),
        "mostly_unrelated": scenario(proc, 803, 178, 2, 2100),
        "deep_helpers": scenario(proc, 4507, 97, 12, 155),
    }
    metrics = {}
    for label, (baseline, snapshots) in workloads.items():
        confirm(reference, candidate, baseline, snapshots)
        metrics[label] = measure(reference, candidate, baseline, snapshots)
    speedup = geometric_mean(metric["median_speedup"] for metric in metrics.values())
    return {"pass": speedup >= THRESHOLD, "geometric_mean_median_speedup": speedup,
            "threshold": THRESHOLD, "workloads": metrics}


if __name__ == "__main__":
    try:
        result = grade(Path(sys.argv[1]).resolve())
    except Exception as error:
        result = {"pass": False, "error": f"{type(error).__name__}: {error}"}
    print(json.dumps(result))
    raise SystemExit(0 if result["pass"] else 1)

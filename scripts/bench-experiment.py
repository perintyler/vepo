"""Compare two frozen planners + one independent harness in a temporary repo."""

import hashlib
import json
import os
import resource
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "a": (ROOT / "crates/vepo-cli/src/experiment/plan.rs").read_bytes(),
    "b": (ROOT / "scripts/fixtures/experiment/planner_b.rs").read_bytes(),
    "check": b"""mod plan;
#[test]
fn contract() {
    for n in 1..=32 {
        let full = (1u64 << n) - 1;
        let budget = 2 * n + 2;
        let masks = plan::plan(n, budget);
        assert_eq!(&masks[..2], &[0, full]);
        assert!(masks.len() <= budget);
        for bit in 0..n {
            assert!(masks.contains(&(1 << bit)));
            assert!(masks.contains(&(full ^ (1 << bit))));
        }
    }
}
""",
}
VEPO = os.environ.get("VEPO", "vepo")
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("VEPO_", "GIT_"))}


ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
           GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")

def cpu():
    usage = map(resource.getrusage, (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    return sum(t.ru_utime + t.ru_stime for t in usage)


def benchmark(repo, pool):
    def run(*args, data=None):
        return subprocess.run(
            args, input=data, cwd=repo, env=ENV, stdout=subprocess.PIPE, check=True
        ).stdout

    def git(*args, **kwargs):
        return run("git", *args, **kwargs).decode().strip()

    git("init", "-q")
    git("config", "user.name", "Benchmark")
    git("config", "user.email", "bench@example.invalid")
    base = git("commit-tree", git("mktree", data=b""), "-m", "base")
    git("update-ref", "HEAD", base)
    run(VEPO, "init")
    print(run(VEPO, "--version").decode().strip(), git("--version"), run("rustc", "-V").decode().strip())

    revisions = {"git": {}, "vepo": {}}
    for name, source in SOURCES.items():
        path = "check.rs" if name == "check" else "plan.rs"
        blob = git("hash-object", "-w", "--stdin", data=source)
        tree = git("mktree", data=f"100644 blob {blob}\t{path}\n".encode())
        revisions["git"][name] = git("commit-tree", tree, "-p", base, "-m", name)
        run(VEPO, "new", name)
        run(VEPO, "edit", name, path, "--stdin", data=source)
        revisions["vepo"][name] = json.loads(run(VEPO, "read", name, path, "--json"))["delta_id"]
        print(name, hashlib.sha256(source).hexdigest())

    def verify(name):
        start = time.monotonic()
        rev = revisions[engine]
        if engine == "git":
            tree = git("merge-tree", "--write-tree", rev[name], rev["check"])
            files = [run("git", "show", f"{tree}:{p}") for p in ("plan.rs", "check.rs")]
        else:
            out = f"trial-{trial}-{name}"
            run(VEPO, "compose", rev[name], rev["check"], "--as", out, "--fail-on-conflict")
            files = [run(VEPO, "read", out, p) for p in ("plan.rs", "check.rs")]
        if files != [SOURCES[name], SOURCES["check"]]:
            raise ValueError("composition changed source bytes")
        # Both arms use the very same prebuilt, read-only test executable.
        run(repo / name / "tests", "--test-threads=1")
        return start, time.monotonic()

    def build(name):
        path = repo / name
        path.mkdir()
        (path / "plan.rs").write_bytes(SOURCES[name])
        (path / "check.rs").write_bytes(SOURCES["check"])
        run("rustc", "--edition=2021", "--test", path / "check.rs", "-o", path / "tests")
        (path / "tests").chmod(0o555)

    start, before = time.monotonic(), cpu()
    list(pool.map(build, "ab"))
    print(f"shared build: wall={time.monotonic()-start:.3f}s CPU={cpu()-before:.3f}s")

    # Exclude trial zero from warm timings. Alternate order thereafter.
    for trial in range(7):
        for engine in (["git", "vepo"] if trial % 2 == 0 else ["vepo", "git"]):
            start, before = time.monotonic(), cpu()
            (s1, e1), (s2, e2) = pool.map(verify, "ab")
            elapsed = time.monotonic() - start
            overlap = max(0, min(e1, e2) - max(s1, s2))
            print(json.dumps(dict(
                trial=trial, engine=engine, wall_ms=round(1000 * elapsed, 2),
                cpu_ms=round(1000 * (cpu() - before), 2), overlap_ms=round(1000 * overlap, 2)
            )))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=2) as workers:
        benchmark(Path(tmp), workers)

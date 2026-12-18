"""Explore warm verification throughput on one disposable Linux Barry checkout.

Run from a clean Git root with a frozen /work pnpm install matching the Vepo image.
Set VEPO_PNPM_TOOLS as for prepare-pnpm. Save stdout outside the repository.
Example: python3 warm.py /path/to/vepo INSTALLATION gateway.json --jobs 1 2

Use gateway.json as a template for distinct edits to tracked TypeScript files.
Each case requires a unique old string and the exact expected passing test
count or a diagnostic with a TypeScript error code. Use trusted inputs only.
Preflight and warmup are outside timed batches. Only verification is timed.
outside_ms includes sandbox/setup, SDK verification and report parsing.
command_us is the entire virtual shell invocation, including those probes.
Overlap is measured both for outer invocations and inner check intervals.
Git gets a read-only file binding per edit and one freshly built shared SDK.
Both use private /tmp and Vite scratch. Other writes on Git may fail.
child_cpu_s measures the probe and checks in the namespace. launcher_rusage_s
measures outer resource usage and may overlap it. Do not sum these values.
No fallback, publication, retries or cancellations. Deltas retained for replay.
Storage is allocated disk before/after, excluding transient tmpfs and memory.
"""
import argparse
import concurrent.futures
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import statistics
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bench_guard


def emit(**data):
    print(json.dumps(data), flush=True)


def require(condition, context):
    if not condition:
        raise ValueError(context)


def output(*args, **kwargs):
    return subprocess.check_output(args, **kwargs).decode().strip()


def validate(head, installation):
    require(output("git", "rev-parse", "HEAD") == head, "HEAD changed")
    output("git", "diff", "--exit-code", head, "--")
    other = output("git", "ls-files", "--others", "-z", "--exclude=/.vepo/")
    extras = {p for p in other.split("\0") if p}
    image = Path(".vepo/pnpm") / installation
    # Compare every link, byte and executable flag against the same package
    # image used by Vepo. Its binary payload stores unique bodies in index order.
    bodies = {}
    with (image / "packages.bin").open("rb") as blob:
        for name, member in json.loads((image / "index.json").read_bytes()):
            require(name in extras, name)
            extras.remove(name)
            path = Path(name)
            if "Link" in member:
                require(os.readlink(path) == member["Link"], name)
            else:
                meta = member["File"]
                digest = meta["digest"]
                if digest not in bodies:
                    bodies[digest] = blob.tell()
                    blob.seek(meta["len"], 1)
                end = blob.tell()
                blob.seek(bodies[digest])
                require(not path.is_symlink() and path.is_file()
                        and bool(path.stat().st_mode & 0o111) == meta["executable"]
                        and path.read_bytes() == blob.read(meta["len"]), name)
                blob.seek(end)
        require(not blob.read(1), "unexpected dependency bytes")
    require(not extras, sorted(extras)[:10])


# Measure child CPU inside the PID namespace. The outer process may not
# inherit rusage for descendants of bubblewrap's namespace supervisor.
TIMED = ["/usr/bin/python3", "-IB", "-c", """
import resource, subprocess, sys
status = subprocess.call(sys.argv[1:])
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
print("child_cpu_s=" + str(usage.ru_utime + usage.ru_stime), flush=True)
sys.exit(status)
"""]


def sandbox(sdk):
    tools = Path(os.environ["VEPO_PNPM_TOOLS"]).resolve()
    argv = ["/usr/bin/bwrap", "--die-with-parent", "--unshare-user", "--unshare-pid",
            "--unshare-ipc", "--unshare-net", "--ro-bind", "/usr", "/usr",
            "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--symlink", "usr/bin", "/bin", "--dev", "/dev", "--proc", "/proc",
            "--tmpfs", "/tmp", "--dir", "/tmp/home", "--setenv", "HOME", "/tmp/home",
            "--setenv", "TMPDIR", "/tmp", "--setenv", "PATH", "/tools:/usr/bin:/bin",
            "--setenv", "CI", "true", "--setenv", "USER", "vepo",
            "--setenv", "pnpm_config_verify_deps_before_run", "error",
            "--ro-bind", tools / "node", "/tools/node", "--ro-bind", tools / "pnpm", "/tools/pnpm",
            "--ro-bind", "/etc/hosts", "/etc/hosts", "--ro-bind", "/etc/ssl/openssl.cnf",
            "/etc/ssl/openssl.cnf", "--ro-bind", Path.cwd(), "/work",
            "--tmpfs", "/work/.git", "--tmpfs", "/work/.vepo", "--chdir", "/work"]
    # Only scratch can be written during the clean SDK build. No source copy.
    children = []
    for p in sorted(Path("sdk").iterdir()):
        require(not p.is_symlink() and p.name != "dist", p)
        children.extend(["--ro-bind", p.resolve(), f"/work/{p}"])
    built = subprocess.run([*argv, "--bind", sdk, "/work/sdk", *children,
                    "--", *TIMED, "node", "sdk/scripts/build.mjs"], env={}, check=True,
                   stdout=subprocess.PIPE, text=True)
    emit(build_child_cpu_s=float(built.stdout.split("child_cpu_s=")[-1]))
    require((sdk / "dist").is_dir(), "missing clean SDK")
    return argv + ["--tmpfs", "/work/sdk", *children,
                   "--ro-bind", sdk / "dist", "/work/sdk/dist"]


CHECK = r"""
set -eu
printf '%s  %s\n' "$4" "$3" | sha256sum --status -c -
printf 'sdk='
find sdk/dist -type f -print0 >/tmp/files
test -s /tmp/files
sort -z /tmp/files | xargs -0 sha256sum >/tmp/sums
sha256sum /tmp/sums
printf 'start=%s\n' "$(date +%s%N)"
rc=0
pnpm --dir "$1" typecheck || rc=$?
printf '\ntypecheck=%s:%s\n' "$rc" "$(date +%s%N)"
[ "$rc" = 0 ] || exit "$rc"
pnpm --dir "$1" run test "$2" --reporter=json --outputFile=/tmp/tests.json || rc=$?
printf '\nvitest=%s:%s\n' "$rc" "$(date +%s%N)"
[ "$rc" = 0 ] || exit "$rc"
node -e 'let r=require("/tmp/tests.json")
if(!r.success || r.numTotalTests!==r.numPassedTests || !r.numPassedTests) process.exit(1)
if(!r.testResults.length || !r.testResults.every(t=>t.name.endsWith("/"+process.argv[1]))) process.exit(1)
console.log("passed="+r.numPassedTests)' "$2"
"""


def measure(argv, virtual, task, head, installation):
    start = time.monotonic_ns()
    run = subprocess.run(argv, capture_output=True, text=True, env=None if virtual else {})
    stop = time.monotonic_ns()
    out, marker, child_cpu = run.stdout.rpartition("child_cpu_s=")
    require(marker, (run.stdout[-800:], run.stderr[-800:]))
    receipt = {}
    if virtual:
        last = run.stderr.strip().splitlines()[-1:] or [""]
        receipt = dict(re.findall(r"(\w+)=(\S+)", last[0]))
    sdk = re.search(r"^sdk=([0-9a-f]{64}) ", out, re.M)
    begin = re.search(r"^start=(\d+)$", out, re.M)
    tsc = re.search(r"^typecheck=(\d+):(\d+)$", out, re.M)
    test = re.search(r"^vitest=(\d+):(\d+)$", out, re.M)
    reject = task.get("reject")
    if reject:
        ok = tsc and int(tsc[1]) == run.returncode in (1, 2) and reject in out + run.stderr and not test
    else:
        ok = (tsc and tsc[1] == "0" and test and test[1] == "0" and not run.returncode
              and out.rstrip().endswith("\npassed=" + str(task["passed"])))
    if virtual:
        ok = (ok and receipt.get("base") == head and receipt.get("delta") == task["id"]
              and receipt.get("installation") == installation and receipt.get("retired") == "true"
              and receipt.get("exit") == str(run.returncode)
              and re.fullmatch("[0-9a-f]{64}", receipt.get("build", ""))
              and re.fullmatch("[0-9a-f]{64}", receipt.get("producer", ""))
              and receipt.get("attempt") and int(receipt.get("command_us", 0)) > 0
              and receipt.get("reuse") in ("false", "true"))
    require(ok and sdk and begin, (task["id"], out[-1500:], run.stderr[-1500:]))
    end = int((test or tsc)[2])
    inner = end - int(begin[1])
    require(0 < inner <= stop - start, "clock skew")
    return dict(id=task["id"], child_cpu_s=float(child_cpu), rejected=bool(reject), receipt=receipt, sdk=sdk[1],
                start_ns=start, stop_ns=stop, checks_start_ns=int(begin[1]), checks_stop_ns=end,
                exit=run.returncode, latency_ms=(stop-start)/1e6,
                typecheck_ms=(int(tsc[2])-int(begin[1]))/1e6,
                vitest_ms=(end-int(tsc[2]))/1e6, outside_ms=(stop-start-inner)/1e6)


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime + time.process_time()


def batch(tasks, width, side, run):
    start, before = time.monotonic(), cpu()
    with concurrent.futures.ThreadPoolExecutor(width) as pool:
        rows = list(pool.map(lambda task: run(side, task), tasks))
    elapsed, cost = time.monotonic() - start, cpu() - before

    def peak(prefix):
        edges = sorted((r[prefix + k], sign) for r in rows
                       for k, sign in (("start_ns", 1), ("stop_ns", -1)))
        active = high = 0
        for _, change in edges:
            active += change
            high = max(active, high)
        return high

    return dict(rows=rows, wall_s=elapsed, launcher_rusage_s=cost, child_cpu_s=sum(r["child_cpu_s"] for r in rows), peak_invocations=peak(""),
                peak_checks=peak("checks_"),
                mean_invocations=sum(r["latency_ms"] for r in rows)/1000/elapsed,
                median_ms=statistics.median(r["latency_ms"] for r in rows))


def storage(scratch):
    return {str(p): int(output("du", "-sx", "-B1", p).split()[0])
            for p in (Path.cwd(), Path(".vepo"), scratch)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("vepo", type=Path)
    parser.add_argument("installation")
    parser.add_argument("cases", type=Path)
    parser.add_argument("--jobs", nargs="+", type=int, default=[1])
    args = parser.parse_args()
    binary = args.vepo.resolve(strict=True)
    head = output("git", "rev-parse", "HEAD")
    tasks = json.loads(args.cases.read_bytes())
    require(sys.platform == "linux" and Path(".git").is_dir(), "Linux Git checkout required")
    require(re.fullmatch("[0-9a-f]{64}", args.installation), "invalid installation")
    require(1 <= min(args.jobs) <= max(args.jobs) <= min(32, len(tasks)), "invalid width")
    validate(head, args.installation)
    require(Path(os.environ["VEPO_PNPM_TOOLS"]).is_absolute(), "absolute tools path required")
    with tempfile.TemporaryDirectory(prefix="warm-") as tmp, contextlib.ExitStack() as cleanup:
        scratch = Path(tmp)
        sdk = scratch / "sdk"
        sdk.mkdir()
        build_start, before = time.monotonic(), cpu()
        git = sandbox(sdk)
        emit(clean_git_build_s=time.monotonic()-build_start, clean_git_build_launcher_rusage_s=cpu()-before)
        seen = set()
        for i, task in enumerate(tasks):
            path = Path(task["path"])
            require(path.is_relative_to("engine") and ".." not in path.parts
                    and path.suffix == ".ts" and path.resolve() == Path.cwd()/path, path)
            require("node_modules" not in path.parts and str(path).startswith(task["workspace"] + "/")
                    and re.fullmatch(r"engine/[a-z0-9_-]+", task["workspace"]), path)
            require(task.get("reject") and re.search(r"TS[0-9]{4}", task["reject"])
                    or task.get("passed", 0) > 0 and "reject" not in task, task)
            output("git", "ls-files", "--error-unmatch", "--", path)
            source = path.read_bytes().decode()
            require(task["old"] and source.count(task["old"]) == 1 and task["old"] != task["new"], path)
            edited = source.replace(task["old"], task["new"]).encode()
            key = (path, edited)
            require(key not in seen, "duplicate work")
            seen.add(key)
            file = scratch / str(i)
            file.write_bytes(edited)
            name = f"{scratch.name}-{i}"
            output(binary, "new", name, "--base", head)
            output(binary, "edit", name, path, "--stdin", input=edited)
            row = json.loads(output(binary, "read", name, path, "--json"))
            require(row["content"].encode() == edited, "edit mismatch")
            task.update(id=row["delta_id"], name=name, binding=str(file),
                        sha256=hashlib.sha256(edited).hexdigest())
        binary_hash = hashlib.sha256(binary.read_bytes()).hexdigest()
        emit(head=head, tasks=tasks, installation=args.installation, jobs=args.jobs,
             binary_sha256=binary_hash,
             root=str(Path.cwd()), git_scratch=tmp, virtual_mounts=".vepo/pnpm-runs",
             allocated_bytes=storage(scratch))

        # Empty mountpoints permit Vite to use private writable caches
        # below a read-only dependency tree. Never hide an existing cache.
        for workspace in sorted({t["workspace"] for t in tasks}):
            for name in (".vite", ".vite-temp"):
                cache = Path(workspace) / "node_modules" / name
                require(cache.resolve() == Path.cwd()/cache, cache)
                cache.mkdir()
                cleanup.callback(cache.rmdir)
                git.extend(["--tmpfs", "/work/" + str(cache)])

        def run(side, task):
            virtual = side == "virtual"
            if virtual:
                cmd = [binary, "run", task["id"], "--installation", args.installation,
                       "--no-capture", "--sdk-build"]
            else:
                cmd = git + ["--ro-bind", task["binding"], "/work/" + task["path"]]
            cmd.extend(["--", *TIMED, "sh", "-c", CHECK, "probe", task["workspace"], task["test"],
                        task["path"], task["sha256"]])
            return measure(cmd, virtual, task, head, args.installation)

        attempts = set()
        for index, width in enumerate([1] + args.jobs):
            sides = ["git", "virtual"] if index % 2 == 0 else ["virtual", "git"]
            pair = {side: batch(tasks, width, side, run) for side in sides}
            require(len({r["sdk"] for b in pair.values() for r in b["rows"]}) == 1, "SDK mismatch")
            for g, v in zip(pair["git"]["rows"], pair["virtual"]["rows"]):
                require(g["exit"] == v["exit"], "exit mismatch")
                attempt = v["receipt"]["attempt"]
                require(attempt not in attempts, "duplicate attempt")
                attempts.add(attempt)
            require(hashlib.sha256(binary.read_bytes()).hexdigest() == binary_hash, "changed executable")
            validate(head, args.installation)
            for task in tasks:
                current = json.loads(output(binary, "read", task["name"], task["path"], "--json"))
                require(current["delta_id"] == task["id"], "task superseded")
            rejected = sum(r["rejected"] for r in pair["git"]["rows"])
            for result in pair.values():
                result["delivered_per_s"] = (len(tasks)-rejected)/result["wall_s"]
            emit(warmup=index == 0, jobs=width, order=sides, results=pair,
                 delivered=len(tasks)-rejected, rejected=rejected, retries=0,
                 allocated_bytes=storage(scratch), load=bench_guard.record())


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("warm", main))

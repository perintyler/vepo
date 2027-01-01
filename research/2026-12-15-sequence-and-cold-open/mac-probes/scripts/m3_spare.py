#!/usr/bin/env python3
"""Measurement 3: spare directories on APFS. macOS port of cold-open-probes p2_setup.sh / p2_run.sh.
Refill = clone the whole seed worktree; claim = rename + private worktree admin dir + cloned copy of the seed's index +
gitfile; then the first `git status --porcelain` under default settings or core.checkStat=minimal + core.trustctime=false.
Usage: m3_spare.py setup | m3_spare.py run <kind: clonefile|cpcp|cpc> <mode: default|minimal> <n> <tag>"""
import os, sys, subprocess, time, ctypes, resource, shutil

B = os.path.expanduser("~/work/m.noindex/p3")
REPO = os.path.expanduser("~/work/m.noindex/linux")
SEED = f"{B}/seed"
SEEDIDX = f"{REPO}/.git/worktrees/seed/index"
OUT = f"{B}/out"
libc = ctypes.CDLL("/usr/lib/libSystem.dylib", use_errno=True)
MINIMAL = ["-c", "core.checkStat=minimal", "-c", "core.trustctime=false"]


def sh(c):
    return subprocess.run(c, shell=True, text=True, capture_output=True)


def avail_kb():
    sh("sync")
    return int(sh("df -k " + B).stdout.splitlines()[1].split()[3])


def timed_status(cwd, extra):
    """Run git status in a child; return ms, lines, child user/sys s, block input ops, max rss."""
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    t = time.perf_counter()
    r = subprocess.run(["git", *extra, "status", "--porcelain"], cwd=cwd, text=True, capture_output=True)
    ms = (time.perf_counter() - t) * 1000
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(ms=round(ms, 1), lines=len(r.stdout.splitlines()), user_s=round(r1.ru_utime - r0.ru_utime, 3),
                sys_s=round(r1.ru_stime - r0.ru_stime, 3), inblock=r1.ru_inblock - r0.ru_inblock)


def log(line):
    print(line, flush=True)
    with open(f"{OUT}/m3.txt", "a") as fh:
        fh.write(line + "\n")


if sys.argv[1] == "setup":
    shutil.rmtree(B, ignore_errors=True)
    os.makedirs(OUT)
    sh(f"git -C {REPO} worktree remove --force {SEED}; git -C {REPO} worktree prune")
    r = sh(f"git -C {REPO} worktree add -q --detach {SEED} HEAD")
    print("worktree add rc", r.returncode, r.stderr.strip())
    time.sleep(3)
    for k in range(3):
        print("seed status", timed_status(SEED, []))
    print("seed files", sh(f"find {SEED} -type f | wc -l").stdout.strip(), "index bytes", os.path.getsize(SEEDIDX))
    sys.exit(0)

_, _, KIND, MODE, N, TAG = sys.argv
N = int(N)
commit = sh(f"git -C {REPO} rev-parse HEAD").stdout.strip()
for i in range(1, N + 1):
    spare = f"{B}/spare-{TAG}-{i}"
    dest = f"{B}/claimed-{TAG}-{i}"
    adm = f"{REPO}/.git/worktrees/p3-{TAG}-{i}"
    for p in (spare, dest):
        shutil.rmtree(p, ignore_errors=True)
    sh(f"rm -rf {adm}")
    time.sleep(1)
    load = sh("sysctl -n vm.loadavg").stdout.strip()
    a0 = avail_kb()
    t = time.perf_counter()
    if KIND == "clonefile":
        rc = libc.clonefile(SEED.encode(), spare.encode(), 0)
        err = ctypes.get_errno() if rc else 0
    elif KIND == "cpcp":
        rc = subprocess.run(["cp", "-c", "-R", "-p", SEED, spare]).returncode; err = 0
    elif KIND == "cpc":
        rc = subprocess.run(["cp", "-c", "-R", SEED, spare]).returncode; err = 0
    refill = (time.perf_counter() - t) * 1000
    a1 = avail_kb()
    log(f"{TAG} {i} kind={KIND} refill_ms={refill:.1f} rc={rc} errno={err} disk_growth_mb={(a0 - a1) / 1024:.1f} load=[{load}]")
    time.sleep(2.2)  # timestamps settle before any index is copied or read
    t = time.perf_counter()
    os.rename(spare, dest)
    os.makedirs(adm)
    open(f"{adm}/HEAD", "w").write(commit + "\n")
    open(f"{adm}/commondir", "w").write("../..\n")
    open(f"{adm}/gitdir", "w").write(f"{dest}/.git\n")
    open(f"{adm}/locked", "w").write("probe\n")
    subprocess.run(["cp", "-c", "-p", SEEDIDX, f"{adm}/index"])
    open(f"{dest}/.git", "w").write(f"gitdir: {adm}\n")
    claim = (time.perf_counter() - t) * 1000
    extra = MINIMAL if MODE == "minimal" else []
    first = timed_status(dest, extra)
    repeat = timed_status(dest, extra)
    log(f"{TAG} {i} claim_ms={claim:.2f} mode={MODE} first={first} repeat={repeat}")
    if MODE == "minimal" and i == 1:
        log(f"{TAG} {i} then_default_after_minimal={timed_status(dest, [])}")
    # mtime check on one file
    s0 = os.stat(f"{SEED}/Makefile"); s1 = os.stat(f"{dest}/Makefile")
    log(f"{TAG} {i} Makefile mtime seed={s0.st_mtime_ns} clone={s1.st_mtime_ns} ino {s0.st_ino}->{s1.st_ino} ctime {s0.st_ctime_ns}->{s1.st_ctime_ns}")
    t = time.perf_counter()
    shutil.rmtree(dest, ignore_errors=True)
    sh(f"rm -rf {adm}")
    log(f"{TAG} {i} cleanup_ms={(time.perf_counter() - t) * 1000:.0f}")
print("DONE", flush=True)

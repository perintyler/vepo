#!/usr/bin/env python3
"""Measurement 1b: `git status --porcelain` inside a live Slot (old and new binary) vs a plain `git worktree` of the same
commit, kernel, interleaved; then the same Slot directories after release. Port of post-fix-verification i2_status.sh.
Usage: m1b_status.py <old> <new> <rounds>"""
import os, sys, subprocess, time, shutil, statistics, collections

OLD, NEW, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
W = os.path.expanduser("~/work/m.noindex/p1b")
SRC = os.path.expanduser("~/work/m.noindex/linux")
BIN = {"old": OLD, "new": NEW}
OUT = f"{W}/out"


def sh(c):
    return subprocess.run(c, shell=True, text=True, capture_output=True)


def env(tag):
    h = f"{W}/{tag}/state"
    e = dict(os.environ)
    e.update(VEPO_NO_SHIM="1", VEPO_LAZY_SLOT="0", VEPO_SKELETON_DIR=f"{h}/sk", VEPO_CACHE_DIR=f"{h}/cache",
             VEPO_INDEX_DIR=f"{h}/index", VEPO_DEP_CACHE_DIR=f"{h}/deps")
    return e


def vepo(tag, *a):
    return subprocess.run([BIN[tag], *a], cwd=f"{W}/{tag}/linux", env=env(tag), text=True, capture_output=True)


def status(d):
    t = time.perf_counter()
    r = subprocess.run(["git", "-C", d, "status", "--porcelain"], text=True, capture_output=True)
    return (time.perf_counter() - t) * 1000, len(r.stdout.splitlines())


res = collections.defaultdict(list)


def one(label, d):
    ms, lines = status(d)
    res[label].append(ms)
    with open(f"{OUT}/status.txt", "a") as fh:
        fh.write(f"{label} status_ms={ms:.2f} lines={lines}\n")


shutil.rmtree(W, ignore_errors=True)
os.makedirs(OUT)
for tag in ("old", "new", "git"):
    os.makedirs(f"{W}/{tag}")
    sh(f"cp -c -R -p {SRC} {W}/{tag}/linux; rm -rf {W}/{tag}/linux/.git/worktrees {W}/{tag}/linux/.vepo; git -C {W}/{tag}/linux worktree prune")
r = sh(f"git -C {W}/git/linux worktree add -q --detach {W}/wt HEAD")
print("worktree rc", r.returncode, r.stderr.strip())
S = {}
for tag in ("old", "new"):
    print(tag, vepo(tag, "--version").stdout.strip(), "init", vepo(tag, "init").returncode, "new", vepo(tag, "new", "g").returncode)
    r = vepo(tag, "slot", "create", "g")
    S[tag] = r.stdout.strip().splitlines()[-1]
    print(tag, "slot", S[tag], "rc", r.returncode, flush=True)
time.sleep(3)
for d in (S["old"], S["new"], f"{W}/wt"):
    for k in range(3):
        print("settle", d, k, "%.1f ms lines=%d" % status(d), flush=True)
time.sleep(30)
print("leases alive:", sh("pgrep -fl 'lease start g '").stdout.strip(), flush=True)
for d in (S["old"], S["new"], f"{W}/wt"):
    g = lambda k: sh(f"git -C {d} config {k}").stdout.strip()
    print("config", d, "untrackedCache=", g("core.untrackedCache"), "fsmonitor=", g("core.fsmonitor"),
          "checkStat=", g("core.checkStat"), "manyFiles=", g("feature.manyFiles"),
          "splitIndex=", g("core.splitIndex"), flush=True)
print("load", sh("uptime").stdout.strip(), flush=True)
for i in range(1, N + 1):
    one("old_live", S["old"]); one("new_live", S["new"]); one("worktree", f"{W}/wt")
for tag in ("old", "new"):
    vepo(tag, "slot", "remove", "g")
time.sleep(3)
print("leases alive after release:", sh("pgrep -fl 'lease start g '").stdout.strip() or "none", flush=True)
for i in range(1, N + 1):
    one("old_released", S["old"]); one("new_released", S["new"]); one("worktree_b", f"{W}/wt")
for k, v in res.items():
    print(f"{k:14s} n={len(v)} median={statistics.median(v):8.2f} min={min(v):8.2f} max={max(v):8.2f}")
print("DONE")

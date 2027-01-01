#!/usr/bin/env python3
"""Measurement 1d: live-Slot `git status` vs plain worktree, one pair at a time (two kernel trees fit in the vnode cache,
three do not; see m1c). Reopens the released Slots from m1b (warm), waits 30 s, times N interleaved rounds, releases.
Usage: m1d_pairs.py <old> <new> <rounds>"""
import os, sys, subprocess, time, statistics
OLD, NEW, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
W = os.path.expanduser("~/work/m.noindex/p1b")
BIN = {"old": OLD, "new": NEW}
def env(tag):
    h = f"{W}/{tag}/state"; e = dict(os.environ)
    e.update(VEPO_NO_SHIM="1", VEPO_LAZY_SLOT="0", VEPO_SKELETON_DIR=f"{h}/sk", VEPO_CACHE_DIR=f"{h}/cache",
             VEPO_INDEX_DIR=f"{h}/index", VEPO_DEP_CACHE_DIR=f"{h}/deps"); return e
def vepo(tag, *a): return subprocess.run([BIN[tag], *a], cwd=f"{W}/{tag}/linux", env=env(tag), text=True, capture_output=True)
def st(d):
    t = time.perf_counter(); r = subprocess.run(["git", "-C", d, "status", "--porcelain"], capture_output=True, text=True)
    return (time.perf_counter() - t) * 1000, len(r.stdout.splitlines())
for tag in ("new", "old", "new", "old"):
    r = vepo(tag, "slot", "create", "g"); S = r.stdout.strip().splitlines()[-1]
    time.sleep(30)
    alive = subprocess.run(["pgrep", "-f", f"{W}/{tag}/linux lease start g "], capture_output=True, text=True).stdout.strip()
    load = subprocess.run(["sysctl", "-n", "vm.loadavg"], capture_output=True, text=True).stdout.strip()
    for _ in range(2): st(S); st(f"{W}/wt")
    a, b, lines = [], [], set()
    for _ in range(N):
        x, l1 = st(S); y, l2 = st(f"{W}/wt"); a.append(x); b.append(y); lines |= {l1, l2}
    f = lambda v: f"median={statistics.median(v):.1f} min={min(v):.1f} max={max(v):.1f}"
    print(f"{tag}_live n={N} {f(a)} | worktree {f(b)} | lines={lines} lease_pid={alive or 'NONE'} load={load}", flush=True)
    vepo(tag, "slot", "remove", "g"); time.sleep(3)
print("DONE")

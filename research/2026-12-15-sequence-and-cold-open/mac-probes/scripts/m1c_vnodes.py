#!/usr/bin/env python3
"""Measurement 1c: is `git status` slowed by interleaving several kernel trees (vnode cache)? Released Slots + worktree
from m1b. Rounds of `git status --porcelain` over 1, 2 and 3 directories. Usage: m1c_vnodes.py <rounds>"""
import os, sys, subprocess, time, statistics
W = os.path.expanduser("~/work/m.noindex/p1b")
D = {"old": f"{W}/old/state/sk/linux/slot-0", "new": f"{W}/new/state/sk/linux/slot-0", "wt": f"{W}/wt"}
N = int(sys.argv[1])


def sysctl(k):
    return subprocess.run(["sysctl", "-n", k], text=True, capture_output=True).stdout.strip()


def st(d):
    t = time.perf_counter()
    subprocess.run(["git", "-C", d, "status", "--porcelain"], capture_output=True)
    return (time.perf_counter() - t) * 1000


print("kern.maxvnodes", sysctl("kern.maxvnodes"), "num_vnodes", sysctl("kern.num_vnodes"), "load", sysctl("vm.loadavg"))
for combo in (["wt"], ["old"], ["wt", "old"], ["wt", "old", "new"], ["old"], ["wt"]):
    res = {k: [] for k in combo}
    for _ in range(2):  # warm-up round
        for k in combo: st(D[k])
    for _ in range(N):
        for k in combo: res[k].append(st(D[k]))
    print("+".join(combo), " ".join(f"{k}: median={statistics.median(v):.1f} min={min(v):.1f} max={max(v):.1f}" for k, v in res.items()),
          "num_vnodes", sysctl("kern.num_vnodes"), flush=True)

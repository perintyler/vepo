#!/usr/bin/env python3
"""Summarize raw/m2_timing.jsonl. Usage: m2_summ.py file"""
import sys, json, statistics, collections
R = collections.defaultdict(list); E = []
f = lambda v: f"{statistics.median(v):9.1f} ({min(v):.1f}-{max(v):.1f}) n={len(v)}"
for l in open(sys.argv[1]):
    r = json.loads(l)
    if "event" in r: E.append(r); continue
    if r["op"] == "mount": R[("mount", "", "ms")].append(r["ms"]); continue
    R[(r["op"], r["where"], "cold")].append(r["cold_ms"]); R[(r["op"], r["where"], "warm")] += r["warm_ms"]
    R[(r["op"], r["where"], "rc")].append(r["rc"] if isinstance(r["rc"], int) else 99)
    if "mount_ms" in r: R[("mount_in_ops", "", "ms")].append(r["mount_ms"])
for k, v in sorted(R.items()): print(f"{'/'.join(k):28s} {f(v)}")
for e in E: print(e)

#!/usr/bin/env python3
"""Summarize raw/m3/m3.log: refill, claim, first/repeat status per kind and mode. Usage: m3_summ.py m3.log"""
import sys, re, ast, statistics, collections
R = collections.defaultdict(list)
for line in open(sys.argv[1]):
    m = re.match(r"(\w+)-(\w+)-r\d+ 1 (.*)", line)
    if not m: continue
    k, mode, rest = m.groups()
    if rest.startswith("kind="):
        d = dict(x.split("=", 1) for x in rest.split()[:5])
        R[(k, "refill_ms")].append(float(d["refill_ms"])); R[(k, "disk_mb")].append(float(d["disk_growth_mb"]))
    elif rest.startswith("claim_ms"):
        R[(k, "claim_ms")].append(float(rest.split()[0].split("=")[1]))
        for which in ("first", "repeat"):
            dd = ast.literal_eval(re.search(which + r"=(\{[^}]*\})", rest).group(1))
            R[(k, f"{mode}_{which}_ms")].append(dd["ms"]); R[(k, f"{mode}_{which}_user_s")].append(dd["user_s"])
    elif rest.startswith("then_default"):
        dd = ast.literal_eval(rest.split("=", 1)[1]); R[(k, "default_after_minimal_ms")].append(dd["ms"])
    elif rest.startswith("Makefile"):
        s, c = re.search(r"seed=(\d+) clone=(\d+)", rest).groups(); R[(k, "mtime_preserved")].append(int(s == c))
for (k, f), v in sorted(R.items()):
    print(f"{k:10s} {f:28s} n={len(v):2d} median={statistics.median(v):10.2f} min={min(v):10.2f} max={max(v):10.2f}")

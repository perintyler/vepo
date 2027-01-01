#!/usr/bin/env python3
"""Summarize 'label<N> key=value ...' lines: median/min/max per (label-stem, key). Usage: summ.py file..."""
import sys, re, statistics, collections
d = collections.OrderedDict()
for f in sys.argv[1:]:
    for line in open(f, errors="replace"):
        p = line.split()
        if not p: continue
        stem = re.sub(r"\d+$", "", p[0])
        for kv in p[1:]:
            m = re.fullmatch(r"(\w+)=(-?\d+(\.\d+)?)", kv)
            if m: d.setdefault((f, stem, m.group(1)), []).append(float(m.group(2)))
for (f, s, k), v in d.items():
    print(f"{f} {s:12s} {k:10s} n={len(v)} median={statistics.median(v):10.2f} min={min(v):10.2f} max={max(v):10.2f}")

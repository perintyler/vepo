#!/usr/bin/env python3
"""Summarize '<name> <ms> ...' lines across sample files: median and range."""
import sys, statistics, collections, re
d = collections.OrderedDict()
for f in sys.argv[1:]:
    for line in open(f, errors="replace"):
        p = line.split()
        if len(p) >= 2 and re.fullmatch(r"-?\d+(\.\d+)?", p[1]):
            d.setdefault(p[0], []).append(float(p[1]))
for k, v in d.items():
    print(f"{k:34s} n={len(v)} median={statistics.median(v):12.2f} min={min(v):12.2f} max={max(v):12.2f}")

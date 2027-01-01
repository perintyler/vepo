#!/usr/bin/env python3
"""Phase medians from <out>/<label>.lease.stderr (vepo-slot-phase NAME MICROS) against wall.txt. Usage: phases.py outdir"""
import sys, re, os, statistics, collections
out = sys.argv[1]
wall = {}
for line in open(os.path.join(out, "wall.txt")):
    m = re.match(r"(\S+) wall_ms=(\S+)", line)
    if m: wall[m.group(1)] = float(m.group(2))
for kind in ("cold", "warm"):
    rows = collections.OrderedDict()
    for label in sorted((k for k in wall if re.fullmatch(kind + r"\d+", k)), key=lambda s: int(re.sub(r"\D", "", s))):
        ph = collections.OrderedDict()
        for suffix in ("client.stderr", "lease.stderr"):
            p = os.path.join(out, f"{label}.{suffix}")
            if not os.path.exists(p): continue
            for line in open(p, errors="replace"):
                m = re.match(r"vepo-slot-phase (\S+) (\d+)", line)
                if m: ph[m.group(1)] = int(m.group(2)) / 1000
        rows.setdefault("WALL", []).append(wall[label])
        for k, v in ph.items(): rows.setdefault(k, []).append(v)
        if "daemon_ready" in ph:
            rows.setdefault("wall - daemon_ready", []).append(wall[label] - ph["daemon_ready"])
            rows.setdefault("daemon_ready % of wall", []).append(100 * ph["daemon_ready"] / wall[label])
    print(f"== {kind}")
    for k, v in rows.items():
        print(f"{k:28s} n={len(v)} median={statistics.median(v):10.2f} min={min(v):10.2f} max={max(v):10.2f}")

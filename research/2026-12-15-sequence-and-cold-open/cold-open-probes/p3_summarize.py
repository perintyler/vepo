#!/usr/bin/env python3
"""Probe 3: per-phase median/range for cold and warm samples from an out/ directory."""
import sys, re, glob, statistics, collections, os
out = sys.argv[1]
wall = {}
for line in open(os.path.join(out, "wall.txt")):
    m = re.match(r"(\S+) wall_ms=(\S+) .*start_epoch_us=(\d+) end_epoch_us=(\d+)", line)
    if m: wall[m.group(1)] = (float(m.group(2)), int(m.group(3)), int(m.group(4)))
for kind in ("cold", "warm"):
    rows = collections.OrderedDict()
    for label in sorted(k for k in wall if re.fullmatch(kind + r"\d+", k)):
        w, s_us, e_us = wall[label]
        ph = {}
        for suffix in ("client.stderr", "lease.stderr"):
            for line in open(os.path.join(out, f"{label}.{suffix}")):
                m = re.match(r"vepo-slot-phase (\S+) (\d+) at=(\d+)", line)
                # the lease log directory holds earlier leases' logs too: keep only lines stamped inside this create
                if m and s_us - 1000 <= int(m.group(3)) <= e_us + 1000: ph[m.group(1)] = (int(m.group(2)) / 1000, int(m.group(3)))
        if not ph: continue
        d = collections.OrderedDict()
        d["WALL (shell, ms)"] = w
        d["cli start -> before spawn"] = (ph["client_before_spawn"][1] - s_us) / 1000
        d["spawn -> daemon entry"] = (ph["daemon_entry"][1] - ph["client_before_spawn"][1]) / 1000
        for k in ("store_resolve", "mount_check_deps", "mount_acquire_slot", "mount_ensure_slot_warm"):
            d[k] = ph[k][0]
        d["projection (whole mount)"] = ph["projection"][0]
        d["projection minus 3 mount spans"] = ph["projection"][0] - sum(ph[k][0] for k in ("mount_check_deps", "mount_acquire_slot", "mount_ensure_slot_warm"))
        for k in ("service_lease", "watcher", "slot_meta_cargo_prewarm_spawn", "classifier", "dep_env_key", "current_head"):
            d[k] = ph[k][0]
        d["cum: daemon entry -> socket bound"] = ph["cum_socket_bound"][0]
        d["cum: daemon entry -> first accept"] = ph["cum_first_accept"][0]
        d["first accept -> client ready"] = (ph["client_spawn_to_ready"][1] - ph["cum_first_accept"][1]) / 1000
        d["client spawn -> ready"] = ph["client_spawn_to_ready"][0]
        d["client ready -> cli exit"] = (e_us - ph["client_spawn_to_ready"][1]) / 1000
        add = ["cli start -> before spawn", "spawn -> daemon entry", "store_resolve", "projection (whole mount)", "service_lease", "watcher",
               "slot_meta_cargo_prewarm_spawn", "classifier", "dep_env_key", "current_head", "first accept -> client ready", "client ready -> cli exit"]
        d["SUM of additive spans"] = sum(d[k] for k in add)
        d["unexplained (wall - sum)"] = w - d["SUM of additive spans"]
        d["old-style traced (projection+watcher)"] = d["projection (whole mount)"] + d["watcher"]
        d["old-style traced share of wall %"] = 100 * d["old-style traced (projection+watcher)"] / w
        for k, v in d.items(): rows.setdefault(k, []).append(v)
    print(f"== {kind}")
    for k, v in rows.items():
        print(f"{k:40s} n={len(v)} median={statistics.median(v):10.2f} min={min(v):10.2f} max={max(v):10.2f}")

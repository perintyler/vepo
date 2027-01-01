#!/usr/bin/env python3
"""Paired comparisons and the wt-shared / seed-miss details from results.json (read-only)."""
import json, statistics, sys
d = json.load(open(sys.argv[1]))
runs = [r for r in d["runs"] if not r["warmup"]]
def get(m, n): return sorted([r for r in runs if r["method"] == m and r["n"] == n], key=lambda r: r["round"])
med = statistics.median
print("== like-for-like, per N: median (min..max) ms; diff = vepo - git, paired by round; spread = larger of the two (max-min)")
for a, b in (("slot-fresh", "wt-plain"), ("slot-seeded", "wt-reflink"), ("slot-leftover", "wt-retained"), ("slot-seeded", "wt-sccache")):
    for n in d["ns"]:
        for key in ("cold_wall_ms", "steady_wall_ms"):
            x, y = [r.get(key) for r in get(a, n)], [r.get(key) for r in get(b, n)]
            diffs = [p - q for p, q in zip(x, y)]
            spread = max(max(x) - min(x), max(y) - min(y))
            print(f"N={n} {key[:6]:6} {a:13} {med(x):9.0f} ({min(x):.0f}..{max(x):.0f})  {b:11} {med(y):9.0f} ({min(y):.0f}..{max(y):.0f})  "
                  f"median diff {med(x)-med(y):+7.0f} ({100*(med(x)-med(y))/med(y):+.1f}%)  paired diffs {[round(v) for v in diffs]}  spread {spread:.0f}")
print("\n== wt-shared: cold phase verified in every run, steady failed at N>=2")
for n in d["ns"]:
    rs = get("wt-shared", n)
    cw = [r["cold_wall_ms"] for r in rs]; cc = [r["cold_cpu_s"] for r in rs]
    blocked = sum(bool(l["cold"].get("blocked")) for r in rs for l in r["lines"])
    msgs = sorted({m for r in rs for l in r["lines"] for m in l["cold"].get("blocking", [])} | {m for r in rs for l in r["lines"] for s in l["steady"] for m in s.get("blocking", [])})
    comp = sorted(l["cold"].get("compiled") for l in rs[0]["lines"])
    failed_lines = [sum(1 for l in r["lines"] if l.get("steady_error")) for r in rs]
    first_fail = sorted({l["steady"][-1]["k"] for r in rs for l in r["lines"] if l.get("steady_error")})
    sb = sum(bool(s.get("blocked")) for r in rs for l in r["lines"] for s in l["steady"]); st = sum(len(l["steady"]) for r in rs for l in r["lines"])
    print(f"N={n}: cold wall {med(cw):.0f} ({min(cw):.0f}..{max(cw):.0f}) cpu {med(cc):.1f}; cold builds that waited on build dir {blocked}/{len(rs)*n}; crates compiled per line (round 1) {comp}; "
          f"runs failing steady {sum(1 for r in rs if r.get('error'))}/{len(rs)}; lines failing per run {failed_lines}; failing step k {first_fail}; steady builds waited {sb}/{st}")
    print("   messages:", msgs)
print("\n== slot-seeded lines that were not seeded (compiled != 9) or slow alloc")
for r in runs:
    if r["method"] == "slot-seeded":
        bad = [(l["i"], l["cold"].get("compiled"), l["cold"].get("alloc_ms"), l["cold"].get("target_link", "")[-6:]) for l in r["lines"] if l["cold"].get("compiled") != 9]
        if bad: print(f"N={r['n']} round {r['round']}: cold wall {r['cold_wall_ms']}; unseeded lines (line, crates, alloc ms, slot) {bad}; all allocs {[round(l['cold']['alloc_ms']) for l in r['lines']]}")
print("\n== allocate ms per line, median (min..max)")
for n in d["ns"]:
    row = []
    for m in d["methods"]:
        v = [l["cold"]["alloc_ms"] for r in get(m, n) for l in r["lines"] if "alloc_ms" in l["cold"]]
        if v: row.append(f"{m} {med(v):.0f} ({min(v):.0f}..{max(v):.0f})")
    print(f"N={n}: " + "; ".join(row))
print("\n== vepo process counts / leftover / misc")
for m in ("slot-fresh", "slot-seeded", "slot-leftover"):
    for n in d["ns"]:
        rs = get(m, n)
        print(m, n, "procs at start", sorted({r.get("vepo_procs_at_start") for r in rs}), "at end", sorted({r.get("vepo_procs_at_end") for r in rs}),
              "after teardown", sorted({r.get("vepo_procs_after_teardown") for r in rs}), "rss end", [r.get("lease_rss_end_mb") for r in rs],
              "nlink", sorted({l["cold"].get("source_nlink") for r in rs for l in r["lines"]}),
              "distinct targets", sorted({len({l["cold"].get("target_link") for l in r["lines"]}) for r in rs}),
              "before_mb", rs[0].get("slot_targets_before_mb"), "prev", [(round(p["ms"]), p["crates_compiled"]) for p in rs[0].get("previous_lines", [])])
print("\n== sccache stats sample", get("wt-sccache", 8)[0].get("sccache"))
print("recorded_ok all:", all(r.get("recorded_ok") for r in runs if not r.get("error")), "errors by method:", sorted({(r["method"], r["n"]) for r in d["runs"] if r.get("error")}))
print("finder", d.get("finder"), d.get("vepo_procs_after_remove"))
print("retained prev builds N=8:", [(round(l["prev_build"]["ms"]), l["prev_build"]["crates_compiled"]) for l in get("wt-retained", 8)[0]["lines"]])

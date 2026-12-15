#!/usr/bin/env python3
"""Render `git_workflow_bench.py` results into Markdown.

  python3 scripts/render_bench.py results/requests/results.json results/vue/results.json ... \
      --summary summary.md --full docs/BENCHMARKS.md

The summary has one row per (scenario, repo): the plain single-checkout Git baseline, the
fastest non-vepo alternative, the fastest vepo variant, and vepo's speedup against the fastest
alternative (values < 1.0× are losses and are kept).

Results that carry a measured noise floor (`noise_floor_pct`: one tool run twice in the same
loop) are judged against it: a difference smaller than the floor is a tie, and the floor is
printed beside every comparison. Two twins can land close together by chance, so the tie
band is never narrower than 5%. Older results have no floor and keep the fixed 5% band.

Every input file is checked: if any one of them is a noisy run or not proof tier, nothing is
rendered without `--draft`, whatever the other files are.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import bench_guard

SCENARIO_LABEL = {
    "start+edit": "Start a line of work and record one edit",
    "switch+test": "Switch to line A, test, switch to line B, test",
    "open 1": "Open 1 runnable directory",
    "open 4": "Open 4 runnable directories",
    "open 16": "Open 16 runnable directories",
    "edit+test": "Edit, then run the tests",
    "search literal": "Search (literal)",
    "search regex": "Search (regex)",
    "combine": "Combine two lines of work",
    "combine (named result)": "Combine two lines of work into a named result",
    "land": "Land one line of work on main",
    "lockfile switch+test": "Switch between lines with different lockfiles and test",
}
ORDER = list(SCENARIO_LABEL)


# Rows marked stored come from an earlier run (compare tier). Keep in step with
# COMPARE_MIN_DIFFERENCE in git_workflow_bench.py.
CROSS_RUN_BAND = 0.15
CROSS_RUN_NOTE = (
    "Compare tier, for orientation only: rows marked stored were measured in an earlier run. "
    f"Differences under about {CROSS_RUN_BAND:.0%} are not meaningful."
)


def label(r: dict) -> str:
    return r["tool"] + (", stored" if r.get("source") == "stored" else "")


def is_vepo(tool: str) -> bool:
    return tool.startswith("vepo")


def fmt(ms: float | None) -> str:
    if ms is None:
        return "—"
    return f"{ms / 1000:.2f} s" if ms >= 1000 else f"{ms:.1f} ms"


def mb(value: float | None) -> str:
    return "—" if value is None else f"{value:.1f} MB"


def refusals(paths: list[str]) -> tuple[list[str], bool]:
    """(why these files can't be published, whether any is a compare-tier run). Looks at
    the metadata of every file: rows from all of them end up in the same tables, so one
    quiet proof run must not vouch for another file about the same repository."""
    reasons, compare = [], False
    for p in paths:
        meta = json.loads(Path(p).read_text())["meta"]
        repos = ", ".join(meta.get("fixtures", {})) or "no fixture"
        if why := bench_guard.refuse_noisy(meta, repos):
            reasons.append(f"{why} [{p}]")
        # Results that predate tiers carry no tier and were all full runs.
        tier = meta.get("tier", "proof")
        if tier != "proof":
            reasons.append(f"{repos}: {tier}-tier run, not proof [{p}]")
        compare = compare or tier == "compare"
    return reasons, compare


def load(paths: list[str]):
    metas, rows = {}, []
    for p in paths:
        d = json.loads(Path(p).read_text())
        for r in d["results"]:
            rows.append(r)
        for repo, info in d["meta"].get("fixtures", {}).items():
            metas[repo] = (d["meta"], info)
    return metas, rows


def noise_floors(rows: list[dict]) -> dict[tuple[str, str], float | None]:
    """(scenario, repo) -> measured noise floor in percent, or None where the run had a
    noise control that produced no floor. Scenarios of older results are not in the map."""
    floors: dict[tuple[str, str], float | None] = {}
    for r in rows:
        key = (r["scenario"], r["repo"])
        if r.get("source") == "stored":  # another run's floor says nothing about this one
            continue
        if r.get("noise_floor_pct") is not None:
            floors[key] = r["noise_floor_pct"]
        elif r.get("noise_control_of"):
            floors.setdefault(key, None)
    return floors


# The tie band is the measured noise floor, but never narrower than this: two twins can
# land within 0.3% of each other by chance, and that must not turn a 2% difference into a win.
MIN_TIE_PCT = 5.0


def verdict_with_floor(ratio: float, floor: float | None) -> str:
    """vepo against the fastest alternative, judged by the run's own noise floor."""
    diff = (max(ratio, 1 / ratio) - 1) * 100
    if floor is None:
        return f"{ratio:.2f}× (noise floor not measured: no difference established)"
    if diff < floor:
        return f"{ratio:.2f}× (tie: within the {floor:.1f}% noise floor)"
    if diff < MIN_TIE_PCT:
        return f"{ratio:.2f}× (tie: under the {MIN_TIE_PCT:g}% minimum band)"
    times = max(ratio, 1 / ratio)
    shown = f"{times:.2f}×" if times < 1.095 else f"{times:.1f}×"
    return f"**{shown} faster**" if ratio > 1 else f"{shown} slower"


def summary(rows: list[dict], exclude_vepo: set[str]) -> str:
    groups: dict[tuple[str, str], list[dict]] = {}
    floors = noise_floors(rows)
    for r in rows:
        # The noise control is a second copy of one tool, not another alternative.
        if r.get("median_ms") is None or r.get("noise_control_of"):
            continue
        groups.setdefault((r["scenario"], r["repo"]), []).append(r)
    out = [
        "| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative |",
        "|---|---|---:|---:|---:|---:|",
    ]
    if floors:
        out = [out[0] + " Noise floor (same tool twice) |", out[1] + "---:|"]
    keys = sorted(groups, key=lambda k: (ORDER.index(k[0]) if k[0] in ORDER else 99, k[1]))
    expanded = []
    for scen, repo in keys:
        expanded.append((scen, repo, scen, set()))
        if scen == "combine":
            # `git merge-tree` alone leaves an unreferenced tree; `vepo compose --as` leaves a named,
            # reusable result. Show the like-for-like comparison as its own row.
            expanded.append((scen, repo, "combine (named result)", {"git merge-tree (no checkout)"}))
    for scen, repo, label_key, drop in expanded:
        g = [r for r in groups[(scen, repo)] if r["tool"] not in drop]
        single = next((r for r in g if r["tool"].startswith("git (single checkout)")), None)
        alts = [r for r in g if not is_vepo(r["tool"])]
        vs = [r for r in g if is_vepo(r["tool"]) and r["tool"] not in exclude_vepo]
        if not alts or not vs:
            continue
        best_alt = min(alts, key=lambda r: r["median_ms"])
        best_v = min(vs, key=lambda r: r["median_ms"])
        ratio = best_alt["median_ms"] / best_v["median_ms"]
        # A stored row was measured in another run (compare tier): differences under about
        # 15% between runs are not meaningful, so they are not called wins or losses.
        cross_run = best_alt.get("source") == "stored" or best_v.get("source") == "stored"
        if cross_run and 1 - CROSS_RUN_BAND < ratio < 1 + CROSS_RUN_BAND:
            verdict = f"{ratio:.2f}× (not meaningful: under {CROSS_RUN_BAND:.0%} across runs)"
        elif (scen, repo) in floors:
            verdict = verdict_with_floor(ratio, floors[(scen, repo)])
        else:
            verdict = f"**{ratio:.1f}× faster**" if ratio >= 1.05 else (f"{ratio:.2f}× (tie)" if ratio >= 0.95 else f"{1 / ratio:.1f}× slower")
        out.append(
            f"| {SCENARIO_LABEL.get(label_key, label_key)} | {repo} | {fmt(single['median_ms']) if single else '—'} "
            f"| {fmt(best_alt['median_ms'])} ({label(best_alt)}) | {fmt(best_v['median_ms'])} ({label(best_v)}) | {verdict} |"
        )
        if floors:
            floor = floors.get((scen, repo))
            out[-1] += f" {floor:.1f}% |" if floor is not None else " not measured |"
    return "\n".join(out) + "\n"


def full(metas: dict, rows: list[dict]) -> str:
    out = []
    for repo, (meta, info) in metas.items():
        m = meta["machine"]
        out.append(f"\n## {repo}\n")
        out.append(
            f"`{info['url']}` at `{info['head'][:12]}` ({info['tracked_files']:,} tracked files). "
            f"{m.get('cpu', m.get('machine'))}, {m['platform']}. {meta['iterations']} timed iterations after "
            f"{meta['warmup']} warmup, tools interleaved per iteration. Load average at start "
            f"{', '.join(f'{x:.1f}' for x in m.get('loadavg_start', []))}.\n"
        )
        out.append("Tools: " + ", ".join(f"{k} `{v}`" for k, v in meta["tools"].items() if v) + "\n")
        binary = meta.get("binary") or {}
        if binary.get("sha256"):
            out.append(f"vepo binary: revision `{binary.get('revision') or 'unknown'}`"
                       f"{' (dirty)' if binary.get('dirty') else ''}, sha256 `{binary['sha256']}`.\n")
        fs = meta.get("filesystems") or {}
        if fs:
            kinds = ", ".join(f"{name} `{v['type'] or 'unknown'}`" for name, v in fs.items() if isinstance(v, dict))
            out.append(f"Filesystems: {kinds}." + (" **More than one filesystem is involved.**" if fs.get("mixed") else "") + "\n")
        if meta.get("tool_order"):
            out.append("The order the tools ran in, which changes from round to round, is in `meta.tool_order` of the results file.\n")
        floors = noise_floors(rows)
        by: dict[str, list[dict]] = {}
        for r in rows:
            if r["repo"] == repo:
                by.setdefault(r["scenario"], []).append(r)
        for scen in sorted(by, key=lambda s: ORDER.index(s) if s in ORDER else 99):
            out.append(f"\n### {SCENARIO_LABEL.get(scen, scen)}\n")
            # Results from before the worst-case, CPU and memory metrics keep the old table.
            extended = any("max_ms" in r for r in by[scen])
            if (scen, repo) in floors:
                floor = floors[(scen, repo)]
                control = next((r["noise_control_of"] for r in by[scen] if r.get("noise_control_of")), "one tool")
                out.append((f"Noise floor: {floor:.1f}% (`{control}` run twice in the same loop). A difference smaller than that is a tie.\n")
                           if floor is not None else "Noise floor: not measured, so no difference here is established.\n")
            if extended:
                out.append("| Tool | Median | p25–p75 | p95 | Max | n | CPU | Quiet after | Peak RSS | Idle RSS | Disk growth | Notes |")
                out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
            else:
                out.append("| Tool | Median | p25–p75 | n | Disk growth | Notes |")
                out.append("|---|---:|---:|---:|---:|---|")
            ok = [r for r in by[scen] if r.get("median_ms") is not None and not r.get("noise_control_of")]
            best = min((r["median_ms"] for r in ok), default=None)
            for r in by[scen]:
                if r.get("median_ms") is None:
                    why = (r.get("failures") or ["no samples"])[0].splitlines()[0][:140]
                    out.append(f"| {r['tool']} | failed | | {'| | | | | | ' if extended else ''}0 | | {why} |")
                    continue
                name = f"**{r['tool']}**" if r["median_ms"] == best and not r.get("noise_control_of") else r["tool"]
                note = r.get("note", "")
                if r.get("source") == "stored":
                    name += " *(stored)*"
                    note = (note + "; " if note else "") + f"stored {r['stored']['measured'][:10]}, not measured in this run"
                if r.get("failures"):
                    note += f" ({len(r['failures'])} failed iterations)"
                disk = r.get("disk_growth_mb_median")
                disk_s = "" if disk is None else f"{disk:.1f} MB"
                if not extended:
                    out.append(
                        f"| {name} | {fmt(r['median_ms'])} | {fmt(r['p25_ms'])}–{fmt(r['p75_ms'])} | {r['n']} | {disk_s} | {note} |"
                    )
                    continue
                if r.get("quiet_timeouts"):
                    note += f" (still busy at the quiet timeout in {r['quiet_timeouts']} iterations)"
                p95 = fmt(r.get("p95_ms")) + (" (= max)" if r.get("p95_is_max") else "")
                out.append(
                    f"| {name} | {fmt(r['median_ms'])} | {fmt(r['p25_ms'])}–{fmt(r['p75_ms'])} | {p95} | {fmt(r.get('max_ms'))} "
                    f"| {r['n']} | {fmt(r.get('cpu_ms'))} | {fmt(r.get('quiet_ms'))} | {mb(r.get('peak_rss_mb'))} "
                    f"| {mb(r.get('idle_rss_mb'))} | {disk_s} | {note} |"
                )
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--summary")
    ap.add_argument("--full")
    ap.add_argument("--exclude-vepo", action="append", default=[], help="vepo rows to leave out of the summary")
    ap.add_argument(
        "--draft", action="store_true",
        help="render results that can't be published (a noisy run, or not proof tier) anyway, under a banner",
    )
    a = ap.parse_args()
    metas, rows = load(a.results)
    # Published tables come from quiet proof-tier runs only, and that holds for every file.
    noisy, any_compare = refusals(a.results)
    banner = ""
    if noisy:
        if not a.draft:
            for why in noisy:
                print(f"render_bench: refusing {why}", file=sys.stderr)
            print("render_bench: only quiet proof-tier runs can feed docs/ or the README "
                  "(--draft renders these under a banner).", file=sys.stderr)
            return 2
        banner = "> **Draft: not for docs or the README.** " + " ".join(noisy) + "\n"
        if any_compare:
            banner += ">\n> " + CROSS_RUN_NOTE + "\n"
        banner += "\n"
    s = banner + summary(rows, set(a.exclude_vepo))
    if a.summary:
        Path(a.summary).write_text(s)
    else:
        print(s)
    if a.full:
        Path(a.full).write_text(banner + full(metas, rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

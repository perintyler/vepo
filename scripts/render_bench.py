#!/usr/bin/env python3
"""Render `git_workflow_bench.py` results into Markdown.

  python3 scripts/render_bench.py results/requests/results.json results/vue/results.json ... \
      --summary summary.md --full docs/BENCHMARKS.md

The summary has one row per (scenario, repo): the plain single-checkout Git baseline, the
fastest non-vepo alternative, the fastest vepo variant, and vepo's speedup against the fastest
alternative (values < 1.0× are losses and are kept).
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


def load(paths: list[str]):
    metas, rows = {}, []
    for p in paths:
        d = json.loads(Path(p).read_text())
        for r in d["results"]:
            rows.append(r)
        for repo, info in d["meta"].get("fixtures", {}).items():
            metas[repo] = (d["meta"], info)
    return metas, rows


def summary(rows: list[dict], exclude_vepo: set[str]) -> str:
    groups: dict[tuple[str, str], list[dict]] = {}
    for r in rows:
        if r.get("median_ms") is None:
            continue
        groups.setdefault((r["scenario"], r["repo"]), []).append(r)
    out = [
        "| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative |",
        "|---|---|---:|---:|---:|---:|",
    ]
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
        else:
            verdict = f"**{ratio:.1f}× faster**" if ratio >= 1.05 else (f"{ratio:.2f}× (tie)" if ratio >= 0.95 else f"{1 / ratio:.1f}× slower")
        out.append(
            f"| {SCENARIO_LABEL.get(label_key, label_key)} | {repo} | {fmt(single['median_ms']) if single else '—'} "
            f"| {fmt(best_alt['median_ms'])} ({label(best_alt)}) | {fmt(best_v['median_ms'])} ({label(best_v)}) | {verdict} |"
        )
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
        by: dict[str, list[dict]] = {}
        for r in rows:
            if r["repo"] == repo:
                by.setdefault(r["scenario"], []).append(r)
        for scen in sorted(by, key=lambda s: ORDER.index(s) if s in ORDER else 99):
            out.append(f"\n### {SCENARIO_LABEL.get(scen, scen)}\n")
            out.append("| Tool | Median | p25–p75 | n | Disk growth | Notes |")
            out.append("|---|---:|---:|---:|---:|---|")
            ok = [r for r in by[scen] if r.get("median_ms") is not None]
            best = min((r["median_ms"] for r in ok), default=None)
            for r in by[scen]:
                if r.get("median_ms") is None:
                    why = (r.get("failures") or ["no samples"])[0].splitlines()[0][:140]
                    out.append(f"| {r['tool']} | failed | | 0 | | {why} |")
                    continue
                name = f"**{r['tool']}**" if r["median_ms"] == best else r["tool"]
                note = r.get("note", "")
                if r.get("source") == "stored":
                    name += " *(stored)*"
                    note = (note + "; " if note else "") + f"stored {r['stored']['measured'][:10]}, not measured in this run"
                if r.get("failures"):
                    note += f" ({len(r['failures'])} failed iterations)"
                disk = r.get("disk_growth_mb_median")
                disk_s = "" if disk is None else f"{disk:.1f} MB"
                out.append(
                    f"| {name} | {fmt(r['median_ms'])} | {fmt(r['p25_ms'])}–{fmt(r['p75_ms'])} | {r['n']} | {disk_s} | {note} |"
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
    noisy = [why for repo, (meta, _) in metas.items() if (why := bench_guard.refuse_noisy(meta, repo))]
    # Published tables come from proof-tier runs only. Results that predate tiers carry no
    # tier and were all full runs.
    noisy += [f"{repo}: {meta['tier']}-tier run, not proof" for repo, (meta, _) in metas.items()
              if meta.get("tier", "proof") != "proof"]
    banner = ""
    if noisy:
        if not a.draft:
            for why in noisy:
                print(f"render_bench: refusing {why}", file=sys.stderr)
            print("render_bench: only quiet proof-tier runs can feed docs/ or the README "
                  "(--draft renders these under a banner).", file=sys.stderr)
            return 2
        banner = "> **Draft: not for docs or the README.** " + " ".join(noisy) + "\n"
        if any(meta.get("tier") == "compare" for meta, _ in metas.values()):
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

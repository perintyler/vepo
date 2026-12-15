#!/usr/bin/env python3
"""Render `git_workflow_bench.py` results into Markdown.

  python3 scripts/render_bench.py results/requests/results.json results/vue/results.json ... \
      --summary summary.md --full docs/BENCHMARKS.md

The summary has one row per (scenario, repo): the plain single-checkout Git baseline, the
fastest non-vepo alternative, the fastest vepo variant, and vepo's speedup against the fastest
alternative (values < 1.0× are losses and are kept).

`--pivot` writes one table per repo with a row per scenario and a column per tool, which is how
the everyday-command scenarios are read: plain Git, tuned Git, jj and vepo side by side.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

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
# The everyday-command scenarios carry their state in the name ("status: 100 edited"), so they are
# ordered by prefix, after the scenarios above.
EVERYDAY_ORDER = [
    "status: clean", "status: ", "diff: clean", "diff: ", "history: log of", "history: log -1", "history: blame",
    "record: ", "in a Slot, git status: clean", "in a Slot, git status: ", "in a Slot, git diff: clean", "in a Slot, git diff: ",
]


def order(scenario: str) -> tuple[int, str]:
    if scenario in ORDER:
        return (ORDER.index(scenario), scenario)
    for i, prefix in enumerate(EVERYDAY_ORDER):
        if scenario.startswith(prefix):
            # "cold" sorts after "clean" and "N edited" within status and diff.
            return (len(ORDER) + 2 * i + (1 if scenario.endswith(": cold") else 0), scenario)
    return (len(ORDER) + 2 * len(EVERYDAY_ORDER), scenario)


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
    keys = sorted(groups, key=lambda k: (order(k[0]), k[1]))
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
        verdict = f"**{ratio:.1f}× faster**" if ratio >= 1.05 else (f"{ratio:.2f}× (tie)" if ratio >= 0.95 else f"{1 / ratio:.1f}× slower")
        out.append(
            f"| {SCENARIO_LABEL.get(label_key, label_key)} | {repo} | {fmt(single['median_ms']) if single else '—'} "
            f"| {fmt(best_alt['median_ms'])} ({best_alt['tool']}) | {fmt(best_v['median_ms'])} ({best_v['tool']}) | {verdict} |"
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
        for scen in sorted(by, key=order):
            out.append(f"\n### {SCENARIO_LABEL.get(scen, scen)}\n")
            out.append("| Tool | Median | p25–p75 | n | Disk growth | Notes |")
            out.append("|---|---:|---:|---:|---:|---|")
            ok = [r for r in by[scen] if r.get("median_ms") is not None]
            best = min((r["median_ms"] for r in ok), default=None)
            for r in by[scen]:
                if r.get("na"):
                    out.append(f"| {r['tool']} | n/a | | 0 | | {r['na']} |")
                    continue
                if r.get("median_ms") is None:
                    why = (r.get("failures") or ["no samples"])[0].splitlines()[0][:140]
                    out.append(f"| {r['tool']} | failed | | 0 | | {why} |")
                    continue
                name = f"**{r['tool']}**" if r["median_ms"] == best else r["tool"]
                note = r.get("note", "")
                if r.get("failures"):
                    note += f" ({len(r['failures'])} failed iterations)"
                disk = r.get("disk_growth_mb_median")
                disk_s = "" if disk is None else f"{disk:.1f} MB"
                out.append(
                    f"| {name} | {fmt(r['median_ms'])} | {fmt(r['p25_ms'])}–{fmt(r['p75_ms'])} | {r['n']} | {disk_s} | {note} |"
                )
    return "\n".join(out) + "\n"


def pivot(metas: dict, rows: list[dict]) -> str:
    """Per repo: scenarios down, tools across, medians in the cells (fastest in bold). Scenarios
    that compare different sets of tools get separate tables."""
    out = []
    for repo, (meta, info) in metas.items():
        mine = [r for r in rows if r["repo"] == repo and r["tool"] != "(setup)"]
        by: dict[str, dict[str, dict]] = {}
        for r in mine:
            by.setdefault(r["scenario"], {})[r["tool"]] = r
        out.append(f"\n## {repo} ({info['tracked_files']:,} tracked files)")
        tools: list[str] = []
        for scen in sorted(by, key=order):
            cells = by[scen]
            if list(cells) != tools:
                tools = list(cells)
                out.append("\n| Operation | " + " | ".join(tools) + " |")
                out.append("|---|" + "---:|" * len(tools))
            best = min((r["median_ms"] for r in cells.values() if r.get("median_ms") is not None), default=None)
            line = []
            for tool in tools:
                r = cells.get(tool)
                if r is None:
                    line.append("")
                elif r.get("na"):
                    line.append("n/a")
                elif r.get("median_ms") is None:
                    line.append("failed")
                else:
                    text = fmt(r["median_ms"])
                    line.append(f"**{text}**" if r["median_ms"] == best else text)
            out.append(f"| {SCENARIO_LABEL.get(scen, scen)} | " + " | ".join(line) + " |")
        for r in rows:
            if r["repo"] == repo and r["tool"] == "(setup)":
                why = " ".join((r.get("failures") or ["?"])[0].split())
                out.append(f"\n`{r['scenario']}` did not run: {why[:300]}")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--summary")
    ap.add_argument("--full")
    ap.add_argument("--pivot", help="write one scenario-by-tool table per repo")
    ap.add_argument("--exclude-vepo", action="append", default=[], help="vepo rows to leave out of the summary")
    a = ap.parse_args()
    metas, rows = load(a.results)
    s = summary(rows, set(a.exclude_vepo))
    if a.summary:
        Path(a.summary).write_text(s)
    else:
        print(s)
    if a.full:
        Path(a.full).write_text(full(metas, rows))
    if a.pivot:
        Path(a.pivot).write_text(pivot(metas, rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

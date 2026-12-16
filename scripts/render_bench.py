#!/usr/bin/env python3
"""Render `git_workflow_bench.py` results into Markdown.

  python3 scripts/render_bench.py results/requests/results.json results/vue/results.json ... \
      --summary summary.md --full docs/BENCHMARKS.md

The summary has one row per operation and repo: the plain single-checkout Git baseline, the
fastest non-vepo alternative, the fastest vepo variant that performs that operation, and vepo's
speedup against the fastest alternative (values < 1.0× are losses and are kept). A vepo row that
does something else is never picked for an operation: `vepo new (no directory)` opens no directory,
so it is not an "open" result; a cold Slot pool is "open", a warm pool is its own row; a cold
search index is the first query and a warm one the repeat query, each in its own row.

Results that carry a measured noise floor (`noise_floor_pct`: one tool run twice in the same
loop) are judged against it: a difference smaller than the floor is a tie, and the floor is
printed beside every comparison. Two twins can land close together by chance, so the tie
band is never narrower than 5%. Older results have no floor and keep the fixed 5% band.

Every input file is checked: if any one of them is a noisy run, not proof tier (a file that
records no tier predates tiers and is not proof), or lacks the vepo revision (`meta.binary`, from
`vepo --version`) or was measured with a dirty build, nothing is rendered without `--draft`,
whatever the other files are. With `--draft`, every summary row says whether it is proof or
exploratory and which vepo revision it measured.

`--pivot` writes one table per repo with a row per scenario and a column per tool, which is how
the everyday-command scenarios are read: plain Git, tuned Git, jj and vepo side by side.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Callable

import bench_guard

SCENARIO_LABEL = {
    "start+edit": "Start a line of work and record one edit",
    "switch+test": "Switch to line A, test, switch to line B, test",
    "open 1": "Open 1 runnable directory",
    "open 4": "Open 4 runnable directories",
    "open 16": "Open 16 runnable directories",
    "open 1 (warm pool)": "Reopen 1 directory from a warm Slot pool",
    "open 4 (warm pool)": "Reopen 4 directories from a warm Slot pool",
    "open 16 (warm pool)": "Reopen 16 directories from a warm Slot pool",
    "edit+test": "Edit, then run the tests",
    "search literal": "Search (literal)",
    "search regex": "Search (regex)",
    "search literal (first)": "Search, first query (literal; cold index)",
    "search literal (repeat)": "Search, repeat query (literal; warm index)",
    "search regex (first)": "Search, first query (regex; cold index)",
    "search regex (repeat)": "Search, repeat query (regex; warm index)",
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


def revision(meta: dict) -> str | None:
    """The vepo revision a run measured, as `vepo --version` reported it, or None."""
    return (meta.get("binary") or {}).get("revision")


def revision_label(meta: dict) -> str:
    rev = revision(meta)
    if not rev:
        return "not recorded"
    return f"`{rev}`" + (" (dirty)" if (meta.get("binary") or {}).get("dirty") else "")


def file_problems(meta: dict) -> list[str]:
    """Why one results file is not proof-tier evidence; empty when it is."""
    repos = ", ".join(meta.get("fixtures", {})) or "no fixture"
    out = []
    if why := bench_guard.refuse_noisy(meta, repos):
        out.append(why)
    elif "load" not in meta:
        # Files from before the load record have no `load` key but still name the load average
        # at the start; apply the same rule the record uses (above half the cores is noisy). A
        # current run always writes the key, `null` when it ran without a guard session.
        m = meta.get("machine") or {}
        start, cpus = (m.get("loadavg_start") or [None])[0], m.get("cpus")
        if start is not None and cpus and start > cpus / 2:
            out.append(f"{repos}: load average {start:.1f} at start on {cpus} cores (above half the cores)")
    tier = meta.get("tier")
    if tier is None:
        # Files from before tiers carry no tier. Nothing says how they were run, and they
        # predate the load record and the binary revision, so they are not proof.
        out.append(f"{repos}: no tier recorded (predates tiers), not proof")
    elif tier != "proof":
        out.append(f"{repos}: {tier}-tier run, not proof")
    if not revision(meta):
        out.append(f"{repos}: no vepo revision recorded (meta.binary from `vepo --version`)")
    elif (meta.get("binary") or {}).get("dirty"):
        out.append(f"{repos}: vepo built from a dirty tree ({revision(meta)}), not reproducible from its revision")
    return out


TUNED_MONITORS = ("builtin", "watchman")


def tuned_git_problems(meta: dict, rows: list[dict]) -> list[str]:
    """Why a file's tuned-Git rows are not proof: the run had no working file-system monitor,
    or a tuned row has no result (its monitor check, or the command, failed). A missing tuned
    row would otherwise drop out of the comparison silently and flatter vepo."""
    tuned = [r for r in rows if r.get("tool", "").startswith("git (tuned") and not r.get("stored")]
    if not tuned:
        return []
    repos = ", ".join(meta.get("fixtures", {})) or "no fixture"
    out = []
    monitor = (meta.get("tuned_git") or {}).get("fsmonitor")
    if monitor not in TUNED_MONITORS:
        out.append(f"{repos}: tuned Git ran without a file-system monitor (meta.tuned_git.fsmonitor = {monitor!r})")
    for r in tuned:
        if "no fsmonitor" in r["tool"]:
            out.append(f"{repos}: `{r['tool']}` in {r.get('scenario')} ran without a file-system monitor")
        elif r.get("median_ms") is None and not r.get("na"):
            why = " ".join(((r.get("failures") or ["no samples"])[0]).split())[:160]
            out.append(f"{repos}: `{r['tool']}` in {r.get('scenario')} has no result ({why})")
    return out


def refusals(paths: list[str]) -> tuple[list[str], bool]:
    """(why these files can't be published, whether any is a compare-tier run). Looks at
    the metadata of every file: rows from all of them end up in the same tables, so one
    quiet proof run must not vouch for another file about the same repository."""
    reasons, compare = [], False
    for p in paths:
        data = json.loads(Path(p).read_text())
        meta = data["meta"]
        reasons += [f"{why} [{p}]" for why in file_problems(meta) + tuned_git_problems(meta, data.get("results", []))]
        compare = compare or meta.get("tier") == "compare"
    return reasons, compare


def load(paths: list[str]):
    """(per-repo metadata, rows). Every row carries `_meta`, the metadata of its file, so a
    summary row can say which revision it measured and whether it is proof."""
    metas, rows = {}, []
    for p in paths:
        d = json.loads(Path(p).read_text())
        for r in d["results"]:
            rows.append(dict(r, _meta=d["meta"]))
        for repo, info in d["meta"].get("fixtures", {}).items():
            metas[repo] = (d["meta"], info)
    return metas, rows


def fixture_label(info: dict) -> str:
    """`url` at the pinned upstream commit, and the fixture's own HEAD where it differs (the
    harness may add a commit on top, e.g. a lockfile rewritten by the installer). Older files
    record only the fixture HEAD."""
    head = info.get("head") or ""
    if info.get("commit"):
        extra = "" if info["commit"] == head else f" (fixture HEAD `{head[:12]}`)"
        return f"`{info['url']}` at `{info['commit'][:12]}`{extra}"
    return f"`{info['url']}` at fixture HEAD `{head[:12]}` (pinned upstream commit not recorded)"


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


def _any(*words: str) -> Callable[[str], bool]:
    return lambda tool: any(w in tool for w in words)


def _none(*words: str) -> Callable[[str], bool]:
    return lambda tool: not any(w in tool for w in words)


def summary_rows(scen: str) -> list[tuple[str, Callable[[str], bool], set[str]]]:
    """The summary rows one scenario yields: (label key, which vepo tools stand for the
    operation, competitor tools left out). A vepo variant that performs a different
    operation is never the vepo figure for a row:
    - `vepo new (no directory)` creates a Delta and opens no directory, so no "open" row uses
      it. "Open" uses Slots that start cold; a warm pool (directories released by the previous
      iteration) gets its own row; trial variants are left out.
    - A search answered from a warm index is a repeat query, not a first query."""
    if scen.startswith("open "):
        return [(scen, _none("no directory", "warm", "trial"), set()),
                (f"{scen} (warm pool)", _any("warm pool"), set())]
    if scen.startswith("search "):
        return [(f"{scen} (first)", _none("warm index"), set()),
                (f"{scen} (repeat)", _any("warm index"), set())]
    if scen == "combine":
        # `git merge-tree` alone leaves an unreferenced tree; `vepo compose --as` leaves a named,
        # reusable result. Show the like-for-like comparison as its own row.
        return [(scen, lambda _t: True, set()),
                ("combine (named result)", lambda _t: True, {"git merge-tree (no checkout)"})]
    return [(scen, lambda _t: True, set())]


def evidence(*rows: dict) -> str:
    """`proof` when every file behind a summary row is quiet, proof tier and names a clean
    vepo revision; otherwise `exploratory`."""
    return "exploratory" if any(file_problems(r.get("_meta") or {}) for r in rows) else "proof"


def summary(rows: list[dict], exclude_vepo: set[str]) -> str:
    groups: dict[tuple[str, str], list[dict]] = {}
    floors = noise_floors(rows)
    for r in rows:
        # The noise control is a second copy of one tool, not another alternative.
        if r.get("median_ms") is None or r.get("noise_control_of"):
            continue
        groups.setdefault((r["scenario"], r["repo"]), []).append(r)
    out = [
        "| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative | vepo revision | Evidence |",
        "|---|---|---:|---:|---:|---:|---|---|",
    ]
    if floors:
        out = [out[0] + " Noise floor (same tool twice) |", out[1] + "---:|"]
    keys = sorted(groups, key=lambda k: (order(k[0]), k[1]))
    expanded = [(scen, repo, label_key, pick, drop)
                for scen, repo in keys for label_key, pick, drop in summary_rows(scen)]
    for scen, repo, label_key, pick, drop in expanded:
        g = [r for r in groups[(scen, repo)] if r["tool"] not in drop]
        single = next((r for r in g if r["tool"].startswith("git (single checkout)")), None)
        alts = [r for r in g if not is_vepo(r["tool"])]
        vs = [r for r in g if is_vepo(r["tool"]) and pick(r["tool"]) and r["tool"] not in exclude_vepo]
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
            f"| {fmt(best_alt['median_ms'])} ({label(best_alt)}) | {fmt(best_v['median_ms'])} ({label(best_v)}) | {verdict} "
            f"| {revision_label(best_v.get('_meta') or {})} | {evidence(best_alt, best_v)} |"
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
            f"{fixture_label(info)} ({info['tracked_files']:,} tracked files). "
            f"{m.get('cpu', m.get('machine'))}, {m['platform']}. {meta['iterations']} timed iterations after "
            f"{meta['warmup']} warmup, tools interleaved per iteration. Load average at start "
            f"{', '.join(f'{x:.1f}' for x in m.get('loadavg_start', []))}.\n"
        )
        out.append("Tools: " + ", ".join(f"{k} `{v}`" for k, v in meta["tools"].items() if v) + "\n")
        binary = meta.get("binary") or {}
        sha = f", sha256 `{binary['sha256']}`" if binary.get("sha256") else ""
        out.append(f"vepo revision: {revision_label(meta)}{sha}. Tier: {meta.get('tier') or 'not recorded'}. "
                   + ("Proof-tier evidence.\n" if not file_problems(meta) else "Exploratory, not proof.\n"))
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
        for scen in sorted(by, key=order):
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
                if r.get("na"):
                    out.append(f"| {r['tool']} | n/a | | {'| | | | | | ' if extended else ''}0 | | {r['na']} |")
                    continue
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


def sources(paths: list[str]) -> str:
    """Which run each summary row comes from: vepo revision, tier and fixture commits."""
    out = ["", "Sources:", ""]
    for p in paths:
        meta = json.loads(Path(p).read_text())["meta"]
        m = meta.get("machine") or {}
        fixtures = "; ".join(f"{repo} {fixture_label(info)}" for repo, info in meta.get("fixtures", {}).items())
        out.append(f"- `{Path(p).name}`: vepo revision {revision_label(meta)}, tier {meta.get('tier') or 'not recorded'}, "
                   f"{m.get('cpu') or m.get('machine', '?')} {m.get('platform', '')}. {fixtures}.")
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
    ap.add_argument(
        "--draft", action="store_true",
        help="render results that can't be published (a noisy run, not proof tier, no or a dirty vepo revision) "
             "anyway, under a banner, with every summary row marked exploratory",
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
        banner = ("> **Exploratory, not proof: not for the README or GOAL.md.**\n>\n"
                  + "".join(f"> - {why}\n" for why in noisy))
        if any_compare:
            banner += ">\n> " + CROSS_RUN_NOTE + "\n"
        banner += "\n"
    s = banner + summary(rows, set(a.exclude_vepo)) + sources(a.results)
    if a.summary:
        Path(a.summary).write_text(s)
    else:
        print(s)
    if a.full:
        Path(a.full).write_text(banner + full(metas, rows))
    if a.pivot:
        Path(a.pivot).write_text(banner + pivot(metas, rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Resume Vepo here

2026-12-16 00:19 UTC · 2026-12-15 evening in New York · [Research synthesis](2026-12-15-synthesis/README.md) · [Test log](TEST-LOG.md) · [Timestamped runs](events.jsonl)

## Start here after closing the sessions

**First priority** is to make Vepo a dependable everyday worktree manager. Someone should be able to interrupt a task, let agents work in parallel and return to their files, index and environment without surprises. Keep a change independent of its execution directory. The longer-term goal is to use the graph to explain interactions and execution history once the basic workflow earns trust.

**2026-12-16 00:22 UTC update.** Main advanced to 4832d5a with #48 merged. #50 is a draft. Other sessions were closing out #25, #47, #49, #51, #52 and #53. Check GitHub again on return. The older snapshot below preserves the context of the experiments. The installed CLI still reported 3d6ccde, dirty. The primary checkout was at b2ce12e.

| Question | Read first |
|---|---|
| What shipped, and what still needs review? | [Reconciliation status](2026-12-15-planner/STATUS.md) and [trust fixes and benchmark corrections](2026-12-15-trust-and-evidence/README.md) |
| What did we measure? | [Warm execution before and after](2026-12-15-warm-overhead-perf/README.md) and [proposed Mac comparison with tuned Git](2026-12-15-trust-and-evidence/handoffs/macos-proof-run.md) |
| Which ideas deserve investment later? | [Seven experiments and evidence](2026-12-15-synthesis/README.md) and [real-history tests](2026-12-15-field/FINDINGS.md) |

The warm overhead study reported median Linux kernel capture-on runs falling from 1,867 to 368 ms on the dedicated ext4 machine. The same study saw little change for small ripgrep runs. Preserve the machine, checkout state and workload when citing these comparisons. For future measurements, use RentAMac or an approved budgeted cloud machine. Record UTC start and finish, revision, load, commands, failures and raw evidence.

**Prompt for a new session**

> Read /Users/tyler/repos/vepo/research/RESUME.md, then the newest STATUS.md files and linked evidence. Check live main, open PRs, installed build and active leases. Give me a short update on what changed during wrap-up, what we know, and the highest-priority next step toward best-in-class worktree management. Start with a read-only assessment.

**Preservation.** This directory is Git-ignored. Local verified copies live under /Users/tyler/Vepo Research Backups, alongside copies of the three earlier Desktop research collections. A snapshot only covers files present when it was made. To include later session notes, run `python3 -B "/Users/tyler/Vepo Research Backups/snapshot.py"`. A new timestamped directory is created each time. Keep private machine records local.

## What to trust at this checkpoint

[Main at 518286d](https://github.com/perintyler/vepo/tree/518286d) includes [#45 native Slot reconciliation and recovery](2026-12-15-planner/review/README.md) and [#44 Python bytecode isolation](https://github.com/perintyler/vepo/pull/44). The local primary checkout was at b2ce12e and the installed CLI still reported 3d6ccde, dirty. Neither was updated here. Other sessions are active. Recheck origin/main, local HEAD, installed binary, active leases and open PRs before relying on this snapshot. Coordinate a CLI upgrade only after others checkpoint their work.

[Draft #50](https://github.com/perintyler/vepo/pull/50) is this session's only pending code change. [Follow-up evidence and review checklist](2026-12-15-planner/extension/README.md) includes the exact revision, recovery limitations, retained Delta and patch. No merge requested while paused. Both temporary local Slots and the RentAMac test tree were released. No GCloud VM was created for the review.

Other work open at the snapshot included [#49 deleted repository pool cleanup](https://github.com/perintyler/vepo/pull/49), [#51 virtual environment isolation](https://github.com/perintyler/vepo/pull/51), and benchmark PRs [#25](https://github.com/perintyler/vepo/pull/25), [#47](https://github.com/perintyler/vepo/pull/47) and [#48](https://github.com/perintyler/vepo/pull/48). Verify these separately. Python stale imports across runs were reproduced on a clean base. #44 isolates bytecode caches and both regression tests passed on the combined Mac run. Virtual environments are a separate concern.

## Product direction and evidence

1. Prioritize trustworthy everyday worktree management. A developer should switch away and return with files, staging, local config and dependencies intact. A saved Delta can remain directory-free until execution. Compare 1, 4 and 16 saved tasks at fixed active concurrency to learn whether disk and setup cost follow active work. Include tuned Git and retained directories.
2. [Performance audit](2026-12-15-audit/MEASUREMENTS.md) and [reuse comparisons](2026-12-15-sequence-and-cold-open/sequence-benchmark/SUMMARY.md) show the strongest opportunity for fresh large trees. Warm Git can be very competitive. Measure time to a usable directory, cold setup and repeated commands separately. [The busy-laptop sample](2026-12-15-run-overhead/vepo-warm-runs.html) had no leased runs. Use the [later overhead measurements](2026-12-15-warm-overhead-perf/README.md) before drawing conclusions.
3. Correctness comes first. The installed version, working files and requested version can all differ. Compare typed entries, keep staging separate, journal native changes, and stop on ambiguous conflicts. [Design and recovery protocol](2026-12-15-planner/README.md). This work establishes no cross-platform speedup.
4. Keep [the seven experiments](2026-12-15-graph/archive/ROADMAP.md) and [execution history ideas](2026-12-15-field/independent/architecture-ideas.md) available for later. [Queue tests](2026-12-15-graph/archive/docs/benchmarks/2026-12-15-queue/README.md) recovered 45 of 52 changes in 87 executions with rescue. Git drop recovered 45 in 55. Continue measuring naturally occurring failures. Keep reuse observational and avoid speculation by default.

## First session back

Check [draft CI](https://github.com/perintyler/vepo/actions/runs/49682158467), refresh the PR inventory and read the five review cases. Check for overlap with pool cleanup and environment isolation. Have independent reviewers evaluate the fixes. Run the final Linux and macOS suites on remote infrastructure and record revision, UTC timestamps, environment and evidence. Recheck unmount, late edits, staging and crash recovery before shipping. Keep research in this ignored directory. These local notes and raw evidence are outside Git.

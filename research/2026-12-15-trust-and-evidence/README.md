# Trust fixes, evidence corrections and measurements · 15 December 2026

Record of the coordinating session that fixed the P0 trust problems from [NEXT-PROBLEMS.md](../2026-12-15-sequence-and-cold-open/next-problems/NEXT-PROBLEMS.md), corrected published benchmark claims, and set up the macOS proof run. Times are EST unless marked. Every PR listed got an independent read-only blind review and merged only at the reviewed head with `CI result` green.

## Merged

| PR | What changed | Review rounds and what reviews caught |
|---|---|---|
| [#30](https://github.com/perintyler/vepo/pull/30), [#32](https://github.com/perintyler/vepo/pull/32) | `status`/`rebase` classify bases by Git ancestry (ahead, behind, diverged, unrelated, unknown for shallow); `queue --auto-rebase` only for strictly behind | Shallow-history gap and queue path found in review, fixed in #32 |
| [#31](https://github.com/perintyler/vepo/pull/31) | Local-file safety: recovery copies of ignored files before Slot release, `land` previews and confirms new files (`--include-new`/`--yes`), `drop` refuses unsaved Slot work (exit 7, `--force` saves to `recovered/`), commit messages kept, gc recovery retention | Three rounds: retention deleting fresh recovery folders, `.idea/` and `bin/` treated as disposable, lint |
| [#33](https://github.com/perintyler/vepo/pull/33) | CI ~2× faster (rust-cache, nextest with one retry and a flaky report, docs-only skip, `CI result` gate). Ruleset on `main` requires `CI result`, blocks force-push and deletion | Rename to `.md` could skip Rust jobs (`--no-renames` fix) |
| [#27](https://github.com/perintyler/vepo/pull/27) | `INTERFACE_SPEC.md` marks every item implemented/partial/planned; `spec_surface` test fails CI on drift (option lines only) | Spec stale after the day's merges; matcher could pass on flags mentioned in prose |
| [#29](https://github.com/perintyler/vepo/pull/29), [#38](https://github.com/perintyler/vepo/pull/38) | `vepo switch` saves each line's work only into that line, verifies the directory after every switch, quarantines when unsure (interrupted switch journal, `BASE_CHANGED`, `REF_REPLACED`, `CHANGED_DURING_SWITCH`); `rebase`/`queue`/`drop` refuse a line the primary workspace holds unsaved work for | Three rounds: interrupted switch mixing target into source, `workspace list` race writing a stale binding, legacy `crashed_dirty` records saved as clean, then saving into a rebased line undoing the rebase |
| [#34](https://github.com/perintyler/vepo/pull/34) (other session) | Staged Git entries no longer leak into the next Slot; release refuses a Slot with staged work | Approved; follow-ups posted on the PR (below) |
| [#35](https://github.com/perintyler/vepo/pull/35), [#37](https://github.com/perintyler/vepo/pull/37) (other session) | Slot `.git` is a gitdir file with a private gitdir, no symlinks into the host | Merged by the other session |
| [#36](https://github.com/perintyler/vepo/pull/36) (other session), [#39](https://github.com/perintyler/vepo/pull/39) | Writable dependency isolation, then reuse: a reused writable Slot keeps its private `node_modules` via a per-package fingerprint plus per-package source identity; in-Slot pnpm installs use `clone-or-copy` and hard links are broken afterwards | #36 merged with two blockers still present (full re-copy every open; pnpm hard-link leak on ext4), confirmed post-merge; #39 fixed both; its review caught nested `node_modules` keeping an old tree after a host reinstall |
| [#40](https://github.com/perintyler/vepo/pull/40) (other session) | `VEPO_SLOT_TRACE=1` phase timings to stderr | Approved; follow-ups posted (an `eprintln!` panic could lose captured writes; spans missing on early exit) |
| [#41](https://github.com/perintyler/vepo/pull/41), [#46](https://github.com/perintyler/vepo/pull/46) | README/BENCHMARKS claims match the evidence; renderer requires tier=proof, a clean vepo revision and a quiet run for proof; fixtures pinned; every macOS figure labelled "busy laptop, start load N" | A load fallback that failed CI; two load ranges that didn't match the JSON |

## Open at pause time

| PR | State |
|---|---|
| [#47](https://github.com/perintyler/vepo/pull/47) tuned-Git everyday harness | **Merged** (f3ac4b8) after round 2; follow-up: trace check accepts `builtin:fake`. Round 2 history: Round 1 blocker: fsmonitor never verified at run time, so `git (tuned)` rows could run untuned. Fix verifies daemon/Watchman and a `GIT_TRACE_FSMONITOR` answer before every timed command; renderer refuses proof otherwise. The macOS proof run needs this. |
| [#48](https://github.com/perintyler/vepo/pull/48) idle-VM Linux results | **Merged** (4832d5a). Only the kernel and e2e runs were idle (start load 0.05–0.06); requests/vue started at 1.5 on 2 cores, btrfs repeat at 2–3. #47 now needs a small rebase (summaries test tuple, BENCHMARKS.md). |
| #42–#45 (other sessions) | Not reviewed by this session. #45 "Reconcile native Slots and resume interrupted syncs" is the Slot-fidelity work. |
| [#25](https://github.com/perintyler/vepo/pull/25) | Queue rescue benchmark, untouched. |
| `bench/retained-worktree-sequence` | Deliberately not merged: carries ~260 lines of lazy-Slot prefetch Rust (research verdict: drop lazy Slots) and a GOAL.md edit. Its harness changes are already on main. |

## Measurements

All exploratory: none meets GOAL.md's proof rules.

### Kernel cold Slot to Git-ready (rented Mac, 12-core Apple M-series, APFS)

vepo `c4fd8d8` clean, Linux `v6.12`, Git untuned except where marked, 3 runs each, load 3.1–9.6 at start (shared machine). Raw logs and scripts: [kernel-cold-slot/](kernel-cold-slot/). Medians:

| Case | Create | First `git status` | Second `git status` |
|---|---|---|---|
| vepo Slot, host index has valid stat data | 1.58 s | 0.23 s | 0.20 s |
| vepo Slot, Scalar-style Git config | 1.60 s | 0.21 s | 0.07 s |
| vepo Slot, host index without stat data (`git read-tree HEAD`, like a fresh clone) | 13.56 s | 9.60 s | 0.22 s |
| Sparse worktree (cone, one directory) | 0.14 s | 0.06 s | 0.06 s |
| Full `git worktree add` | 5.36 s | 0.42 s | 0.25 s |

- The ~12 s first `git status` on macOS is fixed in the normal case.
- It remains when the host index has no trustworthy stat data: the index-stat sync must hash and Git rescans. Next fix candidate.
- Every case shows 13 ` M` files: kernel paths that differ only by case (`xt_DSCP.h`/`xt_dscp.h`) on case-insensitive APFS. Same for all tools.

### Writable dependency reuse (#39)

Real pnpm 10 project, 530 packages, 76.6k files, ~850 MB; rented Mac shared, load 3–7; 3–4 alternating runs.

| Case | main before #39 | #39 |
|---|---|---|
| Reopen a reused writable Slot | 4.09 s (3.76–4.79) | 0.10–0.11 s |
| Reopen after editing one package | 3.8–4.7 s | 0.22–0.28 s |
| First open | 0.9–2.8 s | 1.2–1.8 s |

### CI (#33)

Whole run ~7.6 min → ~3.3–4.9 min warm; macOS job 7m32s → 4m26s, runtime-isolation 3m29s → 55s.

## Evidence corrections

- The macOS set called "quiet" (`docs/benchmarks/2026-12-14-quiet/`) started at load 32 (kernel) and 12 (vue) on the 10-core laptop. Every published macOS figure came from that busy laptop (start load 4–42). Labelled in #46; re-measure on an idle machine.
- The cloud "idle VM" was idle only for the kernel and e2e runs (#48).
- The README kernel "open 4: 4.8× faster" was contradicted (8–20× slower than sparse) and removed (#41).
- GOAL.md's Status section still says "Linux beats or matches on opening" and "losses are 0.3–2 ms". Left for the owner.

## Follow-ups not started

1. Cold Slot when the host index lacks stat data: 13.6 s + 9.6 s on the kernel.
2. From #34: any `git add` blocks Slot release (allow when staged blobs equal working files); pools of deleted repositories never reclaimed; user-created intent-to-add entries carry over; one-off `vepo run` can leave a Slot stuck dirty.
3. `.venv`/`venv` in Slots still symlinked to the host (site-packages edits reach the host).
4. pnpm global virtual store: a Slot seeded from such a host keeps relative links outside itself.
5. #40 follow-ups (trace write panic, spans on early exit).
6. Creating a Slot still loses to a sparse worktree (1.6 s vs 0.14 s on the kernel).

## Pausing: open decisions and how to resume

1. **Other coding sessions.** Three sessions were active at pause time. Each should land or park its open PR (#42–#45) and write a status note to `research/<date>-<topic>/STATUS.md`, linked from [research/README.md](../README.md). Brief: [handoffs/park-session.md](handoffs/park-session.md).
2. **macOS proof run.** The rented Mac expires about 22 December. Option (a): run it unattended in one session once #47 merges. Option (b): skip it and re-rent later (about $45/week). Leaning (a). Brief: [handoffs/macos-proof-run.md](handoffs/macos-proof-run.md).
3. **Continuing this line of work** (finish #47/#48, review #42–#45, the follow-ups above): [handoffs/continue.md](handoffs/continue.md).

## Machines and leftovers

- Rented Mac: `ssh -F research/rentamac/ssh_config rmac` (key auth, pinned host key), rental ends about 22 December. This session's folders there: `~/work/coldslot.noindex` (kernel clone, pools, results; 26 GB), `~/work/deps-reuse`, `~/work/deps-reuse-scratch.noindex`. Other sessions own `~/work/vepo`, `~/work/vepo-before`, `~/work/m.noindex`, `~/work/slot-*`.
- Proof run brief: macOS proof run against Scalar-tuned Git, to run in a separate session once #47 merges (`--scenarios everyday --tier proof`; proof tier includes `git-tuned`).

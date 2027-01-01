# vepo decision experiment: live worker vs retained worktree

We're running one decision experiment for vepo, a tool that separates code
changes (Deltas, edited without a checkout) from execution directories (Slots,
materialized only to run things). You're on a dedicated Linux cloud machine
with nothing else running. The goal is to find out whether keeping a private
native worker alive across a sequence of related Deltas actually beats the best
Git alternative, a retained worktree that applies the same successive edits. If
it doesn't, we will not build a worker-selection scheduler, so an honest "tie"
or "loss" is as useful as a win.

## Background

An earlier study on a busy laptop found that a live worker reached a passing
test 6x faster on Linux than reopening a warm Slot (102 vs 610 ms). That
comparison has three gaps this run must close:

1. It never measured a retained Git worktree, only vepo against itself. An
   already-open plain checkout was faster than the live worker on Linux.
2. The saving was all lease and watcher setup before compilation. No build
   outputs were reused, so the benefit of a warm incremental build is unknown.
3. Three to five samples on a contended host.

## This machine

- The repository is already cloned at `/work/vepo` on branch
  `research/cold-slot-projections` at the measured revision
  `7a63a7d3a21851efe13694cd93085386a20d67c2`. Leave that branch untouched and
  do new work on a separate local branch. Ask before pushing anything.
- `/work` is btrfs on local NVMe. Keep fixtures, caches, cargo target
  directories and outputs under `/work`, not on the boot disk.
- **The machine deletes itself 24 hours after creation, at about 06:15 UTC on
  16 December 2026, and `/work` goes with it.** Nothing here survives unless
  it is pushed or copied off. Keep results committed on your local branch as
  you go, and tell the user well before the deadline so they can approve a
  push or copy the files off.
- The machine has no cloud credentials by design. Do not try to add any.
- Rust, Git, btrfs-progs, ripgrep, fuse3 and tmux are installed. Run long
  benchmarks inside tmux so a dropped SSH connection does not kill them.
- Record instance type (c3-standard-8-lssd), CPU, RAM, kernel, filesystem and
  disk in the results.

## Before changing anything

Read `docs/LAZY_SLOTS.md` (especially "Keeping a native worker alive" and
"Lifecycle comparison") and
`docs/benchmarks/2026-12-14-cold-slots/results.md`. Start from
`scripts/slot_transition_bench.py`, `scripts/slot_lifecycle_bench.py` and
`scripts/slot_research.py`. The eight harness tests passed here at setup:
`python3 -B -m unittest discover -s scripts -p 'test_slot_research.py'`.
Build a fresh release binary with `cargo build --release -p vepo-cli`.

**Which revision is under test.** The binary and harness come from the
research branch at `7a63a7d`, because the transition and lifecycle harnesses
and the `VEPO_SLOT_PREWARM` flag exist only there. `main` is at `bb95ae0` and
has 45 commits the research branch lacks, including lease changes. State the
tested revision and binary hash in the results and say plainly that the
verdict applies to `7a63a7d`. Do not merge main; the merge has known conflicts
and is out of scope.

## What to measure

Four methods, each walking the same sequence of Deltas:

- plain checkout switched in place
- retained Git worktree applying each edit
- released warm Slot reopened per Delta
- private live native worker retargeted per Delta, run in two modes: default,
  and `VEPO_SLOT_PREWARM=0`. Default is what ships. The opt-out shows how much
  of the worker's memory and compile-time CPU is the background search index.

The main sequence is 10 transitions on one Git base and one dependency state.
It must include sibling forks, at least one composition (A + B) and at least
one rewind of the form v1 -> v2 -> v1.

Two fixtures:

- **Kernel:** the existing CRC64 generator fixture (97,376 files). The
  retained worktree here is a sparse worktree with the `lib/` cone. This
  isolates transition cost on a large tree.
- **ripgrep at a pinned commit:** each Delta edits source so that a specific
  test or binary output changes. Use a full retained worktree; the repository
  is too small for a sparse cone to be a meaningful competitor. Each method
  keeps its own cargo target directory inside its own directory across the
  sequence, so incremental builds count. Do not share a target directory
  between methods, and say so in the results.

Then two extra checks on ripgrep, reported in their own tables and kept out
of the 10-transition medians:

- **Dependency change:** one transition to a Delta that changes `Cargo.toml`
  and `Cargo.lock`. Record what each method does, including whether the live
  worker is reused, rejected or rebuilt, and the time to a passing test.
- **Dirty state:** during one transition write an untracked file into the
  directory, then move to the next Delta and check whether the file is
  visible to that Delta's run. A plain checkout and a retained worktree keep
  untracked files unless cleaned, so for those record the behaviour and the
  cost of the `git clean` needed for parity. For the vepo methods a leak is a
  correctness finding; report it prominently.

For every transition record time until the directory is ready, time to
verified passing output, files rewritten, lease RSS and disk growth. For each
method record first allocation, first cold build, final teardown, idle and
peak RSS, and the size of its `target/` directory. Report both the amortized
whole-sequence total (setup + transitions + teardown) and per-transition
medians with ranges. Three rounds with method order rotated, one discarded
warmup.

## Rules

- Outputs must match an independent reference checkout before any timing
  counts. A skipped, flaky or setup-failed sample is inconclusive, never a
  pass.
- **The rewind is a stale-build trap.** After v1 -> v2 -> v1, assert that the
  compiled test binary's output reflects v1 again. Cargo decides what to
  rebuild from file modification times, so a method that restores old content
  with an old timestamp can silently keep the v2 binary. Before the full run,
  prove the verification fails on a deliberately stale build.
- One benchmark at a time. Check for running bench scripts with `pgrep -f`
  first. Fresh output directory for every run.
- Keep first-ever, cold and steady-state figures in separate columns. Never
  splice a timing from one run into another.
- Start with a single-round, 3-Delta smoke run on each fixture before the
  full run.
- Give the worker its own private ref.

## What done looks like

A `results.md` plus raw JSON for each fixture, containing per-method medians
and ranges for ready time, time to passing output and whole-sequence time; the
number of transitions after which the live worker's allocation is paid back
against the retained worktree, or a statement that it never is; and how much
of any difference is incremental-build reuse versus lease and watcher setup.

Report back with the verdict first: does the live worker beat, match or lose
to the retained worktree on each fixture, and by how much relative to the
run-to-run spread. Then the tables, then the dependency-change and dirty-state
findings, then anything that failed, was rerun or looked wrong. Mark clearly
which statements you verified by measurement and which are your inference.
The earlier absolute numbers came from different hardware, so compare methods
only within your own runs.

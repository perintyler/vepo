# Resume vepo research · 15 December 2026

## Paste this into the next session

> Read /Users/tyler/Desktop/Vepo Research/NEXT-SESSION.md and work from /Users/tyler/repos/vepo-cold-slots. Check the branch and current main first. Preserve the measured research revision, all existing files and active leases. Our leading experiment is graph-directed reuse of private native workers against retained sparse worktrees. Review the experiment plan below before starting. Keep native execution as the default. Ask before pushing.

See the [absolute path guide](ARTIFACTS.md) and [complete path list](ARTIFACT-PATHS.txt).

## Exact state at handoff

- **Research** is checked out at `/Users/tyler/repos/vepo-cold-slots` on local branch `research/cold-slot-projections` at `7a63a7d3a21851efe13694cd93085386a20d67c2`. The worktree was clean. It contains the experimental code, tests, benchmark harnesses and cold Slot results. The branch now tracks [origin/research/cold-slot-projections](https://github.com/perintyler/vepo/tree/research/cold-slot-projections). The remote tip matched the measured revision after push.
- **Main** at `/Users/tyler/repos/vepo` was fast-forwarded to the verified remote merge commit `bb95ae0ea0d700dcd71706ab0c1cc54a2b803f8a`. The original opt-in lazy prototype and initial measurements, `832c315` and `93dfe1b`, are already on main. The two histories have 18 research-only and 45 main-only commits by commit ID. A merge preview found conflicts in `GOAL.md`, `crates/vepo-cli/tests/e2e.rs` `crates/vepo-project/src/lib.rs` and `scripts/git_workflow_bench.py`. For the last file, keep main’s checkpoint and reporting improvements. The full research branch remains separate.
- **Leave in place** the four untracked main files matching `docs/demo.*` and `research/07-*`. Do not commit them. The previous session ran inside a managed Slot at `/Users/tyler/.vepo/vepo/slot-0` on an older base. Do not reset that Slot or rely on its checkout for the experiments.
- **Desktop only** includes the [combined guide](Start%20Here.html), [execution proposals](vepo-research-directions.md) and [broader ideas](vepo-research-beyond-slots.md). The [archived study](vepo-research-2026-12-14/docs/benchmarks/2026-12-14-cold-slots/results.md) and [implementation notes](vepo-research-2026-12-14/docs/LAZY_SLOTS.md) are also in the research branch.

## First checks

```sh
cd /Users/tyler/repos/vepo-cold-slots
git status --short --branch
git rev-parse HEAD
git rev-list --left-right --count main...HEAD
python3 -B -m unittest discover -s scripts -p 'test_slot_research.py'
```

All eight harness tests passed at handoff. Recheck revisions before interpreting new results. Build a fresh release binary in the selected worktree. The binary in the main checkout can represent a different revision.

## Where to continue

The full kernel workload still favored sparse from cold. The strongest native result used an **already running, private worker**. In ten paired trials on compatible same-base Deltas it reached a passing CRC test 3.6× faster on Mac and 6× faster in the VM than reopening a warm lease. The study measured a known transition. Automatic worker selection and a retained sparse baseline remain open.

1. Start with `scripts/slot_transition_bench.py`, `scripts/slot_lifecycle_bench.py` and `crates/vepo-cli/src/lease.rs`. Retain the original branch as the measured baseline. Choose a separate local development branch for new work. Review current main's capture isolation, dependency checks, lease changes and publication fixes before integrating runtime changes.
2. Compare the same verified sequences on a plain checkout, retained sparse worktree, reopened warm Slot and private live worker. Start small, then try 10, 50 and 100 transitions across forks, rewinds and compositions. Count setup, time to passing output, memory, disk growth, idle lifetime and teardown. Only reuse exclusive, clean, drained workers with compatible dependency, configuration and toolchain inputs. Never retarget active user leases.
3. For a separate product experiment, keep the regression test fixed and compare the base, fix, selectively reverted fix and composed candidate. Treat skips, flaky runs and setup failures as inconclusive. Preserve author refs.

Check `pgrep -f git_workflow_bench` on each benchmark machine first. Run one benchmark at a time. For OrbStack use `vepo-bench`, keep scripts in files and never use inline pkill. Use small verified runs, selected methods and fresh output paths during exploration. Save the full five-iteration interleaved suite for finalists. Keep cold, cached and warm figures separate.

## Benchmark pull request

[PR #24](https://github.com/perintyler/vepo/pull/24) merged into main at [bb95ae0](https://github.com/perintyler/vepo/commit/bb95ae0ea0d700dcd71706ab0c1cc54a2b803f8a) on 15 December 2026 after all three PR checks passed. The six Python tests passed again on local main. The PR worktree remains at `/Users/tyler/repos/vepo-bench-pr` on `bench/focused-workflow-trials` at `fbcbb16`. See [focused](PR-24-smoke/focused/results.md) and [default](PR-24-smoke/default/results.md) smoke results.

The PR covers clove fixes, focused workflow selection, atomic round checkpoints, documentation and tests. All six standalone Python tests passed. The Mac Vue smoke checks passed 16 focused samples across open1 and start-edit and five default start-edit samples. These were functional checks without warmups. The lifecycle harness, graph prefetch experiments and runtime flags on the research branch stay separate.

## Recovery if the branch is lost

[cold-slot-projections.bundle](cold-slot-projections.bundle) contains the 18 local commits. It requires common ancestor `d911353aa8ab1d55c09ca9d1a885f9f338b590ed`, present in the verified main history. Recovery was tested in a separate clone of main and produced the exact commit above. The archived copy also matched all 183 tracked research files. Use the following only for recovery in a clone with the required history and a free recovery branch name.

```sh
bundle="/Users/tyler/Desktop/Vepo Research/cold-slot-projections.bundle"
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/research/cold-slot-projections:refs/heads/recovered/cold-slot-projections
git rev-parse recovered/cold-slot-projections
```

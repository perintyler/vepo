# Vepo research

14 December 2026 · Seven research agents · Two research questions

[Open the illustrated guide and both reports](Start%20Here.html) · [Explore the measured results](vepo-research-2026-12-14/RECAP.html) · [Browse the archive](vepo-research-2026-12-14/START-HERE.md)

## What the experiments established

A Delta records an immutable version of a change. A Slot turns it into a directory for normal tools. Splitting these steps lets vepo inspect, edit and combine candidate changes before paying the cost of execution.

In the 97,376-file kernel study, a new sparse worktree finished the first workload faster than every cold Slot. A live, exclusive native worker was the strongest option for repeated execution across compatible Deltas. Native execution remains the default.

| Median through ordinary teardown | macOS APFS | Linux VM btrfs |
|---|---:|---:|
| New sparse worktree | 2.27 s | 0.60 s |
| Cold native Slot | 8.66 s | 7.66 s |
| Cold lazy Slot | 7.60 s | 1.59 s |
| Snapshot of a cached parent plus update | 5.06 s | 4.65 s |
| Live native transition | 1.26 s | 0.47 s |

The live row assumes the worker is already available. It cost 9.71 s on Mac and 6.08 s in the VM to start. A separate paired study found that keeping the worker running reduced time through a passing generator test by 3.6× and 6× compared with reopening the same warm directory. Reusing an already open sparse worktree remains an important untested control.

These are small-sample results on a busy host. The workload used a CRC generator and a 921-file traversal. The [full study](vepo-research-2026-12-14/docs/benchmarks/2026-12-14-cold-slots/results.md) explains the checks, uncertainty, memory costs and separate opening runs.

## Where to start

Four agents studied [execution strategies](vepo-research-directions.md). Three more studied [uses beyond Slots](vepo-research-beyond-slots.md). The ideas below are experiments to run. Their benefits remain unmeasured.

| Goal | First experiment | Deciding evidence |
|---|---|---|
| Make a first directory faster | Put all of lib/ on native Linux storage with a pinned fallback | Beat sparse through teardown while preserving unexpected reads and isolated writes |
| Accelerate a batch of builds | Give eight forks two distinct compiler inputs | Match all eight independent outputs and improve wall time over a control without sharing |
| Improve review confidence | Keep the regression test and selectively remove the fix | Reproduce the intended assertion failure without treating skipped or broken tests as evidence |
| Keep agent context current | Replay a saved search when a sibling adds a caller | Match full rescans without interrupting agents for unrelated edits |

## Contents and provenance

- [Measured results and phase tables](vepo-research-2026-12-14/RECAP.html) cover nine approaches and 54 verified lifecycle samples.
- [Earlier notes 01–09](vepo-research-2026-12-14/research/) cover filesystem design, semantic edits, dependencies, correctness, developer experience, comparison targets and adoption.
- [Benchmark evidence](vepo-research-2026-12-14/docs/benchmarks/) includes raw data, [parallel scaling](vepo-research-2026-12-14/docs/benchmarks/2026-12-14-scaling/index.html) and [warm dispatch](vepo-research-2026-12-14/docs/benchmarks/2026-12-14-dispatch/README.md).
- [Prototype design](vepo-research-2026-12-14/docs/LAZY_SLOTS.md), [source](vepo-research-2026-12-14/crates/), [CLI tests](vepo-research-2026-12-14/crates/vepo-cli/tests/) and [scripts](vepo-research-2026-12-14/scripts/) describe the implementation and reproduction steps.
- [Supplemental material](vepo-research-2026-12-14/supplemental/) includes exploratory or incomplete runs. Use the published study to identify accepted measurements.

The archive preserves the research branch at `7a63a7d` and supplemental files. Some broader proposals reference main at `fd79b9a`, so their source line numbers can differ. The archive excludes Git history, build products, installed dependencies, test repository checkouts and disk images. Keep the folder together to preserve relative links. From this directory, run `shasum -a 256 -c SHA256SUMS` to verify the contents.

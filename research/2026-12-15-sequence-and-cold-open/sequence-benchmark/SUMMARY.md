# Live worker vs retained Git directory · 15 December 2026

## Verdict

**Against a retained sparse worktree with tuned Git, a live vepo worker is a tie on the kernel and 2% slower on ripgrep. Against a retained complete checkout with tuned Git, it is 2.5× faster per transition on the kernel and allocates 3.7× faster.**

The result does not justify a worker-selection scheduler on speed. The measured advantage is serving a complete large tree at close to sparse-checkout cost.

Applies to vepo at `7a63a7d3a21851efe13694cd93085386a20d67c2` (branch `research/cold-slot-projections`). `main` at `bb95ae0` has 45 commits this revision lacks, including lease changes, and was not tested.

## Setup

- Machine: Google Cloud `c3-standard-8-lssd`, 8 vCPUs, 32 GB, Ubuntu 24.04, kernel 7.0.0-1021-gcp, btrfs on local NVMe, nothing else running.
- Harness: `slot_sequence_bench.py` in this folder. Each method keeps one directory for a 10-transition sequence over six related Deltas: sibling forks, one composition, a far rewind and a v1 → v2 → v1 rewind. Only one method is allocated at a time.
- Every transition is verified: edited files must match the expected text, and the build output must match an independent reference worktree. 1 discarded warmup round, 5 measured rounds, method order rotated. No failures in any reported run.
- Each directory keeps its own build output. No target directory is shared between methods.
- Live-worker transitions include a checkpoint `slot sync` before retargeting (see the bug below).

## ripgrep 14.1.1, 213 files, incremental `cargo build`

Medians in ms, with min–max. Raw data: `results/ripgrep/`.

| Method | Switch | Build | Time to passing output | Whole sequence incl. setup and teardown |
|---|---:|---:|---:|---:|
| Plain checkout | 4 | 800 | 811 (512–907) | 14,470 |
| Retained worktree | 4 | 797 | 808 (506–935) | 14,511 |
| Live worker | 8 | 809 | 824 (521–923) | 14,747 |
| Live worker, no prewarm | 8 | 809 | 825 (521–931) | 14,702 |
| Reopened Slot | 21 | 819 | 848 (531–933) | 14,795 |

- The build is 97% of every transition and is the same for every method. A live worker has no incremental-build advantage over a directory that also stays put.
- Allocation is about 20 ms and the first cold build about 6.8–6.9 s for every method.
- Lockfile change (`Cargo.toml` and `Cargo.lock`): 1.85–1.91 s to a passing build for every method. The live worker kept the same lease process.
- Lease memory: 28.5 MB idle, 15 MB without prewarm. Each directory's `target/` is 446 MB.

## Linux kernel, 97,376 files, CRC generator compile

Two runs. Raw data: `results/kernel/` and `results/kernel-complete-tree/`.

| Method | Tree | Switch | Time to passing output | Allocate | Whole sequence incl. setup and teardown |
|---|---|---:|---:|---:|---:|
| Sparse worktree, tuned Git | `lib/` only | 4 steady, 38 for the first second | 48 and 81 (two runs) | 71 | 748 and 850 |
| Live worker | Complete | 6–7 | 50 (48–55) | 2,205–2,225 | 4,463–4,488 |
| Sparse worktree, default Git | `lib/` only | 87 | 132 (128–173) | 251 | 1,712 |
| Full checkout, tuned Git | Complete | 78 | 123 (119–629) | 8,129 | 11,638 |
| Full checkout, default Git | Complete | 102 | 147 (142–634) | 8,165 | 11,872–12,020 |
| Reopened Slot | Complete | 326 | 371 (369–380) | 2,201 | 7,716 |

"Tuned Git" is `feature.manyFiles=true`, `index.skipHash=true`, and for the sparse worktree `--sparse-index`.

- **Sparse, tuned:** switches take 38 ms for roughly the first second after the worktree is created, then 4 ms. The point of change varies from the 1st to the 10th transition, which is why the two runs report medians of 48 and 81 ms. Steady state is 4 ms. My inference is that this is Git re-checking index entries written in the same second as the index; I did not verify the cause.
- **Live worker vs tuned sparse:** a tie at steady state (6–7 ms against 4 ms to switch, 50 against about 47 ms to passing output). The worker costs about 2.1 s more to allocate and 1.7 s more to tear down, so it does not pay back in any realistic sequence.
- **Live worker vs tuned full checkout:** 2.5× faster per transition (50 against 123 ms), 3.7× faster to allocate (2.2 against 8.1 s) and 2.6× faster over the whole sequence (4.5 against 11.6 s). A full checkout grew the volume by about 1.5 GB in the default configuration; the disk counters are noisy and the other readings are unresolved.
- **Reopening a Slot is the slowest way to switch** at 371 ms. The earlier "6× faster than reopening" figure was real but compared against this path.
- **Search prewarm:** about 1.05 GB idle and 2.7 GB peak lease memory with it, 36 MB without, with identical timings in this workload.
- **Cold native kernel Slot allocation:** 2.2 s here across all rounds, against 6–7 s recorded on the laptop.
- The kernel compile does not reuse build output, so the stale-build trap applies only to ripgrep.

## Untracked file left in the directory before a switch

| Method | File visible in the next line of work | Cleanup |
|---|---:|---|
| Git directories (all variants) | 5 of 5 runs in every run | `git clean`: 2 ms sparse or ripgrep, 21 ms default sparse kernel, 89 ms full kernel checkout |
| Reopened Slot | 0 of 5 | — |
| Live worker, with checkpoint | 0 of 5 | — |

## Correctness bug found at `7a63a7d`

Retargeting a live worker that has an uncheckpointed untracked file leaves the directory on the old Delta:

1. Worker is on Delta A. An untracked file is written into its directory.
2. `vepo fork B worker --force`, then `vepo slot sync worker`.
3. Sync reports success (`lifted=1`). The worker ref now contains B's edit plus the untracked file. The directory still has A's content for the file B changed. A second sync does not repair it.

Running `vepo slot sync worker` before the fork avoids it: the file is removed and B's edit is applied. `repro_dirty.sh` reproduces it in a few seconds; it reproduced on every attempt.

## Stale-build check

With cargo 1.100.1, restoring older file content with a backdated timestamp still triggered a rebuild, so the timestamp trap did not trip on this toolchain. Separately, a binary left over from v2 fails the v1 output check, so the harness would catch a stale build if one occurred.

## What was not measured

- macOS. All numbers are from one Linux machine.
- A build that takes longer than about a second, or a test suite.
- More than one worker at a time, and automatic selection of a worker.
- A change of Git base between Deltas.
- `main` at `bb95ae0`.
- jj and Worktrunk.

## Verified vs inferred

Verified by measurement: every timing, memory and pass/fail figure above, and the bug reproduction. Inferred: the cause of the tuned sparse worktree's 38 ms first-second switches, and that the live worker's extra 16 ms on ripgrep is mostly the added checkpoint sync.

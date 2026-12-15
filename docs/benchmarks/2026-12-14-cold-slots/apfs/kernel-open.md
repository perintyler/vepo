# Opening the kernel on APFS

[Raw workflow results](kernel-open.json) for 97,376 tracked files at `bf5628ff6d9e` on an Apple M4. The machine was busy, with a starting one-minute load average of 40. Compare within a column, and avoid extrapolating from the absolute times. Each cell reports the median opening time in seconds and the median change in used space in decimal MB. The disk counter covers the entire filesystem and can move during background activity.

| Workflow | One, s / MB | Four, s / MB |
|---|---:|---:|
| Git worktree | 29.80 / 2011.1 | 171.02 / 7405.0 |
| Git sparse worktree, only `lib/` | **0.72 / 24.4** | **2.31 / 102.0** |
| clove, prepared image | 3.23 / 2.4 | 16.74 / 12.6 |
| Worktrunk | 33.25 / 2057.9 | 222.63 / 6263.4 |
| Native cold pool | 6.06 / 39.3 | 30.79 / 253.6 |
| Native warm pool | 0.65 / 1.0 | 4.19 / 5.4 |
| Lazy, empty caches | 1.24 / 0.7 | 5.74 / 3.3 |
| Delta only, no directory | 0.012 / 0.0 | 0.067 / 0.0 |

Sparse won both **cold** comparisons. Lazy opened 4.9× and 5.4× faster than the native cold pool, but still took 1.7× and 2.5× the time of sparse. Even warm reuse lost to sparse for four directories.

## Deferred work

Each verification reads the probe and checks the private index with `git ls-files`. Full checkouts also have to supply the correct out-of-cone kernel header. Median times below are summed across the opened directories within each sample. Space after verification includes the opening cost. It is a separate median, measured after the Git index becomes available.

| Workflow | First reads, ms | First Git, ms | Total MB after checks |
|---|---:|---:|---:|
| Sparse, one | 0.2 | 19.5 | 24.4 |
| Lazy, one | 7.6 | 173.7 | 10.9 |
| Sparse, four | 1.4 | 71.6 | 104.3 |
| Lazy, four | 13.7 | 1128.5 | 77.8 |

## Procedure

The workflow suite ran one warmup and five interleaved iterations. All 16 rows completed with five samples and zero recorded failures. Each cold lazy iteration used a fresh pool and empty vepo caches. The Git checkout was already initialized, and the OS page cache was left alone. The clove image build preceded timing. Four opens run sequentially and stay live together. A single checkout is the execution control in the [research workload](../../../LAZY_SLOTS.md#research-loop). It cannot provide four isolated working directories.

The initial command was paused after the two kernel open scenarios. This file contains those completed cases only.

```sh
VEPO_BENCH_LAZY_SLOT=1 python3 scripts/git_workflow_bench.py \
  --vepo target/release/vepo --repos linux,vue \
  --scenarios open1,open4,start-edit --iterations 5
```

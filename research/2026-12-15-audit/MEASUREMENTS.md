# Corrected directory timings · December 14 datasets

[Review](REVIEW.md) · [Recalculate](recount.py) · [Pinned source revisions](refs.tsv)

These two summaries selected `vepo new (no directory)` for every runnable-open row. This table uses the recorded directory medians in milliseconds. Git means a fresh full worktree, sparse means only the kernel's `lib/` cone. Clove used a prepared image. A dash means no successful median available. Ratios divide full Git time by Slot time, so values above 1 favor the Slot. Warm and cold refer to the Vepo pool. Nothing here times reuse of an existing Git directory.

Vue includes dependency preparation in the Git workflow. Comparisons include that setup difference. The macOS Vue single-open row attributes about 1,701 ms to offline dependency installation and 163 ms to adding the Git worktree. The Linux kernel label identifies source code. Host and filesystem are separate. These are historical samples, with no new timing runs or guarantees on current main.

## macOS M4

[summary.md](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/docs/benchmarks/2026-12-14-quiet/summary.md) · [results.md](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/docs/benchmarks/2026-12-14-quiet/results.md) · [vue-open.json](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/docs/benchmarks/2026-12-14-quiet/vue-open.json) · [linux.json](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/docs/benchmarks/2026-12-14-quiet/linux.json)

| Source | Dirs | Git | Sparse | Worktrunk | Clove | Cold Slot | Warm Slot | Git / cold | Git / warm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| kernel | 1 | 16,991.70 | 626.45 | 18,997.89 | — | 4,017.09 | 354.05 | 4.23× | 47.99× |
| kernel | 4 | 80,952.60 | 1,574.21 | 90,749.92 | — | 14,243.49 | 1,484.85 | 5.68× | 54.52× |
| vue | 1 | 1,885.67 | — | 3,293.09 | — | 239.97 | 134.23 | 7.86× | 14.05× |
| vue | 4 | 7,262.76 | — | 13,022.05 | — | 827.64 | 437.96 | 8.78× | 16.58× |
| vue | 16 | 29,413.05 | — | 65,919.09 | — | 3,566.37 | 1,972.57 | 8.25× | 14.91× |

## Linux ext4

[summary.md](https://github.com/perintyler/vepo/blob/551b446da1e97ea8c0c75f5e4898a6ccb8a66399/docs/benchmarks/2026-12-14-cloud-linux/summary.md) · [results.md](https://github.com/perintyler/vepo/blob/551b446da1e97ea8c0c75f5e4898a6ccb8a66399/docs/benchmarks/2026-12-14-cloud-linux/results.md) · [small/results.json](https://github.com/perintyler/vepo/blob/551b446da1e97ea8c0c75f5e4898a6ccb8a66399/docs/benchmarks/2026-12-14-cloud-linux/small/results.json) · [linux/results.json](https://github.com/perintyler/vepo/blob/551b446da1e97ea8c0c75f5e4898a6ccb8a66399/docs/benchmarks/2026-12-14-cloud-linux/linux/results.json)

| Source | Dirs | Git | Sparse | Worktrunk | Clove | Cold Slot | Warm Slot | Git / cold | Git / warm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| kernel | 1 | 5,870.27 | 378.39 | 5,909.59 | 519.58 | 3,950.40 | 312.23 | 1.49× | 18.80× |
| kernel | 4 | 23,438.16 | 801.16 | 22,679.73 | 2,274.98 | 15,748.98 | 1,416.84 | 1.49× | 16.54× |
| requests | 1 | 19.08 | — | 88.05 | — | 14.25 | 7.72 | 1.34× | 2.47× |
| requests | 4 | 71.67 | — | 382.30 | — | 55.42 | 28.08 | 1.29× | 2.55× |
| requests | 16 | 309.54 | — | 1,524.22 | — | 234.08 | 118.45 | 1.32× | 2.61× |
| vue | 1 | 665.97 | — | 498.08 | — | 97.47 | 65.61 | 6.83× | 10.15× |
| vue | 4 | 2,928.77 | — | 2,490.20 | — | 386.80 | 282.68 | 7.57× | 10.36× |
| vue | 16 | 11,617.82 | — | 12,138.16 | 1,173.18 | 1,453.97 | 1,147.93 | 7.99× | 10.12× |

The M4 dataset is named “quiet” but the Vue load average started at 11.87 and ended at 32.25 on 10 CPUs. Load average alone cannot attribute contention. Use these figures for historical comparisons only. The Linux [report](https://github.com/perintyler/vepo/blob/551b446da1e97ea8c0c75f5e4898a6ccb8a66399/docs/benchmarks/2026-12-14-cloud-linux/README.md) explicitly warns about the mixed ranking. The ext4 four-directory kernel case favors sparse Git even over warm full Slots. Use each option's coverage to decide which fits.

## Queue accounting

Recomputed from the [saved ledger](../2026-12-15-graph/archive/docs/benchmarks/2026-12-15-queue/runs.jsonl). The first numeric column includes all nine cases and all three rounds. The remaining columns cover the seven deterministic Jinja cases per round, excluding the synthetic fixture and injected flake. Each total includes independent audits. Wall time is the median of round totals.

| Method | Calls across nine cases × three | Calls per deterministic round | Retained out of 52 | Seconds |
|---|---:|---:|---:|---:|
| queue | 255 | 70 | 43 | 100.58 |
| rescue | 360 | 87 | 45 | 151.43 |
| bisect | 204 | 52 | 43 | 145.33 |
| drop | 231 | 55 | 45 | 170.09 |

All 108 decisions recorded a passing audit. Of 1,050 invocations, 132 were audits. The saved candidate sets are proposals in a controlled trial. Nothing here measures subsequent retries, reviewer time or adoption.

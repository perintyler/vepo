# Warm run overhead, December 15, 2026

Analyzed at 23:14 UTC. [Reproducer](split.py) and [aggregate results](report.json). The interval from 22:31:08 to 23:01:08 UTC matches the quoted 378 events, 34 successful saves, 120 warm unleased runs, zero leased runs and both percentiles. The original endpoints are unknown. A second observation of the moving 30-minute current-build window at 23:13 UTC was a different sample.

| Capture | Warm runs | Overhead p50 | Overhead p95 | Summed overhead | Summed mount |
|---|---:|---:|---:|---:|---:|
| Off | 81 | 1.38 s | 24.13 s | 530.39 s | 407.11 s |
| On | 39 | 4.81 s | 31.04 s | 301.64 s | 229.36 s |
| All | 120 | 3.40 s | 24.85 s | 832.02 s | 636.46 s |

Source inspection at 1772bd8 in crates/vepo-cli/src/main.rs and lease.rs shows that capture-off runs use an isolated checkout to avoid saving verification writes later. The lease path has additional eligibility checks. No observations here measure the effect of leasing. Warmth does not establish that two runs could share a target. Summed durations overlap under concurrency. Recorded mount time includes time waiting for resources. Build, repository, and machine load were uncontrolled.

Measure time spent acquiring a Slot, refreshing dependencies, applying changes, and scanning files. Compare eligible runs on one target with and without an open lease. Keep capture-off checks isolated and verify that generated files never leak into subsequent tasks.

## [Explore the 120 warm runs](vepo-warm-runs.html)

[Desktop preview](preview.png) · [Mobile preview](mobile.png)

The standalone chart embeds [anonymous measurements](durations.json) sorted by overhead. Each record contains overhead and mount time in microseconds followed by capture mode (0 off, 1 on). The 26 runs with at least 10 seconds of overhead accounted for 64.5% of summed overhead. This threshold is descriptive.

December 15, 2026 UTC. The data export matched all subgroup counts, percentiles and totals. Offline Chrome testing at 23:17:41 covered pointer interactions and five viewport widths. The 23:18 UTC final check verified the embedded measurements, filters, totals, rank selection, keyboard controls and offline layout at 320, 390, 900 and 1440 pixels. See [data preparation](visual-data.py), [browser validation](visual-check.py) and the [event log](../events.jsonl).

# Reconciliation handoff

2026-12-16 00:22 UTC · [Product goals and research map](../RESUME.md)

## Goal

A developer can leave an unfinished change, use another directory and resume safely. The saved version, current working files and desired version can differ. Preserve staging and stop before an ambiguous overwrite. Compare against an independently materialized view plus explicitly preserved local work.

## Shipped and parked

- [#45](https://github.com/perintyler/vepo/pull/45) merged as 518286d. [Review report](review/README.md) includes 12 focused cases and five successful CI jobs. The guarantee covers interrupted native sync on a stable base. Quiesce writers. Power loss, open writable file descriptors across rename and whole-directory atomicity remain outside that guarantee.
- [Draft #50](https://github.com/perintyler/vepo/pull/50) at 7f0ad9d shares decisions with workspace switching and incremental reuse. The first combined build passed 511 tests with three ignored. After two independent reviewers raised five issues, the revised build passed five focused tests. Raw non-UTF-8 link targets still require manual preservation during recovery. [Detailed checks, patch and remaining review](extension/README.md).
- These are correctness checks on RentAMac and GitHub runners. No machine load was recorded for the Mac checks. Draw no speed conclusions from their durations. The Mac test tree was deleted, Slots 34 and 35 were released and both local Deltas retained. The earlier [Linux experiment was torn down](teardown.log). Other sessions own their resources.

## Three steps on return

1. Check the live head and CI of #50 and the current main branch. Inspect changes to pool cleanup, staged release and environment isolation since this snapshot.
2. Ask for an independent review of the fixes before shipping. Test stale overlay metadata, case and Unicode aliases, directory swaps, staging, late edits and interruption against a fresh projection on Linux and macOS.
3. Measure overlay hashing and staging costs on representative warm workloads before enabling wider reuse. Record equivalence, median, tail, disk and memory, including losses to Git. Keep the complete timed record under research.

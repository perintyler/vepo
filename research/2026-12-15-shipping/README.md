# Slot isolation and private dependency refresh

Updated 2026-12-15 at 22:28 UTC. [Chronology, retries and timestamps](../TEST-LOG.md). Follow-up to the [everyday workflow study](../2026-12-15-everyday/README.md). Run `python3 -B verify.py` to check the recorded trials. All experiments used disposable repositories.

## What is ready for review

- [PR 34](https://github.com/perintyler/vepo/pull/34) at 62349bc keeps staged work in the owning native Slot. Four new regression tests failed before the fix and passed afterward. The original [release probe](../2026-12-15-everyday/experiment_test.py) ran 18 cases on macOS and 18 on Linux ext4. On each platform all twelve staged cases refused release and preserved the lease. The other six released. The next task's proposed commit tree contained only its own file in all 36 trials. The Mac trials were on the initial fix, before the extra failed-roll-forward check. A completed local commit remains capturable. An explicit uncaptured release can discard work. Stop writers before release.
- [PR 36](https://github.com/perintyler/vepo/pull/36) at 4061610 refreshes writable package directories. In two [installed-package probes](deps.py) on Linux, editing an existing package in an npm-style directory or through a pnpm link changed the host and reached the next Slot before this fix. Both probes passed after it. They used synthetic layouts. The Rust test also writes through a nested workspace link.
- [PR 29](https://github.com/perintyler/vepo/pull/29) at 45d7825 passed the original primary workspace probes for clean, dirty, existing target, staged refusal, add-all, and same-ref switching. [PR 31](https://github.com/perintyler/vepo/pull/31) at 0ef4ff8 passed its own suite but separately reproduced all five staged index cases in one round. It covers other local-file risks.
- [PR 35](https://github.com/perintyler/vepo/pull/35) at d9f9c840 changes the private Git directory layout. It overlaps PR 34 at cold index construction. [This integration patch](index-on-private-gitdir.patch) is the complete PR 34 change adapted to that exact PR 35 head. Apply it only to that revision, before applying PR 34. It keeps the private directory initializer, reads the base tree, resolves Git metadata for the guard and locates locks through Git in the test. The adapted version passed all four index tests and all 18 release cases on cloud Linux. The branches have not been combined upstream.

## CI and review

[PR 34 CI](https://github.com/perintyler/vepo/actions/runs/49660594201) passed all jobs. The [initial PR 36 run](https://github.com/perintyler/vepo/actions/runs/49661212173) failed a macOS assertion about the allocated Slot number. Test-only follow-up 1b2c56b checks refresh directly on the leased directory and independently verifies the next assignment. The [repeat](https://github.com/perintyler/vepo/actions/runs/49662640163) passed all three jobs. The production code is unchanged from 4061610. The [job and step record](ci.json) and [2,665 named Rust outcomes](ci-test-results.jsonl) retain both attempts. Both fixes remain open for independent review.

## Cloud verification

[Cloud record](cloud.json). The temporary VM and boot disk were deleted. Inventory showed zero VMs, disks and reserved addresses. The existing project alert was $5. Final charges were not verified.

An x86-64 Google Compute Engine e2-standard-8 ran Debian 12 on ext4. A combined disposable build of PRs 34 and 36 on ea42d2d passed `vepo check` with 356 tests passing and two ignored. The test runner removed inherited VEPO_DELTA and VEPO_TASK for the nested MCP fixtures and used two Rust test threads. A prior run inherited the outer Delta into a fixture expecting HEAD. A separate cache-pruning assertion failed intermittently under default parallelism, then passed serially. Reusing build artifacts from another revision produced stale Rust metadata, so the workspace crates were rebuilt. The local macOS check had stopped at a nested sandbox denial. A separate run of scripts/check.sh with both patches applied to a8c427b, the next main revision, passed formatting, Clippy and 359 tests using two Rust test threads. The two ignored tests were a lazy mount requiring FUSE and a helper. See [check totals](checks.json).

Three quiet [full Vue trials](vue.jsonl) used the combined debug binary, Node 22.24.0, pnpm 12.25.1, Vue c38f697f17840716c2ce6cdaba26ed7853b1c1e3 and the [full loop](../2026-12-15-everyday/full_loop.py) in preview-only mode. All nineteen checks passed in each trial. Eleven package directories were present, the new Vitest assertion ran, the same directory was reused and no dependency marker survived. The earlier ARM release numbers are a separate study.

## Faster repair is unsafe across owners

[Measurement](renew.py) used the same prepared 372 MiB Vue installation. Each trial changed bytes while restoring mtime and size, added a marker and replaced a command shim with a dangling link. A full checksum dry run checked the result outside the timer. The benchmark guard classified the three paired rounds as quiet.

| Refresh method | Median | Range |
| --- | ---: | ---: |
| Delete and copy privately | 1,944 ms | 1,927–1,988 ms |
| In-place checksum reconciliation | 534 ms | 533–541 ms |

The second method saved 1.41 seconds on this operation. It failed both [ownership probes](alias.py). A surviving hard link let a new owner change the seed. An open descriptor from the previous owner could still write into the new tree. Both trees passed a content check before those writes. Fresh copies passed both ownership tests. Keep in-place repair experimental. Investigate creating fresh private file identities from a clean image and account for creation, cleanup, disk use and outstanding writers. These measurements cover the refresh step alone.

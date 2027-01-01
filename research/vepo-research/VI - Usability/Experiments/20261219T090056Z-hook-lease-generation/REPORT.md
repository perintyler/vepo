# Hook ownership across Slot reuse and same-Delta reopening

A delayed release hook on the pin could capture a replacement Delta's pending edit and close its lease. The first guard fixed the different-Delta case by comparing the inherited Slot and socket paths. A subsequent controlled reopen used the same Delta, checkout path and socket with a different daemon. The retired hooks still checkpointed the new lease, and the release hook also closed it.

The final candidate exposes the daemon's existing session identity in the Slot environment. Implicit hooks compare it when the checkout matches and both sides have an identity. A sync resolved by Slot and an end request also carry the observed identity. The daemon checks it before either request can capture or release. Requests lacking the field still work, and the previous socket comparison protects a checkout reassigned to a different Delta.

| Same-Delta arm | Prior candidate | Final candidate |
| --- | --- | --- |
| Retired sync | Ref advanced | Quiet, ref unchanged, lease active |
| Retired release | Ref advanced, lease closed | Quiet, ref unchanged, lease active |
| Current and path-only controls | Existing routing | All four saved the intended bytes, with only release ending the lease |

The Rust regression also sends stale sessions directly to the live daemon for sync and release. Both requests are refused and leave the ref and bytes intact. The new CLI with the previous daemon passed three release cases. These tests use synthetic hook payloads and real native leases. Hooks without an inherited binding retain their path-based routing and do not carry evidence of an earlier generation.

The candidate is `vfr-usability-hook-lease-generation` at `8a1e39a9861a400e0b8f42449be5c23e5fc53ff8168c3fb4214e0c3e5f44f2f2`. The combined patch applies over exact integration v5 at `2c56af6a153bd32933a8c4bfef3c7542bed54a618df86b1987339b2b7ddc454e` on Git `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`. Sequential and combined patch application both reproduced all four saved files and Git executable flags. Combined patch SHA-256 is `346b164a498c7b157ceee716dc39cea6075a790247a46f534a960e68555aa11a`. Candidate macOS executable SHA-256 is `3b1d940a41b6700423d783c522a5b222d8d3f31073144b60b070853808cd5ceb`.

The baseline controls, exact checkpoint receipts and runnable scripts are in this directory and the preceding [release experiment](../20261219T085712Z-reused-slot-release/REPORT.md). Reproduce the two primary same-Delta cases with Python 3.13 and the already-built candidate.

    python3.13 -B replay-same-delta.py /path/to/candidate-vepo retired 1 sync
    python3.13 -B replay-same-delta.py /path/to/candidate-vepo retired 1 remove

Each script creates a remote-free temporary Git repository, disables autosave and observes the ref without a named view lookup.

## Binding limits from independent review

The independent review of the earlier sync-only patch identified same-ref restart and incomplete bindings as separate cases. The generation follow-up covers a same-ref restart when the complete Slot binding is inherited. In two final-candidate controls, dropping either the Slot directory or the socket from the retired environment retained legacy release behavior. The old hook captured the pending edit and closed the new lease in both cases. A bare Delta name in the sync hook takes the named fast path. Normal hook fixtures use absolute paths.

The configured check and direct package tests build from the exact candidate. The full direct run uses the assigned Slot's warm intermediate Cargo cache through the inherited `CARGO_BUILD_BUILD_DIR`. Its output executable is in the private test target outside the Slot pool. Explicitly clear that variable when a fully independent intermediate build directory is useful in a future replay.

## Final macOS verification

The exact generation candidate passed formatting, seven-crate all-target Clippy and one configured regression. The full direct CLI package passed 502 tests with zero failures and four ignored across 43 binaries, including all 36 lifecycle cases. Six same-Delta replays, three mixed-binary release replays and ten portable v5 smoke cases passed. The separate incomplete-binding controls reproduced the compatibility limit above. The scoped verifier matched the immutable portfolio controls and the assigned ref. The installed pin, PR 73 and PR 75 retain their checked identities.

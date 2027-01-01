# Configured checks and independent controls

All four local configured checks passed workspace formatting and Clippy with warnings denied. **All four exited 101** after 98 passing tests and three failures in the CLI capture_off_isolation suite. Two explicit nested sandbox_apply permission failures and a missing file at the lease boundary occurred before the changed library suites. The commands selected seven crates, because the inherited source already differs from its Git base in the check selector. The first 62 passing tests belong to the CLI unit suite. The per-revision JSON receipts give exact executed suite names and totals. No workspace-wide success is claimed.

| Pin | Revision | Direct successes from its built test binaries |
|---|---|---|
| amended | 4817878f8f63032005945591c2b874c0fe9d471fb8821b6ac4e63289b1ec678f | 14 syntax, 3 reader |
| freeze3 | 6a3c5081fcfa93e34f9252d47fd4936c0572af87f32ede47204318f5ec9e6f2b | 16 syntax, 3 reader |
| radix5 | 032e5858cd0d32d2ecaa2ce7960c9af6838d1e6a981d3d853c7404983cb66a53 | 18 syntax, 3 reader |
| split6 | 9e5f871e9080bbb3145180dc1c81edb4c12f07603eefab921f212293927e6c5d | 20 syntax, 3 reader, 7 draft-related |

The latest revision additionally passed all three failing CLI cases **using the same integration binary and CLI** in their own fresh test fixtures, directly outside the parent check while its private build was still available. The direct run was serial. This is evidence of a context-sensitive failure. It does not isolate all differences between the parent and direct runs. See capture-direct.log and capture.sha. The earlier failed filtered control at fa78ba3d39aa92cf7e17a24c208586dde6a9760e145040fe153a7ca6fa394b50 exposed a separate read-only fixture mistake. See exact1 for the preserved original check.

Local Rust 1.93.1, installed Vepo 2bb27f6 clean, owner base d6036f206787580a4b0f6d8548b43e1579589ecf. The dashboard also observed d6036f2-dirty during local integration tests, consistent with building modified Vepo from the research base. The external CLI remained unchanged. The private runner warned about the host Cargo.lock mismatch. Independent Mac tests used locked offline dependency resolution and verified source manifests. No performance conclusions follow from operational logs.

Replay from Slot 26 with the applicable resource window, replacing FULL_ID by each complete pin above.

    export CARGO_BUILD_JOBS=2 CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0
    export CARGO_INCREMENTAL=0 CARGO_NET_OFFLINE=true RUST_TEST_THREADS=2
    nice -n 15 vepo check FULL_ID

For direct coverage in the matching materialized source use the following selectors. Private test binaries from the actual checks were retained temporarily using retain.py for the first two selections and the analogous vepo_core selection on split6. The saved hashes document ephemeral paths.

    cargo test --locked --offline --lib -p vepo-project syntax:: -- --test-threads=1
    cargo test --locked --offline --lib -p vepo-direct source::objects -- --test-threads=1
    cargo test --locked --offline --lib -p vepo-core draft -- --test-threads=1
    cargo test --locked --offline -p vepo-cli --test capture_off_isolation -- capture_on_leased_runs_still_save lease_capture_preserves_nonzero_exit_and_saves_writes lease_capture_requires_the_same_slot_at_both_boundaries --test-threads=1

Evidence manifest SHA-256 577fbcff7634808c9d63fdfb4f7a0d30e17e7bb380a021b04df11d818f4c48b8. Use shasum -a 256 -c evidence.sha here. coverage.py accepts the corresponding complete check log and counts only completed harness results. Direct counts are separate from configured checks and from the approved rental runs. Further diagnosis of nested execution belongs in a separate infrastructure change.

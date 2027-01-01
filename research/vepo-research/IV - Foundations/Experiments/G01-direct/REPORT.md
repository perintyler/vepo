# Direct workspace verification

2026-12-19 UTC. Read-only project source vfr-1219-foundations 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, Git d6036f206787580a4b0f6d8548b43e1579589ecf in Slot 27. CLI/MCP pin 2bb27f6 clean. Rust and Cargo 1.93.1. The research changes are in the private program directory only. Configured vepo check vfr-1219-foundations selected seven crates from 78 inherited paths. Formatting and Clippy passed. Tests stopped after 98 passes at capture_off_isolation with two sandbox permission failures and one absent marker. No configured pass is claimed.

After local headroom recovered, the direct run in the assigned Slot inherited its launch environment. All three lease tests passed. The test cli_mcp_stdio_roundtrip expects absence of Slot guidance from a child, and received guidance. Direct total before stopping was 191 passed, one failed, two ignored. With VEPO_SLOT_DIR and VEPO_DELTA absent in the test process as in the adjacent fixture, the focused test passed.

The direct workspace rerun with those two variables absent and --no-fail-fast ran 55 top-level test and doc-test suites, **954 passed, one failed, five ignored**. Failure at crates/vepo-cli/tests/qa_pipelines.rs:1630. The disposable fixture's attempted export to its checked-out branch was refused, but the Slot-specific diagnostic differed from the expected diagnostic. A focused run and a full rerun of the same qa_pipelines binary without inherited lease and Slot context passed, 1/1 and 22/22 respectively. This isolates a context dependency without establishing which single variable accounts for it. Every nonignored test therefore has a passing observation across runs. No single all-green workspace result. The ignored cases cover virtual filesystem requirements, a helper and a benchmark. No CI claim.

The first counting script added a nested test child as if it were an extra top-level result. The child reported 292 filtered tests and reran virtual_lanes_are_shared_across_processes. count.py checks this and reconciles the corrected count with Cargo suite headers. Original counts preserved. To audit here run

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B count.py | diff - counts.txt

Direct commands used two build jobs and two test threads. Run only when headroom permits. The QA control used the already built disposable test fixture binary with SHA-256 d35afd7b18b91bee8ed15e8323027588583e1606009c18c37d1e76fedaf2c6de. The test itself made a temporary repository. No publication.

    CARGO_BUILD_JOBS=2 RUST_TEST_THREADS=2 cargo test --locked --offline --workspace
    env -u VEPO_SLOT_DIR -u VEPO_DELTA CARGO_BUILD_JOBS=2 RUST_TEST_THREADS=2 cargo test --locked --offline -p vepo-cli --test e2e cli_mcp_stdio_roundtrip -- --exact
    env -u VEPO_SLOT_DIR -u VEPO_DELTA CARGO_BUILD_JOBS=2 RUST_TEST_THREADS=2 cargo test --locked --offline --workspace --no-fail-fast
    env -u VEPO_SLOT_DIR -u VEPO_DELTA -u VEPO_TASK -u VEPO_SLOT -u VEPO_LEASE_SOCK -u VEPO_PORT_OFFSET -u VEPO_BASE_OID RUST_TEST_THREADS=2 "$CARGO_TARGET_DIR/debug/deps/qa_pipelines-702ee5b8f072fcae"

The binaries built from the inherited Delta emitted secondary d6036f2 dirty events. The clean CLI and MCP were unchanged. Native Vepo operation counts include tests and synthetic fixtures. They are unsuitable as per-agent metrics. No timers in Cargo output were used for performance claims.

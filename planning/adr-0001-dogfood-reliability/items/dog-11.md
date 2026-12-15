# dog-11: An ordinary run reports its phases, on success and on failure

Producers · r2 dog-34 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `run_in_virtual_checkout` returns timings even when it fails, and the caller records one `run` event after teardown.

**Done when**

1. Phase timings are returned through a small struct that the function fills as it goes and returns in both `Ok` and `Err` (the error type gains nothing; the function's signature gains an out-parameter or a wrapper result). `RunOutcome`'s existing fields and every existing struct literal of it compile unchanged.
2. With a child that sleeps 200 ms: execution is 200 ms ± 20 ms; the phases sum to within 5 ms of the total, where the total is measured by the same monotonic clock around the same call and any unattributed remainder is reported in a `residual` field rather than hidden.
3. A run whose child exits non-zero, a run refused because HEAD moved, and a run whose mount fails each record one `run` with the phases that were reached and the right exit class; phases not reached are absent, not zero.
4. Teardown is measured: the event is written after unmount returns. A teardown that is skipped (a preserved checkout) is absent.
5. `--no-capture`: capture, lifting and publication are absent; the event is still written.
6. Slot state uses what exists today: `cold` when `cold_ms` > 0, else `warm`. Rebuild reasons are deferred.
7. The ordinary MCP `vepo_run` path gets the same timings back, for dog-15 to record.

**Files.**
- May touch: `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_run.rs`, `changelog.d/dog-11.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_run.rs`, `changelog.d/dog-11.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 250, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_run`; `cargo test -p vepo-project`; `cargo test -p vepo-mcp`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-10

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-11.md`, in this pull request (tests-only items too: one line saying what was measured or proven).

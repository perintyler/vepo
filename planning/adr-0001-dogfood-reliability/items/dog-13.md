# dog-13: Event recording can be disabled, prunes itself after 90 days and costs under 1 ms

Milestone B · plan phase 3 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** User-level settings (`events = on|off`, `events_retention_days = 90`) and `VEPO_EVENTS=off`; pruning of events past retention; a benchmark that proves the overhead budget.

**Done when**

1. `VEPO_EVENTS=off`, or `events = "off"` in the user config, results in no file being created or written.
2. Events older than the retention are removed at most once a day, by whichever process notices first; two processes pruning at once do not error.
3. Retention 0 is rejected (use `off`).
4. `events_bench --overhead` reports median added latency per recorded event under 1 ms on the hosted Linux runner, and the measured number is written in `docs/PERFORMANCE_TARGETS.md`'s source table by dog-24.
5. A malformed user config file is ignored with one warning on stderr and never fails the command.

**Files.**
- May touch: `crates/vepo-core/src/user_config.rs`, `crates/vepo-core/src/events.rs`, `crates/vepo-core/src/lib.rs`, `crates/vepo-core/examples/events_bench.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `CHANGELOG.md`

New files (do not exist on `main` at `b16bc0c`): crates/vepo-core/src/user_config.rs, crates/vepo-core/src/events.rs, crates/vepo-core/examples/events_bench.rs. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core events`; `cargo test -p vepo-core user_config`; `cargo run --release -p vepo-core --example events_bench -- --overhead`. Mac run: none (the hosted `macos-latest` CI job runs the same tests).

**Risk.** Deletes data (its own event files past retention). Needs two reviews (`needs:two-reviews`).

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-12

**Stop if.** The owner chooses a different place for user-level settings (owner decision 3).

**Changelog.** The pull request body carries one `Changelog:` line; the milestone's closing item copies it into `CHANGELOG.md`.

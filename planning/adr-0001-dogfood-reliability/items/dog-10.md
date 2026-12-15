# dog-10: Commands that fail or exit directly still record one event, with a category

Producers · r2 dog-33 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `main.rs` has direct `process::exit` calls and returns errors as `anyhow` chains. Each exit records first, and errors are classified without storing their text.

**Done when**

1. Every `process::exit` site in `main.rs` goes through one function that records and then exits; a source test counts raw `process::exit(` occurrences in `crates/vepo-cli/src` outside that function and expects zero (the `rg` shim, which records nothing, is the listed exception).
2. A clap parse failure records `command: other`, outcome `error`, category `usage`; `--help` records nothing.
3. Classification: by downcasting to the error types that exist (`ProjectError`, `StoreError`, `io::Error`) and mapping variants to `ErrorCategory`; anything else is `other`. A test table produces one real failure per category.
4. `vepo run x -- false` records `command` with outcome `child_failed` and the child's exit code class (zero, non-zero, signal), not the code itself.
5. An error message containing a marker path (`vepo read x MARKER/none.ts`) leaves no marker in the events (raw, hex, base64).
6. A failure before a repository is found (bad `-C`) still records, with `repo` absent.

**Files.**
- May touch: `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/events_cli_failures.rs`, `changelog.d/dog-10.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_cli_failures.rs`, `changelog.d/dog-10.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_cli_failures`; `cargo test -p vepo-cli --test e2e`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-09

**Stop if.** Classifying an important failure needs a new error type threaded through more than `main.rs`. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-10.md`, in this pull request (tests-only items too: one line saying what was measured or proven).

# dog-16: `vepo open` and live mounts record their saves

Producers · r2 dog-37 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The third and fourth publishers. Last among the producers and cuttable: if it is cut, stats shows these origins as not instrumented rather than as zero.

**Done when**

1. Each published batch records one `save` with origin `open` or `mount`, using `save_metrics`.
2. A save held because HEAD moved records one `save` with `refused_head` when the hold starts, not one per poll.
3. A failed publish records `failed` once.
4. Neither loop passes its stderr messages or path lists to the recorder; probe with marker file names through a real `vepo mount`.
5. The model's `instrumented_origins` list (dog-20) includes `open` and `mount` only once this item has merged.

**Files.**
- May touch: `crates/vepo-cli/src/mount.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_mount.rs`, `changelog.d/dog-16.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_mount.rs`, `changelog.d/dog-16.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_mount`; `cargo test -p vepo-cli --test webapp_serve`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-15

**Stop if.** The bug-fix pull request for `vepo open` and `vepo mount` is not merged yet: wait for it; it changes these loops. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-16.md`, in this pull request (tests-only items too: one line saying what was measured or proven).

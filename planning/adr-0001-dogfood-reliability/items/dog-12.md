# dog-12: An ordinary run's save reports what changed and how each edit was lifted

Producers · r2 dog-35 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The `save` event for the first publisher: counts only.

**Done when**

1. One function, `save_metrics(ops, writes) -> SavePayload`, takes the lifted operations and returns counts, buckets and the `Language` × `Tier` table. It is the only place that looks at paths, and it returns none.
2. Fixtures with known results: a one-function change in a `.ts` file → `typescript` `declaration` 1; a `.vue` file changed inside its script block → `vue` `declaration`; a `.vue` file changed in its template → `vue` `line`; a binary file and a symlink → `blob`; an `.erb` change and a `.rb` constant change, each asserted against what the lifter does today (the test reads the lifter's output tier, it does not assume one).
3. Added, modified and deleted counts equal what the test wrote; ignored artifacts are not counted.
4. `large_changed` and `large_deleted` are set at exactly 100 and 50 and not at 99 and 49.
5. A save refused by the HEAD guard records `save` with outcome `refused_head` and zero counts, before the error returns.
6. Unit probe: ops built with marker paths, keys and contents produce a payload whose every field is checked against the expected numbers; integration probe as in dog-09 for a real run.

**Files.**
- May touch: `crates/vepo-project/src/save_metrics.rs`, `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_save.rs`, `changelog.d/dog-12.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-project/src/save_metrics.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_save.rs`, `changelog.d/dog-12.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 235, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-project save_metrics`; `cargo test -p vepo-cli --test events_save`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary (builds or stores event payloads). Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-11

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-12.md`, in this pull request (tests-only items too: one line saying what was measured or proven).

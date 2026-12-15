# dog-21: The model is built from events, a clock, the current build and an optional storage snapshot

Stats · r2 dog-43 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** A pure function: `build_model(events, now, current_build, live_storage) -> Model`. Nothing in it reads the disk, so the same inputs give the same bytes.

**Done when**

1. Given the checked-in event fixture and clock it produces exactly `model.golden.json`.
2. Same inputs twice: byte-identical JSON.
3. `live_storage` (sizes measured now by the caller) appears in `storage.now` even when there are zero events; with `None` the field is null.
4. Active days are counted in UTC from event times; builds seen are distinct (sha, dirty) pairs.
5. `large_saves` counts `save` events with either flag, and is listed per origin.
6. Suppression is applied after aggregation by one function, tested alone at 19 and 20 samples.

**Files.**
- May touch: `crates/vepo-core/src/stats_build.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-21.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

Not on `main` at `fac12cc` (new here or in an earlier item): `crates/vepo-core/src/stats_build.rs`, `changelog.d/dog-21.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 240, a judgment from reading the code and the second review's figures; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core stats_build`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-20

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

**Changelog.** One fragment, `changelog.d/dog-21.md`, in this pull request (tests-only items too: one line saying what was measured or proven).

# dog-28: The work is documented, the changelog compiled, and the ADR's claims tied to tests

Finish · r2 dog-50 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** User docs, and `CHANGELOG.md` from the fragments.

**Done when**

1. `changelog.d/MANIFEST` lists `dog-01` to `dog-27` (items that were cut are removed from it in the cutting commit); a test fails if a listed fragment is missing or an unlisted one exists. `CHANGELOG.md` Unreleased contains each fragment's text; this item's own entry is written directly.
2. `docs/DOGFOOD.md`: what is recorded and what never is; that it stays on the machine; how to turn it off, and that a broken config turns it off; where the files are; retention; `vepo stats` with each flag; how to read `insufficient` and `data_quality`; notes; that the `rg` shim's separate opt-in argument log is unrelated to events.
3. It also has: the one-line way to install a clean build for daily use (`cargo install --path crates/vepo-cli --locked` from a clean checkout of `main`), and why per-build comparisons need one; and a half-page weekly routine (run `vepo stats --since 7d`, `--compare`, read `vepo notes --since 7d`, pick at most three things).
4. `docs/PERFORMANCE_TARGETS.md` gains the per-command overhead table from dog-18 with machine and date.
5. The pull request body lists ADR Done-when 1 to 9, each with the test or attached run that proves it. A line without proof keeps the item open.

**Files.**
- May touch: `CHANGELOG.md`, `README.md`, `ARCHITECTURE.md`, `docs/DOGFOOD.md`, `docs/PERFORMANCE_TARGETS.md`, `changelog.d/MANIFEST`, `crates/vepo-cli/tests/changelog_manifest.rs`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `crates/*/src/**`, `scripts/**`

Not on `main` at `fac12cc` (new here or in an earlier item): `docs/DOGFOOD.md`, `changelog.d/MANIFEST`, `crates/vepo-cli/tests/changelog_manifest.rs`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Exception: `<= 0` non-test changed lines (documentation and one test).

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test changelog_manifest`. Mac run: none (documentation).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable: recording is on by default with an off switch (owner's plan); nothing here changes what a stored Delta means.

**Depends on.** dog-27, dog-08

**Stop if.** A documented behaviour has no test or attached run. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch), or if the work will pass 300 non-test lines.

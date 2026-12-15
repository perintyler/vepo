# dog-04: One function decides whether a change set is a bulk save, from thresholds that fail closed

Milestone A · plan phase 2.1 · was part of dog-03 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `save_guard::evaluate(changes, tracked, thresholds)` returns allow or needs-confirmation with the signal, the actual number, the threshold and the denominator. Thresholds load through a new fallible loader; `VepoConfig::load` keeps its signature and its warn-and-default behaviour for everything else.

**Done when**

1. Each signal is tested alone with the other two held under their limits: 100 changed trips, 99 does not; 50 deleted trips, 49 does not; 25% of tracked with at least 20 changed trips, 24% does not, and 25% with 19 changed does not.
2. A deletion counts toward `deleted` and toward `changed`; precedence when several trip is deleted, then changed, then percent, and the result lists all that tripped.
3. Zero tracked files never trips the percent signal.
4. `load_safety(repo)` returns an error for an unparseable `vepo.toml`, a threshold of 0 or a percent over 100; callers must refuse to save on error (the guard never silently falls back to defaults or to off).
5. Absent `[safety]` keys give 100, 50, 25 and 20.
6. The result type carries only numbers and an enum, so it can be an event payload unchanged.

**Files.**
- May touch: `crates/vepo-project/src/save_guard.rs`, `crates/vepo-project/src/lib.rs`, `crates/vepo-core/src/config.rs`, `changelog.d/dog-04.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-project/src/save_guard.rs`, `changelog.d/dog-04.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-project save_guard`; `cargo test -p vepo-core config`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** nothing

**Stop if.** The tracked-file count at a Delta's base costs more than about 1 ms on the Linux kernel fixture. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-04.md`, in this pull request; the milestone's closing item compiles it.

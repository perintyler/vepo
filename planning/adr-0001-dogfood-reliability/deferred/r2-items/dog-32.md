# dog-32: Recording can be turned off for good, and prunes itself after 90 days

Milestone B · plan phase 3 · was part of dog-13 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** User settings and the off switch, with a rule for bad input: when in doubt, do not record.

**Done when**

1. Precedence: `VEPO_EVENTS` (`on` or `off`), then `~/.config/vepo/config.toml`, then on.
2. With recording off, no instrumentation call creates the data directory, the key, or any file (the check happens before `data_dir()`).
3. A config file that does not parse, or has an unknown value for `events`, turns recording **off** and prints one warning that names the file but none of its contents.
4. `events_retention_days` (default 90, minimum 1): files wholly older are removed at most once per UTC day, by one process at a time; a second process skips.
5. Pruning removes only files the event store created, inside its own directory.
6. A running lease daemon picks up a changed setting within one checkpoint.

**Files.**
- May touch: `crates/vepo-core/src/user_config.rs`, `crates/vepo-core/src/events_store.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-32.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/user_config.rs`, `crates/vepo-core/src/events_store.rs`, `changelog.d/dog-32.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 230, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core user_config`; `cargo test -p vepo-core events_store`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Deletes data (its own files) by default: owner decision 9. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-31

**Stop if.** The owner answers decision 3 or 9 differently. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-32.md`, in this pull request; the milestone's closing item compiles it.

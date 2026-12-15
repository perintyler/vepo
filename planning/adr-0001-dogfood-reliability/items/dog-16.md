# dog-16: Recovery records are durable, private and bound to a repository

Milestone A · plan phase 2.2 · was part of dog-07 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** `data_dir()` and a `recovery` module in `vepo-core`. A record has a state (`intent`, `preserved`, `held`, `restored`, `discarded`), the repository identity, base commit, original Delta name and id, reason enum, time, and location.

**Done when**

1. `data_dir()` is `$VEPO_DATA_DIR`, else `$XDG_DATA_HOME/vepo`, else `~/.local/share/vepo`; created 0700; records 0600.
2. Records are written by temp file and rename; two processes recording at once get different ids.
3. A record names its repository by canonical path and the store's identity; `list_for(repo)` returns only that repository's records, `list_all()` every one.
4. `get` of an unknown id and `transition` from a wrong state return typed errors; no function here deletes a worktree.
5. The refusal-reason enum (`head_moved`, `bulk_changed`, `bulk_deleted`, `bulk_percent`, `declined`, `daemon_died`, `legacy`) is defined here in `vepo-core`; the guard's signals (dog-04) and the event schema (dog-29) map onto it rather than defining their own.
6. A record written by this build is ignored, not misread, by a reader that sees an unknown `schema` number; legacy records may have unknown base and Delta fields, typed as `Option`.
7. After rolling back to a build without this module, the preserved worktree is still a plain directory at the path the original message printed.

**Files.**
- May touch: `crates/vepo-core/src/data_dir.rs`, `crates/vepo-core/src/recovery.rs`, `crates/vepo-core/src/lib.rs`, `changelog.d/dog-16.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-core/src/data_dir.rs`, `crates/vepo-core/src/recovery.rs`, `changelog.d/dog-16.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 250, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-core recovery`; `cargo test -p vepo-core data_dir`. Mac run, before merge, on a Mac with a scratch `HOME`: `cargo test -p vepo-core data_dir` (directory modes).

**Risk.** Holds the only pointer to refused work. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-01

**Stop if.** A store has no stable identity to bind to besides its path. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-16.md`, in this pull request; the milestone's closing item compiles it.

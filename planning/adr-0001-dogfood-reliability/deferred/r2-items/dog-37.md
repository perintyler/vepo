# dog-37: `vepo open` and live mounts record their saves and holds

Milestone B · plan phase 3 · was part of dog-17 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The two remaining publishers.

**Done when**

1. Each published batch records one `mount_save` (source `open` or `mount`, files, duration, tiers).
2. A hold records one `refused_save` when it starts and when its version changes.
3. A preserved checkout records a `recovery` event with action `created` and reason enum, from the place dog-18 registers it.
4. None of these events contains the path lists or messages the loops already build for stderr.

**Files.**
- May touch: `crates/vepo-cli/src/mount.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_mount.rs`, `changelog.d/dog-37.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/instrument.rs`, `crates/vepo-cli/tests/events_mount.rs`, `changelog.d/dog-37.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 180, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test events_mount`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Privacy boundary. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-35

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-37.md`, in this pull request; the milestone's closing item compiles it.

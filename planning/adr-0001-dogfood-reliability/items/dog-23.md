# dog-23: `vepo recover restore <id> --into <name>` creates a new Delta and never overwrites one

Milestone A · plan phase 2.2 · was part of dog-09 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Restore lifts the filtered tree of dog-22 into a new Delta at the recorded base, through `create_ref_if_absent`.

**Done when**

1. `restore <id> --into recovered-feature` creates the Delta; its projected files equal the preserved tree's filtered files byte for byte, with modes and links.
2. An existing `--into` name is refused; two concurrent restores into one name: one succeeds, one gets `AlreadyExists`.
3. Default name `recovered-<original>`, then `-2`, `-3`.
4. When the preserved tree is at another commit (the HEAD-moved case), restore refuses unless `--accept-foreign-head` is given after the diff was shown; this is the one case where restoring could import another branch's files.
5. Restore is not subject to the bulk guard (the user asked for exactly this set) and says so in its output; ADR Done-when 3 names this exemption.
6. The record stays, in state `restored`, until discarded.

**Files.**
- May touch: `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/recover_restore.rs`, `changelog.d/dog-23.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/tests/recover_restore.rs`, `changelog.d/dog-23.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 240, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_restore`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Restore path; can import a large change set. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-22, dog-15

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-23.md`, in this pull request; the milestone's closing item compiles it.

# dog-03: `vepo open`, `vepo mount` and batch edits publish under the publication lock, and a failed publish is an error

Milestone A · plan phase 2 · new in revision 2 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Existing defect, found by the review (finding 4) and confirmed on `main`: `vepo open` and `vepo mount` create blobs before taking the publication lock, so a concurrent `vepo gc` can sweep them; `vepo open` also ignores a failed `cas_ref` and prints success. Fix it before any item adds more GC.

**Done when**

1. With a barrier between lift and publish in `vepo open`, a concurrent `vepo gc` leaves every blob of the published Delta readable.
2. The same for `vepo mount`, for CLI and MCP batch edit, and for `vepo rebase`.
3. A `cas_ref` that loses a race in `vepo open` is reported and the save retried against the new ref or held; `auto-lifted save` is printed only after the ref moved.
4. No prompt or sleep happens while the lock is held (a test asserts the lock is free while `vepo open` waits between polls).
5. The barrier is a test-only hook compiled under `cfg(test)` or an env var read only in debug builds.

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/mount.rs`, `crates/vepo-mcp/src/lib.rs`, `crates/vepo-core/src/store.rs`, `crates/vepo-cli/tests/publication_race.rs`, `changelog.d/dog-03.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/publication_race.rs`, `changelog.d/dog-03.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test publication_race`; `cargo test -p vepo-core store`; `cargo test -p vepo-cli --test lifecycle_chaos`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Store publication and GC interaction; data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-01

**Stop if.** Holding the lock across a whole mount batch blocks `vepo gc` for more than a few hundred milliseconds. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-03.md`, in this pull request; the milestone's closing item compiles it.

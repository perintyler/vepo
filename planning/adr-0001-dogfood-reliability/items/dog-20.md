# dog-20: `vepo recover` and `vepo recover show <id>` list what is waiting

Milestone A · plan phase 2.2 · was part of dog-08 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Read-only commands over the registry, after a `reconcile`.

**Done when**

1. `vepo recover` in a repository lists that repository's records: id, state, Delta, reason, age, size; `--all` lists every repository's.
2. `vepo recover show <id>` prints the record and location; `legacy` records show unknown fields as unknown.
3. `--json` on both, with a `schema` number and a documented shape.
4. Nothing pending: one line, exit 0. A record whose worktree is gone is shown as `missing`.
5. Both commands appear in `vepo help-all`.

**Files.**
- May touch: `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/recover_cli.rs`, `changelog.d/dog-20.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/src/recover.rs`, `crates/vepo-cli/tests/recover_cli.rs`, `changelog.d/dog-20.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 200, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_cli`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** None.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-18

**Stop if.** A Done-when line cannot be met inside the listed files. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-20.md`, in this pull request; the milestone's closing item compiles it.

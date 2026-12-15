# dog-18: Every interactive refusal that ends a session registers a recovery

Milestone A · plan phase 2.2 · was part of dog-08 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The disposition table in the spec (section 4) is implemented for `open`, `mount` on rename-capable backends, and a terminal `vepo run` declined with `n`.

**Done when**

1. `vepo open` ending with a held or HEAD-refused set: a `preserved` record exists; the message keeps the preserved path alone on its existing line and adds the recovery id on a new line (`e2e` path assertions pass unchanged).
2. A stopped `vepo mount` on a locked checkout: same; `.vepo/mounts/<name>.recovery` names the id.
3. A terminal `vepo run` declined with `n`: the checkout is preserved and recorded instead of unmounted.
4. An unattended refused `vepo run` creates no record (decision 5) and says so.
5. Each record carries repository, base, Delta and reason from the call site, not from the worktree.

**Files.**
- May touch: `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/src/mount.rs`, `crates/vepo-project/src/lib.rs`, `crates/vepo-cli/tests/recover_register.rs`, `crates/vepo-cli/tests/e2e.rs`, `changelog.d/dog-18.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/recover_register.rs`, `changelog.d/dog-18.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 220, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test recover_register`; `cargo test -p vepo-cli --test e2e`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-17, dog-13

**Stop if.** Diverting a declined run from unmount leaves a service lease or port allocation open. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-18.md`, in this pull request; the milestone's closing item compiles it.

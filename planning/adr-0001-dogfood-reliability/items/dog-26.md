# dog-26: The installer switches atomically, keeps history, and rolls back without compiling

Milestone A · plan phase 1 · was part of dog-02 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** Second half: `current` and `previous` links, the `~/.local/bin/vepo` symlink, `--rollback`, `--list`.

**Done when**

1. `~/.local/bin/vepo` is replaced by renaming a temp symlink over it; a loop running `vepo --version` during 100 switches never fails.
2. An existing regular file there is first copied into `versions/pre-dogfood/bin/vepo` and recorded as the previous version; only then is the symlink renamed over it, so there is no moment without a `vepo`. If `pre-dogfood` exists it is not overwritten.
3. A failed build or smoke test leaves `bin/vepo`, `current` and `previous` byte-identical.
4. `--rollback` switches to `previous` (including `pre-dogfood`) and runs no compiler (the test puts a failing `cargo` first on `PATH`); rollback twice returns to where it started.
5. `--list` marks current and previous; reinstalling the current sha changes nothing and says so.
6. After `cargo build --release` in the checkout, `readlink` and the hash of the installed binary are unchanged (ADR Done-when 2).
7. Before the first switch the script reports what `command -v vepo` resolves to. If that is not `~/.local/bin/vepo`, it installs there anyway, changes nothing at the other location, and says that the other one still wins on `PATH` and how to fix the order; `--list` repeats the warning until `command -v vepo` resolves to the managed link.

**Files.**
- May touch: `scripts/dogfood-install.sh`, `crates/vepo-cli/tests/dogfood_install_switch.rs`, `changelog.d/dog-26.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `scripts/dogfood-install.sh`, `crates/vepo-cli/tests/dogfood_install_switch.rs`, `changelog.d/dog-26.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 170, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test dogfood_install_switch`. Mac run, before merge, on a Mac with a scratch `HOME`: install, second install, rollback under `VEPO_DOGFOOD_PREFIX`, then the same against the real `~/.local/bin` by the owner.

**Risk.** Upgrade and rollback path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-25

**Stop if.** `~/.local/bin` is not on the owner's `PATH` at all. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-26.md`, in this pull request; the milestone's closing item compiles it.

# dog-13: Live mounts hold a bulk save, release it on request, and drain on stop

Milestone A · plan phase 2.1 · was part of dog-06 in revision 1 · ADR 0001 ([spec](../adr-spec.md), [ledger](../SLICE-LEDGER.md))

**Deliver.** The mount watcher loop feeds the same collector and window. It has no terminal: it holds, as it already does when HEAD moves. Stopping a mount drains the last batch first (today it can be dropped).

**Done when**

1. A staggered rewrite under `vepo mount` (events arriving one at a time) holds once the window trips.
2. `vepo mount <name> --allow-bulk-save` releases exactly the held version; a foreground mount at a terminal asks instead.
3. Stopping the mount processes events already queued before deciding whether anything is unsaved.
4. A mount that stops with a held set preserves the checkout through the existing path when the backend allows it; the FSKit backend is dog-19.
5. Edits under the threshold keep lifting while nothing is held; incoming Delta changes never overwrite a held path.

**Files.**
- May touch: `crates/vepo-cli/src/mount.rs`, `crates/vepo-cli/src/main.rs`, `crates/vepo-cli/tests/bulk_save_mount.rs`, `changelog.d/dog-13.md`
- Must not touch: `.github/**`, `GOAL.md`, `docs/BENCHMARKS.md`, `Cargo.lock`, `CHANGELOG.md`

New in this item or an earlier one (not on `main` at `e0d2e0c`): `crates/vepo-cli/tests/bulk_save_mount.rs`, `changelog.d/dog-13.md`. Every other path was checked with `git cat-file -e origin/main:<path>`.

**Size budget.** Normal (`<= 300` non-test changed lines). Estimate: about 260, from reading the code; not measured.

**Run.** `cargo fmt --all -- --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test -p vepo-cli --test bulk_save_mount`; `cargo test -p vepo-cli --test webapp_serve`. Mac run: none (the hosted `macos-latest` job runs the same tests).

**Risk.** Safety boundary; data-loss path. Two reviews.

**Removes a feature?** No.

**Path.** Normal.

**New behaviour.** Off by default? Not applicable.

**Depends on.** dog-12

**Stop if.** The 15 ms drain window cannot be extended on stop without delaying editor shutdown noticeably. Also stop if a new dependency is needed (`Cargo.lock` is in Must not touch).

**Changelog.** One fragment, `changelog.d/dog-13.md`, in this pull request; the milestone's closing item compiles it.

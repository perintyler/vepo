# Workspace and idle Slot reconciliation

2026-12-16 00:19 UTC · [Draft PR 50](https://github.com/perintyler/vepo/pull/50) · head 7f0ad9d · Delta extend-reconciliation-0007 at c0645385a0b1 · [patch](changes.patch)

This single draft extends #45 to primary workspace switching and incremental Git base updates in the warm pool. It shares the path decision. Each caller retains its own recovery policy. Pool interruption still relies on a dirty marker. Cold rebuilds and same-base overlay retirement remain separate.

## Independent review and fixes to recheck

| Reported failure | Candidate change |
|---|---|
| An intentional overlay looked like a late edit | Record mount-time fingerprints beside the Slot and intersect with the retained list and base |
| Parallel writers raced creating a shared directory | Reopen an existing directory without following a link |
| A case-only rename skipped the destination | Check single-link filesystem identity against scheduled removals |
| A replacement link exposed deleted children through the target | Treat the link as a leaf when observing, planning and verifying paths |
| A raw non-UTF-8 target could block interrupted switch recovery | Preserve the link, explain moving it aside and retrying, and test that route. Automatic encoding is still unavailable |

## Evidence and resume criteria

- The [first complete Mac run](mac-merged.log) on [initial bytes](initial.sha256) passed 511 tests with three ignored, including both Python regression tests. It predates these five fixes.
- [Second check](extcheck2.log) passed four focused cases. [Final check](extcheck3.log) ended at 00:18:25 UTC with five focused tests, formatting and Clippy passing. A single test exercises the three pooled reuse fixes. The fifth test checks refusal, manual preservation and successful retry for an interrupted non-UTF-8 rename. [Readback](readback.log) verified the six files. [Combined tree verification](confirmed.log) matched the tested file hashes to the Git merge of 518286d and 7f0ad9d.
- [CI](https://github.com/perintyler/vepo/actions/runs/49682158467) started at 00:18:46 UTC. Check its conclusion and current head before continuing. The two blind reviewers saw the earlier draft. A second independent pass on the fixes is outstanding.
- Inspect stale sidecars after Slot recreation, unexpected edits during mounting, staging, hardlinks, Unicode aliases, directory swaps, post-write deletion checks and crash boundaries. Test against a fresh projection. Measure overhead for large overlays before accepting extra reads on the warm path. Re-run full Linux and Mac suites against current main after any changes.
- [RentAMac cleanup](teardown-mac.log) finished at 00:18:53 UTC. Local Slot 35 was released at 00:19:04 UTC with its Delta retained. No active lease is needed to resume. Use the draft branch or a fresh Slot from its Delta.

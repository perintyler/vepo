# Native Slot release review, 2026-12-15 UTC

This follows the [earlier isolation study](../2026-12-15-shipping/README.md). Its cloud and Vue results apply to the earlier revisions. The updated branches use the required macOS Vepo check and GitHub Actions. No new cloud instance was provisioned for the reviews.

## Independent code review

Review times below are UTC observations. Each reviewer worked without the previous reviewers’ findings. Approvals below refer to independent agent code review only. The review did not change GitHub protection requirements.

- By 22:37:42, reviewers requested changes on both branches. #34 needed to cover inherited Git environment variables, lease compatibility, idle native Slots, legacy per-commit pools, local commits that replace intent-to-add entries, and cleanup under locks. Integrated the local file recovery changes from 842c62e. #36 needed to cover deeper installations, absolute in-repository links, writable-to-read-only changes, setup progress and invalidation of workspace installations. A nested manifest alone cannot establish workspace membership.
- 22:41 through 22:43. The second index review found that Git could resolve relative pool paths twice. The regression now checks a clean relative Slot and a staged one. The reviewer approved e196c7a at 22:43:10.
- 22:42:59. The second dependency review found that applying Delta bytes could follow the host virtual store before isolation. It also found missing warm installations and loss of the writable marker on roll-forward. Detach before applying or removing overlays, check linked parents, preserve the ownership marker across invalidation and repair missing installations. The reviewer approved the amended file at 22:44:46. It was compared byte for byte with the exported 45cfb7d.
- At 22:45 the two branches combined cleanly in a Git merge-tree check. This checks textual compatibility only.

## Tests

The [event log](../events.jsonl) records the local command, start and finish times. Log files report test names. The time of an individual local assertion is bounded by the suite times. GitHub job files include step start and completion times and link to the job. The tests-*.jsonl files record UTC times on named results in available job logs. Counts can include a separate btrfs rerun. Canceled logs may be incomplete.

| Finished UTC | Revision and scope | Result |
|---|---|---|
| 22:38:06 | [#34 early review](initial-34.log), caller_index | Passed |
| 22:38:22 | [#36 early review](initial-36.log), writable_ | Clippy stopped at a nested conditional in the progress test. Simplified the assertion. |
| 22:41:09 | [68a9489](shared-34.log), index_ | Eight named tests passed. Rustdoc lost the project library while two revisions shared a Cargo target. Repeated serially. |
| 22:42:47 | [7fa39f1](7fa39f1.log), mac_skeleton::tests | 32 passed |
| 22:44:37 | [e196c7a](e196c7a.log), index_ | Nine passed including the relative Slot test |
| 22:46:11 | [45cfb7d](45cfb7d-shared.log), mac_skeleton::tests | 33 passed. The shared pool gave the temporary repository a collision suffix. The test requires the bare basename. Retried in an isolated pool with one test thread. |
| 22:50:07 | [45cfb7d isolated](45cfb7d.log), mac_skeleton::tests | All 34 passed with a separate VEPO_SKELETON_DIR and RUST_TEST_THREADS=1. No code change. |

## Shipping record

The [job and test ledger](CI.md) includes superseded builds. Both reviewed PR tips passed the five CI jobs. Nextest reported two skipped tests per platform on each tip.

| PR | Reviewed revision | Linux passed | macOS passed | Merged to main UTC | Merge |
|---|---|---:|---:|---|---|
| [34](https://github.com/perintyler/vepo/pull/34) | e196c7a | 468 | 449 | 22:47:45 | dfdfe2f |
| [36](https://github.com/perintyler/vepo/pull/36) | 45cfb7d | 470 | 451 | 22:50:13 | 3c0df61 |

22:50:23 UTC observation. Both reviewed heads are ancestors of main. The final tree 58359f67d2db413b727469f67d28a1d1b257a96b matched the pre-merge tree of dfdfe2f and 45cfb7d. The combined diff passed git diff --check. No CLI install or release tag was performed.

The changes address native Slots. Stop active writers before release. Existing daemons may need replacement, and linked dependencies intentionally installed outside the repository are beyond the tested isolation boundary. Writable refresh does extra copying. Run the everyday workflow study again before using earlier timings to characterize this revision.

## Interaction with #35

[Combined run](https://github.com/perintyler/vepo/actions/runs/49667419839) on 3c0df61 passed all five jobs. Linux nextest passed 478 and macOS passed 459. At 22:51:35 UTC, [#35](https://github.com/perintyler/vepo/pull/35) landed separately as 3d6ccde. It moved private Git directories into .git-slots next to each checkout.

The [next run](https://github.com/perintyler/vepo/actions/runs/49667666370) failed index_legacy_pool_preserves_staged_bytes_on_mount_and_gc on both platforms twice. The legacy fixture moves a directory and stages a file there. Its Git file still references the original private directory. A new lease could reuse that number, reset the private index and allow cleanup to remove the moved checkout. The last Git command then failed because the directory was gone. Linux reported 477 passes and one failure. macOS reported 458 passes and one failure. Each skipped two tests.

[Follow-up #37](https://github.com/perintyler/vepo/pull/37) checks detached indexes when allocating or clearing a Slot number, includes private directories while locking an orphaned pool and excludes the shared metadata directory from independent size-based eviction. It keeps the original test and covers moving a checkout outside the pool, protecting it while staged and recovering the number after unstaging. An independent blind reviewer approved 03135c1 at 22:55:42 UTC. The configured cache limit can now undercount private Git metadata. Moving active checkouts is outside the supported workflow.

22:58:50 UTC. The [local check](03135c1.log) passed formatting, Clippy, and ten filtered tests. All five [PR checks](https://github.com/perintyler/vepo/actions/runs/49668386987) passed with 479 Linux and 460 macOS nextest passes and two skips per platform. Both the original legacy regression and the second moved-checkout test passed. The Linux live btrfs run added eight passed checks.

22:59:27 UTC. #37 merged as 1837df17cdfa2d216028bc45863d659facb10549. At 22:59:35, ancestry checks found e196c7a, 45cfb7d and 03135c1 on main. The published merge and the last reviewed revision have the identical Git tree fae38e593fac6bf5ad0980ca0219ba00a3e0b787. The checks above report the reviewed PR run. The automatic post-merge rerun is separate. All three temporary review Slots were released. No release tag or local binary installation was made.

# Can Vepo win the everyday worktree loop?

December 15, 2026 · [Measurement tables](RESULTS.md) · [Isolation failures](ISOLATION.md) · [Methods and reproduction](METHODS.md) · [Experimental patch](isolated-experiment.patch)

**Fix workspace isolation first.** The pinned upstream build, the preview and two copies of the installed CLI all carried work across tasks. For now keep staged Slots active and use separate Git worktrees for uncommitted work. Inspect both the working tree and the staged diff before committing in any reused directory.

## The two release blockers

1. **A different task's staged content can enter a commit.** All 90 staged Slot reuse trials inherited the prior index. All 18 unstaged controls stayed clean. A separate commit-tree probe showed how Git would include the earlier work. B could have the right bytes on disk while its index was wrong.
2. **Switching away and back can rewrite the wrong saved change.** In all 12 dirty primary-workspace transitions, B initially had a clean saved view while A’s files remained in its directory. Returning to A silently captured those files into B. This affected newly created and existing targets.

These counts cover two builds on three filesystems, with constructed failure cases. They measure reproducibility. They do not estimate the frequency in normal use. Separate installed CLI retests on [e110e96](installed/version.txt) and [9ce89b2](current/version.txt) reproduced both. The host repos stayed clean.

The [scratch patch](isolated-experiment.patch) kept staged and privately committed tasks open, included newly captured paths when switching and reread the target following capture. Both Mac and Linux builds passed the 36 release cases combined. Four dirty primary-switch trials and two same-ref trials also passed. The patch has no effect on the installed CLI. The primary workspace still exposes an internal marker to `git add -A`. Concurrent index changes, stale pool recovery, crash recovery and other release paths require review.

## Where the time goes

Medians in seconds across the full scripted command loop. This includes a fresh runnable directory, first Git status, edit and stage, both diffs, a focused test, leaving and returning, deliberate discard after verification, a second assignment and final cleanup. The file and index invariants passed in the timed path. That path deliberately releases a clean task.

| Fixture and host filesystem | Vepo | Preview | Git | Configured Git | Worktrunk | Sparse Git |
|---|---:|---:|---:|---:|---:|---:|
| Kernel, ext4 | 6.08 | 5.80 | 13.37 | 13.18 | 13.38 | 1.15 |
| Kernel, btrfs loopback | 5.62 | 5.55 | 15.04 | 15.64 | 24.24 | 1.27 |
| Vue, root packages, ext4 | 3.81 | 3.83 | 1.33 | 1.32 | 1.38 | — |
| Vue, root packages, btrfs loopback | 3.47 | 3.43 | 1.34 | 1.36 | 1.45 | — |

The Vue rows above let Git and Worktrunk share an existing dependency directory. The controls below change that assumption. Noisy runs were excluded, leaving 107 measured task loops across six comparisons including the two controls. The timing samples are small and the preview's differences from upstream do not justify a general speed claim.

### Complete and sparse trees

On ext4 Vepo completed the kernel task 2.20× as fast as plain full Git and 2.17× as fast as configured full Git. On loopback btrfs the ratio against plain full Git was 2.67×. The first native Git status after a cold open took 293 ms on ext4 and 324 ms on the btrfs mount. The former 22.5 s Linux status observation came from another build and setup. This study cannot attribute the difference to a single fix.

On btrfs alone, Git spent 10.89 s getting a usable full directory and 2.98 s on final cleanup. Vepo spent 3.72 s and 0.20 s respectively. Vepo retained a warm pool measured at about 1.79 GiB by du. The active portion took 0.96 s with Vepo and 1.07 s with Git. A retained Git directory switched to the next task in 386 ms against 655 ms for releasing and reusing the Slot. Sparse Git won when a partial tree sufficed. This is a focused CRC generator check, with btrfs on a loopback device. The Mac was too busy for defensible timings.

### Dependency preparation

With only the root dependencies needed by the Vue spec, five rounds per Linux filesystem favored Git sharing those dependencies. On ext4 the active portion took 1.13 s in Vepo vs 1.21 s in Git. Reassigning the directory took 1.47 s in Vepo vs 9 ms in Git. Vepo leases request writable dependencies, so the sharing comparison answers a different question from the private and fully prepared controls.

The private-installation controls narrow the gap. With root packages on ext4, Git took 2.61 s retaining its private dependency copy. Renewing the copy on each assignment took 3.62 s. Vepo took 3.95 s. The marker survived every retention trial and none of the renewal or Vepo trials. Under this single probe for a clean second assignment, Vepo took 9% longer than the Git renewal workflow.

Restoring all eleven package-level dependency directories on ext4 produced a 3.98 s Vepo loop vs 1.40 s for Git with symlinks and 2.50 s for Git retaining a private copy. The active portion was 1.22 s for Vepo and 1.21 s for Git with a private copy. The second assignment alone took 1.53 s for Vepo vs 9 ms for Git retaining its copy. No Vepo marker survived on reassignment. This is evidence about the probed path. It does not prove complete dependency isolation.

### Product priorities

1. Block release when staged work or a private HEAD could escape. Quarantine previously used directories whose Git state cannot be attributed. Fix primary switching and the visible marker. Make the isolation tests required before publishing speed claims.
2. Give developers a clear choice between keeping an existing directory for the same task and obtaining an independent directory for another task. Show what is retained, what is private and what will be discarded.
3. Measure whether a clean, reusable dependency image can reduce the 1.5 s Vue reassignment without leaking the previous task’s writes. Compare against Git renewing a private copy and a retained Git directory. Run the same marker checks and verify the dependency key actually matches.
4. Repeat the same workload on a quiet Mac and dedicated native btrfs storage. Keep graph-based result reuse and scheduling separate from this work.

## Evidence boundaries

The controlled comparisons used upstream `15ebb92` and the optimized local `field-dogfood` preview at `49540027baaa`. The stats change in `e110e96` and the lease change in `9ce89b2` landed during testing. Each method runs three kernel rounds and five main Vue rounds per Linux filesystem. Follow-up dependency controls use three rounds on ext4. Reported totals are the median of each run’s summed user commands. The separate risk probes intentionally exercise states the timed path avoids. See [raw results and exclusions](RESULTS.md).

[Cloud record](cloud.json) · The temporary VM was deleted. The project budget alert is set to $5 for a fixed period. Final billed cost was not verified.


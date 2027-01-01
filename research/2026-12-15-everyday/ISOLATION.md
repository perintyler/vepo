# Two ways work crossed task boundaries

[Overview](README.md) · [Verified counts](RESULTS.md) · [Scratch patch](isolated-experiment.patch)

## 1. A new Slot can inherit another task’s Git index

**Impact.** Task B can commit changes from A while the working file in B is byte-for-byte correct. Git stages content in a separate index. A correct projection on disk is insufficient.

**Reproduction.** [isolation.py](isolation.py) creates a new temporary repository for every case. Task A edits a tracked file, stages the change, then optionally edits the same file again. It releases A normally, reuses the same physical Slot for unrelated B, checks the disk and the index independently, then returns to A. One variant calls `slot sync` first. A different variant puts the working file back to its original bytes while leaving the staged edit in place.

On APFS, ext4 and loopback btrfs, each build inherited A’s index in all 15 staged trials per filesystem. B’s working file was the base in every run. The pre-release sync did not prevent the leak. Each build passed all three unstaged-only controls on each filesystem. These 90/90 failures and 18/18 controls are deliberately constructed cases. They do not estimate user incidence.

[guard_probe.py](guard_probe.py) also tries a new staged file, deletion, rename and a private commit. The test writes only synthetic data. In B it stages just `b.txt` and asks Git to build the proposed tree with `git write-tree`. In the failing cases, the resulting diff includes A’s paths. No push or real repository commit is required to establish the risk. Across both builds and three filesystems, 36 of 54 default trials produced an unexpected tree, including every staged modification, addition, deletion and rename. The 18 other trials were clean, unstaged or private-commit controls. The preflight kept the 42 staged or privately committed tasks open and gave B a different directory. All 54 controls with that policy produced the expected tree.

**Relevant code.** In [lease end](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/crates/vepo-cli/src/lease.rs#L1943-L1988) a successful checkpoint permits release. [Native unmount](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/crates/vepo-project/src/mac_skeleton.rs#L3242-L3294) cleans particular intent-to-add entries and marks the directory clean. The ordinary staged blob survives. Reopening A can make the stage appear to have been preserved correctly because its index never left the shared physical directory.

**Containment.** Keep the original lease open while staged work exists or use separate Git worktrees. Inspect both the files and `git diff --cached` before committing from a reused Slot. If a previous task’s entry appears, preserve that task’s state before doing any cleanup. A blanket index reset could destroy a user’s only copy of staged bytes.

## 2. The primary workspace can capture A’s files into B

**Impact.** This path can change a saved Delta. It is separate from `slot create` and `slot remove`.

[primary.py](primary.py) exercises a new destination and a preexisting independent destination. Each begins with one tracked file containing `base` and no scratch file.

| Step | Saved A | Saved B | Directory after the command |
|---|---|---|---|
| Edit A and add a note | Base | Base or absent | Edited A and its note |
| Switch to B | Edited A and its note | Base | Edited A and its note |
| Switch back to A without editing B | Edited A and its note | Edited A and its note | Edited A and its note |

All 12 dirty switch cases exhibited this failure across APFS, ext4 and btrfs. The two builds each used both a new and an existing destination on every filesystem. The oracle independently queries both named views with `vepo read`. The first transition reports two captured operations. [Projection](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/crates/vepo-cli/src/workspace_mgr.rs#L235-L336) builds its path list from the target and the old bound Delta. Paths newly captured during departure are missing. On the return transition, A’s remaining bytes are interpreted as edits to B.

A switch with staged work already refuses, but `--create` can leave the destination ref behind. A separate usability defect causes a pristine primary workspace to show `?? .vepo-slot-meta`. Running `git add -A` then stages the internal marker and blocks the switch. The clean primary workspace exposed the marker on both builds and all three filesystems. In 12 of 12 blocked transitions the destination ref already existed after the refusal. The marker was left visible throughout the tests.

## What the experimental patch proves

The [patch](isolated-experiment.patch) is a local research artifact against `15ebb92`. It was tested in separate builds. It changes no installed binaries. The same patch hash was built in separate optimized Mac and local Linux btrfs copies. Both passed the 18 focused release checks and preserved clean B on dirty switches to new and existing refs. Neither produced a new destination on a refused switch. Both retained the marker issue. The Linux patch was tested on the local VM, not on cloud ext4.

- Before ordinary native lease release or no-capture release, verify that the Git index is present and readable, HEAD equals the pinned base and the staged tree matches that base. On failure leave the lease available. The [release tests](experiment_test.py) check that B has a clean index, Git would commit only B’s edit and the original work remains available. This blocks reuse of the dirty directory. It does not persist an index as part of a Delta.
- For the primary workspace, check staged state before creating the destination. Include paths from the outgoing capture in the projection. Read the named target again after capture. The last step matters when the destination is the same ref being saved.
- The [first attempt](first-pass/isolated-experiment.patch) missed that last step. [The regression](first-pass/same-ref-before.jsonl) showed old bytes after switching to the current ref even though the saved view was correct. The [retest](experiment-same-ref.jsonl) preserves the working files and index.

## Current local install

A separate, untimed retest using a [copy of the installed executable](installed/version.txt) at `e110e96` with a dirty build stamp reproduced all five [staged variants](installed/isolation.jsonl), both [dirty primary workspace variants](installed/primary.jsonl) and the marker issue. The unstaged Slot control passed. The installation advanced again after PR 28. A [second copy](current/version.txt) at `9ce89b2` with a dirty build stamp also reproduced all five [staged variants](current/isolation.jsonl), both [dirty switches](current/primary.jsonl) and the marker issue. The patch passed `git apply --check` at that revision. Only `15ebb92` was compiled with the experimental changes. These retests are kept apart from the pinned comparison.

## Reproduce the experimental checks

Apply the patch only inside a disposable copy of `15ebb92`. Keep a dedicated target directory. The probes below create their own temporary repos under that target's parent. The release test explicitly restores only its synthetic index during cleanup.

```sh
git apply --check "$STUDY/isolated-experiment.patch"
git apply "$STUDY/isolated-experiment.patch"
CARGO_TARGET_DIR="$PWD/out-experiment" cargo build --locked --release --bin vepo
python3 -B "$STUDY/experiment_test.py" "$PWD/out-experiment/release/vepo"
python3 -B "$STUDY/primary.py" "$PWD/out-experiment/release/vepo"
python3 -B "$STUDY/primary_same.py" "$PWD/out-experiment/release/vepo"
```

## Requirements before shipping

1. Keep the release guard through checkpoint and pool handoff. The proof checks at one instant. A concurrent Git writer can still race it. Test daemon exits, abandoned leases, salvage, forced cleanup, background prewarming and pool reuse following a crash.
2. Decide how to recover an already contaminated free Slot. Quarantine it and preserve its index until ownership is known. Reject stale pool entries before leasing or using them as clone sources.
3. Cover unmerged entries, submodules, sparse indexes, missing Git metadata, linked worktrees and intent-to-add semantics. Establish which projections actually require a native index. Benchmark cost on a large clean repository.
4. For workspace switching, include path overlap, file-to-directory replacements, deletions, symlinks, mode changes, target movement, cross-base changes and partial failure during projection. The path-union experiment does not make this operation transactional.
5. Keep the binding marker out of staging without broad ignore rules or modifying unrelated repositories. Test `git add -A` on a brand-new workspace. The scratch patch deliberately leaves this open.
6. Run full upstream tests and a fresh independent review before any production change. These experiments use focused black-box fixtures. They are insufficient release evidence.


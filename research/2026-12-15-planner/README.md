# Native Slot reconciliation and recovery

15 December 2026 UTC · Local Vepo Delta `eng-native-reconcile-2335` · Based on `4bf491454e6184691cce314f38434e2cb0401470` (main after PR 38) · [Prior field preview](../2026-12-15-field/dogfood/README.md)

## What this buys

If another agent updates the version behind a directory, the open Slot has a third state that Git history cannot describe. Its current files may contain unsaved work. A retarget now plans the whole set of incoming paths first, remembers what is about to happen, then changes one leaf at a time. A restart checks both the directory and the saved exchange pairs before continuing. The mutable ref and Git index remain outside the set of files the planner is allowed to write.

This is a correctness change for native leased Slots on a stable Git base. The common case when the ref has not moved never stages a tree. For a changed ref, the lease compares the operation lists for the old and new views, then reads only the candidate leaves plus Git staging information and directory spellings. A large change can still cost substantial I/O and temporary space. There is no measured speedup.

## Decision contract

A is the version actually installed in this directory, W the observed working entry, B the desired version. Entries carry file content and executable state, raw symlink target bytes, or explicit absence. Failed reads are errors. Staging is a separate observation. Aliases, staged ancestors and descendants can matter even when the requested path is absent.

| Observation | Guarded action |
|---|---|
| The incoming operation leaves A unchanged | Preserve local exceptions. Keep unrelated paths out of the write set. |
| Incoming change intersects protected host overlays, skipped outputs or ignored local files | Stop before replacing any leaf. |
| Incoming change overlaps staged data, unreadable state or an unsupported shape | Stop. Preserve the index and directory. |
| Managed path and W equals A | Stage B for a create, edit or deletion. |
| Managed path and W equals B | Already converged. No write. |
| A, W and B all differ | Stop the batch. Checkpoint or resolve the overlap. |

The existing explicit adoption request can take a ref over an observed ordinary edit. It still has to pass protected-path, Git and filesystem checks. Reversibility and path independence apply to clean managed paths. Preserved work, host overlays and generated files are outside those guarantees.

## Recovery sequence

1. Validate the installed base and dependency inputs. Observe incoming paths independently of watcher events. Probe the real volume for case and Unicode aliases, including index-only names. Git inspection supports both private gitfiles and legacy Git directories.
2. Stage incoming bytes in a private sibling of the pool on the same filesystem. Sync the contents, then atomically publish a checksummed intent under `.vepo/leases`. It records both Delta identities, the base, lease, directory identities and expected before and after entries. A marker keeps an empty exchange directory out of the empty-directory sweep.
3. Recheck the destination and Git state. Open parent directories without following symlinks. Use no-clobber rename for a create or delete and exchange for a replacement. Compare the resulting pair on disk and in staging. A retry skips a completed pair, applies a pending pair and refuses a third state. Putting old bytes back into the working file after a crash does not fool the pair check.
4. Validate the completed set before retiring the journal. On restart, reacquire the original Slot lock and check pool ownership, location, identity, Git base, ref and index. Force a rescan after recovery. Never checkpoint a partially applied batch. If recovery refuses, stop writers, keep both locations, and inspect the reported conflict. Restoring the pinned destination and clearing an intervening Git lock allows a retry in the same Slot.
5. Linux status and checkpoint requests use the same outstanding inotify close event. A timeout forces a scan until the outstanding event is accounted for. Registration, watcher failure and overflow also require a scan. macOS still uses FSEvents with the existing timeout and fallback. Incoming writes always re-read affected entries.

## Boundaries and next work

- This protocol addresses process interruption. Other readers can observe intermediate states. There is no transaction spanning filesystem operations, ref updates and arbitrary writers. A process retaining a writable file descriptor across a rename can write to a detached inode. Sudden power loss and hostile concurrent writers have not been certified.
- If the destination moved, automatically deciding which newer version to apply is outside this release. Keep the pinned Slot and journal intact. A separate inspect and recover-to-new-Delta workflow would help when the original destination cannot be restored.
- Moving a live Slot to a different Git base, switching dependency identities and retargeting a virtual filesystem still require reopening. Directory-to-file swaps, submodules and unsupported shapes fail closed. Empty-directory pruning, the primary workspace switch and cold pool reuse remain distinct paths.
- Before generalizing, add fault injection at each journal and exchange boundary, compare real randomized Delta chains with a fresh projection on both platforms, and measure tail latency and scratch space for large retargets. Keep the current primary-workspace recovery policy until it has its own oracle.
- Treat stale Python bytecode between independent runs as a separate correctness investigation. A fresh test process can still execute a previous change's code. This also limits the conclusions we can draw from execution reuse.

## Test records

The [Mac harness](test-remote.sh), [Linux harness](linux.sh), [file manifest](manifest.sha256) and [saved Delta readback](readback.log) accompany the logs here. See the parent [UTC event log](../events.jsonl) for invocation and completion timestamps. Earlier harness versions remain beside the first runs. All heavy work ran on the rented Mac or GCloud.

## Review candidate and results

The saved Delta is `686c9716c3db` with 38 operations in nine files. Read back each file and compared its hash with the [final manifest](manifest.sha256) after the shared watcher change. The [review patch](reconciliation.patch) [applies cleanly](checkpatch.log) to 4bf4914 and to 5c2ef87 after PR 40. The saved Delta stays pinned to 4bf4914. [Both merge orders agreed](merge.log), and the [combined files](latest.sha256) were tested separately on Linux. The candidate remains local and unmerged. No changes were made to the default Vepo installation.

| 15 Dec 2026 UTC | Test and input | Result |
|---|---|---|
| 23:49:48–23:51:17 | [Debian 12 ext4](linux-full.log), final manifest, CLI, project and MCP crates | 422 passed, 0 failed, 2 ignored |
| 23:49:51–23:50:02 | [RentAMac vepo check](gate-shared.log), final manifest | fmt, Clippy and all 7 transition cases passed |
| 23:50:02–23:50:16 | [Focused macOS tests](planner-shared.log), final manifest | 11 planner and native tests plus 7 transition tests passed |
| 23:50:34–23:52:28 | [Fresh macOS home](mac-shared.log), final manifest, CLI, project and MCP crates | 401 passed, 0 failed, 2 ignored |
| 23:51:23–23:52:10 | [Integration on 5c2ef87](integration.log), [commands](integration.sh), Linux ext4 | fmt, 7 watcher, 11 planner and native, 30 lifecycle tests and strict Clippy passed |

Both full runs ignored a virtual filesystem test that requires VepoFS or FUSE and the append worker helper. Test counts overlap with focused checks. The clean-tree property suite uses 256 deterministic triples and interrupted prefixes. The managed leaf matrix covers 343 combinations. A separate reference test compares a small fresh filesystem and local exceptions. These are scoped properties, not randomized execution of an entire repository history.

### Failed and intermediate runs

- [First gate](initial.log) and [focused tests](focused1.log) passed on the port from the field preview. The [first broad run](full1.log) exposed the Python mismatch, a non-default pool root, a missing Node in PATH and an events-off override that changed an expected request. The [second gate](retry1.log) added the moved-ref and Git-lock test. [Shared build output](full2.log) after a pristine control run reused an incompatible library. Isolated build directories, an existing Node runtime and fixture homes resolved these setup issues. The [next broad run](full3.log) passed.
- A Python import returned from-a while running version B in the [pristine 4bf4914 control](control1.log) and in two candidate runs, including the [penultimate build](mac-final.log). The latter also had a pool-name collision from reusing the test home. Running with a fresh home resolved the name collision. The [no-bytecode probe](python-no-cache.log) passed, as did the final default-environment cases. This is intermittent. The cause remains open. No production workaround was added. Follow up by comparing source and pyc timestamps, sizes, paths, hashes and import results across repeated unleased runs.
- [Initial Linux checks](bootstrap.log) and the [penultimate Mac gate](final-gate.log) covered the [preceding manifest](before-barrier.sha256). The final candidate also shares one barrier between status and checkpoint requests. The broad Linux and Mac runs above cover this change.
- [Mac setup](mac-setup.log) used a temporary pool and the existing Rust toolchain with rustfmt and Clippy installed. [Both Slots and the scratch directory were removed](teardown-mac.log). The local Slot was also released, retaining the Delta.
- [Provisioning](provision.log) created the VM with the [USD 5 project alert](budget.json), 45-minute DELETE deadline and auto-deleting boot disk. The initial filtered response omitted disk fields. A full describe confirmed the settings before Linux validation. [Deletion and inventory checks](teardown.log) verified both resources gone by 23:52:48, about 6 minutes 40 seconds after creation. A budget alert tracks project charges during its window and cannot cap spending or establish actual billed cost.

# Checking Slot ownership and recovery

[The CLI suite](../scripts/slot_correctness.py) compares what a process actually reads with an expected source tree built directly from the fixture and its edits. Each test uses a new disposable Git repository, temporary home, Slot pool and data directory. The suite requires Python 3.9 or newer, Git, and a filesystem with executable bits and symlinks.

## Run on a dedicated remote machine

Use the executable from the revision under test. Record the commit, binary version, OS, filesystem and complete test log when comparing two revisions. The script does not build the CLI or provision resources.

```sh
python3 -B scripts/slot_correctness.py --vepo target/release/vepo
python3 -B scripts/slot_correctness.py --vepo target/debug/vepo --debug-hooks
```

The first command skips the debug-only crash case. The second uses an existing fault injection hook in debug builds. To isolate a failure, append a test selector such as `SlotCorrectness.test_verify_distinct_delta_isolation`. Set `TMPDIR` to a private scratch directory on the filesystem under test. The runner creates its temporary fixtures there.

## What the checks establish

- **Verification** runs the same child command against older, newer and older again while the primary checkout contains a different edit. The command must pass, fail and pass in that order. Check the base commit using Git, the recorded child exit and verdict, and the complete source manifest printed by the child in the saved log.
- **Disposable verification writes** change a tracked file in one verification command. Both saved tasks must still contain the original bytes. The second command succeeds only if it sees the first command's disposable edit, so correct isolation requires exit 41. Check its log in both the identical-tree case and a distinct Delta with a different version marker.
- **One-shot capture** makes an equal-length edit through `vepo run` without a lease. Check the saved bytes immediately and verify the resulting task. Compare with the persistent Slot sync case. The one-shot and disposable verification checks each include a control that moves the modification time forward two seconds and a case restoring the original nanosecond timestamp.
- **Handoff** rotates two tasks through one directory with a second dirty Slot open. Compare both working trees and inspect all three saved versions. A different directory on return fails the reuse check because the intended transition was never exercised.
- **Capture and staging** cover an equal-length edit with restored modification time, staged bytes matching disk, partially staged bytes differing from disk, untracked additions, a deletion, executable mode and a changed link target. After a refused release, compare the independent Git index and disk contents before staging the final edit and retrying. Check the ignored local file in the reported recovery folder and the next owner's clean index.
- **Workspace switching** edits two tasks in a shared primary workspace and checks that each receives its own files.
- **Native recovery** interrupts a two-file sync after exactly one change. Check the intermediate source tree before reopening the original directory. Two subsequent syncs must produce identical correct contents, which must also survive release and verification.

## Limits

The manifest covers all leaves under the fixture's `src/`, including unexpected files. It records raw bytes, executable status and symlink targets, and excludes empty directories. Root-level local files and Git staging are checked separately where relevant. The tests use synthetic inputs with autosave disabled. Fixture directories are removed after each case, including failures.

A dirty sibling exercises ownership isolation with serialized operations. Simultaneous writers, power loss, open file descriptors across renames, interrupted primary workspace switches, dependency environments, build artifacts and additional filesystems need separate coverage. No timing or performance comparison follows from this suite.

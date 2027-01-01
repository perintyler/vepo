# Missed capture and a false verification pass on macOS

16 December 2026 UTC · [Suite](scripts/slot_correctness.py) · [Instructions](docs/SLOT_CORRECTNESS.md) · [Environment and binary hashes](environment.log) · [Workday pilot](../2026-12-16-workday/README.md)

**Review the wrong-tree verification and missed write capture fix first.** A short-lived command that writes equal-length content and restores the original modification time can succeed without saving its changes. A verification command doing the same can leave those disposable bytes visible to verification of another task. Both outcomes reproduced on main and in a local test of the exact combined tree of main and [draft #50](https://github.com/perintyler/vepo/pull/50). The draft did not introduce either failure. The two cloud handoff results were unavailable for review.

## Evidence

| Build on RentAMac APFS | Passed | Failed | Skipped | Log |
|---|---:|---:|---:|---|
| Clean main 6b09f9c, release | 9 | 3 | 1 | [Main](slot_correctness.log) |
| Main plus draft 7f0ad9d, release | 9 | 3 | 1 | [Combined](pr50.log) |
| Clean main 6b09f9c, debug with crash hook | 10 | 3 | 0 | [Debug](debug.log) |

Each case uses a fresh repository and pool. All six paired tests were repeated in a different order on [main](repeat-main.log) and [the combined tree](repeat-combined.log). All three controls passed and the same three regressions reproduced on each build. This is a deterministic fixture, with no prevalence estimate. No Linux inference follows. The local Slot check covered formatting only. Remote tests used the existing rental. Scratch files and builds were removed at 03:07:01 UTC. No Google Cloud resources were provisioned.

### What broke

1. **Capture.** The child of a one-shot `vepo run` reads `base`, writes `edit`, restores nanosecond mtime, checks the length and bytes, and exits successfully. The CLI reports zero lifted edits and `vepo read` still returns `base`. Changing mtime by two seconds captures the edit. A leased Slot using explicit sync also captured the timestamp-preserved edit.
2. **Verification, identical starting trees.** Alpha's verification writes the same temporary edit. Both saved tasks still read `base`. Beta's verification command exits zero only if it reads `edit`. It should exit 41. Vepo recorded a pass, and the child manifest in the saved log confirms the stale bytes.
3. **Verification, distinct tasks.** Give Beta its own version marker in a second file. The child saw Beta's marker alongside Alpha's disposable edit. This verifies a mixed tree even with different saved versions. Both verification controls with a changed mtime returned the correct failure and original manifest.

The log represents file contents as hex. `656469740a` is edit followed by a newline. `626173650a` is base followed by a newline. `626574610a` is beta followed by a newline.

The native [capture comparison](https://github.com/perintyler/vepo/blob/6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b/crates/vepo-project/src/mac_skeleton.rs#L3360-L3373) and [unmount fallback](https://github.com/perintyler/vepo/blob/6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b/crates/vepo-project/src/mac_skeleton.rs#L3474-L3485) use size and modification time. Inspect both capture and cleanup, including any path reusing a cached list of changed files. These are code inspection leads. The probes do not trace every internal call.

### What passed and what remains

The suite also checked older and newer Git bases with a dirty primary checkout, release and reuse with staging and ignored-file recovery, partial staging refusal and retry, same-base A → B → A with a dirty peer, workspace switching and interrupted native sync in a debug build. These cases cover the synthetic source tree and selected local files. Extend coverage separately to concurrent writers, dependency environments, additional backends and interruption during workspace switching.

An [exploratory late-write probe](boundary.log) also found that writing through a released path could affect the next task. The [combined tree](boundary-combined.log) behaved similarly. This violates the documented instruction to stop writers first. Keep it separate from the three failures above, which need no concurrent writer. The early probes use [first.py](first.py). The second iteration of the suite used [second.py](second.py). Use the final suite for comparisons.

### Review order

Run the same tests against the wrong-tree handoff first. Require matching independent source manifests, the intended failure on Beta, and a saved edit after a successful capturing run. Preserve the changed-time controls and the successful leased path. Compare the ownership handoff with #50 on actual overlapping responsibilities such as workspace switching, retained overlays, interrupted reuse and Git base changes. Include same-base reuse separately. Repeat on Linux before claiming cross-platform results. These checks make no performance claim.

The clean main commit was `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b`. The combined build used the Git merge tree `2214dc80ca6ee0c7182f06d815829cb2202ba0e1` from main and `7f0ad9d2aed32112f0d2e756b09ad1e5de0fa0c2`. The temporary clone had the tree staged without a merge commit, so the combined binary reports dirty. The staged tree was checked against the merge tree and the working files matched the index. Both builds used locked Cargo dependencies. No changes were published.

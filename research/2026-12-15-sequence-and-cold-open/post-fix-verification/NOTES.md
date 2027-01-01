# Post-fix verification · 15 December 2026, partial

Verification of the five branches merged to main at `0c04464` (retarget fix, tracked `node_modules` fix, Slot-creation timeout fix, lease startup, btrfs snapshot Slot), run on a dedicated 8-vCPU Linux machine with btrfs on local NVMe, against an old binary from `da5f17b` in the same session.

**The verifying subagent stopped on a usage-credit limit before writing its report.** Everything below is the coordinating session's reading of its raw logs in `box2-raw/out/`, with its scripts in `box2-raw/scripts/`. The machine has since been deleted.

| Item | Log | Result |
|---|---|---|
| Warm `vepo slot create`, kernel | `i1.log` | 322 ms (321–323) old → 22 ms (22–22) new, n=7 each. **Fixed.** |
| Cold `vepo slot create`, kernel | `i1.log` | 2,208 ms → 1,910 ms, n=7 |
| Deferred-watcher safety | `s1.log`, `s2.log`, `remove_probe2.log` | Ending a lease right after creating it: 20 of 20 trials passed, nothing reported as changed |
| `git status` in a live Slot vs plain worktree | `i2.log` | old 131 ms, new 120 ms, worktree 119 ms (n=15). **Fixed.** |
| Retarget with pending writes | `i3.log`, `i3b.log` | Correct when the Slot is synced before the fork. Without that, in repeated trials on the new binary, **3 of 23 still left the directory disagreeing with the ref** (`dir_ref_agree=NO`). One variant ended in a "changed concurrently ... slot edits preserved" refusal instead. **Not fully fixed.** |
| Tracked files under `node_modules` | `i4.log` | New binary: fresh, warm and second Slots clean (0 `git status` lines, 0 wrong files; old binary had 11 lines and 6 files behind symlinks). **Variant `pkg-changed`: 14 tracked files wrong or missing on both old and new binaries.** Not fully fixed. |
| Snapshot Slot, timing | `i5.log` | Seed build 12.8 s and 1.9 GB (rebuild with a seed present 3 ms). Cold create to clean `git status`: snapshot 276 ms (260–281), default path 24,283 ms (of which 22.5 s is the first `git status`), tuned sparse `lib/` worktree 113 ms. n=7. Snapshot removal 11 ms; `btrfs subvolume delete` fails without privilege (EPERM), `gc` leaves the Slot directory. |
| Snapshot Slot, correctness | `i5c.log`, `i5f.log` | 39 PASS, including fallback to the native path on ext4 and with no seed, and the seed unchanged and read-only. **Unresolved FAILs:** `git status` and index count differ from expectation (an intent-to-add entry; may be a test expectation), a mode change check expected 765 (Git only records 755/644, so likely a test error), `ls-files -s` differs between a native and a snapshot Slot for the same Delta, and a reused snapshot Slot keeps empty directories (`pfv/new`) from the previous Delta. The follow-up that was separating real defects from test errors did not finish. |
| Slot-creation timeout without reflinks | — | Not reached. |
| Sequence benchmark on new main | — | Not reached. |

## Corrections, about 16:40 UTC

Follow-up work by the fix subagents found that three of the readings above were wrong:

- **Retarget "3 of 23":** those three failures came from the last loop of `run_i3b.sh`, which runs the old `da5f17b` binary. The new binary agreed in all 23 single-retarget trials. The variant that still fails on the new binary (three retargets before a sync, with a tracked edit) ends in an explicit "changed concurrently ... slot edits preserved" refusal, which is correct behaviour. Separately, two real silent-divergence gaps were found and fixed in pull request 8.
- **`node_modules` `pkg-changed`:** `vepo slot create` correctly refuses ("Dependency inputs changed without a supported lockfile") and prints no path; the script then checked 14 files against an empty path. Not a defect.
- **Snapshot correctness:** of five unresolved results, three were script errors. Most importantly, the native-versus-snapshot `ls-files -s` difference came from the script releasing the native Slot before comparing it; while both were live they matched. Two real defects (empty directories kept on Slot reuse, in native Slots too; two disk leaks) are fixed in pull request 6.

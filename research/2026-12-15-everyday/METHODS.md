# Everyday worktree study methods

[Findings](README.md) · [Tables](RESULTS.md) · [Correctness](ISOLATION.md)

## Scope and provenance

Frozen December 15, 2026. The upstream baseline is [15ebb92](https://github.com/perintyler/vepo/commit/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52), the upstream tip at the start of this run. The checkout advanced during measurement. Revision `e110e96` changed the stats filter. Revision `9ce89b2` then changed lease autosave on ref removal and daemon exit behavior. The [isolation study](ISOLATION.md) includes separate live-build retests. Both builds use the same frozen Git base. The preview applies the 27 files in [the manifest](preview.sha256) from immutable Delta `49540027baaaf71e3ea1996dfd621f438646491515510da4ceaa88e6286427f7`. Its file set matches the op paths. Its version says dirty because those edits are applied over the pinned base. The installed debug preview was not timed.

Both builds use locked Cargo release profiles. The Mac baseline was copied from this session’s Slot-specific release target after confirming it reported `15ebb92, clean`. The Mac preview and both Linux builds used dedicated outputs. I checked source and executable hashes. Linux builds ran in a local ARM64 VM. The measurements ran on a separate dedicated GCloud ARM64 Ubuntu 24.04 VM with 4 vCPUs, a 50 GB balanced persistent boot disk, ext4 and a 16 GiB btrfs loopback filesystem backed by that disk. This measures the default native Slot paths on the two mounts. No snapshot seed was configured. Loopback btrfs results have an additional filesystem layer and do not establish performance on native btrfs storage.

The macOS/APFS machine was busy. Only its correctness outcomes are used. The local Linux builder and the Mac did not run timed comparisons simultaneously. The VM in GCloud had its own lock. No customer worktrees, refs or installations were modified. Cloud setup used a project-scoped one-time USD 5 budget alert at 25%, 50% and 100%, and a separate 45-minute automatic VM deletion deadline. A billing alert does not enforce a hard spending cap.

## Workloads

- The kernel fixture on Linux is `c7e6e95444f8ce006354c276220cbcf1948d086a`. The Mac fixture removes case collisions. A real host utility in `lib/crc/gen_crc64table.c` is compiled and run. Its full output must equal an independently built original plus the marker from the edit. This is a focused build check, not a kernel build.
- Vue core on Linux is `c38f697f17840716c2ce6cdaba26ed7853b1c1e3` with prepared pnpm dependencies and Node 22.24.0. The Mac uses the local prepared Vue fixture. The shared HTML escaping spec gets a named extra assertion. Vitest runs the focused spec and must report the extra test and a pass. Fixture IDs and tool versions are in each environment JSON.
- Each method starts from the same disposable host and Git base. Hydration of that host, initial installation, Vepo store initialization and compilation of Vepo itself are outside the task. Each Vepo method gets a separate initially empty Slot pool and separate index and cache paths. OS file cache can be warm. Git has an existing object database. No cold-machine claim follows.
- Plain Git creates a full worktree and branch. Configured Git adds untracked cache, preloadIndex and feature.manyFiles. It also requests built-in fsmonitor on the Mac. The Linux Git build lacks that daemon. No external Watchman or custom hook was installed. The sparse comparator uses `lib/` only and the same Git settings. Worktrunk creates a branch and worktree, looks it up on return and removes it in the foreground. Its second assignment uses direct Git in the retained directory.
- The main Vue comparison models Git and Worktrunk sharing the prepared host dependency directory through a symlink. Their tests can write to that shared cache. Vepo uses its own default writable lease projection. This difference is intentional for the shared workflow and limits the comparison. The [additional dependency experiment](private_loop.py) gives Git a private copy on first open, either retained or renewed on second assignment. Vepo uses its default lease settings. A probe writes a unique marker at the root of the private pnpm store and checks the host and the second assignment. This check does not prove isolation of every nested dependency or link.

### Why there are three Vue comparisons

The root-only fixture includes the prepared top-level installation needed to run the shared HTML spec. I found that eleven package-local dependency directories were present in the full cached workspace. The [full fixture control](full_loop.py) restores those as well and checks the directory count. The [projection code](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/crates/vepo-project/src/mac_skeleton.rs#L496-L572) checks package-local dependencies before choosing a path. The lease [requests writable dependencies](https://github.com/perintyler/vepo/blob/15ebb92ba56c9d01e5b521f6b39f5fab19a11d52/crates/vepo-cli/src/lease.rs#L666-L674). Relative package symlinks are preserved when copying. Git uses the same host setup under each policy.

1. Root-only installation, Git symlinks, default Vepo. Five rounds per filesystem.
2. Root-only installation, Git private copies retained or refreshed, default Vepo. Three rounds on ext4.
3. Full workspace, Git symlinks and retained private copies, both Vepo builds. Three rounds on ext4.

## One measured loop

1. Open a runnable directory and time its first native Git status. Verify original bytes, base revision and dependency readiness.
2. Stage one edit. Add an unstaged change to that same file and create an untracked file. Check the exact status set, unstaged diff and staged diff. Execute the focused workload.
3. Switch attention to the original host checkout and verify it is clean. Return to the still-active task by retained path in Git, Worktrunk switch, or Slot path lookup. Confirm the index, working bytes, untracked file and path independently. This step measures retaining a dirty task.
4. Explicitly discard only the known synthetic edits after checking their contents. Verify cleanliness. For Vepo, release the clean Slot and create another task from the pool. For Git and Worktrunk, reuse the retained directory via a new Git branch. Time the first clean status on the new task. Check the working file and index against the base.
5. Remove the second task, discard the first disposable branch where applicable and confirm host integrity. Git removes the worktree. Vepo retains its warm pool. Retained storage is a cost. The independent isolation study releases A with its staged work intact.

**Total** sums durations of the specified user commands per run, then takes the median. It excludes harness bookkeeping, oracle reads, test fixture provisioning, branch configuration, fsmonitor shutdown, pool accounting, waits and final destruction of the scratch root. This is a scripted command total. The protocol does not measure editing time, interactive shell navigation, or an entire developer day. Lookup using Git’s retained path has effectively zero cost. There is no automatic merge or publication.

## Timing and validity

The [original loop](initial-loop.py) and [paced loop](loop.py) use the same steps and the upstream [benchmark guard](bench_guard.py). The sole pacing change adds 6 seconds between kernel cases and 2 between Vue cases. There is no delay before the final load check. The machine lock and original noise thresholds apply throughout. The first ext4 kernel batch was flagged noisy, so we kept its data and ran a fresh comparison. Results are excluded if noisy, incomplete or incorrect. Schedules rotate and reverse the order across rounds. This does not perfectly balance position. Noisy pilots remain in the archive.

Timing uses monotonic nanoseconds converted to milliseconds. Range is minimum to maximum. With three kernel or five Vue observations per method, sample tails are too small to estimate a robust p95. The per-case memory sampler sums RSS from matching process trees approximately every 150 ms. It includes harness overhead, may double count shared pages, and can miss short-lived children or detached processes. The pool measurement runs `du -sk` after release and includes private cache paths. It may count shared extents on copy-on-write filesystems. The wait field samples remaining processes mentioning the unique pool for up to three seconds after disk accounting. It cannot establish system-wide quiescence. Background indexing and deferred cleanup may overlap following operations.

## Reproduction

The scripts assume disposable, trusted benchmark inputs. Set `BASE` to a writable scratch directory on the filesystem under test with `out-src/release/vepo` and `out-candidate/release/vepo` underneath. Keep the same-base repositories in `~/.cache/vepo-bench/fixtures/{vue,linux}` with normal local Git object directories. The Vue fixture needs prepared node_modules. Run from this research folder using Python 3.11+ with assertions enabled. Replays create new output paths.

```sh
python3 -B audit.py
python3 -B isolation.py "$BASE/out-src/release/vepo" "$BASE/out-candidate/release/vepo"
python3 -B primary.py "$BASE/out-src/release/vepo" "$BASE/out-candidate/release/vepo"
python3 -B guard_probe.py "$BASE/out-src/release/vepo" "$BASE/out-candidate/release/vepo"
python3 -B loop.py "$BASE" linux "$BASE/kernel-replay" -n 3
python3 -B loop.py "$BASE" vue "$BASE/vue-replay" -n 5
python3 -B private_loop.py "$BASE" vue "$BASE/private-replay" --methods git main fresh -n 3
python3 -B full_loop.py "$BASE" vue "$BASE/full-replay" --methods git main private preview -n 3
```

The audit uses saved results and needs no VM. Scripts that execute binaries, Git or tests use fresh temporary repositories under the scratch directory. Never point a script’s scratch path at a live working directory.


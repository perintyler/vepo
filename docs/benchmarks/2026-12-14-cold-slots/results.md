# Which Slot state is worth keeping?

The best result for a sequence of changes is to keep an exclusive native execution directory and its lease alive. The first execution has a different cost structure. A worker must already exist to get the transition times below.

## Whole lifecycle

Three rotating rounds on each platform verified identical output for all 54 samples. The totals include opening or transitioning, a first read, Git index access, two recursive searches, compilation and execution, traversal, verification, memory probes and ordinary teardown. Each cell is a median in milliseconds. The [Mac breakdown](apfs/lifecycle.md) and [Linux breakdown](btrfs/lifecycle.md) include every phase, disk deltas and memory. Raw files are available for [APFS](apfs/life-full.json) and [btrfs](btrfs/life-full.json).

| Starting state | Method | Mac open | Mac total | Linux open | Linux total |
|---|---|---:|---:|---:|---:|
| Already open | Plain checkout | 0 | 1,271 | 0 | 278 |
| No new directory yet | Sparse Git worktree | 1,239 | **2,274** | 358 | **596** |
| Empty pool | Native | 6,797 | 8,656 | 6,910 | 7,656 |
| Empty pool | Lazy | 2,392 | 7,596 | 348 | 1,589 |
| Empty pool | Lazy with graph hints | 3,453 | 7,804 | 258 | 1,939 |
| Cached exact tree | Snapshot | 3,469 | 5,579 | 6,790 | 10,618 |
| Cached parent | Snapshot + roll | 3,236 | 5,062 | 3,152 | 4,647 |
| Released warm pool | Native | 2,061 | 3,183 | 889 | 1,914 |
| Existing exclusive worker | Live native transition | 44 | **1,256** | 20 | **469** |

**No cold lifecycle win.** The new sparse worktree completed faster than any cold Slot on both platforms. Even the faster of the two Linux virtual opens lost through teardown. Linux lazy first Git access took 253 ms against 11 ms sparse. Recursive search took 191 ms against 10 ms and still cost 118 ms on repeat. On macOS, first search and teardown alone took lazy 1,274 and 2,144 ms. Sparse needed 123 and 242 ms. Graph read-ahead added only 4.4 ms on Mac and 0.9 ms on Linux, but it did not improve median total time. The generator has only system includes. This probe covers the declared entry and build metadata. It does not establish performance for a large JS import graph.

**The live result assumes the worker is available.** An existing private worker transitions from a modified generator to the requested revision, then restores the previous revision on release. Its initial allocation took 9.71 s on Mac and 6.08 s in the VM, with final shutdown of 46 and 18 ms. It is competitive with the plain checkout on the Mac. On Linux it still takes longer than running in place. The worker requires exclusive ownership throughout. The separate five-pair experiment below tests inheriting edits between Deltas.

**Preparation matters.** Building an exact image and completing the first lifecycle cost 95.57 s on Mac and 31.52 s on Linux, including seed builds of 85.31 and 26.36 s (2,111 and 2,063 MB). The parent-only cache cost 100.67 and 15.41 s to build (1,330 and 1,608 MB). These are new measurements under different load from the earlier execution study. Normal removal retains native skeletons. Forcing a fresh pool by deleting the released cold skeleton took an additional median 20.64 s on Mac and 4.13 s on Linux. The cost of detaching and deleting snapshot forks is in the timed teardown.

**Memory and disk.** Lease RSS at the end of the workload was 81 MB on Mac and 24 MB on Linux for lazy. For the resident worker it was 9.6 MB and 972 MB. These point samples can miss transient or nonresident memory. The VM reported identical child-command peaks across methods, so only the lease readings are useful there. The shared-volume disk deltas include activity outside each trial. Negative and zero readings are unresolved. The five-sample opening suite below is a separate run. Its times should not be combined with these phases.

Each check used the same child commit and required the same 138 search hits, CRC output and 921-file digest. Search used sorted ripgrep output over `lib/`, including a repeat query. Every complete projection also served the unpredicted header outside the cone. The harness keeps the resident worker allocated while other methods run, which can cause background index and memory contention. With three samples on a busy host, small differences are inconclusive. [Reproduction instructions](../../LAZY_SLOTS.md#lifecycle-comparison) and single-run checks on [Mac](apfs/life-1000.json) and [Linux](btrfs/life-1000.json) are included.

### Why keep the index optional on a worker?

Index preparation accounted for a large part of the resident cost in a separate, targeted [prewarm experiment](../../LAZY_SLOTS.md#isolating-search-prewarming). Each row starts with an empty pool and fresh search cache. We sampled lease RSS at startup and once per second for 15 seconds, ran three verified live transitions, then searched for the generator banner with `vepo grep`. This search covers the whole repository. It is separate from the two timed ripgrep searches in the lifecycle study.

| Host and mode | Highest sampled RSS, MB | Idle RSS at 15 s, MB | Trigram file before search, MB | First grep, ms |
|---|---:|---:|---:|---:|
| [Mac, default](apfs/resident-1.json) | 1,943 | 730 | 170 | 190 |
| [Mac, opt-out](apfs/resident-0.json) | 33 | 16 | 0 | 1,679 |
| [Linux, default](btrfs/resident-1.json) | 2,641 | 974 | 170 | 195 |
| [Linux, opt-out](btrfs/resident-0.json) | 33 | 33 | 0 | 6,529 |

Each memory trajectory and first search is a single observation. RSS includes mapped pages and can fall after inactivity. A low reading at the end of a long trial can hide a large allocation earlier. The Mac opt-out trial verified the result but failed to remove scratch because the cold search spawned a detached index writer. The harness now waits for the final file. In fresh opt-out reruns, first grep returned in [1.76 s on Mac](apfs/resident-deferred.json) and [6.84 s on Linux](btrfs/resident-deferred.json). The index took **another 6.70 and 13.44 s** respectively to finish. Keep prewarming for search-heavy sessions. `VEPO_SLOT_PREWARM=0` is an experiment for execution-only workers.

### Turnaround for research

On the already prepared 97,376-file VM fixture a [single graph-hinted lifecycle](btrfs/speed-graph.json) took 4.41 s wall time including harness setup and verification. Extending that run to two samples with `--resume` took another 1.93 s. Both trials started with new empty pools. These are exploratory turnaround observations, separate from candidate timings. Use `--methods` to skip unrelated setup and `--slot-focus` in the workflow suite to omit full-worktree competitors.

## Related Deltas, five pairs per platform

Both paths start with the same parent A materialized. B inherits two edits and changes one source file. We time changing a private worker ref from A to B, projecting B, recompiling the kernel CRC64 generator, running it and checking the generated table and all three changed files. After each sample the worker goes back to A and we verify its source. Order alternates within pairs. Values are medians in milliseconds. The reopen timer starts after releasing the old lease. The final column includes release.

| Host | Method | Ready | Passing test | Including release |
|---|---|---:|---:|---:|
| [Mac](apfs/transition-full.json) | Live native lease | 46 | **468** | 468 |
| Mac | Same warm directory, new lease | 1,363 | 1,691 | 1,729 |
| [Linux VM](btrfs/transition-full.json) | Live native lease | 9.5 | **102** | 102 |
| Linux VM | Same warm directory, new lease | 509 | 610 | 616 |

The live worker finished first in every pair. It retained the directory, lease process, index and inherited edits. The reopened directory also retained the index and inherited edits. The worker saved time before compilation. Test execution itself was slower in the live case on both hosts. Re-registering watchers took a median 325 ms on Linux and 4.4 ms on macOS. That explains a substantial fraction of the Linux gap, and very little of the Mac gap.

The initial native opens took 9.35 s on the Mac and 11.39 s in the VM. The test program wrote its binary outside the checkout. No build outputs were reused. The common Git base and dependency state stayed fixed and no user was editing the worker. This tests a known transition, leaving donor selection, dirty workers, rebases and lockfile changes for separate experiments. See the [worker design and reproduction steps](../../LAZY_SLOTS.md#keeping-a-native-worker-alive).

## Workflow proof

The [focused workflow tables](focused.md) cover Vue openings, both repositories’ start-and-edit cases, disk deltas, setup failures and reproduction. Each reported row has five verified samples. Only the kernel opening runs include the full worktree and Worktrunk competitors.

### Opening a kernel directory

[Five-iteration Mac workflow measurements](apfs/kernel-open.md) include clove, sparse, full worktrees, Worktrunk and native and lazy vepo Slots for one and four directories. Both cold vepo strategies lost to sparse on time. The lazy path reduced disk growth, with part of the saving disappearing at first Git use.

The [five-iteration btrfs workflow run](btrfs/kernel-open.json) used the same 97,376-file kernel commit. Times are medians in seconds, followed by the median whole-volume disk delta in MB.

| Workflow | One, s / MB | Four, s / MB |
|---|---:|---:|
| Git worktree | 15.11 / 1503.7 | 158.41 / 7266.2 |
| Sparse worktree | 2.79 / −14.0 | 5.13 / −116.0 |
| clove, prepared image | 1.67 / 0.0 | 7.74 / 0.0 |
| Worktrunk | 17.67 / 1362.5 | 118.40 / 7194.9 |
| Native cold pool | 6.03 / 45.3 | 32.09 / 269.2 |
| Native warm pool | 0.18 / 0.0 | 2.98 / 0.0 |
| Lazy, empty caches | **0.080 / 0.0** | **0.613 / 0.0** |
| Delta only, no directory | 0.003 / 0.0 | 0.016 / 0.0 |

All rows have five measured samples. Native cold timed out on both warmups. Native warm timed out on its four-directory warmup. Lazy, clove and sparse reported no failures. Lazy first reads took 0.8 and 12.1 ms, then first Git checks took 149 and 814 ms. The sparse Git checks took 9.5 and 58 ms. The zero and negative btrfs disk deltas cannot distinguish small allocations from unrelated filesystem activity. No Linux disk win follows from these counters. Each platform stopped after saving its kernel openings. See the [Mac command](apfs/kernel-open.md#procedure) for the initial invocation.

## Execution study

The [harness](../../LAZY_SLOTS.md#research-loop) uses a private successor of kernel commit `bf5628ff6d9e`, with 97,376 tracked files. It changes a banner in a real generator so that stale output fails verification. Each method has one discarded warmup and three measured iterations in rotating order. Every method must deliver the same source and generated bytes, the same names and contents for 921 files in `lib/`, and the expected Git HEAD and index entry. The plain checkout is already open. The workload measures one small C program and a traversal of the cone, not a kernel build or a scan of the other 96,455 paths.

Times and disk readings were highly variable on this busy shared host. Compare methods within a run. No OS page caches were flushed. Disk values measure the whole volume's change in used bytes at open. Delayed accounting and unrelated writes or deletions can yield zero or negative values. Treat those as unresolved. Do not count RAM-backed writes as free storage.

### Linux on btrfs

[Leaderboard](btrfs/leaderboard.md) and [samples](btrfs/snapshot-results.json). Lazy won opening (356 vs 1,210 ms sparse) and through traversal (917 vs 1,538 ms). The median per-sample total including first Git use was effectively tied at 1,565 vs 1,556 ms. The three sparse opens ranged from 396 to 1,790 ms. The lazy opens ranged from 173 to 720 ms.

Building an exact seed took 53.6 s and 2,031 MB. Building and opening the first snapshot took 71.2 s and 2,146 MB. The separate parent seed took 107 s and 1,813 MB. The idle checkout for the control took 285 s and 1,858 MB to prepare from Git. A cached parent snapshot needed only 2.9 ms to compute its tree diff but 644 ms to fork and 4,254 ms for watchers. A cached exact snapshot also paid for watchers. Their cost varied more than the diff cost, so the faster parent result does not establish that doing extra work speeds up a snapshot.

One early [rejected 1,000-file trial](btrfs/rejected-seed.json) had no shared-object marker. Git had repacked a shallow clone. The harness now creates an isolated index and explicitly records the object alternate and shallow boundary. That case was rerun.

### Mac on APFS

[Leaderboard](apfs/leaderboard.md) and [samples](apfs/snapshot-results.json). Sparse opened in 776 ms and finished the workload in 1,223 ms. Lazy took 2,672 and 3,864 ms. A first Git check brought the median per-sample totals to 1,261 and 4,598 ms respectively. The FSKit device attachment alone took a median 828 ms. The idle parent took 3,016 ms to reopen, an exact snapshot took 3,558 ms, and a parent snapshot with a one-file update took 3,601 ms. That update needed only 7.5 ms for the tree diff. The relative order of the snapshot paths is inconclusive. All three native reuse methods lost to sparse.

Building an exact seed took 178 s and 2,261 MB. Opening the first fork including preparation took 185 s and 2,299 MB. A separate parent image took 105 s and 1,659 MB to prepare. Image storage depends on the Git object store being retained, and the images need eviction as bases accumulate. A 1,000-file APFS preparation initially failed to detach a busy image. The harness now retries a busy detach with bounded backoff. All reported comparisons passed after that fix.

### Smaller fixtures

These nested subsets have the same 921-file traversal, so it covers nearly the whole smallest repository. The single opens below are screening samples, in ms, with image preparation excluded. The 1,000-file comparisons use three rounds. The high load and variable startup times preclude a scaling law from these samples.

| Host | Files | Lazy open | Parent snapshot + roll | Three-way comparison |
|---|---:|---:|---:|---|
| Mac | 1,000 | [1,932](apfs/lazy-1000.json) | [1,656](apfs/snapshot-1000.json) | [Native won opening and execution](apfs/compare-small.json) |
| Mac | 10,000 | [1,244](apfs/lazy-10000.json) | [6,380](apfs/snapshot-10000.json) | — |
| VM | 1,000 | [205](btrfs/lazy-1000.json) | [2,464](btrfs/snapshot-1000.json) | [Lazy won opening, sparse won through traversal](btrfs/compare-small.json) |
| VM | 10,000 | [140](btrfs/lazy-10000.json) | [2,970](btrfs/snapshot-10000.json) | — |

### Decision

Keep lazy projection opt-in for testing truly cold opens on large source-only repositories. Keep native projection for dependency-bearing and small projects. Investigate exclusive live workers for repeated execution. Use native snapshots as a concurrency experiment only where image preparation can be amortized and a separate execution environment is necessary. The timings rule out a win from optimizing the tree diff alone on these runs. They do not establish a general lower bound for macOS, other mount mechanisms or a resident filesystem service.

# Cold Slots on large trees

## Design choices

These estimates are for one directory, before running the trial. They assume an existing Git checkout and installed dependencies. Four sequential opens pay four mount costs.

| Rank | Approach | Kernel estimate | Vue estimate | Main risk |
|---|---|---|---|---|
| 1 | Serve the pinned Git tree and Delta directly through FSKit or FUSE | Tens of ms on Linux, 0.3–1.5 s on macOS depending on disk attachment | Use native dependency projection, about 0.24 s cold on the reference Mac | Mount availability, time to first read, memory and full-tree walks |
| 2 | Snapshot an image per root tree OID, then apply a tree diff from a nearby cached root | At least the native build on a miss (roughly 2–4 s), then order 10 ms on btrfs or 1 s on APFS plus lease setup | Keep native projection unless the image already exists | Image storage, invalidation, mount privileges, watcher cost |
| 3 | Reuse the nearest idle skeleton by Git tree distance and Delta footprint | About 0.35 s plus the diff on a hit, the existing 2–4 s on an empty pool | Roughly 0.13 s warm and 0.24 s cold | No available donor for independent simultaneous leases |

The first option removes the initial inode walk. Tree equality alone cannot do that for an empty native directory. A recursive directory clone still creates a namespace for the descendants. Hard links expose writes across checkouts. Import edges can guide read-ahead, but they cannot establish which paths arbitrary build tools, generated includes or editors will read. The prototype treats the Delta as the eager set and lets actual lookups supply the rest.

## Trying it

Use `VEPO_LAZY_SLOT=1 vepo slot create NAME` on a source-only repository. Linux needs FUSE and a working unprivileged mount helper. macOS needs the enabled [VepoFS extension](../macos/VepoFS/README.md). A mount error fails the request. The flag is off by default. It does not change ordinary `vepo run`.

The normal pool lock assigns a Slot number. Each lease gets its own mount and writable memory layer. The daemon resolves the base commit once, decodes directories on demand, and shares decoded entries by tree OID within that lease. A first read fetches the Git blob. Missing paths return ENOENT. Delta edits, deletes and symlinks take precedence over the immutable base. Host changes after opening cannot supply missing source. Each Slot has a detached private Git directory with the host object store as an alternate. The first read of the `.git` pointer runs `git read-tree HEAD` before returning the pointer. This defers a repository-sized index build to first Git use. Ordinary source reads do not require it.

Projects with root JS dependency inputs, installed root packages, virtual environments, setup commands, synced config, services or cached artifacts stay on the skeleton path, including its dependency key and divergent lockfile install. Use the native path for nested dependency environments, Git filters, submodules and non-UTF-8 names. The prototype does not implement those cases generally.

**Limits.** This is an opt-in experiment. The upper layer lives in RAM, including build outputs. A daemon crash loses writes since the last successful checkpoint and can leave a stale mount. The lease checks the upper paths at checkpoint and autosave, avoiding a recursive watcher and background search prewarm. Changing the base requires reopening. The mount supports ordinary reads, writes, renames and symlinks, with no hard-link support or durable fsync guarantee. Large scans or Git status can cost more than on a materialized tree. Use a disposable Delta for testing.

Run the live mount and lockfile tests with `cargo test -p vepo-cli --test e2e lazy_slot_ -- --include-ignored`. The live test requires the platform mount backend. It exercises a non-HEAD base, changed host files, an executable reached by symlink outside the footprint, Git index creation, edits and deletion across checkpoints.

## Research loop

Check for existing runs on the Mac and in the VM first with `pgrep -f git_workflow_bench` and `orb -m vepo-bench pgrep -f git_workflow_bench`. Run the following commands one at a time. Use fresh output directories. The first preparation of a fixture or a cache is separate from steady-state turnaround.

```sh
cargo build --release -p vepo-cli
python3 scripts/slot_snapshot_bench.py --vepo target/release/vepo \
  --stage explore --candidate lazy --size 1000 --trace \
  --reuse /tmp/slot-inputs --out /tmp/explore-1
python3 scripts/slot_snapshot_bench.py --vepo target/release/vepo \
  --stage compare --candidate lazy --size full --trace \
  --reuse /tmp/slot-inputs --out /tmp/compare-1
VEPO_BENCH_LAZY_SLOT=1 python3 scripts/git_workflow_bench.py \
  --vepo target/release/vepo --repos linux,vue \
  --scenarios open1,open4,start-edit --iterations 5
```

- **Explore** runs only the candidate once. Try `--size 1000`, `10000` and `full`. Every size retains all of `lib/`. The smaller fixtures sample other paths by filename hash, so their file sets are nested and reproducible. These are scaling probes.
- **Compare** rotates candidate, sparse and native cold through three rounds. The optional `--stage study --iterations 3` adds a plain checkout, both snapshot paths and an idle-slot control, with one discarded warmup. These measurements help select a strategy.
- **Proof** uses the ordinary suite for five verified, interleaved samples per competitor. The extra environment variable enables the experimental row and first-use details. Keep the default cold and warm rows. Avoid promoting a candidate when its opening time or a required primitive already exceeds the local sparse baseline. Use `--budget-ms` with that baseline in research runs. A single sample is a screening signal.

The research workload creates a child commit changing the output banner in the kernel's CRC64 generator. It reads the source, compiles with `cc -O2`, runs the program, and hashes file names and contents throughout `lib/`. Output, tree digest, HEAD and index contents must match. The compiler writes outside the tested checkout. A separate first Git measurement follows execution. `results.json` contains the raw samples and `leaderboard.md` summarizes medians. Set `--trace` to time nested operations in the daemon, including mount, watcher setup, tree diff and lazy index initialization. The native index wait measures the remaining wait after overlapping work.

### Native experiment

The harness seeds an isolated private Git checkout per tree OID. On Linux it uses a read-only btrfs subvolume. On macOS it uses a detached case-sensitive APFS sparse image. Each `snapshot` trial forks the exact tree into a fresh writable pool. Each `snapshot+roll` trial forks the parent instead and starts a standard lease at the child. This exercises the production Merkle diff, Git index update and watcher. An `idle+roll` trial reuses one available parent Slot in place. `native` starts with an empty skeleton pool. These native snapshot paths are kernel experiments implemented by the harness. The CLI has no general image management policy.

Each trial gets fresh per-case caches. `--reuse` keeps the private input checkout for the next invocation. `--reuse-images` also retains the golden images and records their original cost on a hit. Those runs require exclusive use of the research directory. Each seed depends on its original Git object database. Remove seeds before removing that checkout. APFS uses one detached file per tree. Delete btrfs seeds with `btrfs subvolume delete`. Linux needs `btrfs-progs` and a btrfs workspace. Use `--sudo-delete` only on a VM where deleting the experiment's subvolumes requires `sudo -n`. Each fork is discarded after the lease exits.

## Keeping a native worker alive

The open-cost comparison misses an opportunity when a sequence of Deltas can use one exclusive execution directory. The current allocator already prefers the same base and compatible intent-to-add entries. A released Slot still has to start a lease and register a watcher. Across Deltas at the same base the lease's existing sync operation can compare per-path operations and restore paths absent from the new Delta. A graph-aware scheduler could retain that lease.

The experiment uses three private refs. A changes the CRC Makefile and Kconfig. B forks A and changes the generator. A disposable worker starts at A. Both methods use the same ref update to select B. One keeps the lease alive and syncs it. The other ends the lease and opens the same warm directory. We measure the ref update through a verified compile and run. We report release separately, then switch back to A and check the source. The test fails if the live lease PID changes, either inherited file or the index is rewritten, Git sees the wrong base or staged source, or the generated bytes differ. The first native open is recorded separately.

```sh
python3 scripts/slot_transition_bench.py --vepo target/release/vepo \
  --reuse /tmp/slot-inputs --out /tmp/transition-1 --iterations 5
```

This worker has no editor, uncheckpointed writes, running services or dependency changes. Its ref is private to the harness. Never force-update a worker someone else is using. The trial measures applying a known edge. It does not time the selection of a worker, reuse compiler outputs, or handle a change of Git base.

For a scheduler, first exclude occupied workers. Drain processes and checkpoint any local changes under exclusive ownership. Reject incompatible dependency, toolchain, service and configuration keys. For the rest, use the Git tree diff and union of Delta paths to find possible changes, then compare final content, executable bits and link targets. Score the actual writes, deletions, index refresh, invalidated build outputs and lease costs. An ancestor is only one candidate. A fork can already contain more of the requested tree. Reuse build artifacts only when their input keys still match. On failed validation discard the worker and use ordinary projection. Never retarget an active user's lease.

## Sparse read-ahead with a complete fallback

With both `VEPO_LAZY_SLOT=1` and `VEPO_SLOT_PREFETCH=1`, the lease follows the current Delta files and an optional repository-relative `VEPO_SLOT_ENTRY` (the build entry point). It consults the existing TypeScript/JavaScript import extractor, quoted C includes and ancestor Makefiles and Kconfig files. The lease eagerly stores selected pinned Git bytes in memory with an 8 MiB budget and at most 256 path probes. The Delta's own projected files remain authoritative. This is a hint for the initial projection. It does not claim to resolve arbitrary module aliases, compiler include paths or generated inputs.

The directory is complete even when the graph is wrong. Paths outside the prediction use normal on-demand resolution from the pinned tree. An edit or whiteout in the upper layer still wins over a cached blob. This approach tests whether anticipating the read set helps enough to justify additional memory. It still pays the per-operation cost of a virtual filesystem. A sparse native directory with no such fallback would expose false missing-file results to arbitrary tools.

## Lifecycle comparison

Run the study after other benchmarks finish. Start with a fresh output directory and the same prerequisites as the snapshot harness. Use `--sudo-delete` only in the btrfs VM if subvolume deletion needs it.

```sh
python3 scripts/slot_lifecycle_bench.py --vepo target/release/vepo \
  --reuse /tmp/slot-inputs --out /tmp/lifecycle --size full --iterations 3
```

The fixture fixes the kernel tree and changes the CRC64 generator banner. Both lazy methods see the same tree. The read-ahead variant gets the generator as its entry point. The sparse worktree contains `lib/` and cone-mode root files. Each complete method also has to serve a header outside that cone. The ancestor trial searches a bounded 128-commit window breadth-first over all parents by tree OID. The exact image is withheld from its donor set.

The lifecycle clock runs from acquiring the directory until normal release. It includes a first read, `git show :path`, two recursive ripgrep searches in `lib/`, compilation, running the generator, a content digest, verification and memory probes. Outputs must agree with the single-checkout reference. The live native worker transitions from a different generator to the requested source and back. Its original allocation and final shutdown are recorded separately. The warm pool uses a released native Slot. The cold native row releases normally and records forced pool deletion separately. Snapshot teardown includes detaching and deleting the fork. The raw file also records the first-ever image lifecycle and the separate costs of retaining both seeds.

Lease memory is sampled RSS at open and before release. Command memory is per-command peak RSS from `wait4`. These measurements are separate and cannot be added to obtain simultaneous peak usage. They exclude filesystem caches, shared system services such as the FSKit extension, and any unobserved daemon peaks. Disk readings are changes in volume usage. See the [results and limitations](benchmarks/2026-12-14-cold-slots/results.md).

### Faster workflow comparisons

Use `--slot-focus` for a fresh comparison of the relevant workflows without setting up full Git worktrees, Worktrunk or jj. This still runs the sparse baseline where the fixture declares a cone, clove when installed, the single-checkout start-and-edit control and the ordinary vepo cases. Use the full suite for claims about omitted competitors. Never splice a previous competitor timing into an interleaved run. Each measured round also writes `progress.json` atomically until the completed scenario appears in `results.json`.

```sh
VEPO_BENCH_LAZY_SLOT=1 python3 scripts/git_workflow_bench.py \
  --vepo target/release/vepo --repos linux,vue \
  --scenarios open1,open4,start-edit --iterations 5 --slot-focus --out focused
```

For development, select just the lifecycle methods under investigation. The harness still computes the independent reference outputs. It skips unrequested donors, native workers and competing tools. A first run creates a private checkout. Reuse that input path for the next iteration and give each new experiment its own output path.

```sh
python3 scripts/slot_lifecycle_bench.py --vepo target/release/vepo \
  --reuse /tmp/slot-inputs --out /tmp/probe --methods graph --size 1000 --iterations 1
python3 scripts/slot_lifecycle_bench.py --vepo target/release/vepo \
  --reuse /tmp/slot-inputs --out /tmp/finalists --methods lazy,graph,sparse --iterations 3
```

To pause cleanly, create an empty file named `pause` in the output directory. After the current round and cleanup, remove the file and repeat the same command with `--resume`. The harness keeps only complete verified rounds. It rejects mismatched source revisions, methods, executable and harness hashes, machine or expected outputs. A resumed study records prior setup and incomplete samples in `history`. Use a fresh uninterrupted run for proof. A hard interruption can leave leases, scratch directories and mounts to clean up.

With `--reuse-images` the harness also keeps prepared images under the private fixture's `lifecycle-images` directory. This requires exclusive use and the original Git object database. The recorded build cost on a cache hit is historical. An explicit hit never supplies a first-ever timing. Without this option the harness removes the images after the run.

## Isolating search prewarming

`VEPO_SLOT_PREWARM=0` disables the native lease's background search-index build and its idle HEAD refresh. It does not disable explicit searches or change the default. For a worker used only to execute code, this can reduce memory pressure. A subsequent unindexed search can be expensive.

Run the following twice sequentially with `PREWARM` set to 1 and 0 respectively. Each invocation gets a fresh index and pool. The first samples are taken once per second during the idle window. After three timed lifecycles the harness checks that the first explicit `vepo grep` finds the generator and reports its time separately. This measures a single startup and first search for each mode.

```sh
VEPO_SLOT_PREWARM="$PREWARM" python3 scripts/slot_lifecycle_bench.py \
  --vepo target/release/vepo --reuse /tmp/slot-inputs --methods live \
  --out "/tmp/worker-$PREWARM" --iterations 3 --observe-live-seconds 15
```

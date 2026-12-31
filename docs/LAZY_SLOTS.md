# Cold Slots on large trees

## Design choices

These estimates are for one directory, before running the trial. They assume an existing Git checkout and installed dependencies. Four sequential opens pay four mount costs.

| Rank | Approach | Kernel estimate | Vue estimate | Main risk |
|---|---|---|---|---|
| 1 | Serve the pinned Git tree and Delta directly through FSKit or FUSE | Tens of ms on Linux, 0.3–1.5 s on macOS depending on disk attachment | Use native dependency projection, about 0.24 s cold on the reference Mac | Mount availability, time to first read, memory and full-tree walks |
| 2 | Snapshot an image per root tree OID, then apply a tree diff from a nearby cached root | At least the native build on a miss (roughly 2–4 s), then order 10 ms on btrfs or 1 s on APFS plus lease setup | Keep native projection unless the image already exists | Image storage, invalidation, mount privileges, watcher cost |
| 3 | Reuse the nearest idle skeleton by Git tree distance and Delta footprint | About 0.35 s plus the diff on a hit, the existing 2–4 s on an empty pool | Roughly 0.13 s warm and 0.24 s cold | No available donor for independent simultaneous leases |

The first option removes the initial inode walk. Tree equality alone cannot do that for an empty native directory. A recursive directory clone still creates a namespace for the descendants. Hard links expose writes across checkouts. Import edges can guide read-ahead, but they cannot establish which paths arbitrary build tools, generated includes or editors will read. The prototype treats the Delta as the eager set and lets actual lookups supply the rest.

The second option has since been built separately for Linux btrfs, also opt-in: with `VEPO_BTRFS_SNAPSHOT=1`, `vepo slot seed` builds a read-only seed subvolume keyed by Git tree OID and cold Slot creation snapshots it (`crates/vepo-project/src/btrfs_snapshot.rs`). The rest of this page covers the first option.

## Trying it

Use `VEPO_LAZY_SLOT=1 vepo slot create NAME` on a source-only repository. Linux needs FUSE and a working unprivileged mount helper. macOS needs the enabled [VepoFS extension](../macos/VepoFS/README.md). A mount error fails the request. The flag is off by default. It does not change ordinary `vepo run`.

The normal pool lock assigns a Slot number. Each lease gets its own mount and writable memory layer. The daemon resolves the base commit once, decodes directories on demand, and shares decoded entries by tree OID within that lease. A first read fetches the Git blob. Missing paths return ENOENT. Delta edits, deletes and symlinks take precedence over the immutable base. Host changes after opening cannot supply missing source. Each Slot has a detached private Git directory with the host object store as an alternate. The first read of the `.git` pointer runs `git read-tree HEAD` before returning the pointer. This defers a repository-sized index build to first Git use. Ordinary source reads do not require it.

Projects with root JS dependency inputs, installed root packages, virtual environments, a root `Cargo.toml`, a `.gitmodules` file, setup commands, synced config, services, environment templates, network isolation or cached artifacts stay on the skeleton path, including its dependency key and divergent lockfile install. So does a Delta that touches a `package.json` or whose base is not a full commit ID. The check is `supports_source_only` in `crates/vepo-project/src/lazy_slot.rs`. Leave the flag off for nested dependency environments, Git filters and non-UTF-8 names. The prototype does not implement those cases generally.

**Limits.** This is an opt-in experiment. The upper layer lives in RAM, including build outputs. A daemon crash loses writes since the last successful checkpoint and can leave a stale mount. The lease checks the upper paths at checkpoint and autosave, avoiding a recursive watcher and background search prewarm. Changing the base requires reopening. The mount supports ordinary reads, writes, renames and symlinks, with no hard-link support or durable fsync guarantee. Large scans or Git status can cost more than on a materialized tree. Use a disposable Delta for testing.

Run the live mount and lockfile tests with `cargo test -p vepo-cli --test e2e lazy_slot_ -- --include-ignored`. The live test requires the platform mount backend. It exercises a non-HEAD base, changed host files, an executable reached by symlink outside the footprint, Git index creation, edits and deletion across checkpoints.

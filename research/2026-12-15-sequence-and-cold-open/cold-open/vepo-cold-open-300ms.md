# Cold runnable directory in under 300 ms · 15 December 2026

**Status.** Brainstormed ideas with a first experiment each. None is a technical design, and nothing here has been built or measured. Four read-only research agents produced the ideas on 15 December 2026; this file is the synthesis. Write a design only for ideas that survive their first check.

## The target

Open a cold runnable directory in under 300 ms on the Linux kernel (97,376 tracked files, about 1.5 GB checked out), on ordinary macOS (APFS) and Linux hardware, without a privileged filesystem extension. No FSKit or macFUSE system extension on macOS, ideally no root on Linux.

"Cold" means no directory exists yet for this line of work. The directory must be complete for arbitrary stock tools, writable, isolated from sibling directories and a working Git worktree.

## What is already measured

From `docs/benchmarks/2026-12-14-cold-slots/results.md` on the research branch at `7a63a7d`.

| Path | Mac | Linux VM |
|---|---:|---:|
| Cold native Slot | 6.8 s | 6.9 s |
| New sparse worktree, `lib/` only (incomplete tree) | 1.2 s | 0.36 s |
| Lazy mount (needs the extension) | 2.4 s | 0.08–0.35 s |
| Reopen a released warm Slot | 0.35–2.0 s | 0.18–0.9 s |
| Live worker transition between related Deltas | 44–46 ms | 10–20 ms |
| Golden image snapshot plus lease | 3.2–3.5 s | 3.2–6.8 s |

On the dedicated cloud machine used on 15 December (8 vCPU, local NVMe, btrfs) a cold native kernel Slot allocated in about 2.2 s in a single smoke sample. Treat that as unconfirmed until the full run is written up.

## Two constraints every idea has to respect

**Creating 97,000 files cannot be done in 300 ms.** The budget is about 3 µs per file. Published and estimated per-file costs are 10–100 times higher:

| Mechanism | Figure | Per file | Source |
|---|---|---:|---|
| Git parallel checkout, 16 cores, NVMe | 65,701 files in 1.93 s | ~29 µs | [Mozilla bug 2074878](https://bugzilla.mozilla.org/show_bug.cgi?id=2074878) |
| APFS directory clone, Apple engineer's test | 250 files in 7–9 ms | ~30 µs | [Apple forum 784446](https://developer.apple.com/forums/thread/784446) |
| APFS clone path in a build tool, M4 Max | 1,978 files in 150 ms | ~76 µs | NativeLink BENCHMARKS.md |
| Estimated floor, APFS, idle M4 | 1.5–2.5 s for the kernel | 15–25 µs | Agent estimate, medium confidence |
| Estimated floor, btrfs per-file reflink | 2–4 s for the kernel | — | Agent estimate, low to medium confidence |

A design that meets the target either creates no files at open, or created them earlier.

**Lease startup is a floor of its own, and on the Mac most of it is untraced.** A new lease on an already-built directory is ready in 1.3–2 s on Mac and 0.5–1.0 s on Linux. Watcher registration accounts for 4.4 ms on Mac and about 325 ms on Linux. Subtracting the traced `projection` and `watcher` phases from the harness open time leaves 1.5–2.1 s on Mac and 160–335 ms on Linux that no trace point covers.

Leading suspect, from code reading only: a depth-6 classifier walk of the host repository at `crates/vepo-cli/src/lease.rs:468`, which runs after the socket is bound and before the accept loop, so the client's first ping waits on it. The walk itself is in `crates/vepo-project/src/split_plane.rs:97`. This attribution has not been measured.

## Shortlist

### 1. Strip incidental work from lease startup (both hosts)

An optimization of existing code. Every other idea bottoms out at reopen cost, so this comes first.

- Build the classifier lazily or cache it per base.
- On Linux, answer the first ping before watcher registration finishes, with `needs_rescan` set so the first checkpoint uses the existing `git status` fallback (`lease.rs:580`, `:1290`).
- Delay search-index prewarm until the first search or an idle period. It peaks at 1.9–2.6 GB RSS and runs for 7–13 s alongside the first commands.
- Cache the Slot's Git index per base tree OID in place of a synchronous `git read-tree` when host HEAD is not the base (`mac_skeleton.rs:1684`).

Estimated result: warm Mac open from about 2.0 s to 0.3–0.45 s, warm Linux from 0.6–1.0 s to 0.1–0.2 s. These are inferences from the untraced remainder.

Design point that needs care: if a lease ends while `needs_rescan` is still set, `unmount` gets no path list and would treat every file as changed (`lease.rs:1245-1251`, `mac_skeleton.rs:2664-2671`).

**First check.** Add trace points around `lease.rs:468`, around `lease.rs:822` and inside `mount()` after the skeleton. Run one warm kernel open per host.

### 2. Pre-built spares claimed by rename (both hosts, the strongest Mac option)

Proposed independently by three of the four agents. A background job keeps a small number of complete directories at the likely base, not bound to any line of work. A cold request claims one, applies a small tree diff and the Delta, and a refill starts afterwards. A variant keeps a lease already running on the spare, so the claim is the existing live transition (10–46 ms measured).

Existing pieces: the Slot pool, `roll_forward_slot` (`mac_skeleton.rs:911`, tree diff measured at 1–22 ms), and `prewarm_slots`, which today runs only from the verify queue and only on macOS.

Open questions a design would have to answer:

- How many spares, for which base, when to build and when to evict.
- What a burst larger than the pool falls back to. Each refill is a multi-second build.
- The Git index. A cloned directory has new inodes, so a copied index may force a rehash of all 97,000 files. `core.checkStat=minimal` with `core.trustctime=false` compares only size and whole-second mtime; whether a clone preserves those is unverified.
- Disk per spare: about 40–70 MB recorded on APFS and btrfs with copy-on-write, the full 1.5 GB on ext4.
- Donor selection is first-fit today (`acquire_slot` pass 2, `mac_skeleton.rs:888`). On macOS a diff over 250 files abandons the roll for a full rebuild (`:927`), a rule that assumes a 160–200 ms clone and is wrong at this size.

This meets the target only if an unassigned, pre-built directory does not count as an existing directory for the line of work.

**First check.** Time one directory clone of the kernel checkout (the refill cost). Then time rename, plus a copied index, plus `git status` with the two config settings above.

### 3. Unprivileged overlay over an immutable seed checkout (Linux only)

Proposed independently by two agents. Mount kernel overlayfs inside a user and mount namespace held open by the lease. Lower layers are a small correction layer (tree diff from seed to base, plus the Delta) over one immutable materialized tree per repository. The upper layer starts empty and is exactly the set of writes, so no recursive watcher is needed.

No files are created at open. The tree diff measured 2.9–7.5 ms and the mount is a single call. Unmodified files are the real lower files, so reads and searches should run near native speed, unlike the FUSE prototype. The per-command version of this mount already exists in `crates/vepo-project/src/linux_overlay.rs` (`unshare -r -m`).

Open questions:

- The directory exists only inside the namespace. Editors and shells outside need `nsenter` or a path through `/proc/<pid>/root/`, which tools may refuse.
- Ubuntu 23.10 and later block unprivileged user namespaces through AppArmor by default.
- Git index stat data may not match through the overlay (uid mapping, inode, ctime), forcing a rehash.
- The seed must never change while mounted. A pinned seed costs one full checkout.

**First check.** In the VM, by hand: `unshare -Urm`, mount an overlay over an existing kernel checkout, then time the mount, `git status` against a copied index, a search over `lib/` and the CRC compile. From a second shell, list and compile through `/proc/<pid>/root/`. About 20 lines of shell.

### 4. Loopback NFS overlay (macOS fallback when no spare is ready)

The lease daemon serves a pass-through overlay over a shared checkout on a localhost NFS port, mounted with the stock macOS NFS client. No system extension is involved. EdenFS, Buildbarn's bb-clientd, FUSE-T and rclone's `nfsmount` all use loopback NFS on macOS.

Open questions:

- Whether an ordinary user can mount without `sudo`. Some projects say yes; an [Apple Community thread](https://discussions.apple.com/thread/255843584) reports it failing. Meta uses a root helper.
- macOS may gate access behind the Network Volumes privacy permission.
- Per-operation cost on a 97,000-file search or `git status` is unmeasured. This is the same class of design that already lost the whole-lifecycle comparison.
- A crashed daemon leaves a hung mount.

**First check.** Run an existing user-space NFS demo server unmodified, mount as a normal user and time it. Stop if it needs `sudo` or takes more than about 150 ms.

## Further ideas, lower priority

- **Partial real tree with a fault shim.** Only the root and the Delta's directories exist at open. An injected library (`LD_PRELOAD`, `DYLD_INSERT_LIBRARIES`) fills a directory when a lookup fails, and a background filler completes the tree. Hits are plain native files. Weak on macOS: system binaries such as `make`, `git` and `sh` strip the injection, and static binaries on Linux ignore it. Would need an exec gate and unreadable stub directories so an unshimmed tool fails loudly.
- **seccomp user notification** as the Linux fault path. Covers static binaries, but every path call pays two context switches, hit or miss.
- **Read-set replay.** Record which paths each command touched in earlier Slots and materialize those first. Only useful on top of a design where hits are native.
- **File Provider dataless files** on macOS. Hydrated files become ordinary APFS files. Needs a signed app extension and lives under `~/Library/CloudStorage`.
- **Bridge then graduate.** Open through a lazy view, build the native directory behind it, swap when no process holds the mount. Untested anywhere; the swap is the hard part.
- **btrfs snapshot with the watcher deferred.** clove reports about 8 ms per snapshot on 185,000 files with one persistent mount per repository. The recorded vepo fork was 54–2,520 ms followed by a multi-second watcher walk.

## Rejected

- **Directory symlinks to a shared immutable tree.** A clean file that includes `../edited/x.h` resolves into the shared tree and reads base content instead of the Delta's edit. Silently wrong content.
- **Recursive `clonefile` as the foreground step.** A comment near `mac_skeleton.rs:3615` cites about 30 s for 200,000 files.
- **Hard-link farms.** Still one entry per file, and writes leak across checkouts.
- **Returning the native path before the files exist.** Arbitrary tools get false missing-file errors.
- **composefs and FUSE passthrough.** Both need privileges today.
- **Bazel's sandboxfs approach.** Abandoned upstream; measured gain over symlink forests was small ([retrospective](https://jmmv.dev/2025/06/whatever-happened-to-sandboxfs.html)).

## Prior art worth knowing

| System | Fast-open mechanism | Published number |
|---|---|---|
| clove | `clonefile` of an APFS disk image on macOS, btrfs snapshot on Linux, copied Git index | Linux snapshot ~8 ms on ~185k files. macOS ~1.0 s, of which mount is 0.70 s; under 0.5 s with a clone pre-mounted ([repo](https://github.com/pierre-borckmans/clove)) |
| EdenFS / Sapling | Lazy filesystem: FUSE on Linux, NFSv3 loopback on macOS | None found; mounting uses a root helper |
| Scalar | Dropped virtualization for cone-mode sparse checkout plus fsmonitor | `git status` 3–4 s on the Windows repository ([GitHub blog](https://github.blog/open-source/git/the-story-of-scalar/)) |
| Google CitC | FUSE overlay storing only changed files | Average workspace under 10 files |
| Rootless overlayfs (Podman) | Kernel overlay mount in a user namespace | Unprivileged since kernel 5.11 |
| Git parallel checkout | `checkout.workers` | 2.5–3.6× on local SSD; floor about 2 s on fast Linux hardware |

## Suggested order

1. Trace lease startup (idea 1). Small, helps cold, warm and lazy opens alike, and decides how much the rest can deliver.
2. Hand-test the Linux overlay (idea 3). About 20 lines of shell.
3. Time the spare refill and index behaviour on macOS (idea 2).
4. Try the non-root NFS mount on macOS (idea 4) only if a first-ever open with nothing prepared has to meet the target.

Decide first whether a pre-built, unassigned spare counts as cold. If it does, ideas 1 and 2 are the plan. If it does not, only ideas 3 and 4 qualify, and the Mac has no confirmed path.

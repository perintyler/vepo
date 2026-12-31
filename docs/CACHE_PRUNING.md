# Cache pruning

vepo keeps machine-wide build caches:

- `~/.cache/vepo/cargo-target/<repo_hash8>/<child>`: per-Slot `CARGO_TARGET_DIR` (`slot-N`, plus any other child of the repo directory).
- `dep-envs/<repo_hash>/<dep_key>`: cached dependency installs, under `~/.cache/vepo/dep-envs` or `$VEPO_DEP_CACHE_DIR` when set.

The pruner derives these locations the same way the code that writes them does. `VEPO_SKELETON_DIR` moves only the Slot pools, not these caches.

Each distinct repo path gets its own hash directory, so throwaway repos and temporary clones leave entries behind. vepo prunes these entries by policy.

## Policy

1. Remove every entry unused for more than `max_age_days` (default 7).
2. If the total is still above `max_size_gb` (default 10), remove least-recently-used entries until it is under the cap. Entries used within the last hour are not removed by the size cap.

Configure in `vepo.toml` (read from the repository vepo runs in) or by environment, which wins:

```toml
[cache]
max_size_gb = 10
max_age_days = 7
```

`VEPO_CACHE_MAX_GB`, `VEPO_CACHE_MAX_AGE_DAYS`. `VEPO_CACHE_AUTO_PRUNE=0` disables the automatic run.

"Used" is the newer of two times: the mtime of a sibling stamp file `<repo dir>/.<entry>.last-used`, and the newest mtime of the entry and its immediate children. vepo touches the stamp whenever it hands the directory to a command, when a dependency cache is read or published, and when a lease releases its Slot. The stamp is a sibling so an empty target dir stays empty.

Sizes are allocated disk blocks (hard links counted once, symlinks not followed). APFS `clonefile`d data shares blocks on disk but is counted at its apparent size, so the measured total can exceed real disk use.

Each Slot's `slot-N` directory is its own copy or clone of the repository's warm target (see the module comment in `crates/vepo-project/src/cargo_target.rs`), so an idle Slot directory without a lease is evicted like any other entry and seeded again on its next use. Leftovers of seeding next to the Slot directories are swept too: `.seed-slot-N-<pid>` staging directories older than an hour (unless a background copy still holds `.slot-N.seed-lock`) and `.slot-N.seed-skip` / `.slot-N.seed-lock` files whose `slot-N` directory no longer exists. A shell left in a Slot whose lease ended keeps a dangling `target` link after its directory is pruned, until the next `vepo run` or `vepo slot create`.

## What is never removed

- Entries of a Slot whose `slot-N.lock` is held by a live lease. The cache is machine-wide, so the owning repo is found by scanning the Slot pools (`~/.vepo/slots.noindex/*` on macOS, `~/.vepo/*`, `~/.cache/vepo/skeletons/*`) for `.vepo-repo-root` markers and hashing the recorded root.
- Entries with a held cargo build lock (`.cargo-lock`, directly or in a profile directory), and the current `CARGO_TARGET_DIR` (an empty value counts as unset).
- Entries of a repo that cannot be resolved from any pool marker (usually a deleted throwaway repo) cannot be proven idle per Slot, so the size cap and `--all-caches` remove them only after they have been unused for a day. The age rule applies to them as usual.
- Linux `vepo run` overlay slots are not covered by lease detection. Their locks live in `/tmp/vepo-linux-slots/<hash>/slot-N.lock` and carry no `.vepo-repo-root` marker, so the pruner cannot map them to a cache entry. A cache entry used by such a run is protected only by the cargo-lock check and by the age and idle rules above.
- Anything that is not a child of a hex-named repo directory inside `cargo-target/` or `dep-envs/`.

## Races with a starting lease

Liveness and last-used time are read during a scan, and sizing every entry takes a while afterwards. So immediately before removing an entry the pruner takes the Slot's `slot-N.lock` exclusively (without waiting) and holds it across the rename, then re-checks the cargo lock and the last-used time. If the lock is taken, a build has started, or the entry was used since the scan, the entry is skipped.

## When it runs

- `vepo gc --all` applies the policy (`--dry-run` lists what would go, `--json` has a `cache` object). `vepo gc --all --all-caches` (or `--all-caches` alone) removes every idle entry.
- After a lease is granted, at most once per 24 hours (stamp `~/.cache/vepo/.last-auto-prune`), `vepo cache-prune --auto` runs as a detached process. It takes `~/.cache/vepo/.prune.lock`, so concurrent starts do not both prune, and a failure there cannot affect the lease.

## Slot pool safety and recovery data

vepo deletes inside a Slot pool (`~/.vepo/slots.noindex/<repo>/` on macOS, `~/.vepo/<repo>/` on Linux) only names it creates: `slot-N`, `slot-N.lock`, legacy `<base12>` directories, `.trash-*`, `.git-slots` and `.vepo-repo-root`. Orphaned pools (source repo gone) are emptied of those names and removed only if nothing else is left. Unknown directories, for example an agent's `agent-recovery/`, are never deleted.

vepo's own recovery data is written next to the repo pools and not inside any of them (`~/.vepo/slots.noindex/` on macOS, `~/.vepo/` on Linux). There are two kinds:

- A Slot checkout refused at unmount is kept with all untracked files in `.recovery-<random>/worktree`. No gc path touches it.
- Local files that a Slot reset would delete (`vepo slot remove`, the reopen after `vepo rebase`, `vepo drop`) are moved to `.recovery-<delta>-<random>/`, with a `VEPO-RECOVERY.txt` note naming the repository and the paths. `vepo gc` removes these for the current repository once they are older than 30 days, or older than 7 days and beyond the newest 20. `--dry-run` lists them.

## macOS Slot behaviour

- **Spotlight exclusion (`.noindex`):** On macOS, default Slot pools live under `~/.vepo/slots.noindex/<repo>/` (unless `VEPO_SKELETON_DIR` is set). Spotlight skips directories ending in `.noindex` without requiring `sudo`, preventing `mdworker_shared`/`mds_stores` from indexing newly projected Slots. If a legacy `~/.vepo/<repo>/` pool has an active lease lock, vepo continues using it until the lease ends rather than moving a live pool. Build-output caches under `~/.cache/vepo` (`cargo-target`, `dep-envs`) are intentionally left in place to preserve existing warm caches.
- **Concurrent large Slots (`kern.maxvnodes`):** On a 16 GB Mac, `kern.maxvnodes` (~249,689 vnodes) holds roughly 2.5 Linux-kernel-sized trees (~97,000 files each). With three or more kernel-sized trees open concurrently (e.g. host checkout plus two or more large Slots), vnode cache thrashing slows every `git status` from ~160–175 ms to ~300–410 ms. Keep at most one or two concurrent kernel-sized Slots open on 16 GB Macs.

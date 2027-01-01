# Review C · Architecture and research bets · 15 December 2026

Lens: which unsolved technical problems matter most for `GOAL.md`, and which research directions to pursue next. Read-only review. Nothing was built, run or benchmarked. Sources: `GOAL.md`, `ARCHITECTURE.md`, `RECAP.md` and the notes it cites, the 14 December proposals, `git log --since=2026-12-14 origin/main` (174 commits, 96 non-merge commits touching `crates/`), and the code on `origin/main` at `15ebb92`. The local checkout is at `59db197`, three commits behind. `index_stat_sync.rs` and the new `mac_skeleton.rs` were read from `origin/main`, so `mac_skeleton.rs` line numbers below are for `origin/main`.

Labels: **code** (read in the source), **inference** (reasoned, not reproduced), **measured** (from a cited note).

---

## 0. Verdict in five lines

1. Almost every correctness defect this week comes from one assumption: that vepo can know what is in a Slot directory W, and in its Git index, without looking, by combining watcher events, a cookie barrier, marker files, `git status` and hand-kept exclude lists. There are at least eight separate code paths that write Slot state, and each makes that assumption its own way.
2. The reconciliation planner is the right fix. It would have prevented about two thirds of this week's defects, but only if its state includes the **Git index** and **all path categories**, and if it **owns every write** to a Slot. A planner that only models file contents would have missed the index-stat class (PR 22, PR 23 and the 397abcf follow-up), which was the most dangerous class this week.
3. The defect lists of the watcher and the index form one chain. The lease's fallback when it distrusts its watcher is `git status` (`lease.rs:2212`). `git status` trusts the index stat cache. vepo now writes that cache itself (`index_stat_sync.rs`), and the btrfs path weakens it (`checkStat = minimal`, `btrfs_snapshot.rs:689`). A wrongly stamped entry is therefore not only a wrong `git status`. It can be a write the checkpoint never lifts, which is silent data loss.
4. Ranked by effect on the goal: Slot fidelity, then Git readiness of cold Slots (fixed in code but not measured), then everyday commands against Git with fsmonitor (the biggest unproven part of the claim, which vepo will likely lose unless it answers fsmonitor itself), then restacking (the likeliest real win, not measured), then the run loop beyond parity.
5. Park content-keyed verdicts until a cheap determinism audit says test outcomes are functions of content. Drop the lazy and overlay cold-open variants other than spares.

---

## 1. Where this week's correctness defects came from

### 1.1 Defect map

"Planner?" says whether the planner as described (states A, B and W, an oracle, property tests, a journal, watcher-trust rules, index preservation and a recovery graph) would have prevented the defect: **Yes**, **Partly** (only if its scope is extended as in §1.3), or **No** (outside its scope).

| # | Defect (fix) | Module | Shared assumption that failed | Planner? |
|---|---|---|---|---|
| 1 | Pending writes left out of a retargeted ref, or overwritten by the target, when a cookie was stale or a write landed between checkpoint and apply (1564d57, PR 8) | `lease.rs` `sync_all` / `do_sync` | Watcher plus cookie means W is known | Yes: watcher-trust rules plus "never write a path whose W ≠ A" |
| 2 | A rebased checkpoint set `cur` to the rebased Delta without writing `latest`'s other changes to disk; the next sync saw `latest == cur` and skipped (86c2ba1) | `lease.rs` `do_checkpoint` | `cur` models disk | Yes: A is recorded only after a write, never inferred |
| 3 | `cur.id` lost across rebased checkpoints (b567d01) | `lease.rs` | Same | Yes |
| 4 | `sync_all` failure fell back to checkpoint plus bare `sync`, which overwrote the paths the guard had just refused, and exited 0; `vepo run` and MCP used bare `sync` (43586ca, 1564d57) | `lease.rs`, `vepo-mcp` | Every caller picks a safe route | Yes: one entry point, no unguarded primitive |
| 5 | Watcher captured `.vepo-slot-intent-added` into the user's Delta; release then deleted it and orphaned the index entry (6cec84e) | `lease.rs` `should_skip_watch_path`, `mac_skeleton.rs` | vepo's own writes are distinguishable from user writes | Partly: needs a "vepo-managed" path category and a write ledger |
| 6 | Marker ops already stored in Deltas kept propagating (1a9ee14, PR 10) | `vepo-core` `Delta::new` | Same | Partly |
| 7 | Marker list kept in four places, one missing two markers; a prefix match dropped user files named `.vepo-slot-*` (PR 11) | `vepo-core/types.rs`, `split_plane.rs`, `lease.rs`, `mount.rs`, `mac_skeleton.rs` | Path categories are defined once | Yes, if categories are defined before the properties (already agreed) |
| 8 | Stale intent-to-add entry force-removed a real tracked index entry once the base began tracking that path (PR 22) | `mac_skeleton.rs` `mount` / `unmount` | Marker file reflects the index | Partly: only if the index is part of the modelled state |
| 9 | Failed `update-index --force-remove` dropped from the marker, so the entry was orphaned (6cec84e) | `mac_skeleton.rs` | Index operations succeed | Partly: needs the journal to cover index operations |
| 10 | PR 23 stamped fresh stat data for every index entry, reporting modified files as clean in about ten cases: host edited during build, staged blob ≠ worktree, case collisions on APFS, artifact overlays, sync files, `.env`, read-tree leftovers, sibling leftovers, failed read-tree (397abcf) | `mac_skeleton.rs`, now `index_stat_sync.rs` | The index can be made to describe W without reading W | Partly: only with an index-level oracle (fresh `git status` with stat caching off) |
| 11 | Linux `apfs_clonefile` preserved source mtime for every caller, so rewritten files could look older than build outputs (3e53356) | `mac_skeleton.rs:38–83` | A helper shared by build and apply has one right behaviour | Partly: the planner's apply step owns metadata policy |
| 12 | Empty directories from the previous Delta left on Slot reuse, native and snapshot (0039925) | `mac_skeleton.rs` `mount` / `unmount` | Paths are files only | Yes, if directories are in the state |
| 13 | Tracked files under `node_modules` replaced by dependency symlinks; roll-forward and refresh likewise (540a0fd, c868b76) | `mac_skeleton.rs` `ensure_slot_warm`, `sync_slot_deps`, `roll_forward_slot` | `node_modules` is always an untracked dependency tree | Yes, with categories (tracked beats dependency) |
| 14 | `core.fileMode=false`: the guard compared the exec bit while `git status` ignored it, so the guard refused forever (PR 15) | `lease.rs:201–260` | The guard and the rescan oracle agree on equality | Yes: one equality predicate shared by guard, oracle and planner |
| 15 | Refusal advice told users to checkpoint paths a checkpoint cannot save (9632ecb, PR 15) | `lease.rs` | Same as 7 | Yes (categories) |
| 16 | Linux rg fast path never came back after deferred registration (918a39e) | `lease.rs` `reconcile_pending_rescan` | Rescan state has one meaning | Yes: watcher-trust states made explicit |
| 17 | With a deferred watcher and an empty pre-snapshot, unmount treated every file as changed (e9e4e75, dba7074) | `lease.rs:2185` | Same | Yes |
| 18 | `vepo open` published a truncated file from a poll mid-save (PR 13) | `main.rs` `Cmd::Open` | A single observation of W is a stable state | Partly: `open` is a ninth capture path outside the lease |
| 19 | Trash and gc deletion crossed mount points and followed symlinks (PR 21, 6cec84e) | `btrfs_snapshot.rs`, `mac_skeleton.rs`, `cache_prune.rs` | A Slot directory contains only Slot files | No (cleanup safety) |
| 20 | Snapshot trash leaked when the reclaiming thread died with the process (0039925) | `btrfs_snapshot.rs` | — | No (crash journal for gc would help) |
| 21 | `flock` probes held through a fork-inherited fd (PR 12); seed source changed mid-clone with no fallback (a4dc2c0) | `cargo_target.rs` | — | No |
| 22 | Stale `VEPO_SLOT_DIR` beat the live cwd Slot; MCP fell back on any connect error (PR 17, PR 14) | `rg_shim.rs`, `slot_guidance.rs`, `vepo-mcp` | Environment identifies the Slot | No |
| 23 | Fixed 30 s read timeout on long sync ops (PR 20) | `lease.rs:334` | — | No |

Counts: of 23, 10 Yes, 8 Partly, 5 No. The "No" items are resource hygiene and process identity. They are real defects but not divergence.

### 1.2 The shared assumption, stated precisely

The code keeps several cheap proxies for W and treats them as W:

- **Watcher journal** (`DirtyJournal`, `lease.rs:109–121`, with six flags that encode trust: `needs_rescan`, `rescan_gen`, `had_incomplete_scan`, `watcher_registering`, `watcher_dead`, `registration_rescan_gen`).
- **Cookie barrier**, 50 ms (`lease.rs:1090–1101`).
- **`git status` as the rescan oracle** (`scan_slot_dirty_paths_git`, `lease.rs:2212`, run with `GIT_OPTIONAL_LOCKS=0`, so it never refreshes the index and repeats any rehash on every call; this explained the 11.8 s `slot remove` in PR 23).
- **Index stat data** that vepo now writes (`index_stat_sync.rs`), driven by a **hand-kept exclude list** of "paths written from something other than the base blob" (`mac_skeleton.rs:2681–2692`: Delta paths, applied paths, sync paths, stale paths, `.env`). Any new writer that forgets to add itself there produces a false "clean".
- **Marker files** (`.vepo-slot-intent-added`, `.vepo-slot-applied` and others) as the record of index edits.
- **`cur` / `cur_ops_by_path`** as the model of disk (`lease.rs:893–1043`).

Each proxy is right most of the time and fails at a boundary: a late event, a racy second, a failed subprocess, a path category nobody listed. The fixes this week each patched one boundary in one path. Because there are many paths (§4.1), the same boundary recurs.

Two chain effects deserve explicit attention:

- **Index trust is also capture trust.** When the watcher is distrusted, checkpoint candidates come from `git status` (`lease.rs:1113–1126`). An entry stamped clean when the file differs means `git status` omits it, the checkpoint never lifts it, and unmount reverts it: the edit is lost with exit 0. Before 397abcf, PR 23 made this possible in about ten situations. 397abcf narrows it, but the trusted-source rule for clones accepts "same size and same mtime" as proof that the Slot file is the clone (`index_stat_sync.rs:186–188`). A write that keeps size and mtime (`cp -p`, `touch -r`, `rsync -t`, `tar x`) between clone and sync would pass. The window is narrow (inference).
- **The btrfs path uses a different and weaker rule.** Snapshot Slots get a persistent `core.checkStat = minimal` (`btrfs_snapshot.rs:682–690`), which compares only size and whole-second mtime. That is the option PR 23 rejected for native Slots because "same-size edits within the same second can be missed by `git status` and by vepo's own fallback". Same-size writes that preserve mtime are missed for the whole life of the Slot, not only in a window (inference from Git's documented `checkStat` semantics; not reproduced).

### 1.3 What else the planner must cover

Beyond what is already planned (A/B/W, oracle, property tests, journal, watcher trust, index preservation, recovery graph):

1. **The index I as a fourth state, with its own oracle.** Properties must hold for (W, I), not W alone. Oracle for I: `git -c core.checkStat=default -c core.trustctime=true -c core.fsmonitor=false -c core.untrackedCache=false status --porcelain=v2 -z --untracked-files=all`, run after `git update-index --really-refresh`, must equal the same command in a fresh worktree of B. This catches every defect in rows 8–10.
2. **A write ledger, not exclude lists.** Every byte the planner writes into W goes through one apply function that records (path, source blob or "non-base", time). Stat stamping, watcher filtering ("this event is ours") and the unsaved-write guard all read the ledger. That removes the hand-kept exclude list (`mac_skeleton.rs:2686–2690`), the marker ignore list and the "intent marker reflects the index" assumption.
3. **Path categories as data**, decided per path before any property is stated: managed tracked, Delta-added, vepo marker, preserved local work, gitignored artifact, sync file (`.env` and similar), dependency tree (`node_modules`, `target/`), tracked under a dependency directory, directory-only entries, symlinks, exec bit under `core.fileMode`, case-colliding pairs on a case-insensitive volume, non-UTF-8 names (`lease.rs:2231` uses `from_utf8_lossy` and would mangle them).
4. **One equality predicate** ("does W at p equal B at p"), shared by the guard, the oracle, the planner and the rescan. Row 14 shows what happens when two predicates disagree.
5. **Every transition, including the ones outside `lease.rs`:** cold build, sibling clone, btrfs snapshot, roll-forward, `mount`, `unmount`, lease `do_sync`, the rebasing checkpoint, `sync_slot_deps`, `vepo open` polling (`main.rs`), MCP leased run, lazy Slots (`git_lower.rs`), and `linux_overlay.rs`. Today lease `do_sync` writes files but never touches the index or the intent-to-add marker (`lease.rs:978–1028`; compare `mac_skeleton.rs:2696–2730`). Inference, not reproduced: after a retarget that adds a file, `git status` in the live Slot shows `??` where a fresh mount shows an intent-to-add entry, and a retarget that removes a Delta-added file leaves its intent-to-add entry until unmount.
6. **Atomic apply with a crash journal.** `do_sync` does `remove_file` then `fs::write`, with most errors ignored (`lease.rs:989–990`, `1009–1018`). A crash between the two leaves a missing file that no journal records. Write to a temporary file and rename, journal the intent first, and treat a failed write as a planner failure, never as `let _`.
7. **A fence against concurrent user processes.** The planner applies B while a build or an editor in the Slot may be writing. State the rule: either quiesce (no `exec` in flight), or apply only to paths with W = A at the moment of the rename, re-checked after the rename.
8. **Watcher trust must exclude vepo's own future fsmonitor.** If vepo answers Git's fsmonitor hook (§3), the rescan oracle `git status` must run with `-c core.fsmonitor=false`, or vepo's rescan will consult vepo's own journal: the oracle would ask the thing it is checking. Today `scan_slot_dirty_paths_git` passes no such flag, so a user's global `core.fsmonitor=true` already puts Git's builtin daemon into the trust chain (`lease.rs:2213–2218`).
9. **Cost model.** Knowing W is not free (agreed). Record which proof each transition used (event, cookie, ledger, stat with trusted source, content hash, full scan) so the property tests can force each branch and the benchmarks can count them.
10. **Metadata policy** in the apply step (mtime preserve or fresh, mode, symlink), so a helper shared by build and apply cannot leak one caller's policy to another (row 11).

---

## 2. Open technical problems, ranked by effect on the goal

The goal is "beat or match the best-tuned baseline on everyday operations, proven head to head, outputs matching". Correctness comes first because a timing counts only when outputs match, and because divergence is the largest source of rework this week.

### P1. Slot fidelity: one reconciliation core

- **Why first.** 23 defects in two days (§1.1); blind reviews found blocking defects in most fix PRs (`RECAP.md` §5); every benchmark row assumes the Slot equals its Delta.
- **Most promising approach.** The planner with the scope in §1.3. Run it in **shadow mode** first: existing paths keep writing, and after each transition the planner computes its plan from (A, B, W, I) and asserts it would be empty. A non-empty plan is a divergence report, not an action.
- **Evidence.** All rows marked Yes or Partly in §1.1. The trace recorder and replay (PR 2, `VEPO_TRACE_LOG`, `scripts/replay_trace.py`) already give a way to replay real sessions.
- **Cheapest experiment.** A differential stress harness, about a day of work. On a small fixture (requests or vue) drive random sequences of create, edit (including mtime-preserving and same-size writes), `vepo edit` from outside, retarget, checkpoint, sync, run, release and reuse, base advance, SIGKILL of the lease and of the CLI. After each step compare the Slot against the oracle (fresh worktree of B plus the index oracle in §1.3 item 1). Report divergences per transition. **Kill or confirm:** if it finds nothing in 10,000 steps on both OSes, the planner can be slower and smaller; if it finds divergences, it sizes the planner and becomes its regression suite.
- **Risk.** Medium. The oracle costs a worktree per check, so it fits small fixtures only. A planner rewrite can regress performance (warm Linux open is 22 ms; stat sync is in the cold path). Shadow mode reduces both.

### P2. A Git-ready cold Slot on both platforms

- **State.** Measured before the fix: 12.0 s first `git status` on the M6 and 22.5 s on the Linux default path (`mac-probes/NOTES.md`, `post-fix-verification/NOTES.md`). PR 23 plus 397abcf now stamp verified stat data. **Nobody has measured the result on the kernel.** The 397abcf message claims only that "a clean cold Slot's first git status still re-hashes nothing" in tests.
- **Risk inside the fix (inference).** When no trusted source vouches for an entry (dirty host, base ≠ HEAD, an older index without the trust marker, racy host entries), `index_stat_sync` hashes the Slot file itself. On the kernel that moves up to about 1.3 GB of SHA-1 (2.3 s of CPU in Git's own rehash on the M6) from the first `git status` into `slot create`, in parallel. The cold-create figure may then rise while the Git-ready figure falls. Both must be reported.
- **Most promising approach.** Spares on APFS (whole-directory `clonefile` refill 550 ms in the background, claim 11 ms, measured) combined with the verified stat sync, where the spare's own index, stamped once by Git, is the trusted source. Reported as two numbers: claim to Git-ready, and refill, kept off the critical path.
- **Cheapest experiment.** On the rented M6, with `origin/main`: cold `slot create` then first `git status`, n = 7, against `git worktree add` then first status. Record the `SyncReport` counts (`from_source`, `from_hash`, `invalidated`) through the trace. Repeat with a dirty host and with base ≠ HEAD. Do the same on the Linux cloud VM on ext4. Half a day. It confirms or kills "the default path is fixed".
- **Risk.** Low for measuring. Medium for spares: pool sizing, bursts larger than the pool, and the "does a spare count as cold" decision, which is still open (`cold-open/vepo-cold-open-300ms.md`).

### P3. Everyday Git commands against Git with fsmonitor

- **Why.** `GOAL.md` lists this as the most valuable unmeasured row. It covers every developer, not only parallel agents. The only data point is a tie *without* fsmonitor on either side: 120 vs 119 ms on Linux, 170 vs 164 ms on the M6. Scalar-tuned Git with fsmonitor will very likely beat a Slot on warm `git status` in a large tree (Chromium: 17.6 s to 0.83 s, per `GOAL.md`). The coming comparison is likely a loss unless vepo acts.
- **Most promising approach.** vepo answers Git's fsmonitor hook (`core.fsmonitor` set to a vepo hook, protocol v2) from the lease journal. The lease already knows every write. It must say "everything changed" whenever any trust flag is set (`watcher_registering`, `needs_rescan`, `watcher_dead`, overflow), and must never answer for the rescan oracle (§1.3 item 8).
- **Evidence.** None measured. Mechanism: Git's fsmonitor interface is designed for this, and Watchman serves it the same way.
- **Cheapest experiment.** A 50-line hook script that asks the lease socket for paths touched since a token, on the M6 kernel fixture. Measure warm `git status` in a Slot with the hook against a worktree with `core.fsmonitor=true` and `core.untrackedCache=true`, in pairs, using the method in `mac-probes`. Add a correctness pass: 1,000 random edits, then compare with `git status` with fsmonitor off. One day. Kill it if the hook round trip costs more than the builtin daemon saves.
- **Risk.** Medium-high for correctness: an fsmonitor answer that is too small is a silent wrong `git status`. Do it after, or together with, the watcher-trust rules of P1.

### P4. Restacking and stack edits (the likeliest real win, not measured)

- **Why.** Builds and tests tie; directories tie or lose to sparse cones. Restacking is the operation where "changes as values, no checkout" should be structurally faster. `git rebase` writes working-tree files for every replayed commit. vepo composes Deltas without a directory.
- **Approach.** The benchmark first, not new algebra: amend change 3 of a 10-change stack, and rebase a 10- and a 50-change stack onto a `main` moved by M commits, with and without one conflict. Compare `git rebase`, `git replay` (no working tree), jj and vepo. Measure time, files written to any working tree, and tree equality with Git's result.
- **Evidence.** Indirect: commutative collection operations gave 0 conflicts where diff3 conflicted (`research/02`, `03`); merge quality is 158 of 186 exact.
- **Cheapest experiment.** A harness on vuejs/core with the 10-change stack only and no conflict, against `git replay` and jj. One day. `git replay` is the honest baseline: if vepo does not beat it, the partial-order idea has no performance case.
- **Risk.** Medium: `git replay` and jj are both directory-free and fast, so the win may be small. Correctness also needs a definition when vepo composes cleanly where Git conflicts (4 known divergent clean merges).

### P5. The run loop beyond parity

- **State.** All build and test rows tie (`RECAP.md` §3.1). `GOAL.md` allows "match", but the claim would rest on start, edit, search and combine.
- **Most promising approach.** None proven. Content-keyed verdicts are the only lever, and a reviewer has already found identical declared inputs giving different outcomes.
- **Cheapest experiment (a determinism audit, not a cache).** On ripgrep and vue, run each test suite five times in five fresh Slots of the same tree, and record per-test outcomes and the file read set (`strace -f -e trace=%file` on Linux). Count (a) tests whose outcome varies with the same tree, and (b) reads outside the repository tree (HOME caches, `/tmp`, the clock, network). If (a) is above about 1% or (b) is common, sharing verdicts needs hermetic execution first and should be parked. Half a day.
- **Risk.** High. A wrong shared verdict is false confidence, which is worse than a slow run.

### P6. A complete tree against a sparse cone

- 276 ms against 113 ms on btrfs; no fast path on ext4; macOS has spares (P2). This is mostly a claim decision (is a pre-built spare "cold"? is a sparse cone a fair baseline for "any tool"?). After that it is engineering (spares, seed placement). Not research.

### P7. Resident and deferred cost

- Prewarm idles at about 1 GB per kernel lease, against 36 MB without, with identical sequence timings. A cold index costs 49.8 s of CPU. The cheapest move is a decision: make prewarm off by default. The research move is re-keying the trigram and symbol indexes by tree id (`vepo-direct/src/lib.rs:876–882`, keyed by the first 16 hex characters of the commit), so that history rewrites and identical trees hit. The incremental path also gives up beyond 256 changed files (`lib.rs:1600`).
- **Cheapest experiment.** Rewrite 85 commits with identical trees on a fixture and count index rebuilds before and after re-keying.

### P8. macOS operations

- The vnode limit (about 2.5 kernel trees on 16 GB) caps useful concurrency on the most common developer machine, and nothing in vepo manages it. Spotlight is fixed by `.noindex` (PR 24). `slot remove` taking 11.8 s is explained by PR 23 (a rehash through `git status` without optional locks) but has not been re-measured. About 50 ms of warm-open time is untraced.

---

## 3. Verdicts on research directions

| Direction (`RECAP.md` §) | Verdict | Reasoning |
|---|---|---|
| Shared reconciliation planner (6.6) | **Pursue now** | Root cause of §1. Widen the scope as in §1.3. Run in shadow mode first. |
| Enforce "Slot equals its Delta's view" in sync (6.6) | **Pursue now**, inside the planner | It is the planner's first property; do not build it separately. |
| Restacking as a partial order (6.1d, 6.5) | **Pursue now** (benchmark first) | The likeliest structural win and unmeasured. Benchmark against `git replay` and jj before changing the algebra. |
| vepo answers Git's fsmonitor hook (6.3) | **Pursue now**, gated on watcher-trust rules | Without it, the everyday-commands row is likely a loss to Scalar-tuned Git. The experiment is a one-day hook script. |
| Spare directories on macOS (6.3) | **Pursue now** | Measured: 550 ms refill, 11 ms claim. Combine with the verified stat sync, not `checkStat=minimal`. Settle the "is a spare cold" decision alongside. |
| Strip lease startup (6.3) | **Done; finish the macOS remainder later** | 22 ms on Linux; 77 ms on the M6 with about 50 ms untraced. Small. |
| btrfs snapshot Slot (6.3) | **Keep opt-in; move to the verified stat sync** | Fast (276 ms), but its `checkStat = minimal` is a different and weaker index rule than the native path (§1.2). Default only after the planner covers it. |
| Persistent `checkStat=minimal` / `trustctime=false` per Slot (6.6) | **Drop** for native Slots | Superseded by the verified stat sync. It weakens capture as well as `git status`. |
| Linux overlay, unprivileged (6.3) | **Park** | AppArmor blocks it on stock Ubuntu 24.04. Git and `make` fail from outside the namespace (`cold-open-probes`). Snapshots and spares already cover Linux. |
| Loopback NFS (6.3) | **Drop as a default; park the lean-server variant** | Needs an on-screen privacy grant and does not work headless. 11.5 s first status with the example server. A lean server is a large project for a fallback. |
| Fault shim, seccomp, read-set replay, File Provider, bridge-then-graduate (6.3) | **Drop** | Each is weak on macOS or costly on every call, and spares meet the target if spares count. |
| Native `lib/` in a lazy tree; lazy FUSE/FSKit Slots (6.3) | **Drop** | Even with four phases set to zero it misses sparse on Linux. The lazy lifecycle lost on both hosts. |
| Private index from host stage-zero entries (6.3) | **Drop as a separate track** | 397abcf's trusted-source sync already does the useful part. |
| Delta store as truth, read-only source Slots (6.1a) | **Pursue now for non-interactive Slots only; park for interactive ones** | Queue, verify and check Slots never need source writes. Mounting them read-only removes the watcher and the divergence class there. Interactive Slots break formatters, codegen and editors. |
| Versions as Merkle trees (6.1b) | **Done at the filesystem level** | Snapshots and clones are the realization. No separate track. |
| Content-keyed search over history (6.2) | **Pursue later; re-key the index by tree id now** | Extends a strength rather than fixing a loss. Re-keying is small and fixes rebuilds after rewrites. Full-history ingestion waits for the near-duplicate design. |
| Seed-tree placement on the commit graph (6.2) | **Pursue later** | Matters once spares and seeds are built and need eviction policy. |
| Symbols and a reference graph as the unit (6.1e) | **Pursue later** | Merge quality is already good. A semantic layer is a long project with no goal row behind it. |
| Shared test verdicts / content-keyed verdicts (6.1c, 6.4) | **Park** until the determinism audit (P5) | A reviewer has found that identical declared inputs can give different outcomes. Wrong reuse is false confidence. |
| Check reuse (6.4) | **Park** | Same as above. |
| Share one build across Deltas with identical inputs (6.4) | **Park** | Same keying problem. Ties already show the build itself is not the gap. |
| ClangTool with a Delta-backed VFS (6.4) | **Drop** | A compiler integration with no goal row and a narrow audience. |
| Live-worker scheduler (6.4) | **Drop** (already dropped) | Ties a retained worktree. |
| Search prewarm default (6.4) | **Decide now: off** | 36 MB against about 1 GB idle, with identical sequence timings. |
| Queue rescue (6.5) | **Pursue later**, gated on the handed-off measurement | It recovered 4 of 6 against 2. It must not change acceptance semantics, and every accepted tree must be verified exactly. Fold in the "graph-guided suspect" idea instead of building both. |
| Counterfactual testing (6.5) | **Pursue later** | Already implemented (PR 1) and cheap to evaluate with ten known regressions. Its value depends on Slot fidelity, and it is not a goal row. |
| Assumption tracking, saved searches (6.2) | **Pursue later** | Implemented in the interface (PR 1). Evaluate with the injected-change trial in `vepo-research-beyond-slots.md` §2 after P1, and with the "no incomplete search proves absence" rule kept. |
| Review what integration changed (6.5) | **Pursue later** | Four divergent clean merges make a ready test set. Low cost, but not on the performance path. |
| History query across forks; portable CI bundle (6.5) | **Park** | No user evidence. The store follows the first parent only (`store.rs` `history`). |
| Type preview, interaction tests, rollout paths, live refactors, review routing (6.5) | **Follow the blind-review verdicts; none now** | Outside the goal's performance table. Live refactors showed silent behaviour change. |
| Benchmark harness (d) attributable disk and correctness counts; (e) CI regression with a large repository (6.7) | **Pursue (e) now; (d) later** | (e) is the only guard against the 22 ms warm open quietly regressing while the planner lands. |

---

## 4. Technical debt that blocks the product

### 4.1 Duplicated sync paths

At least eleven code paths write Slot state, with three different index strategies:

| Path | Location | Index handling |
|---|---|---|
| Cold build | `mac_skeleton.rs` `ensure_slot_warm` (1389–2002) | Host index copy or `read-tree`, then verified stat sync |
| Sibling clone (macOS) | same, around 1407–1513 | Sibling index as a trusted source if the trust marker is present |
| btrfs snapshot | `btrfs_snapshot.rs:613–721` | Seed index renamed in, plus persistent `checkStat = minimal` |
| Roll-forward | `mac_skeleton.rs:1041–1389` | `read-tree` when the diff is large, then stat sync against the previous index |
| `mount` (apply Delta) | `mac_skeleton.rs:2254–2785` | Stat sync with exclude list; intent-to-add marker |
| `unmount` (revert) | `mac_skeleton.rs:3040–3297` | Intent-to-add removal |
| Lease `do_sync` (retarget) | `lease.rs:893–1043` | **None**: no index update, no intent-to-add |
| Rebasing checkpoint | `lease.rs:1292–1437` | None |
| Dependencies | `mac_skeleton.rs` `sync_slot_deps` (442–735) | n/a |
| `vepo open` polling | `main.rs` `Cmd::Open` | Separate capture and publish |
| Lazy Slots and the per-command overlay | `git_lower.rs`, `linux_overlay.rs` | Own `read-tree` |

This is the structural cause of §1. Its consequence is that each fix lands in one path. Examples: the marker list was kept in four places until PR 11; the intent marker handling is in `mount` and `unmount` but not in `do_sync`; the mtime policy leaked through a shared helper (row 11).

### 4.2 Untestable shapes

- `run_lease_daemon` is one function of about 1,500 lines (`lease.rs:638–2139`). The sync and checkpoint logic are closures over shared mutable state (`do_sync` at 893, `do_checkpoint` at 1046, `maybe_autosave` at 1465, op dispatch from 1663). Unit tests have to rebuild journal states by hand (`lease.rs:2976–3094`). Most real coverage is end to end (`tests/lifecycle_chaos.rs`). Extracting the planner is also the chance to make transitions pure functions of (A, B, W, I, journal) that can be tested.
- `mac_skeleton.rs` is 6,087 lines on `origin/main` and is also the **Linux** native Slot path (`apfs_clonefile` on Linux is FICLONE or a copy, lines 38–83). The name hides the fact that Linux users run "mac" code, and reviewers reason about it as macOS-only.
- There is no property-testing or fuzzing dependency in the workspace (no `proptest`, `quickcheck` or `arbitrary` in any `Cargo.toml`). The planned property tests need one.

### 4.3 Platform-specific code with thin or indirect tests

- `StatSource::load_trusted_slot` and the sibling-clone stat path are macOS-only (`index_stat_sync.rs:67`). Linux CI cannot exercise them, and the gate was added only because Linux clippy flagged dead code (15ebb92).
- `linux_watcher.rs` has five tests for 670 lines (create, modify, delete, rename, directory moves, registration, init error). There is no test for `IN_Q_OVERFLOW` (handled at lines 317–323) and none for events arriving during deferred registration at scale.
- Several fix PRs this week were written on macOS and say "Linux-only behaviour: verified by CI" (PRs 11, 13, 15, 17, and the Linux `mod seeding` tests in PR 12). CI is the only Linux check those authors had.
- `index_stat_sync.rs` hard-codes SHA-1 (`gix::hash::Kind::Sha1`, line 50), so SHA-256 repositories are untested and probably unsupported. Its trust rules depend on Git's racy-timestamp and nanosecond build options (`btrfs_snapshot.rs:679–681` mentions `USE_STDEV`), and nothing tests more than one Git version (Apple Git 2.54 on the M6, Git 2.43 on the cloud VM).

### 4.4 CI gaps

- **btrfs suite.** It now runs (PR 18, `ci.yml` "Run live btrfs snapshot suite"), but on a 512 MB loopback image mounted by root with `user_subvol_rm_allowed`. A user's default mount lacks that option, and unprivileged `btrfs subvolume delete` fails with EPERM there (`cold-open-probes/NOTES.md`). CI therefore tests the fast deletion path that users do not get, and does not test the rename-aside-and-reclaim path they do get.
- **AppArmor.** CI disables `kernel.apparmor_restrict_unprivileged_userns` on both Linux jobs. Stock Ubuntu 24.04 keeps it on. Overlay and namespace code paths are tested in a configuration ordinary users do not have.
- **Scale.** No CI job uses a tree larger than a toy repository. Every defect that appears only at kernel scale (rehash, vnode pressure, watcher registration time, the 256-file incremental index limit) is found by hand on rented machines.
- **No performance regression check.** Handoff item (e) has not been started, so the warm-open and stat-sync costs can regress silently.
- **No differential oracle in CI.** P1's harness, in a reduced form (for example 500 steps on a toy repository per OS), should be a CI job.
- **Results outside the repository.** `research/` is in `.gitignore`. Proof data sits on four unmerged branches (`RECAP.md` §4.3). This blocks the `GOAL.md` rule that "README performance claims come only from this suite".

---

## 5. The five most important technical problems, in order

1. **Slot fidelity through one reconciliation core** that models W **and** the Git index, owns every write through a ledger, defines path categories as data, and is checked by an independent oracle in a differential stress harness. Start the harness before the planner.
2. **Measure, then finish, Git readiness of cold Slots.** Measure `origin/main`'s verified stat sync on the kernel (M6 and ext4), including the hashing fallback. Build APFS spares on top of it, and move the btrfs path off `checkStat = minimal`.
3. **Everyday Git commands against Scalar-tuned Git**, with vepo answering Git's fsmonitor hook from the lease journal under explicit trust rules. Otherwise the largest unproven part of the claim is likely a loss.
4. **The restacking benchmark** (amend 3 of 10; rebase a stack onto a moved `main`) against `git replay`, `git rebase` and jj. This is where the design should win and has no evidence yet.
5. **A determinism audit of test runs** (outcome variance and read sets outside the tree) before any investment in shared or content-keyed verdicts, which are the only lever left for moving builds and tests from parity to a win.

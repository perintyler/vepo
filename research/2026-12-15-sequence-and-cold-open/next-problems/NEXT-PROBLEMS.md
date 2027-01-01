# Next problems and next steps · 15 December 2026

Synthesis of three independent reviews in this folder: `review-A-evidence.md` (what is proven), `review-B-product.md` (would a solo developer choose vepo, tested hands-on with vepo `15ebb92`), `review-C-architecture.md` (where the defects come from, research verdicts). Plus the after-the-fact review of the index-stat fix (commits `3e53356`, `397abcf`, `15ebb92`, verdict keep).

## Where vepo stands

- **Real, still-defensible wins:** starting a line of work on a large repository (kernel 8.1 vs 127.5 ms), warm-index search (5.4× on a quiet machine), combining into a named result, parallel agents (1.35× on a quiet machine, not the published 2.5×/7.3×), isolation between lines of work, a complete large tree against a full checkout.
- **Ties:** everything ending in a build or test, Git inside a Slot, lockfile switching.
- **Losses:** cold kernel directories against a sparse worktree and clove; first-query search; small-repository millisecond operations; recording against tuned Git at Chromium scale; on macOS about 12 s before a cold Slot was Git-ready (fix landed, not re-measured on the kernel).
- **Not proven:** no published number meets GOAL.md's proof rules (untuned Git in the main harness, busy laptop, no recorded vepo revision). One README headline is contradicted (kernel "open 4" is 8–20× slower than sparse, not 4.8× faster).
- **Product:** a solo developer would not choose vepo over worktrees or Worktrunk today, and the reason is trust, not speed.

## Problems to solve, ranked

### P0 — Trust: user work must never be lost, mixed or misreported

| # | Problem | Evidence | Smallest fix |
|---|---|---|---|
| 1 | **`vepo switch` mixes lines of work.** The previous line's edits and untracked files stay on disk and are saved into the next Delta; base changes are ignored (HEAD not moved); the workspace is always `crashed_dirty`; `workspace recover --as` reports success without creating a ref | Review B, reproduced in two repositories; `crates/vepo-cli/src/workspace_mgr.rs:306-322` | Hide or disable `switch` now. Then reset every captured and dirty path to the target, re-create the workspace when the base differs, and check the directory equals the Delta after each switch |
| 2 | **Status gives wrong, destructive advice.** "Behind" when the base is ahead (`main.rs:1781`, `base != HEAD`); following the advice (`vepo rebase`) replaces a valid edit with a false conflict; unsaved Slot edits show as `0 ops` | Review B, reproduced | Compare bases by Git ancestry; one truthful overview (base relation, unsaved files, directory, last used, recovery state) |
| 3 | **Local files lost or committed without consent.** Gitignored files such as `.env` deleted when a Slot is removed or reopened, no recovery copy; `land` commits scratch files with no preview; `drop` succeeds while a Slot with unsaved work is open; a commit made inside a Slot loses its message | Review B, reproduced | Recovery copy before deleting ignored files; preview and confirm new files at `land`; `drop` refuses with an open dirty Slot; keep commit messages |
| 4 | **Slot fidelity has no single owner.** 23 defects this week share one assumption (vepo assumes it knows a Slot's directory and Git index without checking). Retarget sync writes files but never updates the index (inference), deletes then rewrites each file and ignores most errors, so a crash leaves a missing file; btrfs Slots still use `core.checkStat=minimal`; eleven write paths, three index strategies | Review C, from code | The reconciliation planner (in another session), with its scope widened: Git index as a fourth state, every write through one recorded function, path categories as data, one equality check, atomic apply with a crash journal, fencing against concurrent writers. **Build the comparison harness first** (random create/edit/retarget/sync/reuse/kill steps checked against a fresh worktree, both OSes) |
| 5 | **The spec promises more than the binary does.** `docs/INTERFACE_SPEC.md` claims "no acknowledged user work can disappear" and documents `-t`, `restack`, `log --all-dangling`, refusing `drop`, none of which exist | Review B | Mark each guarantee implemented or not, each backed by a test |

Smaller trust follow-ups: the index-fix review's items (join the host-index read before copying; re-verify Slots stamped by `59db197` on small roll-forwards; remove the verified marker on downgrade; complete the attribute check; Linux read-only files losing preserved mtime); `docs/CACHE_PRUNING.md` gives the old recovery path; the intermittent Slot startup failure reported by another session has no reproduction anywhere in the research and needs one before it gets effort.

### P1 — Evidence: published claims must match what is proven

| # | Problem | Smallest fix |
|---|---|---|
| 6 | **Wrong and misleading published numbers.** README kernel "open 4" contradicted; summary counts `vepo new` as opening a directory; renderer treats untagged old files as proof; fixtures and vepo revision unrecorded; harnesses and results on unmerged branches and in git-ignored `research/` | No measurement needed: correct the README cell, stop the renderer picking `vepo new` and warm-index rows as "open" and "first query", record the binary revision, pin fixtures, merge the benchmark branches, regenerate summaries |
| 7 | **No proof-grade run exists.** Main harness never tunes Git; every Mac number came from a busy laptop; most rows are stale after 15 December's merges | Port the tuned-Git setup from `bench/everyday-commands` into main's harness; one proof-tier pass of GOAL.md's table (kernel and Vue) on a quiet Linux machine and the rented M6, with jj, Worktrunk, clove and sparse. Put competitors' worktrees under `.noindex` too on macOS |
| 8 | **Cold-Slot Git readiness is fixed in code but unmeasured at scale,** and when no trusted index exists the sync hashes up to ~1.3 GB inside `slot create` | Measure cold create plus first `git status` on the kernel at main, on the M6 and on ext4, with the sync's counters logged |

### P2 — Product: one simple workflow

| # | Problem | Smallest fix |
|---|---|---|
| 9 | **No single human workflow.** Seven ways to get a directory, 47 commands; Git inside a Slot says `On branch main`; six or more concepts to learn (Delta, Slot, lease, base, compose, land) | Four verbs over the Slot path that works (`start`, `go`, `ls`, `finish`); directories and Git branches named after the line of work; the workspace overview |

### P3 — Performance and research

| # | Problem | Lead | Cheapest test |
|---|---|---|---|
| 10 | Everyday Git commands against Scalar-tuned Git (likely a loss today) | vepo answers Git's fsmonitor hook from the lease journal, under the planner's watcher-trust rules | One day on the rented M6 with a hook script, plus 1,000 random edits checked for correctness |
| 11 | Restacking is unmeasured and is the likeliest outright win | Changes that don't overlap commute | Amend change 3 of 10; rebase a stack onto a moved main; against `git replay`, `git rebase`, jj |
| 12 | macOS cold open | Pre-built APFS clone spares (550 ms refill, ~0.45 s to Git-ready by hand) | Build on top of the planner |
| 13 | Builds and tests beyond parity | Queue rescue (measuring in another session); shared verdicts | Half-day determinism audit first: each suite five times in fresh Slots |

Smaller: search prewarm off by default; re-key the search index by tree id; a CI performance check that includes a large repository; break up the 1,500-line lease daemon function and 6,000-line `mac_skeleton.rs` so they can be unit-tested; a property-testing crate.

## Research verdicts (review C)

- **Pursue now:** the reconciliation planner; restacking benchmark; fsmonitor from vepo; macOS spares; read-only source for queue/verify/check Slots; search index keyed by tree; prewarm off by default; large-repository CI performance check.
- **Later:** queue rescue (after its measurement); counterfactual testing; assumption tracking; reviewing what integration changed; content-keyed search over history; seed placement; symbol-level graph.
- **Park:** shared test verdicts and check reuse (until the determinism audit); Linux overlay; a lean NFS server; history queries across forks; portable CI bundle.
- **Drop:** `checkStat=minimal` for native Slots; NFS as a default; fault shim, seccomp, File Provider; lazy FUSE/FSKit Slots; native `lib/` inside a lazy tree; rebuilding the index from staged host entries; ClangTool; the live-worker scheduler.

## Where the reviewers differ

- **What comes first.** Review B: trust, and benchmarks matter only after it. Review A: a proof-grade run first. Review C: the reconciliation core first. Resolution: fix the live `switch` and status defects immediately (they are active data hazards, and no fix pass has covered that code); do the evidence corrections that need no measurement in parallel (cheap); build the planner's comparison harness next; run the proof pass once the harness is tuned, using the rented Mac before it expires.
- **Allocation.** The other session's proposal put correctness at 30%; all three reviews point to more until switch, status and the planner land.

## Next steps

**This week**
1. Fix brief for P0 items 1–3 and 5: disable `switch` until fixed, then fix it; status by ancestry; ignored-file recovery, `land` preview, `drop` refusal, commit messages; spec marked implemented or not.
2. Evidence corrections (item 6): README cell, renderer, record revision, pin fixtures, merge branches.
3. On the rented M6 before it expires: kernel cold-Slot Git readiness at main (item 8), then, once tuned Git is in the harness, the macOS proof pass (item 7).

**Next**
4. The reconciliation planner, comparison harness first, with review C's widened scope (in the planner session).
5. The four-verb workflow and the overview (item 9).
6. fsmonitor experiment and restacking benchmark.

**Then**
7. Determinism audit; queue rescue integration; macOS spares on the planner.

**Decision for the owner:** GOAL.md is about proving performance; the new milestone ("would a developer choose vepo over Worktrunk without the agent features") is about the product. Decide whether GOAL.md changes to say so.

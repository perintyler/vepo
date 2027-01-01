# Review B: product and trust

The question: would an experienced developer, working alone without agents, choose vepo over Git worktrees, Worktrunk or jj for everyday work on one machine? If not, what stops them?

Reviewer B, 15 December 2026. Binary: `vepo 0.1.0 (15ebb92, clean)` on macOS. Sources: `README.md`, `GOAL.md`, `docs/INTERFACE_SPEC.md`, `docs/WORKTRUNK.md`, `docs/CACHE_PRUNING.md`, `docs/COMPARISON.md`, `research/2026-12-15-sequence-and-cold-open/RECAP.md`, PRs 1–25 (`gh pr list --state all`), and the code where a defect needed a root cause.

The trial ran in four throwaway repositories under the session scratchpad (`app`, `r2`, `r3`, `r4`). Every Slot was removed and every lease daemon exited. The one pool directory vepo created, `~/.vepo/slots.noindex/r4`, was removed by hand. `vepo gc --all` was not run because it is machine-wide (see 1.6).

**Short answer: no, not today.** Slots (`vepo slot create` / `run` / `slot remove` / `land`) mostly work. The command built for people, `vepo switch` (the "User Primary Workspace"), silently moves one line of work's edits into another. `vepo status` reports base state wrongly. `vepo workspace recover` misreports what it did. `vepo land` commits every untracked scratch file with no preview. For a solo developer the README's own advice (use `git worktree` or Worktrunk for 1–3 branches) is still correct.

---

## 1. Walkthrough: the everyday solo workflow, as it exists

The task: start two lines of work, edit, switch, run something, keep unfinished changes, finish one, clean up. I tried both routes a person would find: `vepo switch` (spec §3.3, the human path) and Slots (the README path).

### 1.1 Start

```console
$ vepo init                      # adds .vepo/ to .git/info/exclude; git status stays clean. Good.
$ vepo new feat-mul; vepo new fix-sub
Created delta `feat-mul` (6eb84378f115) anchored at fefc346f39db
```

Starting a line of work is instant, and no directory is created. Already the user must learn that a "delta" is their branch, and that it has a base.

### 1.2 Route A: `vepo switch` (User Primary Workspace)

```console
$ vepo switch feat-mul
<repo>/.vepo/workspaces/primary
$ vepo workspace list
user-primary     crashed_dirty      ref=feat-mul   path=...
```

Surprises, in order:

1. **A freshly created workspace is immediately `crashed_dirty`.** `switch_primary_workspace` records `state: Active` with `owner_pid` set to the `vepo switch` process (`crates/vepo-cli/src/workspace_mgr.rs:358-362`). That process exits at once, so `refresh_workspace_states` reclassifies the workspace as crashed. Every switch leaves the workspace "crashed", so the state carries no information.
2. **Every vepo command inside the workspace fails, and the error suggests `vepo init`:** `Error: vepo not initialized at <repo>/.vepo/workspaces/primary (run vepo init)`. Following that advice would create a nested store inside a managed directory. Inside a Slot, by contrast, `vepo status` works.
3. **`.vepo-slot-meta` shows as untracked in `git status`** inside the workspace. Spec §1.1 says it is "always excluded from Delta capture and Git status". The workspace is a linked Git worktree (`.git/worktrees/primary`) on a detached HEAD, and nothing writes the marker into its exclude file.
4. **`vepo status` does not show the workspace or its uncaptured edits.** After editing `src/calc.py` and adding `NOTES.txt`, status still said `feat-mul (0 ops)`. Edits are captured only on the next switch.
5. **`vepo switch` leaks the outgoing line's edits into the next one. This is the critical defect.**

   ```console
   # in feat-mul: add mul() to src/calc.py, create NOTES.txt
   $ vepo switch fix-sub          # exit 0; feat-mul now has 2 ops (correct)
   $ git -C <ws> status --short   # but the directory still holds feat-mul's work:
    M src/calc.py                 #   mul() is still there
   ?? NOTES.txt
   # edit sub() for fix-sub, then
   $ vepo switch feat-mul
   Conflict Radar: WARNING: `feat-mul` <-> `fix-sub` conflict on src/calc.py
   $ vepo diff fix-sub            # fix-sub now contains feat-mul's NOTES.txt AND mul()
   ```

   A minimal reproduction in a second repository (`r2`) shows the same thing whether or not the target Delta has ops. A.txt edited in A stays on disk after `switch B`, and the next switch captures it into B (`vepo diff B` lists `a.txt` with A's content).

   Root cause, `workspace_mgr.rs:314-322`: the paths restored on switch are the target's touched paths plus the ops of `previous_delta_id`. That id is read before the capture at lines 232-297. Paths captured during this same switch are therefore never reset to the target's view, and untracked files are never removed. The spec requires removal: "Untracked non-ignored source files are captured into the outgoing ref and removed on switch" (§3.3).
6. **Switching between Deltas with different bases leaves Git pointing at the old base.** `vepo switch ahead`, where `ahead` is based on another branch, left the workspace's HEAD at main's commit. The code never re-seeds when `dest_delta.base` differs (`workspace_mgr.rs:306-310` seeds only on first creation). Git in that directory therefore diffs against the wrong commit. Files that exist only in the target's base and that the Delta does not touch would be missing (inferred from the code; not observed in this small fixture).
7. **Ordinary Git use blocks switching, and the error gives no next step.** `git add` gave `DIRTY_WORKSPACE: ... staged-only Git index changes present in: a.txt`. `git commit` gave `... 1 uncaptured private commit(s) ahead of base <oid>`. Refusing is correct (spec §9 #1), but neither message names a way out. I had to run `git reset --soft HEAD~1; git reset` by hand.
8. **The workspace cannot be removed.** `vepo workspace stop --all` reports `Stopped 1 workspace(s)` but the state stays `crashed_dirty`. No `workspace remove` exists. `switch` and `workspace` are also missing from `vepo help-all` and `vepo --help` examples, and `vepo doctor` does not mention them.
9. **`vepo workspace recover user-primary --as saved` misreports what it did.** It printed `Recovered workspace user-primary -> ref saved`. In fact:
   - no ref was created and no op was logged;
   - the workspace was marked `idle_clean` while it still held an uncaptured `unique.txt`.

   The edits reached `saved` only because a later `switch` captured them. In the `app` repository, the "recovered" ref `rescued` never came into existence. Spec §9 #1 says `idle_clean` requires zero uncaptured edits, and spec §9 #6 lets gc evict `idle_clean` workspaces. That combination puts the edits at risk.

**Verdict on route A: unsafe. Do not show it to users until (5), (6) and (9) are fixed.**

### 1.3 Route B: Slots (the README path)

```console
$ vepo slot create feat-mul      # ~0.2 s; prints ~/.vepo/slots.noindex/r4/slot-0
$ vepo slot create fix-sub       # slot-1
$ vepo status                    # lists Deltas and Active Slots. Good.
```

Edits in each Slot, then:

- **Status shows `0 ops` while the Slot holds unsaved edits.** Nothing in `status` says "pending". There is a `.vepo-slot-dirty` file in the Slot, but no surface shows it. `vepo slot sync feat-mul` captured the edits: `lifted=2, artifacts_ignored=1`, with `run.log` ignored. After that, `vepo diff` showed a declaration-level op, `[T1] src/calc.py :: decl:mul#body`.
- **Git inside a Slot says `On branch main`.** The Slot has its own `.git` directory, not a linked worktree. The prompt, the editor's Git panel and `git branch` all say `main` while the user is on `fix-sub`. A `git commit` made there was captured into the Delta on sync, which is good. Its message was discarded at land, though: the landed commit said ``checkpoint `fix-sub` `` with a `Vepo-Delta:` trailer.
- **`vepo run fix-sub -- python3 tests/test_calc.py`** printed `ok`, with `mount=12ms exec=85ms`. Good.
- **The Slot name says nothing about the line of work.** Paths are `slot-0` and `slot-1` under a pool named after the repository's basename. Editor window titles and terminal tabs will say `slot-0`.

**Finish one (land):**

```console
$ echo wip >> src/calc.py; vepo land fix-sub     # refused: Git's own "would be overwritten" message. Good.
$ vepo land fix-sub                              # Landed `fix-sub` -> HEAD
$ vepo status
  feat-mul  (2 ops) [behind HEAD — run `vepo rebase feat-mul`]
  fix-sub   (1 ops) [landed — safe to `vepo drop`]
```

**Keep the other line of work open across a moving main:**

```console
$ vepo rebase feat-mul           # exit 0
$ vepo slot sync feat-mul
Error: lease error: base changed, reopen the Slot
```

After a rebase, the open Slot cannot be synced. The editor is pointing at a stale directory, and the user must run `slot remove` and then `slot create`. The Slot held a gitignored `build/local.env`, standing in for a `.env`. It was **deleted without warning** on `slot remove`. The `remove` output said `artifacts_ignored=0`, and no `~/.vepo/.recovery-*` directory was created. In a Git worktree, a rebase never deletes ignored files.

**Drop while a Slot is open:**

```console
$ echo "unsaved work" > <slot>/WIP.md
$ vepo drop feat-mul             # succeeds. Spec §3.3 says it must refuse (DIRTY_WORKSPACE).
$ vepo slot remove feat-mul
Error: lease error: delta or ref not found: feat-mul     # the Slot is now stuck
$ vepo undo --ref feat-mul; vepo slot remove feat-mul    # recovers WIP.md, if you know to do this
```

**Land the second line of work:**

```console
$ vepo land feat-mul -m "Add mul" --delete
 TODO.md     | 1 +        # scratch file, never explicitly added
 WIP.md      | 1 +        # scratch file, never explicitly added
 src/calc.py | 4 ++++
```

Every untracked, non-ignored file in a Slot becomes part of the commit. There is no `git add` step and no preview at land.

**Verdict on route B: usable, but it loses ignored files, misreports pending state and commits scratch files without asking.** It needs `slot sync` and a re-create after every rebase.

### 1.4 Base-relation bug from the proposal: reproduced

```console
$ git checkout -b upstream; <commit c.txt>; git checkout main
$ vepo new ahead --base upstream; vepo edit ahead c.txt --replace c --with C2
$ vepo status
  ahead  (1 ops) [behind HEAD — run `vepo rebase ahead`]      # wrong: its base is AHEAD of HEAD
$ vepo status --json   ->  "behind_head": true
$ vepo land ahead      ->  "run `vepo rebase ahead --onto HEAD` first"
$ vepo rebase ahead    # exit 0, but:
  CONFLICT c.txt :: rebase:* — Upstream commit 1fc5aed88013 modified the same symbol/hunk  (false)
  -> 0 ops, 1 conflict; `vepo read ahead c.txt` -> file not found
$ vepo undo --ref ahead   # restores it. Undo works well.
```

Root cause: `crates/vepo-cli/src/main.rs:1781` computes `"behind_head": d.base.git_oid != head && !landed`. Any inequality counts as "behind". Following the advice turns a valid edit into a false conflict, and the command still exits 0.

### 1.5 What the user must understand to get through the day

- Which of the seven ways to get a directory to use: `switch`, `slot create`, `open`, `mount`, `try`, `serve`, `hydrate`. Each has different capture semantics.
- That edits in a directory are not in the Delta until `slot sync`, `slot remove`, `switch` or a `run` captures them.
- That ignored files are disposable and untracked files are automatically part of the change.
- That Git inside a Slot is private, and its branch name is meaningless.
- That a rebase invalidates open Slots.
- That `vepo undo` and `vepo op log` exist. They are the real safety net, and they work.

### 1.6 Cleanup observations

- `vepo gc --all --dry-run` from a scratch repository lists every repository's pools on the machine, including other sessions' `tmp*` and `repo-*` directories. A solo user with several repositories would not expect a command run in one repository to reach the others.
- `~/.vepo/slots.noindex/` contained about 480 entries from tests and benchmarks.

## 2. Trust problems: every way work can be lost, hidden or misreported

The "Status" column says how each was established: **trial** (seen in this review), **code** (read in source), **PR** (from the PR body), **docs** (stated in project docs).

### 2.1 Open

| # | Problem | Effect | Status |
|---|---|---|---|
| T1 | `vepo switch` leaves the outgoing line's edits and untracked files on disk; the next switch captures them into the wrong Delta (`workspace_mgr.rs:314-322`) | Work silently moved between lines; spurious conflicts | trial, code |
| T2 | `vepo switch` does not move the workspace's Git HEAD or tree when bases differ (`workspace_mgr.rs:306-310`) | Git diffs against the wrong base; base-only files can be missing | trial (HEAD), code (files) |
| T3 | `workspace recover --as X` marks a dirty workspace `idle_clean` without capturing, and reports a ref that does not exist | Misreported recovery; gc may evict "clean" dirty work (spec §9 #6) | trial |
| T4 | Primary workspace is always `crashed_dirty` (owner is the exited `switch` process) | Alarm fatigue: a real crash looks identical | trial, code |
| T5 | `status` / `land` call a Delta "behind HEAD" whenever base ≠ HEAD (`main.rs:1781`); following the advice yields a false conflict with exit 0 | Valid edit replaced by a fake conflict (recoverable by `undo`) | trial, code |
| T6 | `status` shows `0 ops` while a Slot has unsaved writes; the primary workspace is not shown at all | Hidden work | trial |
| T7 | Gitignored files in a Slot (`.env`, local config) are deleted on `slot remove` and on the reopen a rebase forces; no warning, no recovery copy | Data loss of uncommitted local files | trial |
| T8 | `vepo land` commits every untracked non-ignored file captured from a Slot, with no preview and no confirmation | Scratch files and secrets in untracked files reach `main` | trial |
| T9 | `vepo drop` succeeds while a Slot with unsaved writes is open; `slot remove` then fails with `ref not found` | Stuck Slot; work recoverable only through `undo` | trial |
| T10 | Git inside a Slot reports `On branch main`; private commits are folded in, but their messages are dropped at land | Git and vepo disagree about where the user is | trial |
| T11 | After `vepo rebase`, an open Slot refuses `sync` (`base changed, reopen the Slot`) | Editor left on a stale tree; reopen loses ignored files (T7) | trial |
| T12 | btrfs snapshot Slots still set `core.checkStat=minimal`. PR 23 rejected that setting elsewhere because same-size edits in the same second can be missed by `git status` and by vepo's own `git status` fallback scan (`lease.rs` `scan_slot_dirty_paths_git`) | Edits can be hidden from Git and from capture (opt-in Linux path only) | PR 23 table |
| T13 | `vepo` commands inside the primary workspace fail and recommend `vepo init` there | Misleading advice that could create a nested store | trial |
| T14 | `.vepo-slot-meta` appears in `git status` in the primary workspace (spec §1.1 says excluded) | Noise; risk of `git add -A` picking it up | trial |
| T15 | The spec (`docs/INTERFACE_SPEC.md`, "v1.0-rc2", "Five Release Guarantees") promises behaviour the binary lacks: `-t` target grammar, `drop --force` refusal rule, `restack`, `log --all-dangling`, marker excluded from status | Users and reviewers trust guarantees that are not implemented | trial |
| T16 | Un-ignoring a path does not change what a running lease's checkpoint saves until the Slot is reopened | Refusal persists after the advised fix | PR 10 caveat (inferred there) |
| T17 | Intermittent Slot startup failure (proposal) | Unknown | **not found in the research files**. The only related record is the fixed 30 s timeout (`d73a58e`), whose non-reflink path was "Not reached" in `post-fix-verification/NOTES.md`. Needs a reproduction before it is ranked. |
| T18 | Linux: the overlay Slot index used by `vepo run` and pool Slot 0 can share one `CARGO_TARGET_DIR`; overlay Slots are not lease-protected from the cache pruner | Cross-line build output; pruned cache under a run | docs (README, `CACHE_PRUNING.md`) |
| T19 | macOS `kern.maxvnodes`: three or more kernel-sized trees slow every `git status` by about 2× | Performance, not loss | docs (PR 24) |

### 2.2 Fixed this week (merged)

Verification caveats come from each PR body.

| Defect | PR | Caveat |
|---|---|---|
| Retarget silent divergence: late watcher cookie; MCP bare `sync` overwrote unsaved writes; unguarded fallback in `slot sync` | 8 | Linux watcher cookie path not run locally; CI only |
| Slot marker file captured into Deltas | 6, 10, 11 | Marker ops already stored are stripped on load; ids unchanged |
| `force_remove_index_entries` deleting a base-tracked index entry | 22 | Unit tests only |
| `vepo grep` over-matching (`^$`, cross-line) | 5 | 248 comparisons, no misses |
| Partial saves published by `vepo open` (truncate-then-write) | 13 | Settle across two polls; bypassed at editor exit |
| Cold Slot first `git status` full rehash (about 12 s on the kernel) and the same 12 s in `slot remove` | 23 | Kernel wall-clock not re-measured after the fix |
| Spotlight indexing Slots on macOS | 24 | Not verified live with `mdutil` |
| Unsaved-write refusal advice that could not be followed | 10, 15 | — |
| Stale `VEPO_SLOT_DIR` beating the live cwd marker | 17 | — |
| GC deleting across mount points | 21 | — |
| Fixed 30 s Slot-create timeout | `d73a58e` | Non-reflink path not verified |

**Pattern.** Every fix this week was in the Slot/lease path. The `switch` / `workspace` path from PR 1 (5,402 lines) has had no correctness pass, and that is where the worst open defects are (T1–T4, T13, T14). None of the fixes adds the "Slot directory equals its Delta's view" invariant asked for in `IMPLEMENTATION-HANDOFF.md`. T1 and T2 are exactly the divergence that invariant would catch.

## 3. The mental model

### 3.1 Concepts a new solo user meets

| Concept | Where it surfaces | Needed by a solo developer? |
|---|---|---|
| Delta (and its id, and `ref` vs `delta_id`) | every command | Yes, as "line of work". The id could be hidden. |
| Base | `new --base`, `status`, `rebase`, `land` errors | Yes, but as "based on main, 3 commits behind", not an oid |
| Slot | `slot create`, paths `slot-N` | Only as "the directory for this line of work" |
| User Primary Workspace vs Private Session Workspace | `switch`, `workspace` | No. Two directory models is one too many. |
| Lease / lease daemon | error text (`lease error: ...`), `ps` | No; should be invisible |
| Checkpoint / sync / capture / lift / "artifacts_ignored" | `slot sync` output, errors | No; saving should be automatic and visible as state |
| Op tiers `[T1]`/`[T3]`, `decl:mul#body` | `vepo diff` | No for solo use (useful for merges) |
| Workspace states `active`/`idle_clean`/`crashed_dirty`/`quarantined_dirty` | `workspace list` | Only "has unsaved work" and "needs recovery" |
| Compose, conflicts, resolve, queue, verify, verdicts, assumptions, policies | help, spec | Rarely with 1–3 lines of work |
| Land vs export | finishing | Yes; "land" is clear |
| Undo / op log | recovery | Yes, and it works; should be advertised |
| `vepo.toml` (`sync_files`, `setup_cmd`, `check_cmd`, `writable_deps`) | setup | `sync_files` yes (it answers the `.env` problem) |
| gc, cache prune, pools, `.noindex`, `kern.maxvnodes` | docs | No; must just work |

### 3.2 Against the alternatives

- **`git worktree`:** one new concept, a second directory for a branch. Branch, commit, stash, staging and `git status` all keep their usual meaning. Costs are a full checkout and a cold build per directory, and a branch cannot be checked out twice.
- **Worktrunk:** the same model plus lifecycle commands (`wt switch -c`, `wt list`, `wt merge`, `wt remove`), hooks, reflink `copy-ignored` and port hashing. A solo developer learns about four commands.
- **jj:** a genuinely new model (working-copy commit, changes, revsets, first-class conflicts, `jj undo`). It sells it with one consistent rule ("the working copy is always a commit") and a single directory by default.
- **vepo:** at least Delta + base + Slot + capture, plus two directory models that behave differently, plus "untracked becomes part of the change, ignored is disposable, Git inside is private". The surface is 47 top-level commands. `vepo --help` lists `queue`, `verify`, `compare`, `assumptions`, `history-query` and `merge-driver` alongside `new` and `land`.

### 3.3 What could be hidden

- **Lease, checkpoint and sync.** Capture continuously, and show "unsaved: 3 files" in `status` instead of asking for `slot sync`.
- **Two directory models.** Keep one human verb that creates or reuses a named directory per line of work. Make "switch" a `cd` (shell function) between those directories, not an in-place repoint of one directory. That is the Worktrunk mental model, and it is the one that works today.
- **Ids, op tiers, workspace classes and states.** Behind `--json` / `-v`.
- **Base as an oid.** Show the relation to the current branch: ahead, behind by N, or diverged.
- **Git inside the directory.** Make it tell the truth: branch `vepo/<name>` (or a detached HEAD named in the prompt), HEAD at the Delta's base, private commits used as the land message.
- **Agent and merge-queue features.** Move them under `help-all` for the solo path.

## 4. Ranked product problems, each with the smallest change

Ranked by "would make a careful solo developer stop using it" first, then by "keeps them from starting".

1. **`vepo switch` moves work between lines (T1, T2).** Smallest change:
   - after capture, add to `paths_to_sync` every path in the captured `disk_ops` and every untracked, non-ignored path on disk;
   - when `dest_delta.base` differs from the workspace HEAD, `git read-tree -u` / re-seed to the new base;
   - then assert that the directory equals the target view (hash-compare touched and dirty paths) before returning 0.

   Until then, hide `switch` and `workspace` behind `help-all` and say in the spec that they are not ready.
2. **Status that lies (T5, T6, T4, T3).** Smallest change:
   - compute the base relation with `git merge-base --is-ancestor` both ways, giving ahead / behind / diverged / equal. Suggest `rebase` only when behind, and make `land` say "base is ahead of the current branch" for the ahead case;
   - add "unsaved N files" from `.vepo-slot-dirty` or the lease;
   - list the primary workspace in `status`;
   - record the primary workspace as `idle` after `switch` returns;
   - make `recover --as` capture and create the ref, or fail.
3. **One human workflow instead of seven.** Smallest change: a thin, documented verb set over the Slot path that already works, sketched below. Keep `slot` as plumbing. This is also the right home for the proposal's P1 "workspace overview" (state, changes, base relation, last used, unsaved, ports, recovery). Most fields already exist in `WorkspaceInfo` and `slot ls`.

   ```console
   vepo start <name>    # new + slot create
   vepo go <name>       # cd into the Slot via a shell function
   vepo ls              # the overview below
   vepo finish <name>   # preview, then land, then slot remove, then drop
   ```
4. **Ignored-file loss on reopen and remove (T7, T11).** Smallest change, two parts:
   - (a) on `slot remove` and on any reopen, copy ignored files that are not known build output (outside `target/`, `node_modules/`, `__pycache__/`, `dist/`…, or matching `.env*`) to `~/.vepo/.recovery-*/` and print the path;
   - (b) make `slot sync` roll the Slot forward to the new base in place after `rebase` (the `roll_forward_slot` machinery exists in `mac_skeleton.rs`) instead of "reopen the Slot".

   Advertise `sync_files` for `.env` in the README.
5. **Land without consent (T8, T10).** Smallest change:
   - `vepo land` prints the file list and diffstat before writing;
   - newly added files that were never named explicitly (`vepo add`, an `edit`, or a `git add` inside the Slot) require `--include-new` or an interactive confirmation;
   - the default commit message comes from the Slot's private commit messages when present, otherwise `$EDITOR` opens as `git commit` does;
   - the `checkpoint` wording disappears from history.
6. **Destructive commands that do not check for open Slots (T9).** Smallest change: `drop` refuses while a Slot or workspace is bound to the ref, as spec §3.3 requires. `slot remove` of an orphaned Slot captures into `recovered/<name>` instead of failing.
7. **Git inside a Slot disagrees with vepo (T10, T13, T14).** Smallest change:
   - set the Slot's HEAD to a branch named `vepo/<name>` at the Delta's base, so the prompt and editor show the line of work;
   - write `.vepo-slot-meta` into the primary worktree's `info/exclude`;
   - let repository discovery follow `.vepo-slot-meta` → `repo_root`, which Slots already do and the primary workspace does not.
8. **No way to adopt work in progress from the main checkout.** A solo developer usually starts with uncommitted changes in the main checkout. Smallest change: `vepo new <name> --from-worktree` lifts the host's uncommitted and untracked changes into a new Delta, optionally followed by restoring the host to a clean state. It works like `git stash` + `git switch -c` in one step.
9. **The spec promises more than the binary does (T15).** Smallest change:
   - add a status column to `docs/INTERFACE_SPEC.md` (implemented / partial / not yet) per command and per §9 invariant;
   - drop "Release Guarantees" wording until a test exercises each guarantee. Guarantee 1 ("no acknowledged user work can disappear") is currently false by T1, T7 and T9.
10. **Directory names and placement.** Slots are `~/.vepo/slots.noindex/<basename>/slot-N`. Smallest change: name the directory after the line of work, or add a stable symlink `~/.vepo/by-name/<repo>/<name>`, so editor titles, shell history and `cd` completion are meaningful. Key the pool by repository path hash plus basename to avoid collisions between same-named repositories.
11. **Machine-wide maintenance from a per-repo command.** `vepo gc --all` run in one repository plans removals in every repository's pools. Smallest change: scope it to the current repository by default and make machine-wide cleanup a separate flag (`--machine`).
12. **Proof for the solo case.** The proposal's P2 complete-workflow benchmark. It only matters after 1–7: today a solo developer would lose to Worktrunk on trust, not speed. Measure the trial above (start 2, edit, switch, test, rebase over a moving main, land 1, clean up) against `git worktree`, Worktrunk and jj, and count wrong outcomes as well as time.

### On the other session's proposal

- **Agreed:**
  - the milestone (remove the README's own "use worktrees or Worktrunk for 1–3 branches" row by earning it);
  - P0 trust before anything else;
  - the base-relation bug, reproduced above with its root cause.
- **Sharper than proposed:** the P0 item is concrete, not abstract. The human `switch` path currently cross-contaminates Deltas, and the reconciliation invariant ("directory equals Delta view") would have caught it. Build that check first. It also covers the "Git/editor/vepo agree on state" item.
- **Not confirmed:** the "unexplained intermittent Slot startup failure" is not in the research files I read. It needs a reproduction before it takes P0 effort.
- **P1 should start by deleting choices.** Choose Slots-with-names or a fixed primary workspace, not both, and then build the overview.

---

## Five most important product problems, in order

1. **`vepo switch` silently moves one line of work's edits and untracked files into another, and ignores base changes** (`workspace_mgr.rs:314-322`, `:306-310`). Fix the path set, re-seed on base change, and assert directory = Delta view after every transition. Hide `switch` until then.
2. **State is misreported**:
   - "behind HEAD" for any base ≠ HEAD (`main.rs:1781`), leading to a false-conflict rebase;
   - unsaved Slot writes shown as `0 ops`;
   - a permanently `crashed_dirty` primary workspace;
   - `workspace recover` claiming a ref it did not create.

   Build one truthful overview: base relation, unsaved files, directory, last used, recovery state.
3. **Uncommitted local files are lost or leaked without consent.** Ignored files (`.env`) are deleted on Slot remove and reopen, and untracked scratch files are committed by `land` with no preview. Keep a recovery copy, roll Slots forward in place after a rebase, and preview and confirm new files at land.
4. **There is no single human workflow.** Seven ways to get a directory, 47 commands, and Git inside a Slot that says `main`. Ship four verbs (`start`, `go`, `ls`, `finish`) over the working Slot path, with Slot directories and Git branches named after the line of work.
5. **Destructive and recovery commands do not enforce the documented contract.** `drop` with an open dirty Slot strands it, and the spec's "Release Guarantees" overstate the binary. Make `drop` refuse, let an orphaned `slot remove` recover into a ref, and mark the spec's guarantees implemented or not, each backed by a test.

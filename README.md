# vepo

[![CI](https://github.com/perintyler/vepo/actions/workflows/ci.yml/badge.svg)](https://github.com/perintyler/vepo/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Edit, combine and land changes to a Git repository without checking it out.**

Git ties every line of work to a working tree, so starting, switching, keeping open and merging lines of work all pay for a checkout. Editing code doesn't need one; only running it does. vepo records each line of work as a **Delta**: content-addressed edits against a Git commit, stored per declaration where Tree-sitter supports the language. You read, search, edit, compose and land Deltas directly, and vepo projects a Delta into a dependency-warm directory (a **Slot**) only when a compiler, test runner, server or coding agent needs one. The same commands serve a person, a script or an agent.

## Core loop

```console
$ vepo init
$ vepo new fix-auth                                   # a line of work; no directory is created
$ vepo grep fix-auth verifyToken
$ vepo edit fix-auth src/auth.ts --replace "exp < now" --with "exp <= now"
$ vepo run fix-auth --readonly tests/ -- pnpm test    # a Slot exists only for this command
$ vepo diff fix-auth --ops-only
  [T1] src/auth.ts :: decl:verifyToken#body
$ vepo land fix-auth                                  # one commit on the current branch
```

**Agent editing.** Use `vepo splice` for checked byte or line ranges. Use `vepo draft` to save several private edits, fork alternatives and publish a selected result without opening a Slot. Compare syntax across saved Deltas and unpublished drafts with `vepo syntax`. These operations are also available through MCP. [Examples and recovery](docs/AGENT_DRAFTS.md).

Tools that need a directory, such as an editor or a coding agent, get a persistent Slot: `vepo slot create fix-auth` prints its path, and `vepo run fix-auth -- codex "fix token expiry"` runs an agent in one. `vepo land` lists the files it will add, modify and delete; new files that were only picked up from a Slot's disk (not written with `vepo edit`, nor `git add`ed or committed in the Slot) need confirmation on a terminal or `--include-new` in scripts. `vepo slot remove` moves gitignored local files such as `.env` to a recovery folder it prints, instead of deleting them. An agent in a Slot opens its pull request with `vepo export fix-auth --pr`, which writes the branch, pushes it and calls `gh pr create` on the host, so nothing is committed in the Slot.

**Returning to work.** Use `vepo slot path fix-auth` to return to the active directory with its working files and Git staging area intact. Use `vepo slot sync fix-auth` to save working files while keeping the directory. Give a separate task its own name, for example `vepo slot create fix-login`.

**Recovering an interrupted sync.** If a native Slot stops partway through applying changes from the same Git base, stop writers and run `vepo slot create fix-auth` again. Vepo reopens the original directory and resumes when the destination, local files and Git staging area still agree with the saved transition. If recovery stops, keep the Slot and its recovery files intact. Inspect `git diff` and `git diff --cached` in the Slot and compare the named Delta with the destination in the error before retrying.

**Releasing a directory.** Stop commands, editors and services that might write through the old path. `vepo slot remove fix-auth` saves working files and retires the directory. The same slot number and path can later belong to someone else. Reopen through `vepo slot create`. A refused save can leave a live Slot, a dirty directory or a recovery folder. Follow the reported paths before retrying.

A Delta stores the working version of a file. Matching staged changes can be saved on normal release. If the staged version differs, inspect `git diff --cached` and `git diff` before unstaging. `--discard-staged` explicitly discards private staging. Move private branches, tags and stashes elsewhere and remove them before closing. Local detached commits contribute working changes and commit messages. Export separately to keep Git history.

**Warm builds.** A native lease keeps source, dependencies and mutable Cargo and Go caches for its lifetime. `vepo slot env`, `vepo slot create --json` and leased CLI and MCP commands use those directories. A Rust Slot also links an available `target` path to its private cache. Use the Slot environment for external tools. Releasing it drops those caches. Expect a cold build on return. Keep frequently used tasks open.

Native `vepo run --no-capture` builds use the acquired Slot's warm Cargo target and build directories, even when launched from another Slot with Cargo paths already exported. Concurrent builds get separate directories. One-shot builds retain their own cache and artifact policy, including Cargo seeding when enabled. For verification, use `vepo check`, which runs with disposable Cargo directories. The primary workspace, explicit alternative backends and older live sessions have separate lifetimes.

When two lines of work edit the same file, `vepo queue` composes changes per declaration and tests each combination in a fresh directory. It reports which candidates passed.

```console
$ vepo queue agent-a agent-b -- pytest
Queue summary (pinned 9e0fdefbb615): accepted=[agent-a, agent-b] solo_failed=[] incompatible=0
```

The queue is a check: it lands nothing. To land what the queue accepted, combine it and land the result: `vepo compose agent-a agent-b --as both --fail-on-conflict`, then `vepo land both`. The benchmark and QA scripts do the same through [`scripts/queue_land.py`](scripts/queue_land.py).

**Find the failing combination.** Run `vepo queue --isolate-budget 8 --json a b c -- sh check.sh` with a trusted, repeatable check that exits 0 for success, 1 for an assertion failure and another code for an inconclusive result. If the full set fails, the queue reuses its observations and checks up to eight additional subsets, starting with the base. For example, `isolation.minimal_failures` can identify `[["a","c"]]` even when the queue reports that `c` failed alongside both `a` and `b`. Check `isolation.complete` before treating the list as exhaustive. See the [limits and report fields](docs/INTERFACE_SPEC.md#queue-failure-isolation).

**Opt-in MCP integration.** Run `vepo mcp --integrate /absolute/path/plan.json` to check combinations of saved Deltas while agents edit. Trusted clients can share one checker over a Unix socket. Ordinary reads and edits report failures for the exact saved revision. These diagnostics never authorize publication. See the [session plan and examples](examples/integration/README.md).

**Shared Linux checks.** Run `vepo compute batch left right --virtual --plan plan.json --jobs 2` to run a graph over private source views with read-only upstream outputs. See [setup, reuse requirements and MCP feedback](docs/SHARED_COMPUTATION.md#shared-virtual-execution-on-linux).

**Experimental Linux diagnostics.** Use `vepo run task --virtual --no-capture -- /usr/bin/python3 -IB -m unittest discover` for a fresh source-only mount. Add `--installation <id>` for a prepared frozen pnpm image. To test several authors together while they keep editing, send complete snapshots of approved Delta IDs and commands to `vepo live --jobs 2`. Each check gets private outputs. Only the latest snapshot counts, and results never authorize landing. See [requirements and Linux tests](docs/DEPENDENCY_ISOLATION.md#virtual-diagnostics-on-linux) and the [CLI and MCP protocol](docs/INTERFACE_SPEC.md#live-diagnostics).

**Verified landing for read-only checks.** Use `vepo land task --require-verified --verify-cmd 'test -f src/lib.rs'` to run a fresh shell check against the proposed commit. This path needs Seatbelt on macOS or Bubblewrap with user namespaces on Linux. Only Git source and system tools are available. Setup hooks, mutable dependencies and build outputs are unsupported. A refused check never falls back to unchecked landing. Earlier verdicts, policy lookup and queue results remain diagnostic. Ordinary `vepo land` makes no verification guarantee.

`vepo --help` lists the everyday commands, including editing (`read`, `grep`, `symbols`, `edit`, `mv`, `rm`), history (`log`, `rewind`, `redo`, `undo`, `op`), and persistent checkouts (`vepo slot`). `vepo help-all` lists every subcommand with its one-line summary, including secondary and experimental ones hidden from `--help` (`mount`, `unmount`, `switch`, `workspace`, `serve`, `try`, `open`, `lease`, `apply`, `top`, `watch`, `fskit`, `unrecord`, `split`, `cache-prune`, `seed-target`). `vepo <command> --help` gives the flags.

## Install

Requires Rust on macOS (APFS) or Linux (`overlayfs`):

```bash
cargo install --git https://github.com/perintyler/vepo vepo-cli
```

Or build from source and link `vepo` onto your `PATH`:

```bash
git clone https://github.com/perintyler/vepo && cd vepo
cargo build --release
ln -sf "$(pwd)/target/release/vepo" ~/.local/bin/vepo
```

## First use in a repository

Six things that are easy to miss the first time, each checked against the current build:

- **Run vepo from the checkout where you ran `vepo init`.** The store is that checkout's `.vepo/` directory: it belongs to one checkout, not to the Git repository. In a linked Git worktree (`git worktree add`) of a checkout that has a store, commands that need the store fail with ``vepo not initialized at <worktree>: this is a linked Git worktree of <main>, and the vepo store is in that checkout``, followed by the two ways on: rerun as `vepo -C <main> <command>` (for example `vepo -C ~/src/app list`), which uses the main checkout's store and also its `HEAD` and files, not the worktree's; or run `vepo init` in the worktree for a separate, empty store that shares no Deltas with the main checkout's. `vepo doctor` names the main checkout too. `vepo slot create` in such a worktree creates that separate store by itself and says so on stderr.
- **A Delta's base is the checkout's `HEAD` unless you pin it.** `vepo new fix-auth` anchors at whatever commit is checked out in the repository vepo is run on. `vepo new fix-auth --base origin/main` (or any ref or SHA) pins the base; `vepo slot create fix-auth --base origin/main` does the same when it creates the Delta. Deltas must share one base to be combined or compared: `vepo compose` fails with `cannot compose deltas with different base commits`, and `vepo compare` and `vepo experiment` refuse in the same way. `vepo land` and `vepo queue` need the base to be the current `HEAD`. When `HEAD` has moved on, `vepo status` says how far behind each base is, and `vepo rebase fix-auth` (default `--onto HEAD`) re-anchors the Delta.
- **`vepo check` needs `check_cmd`; `vepo verify` does not.** `vepo check fix-auth` runs the `check_cmd` from the primary checkout's `vepo.toml`. With none set it fails with ``no `check_cmd` configured`` and names the file to add it to. `vepo verify fix-auth -- <command>` runs any command against the Delta in a private directory without configuration. See [Fast per-repo checks](#fast-per-repo-checks).
- **A broken `vepo.toml` stops commands that run or verify.** When the file cannot be parsed, `run`, `check`, `verify`, `compare`, `queue`, `experiment`, `review`, `compute`, `live`, `serve` and `try` (and the MCP tools `vepo_run`, `vepo_check`, `vepo_verify` and `vepo_live`) fail before doing anything with ``INVALID_CONFIG: <path>/vepo.toml line <n>, key `<key>`: <problem>``, instead of running with the defaults and without your `check_cmd`, `setup_cmd` or `[verify.<name>]` policies. Commands that only read or edit, such as `read`, `list`, `status`, `diff` and `grep`, print a warning and carry on.
- **History commands act on names, not IDs.** `vepo rewind fix-auth 2` moves the name back two revisions and `vepo redo fix-auth` returns it to where the last `rewind` or `undo` moved it from, until new work is saved on the name or the name is dropped. Rewinding further than the first revision fails and changes nothing. Given a Delta ID, `rewind`, `redo` and `unrecord` refuse with `IMMUTABLE_TARGET` (exit 2) and say how to name it first: `vepo fork <id> <name>`. Wherever an ID is accepted, a prefix needs at least 8 hex digits, and one shared by several Deltas fails with `AMBIGUOUS_TARGET` (exit 2) and lists them. For the same reason a new name cannot be only 8 to 64 hex digits (with or without a `d_` prefix), nor start with `-`; names that already exist keep working.
- **`vepo export` alone only writes a local branch.** `vepo export fix-auth --branch fix-auth` creates the branch in the local repository without touching the working tree; `--branch` is required in this form and nothing is pushed. Add `--push` to push it to `origin` (or `--remote <name>`), or `--pr` to push and open a pull request with `gh`. With `--push` or `--pr` the branch defaults to `vepo/fix-auth`. When exporting by Delta ID or prefix from the host, pass `--branch` unless exactly one name points to the revision.

## How it works

Most tools tie every change to its own working directory. `vepo` separates **change representation** from **execution**:

```text
         Immutable Git base
                 |
      +----------+----------+
      |          |          |
   Delta A    Delta B    Delta C     (kilobytes; no checkout required)
      |          |          |
      +----------+----------+
                 |
         Compose / select            (AST + JSON/YAML/TOML + hunk/blob fallback)
                 |
        Available warm Slot          (APFS clonefile on macOS / overlayfs on Linux)
                 |
        Execute and verify           (vepo run / vepo queue)
                 |
          Capture or land
```

- **Deltas:** Content-addressed DAG of semantic operations (Tree-sitter CST across TS/JS, Vue SFC, Rust, Python, Go, Ruby, ERB locals, Swift; JSON, TOML, `.ipynb`, and 2-level YAML / `pnpm-lock.yaml` up to 32 MiB; anchored line hunks and content-addressed blobs).
- **Ruby and ERB** support independent edits to simple Ruby constants and to unique local assignments in standalone ERB tags such as `<% total = items.sum %>`. Templates with control blocks, repeated names, trim markers or simultaneous markup edits fall back to line or file storage.
- **Byte-exact round-trip safety guarantee:** Before accepting any structured lift (AST, JSON, YAML, or TOML), [`crates/vepo-lift/src/lib.rs`](crates/vepo-lift/src/lib.rs) projects the lifted ops back onto the base file and verifies that the output matches the edited file byte-for-byte. If a structured lift cannot reproduce the edit verbatim (or hits unsupported syntax), `vepo` automatically falls back to anchored line hunks and then to a whole-file content-addressed blob. Lifting can never silently corrupt a file.
- **Source and moves.** A saved Delta reads files, executable bits and literal link targets from its pinned Git base plus its operations. A missing Git object fails the read. `vepo mv` checks that the source disappears and the destination receives the same entry before updating the Delta. An occupied destination is refused. Moving a file back cancels the move and keeps intervening edits. If you recreate the original name, it stays independent of later moves of the original file.
- **Slots:** On-demand execution environments (`project(base, Delta...)`) that keep dependencies warm, capture source writes back into the Delta, and cache build artifacts per Delta.

## When to use what

Different tools solve different problems. Pick the one that matches your workflow:

| Workload | Recommended tool | Why |
|---|---|---|
| Solo work or 1-3 long-lived feature branches | `git worktree` or [Worktrunk](docs/WORKTRUNK.md) | Zero new concepts, full native Git compatibility, and Worktrunk handles worktree lifecycle cleanly. |
| Interactive history rewriting, stacked commits, and rebase ergonomics | `jj` (Jujutsu) | First-class conflict-as-data history model and effortless commit splitting/squashing. |
| Drop-in syntax-aware Git merge driver only | `Mergiraf` | Standalone, mature AST merge driver without changing how you manage checkouts or test runs. |
| Several lines of work at once (people, scripts or agents), heavy dependencies | **vepo** | Lines of work cost kilobytes instead of checkouts, Slots share warm dependencies, and `compose` and `queue` let you try combinations without moving `HEAD`. On a large repository, edit without a directory where you can: a cold Slot of the whole tree opens slower than a sparse worktree or clove. |

## Benchmarks

No published number meets [GOAL.md](GOAL.md)'s proof rules yet. Every Git baseline so far is untuned (no fsmonitor, untracked cache, commit-graph or sparse index), the macOS runs were made on a busy laptop (Apple M4, 1-minute load average 4–42 at the start of each run), and no result file records the vepo revision it measured. macOS rows will be re-measured on an otherwise idle machine. The verdicts below come mostly from a 2-vCPU Linux VM (ext4, with a btrfs repeat; idle for the kernel and end-to-end runs at start load 0.05–0.06, but the requests/vue run started at load 1.5 on 2 cores and the btrfs repeat at 2–3) running vepo `d911353`. All of them predate the 15 December changes on `main`. Sources, conditions and the full list of losses: [docs/BENCHMARKS.md](docs/BENCHMARKS.md#current-verdicts).

| Operation | Verdict | vepo vs best alternative |
|---|---|---|
| Start a line of work and record one edit, Linux kernel | **Win** | 8.1 vs 127.5 ms (`git switch -c` + commit, untuned Git) |
| Repeat search (warm index), Linux kernel | **Win** | 84 vs 449 ms (ripgrep). Building the index costs about 50 s of CPU and 2.6 GB once |
| Combine two lines of work into a named result | **Win** | 1.2–1.8× (`git merge-tree` + `commit-tree` + `branch`) |
| Eight agents in parallel, vuejs/core, search to land | **Win, 1.35×** | 10.5 vs 14.2 s (ext4), 10.4 vs 14.4 s (btrfs) |
| Untracked files carried into the next line of work | **Win** | 0 of 5 (Slot) vs 5 of 5 (reused Git directory, until `git clean`) |
| Open runnable directories, vuejs/core (pnpm) | Win, narrow against clove | 4 directories: 222 vs 296 ms (clove, btrfs). 16 on ext4: 1.45 vs 1.17 s, a loss |
| Switch and test, edit and test, lockfile switch, Rust builds | Tie | Test and build time dominate: 3.84 vs 3.86 s; 3.98 vs 4.08 s |
| `git status` inside a Slot | Tie | 120 vs 119 ms (kernel) |
| Open a directory on the Linux kernel, cold Slot | **Loss, 8–20×** | 1: 3.95 vs 0.38 s; 4: 15.7 vs 0.80 s (sparse worktree). clove (whole tree): 0.72 s for 1 on btrfs. macOS (busy laptop, start load 32), 4: 14.2 vs 1.57 s |
| First search query (cold index) | **Loss** | Kernel 632 vs 449 ms (ripgrep); vuejs/core regex 12.5 vs 8.8 ms |
| Millisecond operations on small repositories | Loss or tie | requests: start and edit 8.7 vs 8.1 ms, land 8.9 vs 8.2 ms. Bare `git merge-tree` is 1.2–1.8× faster than `vepo compose` |

A cold kernel Slot holds the whole tree and the sparse worktree only `lib/`, but clove is a whole tree too and still wins. A warm Slot pool closes most of the gap (4 directories: 1.42 vs 0.80 s on ext4, 1.48 vs 1.57 s on macOS, busy laptop at start load 32).

**Merge quality.** Replaying 186 real two-parent merges from requests, mermaid, serde, cobra and express ([`scripts/merge_replay_bench.py`](scripts/merge_replay_bench.py)), vepo reproduces 158 exactly (Git 154, Mergiraf 159) with zero regressions against Git: wherever `git merge-file` merges a file cleanly, vepo's result is identical. In 4 files Git leaves conflicted, vepo's clean result differs from the human merge. Measured after `1251492`; the lifter has changed since (details in [docs/BENCHMARKS.md](docs/BENCHMARKS.md#merge-quality)).

## Agent and IDE setup

Opt in per checkout with `vepo init` (a linked Git worktree is a checkout of its own; see [First use in a repository](#first-use-in-a-repository)), then wire your harness by integration tier:

- **Tier 1 (Full Slot integration + hooks + MCP):**
  - **Codex:** `vepo setup codex --global` (Codex CLI shim, hooks, and lazy read-only MCP; see [docs/CODEX.md](docs/CODEX.md))
  - **Claude Code:** `vepo setup claude` (`WorktreeCreate` / `WorktreeRemove` hooks + MCP; see [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md))
- **Tier 2 (MCP + hydrate hooks):**
  - **Cursor, Windsurf, Zed, VS Code, OpenCode, Gemini CLI:** `vepo setup <tool>` (e.g. `vepo setup cursor`; also `vepo setup rg` for the optional ripgrep fast-path shim and `vepo setup merge-driver`; see [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md)). `vepo setup --help` lists every target, including `codex-app`, `t3code` and `all`

Run `vepo doctor` to verify shims, repo opt-in, active slots, indexes, and backend readiness. Inside any leased slot, `rg` and `vepo mcp` auto-discover the active slot via `.vepo-slot-meta`. Starting a global `vepo mcp` and calling its read and search tools never creates `.vepo/` in a checkout that has not opted in; its tools that write or run (for example `vepo_delta_create`, `vepo_edit`, `vepo_compose`, `vepo_run`, `vepo_verify`) create the store there on first use.

## Local metrics

`vepo` records lightweight, local-only operational metrics so you can inspect which build ran, how much overhead `vepo` adds on top of your command, where lifting falls back from declarations to lines or blobs, what fails, and how often saves are large.

- **What is recorded:** five event kinds (`command`, `run`, `save`, `mcp_tool`, `slot_bypass`) containing only numbers, booleans, timestamps, enums (command/tool/language/outcome categories), build identity (`sha`, `dirty`), a random repository ID (`.vepo/store-id`), and random operation IDs.
- **`slot_bypass`:** emitted at most once per process when a process holding a lease (`VEPO_SLOT_DIR` and `VEPO_LEASE_SOCK` set) runs with its working directory outside that Slot. It carries only the surface (`cli`, `rg_shim` or `mcp`), never a path; `vepo stats` shows the counts. The `cli` and `mcp` surfaces only detect env-based leases (`VEPO_LEASE_SOCK` set: `vepo slot env` / `slot create --json` flows such as the Codex shim); zero-env `.vepo-slot-meta` flows (Claude Code, Cursor) are only seen by the `rg_shim` surface. Host-side commands (`slot`, `lease`, `stats`, `setup`, `gc`, `cache-prune`, `seed-target`, `help-all`, `merge-driver`) never count, and `vepo mcp` started inside the Slot's host repo does not either.
- **What is never recorded:** file names, paths, command arguments, error messages, Delta names, or file contents. Nothing is ever sent over the network.
- **Where files live:** `~/.local/share/vepo/events/<UTC-date>.jsonl` (override the base directory with `VEPO_DATA_DIR`), created with `0700` directory and `0600` file permissions and automatically pruned after 90 days.
- **Inspecting metrics:** run `vepo stats` (defaults to `--since 7d`; supports `--since 24h`, `--all`, `--json`, `--build <sha|current>`, and `--compare <sha> <sha>`). `vepo stats` is strictly read-only.
- **Scope** — By default, `vepo stats` aggregates all stores in the local events directory, even with `--repo <path>`. Use `vepo stats --repo-only --since 24h` to count only events tagged with the selected store ID. In a Slot, this selects the owner repository. Untagged events are excluded. A missing, unreadable or invalid `.vepo/store-id` causes an error and is never created by this command.
- **Turning it off:** set `VEPO_EVENTS=off`. Commands record nothing and create no files; clients also tell active lease daemons not to record for that request (background autosave ticks honor the daemon's startup environment until the lease is restarted).

## Why shouldn't I use vepo?

- **You only run 1-2 long-lived branches at a time:** `git worktree` or Worktrunk is simpler and has zero extra machinery.
- **You need Windows support:** Only macOS (APFS) and Linux are supported today.
- **You need hard VM isolation for untrusted code:** `vepo` provides directory separation and optional OS-level `--readonly` enforcement (Seatbelt on macOS, mount namespaces on Linux), not a VM or container boundary.
- **You need zero-copy Slots on ext4:** `vepo run` uses Linux `overlayfs` when mount namespaces are available, but `vepo slot` and leased Slots use reflink copies, which are copy-on-write on btrfs and XFS and plain copies on ext4.

## Status

`vepo` is **pre-1.0** (`v0.1.0`). Core workflows, Delta storage, and the merge queue have tests that run on macOS and Linux in CI, while CLI flags and internal formats may still evolve before `1.0`. See [current CI runs on main](https://github.com/perintyler/vepo/actions/workflows/ci.yml?query=branch%3Amain) for the status of each revision. [docs/RELEASE_EVIDENCE.md](docs/RELEASE_EVIDENCE.md) records the full verification of an earlier revision (`468287f`, 2026-12-11). `vepo queue` reports which combinations pass; `vepo queue --land` is currently unavailable and exits 6 without publishing.

| Platform | `vepo run` (`--backend auto`) | `vepo slot` / leases | Notes |
|---|---|---|---|
| **macOS (APFS)** | Warm skeleton (`clonefile(2)`) | Warm skeleton (`clonefile(2)`) | Explicit `--backend mac-fskit` available on macOS 15.4+ with a signed FSKit extension ([docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md)). |
| **Linux** | `overlayfs` (mount namespace; skeleton fallback) | Skeleton projector (reflink on btrfs/XFS, copy on ext4) | Benchmarked on btrfs in a VM (see Benchmarks). Opt-in source-only leases can use Linux FUSE via `VEPO_LAZY_SLOT=1`. |
| **Windows** | Unsupported | Unsupported | Not planned for initial releases. |

**Sandbox and dependency scope:** `vepo run --readonly <path>` enforces read-only paths via Seatbelt on macOS (nested Seatbelt may warn and continue without an inner policy) and mount namespaces on Linux. Raw `vepo slot` checkouts run external agents directly without Seatbelt. To give each slot a private copy-on-write `node_modules` for mutable installs, pass `--writable-deps` or set `writable_deps = true` in `vepo.toml`.

### Fast per-repo checks

Set `check_cmd` in `vepo.toml` to the command that verifies a change quickly. This repository uses [`scripts/check.sh`](scripts/check.sh): `cargo fmt --check`, then clippy and tests for only the changed crates and their dependents. [`scripts/check-select.py`](scripts/check-select.py) maps changed paths to crates; a change to workspace configuration or to the check scripts selects every crate, a change to a file `vepo-cli`'s tests read or run (`docs/INTERFACE_SPEC.md`, `scripts/vepo-wt`, `scripts/vepo-codex`) selects `vepo-cli`, a change to anything else (other documentation, other scripts) runs the formatting check only, and `CHECK_ALL=1` checks the whole workspace. It is not the full suite, which CI is configured to run.

```toml
check_cmd = "scripts/check.sh"
```

```console
$ vepo check fix-auth                   # checks the current saved version in a fresh directory
[vepo check] passed in 12.3s
$ vepo check fix-auth -- my_test        # extra args are appended to check_cmd
```

`vepo check` first saves pending edits from an active lease. It runs the check in a new directory and discards command writes. Use a check such as `fmt --check` if a rewrite should fail the check. The CLI returns the command's exit code and reports elapsed time. The MCP tool `vepo_check` returns `exit_code`, `passed`, `wall_ms` and output.

**What stays warm?** Live Slots and ordinary capture-enabled runs retain their existing behavior. With the native backend, `run --no-capture` gets fresh source but named builds can still hand generated output to later builds. Tracked paths win over cached artifacts. Use `run --no-capture` for a build that intentionally consumes prior output.

**Which changes work together?** Run `vepo experiment A B C -- sh check.sh` to explore dependencies and repairs. [Compare passing implementations and replay a disagreement as a regression](docs/EXPERIMENT.md).

**Did the right test run?** [Review a Delta and replay the evidence](docs/REVIEW.md) with `vepo review A --expect-test test_add --replay-clean -- cargo test --lib`.

**What runs privately?** `check`, `verify`, `compare`, `review`, `experiment` and queue checks use pinned Git and Delta contents, a private Git index and separate build directories. They do not import prior Delta artifacts. Vepo compares projected files, link targets and executable bits to the directory after setup. This costs a full materialization and can cause cold builds. Configure `sync_files` for local inputs a check needs. Private checks require `auto` or `mac-skeleton` and refuse unresolved submodules. A passing command is still diagnostic. Private source directories do not isolate external services, every environment variable or mutations that are undone during the check.

`check_cmd` is read from the host checkout's `vepo.toml` as it is on disk, not the Delta's, so a Delta cannot change what the check runs; a Delta that adds or edits `check_cmd` takes effect once it lands. With no `check_cmd` there, `vepo check` exits 1 with ``no `check_cmd` configured`` and the path of the `vepo.toml` to edit. For a one-off command, or a repository without a `vepo.toml`, use `vepo verify fix-auth -- <command>`: it takes the command on the command line, runs it in the same kind of private directory and reports the exit code. Like `vepo check`, a pass is diagnostic.

## FAQ

**Does `vepo` replace `git` or `jj`?**
No. `vepo` layers on top of any existing Git repository without altering Git history until you publish. Ordinary `vepo land` writes a Git commit on the current branch.

**Is `vepo` a security sandbox?**
No. It isolates working directories so parallel agents do not clobber each other or your host checkout, with best-effort OS `--readonly` protection during `vepo run`. Do not treat it as a VM boundary for untrusted code.

**What happens when AST lifting fails or sees unsupported syntax?**
Every structured lift must pass a byte-exact round-trip check against the edited file ([`crates/vepo-lift/src/lib.rs`](crates/vepo-lift/src/lib.rs)). If it fails or encounters unsupported syntax, `vepo` falls back cleanly to anchored line hunks and then to a content-addressed blob, so files are never silently corrupted.

## Documentation

| Guide | Covers |
|---|---|
| [GOAL.md](GOAL.md) | What vepo is for and the rules its performance claims follow |
| [docs/BENCHMARKS.md](docs/BENCHMARKS.md) | Head-to-head method, fixtures, per-tool results and losses |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Delta DAG, three-tier lifter, composition algebra, and projectors |
| [docs/CODEX.md](docs/CODEX.md) · [docs/CLAUDE_CODE.md](docs/CLAUDE_CODE.md) · [docs/WORKTRUNK.md](docs/WORKTRUNK.md) | Agent harness integrations (`vepo setup` + `vepo slot`) |
| [docs/AGENT_HOOKS.md](docs/AGENT_HOOKS.md) | MCP server, hooks, and `vepo merge-driver` |
| [docs/AGENT_DRAFTS.md](docs/AGENT_DRAFTS.md) | `vepo splice`, `vepo draft` and `vepo syntax`: checked edits, private drafts and parse checks without a Slot |
| [docs/EXPERIMENT.md](docs/EXPERIMENT.md) · [docs/EXPERIMENT_BENCH.md](docs/EXPERIMENT_BENCH.md) | `vepo experiment`: which changes work together, failure search, repairs and resume; measurements from its development |
| [docs/REVIEW.md](docs/REVIEW.md) | `vepo review`: named-test evidence and clean replay for a Delta |
| [docs/INTERFACE_SPEC.md](docs/INTERFACE_SPEC.md) | Command-by-command interface specification with implementation status |
| [docs/DEPENDENCY_ISOLATION.md](docs/DEPENDENCY_ISOLATION.md) | Per-Slot dependencies and virtual diagnostics on Linux |
| [docs/SHARED_COMPUTATION.md](docs/SHARED_COMPUTATION.md) | `vepo compute`: shared, content-addressed checks across Deltas |
| [docs/CACHE_PRUNING.md](docs/CACHE_PRUNING.md) | How `~/.cache/vepo` build and dependency caches are pruned |
| [docs/LAZY_SLOTS.md](docs/LAZY_SLOTS.md) | Design notes for cold Slots on large trees |
| [docs/COMPARISON.md](docs/COMPARISON.md) | Full ecosystem comparison and benchmark methodology |
| [docs/PERFORMANCE_TARGETS.md](docs/PERFORMANCE_TARGETS.md) | Internal latency, large-artifact and disk budgets (regression gates) |
| [docs/RELEASE_EVIDENCE.md](docs/RELEASE_EVIDENCE.md) | Verified CI runs, runner/backend matrix, and OS enforcement scope |
| [docs/VFS_ARCHITECTURE.md](docs/VFS_ARCHITECTURE.md) | macOS 15.4+ FSKit and Linux FUSE VFS architecture |
| [docs/V2_ROADMAP.md](docs/V2_ROADMAP.md) | v2 roadmap as planned in early December 2026: completed batches and monorepo targets (historical) |
| [CHANGELOG.md](CHANGELOG.md) | Release history and notable changes |

## License

[MIT](LICENSE)

### Linux read-only paths

With the Linux overlay, directory backend or an active lease, `vepo run name --readonly tests -- command` makes the projected `tests` directory read-only for that command and its subprocesses. The same applies to `readonly_paths` in `vepo.toml`. Use existing repository-relative paths without symlink components. A missing path, missing mount tools or unavailable user namespaces stops the command. Other directories remain writable. Direct shell access to a leased directory is outside the scope of this flag.

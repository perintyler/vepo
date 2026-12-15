# Changelog

All notable changes to `vepo` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) (pre-1.0).

## [Unreleased]

### Added

- `scripts/git_workflow_bench.py` records more than wall time per row: `max_ms` and `p95_ms`, CPU time of the tool's whole process tree including what it leaves running (`cpu_ms`), how long that took to go quiet (`quiet_ms`), and peak and idle resident memory. Each scenario runs one tool twice as a noise control, and `render_bench.py` calls a difference smaller than that measured floor a tie in place of the fixed 5% band. The order of the tools changes from round to round and is recorded, with the vepo binary's SHA-256 and reported revision and the filesystem types involved. A metric that could not be measured is absent, never zero.
- `scripts/git_workflow_bench.py --tier explore|compare|proof` and `--tools`: explore measures vepo only, once; compare measures vepo against competitor results stored by an earlier run on the same machine, re-measuring them when a `git worktree add` anchor drifts more than 10%; proof re-measures every tool and is the only tier `render_bench.py` accepts. The compare tier is for orientation only: its outputs state that differences under about 15% are not meaningful.
- `scripts/bench_guard.py`: every benchmark harness takes one machine-wide lock (`~/.cache/vepo-bench/lock`), so two runs never overlap, and records load average, swap and free disk at the start and end of the run. Runs on a busy machine are marked noisy, and `scripts/render_bench.py` refuses to render them for docs.
- Agent sessions are told to stay in their Slot: the generated Codex shim, `scripts/vepo-codex` and the `vepo mcp` `initialize` `instructions` share one guidance text (build/test/check in the Slot, no primary checkout or git worktrees, no `git commit`/`git push` in the Slot, open PRs with `vepo export <delta> --push --pr`, keep scratch data outside the Slot pool: `$TMPDIR` or `~/.cache/<name>`). `vepo mcp` sends the guidance only when it runs in a Slot (`VEPO_SLOT_DIR` or a discovered `.vepo-slot-meta`); elsewhere `initialize` has no `instructions`, as before. Re-run `vepo setup codex --global` to regenerate the installed `codex` shim. A leased process running outside its Slot is recorded as a path-free `slot_bypass` metrics event (surface `cli`, `rg_shim` or `mcp`; once per process; honours `VEPO_EVENTS=off`; host-side commands such as `slot`, `stats`, `setup` and `gc` never count; only env-based leases are seen by `cli`/`mcp`) and counted by `vepo stats`; `VEPO_DEBUG` also prints a line.
- `vepo check [<delta>] [-- <args>]` and the MCP tool `vepo_check` run the `check_cmd` from `vepo.toml` in a Slot of a Delta without capturing writes, print the wall time and exit with the command's exit code. This repository sets `check_cmd = "scripts/check.sh"`, which runs `cargo fmt --check`, then clippy and tests for only the changed crates and their dependents.
- `vepo export <delta> --pr` (and `--push` with a default `vepo/<delta>` branch) pushes the exported branch and opens a pull request with `gh` (`--title`, `--body`, `--body-file`, `--base`, `--draft`, `--json`), re-running fast-forwards a branch vepo created and reports the existing PR (an ordinary existing branch still needs `--append` or `--force`). Only configured remote names are accepted; git and gh run non-interactively with a timeout (120 s push, 60 s gh, `VEPO_PUBLISH_TIMEOUT_SECS`). Requests from a Slot never write the host's checked-out branch or the remote's default branch, and may `--force` only branches a previous export created. From a Slot it runs on the host through the lease daemon (`VEPO_LEASE_SOCK`). `vepo_export` in the MCP server takes `pr`, `title`, `body`, `base`, `draft`.
- Local privacy-safe operational metrics (`~/.local/share/vepo/events/<UTC-date>.jsonl`, overridable with `VEPO_DATA_DIR`, disabled with `VEPO_EVENTS=off`, 90-day retention) recording `command`, `run`, `save`, and `mcp_tool` events, build identity in `vepo --version`, and `vepo stats` (`--since`, `--all`, `--json`, `--compare`).
- `scripts/git_workflow_bench.py`: head-to-head benchmark of everyday workflows against a single Git checkout, `git worktree`, jj, Worktrunk, ripgrep and `git grep` on pinned real repositories, with output checks before timings count; `scripts/render_bench.py` renders results. Results in `docs/BENCHMARKS.md`.
- Editing, history and Slot commands (`read`, `grep`, `symbols`, `ls`, `edit`, `rm`, `mv`, `fork`, `list`, `log`, `op`, `undo`, `rewind`, `rebase`, `unmount`, `gc`) are listed in `vepo --help`.

### Fixed

- `vepo serve` and `vepo try` no longer leave their server process behind. The command runs in its own process group, and the whole group gets SIGTERM, a 2 s grace period, then SIGKILL on every exit path: normal exit, error, panic, restart after a dependency change (which now waits until the old group is gone), and SIGTERM, SIGINT or SIGHUP. If `vepo serve` is killed with SIGKILL, a small watchdog process kills the group (plus `PR_SET_PDEATHSIG` on Linux), and the next `vepo serve` for the same Delta kills a group recorded under `.vepo/serve/` by a run that died (one record per running `vepo serve`; it never kills when the owner or the recorded start time cannot be verified). A signal that was ignored on entry (`nohup`) stays ignored. A second signal during cleanup exits at once: the server group is still killed by the watchdog, but the Slot is not unmounted. When stdin is a terminal the command gets `/dev/null` instead, because a background process group would be stopped by a terminal read.

### Changed

- A new Slot's first Rust build is incremental: its per-Slot `CARGO_TARGET_DIR` (`~/.cache/vepo/cargo-target/<repo_hash8>/slot-N`) is seeded copy-on-write (or by a size-capped copy) from the freshest existing target directory on every platform, not only macOS. The repository hash is computed in one place (`vepo_project::cargo_target`) from the canonicalized path, so `vepo run`, `vepo slot env`, `vepo slot create --json` and Slot materialization can no longer disagree. MCP `vepo_run` in a leased Slot now sets `CARGO_TARGET_DIR` too, and a leased Slot's `target/` links to its cache directory, so an agent shell started in the Slot builds warm. Seeding never runs a long copy on the lease-start / `vepo run` path: only a time-budgeted reflink/`clonefile` is done inline; without reflink a detached, hidden `vepo seed-target` process stages the copy (skipped when over `VEPO_CARGO_TARGET_SEED_MAX_GB` or short of free space) and renames it into place only if the Slot directory is still empty, and a skipped seed is remembered per source so it is not re-walked on every `vepo run`. The source is re-checked (no build running, unchanged) before the rename. The cache pruner removes orphaned `.seed-*` staging directories older than an hour and stale seed markers. Each Slot holds its own copy/clone and the pruner counts clones at apparent size, so idle Slot directories are evicted and re-seeded; a shell left in a Slot after a prune has a dangling `target` link until the next `vepo run`/`slot create`; on Linux `vepo run`'s overlay Slot index and a lease on pool Slot 0 can share one `CARGO_TARGET_DIR`. A `target` symlink tracked in the Slot's git index is never replaced.
- `~/.cache/vepo/cargo-target` and `dep-envs` are pruned by policy instead of growing without bound: entries unused for 7 days are removed, then least-recently-used entries until the total is under 10 GB (`[cache] max_size_gb` / `max_age_days` in `vepo.toml`, `VEPO_CACHE_MAX_GB` / `VEPO_CACHE_MAX_AGE_DAYS`). It runs at most once a day in a detached process after a lease starts (`VEPO_CACHE_AUTO_PRUNE=0` disables it) and from `vepo gc --all`, which no longer wipes both directories; `vepo gc --all-caches` removes every idle entry. Entries of leased Slots or with a held `.cargo-lock` are never removed: the Slot lock is taken and held across the removal, so a lease that starts during a prune keeps its target dir. "Last used" is the newer of the stamp and the entry's mtimes, dependency caches are located via `VEPO_DEP_CACHE_DIR` like the code that writes them, and `--all-caches` keeps entries of unresolvable repos used within the last day. `vepo gc --all` prints a line when another prune holds the lock. Details in `docs/CACHE_PRUNING.md`.
- `vepo gc` and the skeleton sweeper only delete names vepo creates inside a Slot pool (`slot-N`, `slot-N.lock`, legacy `<base12>` dirs, `.trash-*`, `.vepo-repo-root`). Any other directory there, such as an agent's recovery folder, is left alone, and the sweeper no longer deletes `cargo-target` entries of other repos' leased Slots.
- `vepo land` writes the commit in-process (gitoxide) and runs a single `git merge --ff-only`, which also guards local changes; it no longer runs `git status` or `git fast-import` (2.0× faster than `git switch` + `git merge --ff-only` on the Linux kernel).
- The first `vepo grep` on a commit scans directly and builds the trigram index in a background process, instead of building it before answering.
- `vepo compose` resolves two-sided text merges with `git merge-file` before its own diff3, so a file Git merges cleanly composes to exactly Git's result.
- Linux Slots use `FICLONE` reflinks (copy-on-write on btrfs/XFS) before falling back to a copy.
- The commit identity fallback honors `GIT_CONFIG_GLOBAL`.
- SQLite no longer checkpoints the WAL when each command exits (`SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE`, `wal_autocheckpoint = 1000`). This removes four `fsync`s from every command, about 7 ms per command on btrfs.
- An edit inside one declaration re-parses only that declaration: base-file extractions are cached in `.vepo/extract-cache` (keyed by content) and reused by lifting and projection. `vepo gc` clears the cache.
- `vepo grep` reads base files that the host checkout provably has unchanged (index blob and stat data match, no content filters) straight from disk instead of inflating packed blobs.
- Slot and mount watchers no longer follow symlinks into dependency trees (notify 8, `follow_symlinks(false)`), matching macOS FSEvents. On Linux this cut inotify registration for a small Python repo from 434 watches to 28.
- `vepo compose` skips re-projection and the line-merge check when both sides only replace different top-level declarations.
- `vepo gc` checkpoints the WAL again after `VACUUM`, so it leaves an empty WAL. Store durability is documented in ARCHITECTURE.md §2.5 and tested by `store_wal_survives_process_kill_and_gc_checkpoints_it`.
- `scripts/agent_e2e_bench.py`: eight concurrent agents search, edit, test, combine and land in vuejs/core with vepo, `git worktree` or Worktrunk. It measures total time, peak memory, disk growth and correctness.
- `scripts/git_workflow_bench.py` gains a `lockfile-switch` scenario that verifies installed packages match each line's lockfile.
- `scripts/git_workflow_bench.py` runs a dependency smoke check in every opened directory, and pins every fixture, including the Linux kernel, to an exact commit.

### Fixed

- A run with capture off (`vepo run --no-capture`, MCP `vepo_run` with `capture: false`) could save its file changes into the Delta when a lease was active for it: the MCP run checkpointed them at once, and both left them in the leased Slot, where the next autosave, checkpoint, `vepo slot sync` or `vepo lease end` saved them. Such a run now gets its own Slot and never touches the leased one. The lease first saves its own unsaved work so the run sees it; if that save fails, the run fails. These runs now cost what an unleased run costs, so the 25 ms target for a leased `--no-capture` run is not met for now (see the note in `docs/PERFORMANCE_TARGETS.md`); the target stands.

- A `vepo gc` that ran while `vepo open`, `vepo mount`, `vepo edit --batch`, the MCP batch edit or `vepo rebase` was saving could delete file contents that the save was about to record, leaving a Delta whose files could not be read. These commands now hold off garbage collection from the first content written until the Delta is recorded.

- `vepo open` reported `auto-lifted save` even when another writer had changed the Delta in the meantime and the save was not recorded; later saves in the session were then lost as well. A save is now reported only once the Delta holds it. If the other writer changed different files, the save is recorded on top of their change. If they changed the same file, that save is not recorded, `vepo open` says so, the file in the Slot is left as is, and when the editor closes Vepo reports the recovery directory containing it.

- Dependency selection now includes Bun lockfiles, npm shrinkwrap and Yarn configuration. Reopen an active lease after dependency inputs change to refresh installed packages.

- Slot saves pause when Git switches away from the Delta base or a checkout is in progress. Lease checkpoints can be retried after switching back. If an editor or live mount closes with rejected work, Vepo reports the recovery directory containing the unsaved files.

- The optional Mergiraf fallback could accept merges that invent code (for example `a + b + 2` and `a * b` merged to `a * b + 2`) or resolve a deliberate import-binding conflict; external merges are now accepted only if every line either side wrote survives, and semantic import conflicts are never auto-resolved.
- pnpm 10+ lockfiles (an env document followed by the main lockfile) no longer make warm `node_modules` look stale and trigger a private `pnpm install`.
- `vepo compose` could drop a blank line where `git merge-file` merged cleanly.
- Repository discovery treated `~` as a vepo repository once the Slot pool at `~/.vepo` existed, so `vepo init` in a new repository under the home directory created its store in `~/.vepo`. Discovery now takes the nearest Git working tree or real store and ignores the Slot pool.
- `vepo slot create` failed with "No such file or directory" when a repository was deleted and re-created at the same path while a lease for the same name was still running. The orphaned lease is now retired and a new one started.
- A Slot for a Delta that changed its lockfile or manifest got the host's installed packages; lease daemons now install (and cache) the Delta's own dependencies. On Linux, `vepo run` for such a Delta used the overlay backend, which exposes the host's `node_modules`. It now uses the Slot projector unless `--readonly`, `--net-isolate` or `--sudo` needs the overlay, in which case it warns. Lease daemons also honor `setup_cmd`.
- `vepo run` opened the store twice.
- Building the grep trigram index held every (trigram, file) pair for the whole repository in memory: 4.5 GB of anonymous memory on the Linux kernel. Every lease daemon also started its own build of the same index, so four Slots on the kernel OOM-killed each other in a 6 GB VM. The builder now streams postings (2.3 GB peak, byte-identical output, about 1.8× faster), and a cross-process lock allows one build per index at a time.

## [0.1.0] - 2026-12-12

Initial public release of `vepo`, a local merge queue for parallel coding agents.

### Added

- **Semantic Delta store (`vepo-core`, `vepo-lift`):**
  - Content-addressed Delta DAG layered over any existing Git repository without touching the host checkout until landing.
  - Three-tier semantic lifter with a byte-exact round-trip safety guarantee (`crates/vepo-lift/src/lib.rs`): Tree-sitter CST ops (TypeScript/JavaScript, Vue SFC, Rust, Python, Go, Ruby, Swift), structured JSON/TOML/`.ipynb`/2-level YAML (`pnpm-lock.yaml` up to 32 MiB), anchored line hunks, and content-addressed blob fallback.
  - Order-symmetric algebraic Delta composition (`vepo compose`) and local speculative merge queue (`vepo queue --land`) with failing-candidate isolation and final-tree verification.
- **Reusable dependency-warm Slots (`vepo-project`):**
  - APFS `clonefile(2)` warm skeleton projector on macOS and Linux `overlayfs` support for `vepo run` (with skeleton fallback for `vepo slot`).
  - Optional `--readonly` path protection using Seatbelt on macOS and mount namespaces on Linux, plus `--writable-deps` / `writable_deps = true` for private copy-on-write dependency trees.
  - Explicit macOS 15.4+ FSKit backend (`--backend fskit`) and live bidirectional mounts (`vepo mount`).
- **Direct Mode & Fast Indexing (`vepo-direct`, `vepo-mcp`):**
  - Mmap trigram and symbol/outline indexes for sub-millisecond MCP reads, code search (`vepo grep`), and symbol lookups (`vepo read --symbol` / `--outline`).
  - Built-in MCP server (`vepo mcp`) with automatic slot discovery via `.vepo-slot-meta`.
- **Agent & IDE Integrations (`vepo-cli`):**
  - Tier 1 full slot integration for Codex (`vepo setup codex --global`) and Claude Code (`vepo setup claude`).
  - Tier 2 MCP and hydrate hooks for Cursor, Windsurf, Zed, VS Code, OpenCode, and Gemini CLI (`vepo setup <tool>`), plus optional ripgrep shim (`vepo setup rg`), Git merge driver (`vepo setup merge-driver`), and diagnostics (`vepo doctor`).
- **Benchmarks & Verification:**
  - Reproducible benchmark runner (`scripts/reproduce.sh`) covering 5-language historical OSS merge replay (`scripts/merge_replay_bench.py`), 16-candidate multi-agent workload (`scripts/agent_workload_bench.py`), and 33-target performance gate (`scripts/perf_gate.py --scale-profile monorepo-real`).
  - Release verification evidence (`docs/RELEASE_EVIDENCE.md`) across Linux and macOS CI.

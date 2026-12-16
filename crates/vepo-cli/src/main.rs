use anyhow::{bail, Context, Result};
use clap::{Parser, Subcommand};
use std::collections::BTreeMap;
use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};
use vepo_core::{BaseRef, Provenance, VepoConfig, VepoStore};
use vepo_direct::VirtualView;
use vepo_git::{current_head, export_to_branch, resolve_commit};
use vepo_project::{
    detect_fskit_status, run_in_virtual_checkout, FskitMountRecord, LinuxOverlayProjector,
    MacFSKitProjector, MacMicroVMProjector, MacWarmSkeletonProjector, MountOpts, PluginProjector,
    Projector, RemoteOverlayProjector, ServiceLease,
};

#[derive(Parser)]
#[command(
    name = "vepo",
    version = env!("VEPO_BUILD_VERSION"),
    about = "Edit, combine and land changes to a Git repository without checking it out. A directory (Slot) is materialized only when something has to run.",
    after_help = "Edit without a checkout:\n  vepo new <name>                          Start a line of work (a Delta) at HEAD\n  vepo read | grep | symbols <name> ...    Read and search the repo as of that Delta\n  vepo edit <name> <path> --replace A --with B\n                                           Edit; the change is recorded immediately\n  vepo land <name>                         Commit it onto the current branch\n\nRun something:\n  vepo run <name> -- <cmd>                 Run in a dependency-warm Slot\n  vepo slot create <name>                  Keep a Slot open as an ordinary directory\n\nCombine:\n  vepo compose <a> <b> --as <out>          Merge per declaration and structured key\n  vepo queue --land <a> <b> -- <test>      Test combinations and land what passes\n\nRun `vepo help-all` for every subcommand."
)]
struct Cli {
    /// Repository root directory (defaults to current working directory)
    #[arg(short = 'C', long, global = true)]
    repo: Option<PathBuf>,

    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum AssumptionsCmd {
    /// List recorded assumptions
    List {
        target: Option<String>,
        #[arg(long)]
        json: bool,
    },
    /// Drop a recorded assumption
    Drop { assumption_id: String },
    /// Acknowledge a stale assumption for a candidate delta
    Ack {
        assumption_id: String,
        #[arg(long = "for")]
        for_delta: Option<String>,
    },
}

#[derive(Subcommand)]
enum WorkspaceCmd {
    /// Print the User Primary Workspace path
    Path,
    /// List all workspaces (active, idle_clean, crashed_dirty, quarantined_dirty)
    List {
        #[arg(long)]
        json: bool,
    },
    /// Stop idle resident worker daemons
    Stop {
        #[arg(long)]
        all: bool,
    },
    /// Recover dirty edits from a crashed or quarantined workspace into a ref
    Recover {
        workspace_id: String,
        #[arg(long = "as")]
        as_ref: Option<String>,
    },
    /// Discard a quarantined_dirty workspace
    PurgeQuarantined { workspace_id: String },
}

#[derive(Subcommand)]
enum FskitCmd {
    /// Inspect macOS 15.4+ FSKit runtime, Xcode SDK, and VepoFS extension readiness
    Status {
        #[arg(long)]
        json: bool,
    },
    /// List active macOS FSKit mounts in this repository
    Ls,
    /// Instantly switch a live FSKit mount to another Delta in-place (without reopening editors)
    Switch {
        /// Mount ID (from `vepo fskit ls`) or path to a `.sock` / mount record JSON
        mount: String,
        /// Target Delta ref or ID to project
        target: String,
        /// Discard uncaptured in-memory writes on the mount before switching
        #[arg(long)]
        discard_upper: bool,
    },
}

#[derive(Subcommand)]
enum LeaseCmd {
    /// Start a leased warm execution slot with an FSEvents dirty-path journal
    Start {
        target: String,
        /// Run the lease daemon in the foreground (internal / debugging)
        #[arg(long)]
        foreground: bool,
    },
    /// Lift dirty source paths from the leased slot into the Delta without ending the lease
    Checkpoint { target: String },
    /// Perform final checkpoint and cleanly release the leased slot
    End {
        target: String,
        /// Skip final write capture. Staged changes still block native Slot release unless --discard-staged is passed
        #[arg(long)]
        no_capture: bool,
        /// Discard staged Git index state in the Slot (even when it differs from the working tree or with --no-capture)
        #[arg(long)]
        discard_staged: bool,
    },
    /// List active leased execution slots
    Ls,
}

#[derive(Subcommand)]
enum SlotCmd {
    /// Create (or reuse) a Delta and warm execution slot, printing ONLY the slot directory path to stdout.
    /// Designed as a harness-agnostic workspace primitive for Codex (`codex -C "$(vepo slot create <name>)"`),
    /// Claude Code (`WorktreeCreate`), and custom orchestrators.
    /// Note: tracked source is isolated per slot; `vepo run` enforces Seatbelt read-only protection on
    /// symlinked host `node_modules/`, while `vepo run --writable-deps` (or `writable_deps = true` in
    /// `vepo.toml`) gives each slot a private APFS CoW copy for mutable dependency installs.
    Create {
        /// Delta / slot name (optional when --from-hook is set)
        name: Option<String>,
        /// Read Claude Code `WorktreeCreate` JSON (`name`) from stdin (falls back to `slot-<pid>`)
        #[arg(long)]
        from_hook: bool,
        /// Base git commit/ref to anchor a newly created Delta (default: HEAD)
        #[arg(long)]
        base: Option<String>,
        /// Fork an existing Delta instead of creating a fresh empty Delta
        #[arg(long)]
        from: Option<String>,
        /// Author tag recorded in Delta provenance
        #[arg(long, default_value = "agent")]
        author: String,
        /// Emit structured JSON metadata instead of a bare slot path
        #[arg(long)]
        json: bool,
    },
    /// Checkpoint slot edits into the Delta and project any external Delta edits back into the slot
    Sync {
        /// Delta name or slot directory path (optional when --from-hook is set)
        target: Option<String>,
        /// Read Codex/Claude hook JSON (`cwd` / `worktree_path`) from stdin; exits 0 quietly if not a vepo slot
        #[arg(long)]
        from_hook: bool,
        /// Emit structured JSON
        #[arg(long)]
        json: bool,
    },
    /// Save working files to the Delta and release the directory for reuse.
    ///
    /// Staged changes that already match the working tree are captured into the Delta and
    /// unstaged cleanly during teardown. A native Slot with staged-only changes that differ
    /// from the working tree stays open unless `--discard-staged` is passed. Use
    /// `vepo slot path <name>` to return to the same directory without releasing it.
    Remove {
        /// Delta name or slot directory path (optional when --from-hook is set)
        target: Option<String>,
        /// Read Codex/Claude hook JSON (`worktree_path` / `cwd`) from stdin; exits 0 quietly if not a vepo slot
        #[arg(long)]
        from_hook: bool,
        /// Skip final write capture. Staged changes still block native Slot release unless --discard-staged is passed
        #[arg(long)]
        no_capture: bool,
        /// Discard staged Git index state in the Slot (even when it differs from the working tree or with --no-capture)
        #[arg(long)]
        discard_staged: bool,
        /// Also drop the Delta ref after releasing the slot
        #[arg(long)]
        drop: bool,
        /// Drop the Delta ref automatically if it has zero ops after final capture
        #[arg(long)]
        drop_empty: bool,
        /// Emit structured JSON
        #[arg(long)]
        json: bool,
    },
    /// Print the active slot directory path for a Delta (exits non-zero if no slot is active)
    Path {
        /// Delta name or path inside an active slot
        target: String,
    },
    /// Print shell `export` lines (`CARGO_TARGET_DIR`, `GOCACHE`, `VEPO_SLOT`, `VEPO_SLOT_DIR`, `VEPO_PORT_OFFSET`) for an active slot
    Env {
        /// Delta name or path inside an active slot
        name: String,
    },
    /// List active warm slots
    Ls {
        /// Emit structured JSON array
        #[arg(long)]
        json: bool,
    },
    /// Build (or remove) a read-only btrfs snapshot seed keyed by Git tree OID (Linux btrfs only; opt-in via VEPO_BTRFS_SNAPSHOT=1)
    Seed {
        /// Base git commit/ref whose tree to seed (default: HEAD)
        #[arg(long)]
        base: Option<String>,
        /// Remove an existing seed for the resolved Git tree OID instead of building it
        #[arg(long)]
        remove: bool,
        /// Emit structured JSON metadata
        #[arg(long)]
        json: bool,
    },
}

#[derive(Subcommand)]
enum OpCmd {
    /// List recent ref transitions (newest first)
    Log {
        #[arg(short, long, default_value_t = 20)]
        limit: usize,
        #[arg(long = "ref")]
        ref_name: Option<String>,
        #[arg(long)]
        json: bool,
    },
}

#[derive(Subcommand)]
enum Cmd {
    /// Initialize `.vepo/` store in the repository
    Init {
        /// Auto-detect repo ecosystems and local secret/config files and write `vepo.toml` (skips if `vepo.toml` already exists)
        #[arg(long)]
        detect: bool,
    },
    /// Create a new named Delta anchored at current Git HEAD (or --base <ref|sha>)
    New {
        name: String,
        #[arg(short, long, default_value = "user")]
        author: String,
        /// Optional Git revision (e.g. `origin/master`, branch, tag, or commit SHA) to anchor this Delta at
        #[arg(short, long)]
        base: Option<String>,
        /// Replace an existing Delta ref of the same name
        #[arg(long)]
        force: bool,
    },
    /// O(1) fork an existing Delta ref/ID into a new named ref
    Fork {
        from: String,
        to: String,
        /// Replace an existing Delta ref of the same name
        #[arg(long)]
        force: bool,
    },
    /// Show one-glance overview of Git HEAD, active Deltas (including stale/behind-HEAD status), and slots
    Status {
        /// Output structured JSON for editors, dashboards, and orchestrators
        #[arg(long)]
        json: bool,
    },
    /// Diagnose vepo binary, PATH shims, repo opt-in, active slots, HEAD indexes, and backend readiness
    Doctor {
        /// Output structured JSON diagnostics
        #[arg(long)]
        json: bool,
    },
    /// Stream real-time Delta/HEAD lifecycle events (NDJSON with --json, zero overhead on mutations)
    #[command(hide = true)]
    Watch {
        /// Output newline-delimited JSON events
        #[arg(long)]
        json: bool,
        /// Polling interval in milliseconds
        #[arg(long, default_value_t = 250)]
        interval_ms: u64,
        /// Emit initial snapshot and exit immediately
        #[arg(long)]
        once: bool,
        /// Stop after emitting N events
        #[arg(long)]
        max_events: Option<usize>,
    },
    /// Lightweight terminal dashboard showing active Deltas, conflicts, and HEAD status
    #[command(hide = true)]
    Top {
        /// Refresh interval in milliseconds
        #[arg(long, default_value_t = 500)]
        interval_ms: u64,
        /// Render a single frame and exit (useful for scripts/non-TTY)
        #[arg(long)]
        once: bool,
    },
    /// List all named Deltas
    List,
    /// Delete one or more named Delta refs (an open Slot for the Delta is closed first; refused
    /// while it holds unsaved changes unless `--force`)
    Drop {
        #[arg(required = true)]
        targets: Vec<String>,
        /// Drop even when the Delta's open Slot holds unsaved changes: save them first as a new
        /// ref `recovered/<name>-<unix time>`, then close the Slot and drop the Delta
        #[arg(long)]
        force: bool,
    },
    /// Garbage-collect stale skeleton caches and orphaned per-Delta artifact directories
    Gc {
        /// Preview what would be removed without deleting anything
        #[arg(long)]
        dry_run: bool,
        /// Also sweep orphaned skeleton caches, empty dirs, and prune cargo-target/dep-envs under `~/.cache/vepo/` by age (7d) and size (10 GB), skipping live leases
        #[arg(long)]
        all: bool,
        /// With `--all`: remove every idle `cargo-target`/`dep-envs` entry instead of applying the
        /// age/size policy (live leases are still skipped). Implies `--all`.
        #[arg(long)]
        all_caches: bool,
        /// Drop Delta refs whose changes are already landed in HEAD before sweeping caches
        #[arg(long)]
        prune_landed: bool,
        /// Emit structured JSON summary
        #[arg(long)]
        json: bool,
    },
    /// Prune `~/.cache/vepo/{cargo-target,dep-envs}` by age/size (spawned automatically at lease start)
    #[command(name = "cache-prune", hide = true)]
    CachePrune {
        /// Only run if the last automatic prune is more than 24h old
        #[arg(long)]
        auto: bool,
    },
    /// Detached full-copy seed of a Slot's cargo target dir (spawned by `vepo run` / `vepo slot create`
    /// where the filesystem cannot reflink)
    #[command(name = "seed-target", hide = true)]
    SeedTarget {
        /// Repository root the Slot belongs to
        #[arg(long)]
        repo: PathBuf,
        /// Slot index
        #[arg(long)]
        slot: usize,
    },
    /// Show Delta DAG history
    Log {
        target: String,
        #[arg(short, long, default_value_t = 20)]
        limit: usize,
    },
    /// Inspect the repo-wide ref operation log (`vepo op log`)
    Op {
        #[command(subcommand)]
        sub: OpCmd,
    },
    /// Selectively undo a ref operation (drop, rebase, compose, edit) via compare-and-swap
    Undo {
        /// Optional specific operation ID from `vepo op log` (defaults to latest)
        op_id: Option<i64>,
        /// Undo only the latest operation for a specific ref name
        #[arg(long = "ref")]
        ref_name: Option<String>,
        /// Force undo even if the ref moved again after the target operation
        #[arg(long)]
        force: bool,
    },
    /// O(1) rewind a named Delta ref N steps back (accepts positional count or --steps)
    Rewind {
        target: String,
        /// Optional positional step count (e.g. `vepo rewind feat 2`)
        steps_pos: Option<usize>,
        #[arg(short, long)]
        steps: Option<usize>,
    },
    /// Drop a single semantic operation by (path, key) from a Delta
    #[command(hide = true)]
    Unrecord {
        target: String,
        path: String,
        key: String,
    },
    /// Zero-checkout read of a file in Base ⊕ Delta (supports --lines, --symbol, --outline, and --line-numbers / -N)
    Read {
        target: String,
        path: String,
        /// Optional 1-indexed inclusive line range (e.g. `-n 10:50` or `--lines 10-50`)
        #[arg(short = 'n', long)]
        lines: Option<String>,
        /// Read only a single symbol's source lines with line numbers
        #[arg(long)]
        symbol: Option<String>,
        /// Print a compact symbol outline (`L<start>-L<end>  <kind>  <signature>`)
        #[arg(long)]
        outline: bool,
        /// Prefix each output line with its 1-indexed line number (`<line>: <content>`)
        #[arg(short = 'N', long, alias = "number")]
        line_numbers: bool,
    },
    /// Zero-checkout parallel regex grep across Base ⊕ Delta (optionally scoped to paths or --def for symbol definitions)
    Grep {
        target: String,
        pattern: String,
        /// Optional file or directory path filters (e.g. `vepo grep d "foo" src/api/`)
        paths: Vec<String>,
        #[arg(short, long, default_value_t = 100)]
        max: usize,
        /// Search symbol definitions repo-wide via O(1) symbol index
        #[arg(long)]
        def: bool,
        /// Show line numbers (always enabled; accepted for POSIX grep/rg compatibility)
        #[arg(short = 'n', long = "line-number")]
        _line_number: bool,
    },
    /// Zero-checkout Tree-sitter symbol outline of a file in Base ⊕ Delta
    Symbols { target: String, path: String },
    /// Zero-checkout file listing of Base ⊕ Delta (or any Git rev like HEAD), optionally under a directory
    Ls {
        target: String,
        /// Optional directory prefix filter (e.g. `src/api`)
        path: Option<String>,
    },
    /// Zero-checkout file edit (auto-lifted into Tier-1 commutative ops; supports `--batch <file|->`)
    Edit {
        target: String,
        path: Option<String>,
        #[arg(long)]
        file: Option<PathBuf>,
        #[arg(long)]
        stdin: bool,
        /// Targeted find-and-replace: exact text to replace in the current virtual file
        #[arg(long, allow_hyphen_values = true)]
        replace: Option<String>,
        /// Replacement text (used with --replace)
        #[arg(long = "with", allow_hyphen_values = true)]
        with_text: Option<String>,
        /// Replace all occurrences (default: require unique match)
        #[arg(long)]
        all: bool,
        /// Apply a JSON array of edits (`-` for stdin or path to JSON file) as one atomic Delta revision
        #[arg(long, allow_hyphen_values = true)]
        batch: Option<String>,
        #[arg(short, long, default_value = "direct edit")]
        message: String,
    },
    /// Zero-checkout file delete (marks file deleted in Delta without touching host disk)
    Rm {
        target: String,
        path: String,
        #[arg(short, long, default_value = "delete file")]
        message: String,
    },
    /// First-class zero-checkout file rename/move (edits from other Deltas automatically follow the rename!)
    Mv {
        target: String,
        from: String,
        to: String,
        #[arg(short, long, default_value = "rename file")]
        message: String,
    },
    /// Symbol-level PR splitting: extract specific `path::key` ops from a Delta into a new Delta
    #[command(hide = true)]
    Split {
        target: String,
        #[arg(long)]
        into: String,
        #[arg(long = "op", required = true)]
        ops: Vec<String>,
    },
    /// Bidirectional IDE mode: mount a live slot, open your editor, and auto-lift manual saves back into the Delta
    #[command(hide = true)]
    Open {
        target: String,
        #[arg(long, default_value = "code")]
        editor: String,
        #[arg(long, default_value_t = 250)]
        poll_ms: u64,
    },
    /// Inspect lifted operations and unified diff for a Delta
    Diff {
        target: String,
        /// Optional file or directory path filters
        paths: Vec<String>,
        #[arg(long)]
        ops_only: bool,
        /// Show compact per-file summary stats without full unified diff hunks
        #[arg(long)]
        stat: bool,
        /// Show per-parent integration review (retained/altered/dropped edits on multi-parent Deltas)
        #[arg(long)]
        integration: bool,
        /// Materialize changed files (base vs delta) into temp dirs and launch an external diff tool (e.g. `iseediff` or `"diff -ru"`)
        #[arg(long)]
        tool: Option<String>,
    },
    /// Algebraically compose N Deltas into a new Delta (with first-class Conflicts)
    Compose {
        /// Two or more Delta names or IDs to compose
        #[arg(required = true)]
        deltas: Vec<String>,
        /// Store the composed Delta under this ref name
        #[arg(long = "as")]
        as_ref: Option<String>,
        /// Automatically drop conflicts on regenerable lockfiles (pnpm-lock.yaml, Cargo.lock, etc.)
        #[arg(long)]
        drop_lockfile_conflicts: bool,
        /// Exit with code 2 when the composed Delta contains any unresolved conflicts
        #[arg(long)]
        fail_on_conflict: bool,
    },
    /// Inspect first-class conflicts on a Delta (human-readable by default, or `--json`)
    Conflicts {
        target: String,
        /// Output raw JSON conflict objects
        #[arg(long)]
        json: bool,
    },
    /// Resolve a first-class conflict on a Delta by choosing side index (0, 1, ...) or --drop
    Resolve {
        /// Delta name or ID containing the conflict
        target: String,
        /// Full or short conflict ID (from `vepo conflicts <target>`)
        conflict_id: String,
        /// Keep the operations from this 0-based side index
        #[arg(long)]
        side: Option<usize>,
        /// Drop all competing operations on this conflict
        #[arg(long)]
        drop: bool,
    },
    /// Execute a command inside an isolated ephemeral Virtual Checkout with Split-Plane Write-Back
    Run {
        target: String,
        /// Backend: auto | mac-skeleton | linux-overlay | mac-vm | remote | plugin:<cmd>
        #[arg(long, default_value = "auto")]
        backend: String,
        /// Explicit Lima VM name (required with `--backend mac-vm`)
        #[arg(long)]
        vm: Option<String>,
        /// SSH target `user@host` (with `--backend remote`)
        #[arg(long)]
        remote_host: Option<String>,
        /// Repository path on the remote SSH host (with `--backend remote`)
        #[arg(long)]
        remote_repo: Option<String>,
        /// Run Linux overlay mount via `sudo` (when unprivileged userns is disabled)
        #[arg(long)]
        sudo: bool,
        /// Isolate command from outbound network (macOS Seatbelt loopback-only; Linux `unshare -n`)
        #[arg(long)]
        net_isolate: bool,
        /// Disable OS sandbox (macOS Seatbelt) for this command
        #[arg(long)]
        no_sandbox: bool,
        /// Subpath(s) to enforce read-only inside the sandbox (e.g. `--readonly tests`)
        #[arg(long)]
        readonly: Vec<String>,
        /// Project an explicit `.env` file into the virtual checkout only
        #[arg(long)]
        env_file: Option<PathBuf>,
        /// Shell hook executed after mounting the slot (receives `$VEPO_MOUNT_PATH`)
        #[arg(long)]
        on_mount: Option<String>,
        /// Shell hook executed before unmounting the slot
        #[arg(long)]
        on_teardown: Option<String>,
        /// Skip lifting source writes back into the Delta (read-only verification mode)
        #[arg(long)]
        no_capture: bool,
        /// With `--no-capture`, still persist cacheable build artifacts (`dist/`, `*.tsbuildinfo`) for reuse
        #[arg(long)]
        keep_artifacts: bool,
        /// Clone `node_modules/.pnpm` writable inside the slot (for `pnpm add` / lockfile updates)
        #[arg(long)]
        writable_deps: bool,
        /// Allocate/inherit an interactive PTY so `isatty(1)` is true (for watch modes, TUIs, colored prompts)
        #[arg(long)]
        pty: bool,
        /// Optional path to write the structured JSON runtime manifest (also exposed via $VEPO_MANIFEST)
        #[arg(long)]
        manifest: Option<PathBuf>,
        #[arg(last = true, required = true)]
        command: Vec<String>,
    },
    /// Run the repo's `check_cmd` (vepo.toml) in a Slot of a Delta without capturing writes; prints wall time, exits with the command's exit code
    Check {
        /// Delta (or Git rev) to check; defaults to `$VEPO_DELTA`, `$VEPO_TASK`, or the current leased Slot's Delta
        delta: Option<String>,
        /// Extra arguments appended to `check_cmd`
        #[arg(last = true)]
        args: Vec<String>,
    },
    /// Pin a bidirectional live mount for VS Code / Cursor / Zed / Neovim (auto-lifts saves & syncs agent edits)
    Mount {
        target: String,
        /// Optional custom symlink path (defaults to `.vepo/mounts/<target>`)
        #[arg(long)]
        path: Option<PathBuf>,
        /// Delta poll interval in milliseconds
        #[arg(long, default_value_t = 150)]
        poll_ms: u64,
        /// Mount backend: `auto`, `mac-skeleton`, or `mac-fskit` (macOS 15.4+ zero-copy VFS)
        #[arg(long, default_value = "auto")]
        backend: String,
        /// Run the live mount daemon in the background and return immediately once ready
        #[arg(long)]
        daemon: bool,
        /// Switch an already-running mount (`<target>`) in-place to a different Delta without reopening your IDE
        #[arg(long, value_name = "NEW_DELTA")]
        switch: Option<String>,
    },
    /// Cleanly unmount a pinned `vepo mount <target>` session and release its slot
    Unmount { target: String },
    /// Inspect and control macOS 15.4+ FSKit zero-copy VFS mounts (`vepo fskit status|ls|switch`)
    #[command(hide = true)]
    Fskit {
        #[command(subcommand)]
        sub: FskitCmd,
    },
    /// Manage leased warm execution slots (`vepo lease start|checkpoint|end|ls`) for sub-15ms repeated runs
    #[command(hide = true)]
    Lease {
        #[command(subcommand)]
        sub: LeaseCmd,
    },
    /// Harness-agnostic warm workspace slot primitive (`vepo slot create|sync|remove|path|ls`) for Codex, Claude Code, and scripts
    Slot {
        #[command(subcommand)]
        sub: SlotCmd,
    },
    /// One-command zero-workflow-change setup for Codex, Claude Code, Cursor, Windsurf, Zed, T3 Code, VS Code, OpenCode, Gemini CLI, and Git AST merge-driver
    Setup {
        /// Target: `codex`, `codex-app`, `claude`, `t3code`, `cursor`, `windsurf`, `zed`, `vscode`, `opencode`, `gemini`, `rg`, `merge-driver`, or `all`
        target: String,
        /// Install globally in `$HOME` where supported instead of repo-local
        #[arg(long)]
        global: bool,
        /// Custom directory for the transparent `codex` or `rg` shim (default: `~/.local/bin`)
        #[arg(long)]
        shim_dir: Option<PathBuf>,
        /// Skip installing the transparent `codex` CLI shim (hooks only)
        #[arg(long)]
        no_shim: bool,
        /// Remove vepo hooks / shim / merge-driver entries
        #[arg(long)]
        uninstall: bool,
    },
    /// Fast, idempotent hydration of a GUI-created cold Git worktree (`node_modules`, `dist/`, `vepo.toml` `sync_files`) from the main checkout
    Hydrate {
        /// Main repository root to hydrate from (auto-detected via `git rev-parse --git-common-dir` if omitted)
        #[arg(long)]
        from: Option<PathBuf>,
        /// Target worktree directory to hydrate (defaults to current working directory / `-C`)
        #[arg(long)]
        target: Option<PathBuf>,
        /// Clone `node_modules/.pnpm` writable instead of symlinking
        #[arg(long)]
        writable_deps: bool,
        /// Re-hydrate existing `node_modules` / `dist/` / `sync_files`
        #[arg(long)]
        force: bool,
    },
    /// Run a long-lived dev server in a Virtual Checkout, live-syncing source edits AND dependency changes into it
    Serve {
        target: String,
        #[arg(long)]
        port: Option<u16>,
        #[arg(long, default_value_t = 100)]
        poll_ms: u64,
        #[arg(last = true)]
        command: Vec<String>,
    },
    /// One-command human handoff preview: prints diff/status summary, launches `preview_cmd` (or `-- <cmd>`), live-syncs edits, and shows accept/discard commands
    Try {
        target: String,
        #[arg(long)]
        port: Option<u16>,
        #[arg(long, default_value_t = 100)]
        poll_ms: u64,
        #[arg(last = true)]
        command: Vec<String>,
    },
    /// Apply a Delta's changes onto the current working tree as clean unstaged edits (for local IDE debugging)
    #[command(hide = true)]
    Apply {
        target: String,
        /// Overwrite dirty working-tree files that collide with the Delta
        #[arg(long)]
        force: bool,
    },
    /// Re-anchor a Delta onto a newer Git commit (e.g. HEAD after `main` advances)
    ///
    /// Refuses when the Delta's base is ahead of, diverged from or unrelated to `--onto`:
    /// re-anchoring would drop commits the Delta is built on and turn its edits into conflicts.
    Rebase {
        target: String,
        #[arg(long, default_value = "HEAD")]
        onto: String,
        /// Re-anchor even when the base is not behind `--onto` (commits only in the base are
        /// dropped; edits that depend on them become conflicts, recoverable with `vepo undo`)
        #[arg(long)]
        force: bool,
    },
    /// Speculative Multi-Agent Verifier: compose Δ1 ⊕ Δ2 ... and run a test command in a Virtual Checkout
    Verify {
        #[arg(required = true)]
        deltas: Vec<String>,
        /// Verification mode: standard | counterfactual
        #[arg(long, default_value = "standard")]
        mode: String,
        /// Named verification policy from `vepo.toml` (`[verify.<name>]`)
        #[arg(long)]
        policy: Option<String>,
        /// Explicit test path filters for counterfactual split
        #[arg(long)]
        test_paths: Vec<String>,
        /// Explicit test op IDs (`path::key`) for counterfactual split
        #[arg(long)]
        test_ops: Vec<String>,
        /// Explicit target regression test IDs for counterfactual verification
        #[arg(long)]
        test_ids: Vec<String>,
        /// Op IDs or keys to ablate in counterfactual mode
        #[arg(long)]
        ablate: Vec<String>,
        /// Ablate every implementation op (when >=2 distinct ops)
        #[arg(long)]
        ablate_all: bool,
        /// Opt into exit-code-only counterfactual checks when runner has no structured parser
        #[arg(long)]
        allow_opaque_exit_code: bool,
        /// Emit structured Verdict / CounterfactualMatrix JSON
        #[arg(long)]
        json: bool,
        /// Backend: auto | mac-skeleton | linux-overlay | mac-vm | remote | plugin:<cmd>
        #[arg(long, default_value = "auto")]
        backend: String,
        /// Lima VM instance name when using `--backend mac-vm`
        #[arg(long)]
        vm: Option<String>,
        /// Optional path to write the structured JSON runtime manifest (also exposed via $VEPO_MANIFEST)
        #[arg(long)]
        manifest: Option<PathBuf>,
        #[arg(last = true)]
        command: Vec<String>,
    },
    /// Compare competing candidate Deltas (optionally cross-testing each other's tests) (§3.5)
    Compare {
        #[arg(required = true)]
        deltas: Vec<String>,
        /// Cross-test each candidate's test edits against base and all other candidates
        #[arg(long)]
        cross_test: bool,
        /// Optional third Delta supplying the regression test(s)
        #[arg(long)]
        test_from: Option<String>,
        /// Named verification policy from `vepo.toml`
        #[arg(long)]
        policy: Option<String>,
        #[arg(long)]
        json: bool,
        #[arg(last = true)]
        command: Vec<String>,
    },
    /// Manage recorded assumptions (`list`, `drop`, `ack`) (§3.4)
    Assumptions {
        #[command(subcommand)]
        action: AssumptionsCmd,
    },
    /// Retrieve persisted bounded logs emitted by `run`, `verify`, `compare`, or `queue` (§3.4)
    Logs {
        log_id: String,
        #[arg(long, default_value_t = 0)]
        offset: usize,
        #[arg(long, default_value_t = 65536)]
        limit: usize,
        #[arg(long, default_value = "combined")]
        stream: String,
        #[arg(long)]
        json: bool,
    },
    /// Redo the last undone ref operation (§3.4)
    Redo { target: String },
    /// Replay a scoped search across retained Delta ancestry (§3.4)
    HistoryQuery {
        target: String,
        #[arg(long)]
        grep: String,
        #[arg(long)]
        fixed: bool,
        #[arg(long)]
        json: bool,
    },
    /// Export a Delta to a real Git branch without touching the working tree; optionally push it and open a pull request
    #[command(
        after_help = "Opening a pull request from a Slot (no Git writes in the Slot):\n  vepo export <delta> --pr --title \"Fix X\" --body-file body.md\nThe branch (default `vepo/<delta>`) is written, pushed and a PR opened on the host. Re-running after more edits fast-forwards the branch and reports the existing PR."
    )]
    Export {
        target: String,
        /// Branch to write (defaults to `vepo/<delta name>` when `--push` or `--pr` is given)
        #[arg(short, long)]
        branch: Option<String>,
        /// Commit message (defaults to Delta provenance message + Vepo trailers)
        #[arg(short, long)]
        message: Option<String>,
        /// Append a fast-forward follow-up commit on top of an existing branch tip (no force-push). Implied by `--push`/`--pr` unless `--force`.
        #[arg(long)]
        append: bool,
        /// Additional Git parent commit/ref to include, creating a 2-parent merge commit (e.g. `--merge-parent origin/master`). Adds ancestry only. Integrate the other parent's changes before exporting.
        #[arg(long)]
        merge_parent: Option<String>,
        #[arg(long)]
        force: bool,
        /// Push the exported branch to the Git remote immediately after exporting
        #[arg(long)]
        push: bool,
        /// Git remote name used with `--push` (defaults to `origin`)
        #[arg(long, default_value = "origin")]
        remote: String,
        /// Open a GitHub pull request for the pushed branch with `gh` (implies `--push`)
        #[arg(long)]
        pr: bool,
        /// Pull request title (defaults to the first line of the commit message)
        #[arg(long)]
        title: Option<String>,
        /// Pull request body (defaults to the rest of the commit message without Vepo trailers)
        #[arg(long, conflicts_with = "body_file")]
        body: Option<String>,
        /// Read the pull request body from a file (`-` for stdin)
        #[arg(long)]
        body_file: Option<String>,
        /// Pull request base branch (defaults to the repository's default branch)
        #[arg(long)]
        base: Option<String>,
        /// Open the pull request as a draft
        #[arg(long)]
        draft: bool,
        /// Print the result as JSON: {branch, commit, pushed, remote, pr_url}
        #[arg(long)]
        json: bool,
    },
    /// One-shot land: export a clean Delta and fast-forward the current Git branch
    Land {
        target: String,
        /// Commit message (defaults to Delta provenance message + Vepo trailers)
        #[arg(short, long)]
        message: Option<String>,
        /// Delete the named Delta ref after landing
        #[arg(long)]
        delete: bool,
        /// Require a valid matching Verdict before landing (§3.6)
        #[arg(long)]
        require_verified: bool,
        /// Named verification policy from `vepo.toml`
        #[arg(long)]
        policy: Option<String>,
        /// Explicit verification command to match against recorded verdicts
        #[arg(long)]
        verify_cmd: Option<String>,
        /// Explicit Verdict ID to validate against reuse rules
        #[arg(long)]
        verdict: Option<String>,
        /// Expected host HEAD commit OID (enables triple-pinned CAS)
        #[arg(long)]
        expected_head: Option<String>,
        /// Expected host symbolic branch name (e.g. `main` or `refs/heads/main`)
        #[arg(long)]
        expected_branch: Option<String>,
        /// Also commit new files that were only captured from a Slot's disk (never written with
        /// a vepo command, nor staged or committed with Git in the Slot). Without it, `land`
        /// asks on a terminal and refuses otherwise.
        #[arg(long, visible_alias = "yes")]
        include_new: bool,
        /// Emit structured JSON output
        #[arg(long)]
        json: bool,
    },
    /// Speculative multi-Delta land queue: compose, verify exact candidate tree against pinned HEAD, bisect incompatibilities, and optionally land
    Queue {
        #[arg(required = true)]
        deltas: Vec<String>,
        /// Verification shell command (e.g. `pnpm test` or `cargo test`) run against candidate composed trees
        #[arg(long)]
        verify: Option<String>,
        /// Land the exact verified candidate tree onto current HEAD if HEAD has not moved
        #[arg(long)]
        land: bool,
        /// Delete landed Delta refs after landing
        #[arg(long)]
        delete: bool,
        /// Automatically rebase any queued Delta whose base is strictly behind pinned HEAD before
        /// composing (a base ahead of, diverged from or unrelated to HEAD is reported as failed, not rebased)
        #[arg(long)]
        auto_rebase: bool,
        /// Automatically drop conflicts when all composed conflicts are on regenerable lockfiles
        #[arg(long)]
        regen_lockfiles: bool,
        #[arg(short, long, default_value = "Land verified queue from vepo")]
        message: String,
        /// Output structured JSON report
        #[arg(long)]
        json: bool,
        /// Refuse partial accept (fail with exit code 3 and do not land if any delta fails or is incompatible)
        #[arg(long)]
        strict: bool,
        /// Optional trailing verification command (`-- <cmd>...`), equivalent to `--verify "<cmd>"`
        #[arg(last = true)]
        command: Vec<String>,
    },
    /// Summarize local usage, run overhead, lifting coverage, and failures
    Stats {
        /// Time window (e.g. `24h`, `7d`, `30d`); default `7d`
        #[arg(long)]
        since: Option<String>,
        /// Include all recorded events regardless of age
        #[arg(long)]
        all: bool,
        /// Emit a single JSON object with a `schema` field
        #[arg(long)]
        json: bool,
        /// Compare p50 and p95 per operation for two build SHAs side by side
        #[arg(long, num_args = 2, value_names = ["SHA_A", "SHA_B"])]
        compare: Option<Vec<String>>,
        /// Filter to a specific build SHA prefix (`<sha>`, `<sha>-dirty`, `<sha>-clean`, or `current`)
        #[arg(long, value_name = "SHA|current")]
        build: Option<String>,
    },
    /// Start the `vepo` MCP server over stdio
    Mcp,
    /// Git / jj / Worktrunk semantic 3-way merge driver (`vepo merge-driver %O %A %B %P`)
    MergeDriver {
        /// Base (common ancestor) file path (%O)
        base: PathBuf,
        /// Ours (current) file path (%A) — overwritten in place unless --output is set
        ours: PathBuf,
        /// Theirs (other) file path (%B)
        theirs: PathBuf,
        /// Logical repository path for language detection (%P)
        path: Option<String>,
        /// Optional output file path (for `jj` merge tool `$output`; defaults to overwriting `ours`)
        #[arg(short, long)]
        output: Option<PathBuf>,
    },
    /// Repoint the managed User Primary Workspace to a line of work in-place (§3.3)
    Switch {
        /// Target ref name (omitted when `--detached` is used)
        target: Option<String>,
        /// Switch to an immutable Delta ID in detached mode
        #[arg(long)]
        detached: Option<String>,
        /// Create the target ref if it does not exist
        #[arg(long)]
        create: bool,
        /// Save dirty edits from a detached workspace into this ref before switching
        #[arg(long)]
        save_as: Option<String>,
        /// Emit structured SwitchResult JSON
        #[arg(long)]
        json: bool,
    },
    /// Inspect, recover, or stop managed workspaces (§3.3)
    Workspace {
        #[command(subcommand)]
        action: WorkspaceCmd,
    },
    /// Show all subcommands grouped by category, including power-user commands
    HelpAll,
    /// Build the grep trigram index for a base commit (spawned in the background by `vepo grep`)
    #[command(name = "__build-index", hide = true)]
    BuildIndex { base: String },
}

#[allow(clippy::too_many_arguments)]
/// Resolve the execution projector and return `(projector, supports_streaming)`.
fn select_projector(
    repo_root: &Path,
    base_oid: &str,
    choice: &str,
    cfg: &VepoConfig,
    vm_name: Option<&str>,
    remote_host: Option<&str>,
    remote_repo: Option<&str>,
    sudo: bool,
    net_isolate: bool,
) -> Result<(Box<dyn Projector + Send + Sync>, bool)> {
    let effective = if choice == "auto" {
        cfg.backend.as_str()
    } else {
        choice
    };

    if let Some(plugin_cmd) = effective.strip_prefix("plugin:") {
        if plugin_cmd.trim().is_empty() {
            bail!("--backend plugin:<cmd> requires a non-empty command");
        }
        return Ok((
            Box::new(PluginProjector::new(repo_root, base_oid, plugin_cmd)),
            false,
        ));
    }

    match effective {
        "linux-overlay" => Ok((
            Box::new(LinuxOverlayProjector::new(
                repo_root,
                base_oid,
                sudo,
                net_isolate,
            )),
            true,
        )),
        "mac-skeleton" => Ok((
            Box::new(MacWarmSkeletonProjector::new(repo_root, base_oid)),
            true,
        )),
        "mac-fskit" => Ok((Box::new(MacFSKitProjector::new(repo_root)), false)),
        "mac-vm" => {
            let vm = vm_name
                .map(str::to_string)
                .context("`--backend mac-vm` requires an explicit `--vm <name>` (never auto-selects unrelated VMs)")?;
            Ok((Box::new(MacMicroVMProjector::new(repo_root, vm)), false))
        }
        "remote" => {
            let host = remote_host
                .map(str::to_string)
                .or_else(|| cfg.remote.host.clone())
                .context("pass --remote-host <user@host> or set [remote].host in vepo.toml")?;
            let rrepo = remote_repo
                .map(str::to_string)
                .or_else(|| cfg.remote.repo.clone())
                .context("pass --remote-repo <path> or set [remote].repo in vepo.toml")?;
            Ok((
                Box::new(RemoteOverlayProjector::new(host, rrepo, sudo)),
                false,
            ))
        }
        "auto" => {
            if cfg!(target_os = "linux") {
                Ok((
                    Box::new(LinuxOverlayProjector::new(
                        repo_root,
                        base_oid,
                        sudo,
                        net_isolate,
                    )),
                    true,
                ))
            } else {
                // Never auto-select an arbitrary running Lima VM on macOS (prevents cross-project VM hijack & lost output).
                Ok((
                    Box::new(MacWarmSkeletonProjector::new(repo_root, base_oid)),
                    true,
                ))
            }
        }
        other => bail!(
            "unknown backend `{other}` (expected auto, mac-skeleton, mac-fskit, linux-overlay, mac-vm, remote, or plugin:<cmd>)"
        ),
    }
}

enum ReadCas {
    Store(VepoStore),
    Standalone(vepo_core::CasStore),
}

impl ReadCas {
    fn cas(&self) -> &vepo_core::CasStore {
        match self {
            Self::Store(s) => s.cas(),
            Self::Standalone(c) => c,
        }
    }
}

// Resolve a read-only target as either a vepo Delta ref/ID OR a Git revision (e.g. `HEAD`, branch, SHA),
// working even in repositories that have not run `vepo init`. Uses the shared `vepo_git::read_target`
// resolver so CLI and MCP always agree on `HEAD` precedence.
fn resolve_read_target(repo_root: &Path, target: &str) -> Result<(ReadCas, vepo_core::Delta)> {
    let store_opt = VepoStore::open_readonly(repo_root).ok();
    match vepo_git::read_target::resolve_read_target(repo_root, store_opt.as_ref(), target) {
        Ok(vepo_git::read_target::ResolvedReadTarget::GitCommit(oid)) => {
            let cas = vepo_core::CasStore::open_readonly(std::env::temp_dir().join("vepo-ro-cas"));
            let d = vepo_core::Delta::new(
                vec![],
                BaseRef {
                    repo_root: repo_root.display().to_string(),
                    git_oid: oid,
                },
                vec![],
                vec![],
                Provenance::new("git-ro", format!("read-only git rev {target}")),
            );
            Ok((ReadCas::Standalone(cas), d))
        }
        Ok(vepo_git::read_target::ResolvedReadTarget::Delta(d)) => {
            let store = match store_opt {
                Some(s) => s,
                None => VepoStore::open_readonly(repo_root)?,
            };
            Ok((ReadCas::Store(store), d))
        }
        Err(msg) => bail!("{msg}"),
    }
}

fn read_git_user_from_config(cfg_path: &Path) -> (Option<String>, Option<String>) {
    let Ok(raw) = fs::read_to_string(cfg_path) else {
        return (None, None);
    };
    let mut in_user = false;
    let mut name = None;
    let mut email = None;
    for line in raw.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') || trimmed.starts_with(';') {
            continue;
        }
        if trimmed.starts_with('[') && trimmed.ends_with(']') {
            let section = trimmed[1..trimmed.len() - 1].trim();
            in_user = section.eq_ignore_ascii_case("user");
            continue;
        }
        if in_user {
            if let Some((k, v)) = trimmed.split_once('=') {
                let key = k.trim();
                let val = v.trim().trim_matches('"').to_string();
                if val.is_empty() {
                    continue;
                }
                if key.eq_ignore_ascii_case("name") && name.is_none() {
                    name = Some(val);
                } else if key.eq_ignore_ascii_case("email") && email.is_none() {
                    email = Some(val);
                }
            }
        }
    }
    (name, email)
}

fn resolve_git_common_dir(repo_root: &Path) -> Option<PathBuf> {
    let dot_git = repo_root.join(".git");
    if dot_git.is_dir() {
        return Some(dot_git);
    }
    if dot_git.is_file() {
        let raw = fs::read_to_string(&dot_git).ok()?;
        let rest = raw.lines().next()?.trim().strip_prefix("gitdir:")?.trim();
        let gd = Path::new(rest);
        let git_dir = if gd.is_absolute() {
            gd.to_path_buf()
        } else {
            repo_root.join(gd)
        };
        if let Ok(cd) = fs::read_to_string(git_dir.join("commondir")) {
            let c = cd.trim();
            if !c.is_empty() {
                let cp = Path::new(c);
                return Some(if cp.is_absolute() {
                    cp.to_path_buf()
                } else {
                    git_dir.join(cp)
                });
            }
        }
        return Some(git_dir);
    }
    None
}

fn resolve_git_identity(repo_root: &Path) -> (String, String) {
    let mut name = std::env::var("GIT_COMMITTER_NAME")
        .ok()
        .or_else(|| std::env::var("GIT_AUTHOR_NAME").ok())
        .filter(|s| !s.trim().is_empty());
    let mut email = std::env::var("GIT_COMMITTER_EMAIL")
        .ok()
        .or_else(|| std::env::var("GIT_AUTHOR_EMAIL").ok())
        .filter(|s| !s.trim().is_empty());
    if name.is_none() || email.is_none() {
        if let Some(common_dir) = resolve_git_common_dir(repo_root) {
            let (rn, re) = read_git_user_from_config(&common_dir.join("config"));
            if name.is_none() {
                name = rn;
            }
            if email.is_none() {
                email = re;
            }
        }
    }
    if name.is_none() || email.is_none() {
        // Honor `GIT_CONFIG_GLOBAL` like git itself does; fall back to `~/.gitconfig`.
        let global = std::env::var_os("GIT_CONFIG_GLOBAL")
            .map(PathBuf::from)
            .or_else(|| std::env::var_os("HOME").map(|h| PathBuf::from(h).join(".gitconfig")));
        if let Some(global) = global {
            let (gn, ge) = read_git_user_from_config(&global);
            if name.is_none() {
                name = gn;
            }
            if email.is_none() {
                email = ge;
            }
        }
    }
    let clean = |s: String| s.replace(['\n', '\r', '<', '>'], " ");
    (
        clean(name.unwrap_or_else(|| "vepo".to_string())),
        clean(email.unwrap_or_else(|| "vepo@local".to_string())),
    )
}

fn fast_import_quote_path(path: &str) -> String {
    if !path.starts_with('"')
        && !path
            .bytes()
            .any(|b| matches!(b, b'"' | b'\\' | b'\n' | b'\r' | b'\t'))
    {
        return path.to_string();
    }
    let mut out = String::with_capacity(path.len() + 2);
    out.push('"');
    for ch in path.chars() {
        match ch {
            '\\' => out.push_str("\\\\"),
            '"' => out.push_str("\\\""),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

/// Fast 2-subprocess landing onto HEAD: creates the exact commit via a single `git fast-import`
/// stream and fast-forwards HEAD + working tree via `git merge --ff-only <oid>`, cleaning up the
/// temporary ref directly in pure Rust. Falls back to `export_to_branch` if `fast-import` fails.
fn fast_land_onto_head(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    commit_msg: &str,
) -> Result<String> {
    use std::io::Write;
    use std::process::{Command, Stdio};

    let tmp_ref_suffix = format!("land-tmp-{}", std::process::id());
    let tmp_ref = format!("refs/vepo/{tmp_ref_suffix}");
    let (name, email) = resolve_git_identity(repo_root);
    let ts = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs();

    // Fast path: build the commit in-process, then a single `git merge --ff-only` updates
    // HEAD, the index and the working tree (and refuses to overwrite local changes).
    if let Ok(oid) = vepo_git::write_commit_in_process(
        repo_root, view, base_oid, &name, &email, ts as i64, commit_msg,
    ) {
        let merge_out = Command::new("git")
            .arg("-C")
            .arg(repo_root)
            .args(["merge", "--ff-only", "--quiet", &oid])
            .output()?;
        if !merge_out.status.success() {
            let stderr = String::from_utf8_lossy(&merge_out.stderr);
            if stderr.contains("would be overwritten") {
                bail!(
                    "working tree has local changes or untracked files on paths this delta touches; commit, stash or move them before `vepo land`:\n{}",
                    stderr.trim()
                );
            }
            bail!("failed to fast-forward HEAD: {}", stderr.trim());
        }
        return Ok(oid);
    }

    let mut stream: Vec<u8> = Vec::with_capacity(4096);
    writeln!(stream, "commit {tmp_ref}")?;
    writeln!(stream, "mark :1")?;
    writeln!(stream, "author {name} <{email}> {ts} +0000")?;
    writeln!(stream, "committer {name} <{email}> {ts} +0000")?;
    writeln!(stream, "data {}", commit_msg.len())?;
    stream.extend_from_slice(commit_msg.as_bytes());
    stream.push(b'\n');
    writeln!(stream, "from {base_oid}")?;

    for rel_path in view.touched_paths() {
        let qpath = fast_import_quote_path(&rel_path);
        if let Some(sym_target) = view.symlink_target(&rel_path) {
            let b = sym_target.as_bytes();
            writeln!(stream, "M 120000 inline {qpath}")?;
            writeln!(stream, "data {}", b.len())?;
            stream.extend_from_slice(b);
            stream.push(b'\n');
            continue;
        }
        match view.read_file(&rel_path)? {
            None => {
                writeln!(stream, "D {qpath}")?;
            }
            Some((bytes, executable)) => {
                let mode = if executable { "100755" } else { "100644" };
                writeln!(stream, "M {mode} inline {qpath}")?;
                writeln!(stream, "data {}", bytes.len())?;
                stream.extend_from_slice(&bytes);
                stream.push(b'\n');
            }
        }
    }
    writeln!(stream, "get-mark :1")?;
    writeln!(stream, "done")?;

    let fi_res = (|| -> Result<String> {
        let mut child = Command::new("git")
            .arg("-C")
            .arg(repo_root)
            .args(["fast-import", "--quiet", "--force", "--done"])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()?;
        if let Some(mut stdin) = child.stdin.take() {
            stdin.write_all(&stream)?;
        }
        let out = child.wait_with_output()?;
        if !out.status.success() {
            bail!(
                "git fast-import failed: {}",
                String::from_utf8_lossy(&out.stderr).trim()
            );
        }
        let oid = String::from_utf8_lossy(&out.stdout).trim().to_string();
        if oid.len() != 40 || !oid.bytes().all(|b| b.is_ascii_hexdigit()) {
            bail!("unexpected fast-import commit oid: `{oid}`");
        }
        Ok(oid)
    })();

    let remove_tmp_ref = || {
        if let Some(common_dir) = resolve_git_common_dir(repo_root) {
            let _ = fs::remove_file(common_dir.join("refs").join("vepo").join(&tmp_ref_suffix));
        }
    };

    match fi_res {
        Ok(oid) => {
            let merge_out = Command::new("git")
                .arg("-C")
                .arg(repo_root)
                .args(["merge", "--ff-only", &oid])
                .output()?;
            remove_tmp_ref();
            if !merge_out.status.success() {
                bail!(
                    "failed to fast-forward HEAD: {}",
                    String::from_utf8_lossy(&merge_out.stderr).trim()
                );
            }
            Ok(oid)
        }
        Err(_) => {
            remove_tmp_ref();
            let tmp_branch = format!("vepo/land-tmp-{}", std::process::id());
            let oid = export_to_branch(repo_root, view, base_oid, &tmp_branch, commit_msg, true)?;
            let merge_out = Command::new("git")
                .arg("-C")
                .arg(repo_root)
                .args(["merge", "--ff-only", &tmp_branch])
                .output()?;
            let _ = Command::new("git")
                .arg("-C")
                .arg(repo_root)
                .args(["branch", "-D", &tmp_branch])
                .output();
            if !merge_out.status.success() {
                bail!(
                    "failed to fast-forward HEAD: {}",
                    String::from_utf8_lossy(&merge_out.stderr).trim()
                );
            }
            Ok(oid)
        }
    }
}

// Pairwise conflict radar across active Deltas sharing a base commit.
// Uses an O(N) inverted path index so disjoint Deltas do zero pair comparisons/compositions.
fn compute_conflict_radar(
    store: &VepoStore,
    loaded: &[(String, vepo_core::Delta)],
) -> Vec<serde_json::Value> {
    let mut path_index: std::collections::HashMap<String, Vec<usize>> =
        std::collections::HashMap::new();
    for (idx, (_, d)) in loaded.iter().enumerate() {
        let mut seen: std::collections::HashSet<&str> = std::collections::HashSet::new();
        for op in &d.ops {
            if seen.insert(op.path.as_str()) {
                path_index.entry(op.path.clone()).or_default().push(idx);
            }
        }
    }
    let mut candidate_pairs: std::collections::BTreeSet<(usize, usize)> =
        std::collections::BTreeSet::new();
    for indices in path_index.values() {
        if indices.len() < 2 {
            continue;
        }
        for a in 0..indices.len() {
            for b in (a + 1)..indices.len() {
                let i = indices[a];
                let j = indices[b];
                let pair = if i < j { (i, j) } else { (j, i) };
                candidate_pairs.insert(pair);
            }
        }
    }
    let mut warnings = Vec::new();
    for (i, j) in candidate_pairs {
        let (name_a, da) = &loaded[i];
        let (name_b, db) = &loaded[j];
        if da.id == db.id || da.base.git_oid != db.base.git_oid {
            continue;
        }
        if store.is_ancestor(&da.id, &db.id).unwrap_or(false)
            || store.is_ancestor(&db.id, &da.id).unwrap_or(false)
        {
            continue;
        }
        let lca = store
            .find_lca_id(&[da.id.clone(), db.id.clone()])
            .ok()
            .flatten()
            .and_then(|id| store.get_delta(&id).ok());
        let composed = vepo_core::compose_deltas_with_lca(&[da, db], lca.as_ref());
        let existing_ids: std::collections::HashSet<&str> = da
            .conflicts
            .iter()
            .chain(db.conflicts.iter())
            .map(|c| c.id.as_str())
            .collect();
        let new_confs: Vec<&vepo_core::Conflict> = composed
            .conflicts
            .iter()
            .filter(|c| !existing_ids.contains(c.id.as_str()))
            .collect();
        if !new_confs.is_empty() {
            let keys: Vec<String> = new_confs
                .iter()
                .map(|c| format!("{}::{}", c.path, c.key))
                .collect();
            warnings.push(serde_json::json!({
                "deltas": [name_a, name_b],
                "conflicts": new_confs.len(),
                "keys": keys,
            }));
        }
    }
    warnings
}

#[derive(Debug)]
struct CliExit {
    code: i32,
    outcome: vepo_core::events::Outcome,
}

impl CliExit {
    fn new(code: i32, outcome: vepo_core::events::Outcome) -> Self {
        Self { code, outcome }
    }
}

impl std::fmt::Display for CliExit {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "exit {}", self.code)
    }
}

impl std::error::Error for CliExit {}

fn command_kind_for(cmd: &Cmd) -> Option<vepo_core::events::CommandKind> {
    use vepo_core::events::CommandKind as C;
    Some(match cmd {
        Cmd::Init { .. } => C::Init,
        Cmd::New { .. } => C::New,
        Cmd::Fork { .. } => C::Fork,
        Cmd::Status { .. } => C::Status,
        Cmd::Doctor { .. } => C::Doctor,
        Cmd::Watch { .. } => C::Watch,
        Cmd::Top { .. } => C::Top,
        Cmd::List => C::List,
        Cmd::Drop { .. } => C::Drop,
        Cmd::Gc { .. } => C::Gc,
        // Hidden daily housekeeping child: not a user command, so no event per spawn.
        Cmd::CachePrune { .. } | Cmd::SeedTarget { .. } => return None,
        Cmd::Log { .. } => C::Log,
        Cmd::Op { .. } => C::Op,
        Cmd::Undo { .. } => C::Undo,
        Cmd::Rewind { .. } => C::Rewind,
        Cmd::Unrecord { .. } => C::Unrecord,
        Cmd::Read { .. } => C::Read,
        Cmd::Grep { .. } => C::Grep,
        Cmd::Symbols { .. } => C::Symbols,
        Cmd::Ls { .. } => C::Ls,
        Cmd::Edit { .. } => C::Edit,
        Cmd::Rm { .. } => C::Rm,
        Cmd::Mv { .. } => C::Mv,
        Cmd::Split { .. } => C::Split,
        Cmd::Open { .. } => C::Open,
        Cmd::Diff { .. } => C::Diff,
        Cmd::Compose { .. } => C::Compose,
        Cmd::Conflicts { .. } => C::Conflicts,
        Cmd::Resolve { .. } => C::Resolve,
        Cmd::Run { .. } | Cmd::Check { .. } => C::Run,
        Cmd::Mount { .. } => C::Mount,
        Cmd::Unmount { .. } => C::Unmount,
        Cmd::Fskit { .. } => C::Fskit,
        Cmd::Lease {
            sub: LeaseCmd::Start {
                foreground: true, ..
            },
        } => return None,
        Cmd::Lease { .. } => C::Lease,
        Cmd::Slot { .. } => C::Slot,
        Cmd::Setup { .. } => C::Setup,
        Cmd::Hydrate { .. } => C::Hydrate,
        Cmd::Serve { .. } => C::Serve,
        Cmd::Try { .. } => C::Try,
        Cmd::Apply { .. } => C::Apply,
        Cmd::Rebase { .. } => C::Rebase,
        Cmd::Verify { .. } => C::Verify,
        Cmd::Export { .. } => C::Export,
        Cmd::Land { .. } => C::Land,
        Cmd::Queue { .. } => C::Queue,
        Cmd::MergeDriver { .. } => C::MergeDriver,
        Cmd::BuildIndex { .. }
        | Cmd::Mcp
        | Cmd::HelpAll
        | Cmd::Stats { .. }
        | Cmd::Switch { .. }
        | Cmd::Workspace { .. }
        | Cmd::Compare { .. }
        | Cmd::Assumptions { .. }
        | Cmd::Logs { .. }
        | Cmd::Redo { .. }
        | Cmd::HistoryQuery { .. } => return None,
    })
}

fn main() -> Result<()> {
    vepo_core::set_build_info(vepo_core::BuildInfo {
        sha: env!("VEPO_GIT_SHA"),
        dirty: env!("VEPO_GIT_DIRTY") == "true",
    });
    #[cfg(unix)]
    unsafe {
        libc::signal(libc::SIGPIPE, libc::SIG_DFL);
    }
    // Multicall fast path: when invoked via a symlink named `rg` (`vepo setup rg`),
    // bypass clap/store initialization and serve indexed queries directly over `VEPO_LEASE_SOCK`
    // (or fail-open `execvp` real `rg`).
    if let Some(arg0) = std::env::args_os().next() {
        if Path::new(&arg0).file_name().and_then(|s| s.to_str()) == Some("rg") {
            rg_shim::exec_or_run();
        }
    }
    {
        if std::env::args_os().nth(1).as_deref()
            == Some(std::ffi::OsStr::new(serve_proc::WATCHDOG_ARG))
        {
            serve_proc::run_watchdog();
        }
    }
    let t0 = std::time::Instant::now();
    let trace_args: Option<Vec<String>> = if vepo_core::trace::is_enabled() {
        Some(
            std::env::args_os()
                .skip(1)
                .map(|a| a.to_string_lossy().into_owned())
                .collect(),
        )
    } else {
        None
    };
    let cli = Cli::parse();
    let cmd_kind = command_kind_for(&cli.cmd);
    let is_mcp = matches!(cli.cmd, Cmd::Mcp);
    let op_id = vepo_core::events::new_op_id();
    let repo_root = match cli.repo.clone() {
        Some(p) => fs::canonicalize(&p).unwrap_or(p),
        None => {
            let cwd = std::env::current_dir()?;
            find_repo_root_from_slot_path(&cwd)
                .or_else(|| workspace_mgr::host_repo_for_primary_workspace(&cwd))
                .or_else(|| discover_repo_root(&cwd))
                .unwrap_or(cwd)
        }
    };

    // Cheap: reads one env var and returns unless this process holds a live lease.
    // `vepo mcp` reports itself as the `mcp` surface from `serve_stdio`.
    // Host-side commands (`slot`, `stats`, `setup`, `gc`, ...) legitimately run from the primary
    // checkout and never count; see `slot_guidance::HOST_SIDE_COMMANDS`.
    if !is_mcp && !is_host_side_cmd(&cli.cmd) {
        vepo_project::slot_guidance::observe_process(
            vepo_project::slot_guidance::BypassSurface::Cli,
            Some(&repo_root),
            Some(&op_id),
        );
    }
    let res = run_cli(cli, repo_root.clone(), &op_id);
    let duration_us = t0.elapsed().as_micros() as u64;
    match res {
        Ok(()) => {
            if let Some(kind) = cmd_kind {
                vepo_core::events::record_command(
                    Some(&repo_root),
                    &op_id,
                    kind,
                    vepo_core::events::Outcome::Ok,
                    duration_us,
                );
            }
            if !is_mcp {
                if let Some(args) = &trace_args {
                    vepo_core::trace::record_cli(
                        Some(&repo_root),
                        args,
                        cmd_kind.map(|k| k.as_str()),
                        0,
                        Some("ok"),
                        duration_us,
                    );
                }
            }
            Ok(())
        }
        Err(e) => {
            if let Some(exit) = e.downcast_ref::<CliExit>() {
                if let Some(kind) = cmd_kind {
                    vepo_core::events::record_command(
                        Some(&repo_root),
                        &op_id,
                        kind,
                        exit.outcome,
                        duration_us,
                    );
                }
                if !is_mcp {
                    if let Some(args) = &trace_args {
                        vepo_core::trace::record_cli(
                            Some(&repo_root),
                            args,
                            cmd_kind.map(|k| k.as_str()),
                            exit.code,
                            Some(exit.outcome.as_str()),
                            duration_us,
                        );
                    }
                }
                std::process::exit(exit.code);
            }
            let outcome = if let Some(pe) = e.downcast_ref::<vepo_project::ProjectError>() {
                vepo_project::outcome_from_project_error(pe)
            } else if let Some(se) = e.downcast_ref::<vepo_core::StoreError>() {
                vepo_core::events::Outcome::from_store_error(se)
            } else if e.downcast_ref::<std::io::Error>().is_some() {
                vepo_core::events::Outcome::Io
            } else {
                vepo_core::events::Outcome::from_error_message(&e.to_string())
            };
            if let Some(kind) = cmd_kind {
                vepo_core::events::record_command(
                    Some(&repo_root),
                    &op_id,
                    kind,
                    outcome,
                    duration_us,
                );
            }
            if !is_mcp {
                if let Some(args) = &trace_args {
                    vepo_core::trace::record_cli(
                        Some(&repo_root),
                        args,
                        cmd_kind.map(|k| k.as_str()),
                        1,
                        Some(outcome.as_str()),
                        duration_us,
                    );
                }
            }
            Err(e)
        }
    }
}

fn run_cli(cli: Cli, repo_root: PathBuf, op_id: &str) -> Result<()> {
    let is_try_cmd = matches!(&cli.cmd, Cmd::Try { .. });
    match cli.cmd {
        Cmd::Init { detect } => {
            VepoStore::init(&repo_root)?;
            println!("Initialized vepo store at {}/.vepo", repo_root.display());
            if detect {
                let toml_path = repo_root.join("vepo.toml");
                if toml_path.exists() {
                    println!(
                        "Skipped writing {} (already exists).",
                        toml_path.display()
                    );
                } else {
                    let rendered = vepo_core::config::detect_default_config(&repo_root);
                    fs::write(&toml_path, rendered)?;
                    println!("Wrote detected config to {}", toml_path.display());
                }
            }
        }
        Cmd::New {
            name,
            author,
            base,
            force,
        } => {
            validate_delta_name(&name)?;
            let store = VepoStore::open(&repo_root)?;
            if !force && store.get_ref_id(&name)?.is_some() {
                bail!("delta ref `{name}` already exists; pass --force to replace it");
            }
            let cfg = vepo_core::VepoConfig::load(&repo_root);
            let base_oid = resolve_effective_base(&repo_root, base.as_deref(), &cfg)?;
            let d = store.create_delta(
                Some(&name),
                vec![],
                BaseRef {
                    repo_root: repo_root.display().to_string(),
                    git_oid: base_oid.clone(),
                },
                vec![],
                Provenance::new(author, format!("new delta {name}")),
            )?;
            println!(
                "Created delta `{name}` ({}) anchored at {}",
                d.id.short(),
                &base_oid[..base_oid.len().min(12)]
            );
        }
        Cmd::Fork { from, to, force } => {
            validate_delta_name(&to)?;
            let store = VepoStore::open(&repo_root)?;
            if !force && store.get_ref_id(&to)?.is_some() {
                bail!("delta ref `{to}` already exists; pass --force to replace it");
            }
            let d = store.fork(&from, &to)?;
            println!("Forked `{from}` -> `{to}` ({})", d.id.short());
        }
        Cmd::Status { json } => {
            let store = VepoStore::open_readonly(&repo_root)?;
            let head = current_head(&repo_root)?;
            let branch_out = std::process::Command::new("git")
                .arg("-C")
                .arg(&repo_root)
                .args(["rev-parse", "--abbrev-ref", "HEAD"])
                .output()?;
            let branch = String::from_utf8_lossy(&branch_out.stdout)
                .trim()
                .to_string();
            let refs = store.list_refs()?;
            let mut loaded: Vec<(String, vepo_core::Delta)> = Vec::with_capacity(refs.len());
            for (name, id) in refs {
                let d = store.get_delta(&id)?;
                loaded.push((name, d));
            }
            let is_landed = |d: &vepo_core::Delta| -> bool {
                if d.base.git_oid == head || d.ops.is_empty() || d.has_conflicts() {
                    return false;
                }
                let view = VirtualView::for_delta(&repo_root, d, store.cas());
                let touched = view.touched_paths();
                if touched.is_empty() {
                    return false;
                }
                touched.iter().all(|rel| {
                    let delta_f = view.read_file(rel).ok().flatten();
                    let head_f = vepo_direct::read_file_from_git_oid(&repo_root, &head, rel)
                        .ok()
                        .flatten();
                    delta_f == head_f
                })
            };
            let landed_flags: Vec<bool> = loaded.iter().map(|(_, d)| is_landed(d)).collect();
            let active_for_radar: Vec<(String, vepo_core::Delta)> = loaded
                .iter()
                .zip(landed_flags.iter())
                .filter(|(_, &landed)| !landed)
                .map(|(entry, _)| entry.clone())
                .collect();
            let radar = compute_conflict_radar(&store, &active_for_radar);
            // Base relation by Git ancestry, not oid equality: a base that differs from HEAD
            // may be ahead of it, diverged or unrelated, and rebasing those replaces valid
            // edits with false conflicts.
            let mut relation_cache: BTreeMap<String, vepo_git::ancestry::BaseRelation> =
                BTreeMap::new();
            let relations: Vec<vepo_git::ancestry::BaseRelation> = loaded
                .iter()
                .map(|(_, d)| {
                    relation_cache
                        .entry(d.base.git_oid.clone())
                        .or_insert_with(|| {
                            vepo_git::ancestry::base_relation(&repo_root, &d.base.git_oid, &head)
                        })
                        .clone()
                })
                .collect();
            let slot_reports = lease::slot_reports(&repo_root);
            let (active_slots, unreachable_slots): (Vec<_>, Vec<_>) =
                slot_reports.iter().partition(|r| r.reachable);
            // Unsaved Slot writes per Delta name: `Some(n)` when every Slot for it answered,
            // `None` when any could not (never reported as 0).
            let unsaved_for = |name: &str| -> (usize, Option<usize>) {
                let mut slots = 0usize;
                let mut total = Some(0usize);
                for r in slot_reports.iter().filter(|r| r.meta.delta == name) {
                    slots += 1;
                    total = match (total, r.unsaved.count()) {
                        (Some(t), Some(n)) => Some(t + n),
                        _ => None,
                    };
                }
                (slots, total)
            };
            let mounts = list_pinned_mounts(&repo_root);
            if json {
                let deltas_json: Vec<serde_json::Value> = loaded
                    .iter()
                    .zip(landed_flags.iter())
                    .zip(relations.iter())
                    .map(|(((name, d), &landed), rel)| {
                        let (slots, unsaved) = unsaved_for(name);
                        // With no Slot open, status has no directory to ask, so it reports
                        // `null` rather than claiming 0.
                        let (unsaved_state, unsaved) = match (slots, unsaved) {
                            (0, _) => ("no_slot", None),
                            (_, Some(n)) => ("known", Some(n)),
                            (_, None) => ("unknown", None),
                        };
                        serde_json::json!({
                            "name": name,
                            "id": d.id.0,
                            "short_id": d.id.short(),
                            "base_oid": d.base.git_oid,
                            "ops": d.ops.len(),
                            "conflicts": d.conflicts.len(),
                            "behind_head": rel.is_behind() && !landed,
                            "landed": landed,
                            "base_relation": rel.label(),
                            "base_commits_ahead": rel.ahead_count(),
                            "base_commits_behind": rel.behind_count(),
                            "rebase_recommended": rel.is_behind() && !landed && !d.ops.is_empty(),
                            "open_slots": slots,
                            "unsaved_changes": unsaved,
                            "unsaved_state": unsaved_state,
                        })
                    })
                    .collect();
                let slot_json = |r: &lease::SlotReport| {
                    let m = &r.meta;
                    let (paths, err) = match &r.unsaved {
                        lease::SlotUnsaved::Known(p) => (Some(p.clone()), None),
                        lease::SlotUnsaved::Unknown(e) => (None, Some(e.clone())),
                    };
                    serde_json::json!({
                        "delta": m.delta,
                        "delta_id": m.delta_id,
                        "base_oid": m.base_oid,
                        "slot_index": m.slot_index,
                        "path": m.slot_dir,
                        "pid": m.pid,
                        "unsaved_changes": r.unsaved.count(),
                        "unsaved_paths": paths,
                        "unsaved_error": err,
                    })
                };
                let active_slots_json: Vec<serde_json::Value> =
                    active_slots.iter().map(|r| slot_json(r)).collect();
                let unreachable_slots_json: Vec<serde_json::Value> =
                    unreachable_slots.iter().map(|r| slot_json(r)).collect();
                let payload = serde_json::json!({
                    "repo": repo_root.display().to_string(),
                    "branch": branch,
                    "head": head,
                    "deltas": deltas_json,
                    "radar": radar,
                    "active_slots": active_slots_json,
                    "unreachable_slots": unreachable_slots_json,
                    "mounts": mounts,
                });
                println!("{}", serde_json::to_string_pretty(&payload)?);
            } else {
                println!(
                    "Repo:   {} ({} @ {})",
                    repo_root.display(),
                    branch,
                    &head[..head.len().min(12)]
                );
                if loaded.is_empty() {
                    println!("Deltas: (none)");
                } else {
                    println!("Deltas ({}):", loaded.len());
                    for (((name, d), &landed), rel) in loaded
                        .iter()
                        .zip(landed_flags.iter())
                        .zip(relations.iter())
                    {
                        let behind = if landed {
                            " [landed — safe to `vepo drop`]".to_string()
                        } else {
                            status_base_note(name, rel, !d.ops.is_empty())
                        };
                        let conf = if d.has_conflicts() {
                            format!(" [{} CONFLICTS]", d.conflicts.len())
                        } else {
                            String::new()
                        };
                        let unsaved = match unsaved_for(name) {
                            (0, _) | (_, Some(0)) => String::new(),
                            (_, Some(n)) => format!(", {n} unsaved in Slot"),
                            (_, None) => ", Slot changes: unsaved unknown".to_string(),
                        };
                        println!(
                            "  {:<20} {}  ({} ops{}){}{}",
                            name,
                            d.id.short(),
                            d.ops.len(),
                            unsaved,
                            conf,
                            behind
                        );
                    }
                    if !radar.is_empty() {
                        println!("Conflict Radar ({} overlapping pair(s)):", radar.len());
                        for w in &radar {
                            let pair = w["deltas"].as_array().unwrap();
                            let keys: Vec<&str> = w["keys"]
                                .as_array()
                                .unwrap()
                                .iter()
                                .filter_map(|v| v.as_str())
                                .collect();
                            println!(
                                "  WARNING: `{}` <-> `{}` conflict on {}",
                                pair[0].as_str().unwrap_or("?"),
                                pair[1].as_str().unwrap_or("?"),
                                keys.join(", ")
                            );
                        }
                    }
                }
                let unsaved_label = |u: &lease::SlotUnsaved| match u {
                    lease::SlotUnsaved::Known(p) if p.is_empty() => "unsaved=0".to_string(),
                    lease::SlotUnsaved::Known(p) => {
                        format!("unsaved={} (not checkpointed)", p.len())
                    }
                    lease::SlotUnsaved::Unknown(_) => "unsaved=unknown".to_string(),
                };
                if !active_slots.is_empty() {
                    println!("Active Slots ({}):", active_slots.len());
                    for r in &active_slots {
                        let m = &r.meta;
                        println!(
                            "  {:<20} slot={}  pid={}  {}  {}",
                            m.delta,
                            m.slot_index,
                            m.pid,
                            unsaved_label(&r.unsaved),
                            m.slot_dir
                        );
                    }
                }
                if !unreachable_slots.is_empty() {
                    println!(
                        "Unreachable Slots ({}) — lease not running; edits there may be unsaved:",
                        unreachable_slots.len()
                    );
                    for r in &unreachable_slots {
                        let m = &r.meta;
                        println!(
                            "  {:<20} slot={}  {}  {}",
                            m.delta,
                            m.slot_index,
                            unsaved_label(&r.unsaved),
                            m.slot_dir
                        );
                    }
                }
                if !mounts.is_empty() {
                    println!("Pinned Mounts ({}):", mounts.len());
                    for m in &mounts {
                        let name = m["name"].as_str().unwrap_or("?");
                        let path = m["path"].as_str().unwrap_or("?");
                        let target = m["target"].as_str().unwrap_or("-");
                        let pid_str = m["pid"]
                            .as_u64()
                            .map(|p| format!("  pid={p}"))
                            .unwrap_or_default();
                        println!("  {:<20} {} -> {}{}", name, path, target, pid_str);
                    }
                }
            }
        }
        Cmd::Doctor { json } => {
            let vepo_bin = std::env::current_exe().ok();
            let canon_vepo_bin = vepo_bin
                .as_ref()
                .map(|p| fs::canonicalize(p).unwrap_or_else(|_| p.clone()));
            let vepo_version = env!("CARGO_PKG_VERSION");

            let codex_resolved = find_on_path("codex");
            let codex_status = match &codex_resolved {
                Some(p) => {
                    let is_shim = fs::read(p)
                        .ok()
                        .map(|b| {
                            let head = String::from_utf8_lossy(&b[..b.len().min(512)]);
                            head.contains("# vepo-codex-shim")
                        })
                        .unwrap_or(false);
                    if is_shim {
                        "vepo_shim"
                    } else {
                        "external"
                    }
                }
                None => "not_found",
            };

            let rg_resolved = find_on_path("rg");
            let rg_status = match &rg_resolved {
                Some(p) => {
                    let canon_rg = fs::canonicalize(p).unwrap_or_else(|_| p.clone());
                    let points_to_vepo = canon_vepo_bin
                        .as_ref()
                        .map(|vb| *vb == canon_rg)
                        .unwrap_or(false)
                        || fs::read_link(p)
                            .ok()
                            .and_then(|t| {
                                t.file_name()
                                    .and_then(|n| n.to_str())
                                    .map(|s| s == "vepo")
                            })
                            .unwrap_or(false);
                    if points_to_vepo {
                        "vepo_shim"
                    } else {
                        "external"
                    }
                }
                None => "not_found",
            };

            let vepo_initialized = repo_root.join(".vepo").is_dir();
            let vepo_toml_present = repo_root.join("vepo.toml").is_file();
            let head_oid = current_head(&repo_root).ok();

            let active_slots = if vepo_initialized {
                lease::list_active_leases(&repo_root).unwrap_or_default()
            } else {
                Vec::new()
            };
            let active_slots_json: Vec<serde_json::Value> = active_slots
                .iter()
                .map(|m| {
                    serde_json::json!({
                        "delta": m.delta,
                        "delta_id": m.delta_id,
                        "base_oid": m.base_oid,
                        "slot_index": m.slot_index,
                        "path": m.slot_dir,
                        "pid": m.pid,
                    })
                })
                .collect();

            let idx_dir = index_dir_for_repo(&repo_root);
            let (vtr7_path, vtr7_exists, vtr7_bytes, vsym2_path, vsym2_exists, vsym2_bytes) =
                if let Some(ref oid) = head_oid {
                    let oid16 = &oid[..oid.len().min(16)];
                    let tri = idx_dir.join(format!("{oid16}.tri"));
                    let sym = idx_dir.join(format!("{oid16}.vsym2"));
                    let tri_meta = fs::metadata(&tri).ok();
                    let sym_meta = fs::metadata(&sym).ok();
                    (
                        Some(tri.display().to_string()),
                        tri_meta.as_ref().map(|m| m.is_file()).unwrap_or(false),
                        tri_meta.map(|m| m.len()),
                        Some(sym.display().to_string()),
                        sym_meta.as_ref().map(|m| m.is_file()).unwrap_or(false),
                        sym_meta.map(|m| m.len()),
                    )
                } else {
                    (None, false, None, None, false, None)
                };

            let backend_json = detect_backend_readiness(&repo_root);

            if json {
                let payload = serde_json::json!({
                    "vepo": {
                        "path": vepo_bin.as_ref().map(|p| p.display().to_string()),
                        "version": vepo_version,
                    },
                    "shims": {
                        "codex": {
                            "status": codex_status,
                            "path": codex_resolved.as_ref().map(|p| p.display().to_string()),
                        },
                        "rg": {
                            "status": rg_status,
                            "path": rg_resolved.as_ref().map(|p| p.display().to_string()),
                        },
                    },
                    "repo": {
                        "root": repo_root.display().to_string(),
                        "initialized": vepo_initialized,
                        "vepo_toml": vepo_toml_present,
                        "head": head_oid,
                    },
                    "active_slots": active_slots_json,
                    "indexes": {
                        "dir": idx_dir.display().to_string(),
                        "head_oid": head_oid,
                        "vtr7": {
                            "present": vtr7_exists,
                            "path": vtr7_path,
                            "bytes": vtr7_bytes,
                        },
                        "vsym2": {
                            "present": vsym2_exists,
                            "path": vsym2_path,
                            "bytes": vsym2_bytes,
                        },
                    },
                    "backend": backend_json,
                });
                println!("{}", serde_json::to_string_pretty(&payload)?);
            } else {
                println!(
                    "vepo:    {} (v{})",
                    vepo_bin
                        .as_ref()
                        .map(|p| p.display().to_string())
                        .unwrap_or_else(|| "unknown".to_string()),
                    vepo_version
                );
                println!(
                    "Shims:   codex={} ({}) | rg={} ({})",
                    codex_status,
                    codex_resolved
                        .as_ref()
                        .map(|p| p.display().to_string())
                        .unwrap_or_else(|| "not on PATH".to_string()),
                    rg_status,
                    rg_resolved
                        .as_ref()
                        .map(|p| p.display().to_string())
                        .unwrap_or_else(|| "not on PATH".to_string()),
                );
                println!(
                    "Repo:    {} (.vepo={}, vepo.toml={}, HEAD={})",
                    repo_root.display(),
                    if vepo_initialized { "yes" } else { "no" },
                    if vepo_toml_present { "yes" } else { "no" },
                    head_oid
                        .as_deref()
                        .map(|h| &h[..h.len().min(12)])
                        .unwrap_or("none")
                );
                if active_slots.is_empty() {
                    println!("Slots:   0 active");
                } else {
                    println!("Slots:   {} active", active_slots.len());
                    for m in &active_slots {
                        println!(
                            "  {:<20} slot={}  pid={}  {}",
                            m.delta, m.slot_index, m.pid, m.slot_dir
                        );
                    }
                }
                println!(
                    "Indexes: VTR7={} | VSYM2={} (dir={})",
                    if vtr7_exists {
                        format!("ready ({} bytes)", vtr7_bytes.unwrap_or(0))
                    } else {
                        "missing".to_string()
                    },
                    if vsym2_exists {
                        format!("ready ({} bytes)", vsym2_bytes.unwrap_or(0))
                    } else {
                        "missing".to_string()
                    },
                    idx_dir.display()
                );
                println!(
                    "Backend: {} (ready={}{})",
                    backend_json["kind"].as_str().unwrap_or("unknown"),
                    backend_json["ready"].as_bool().unwrap_or(false),
                    if let Some(fskit_ready) = backend_json["fskit_ready"].as_bool() {
                        format!(", fskit_ready={fskit_ready}")
                    } else {
                        String::new()
                    }
                );
            }
        }
        Cmd::Watch {
            json,
            interval_ms,
            once,
            max_events,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let mut prev_head = current_head(&repo_root)?;
            let mut prev_refs: BTreeMap<String, (String, usize, usize)> = BTreeMap::new();
            let mut emitted: usize = 0;

            let emit =
                |event: &str, data: serde_json::Value, emitted: &mut usize| -> Result<bool> {
                    let ts_ms = std::time::SystemTime::now()
                        .duration_since(std::time::UNIX_EPOCH)
                        .map(|d| d.as_millis() as u64)
                        .unwrap_or(0);
                    if json {
                        println!(
                            "{}",
                            serde_json::to_string(&serde_json::json!({
                                "ts_ms": ts_ms,
                                "event": event,
                                "data": data,
                            }))?
                        );
                    } else {
                        println!("[{ts_ms}] {event}: {data}");
                    }
                    *emitted += 1;
                    Ok(max_events.is_some_and(|m| *emitted >= m))
                };

            // Cache `(ops_len, conflicts_len, base_oid)` by immutable DeltaId so shared forks
            // deserialize once and idle polling does zero JSON deserialization.
            let mut summary_cache: std::collections::HashMap<String, (usize, usize, String)> =
                std::collections::HashMap::new();
            let mut init_list = Vec::new();
            for (name, id) in store.list_refs()? {
                let (ops, conf, base_oid) = if let Some(cached) = summary_cache.get(&id.0) {
                    cached.clone()
                } else {
                    let d = store.get_delta(&id)?;
                    let entry = (d.ops.len(), d.conflicts.len(), d.base.git_oid);
                    summary_cache.insert(id.0.clone(), entry.clone());
                    entry
                };
                prev_refs.insert(name.clone(), (id.0.clone(), ops, conf));
                let rel = vepo_git::ancestry::base_relation(&repo_root, &base_oid, &prev_head);
                init_list.push(serde_json::json!({
                    "name": name,
                    "id": id.0,
                    "ops": ops,
                    "conflicts": conf,
                    "behind_head": rel.is_behind(),
                    "base_relation": rel.label(),
                }));
            }
            let stop = emit(
                "snapshot",
                serde_json::json!({ "head": prev_head, "deltas": init_list }),
                &mut emitted,
            )?;
            if once || stop {
                return Ok(());
            }

            let poll = std::time::Duration::from_millis(interval_ms);
            loop {
                std::thread::sleep(poll);
                if let Ok(head) = current_head(&repo_root) {
                    if head != prev_head {
                        let done = emit(
                            "head.changed",
                            serde_json::json!({ "from": prev_head, "to": head }),
                            &mut emitted,
                        )?;
                        prev_head = head;
                        if done {
                            break;
                        }
                    }
                }
                let cur_list = store.list_refs()?;
                let mut cur_map: BTreeMap<String, (String, usize, usize)> = BTreeMap::new();
                let mut live_ids: std::collections::HashSet<String> =
                    std::collections::HashSet::with_capacity(cur_list.len());
                for (name, id) in cur_list {
                    live_ids.insert(id.0.clone());
                    if let Some((ops, conf, _)) = summary_cache.get(&id.0) {
                        cur_map.insert(name, (id.0, *ops, *conf));
                    } else if let Ok(d) = store.get_delta(&id) {
                        let entry = (d.ops.len(), d.conflicts.len(), d.base.git_oid);
                        summary_cache.insert(id.0.clone(), entry.clone());
                        cur_map.insert(name, (id.0, entry.0, entry.1));
                    }
                }
                summary_cache.retain(|k, _| live_ids.contains(k));
                for (name, (id, ops, conf)) in &cur_map {
                    match prev_refs.get(name) {
                        None => {
                            if emit(
                                "delta.created",
                                serde_json::json!({ "name": name, "id": id, "ops": ops, "conflicts": conf }),
                                &mut emitted,
                            )? {
                                return Ok(());
                            }
                        }
                        Some((old_id, _, _))
                            if old_id != id
                                && emit(
                                    "delta.updated",
                                    serde_json::json!({ "name": name, "from": old_id, "id": id, "ops": ops, "conflicts": conf }),
                                    &mut emitted,
                                )? =>
                        {
                            return Ok(());
                        }
                        _ => {}
                    }
                }
                for name in prev_refs.keys() {
                    if !cur_map.contains_key(name)
                        && emit(
                            "delta.dropped",
                            serde_json::json!({ "name": name }),
                            &mut emitted,
                        )?
                    {
                        return Ok(());
                    }
                }
                prev_refs = cur_map;
            }
        }
        Cmd::Top { interval_ms, once } => {
            let store = VepoStore::open(&repo_root)?;
            let poll = std::time::Duration::from_millis(interval_ms);
            loop {
                let head = current_head(&repo_root)?;
                let branch_out = std::process::Command::new("git")
                    .arg("-C")
                    .arg(&repo_root)
                    .args(["rev-parse", "--abbrev-ref", "HEAD"])
                    .output()?;
                let branch = String::from_utf8_lossy(&branch_out.stdout)
                    .trim()
                    .to_string();
                let refs = store.list_refs()?;
                if !once {
                    print!("\x1b[2J\x1b[H");
                }
                println!(
                    "vepo top  |  {} ({} @ {})  |  {} delta(s)",
                    repo_root.display(),
                    branch,
                    &head[..head.len().min(12)],
                    refs.len()
                );
                println!("{}", "-".repeat(78));
                println!(
                    "{:<22} {:<14} {:>6} {:>10}  STATUS",
                    "DELTA", "ID", "OPS", "CONFLICTS"
                );
                if refs.is_empty() {
                    println!("(no active deltas — run `vepo new <name>`)");
                } else {
                    for (name, id) in refs {
                        let d = store.get_delta(&id)?;
                        let status = if d.has_conflicts() {
                            "CONFLICTS".to_string()
                        } else if d.base.git_oid != head {
                            vepo_git::ancestry::base_relation(&repo_root, &d.base.git_oid, &head)
                                .describe("HEAD")
                        } else {
                            "clean".to_string()
                        };
                        println!(
                            "{:<22} {:<14} {:>6} {:>10}  {}",
                            name,
                            id.short(),
                            d.ops.len(),
                            d.conflicts.len(),
                            status
                        );
                    }
                }
                if !once {
                    println!("\n(refreshing every {}ms — Ctrl-C to exit)", interval_ms);
                }
                if once {
                    break;
                }
                std::thread::sleep(poll);
            }
        }
        Cmd::Drop { targets, force } => {
            let store = VepoStore::open(&repo_root)?;
            let mut missing = Vec::new();
            for target in targets {
                if store.get_ref_id(&target)?.is_none() {
                    missing.push(target);
                    continue;
                }
                // Spec §3.3: never drop the line the User Primary Workspace holds unsaved work for.
                if !force {
                    if let Some(msg) =
                        workspace_mgr::drop_refusal(&repo_root, &store, &target)
                    {
                        eprintln!("Error: {msg}");
                        return Err(
                            CliExit::new(7, vepo_core::events::Outcome::CommandFailed).into()
                        );
                    }
                }
                // Spec §3.3: never strand an open Slot or its unsaved work.
                let prep = match vepo_project::lease_client::prepare_drop(
                    &repo_root, &store, &target, force,
                ) {
                    Ok(p) => p,
                    Err(msg) => {
                        eprintln!("Error: {msg}");
                        return Err(
                            CliExit::new(7, vepo_core::events::Outcome::CommandFailed).into()
                        );
                    }
                };
                if let Some(dir) = &prep.closed_slot {
                    eprintln!("Closed the Slot for `{target}` at {dir}.");
                }
                if let Some(dir) = &prep.preserved_dir {
                    eprintln!(
                        "Kept {} local file(s) from that Slot that are not part of the Delta in {dir}:",
                        prep.preserved_paths.len()
                    );
                    for p in &prep.preserved_paths {
                        eprintln!("  {p}");
                    }
                }
                if let Some(name) = &prep.recovered_ref {
                    println!(
                        "Saved the Slot's work for `{target}` as `{name}` (inspect with `vepo diff {name}`)."
                    );
                }
                if store.delete_ref(&target)? {
                    println!("Dropped delta ref `{target}`.");
                } else {
                    missing.push(target);
                }
            }
            if !missing.is_empty() {
                if missing.len() == 1 {
                    bail!("delta ref not found: `{}`", missing[0]);
                } else {
                    let list = missing
                        .iter()
                        .map(|t| format!("`{t}`"))
                        .collect::<Vec<_>>()
                        .join(", ");
                    bail!("delta refs not found: {list}");
                }
            }
        }
        Cmd::Gc {
            dry_run,
            all,
            all_caches,
            prune_landed,
            json,
        } => {
            let all = all || all_caches;
            let store = VepoStore::open(&repo_root)?;
            if !dry_run {
                // Extracted-declaration cache used by the lifter; always safe to rebuild.
                let _ = fs::remove_dir_all(repo_root.join(".vepo").join("extract-cache"));
            }
            let gc_guard = if dry_run {
                None
            } else {
                Some(store.acquire_gc_lock()?)
            };
            let head = current_head(&repo_root)?;
            let mut refs = store.list_refs()?;
            let mut pruned_landed = 0usize;
            if prune_landed {
                for (name, id) in &refs {
                    if let Ok(d) = store.get_delta(id) {
                        if d.base.git_oid != head && !d.ops.is_empty() && !d.has_conflicts() {
                            let view = VirtualView::for_delta(&repo_root, &d, store.cas());
                            let touched = view.touched_paths();
                            let mut landed = !touched.is_empty();
                            for rel in &touched {
                                let delta_bytes = match view.read_file(rel) {
                                    Ok(v) => v,
                                    Err(_) => {
                                        landed = false;
                                        break;
                                    }
                                };
                                let head_bytes = match vepo_direct::read_file_from_git_oid(
                                    &repo_root, &head, rel,
                                ) {
                                    Ok(v) => v,
                                    Err(_) => {
                                        landed = false;
                                        break;
                                    }
                                };
                                if delta_bytes != head_bytes {
                                    landed = false;
                                    break;
                                }
                            }
                            if landed {
                                if dry_run {
                                    if !json {
                                        println!("  [dry-run] would drop landed delta `{name}`");
                                    }
                                    pruned_landed += 1;
                                } else if store.delete_ref_if_matches(name, id)? {
                                    pruned_landed += 1;
                                }
                            }
                        }
                    }
                }
                if !dry_run && pruned_landed > 0 {
                    refs = store.list_refs()?;
                }
            }
            let mut live_bases: std::collections::HashSet<String> =
                std::collections::HashSet::new();
            let mut live_ref_tips: std::collections::HashSet<String> =
                std::collections::HashSet::new();
            live_bases.insert(head[..head.len().min(12)].to_string());
            for (_, id) in &refs {
                live_ref_tips.insert(id.0.clone());
                if let Ok(d) = store.get_delta(id) {
                    live_bases.insert(d.base.git_oid[..d.base.git_oid.len().min(12)].to_string());
                }
            }

            let mut removed_skeletons = 0usize;
            let mut skipped_busy_skeletons = 0usize;
            let mut removed_artifacts = 0usize;

            // 1. Remove legacy in-tree `.vepo/skeletons/` if present
            let legacy_skel = store.vepo_dir().join("skeletons");
            if legacy_skel.exists() {
                if dry_run {
                    if !json {
                        println!(
                            "  [dry-run] would remove legacy skeleton dir {}",
                            legacy_skel.display()
                        );
                    }
                    removed_skeletons += 1;
                } else if fs::remove_dir_all(&legacy_skel).is_ok() {
                    removed_skeletons += 1;
                }
            }

            // 2. Prune stale out-of-tree skeleton bases for this repo (skipping actively leased pools)
            let canon = fs::canonicalize(&repo_root).unwrap_or_else(|_| repo_root.clone());
            let mut h: u64 = 0xcbf29ce484222325;
            for b in canon.to_string_lossy().as_bytes() {
                h ^= *b as u64;
                h = h.wrapping_mul(0x100000001b3);
            }
            let repo_hash = format!("{h:016x}");
            let skeleton_bases: Vec<PathBuf> =
                if let Some(dir) = std::env::var_os("VEPO_SKELETON_DIR") {
                    vec![PathBuf::from(dir)]
                } else if let Some(home) = std::env::var_os("HOME") {
                    let home = PathBuf::from(home);
                    vec![
                        #[cfg(target_os = "macos")]
                        home.join(".vepo").join("slots.noindex"),
                        home.join(".vepo"),
                        home.join(".cache").join("vepo").join("skeletons"),
                    ]
                } else {
                    vec![
                        #[cfg(target_os = "macos")]
                        std::env::temp_dir().join("vepo-skeletons.noindex"),
                        std::env::temp_dir().join("vepo-skeletons"),
                    ]
                };
            let active_pool = vepo_project::MacWarmSkeletonProjector::new(&canon, "")
                .pool_path()
                .to_path_buf();
            let mut repo_skel_dirs: Vec<PathBuf> = Vec::new();
            if active_pool.is_dir() {
                repo_skel_dirs.push(active_pool.clone());
            }
            for base in &skeleton_bases {
                if !base.is_dir() {
                    continue;
                }
                if let Ok(entries) = fs::read_dir(base) {
                    for entry in entries.flatten() {
                        let p = entry.path();
                        if !p.is_dir() || repo_skel_dirs.contains(&p) {
                            continue;
                        }
                        let name = entry.file_name().to_string_lossy().to_string();
                        let matches_marker = fs::read_to_string(p.join(".vepo-repo-root"))
                            .ok()
                            .map(|raw| {
                                let t = raw.trim();
                                !t.is_empty()
                                    && (fs::canonicalize(t)
                                        .unwrap_or_else(|_| PathBuf::from(t))
                                        == canon)
                            })
                            .unwrap_or(false);
                        if name == repo_hash || matches_marker {
                            repo_skel_dirs.push(p);
                        }
                    }
                }
            }
            for repo_skel_dir in &repo_skel_dirs {
                if let Ok(entries) = fs::read_dir(repo_skel_dir) {
                    for entry in entries.flatten() {
                        let entry_path = entry.path();
                        let name = entry.file_name().to_string_lossy().to_string();
                        // A Slot renamed aside for background deletion whose deleter died
                        // (crash, killed process). Nothing else sweeps an active pool's
                        // `.trash-*`, so without this the copy is never reclaimed. Judge the
                        // entry itself, not what a symlink points at: a link is removed as a
                        // link and its target is never touched.
                        if name.starts_with(".trash-") {
                            let Ok(ft) = entry.file_type() else {
                                continue;
                            };
                            if !ft.is_dir() && !ft.is_symlink() {
                                continue;
                            }
                            if dry_run {
                                if !json {
                                    println!(
                                        "  [dry-run] would remove leftover {}",
                                        entry_path.display()
                                    );
                                }
                                removed_skeletons += 1;
                            } else if if ft.is_symlink() {
                                fs::remove_file(&entry_path)
                            } else if entry_path
                                .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
                                .is_file()
                            {
                                vepo_project::btrfs_snapshot::remove_subvolume(&entry_path)
                            } else {
                                vepo_project::remove_dir_all_one_fs(&entry_path)
                            }
                            .is_ok()
                            {
                                removed_skeletons += 1;
                            }
                            continue;
                        }
                        if !entry_path.is_dir() {
                            continue;
                        }
                        if vepo_project::cache_prune::is_slot_dir_name(&name) {
                            if vepo_project::is_skeleton_pool_busy(&entry_path) {
                                skipped_busy_skeletons += 1;
                                continue;
                            }
                            // A Slot left dirty or quarantined (a crash, a failed save, or a reset
                            // refused because local files could not be moved) may hold the only
                            // copy of user work: never delete it.
                            if entry_path.join(".vepo-slot-dirty").exists()
                                || entry_path.join(".vepo-slot-quarantined").exists()
                            {
                                if !json {
                                    println!(
                                        "  kept Slot {} (marked dirty: it may hold unsaved work)",
                                        entry_path.display()
                                    );
                                }
                                skipped_busy_skeletons += 1;
                                continue;
                            }
                            let ready_base =
                                fs::read_to_string(entry_path.join(".vepo-skeleton-ready"))
                                    .ok()
                                    .map(|s| {
                                        let t = s.trim();
                                        t[..t.len().min(12)].to_string()
                                    });
                            if ready_base
                                .as_deref()
                                .map(|b| live_bases.contains(b))
                                .unwrap_or(false)
                            {
                                continue;
                            }
                            let lock_path = repo_skel_dir.join(format!("{name}.lock"));
                            #[cfg(unix)]
                            let _slot_guard = {
                                use std::os::unix::io::AsRawFd;
                                match fs::OpenOptions::new()
                                    .create(true)
                                    .read(true)
                                    .write(true)
                                    .truncate(false)
                                    .open(&lock_path)
                                {
                                    Ok(f) => {
                                        let rc = unsafe {
                                            libc::flock(
                                                f.as_raw_fd(),
                                                libc::LOCK_EX | libc::LOCK_NB,
                                            )
                                        };
                                        if rc != 0 {
                                            skipped_busy_skeletons += 1;
                                            continue;
                                        }
                                        Some(f)
                                    }
                                    Err(_) => {
                                        skipped_busy_skeletons += 1;
                                        continue;
                                    }
                                }
                            };
                            // Recheck under the lock, including old pools that have
                            // staged work but were marked clean by an earlier daemon.
                            if !vepo_project::mac_skeleton::slot_available(&entry_path) {
                                skipped_busy_skeletons += 1;
                                continue;
                            }
                            if dry_run {
                                if !json {
                                    println!(
                                        "  [dry-run] would remove stale skeleton slot {}",
                                        entry_path.display()
                                    );
                                }
                                removed_skeletons += 1;
                            } else if if entry_path
                                .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
                                .is_file()
                            {
                                vepo_project::btrfs_snapshot::remove_subvolume(&entry_path)
                            } else {
                                vepo_project::remove_dir_all_one_fs(&entry_path)
                            }
                            .is_ok()
                            {
                                removed_skeletons += 1;
                            }
                            continue;
                        }
                        // Allow-list: only legacy `<base12>` pool dirs are vepo's; anything else
                        // in the pool (e.g. an agent's recovery folder) is never deleted.
                        if vepo_project::cache_prune::is_legacy_base_dir_name(&name)
                            && !live_bases.contains(&name)
                        {
                            if vepo_project::is_skeleton_pool_busy(&entry_path) {
                                skipped_busy_skeletons += 1;
                                continue;
                            }
                            let Some(_guard) = vepo_project::cache_prune::hold_legacy_pool(&entry_path) else {
                                skipped_busy_skeletons += 1;
                                continue;
                            };
                            if dry_run {
                                if !json {
                                    println!(
                                        "  [dry-run] would remove stale skeleton pool {}",
                                        entry_path.display()
                                    );
                                }
                                removed_skeletons += 1;
                            } else if vepo_project::remove_dir_all_one_fs(&entry_path).is_ok() {
                                removed_skeletons += 1;
                            }
                        }
                    }
                }
            }

            // 2b. When `--all` is passed, sweep orphaned repo caches across BOTH `~/.vepo/`
            // and legacy `~/.cache/vepo/skeletons/` (or `VEPO_SKELETON_DIR`).
            if all {
                for cache_base in &skeleton_bases {
                    if !cache_base.is_dir() {
                        continue;
                    }
                    if let Ok(entries) = fs::read_dir(cache_base) {
                        for entry in entries.flatten() {
                            let p = entry.path();
                            if !p.is_dir() || repo_skel_dirs.contains(&p) {
                                continue;
                            }
                            let marker = p.join(".vepo-repo-root");
                            let is_orphan = if let Ok(raw) = fs::read_to_string(&marker) {
                                !Path::new(raw.trim()).exists()
                            } else {
                                false
                            };
                            if is_orphan {
                                let any_busy = vepo_project::is_skeleton_pool_busy(&p)
                                    || fs::read_dir(&p)
                                        .ok()
                                        .map(|rd| {
                                            rd.flatten().any(|sub| {
                                                let sp = sub.path();
                                                sp.is_dir()
                                                    && (vepo_project::is_skeleton_pool_busy(&sp)
                                                        || sp.join(".vepo-slot-dirty").exists()
                                                        || sp
                                                            .join(".vepo-slot-quarantined")
                                                            .exists())
                                            })
                                        })
                                        .unwrap_or(false);
                                if any_busy {
                                    skipped_busy_skeletons += 1;
                                    continue;
                                }
                                if dry_run {
                                    if !json {
                                        println!(
                                            "  [dry-run] would remove orphaned repo skeleton cache {}",
                                            p.display()
                                        );
                                    }
                                    removed_skeletons += 1;
                                } else if vepo_project::cache_prune::remove_owned_pool_contents(
                                    &p,
                                    &|d| {
                                        if d.join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
                                            .is_file()
                                        {
                                            vepo_project::btrfs_snapshot::remove_subvolume(d)
                                        } else {
                                            vepo_project::remove_dir_all_one_fs(d)
                                        }
                                    },
                                )
                                .unwrap_or(false)
                                {
                                    removed_skeletons += 1;
                                }
                            }
                        }
                    }
                }
            }

            // 2c. Retention for this repository's Slot recovery folders (`.recovery-<delta>-*`,
            //     made when a Slot reset moved local files out): remove those older than
            //     `RECOVERY_MAX_AGE_DAYS` and all but the newest `RECOVERY_KEEP_NEWEST`, naming each.
            {
                let mut recovery_bases: Vec<PathBuf> = skeleton_bases.clone();
                if let Some(parent) = active_pool.parent() {
                    if !recovery_bases.iter().any(|b| b == parent) {
                        recovery_bases.push(parent.to_path_buf());
                    }
                }
                for base in &recovery_bases {
                    for dir in vepo_project::local_files::expired_recovery_folders(base, &canon) {
                        if dry_run {
                            if !json {
                                println!(
                                    "  [dry-run] would remove old recovery folder {}",
                                    dir.display()
                                );
                            }
                        } else if fs::remove_dir_all(&dir).is_ok() && !json {
                            println!("  removed old recovery folder {}", dir.display());
                        }
                    }
                }
            }

            // 3. Prune `.vepo/artifacts/<delta_id>` directories that are not current active ref tips
            //    (removes both unreachable deltas and intermediate non-tip ancestor deltas).
            let art_dir = store.vepo_dir().join("artifacts");
            if art_dir.is_dir() {
                if let Ok(entries) = fs::read_dir(&art_dir) {
                    for entry in entries.flatten() {
                        let name = entry.file_name().to_string_lossy().to_string();
                        if !live_ref_tips.contains(&name) {
                            if dry_run {
                                if !json {
                                    println!(
                                        "  [dry-run] would remove orphaned artifact dir {}",
                                        entry.path().display()
                                    );
                                }
                                removed_artifacts += 1;
                            } else if fs::remove_dir_all(entry.path()).is_ok() {
                                removed_artifacts += 1;
                            }
                        }
                    }
                }
            }

            let prefix = if dry_run {
                "GC dry-run: would remove"
            } else {
                "GC complete: removed"
            };
            let mut removed_extra = 0usize;
            if all {
                for skels_root in &skeleton_bases {
                    if let Ok(entries) = fs::read_dir(skels_root) {
                        for entry in entries.flatten() {
                            let p = entry.path();
                            if p.is_dir() && !p.join(".vepo-repo-root").is_file() {
                                let is_empty = fs::read_dir(&p)
                                    .map(|mut rd| rd.next().is_none())
                                    .unwrap_or(false);
                                if is_empty {
                                    if dry_run {
                                        if !json {
                                            println!(
                                                "  [dry-run] would remove empty skeleton dir {}",
                                                p.display()
                                            );
                                        }
                                        removed_extra += 1;
                                    } else if fs::remove_dir(&p).is_ok() {
                                        removed_extra += 1;
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // `~/.cache/vepo/{cargo-target,dep-envs}`: age + size LRU policy (`[cache]` in
            // vepo.toml, `VEPO_CACHE_*` env), never touching live leases. `--all-caches` removes
            // every non-live entry instead.
            let mut cache_report = vepo_project::cache_prune::PruneReport::default();
            if all {
                let cfg = VepoConfig::load(&repo_root);
                let policy = if all_caches {
                    vepo_project::cache_prune::CachePolicy::wipe_all()
                } else {
                    vepo_project::cache_prune::CachePolicy::resolve(
                        cfg.cache.max_size_gb,
                        cfg.cache.max_age_days,
                        &|k| std::env::var(k).ok(),
                    )
                };
                cache_report =
                    vepo_project::cache_prune::prune(&vepo_project::cache_prune::PruneOptions {
                        cache_root: vepo_project::cache_prune::default_cache_root(),
                        cargo_target_root: vepo_project::cache_prune::cargo_target_base(),
                        dep_envs_root: vepo_project::cache_prune::dep_envs_base(),
                        pool_bases: vepo_project::cache_prune::default_pool_bases(),
                        policy,
                        now: std::time::SystemTime::now(),
                        dry_run,
                        protected: vepo_project::cache_prune::protected_from_env(),
                    });
                if cache_report.locked && !json {
                    println!("  cache prune skipped: another prune holds ~/.cache/vepo/.prune.lock");
                }
                if dry_run && !json {
                    for e in &cache_report.removed {
                        println!(
                            "  [dry-run] would remove cache entry {} ({} bytes)",
                            e.path.display(),
                            e.bytes
                        );
                    }
                }
                removed_extra += cache_report.removed.len();
                skipped_busy_skeletons += cache_report.skipped_live.len();
            }

            // 4. Prune stale `.tri` trigram indexes for this repo (keep only current HEAD's `.tri`).
            let index_base = std::env::var_os("VEPO_INDEX_DIR")
                .map(PathBuf::from)
                .or_else(|| {
                    std::env::var_os("HOME").map(|home| {
                        PathBuf::from(home)
                            .join(".cache")
                            .join("vepo")
                            .join("indexes")
                    })
                })
                .unwrap_or_else(|| std::env::temp_dir().join("vepo-indexes"));
            let repo_index_dir = index_base.join(&repo_hash);
            let head_tri = format!("{}.tri", &head[..head.len().min(16)]);
            let mut removed_indexes = 0usize;
            let mut index_bytes_freed = 0u64;
            if repo_index_dir.is_dir() {
                if let Ok(entries) = fs::read_dir(&repo_index_dir) {
                    for entry in entries.flatten() {
                        let p = entry.path();
                        if !p.is_file() {
                            continue;
                        }
                        let fname = entry.file_name().to_string_lossy().to_string();
                        if !fname.ends_with(".tri") || fname == head_tri {
                            continue;
                        }
                        let sz = fs::metadata(&p).map(|m| m.len()).unwrap_or(0);
                        if dry_run {
                            if !json {
                                println!(
                                    "  [dry-run] would remove stale trigram index {} ({sz} bytes)",
                                    p.display()
                                );
                            }
                            removed_indexes += 1;
                            index_bytes_freed = index_bytes_freed.saturating_add(sz);
                        } else if fs::remove_file(&p).is_ok() {
                            removed_indexes += 1;
                            index_bytes_freed = index_bytes_freed.saturating_add(sz);
                        }
                    }
                }
            }

            // 5. Prune unreachable deltas, sweep unreferenced `.vepo/objects/` CAS blobs, and compact SQLite.
            // On `--dry-run`, do NOT delete CAS blobs or run VACUUM.
            let (pruned_deltas, pruned_blobs, store_bytes_freed) =
                if let Some(ref guard) = gc_guard {
                    store.gc_prune_unreferenced_locked(false, guard)?
                } else {
                    (0usize, 0usize, 0u64)
                };
            let freed_bytes = store_bytes_freed
                .saturating_add(index_bytes_freed)
                .saturating_add(cache_report.bytes_freed);

            if json {
                println!(
                    "{}",
                    serde_json::to_string_pretty(&serde_json::json!({
                        "dry_run": dry_run,
                        "removed_skeletons": removed_skeletons,
                        "removed_artifacts": removed_artifacts,
                        "removed_extra": removed_extra,
                        "pruned_landed": pruned_landed,
                        "skipped_busy_skeletons": skipped_busy_skeletons,
                        "pruned_deltas": pruned_deltas,
                        "pruned_blobs": pruned_blobs,
                        "removed_indexes": removed_indexes,
                        "freed_bytes": freed_bytes,
                        "cache": {
                            "removed_entries": cache_report.removed.iter().map(|e| serde_json::json!({
                                "path": e.path.display().to_string(),
                                "bytes": e.bytes,
                            })).collect::<Vec<_>>(),
                            "freed_bytes": cache_report.bytes_freed,
                            "skipped_live": cache_report.skipped_live.len(),
                            "total_bytes_before": cache_report.total_bytes_before,
                            "total_bytes_after": cache_report.total_bytes_after,
                            "locked": cache_report.locked,
                        },
                    }))?
                );
            } else {
                println!(
                    "{prefix} {removed_skeletons} stale skeleton dir(s), {removed_artifacts} orphaned artifact dir(s), {removed_extra} extra cache dir(s), {pruned_landed} landed delta(s), {pruned_deltas} unreachable delta(s), {pruned_blobs} unreferenced blob(s), {removed_indexes} stale index(es) (freed {freed_bytes} bytes, skipped {skipped_busy_skeletons} busy)."
                );
            }
        }
        Cmd::CachePrune { auto } => {
            lease::run_cache_prune(&repo_root, auto);
        }
        Cmd::SeedTarget { repo, slot } => {
            let _ = vepo_project::cargo_target::seed_in_background(&repo, slot);
        }
        Cmd::List => {
            let store = VepoStore::open_readonly(&repo_root)?;
            let refs = store.list_refs()?;
            if refs.is_empty() {
                println!("(no deltas)");
            } else {
                for (name, id) in refs {
                    let d = store.get_delta(&id)?;
                    let c_str = if d.has_conflicts() {
                        format!(" [{} CONFLICTS]", d.conflicts.len())
                    } else {
                        String::new()
                    };
                    println!(
                        "{:<20} {}  ({} ops){}",
                        name,
                        id.short(),
                        d.ops.len(),
                        c_str
                    );
                }
            }
        }
        Cmd::Log { target, limit } => {
            let store = VepoStore::open(&repo_root)?;
            for d in store.history(&target, limit)? {
                println!(
                    "{}  {}  [{}]  ({} ops, {} conflicts)  {}",
                    d.id.short(),
                    d.provenance.created_at.format("%Y-%m-%d %H:%M:%S"),
                    d.provenance.author,
                    d.ops.len(),
                    d.conflicts.len(),
                    d.provenance.message
                );
            }
        }
        Cmd::Op { sub } => match sub {
            OpCmd::Log {
                limit,
                ref_name,
                json,
            } => {
                let store = VepoStore::open(&repo_root)?;
                let entries = store.list_op_log(limit, ref_name.as_deref())?;
                if json {
                    println!("{}", serde_json::to_string_pretty(&entries)?);
                } else if entries.is_empty() {
                    println!("(no operations recorded)");
                } else {
                    for e in entries {
                        let old_s = e
                            .old_delta_id
                            .as_deref()
                            .map(|s| &s[..s.len().min(12)])
                            .unwrap_or("<none>");
                        let new_s = e
                            .new_delta_id
                            .as_deref()
                            .map(|s| &s[..s.len().min(12)])
                            .unwrap_or("<deleted>");
                        println!(
                            "#{:<4} {}  {:<6}  {:<18}  {} -> {}",
                            e.id, e.timestamp, e.action, e.ref_name, old_s, new_s
                        );
                    }
                }
            }
        },
        Cmd::Undo {
            op_id,
            ref_name,
            force,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let undone = store.undo_op(op_id, ref_name.as_deref(), force)?;
            let restored = undone
                .old_delta_id
                .as_deref()
                .map(|s| &s[..s.len().min(12)])
                .unwrap_or("<deleted>");
            println!(
                "Undid op #{} ({} `{}`): restored to {}",
                undone.id, undone.action, undone.ref_name, restored
            );
        }
        Cmd::Rewind {
            target,
            steps_pos,
            steps,
        } => {
            let n = steps.or(steps_pos).unwrap_or(1);
            let store = VepoStore::open(&repo_root)?;
            let d = store.rewind(&target, n)?;
            println!("Rewound `{target}` to {}", d.id.short());
        }
        Cmd::Unrecord { target, path, key } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.unrecord_op(&target, &path, &key, Some(&target))?;
            println!(
                "Unrecorded `{path}::{key}` -> `{target}` is now {} ({} ops)",
                d.id.short(),
                d.ops.len()
            );
        }
        Cmd::Read {
            target,
            path,
            lines,
            symbol,
            outline,
            line_numbers,
        } => {
            let (read_cas, d) = resolve_read_target(&repo_root, &target)?;
            let view = VirtualView::for_delta(&repo_root, &d, read_cas.cas());
            if outline {
                let syms = view.read_outline(&path)?;
                for s in syms {
                    println!(
                        "L{}-L{}  {}  {}",
                        s.start_line, s.end_line, s.kind, s.signature
                    );
                }
            } else if let Some(sym) = symbol {
                match view.read_symbol(&path, &sym)? {
                    Some((content, start_line, _end_line)) => {
                        for (idx, line) in content.lines().enumerate() {
                            println!("{}: {line}", start_line + idx);
                        }
                    }
                    None => bail!("symbol `{sym}` not found in `{path}` on `{target}`"),
                }
            } else if let Some(spec) = lines {
                let (s_str, e_str) = spec
                    .split_once(':')
                    .or_else(|| spec.split_once('-'))
                    .with_context(|| {
                        format!(
                            "invalid --lines range `{spec}` (expected start:end or start-end, e.g. 10:50)"
                        )
                    })?;
                let start: usize = s_str.parse().context("invalid start line")?;
                let end: usize = e_str.parse().context("invalid end line")?;
                if start == 0 || end < start {
                    bail!("invalid --lines range `{spec}` (1-indexed, end >= start)");
                }
                match view.read_lines_range(&path, start, end)? {
                    Some((slice, _total_lines)) => {
                        if line_numbers {
                            for (idx, line) in slice.lines().enumerate() {
                                println!("{}: {line}", start + idx);
                            }
                        } else {
                            use std::io::Write;
                            let mut out = std::io::stdout();
                            out.write_all(slice.as_bytes())?;
                            if !slice.is_empty() && !slice.ends_with('\n') {
                                out.write_all(b"\n")?;
                            }
                        }
                    }
                    None => bail!("file not found in `{target}`: {path}"),
                }
            } else {
                match view.read_file(&path)? {
                    Some((bytes, _)) => {
                        if line_numbers {
                            let text = String::from_utf8_lossy(&bytes);
                            for (idx, line) in text.lines().enumerate() {
                                println!("{}: {line}", idx + 1);
                            }
                        } else {
                            use std::io::Write;
                            std::io::stdout().write_all(&bytes)?;
                        }
                    }
                    None => bail!("file not found in `{target}`: {path}"),
                }
            }
        }
        Cmd::Grep {
            target,
            pattern,
            paths,
            max,
            def,
            ..
        } => {
            let (read_cas, d) = resolve_read_target(&repo_root, &target)?;
            let view = VirtualView::for_delta(&repo_root, &d, read_cas.cas());
            if def {
                let hits = view.find_symbols(&pattern, &paths)?;
                let total = hits.len();
                let shown: Vec<_> = if max > 0 {
                    hits.into_iter().take(max).collect()
                } else {
                    hits
                };
                let count = shown.len();
                for h in shown {
                    let tag = if h.from_delta { "[Δ]" } else { "   " };
                    println!(
                        "{tag} {}:{}: [{}] {}",
                        h.path, h.start_line, h.kind, h.signature
                    );
                }
                if max > 0 && total > max {
                    eprintln!(
                        "[vepo grep --def] truncated at {max} of {total} matches — pass a path filter or --max <N> for more"
                    );
                }
                if count == 0 {
                    return Err(CliExit::new(1, vepo_core::events::Outcome::Ok).into());
                }
            } else {
                vepo_direct::set_defer_cold_index_build(true);
                let matches = match view.grep_in_paths(&pattern, max, &paths) {
                    Ok(m) => m,
                    // An unusable pattern (invalid, or one that needs a newline) is an
                    // error, exit 2 as in grep/ripgrep, never exit 1 ("no matches").
                    Err(e @ vepo_direct::DirectError::Regex(_)) => {
                        eprintln!("vepo grep: {e}");
                        return Err(
                            CliExit::new(2, vepo_core::events::Outcome::InvalidInput).into()
                        );
                    }
                    Err(e) => return Err(e.into()),
                };
                let count = matches.len();
                for m in matches {
                    let tag = if m.from_delta { "[Δ]" } else { "   " };
                    println!("{tag} {}:{}: {}", m.path, m.line_number, m.line);
                }
                if vepo_direct::take_deferred_cold_index_build() {
                    spawn_background_index_build(&repo_root, &d.base.git_oid);
                }
                if count >= max && max > 0 {
                    eprintln!(
                        "[vepo grep] truncated at {max} matches — pass a path filter or --max <N> for more"
                    );
                }
                if count == 0 {
                    return Err(CliExit::new(1, vepo_core::events::Outcome::Ok).into());
                }
            }
        }
        Cmd::Symbols { target, path } => {
            let (read_cas, d) = resolve_read_target(&repo_root, &target)?;
            let view = VirtualView::for_delta(&repo_root, &d, read_cas.cas());
            let file_bytes = view.read_file(&path)?.map(|(b, _)| b).unwrap_or_default();
            let byte_to_line = |off: usize| -> usize {
                let capped = off.min(file_bytes.len());
                file_bytes[..capped].iter().filter(|&&b| b == b'\n').count() + 1
            };
            let mut syms = view.symbols(&path)?;
            syms.sort_by_key(|s| (s.start_byte, s.end_byte));
            for s in syms {
                let doc = if s.has_doc { " (doc)" } else { "" };
                let l1 = byte_to_line(s.start_byte);
                let l2 = byte_to_line(s.end_byte.saturating_sub(1).max(s.start_byte));
                println!(
                    "{:<32} L{}..L{} (bytes {}..{}){}",
                    s.symbol, l1, l2, s.start_byte, s.end_byte, doc
                );
            }
        }
        Cmd::Ls { target, path } => {
            let (read_cas, d) = resolve_read_target(&repo_root, &target)?;
            let view = VirtualView::for_delta(&repo_root, &d, read_cas.cas());
            let prefix = path
                .as_deref()
                .map(|p| p.trim_matches('/').to_string())
                .filter(|p| !p.is_empty());
            for f in view.list_files()? {
                if let Some(ref pre) = prefix {
                    if f != *pre && !f.starts_with(&format!("{pre}/")) {
                        continue;
                    }
                }
                println!("{f}");
            }
        }
        Cmd::Edit {
            target,
            path,
            file,
            stdin,
            replace,
            with_text,
            all,
            batch,
            message,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            if let Some(batch_src) = batch {
                let raw_json = if batch_src == "-" {
                    let mut buf = String::new();
                    std::io::stdin().read_to_string(&mut buf)?;
                    buf
                } else {
                    fs::read_to_string(&batch_src)?
                };
                let items: Vec<serde_json::Value> = serde_json::from_str(&raw_json)
                    .context("`--batch` expects a JSON array of edit objects")?;
                if items.is_empty() {
                    bail!("`--batch` array is empty");
                }
                let mut cur_ops = d.ops.clone();
                let mut file_cache: BTreeMap<String, Option<Vec<u8>>> = BTreeMap::new();
                for (idx, item) in items.iter().enumerate() {
                    let p = item["path"]
                        .as_str()
                        .with_context(|| format!("batch edit[{idx}] requires a `path` string"))?;
                    let clean_p = vepo_core::validate_rel_path(p)?;
                    let new_bytes: Vec<u8> = if let Some(needle) = item["replace"].as_str() {
                        let rep = item["with"].as_str().with_context(|| {
                            format!(
                                "batch edit[{idx}] for `{clean_p}` with `replace` requires `with`"
                            )
                        })?;
                        let replace_all = item["all"].as_bool().unwrap_or(false);
                        let cur_bytes = if let Some(cached) = file_cache.get(&clean_p) {
                            cached.clone()
                        } else {
                            let view = VirtualView::for_delta(&repo_root, &d, store.cas());
                            view.read_file(&clean_p)?.map(|(b, _)| b)
                        }
                        .with_context(|| {
                            format!(
                                "batch edit[{idx}]: file not found in delta `{target}`: {clean_p}"
                            )
                        })?;
                        let cur_str = String::from_utf8(cur_bytes).with_context(|| {
                            format!(
                                "batch edit[{idx}]: cannot use `replace` on a non-UTF-8 binary file `{clean_p}`"
                            )
                        })?;
                        let count = cur_str.matches(needle).count();
                        if count == 0 {
                            bail!("batch edit[{idx}]: `replace` target text not found in {clean_p}");
                        }
                        if count > 1 && !replace_all {
                            bail!(
                                "batch edit[{idx}]: `replace` matched {count} times in {clean_p}; set `\"all\": true`"
                            );
                        }
                        if replace_all {
                            cur_str.replace(needle, rep).into_bytes()
                        } else {
                            cur_str.replacen(needle, rep, 1).into_bytes()
                        }
                    } else if let Some(c) = item["content"].as_str() {
                        c.as_bytes().to_vec()
                    } else {
                        bail!(
                            "batch edit[{idx}] for `{clean_p}` must specify `replace`+`with` or `content`"
                        );
                    };
                    file_cache.insert(clean_p, Some(new_bytes));
                }
                // Hold the shared publication lock from the first lifted blob until the ref
                // moves, so a concurrent `vepo gc` cannot sweep the blobs in between.
                let _pub_guard = store.acquire_pub_lock()?;
                for (clean_p, new_opt) in file_cache {
                    let base_entry =
                        vepo_direct::read_base_file(&repo_root, Some(&d.base.git_oid), &clean_p)?;
                    let (base_bytes, base_exec) = match base_entry {
                        Some((b, e)) => (Some(b), e),
                        None => (None, false),
                    };
                    let lifted = vepo_lift::lift_file(
                        &clean_p,
                        base_bytes.as_deref(),
                        new_opt.as_deref(),
                        base_exec,
                        store.cas(),
                    )?;
                    cur_ops.retain(|op| op.path != clean_p);
                    cur_ops.extend(lifted);
                }
                let next = vepo_core::Delta::new(
                    vec![d.id.clone()],
                    d.base.clone(),
                    cur_ops,
                    d.conflicts.clone(),
                    Provenance::new("cli", message),
                );
                store.put_delta(&next)?;
                store.cas_ref(&target, &d.id, &next.id)?;
                println!(
                    "Updated `{target}` -> {} ({} batch edit(s), {} total ops)",
                    next.id.short(),
                    items.len(),
                    next.ops.len()
                );
                return Ok(());
            }
            let path = path.context("`<path>` is required unless `--batch` is used")?;
            let next = if let (None, Some(src)) = (&replace, &file) {
                VirtualView::edit_file_from_path(
                    &store,
                    &repo_root,
                    &d,
                    Some(&target),
                    &path,
                    src,
                    None,
                    "cli",
                    &message,
                )?
            } else {
                let content = if let Some(needle) = replace {
                    let rep = with_text.context("`--replace` requires `--with <text>`")?;
                    let view = VirtualView::for_delta(&repo_root, &d, store.cas());
                    let (cur_bytes, _) = view
                        .read_file(&path)?
                        .with_context(|| format!("file not found in delta `{target}`: {path}"))?;
                    let cur_str = String::from_utf8(cur_bytes)
                        .context("cannot use `--replace` on a non-UTF-8 binary file")?;
                    let count = cur_str.matches(&needle).count();
                    if count == 0 {
                        bail!("`--replace` target text not found in {path}");
                    }
                    if count > 1 && !all {
                        bail!("`--replace` matched {count} times in {path}; pass `--all` or include more context");
                    }
                    if all {
                        cur_str.replace(&needle, &rep).into_bytes()
                    } else {
                        cur_str.replacen(&needle, &rep, 1).into_bytes()
                    }
                } else if stdin {
                    let mut buf = Vec::new();
                    std::io::stdin().read_to_end(&mut buf)?;
                    buf
                } else {
                    bail!("pass --replace <old> --with <new>, --file <path>, or --stdin");
                };
                VirtualView::edit_file(
                    &store,
                    &repo_root,
                    &d,
                    Some(&target),
                    &path,
                    Some(&content),
                    None,
                    "cli",
                    &message,
                )?
            };
            println!(
                "Updated `{target}` -> {} ({} total ops)",
                next.id.short(),
                next.ops.len()
            );
        }
        Cmd::Rm {
            target,
            path,
            message,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let next = VirtualView::edit_file(
                &store,
                &repo_root,
                &d,
                Some(&target),
                &path,
                None,
                None,
                "cli",
                &message,
            )?;
            println!(
                "Marked `{path}` deleted in `{target}` -> {} ({} total ops)",
                next.id.short(),
                next.ops.len()
            );
        }
        Cmd::Mv {
            target,
            from,
            to,
            message,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let next =
                VirtualView::rename_file(&store, &d, Some(&target), &from, &to, "cli", &message)?;
            println!(
                "Renamed `{from}` -> `{to}` in `{target}` -> {} ({} total ops)",
                next.id.short(),
                next.ops.len()
            );
        }
        Cmd::Split { target, into, ops } => {
            let store = VepoStore::open(&repo_root)?;
            if store.get_ref_id(&into)?.is_some() {
                bail!("delta ref `{into}` already exists; drop it or choose a different `--into` name");
            }
            let d = store.resolve(&target)?;
            let wanted: std::collections::BTreeSet<String> = ops.into_iter().collect();
            let mut extracted = Vec::new();
            let mut remaining = Vec::new();
            for op in &d.ops {
                let tag = format!("{}::{}", op.path, op.key);
                if wanted.contains(&tag) || wanted.contains(&op.key) {
                    extracted.push(op.clone());
                } else {
                    remaining.push(op.clone());
                }
            }
            if extracted.is_empty() {
                bail!("no operations in `{target}` matched the requested --op selectors");
            }
            let split_delta = store.create_delta(
                Some(&into),
                vec![],
                d.base.clone(),
                extracted,
                Provenance::new("vepo-split", format!("split from `{target}`")),
            )?;
            let updated_orig = vepo_core::Delta::new(
                vec![d.id.clone()],
                d.base.clone(),
                remaining,
                d.conflicts.clone(),
                Provenance::new("vepo-split", format!("extracted ops into `{into}`")),
            );
            store.put_delta(&updated_orig)?;
            store.cas_ref(&target, &d.id, &updated_orig.id)?;
            println!(
                "Split {} op(s) from `{target}` ({} remaining) into `{into}` ({})",
                split_delta.ops.len(),
                updated_orig.ops.len(),
                split_delta.id.short()
            );
        }
        Cmd::Open {
            target,
            editor,
            poll_ms,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let mut cur = store.resolve(&target)?;
            let projector = MacWarmSkeletonProjector::new(&repo_root, &cur.base.git_oid);
            let view = VirtualView::for_delta(&repo_root, &cur, store.cas());
            let opts = MountOpts {
                capture_writes: true,
                delta_name: Some(target.clone()),
                artifact_overlay_dir: vepo_project::find_artifact_cache_dir(&store, &cur),
                ..Default::default()
            };
            let checkout = projector.mount(&view, &opts)?;
            eprintln!(
                "[vepo open] mounted `{target}` at {} — launching `{editor}` (saves auto-lift into `{target}`)",
                checkout.mount_path.display()
            );
            let mut child = std::process::Command::new(&editor)
                .arg(&checkout.mount_path)
                .spawn()
                .with_context(|| format!("failed to launch editor `{editor}`"))?;

            let classifier = vepo_project::SplitPlaneClassifier::for_repo(&repo_root);
            let poll_dur = std::time::Duration::from_millis(poll_ms);
            let mut last_hashes: BTreeMap<String, String> = BTreeMap::new();
            // Pending writes that must observe identical (size, mtime, content_hash) across two
            // consecutive polls before publishing while the editor is still running, so a
            // truncate-then-write editor does not publish a 0-byte or half-written file.
            type PendingSettle = (Option<(u64, Option<std::time::SystemTime>)>, String);
            let mut pending_settle: BTreeMap<String, PendingSettle> = BTreeMap::new();
            // Each path's ops as the Slot's files reflect them: the Delta this session
            // mounted, then every save it recorded. A path whose ops in `target` differ was
            // changed by another writer, and this session's files do not contain that change.
            let mut seen_ops = mount::group_ops(&cur.ops);
            // Paths whose latest save is not in `target`.
            let mut unrecorded = std::collections::BTreeSet::<String>::new();

            let mut head_warned = false;
            loop {
                let done = child.try_wait()?.is_some();
                let captured = vepo_project::CaptureStamp::begin(&checkout, &cur.base.git_oid).and_then(|stamp| {
                    let raw = projector.capture_writes(&checkout);
                    stamp.verify(&checkout, &cur.base.git_oid).map(|()| raw)
                });
                let raw = match captured {
                    Ok(raw) => {
                        head_warned = false;
                        raw?
                    }
                    Err(moved) => {
                        if done {
                            let saved = vepo_project::slot_head::preserve_slot(&checkout)?;
                            bail!("{} Unsaved files preserved at {}", moved.message(&saved, &target), saved.display());
                        }
                        if !head_warned {
                            eprintln!("vepo: {}", moved.message(&checkout.mount_path, &target));
                            head_warned = true;
                        }
                        std::thread::sleep(poll_dur);
                        continue;
                    }
                };
                {
                    // This round's saves: path -> lifted ops (none when it is back at the base).
                    let mut saved: BTreeMap<String, Vec<vepo_core::DeltaOp>> = BTreeMap::new();
                    // Shared publication lock, held from the first blob `lift_file` writes
                    // until the ref points at the new Delta, so a concurrent `vepo gc` cannot
                    // sweep the blobs in between. Released before the poll sleep below.
                    let mut pub_guard = None;
                    let mut seen_this_poll = std::collections::BTreeSet::<String>::new();
                    for w in raw.writes {
                        if classifier.is_artifact(&w.path, false) {
                            continue;
                        }
                        let h = match &w.content {
                            Some(b) => vepo_core::HashId::from_bytes(b).0,
                            None => "<deleted>".to_string(),
                        };
                        if last_hashes.get(&w.path) == Some(&h) {
                            pending_settle.remove(&w.path);
                            continue;
                        }
                        if !done {
                            seen_this_poll.insert(w.path.clone());
                            let disk_stat = fs::symlink_metadata(checkout.mount_path.join(&w.path))
                                .ok()
                                .map(|m| (m.len(), m.modified().ok()));
                            let snap = (disk_stat, h.clone());
                            if pending_settle.get(&w.path) != Some(&snap) {
                                pending_settle.insert(w.path.clone(), snap);
                                continue;
                            }
                        }
                        pending_settle.remove(&w.path);
                        last_hashes.insert(w.path.clone(), h);
                        let base_b = vepo_direct::read_base_file(
                            &repo_root,
                            Some(&cur.base.git_oid),
                            &w.path,
                        )?
                        .map(|(b, _)| b);
                        if pub_guard.is_none() {
                            pub_guard = Some(store.acquire_pub_lock()?);
                        }
                        let lifted = vepo_lift::lift_file(
                            &w.path,
                            base_b.as_deref(),
                            w.content.as_deref(),
                            w.executable,
                            store.cas(),
                        )?;
                        saved.insert(w.path, lifted);
                    }
                    if !done {
                        pending_settle.retain(|p, _| seen_this_poll.contains(p));
                    }
                    if !saved.is_empty() {
                        test_publish_barrier("open");
                        // Publish on the current tip of `target`. If another writer moved the
                        // ref, rebuild the save on the new tip and try again.
                        let mut tip = cur.clone();
                        for _ in 0..4 {
                            let theirs = mount::group_ops(&tip.ops);
                            saved.retain(|p, _| {
                                if theirs.get(p) == seen_ops.get(p) {
                                    return true;
                                }
                                eprintln!(
                                    "[vepo open] save of `{p}` was not recorded in `{target}`: another writer changed it in `{target}` during this session. Your file is left as is in {}.",
                                    checkout.mount_path.display()
                                );
                                unrecorded.insert(p.clone());
                                false
                            });
                            if saved.is_empty() {
                                cur = tip;
                                break;
                            }
                            let mut ops = tip.ops.clone();
                            ops.retain(|op| !saved.contains_key(&op.path));
                            ops.extend(saved.values().flatten().cloned());
                            let next = vepo_core::Delta::new(
                                vec![tip.id.clone()],
                                tip.base.clone(),
                                ops,
                                tip.conflicts.clone(),
                                Provenance::new("vepo-open", format!("IDE save in {editor}")),
                            );
                            match store.put_delta_and_cas_ref(&next, &target, &tip.id) {
                                Ok(_) => {
                                    eprintln!(
                                        "[vepo open] auto-lifted save -> `{target}` ({})",
                                        next.id.short()
                                    );
                                    for (p, ops) in std::mem::take(&mut saved) {
                                        unrecorded.remove(&p);
                                        if ops.is_empty() {
                                            seen_ops.remove(&p);
                                        } else {
                                            seen_ops.insert(p, ops);
                                        }
                                    }
                                    cur = next;
                                    break;
                                }
                                Err(vepo_core::StoreError::ConcurrentUpdate { .. }) => {
                                    match store.resolve_ref_delta(&target)? {
                                        Some(latest)
                                            if latest.base.git_oid == tip.base.git_oid =>
                                        {
                                            tip = latest;
                                        }
                                        other => {
                                            let why = if other.is_some() {
                                                "was moved to another base commit"
                                            } else {
                                                "no longer names a Delta"
                                            };
                                            for p in std::mem::take(&mut saved).into_keys() {
                                                eprintln!(
                                                    "[vepo open] save of `{p}` was not recorded: `{target}` {why}. Your file is left as is in {}.",
                                                    checkout.mount_path.display()
                                                );
                                                unrecorded.insert(p);
                                            }
                                            break;
                                        }
                                    }
                                }
                                Err(e) => return Err(e.into()),
                            }
                        }
                        if !saved.is_empty() {
                            // Out of retries: forget the hashes so the next poll tries again.
                            eprintln!(
                                "[vepo open] save of {} is not recorded yet: `{target}` kept changing; trying again.",
                                saved
                                    .keys()
                                    .map(|p| format!("`{p}`"))
                                    .collect::<Vec<_>>()
                                    .join(", ")
                            );
                            for p in saved.into_keys() {
                                last_hashes.remove(&p);
                                unrecorded.insert(p);
                            }
                        }
                    }
                    drop(pub_guard);
                }
                if done {
                    break;
                }
                std::thread::sleep(poll_dur);
            }
            if !unrecorded.is_empty() {
                // Hand the files back instead of deleting them with the Slot.
                let kept = vepo_project::slot_head::preserve_slot(&checkout)?;
                bail!(
                    "saves of {} were not recorded in `{target}`. Unsaved files preserved at {}",
                    unrecorded
                        .iter()
                        .map(|p| format!("`{p}`"))
                        .collect::<Vec<_>>()
                        .join(", "),
                    kept.display()
                );
            }
            projector.unmount(checkout)?;
        }
        Cmd::Diff {
            target,
            paths,
            ops_only,
            stat,
            integration,
            tool,
        } => {
            let store = VepoStore::open_readonly(&repo_root)?;
            let d = store.resolve(&target)?;
            if integration {
                let review = assumptions::compute_integration_review(&store, &d);
                println!("{}", serde_json::to_string_pretty(&review)?);
                return Ok(());
            }
            let matches_filter = |p: &str| -> bool {
                if paths.is_empty() {
                    return true;
                }
                paths.iter().any(|f| {
                    let norm = f.trim_end_matches('/');
                    p == norm || p.starts_with(&format!("{norm}/"))
                })
            };
            if let Some(tool_cmd) = tool {
                let parts: Vec<&str> = tool_cmd.split_whitespace().collect();
                if parts.is_empty() {
                    bail!("--tool requires a non-empty command");
                }
                let nanos = std::time::SystemTime::now()
                    .duration_since(std::time::UNIX_EPOCH)
                    .map(|d| d.as_nanos())
                    .unwrap_or(0);
                let tmp_root = std::env::temp_dir().join(format!(
                    "vepo-diff-{}-{}",
                    std::process::id(),
                    nanos
                ));
                struct CleanupDir(PathBuf);
                impl Drop for CleanupDir {
                    fn drop(&mut self) {
                        let _ = fs::remove_dir_all(&self.0);
                    }
                }
                let base_dir = tmp_root.join("base");
                let delta_dir = tmp_root.join("delta");
                fs::create_dir_all(&base_dir)?;
                fs::create_dir_all(&delta_dir)?;
                let _guard = CleanupDir(tmp_root);

                let view = VirtualView::for_delta(&repo_root, &d, store.cas());
                for path in view.touched_paths() {
                    if !matches_filter(&path) {
                        continue;
                    }
                    let Ok(clean) = vepo_core::validate_rel_path(&path) else {
                        continue;
                    };
                    if let Some((bytes, _)) =
                        vepo_direct::read_base_file(&repo_root, Some(&d.base.git_oid), &clean)?
                    {
                        let dst = base_dir.join(&clean);
                        if let Some(p) = dst.parent() {
                            fs::create_dir_all(p)?;
                        }
                        fs::write(&dst, &bytes)?;
                    }
                    if let Some((bytes, _)) = view.read_file(&clean)? {
                        let dst = delta_dir.join(&clean);
                        if let Some(p) = dst.parent() {
                            fs::create_dir_all(p)?;
                        }
                        fs::write(&dst, &bytes)?;
                    }
                }
                let status = std::process::Command::new(parts[0])
                    .args(&parts[1..])
                    .arg(&base_dir)
                    .arg(&delta_dir)
                    .status()
                    .with_context(|| format!("failed to launch diff tool `{tool_cmd}`"))?;
                if let Some(code) = status.code() {
                    // Diff tools conventionally exit 0 (identical) or 1 (differences found);
                    // propagate any higher error exit code.
                    if code > 1 {
                        return Err(
                            CliExit::new(code, vepo_core::events::Outcome::CommandFailed).into(),
                        );
                    }
                }
                return Ok(());
            }
            let filtered_ops: Vec<_> = d.ops.iter().filter(|op| matches_filter(&op.path)).collect();
            println!(
                "Delta {} ({} ops, {} conflicts):",
                d.id.short(),
                filtered_ops.len(),
                d.conflicts.len()
            );
            if stat {
                let mut counts: BTreeMap<&str, usize> = BTreeMap::new();
                for op in &filtered_ops {
                    *counts.entry(op.path.as_str()).or_insert(0) += 1;
                }
                for (path, n) in &counts {
                    println!("  {path:<50} | {n} op(s)");
                }
                println!(
                    " {} file(s) changed, {} op(s)",
                    counts.len(),
                    filtered_ops.len()
                );
            } else {
                for op in &filtered_ops {
                    println!("  [T{}] {} :: {}", op.tier as u8, op.path, op.key);
                }
            }
            if !ops_only && !stat {
                let view = VirtualView::for_delta(&repo_root, &d, store.cas());
                for path in view.touched_paths() {
                    if !matches_filter(&path) {
                        continue;
                    }
                    let base_opt =
                        vepo_direct::read_base_file(&repo_root, Some(&d.base.git_oid), &path)?;
                    let new_opt = view.read_file(&path)?;
                    let base_hdr = if base_opt.is_some() {
                        format!("a/{path}")
                    } else {
                        "/dev/null".to_string()
                    };
                    let new_hdr = if new_opt.is_some() {
                        format!("b/{path}")
                    } else {
                        "/dev/null".to_string()
                    };
                    let base_str = base_opt
                        .map(|(b, _)| String::from_utf8_lossy(&b).to_string())
                        .unwrap_or_default();
                    let new_str = new_opt
                        .map(|(b, _)| String::from_utf8_lossy(&b).to_string())
                        .unwrap_or_default();
                    let diff = similar::TextDiff::from_lines(&base_str, &new_str);
                    let use_color = std::io::IsTerminal::is_terminal(&std::io::stdout())
                        && std::env::var_os("NO_COLOR").is_none();
                    println!("\n--- {base_hdr}\n+++ {new_hdr}");
                    let rendered = diff.unified_diff().context_radius(3).to_string();
                    if use_color {
                        for line in rendered.lines() {
                            if line.starts_with('+') {
                                println!("\x1b[32m{line}\x1b[0m");
                            } else if line.starts_with('-') {
                                println!("\x1b[31m{line}\x1b[0m");
                            } else if line.starts_with("@@") {
                                println!("\x1b[36m{line}\x1b[0m");
                            } else {
                                println!("{line}");
                            }
                        }
                    } else {
                        print!("{rendered}");
                    }
                }
            }
        }
        Cmd::Compose {
            deltas,
            as_ref,
            drop_lockfile_conflicts,
            fail_on_conflict,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let cfg = VepoConfig::load(&repo_root);
            let refs: Vec<&str> = deltas.iter().map(String::as_str).collect();
            let mut composed =
                vepo_direct::compose_resolved(&repo_root, &store, &refs, as_ref.as_deref(), "cli")?;

            if drop_lockfile_conflicts && composed.has_conflicts() {
                let lockfiles = cfg.effective_lockfiles();
                let mut dropped_locks = Vec::new();
                let remaining_conflicts: Vec<_> = composed
                    .conflicts
                    .iter()
                    .filter(|c| {
                        if lockfiles.contains_key(&c.path) {
                            dropped_locks.push(c.path.clone());
                            false
                        } else {
                            true
                        }
                    })
                    .cloned()
                    .collect();
                if !dropped_locks.is_empty() {
                    let clean_delta = vepo_core::Delta::new(
                        vec![composed.id.clone()],
                        composed.base.clone(),
                        composed.ops.clone(),
                        remaining_conflicts,
                        Provenance::new(
                            "cli",
                            format!(
                                "drop regenerable lockfile conflicts: {}",
                                dropped_locks.join(", ")
                            ),
                        ),
                    );
                    store.put_delta(&clean_delta)?;
                    if let Some(r) = as_ref.as_deref() {
                        store.set_ref(r, &clean_delta.id)?;
                    }
                    for lf in &dropped_locks {
                        if let Some(regen) = lockfiles.get(lf) {
                            println!("  LOCKFILE `{lf}` conflict auto-dropped (regenerate with: `{regen}`)");
                        }
                    }
                    composed = clean_delta;
                }
            }

            println!(
                "Composed -> {} ({} ops, {} conflicts)",
                composed.id.short(),
                composed.ops.len(),
                composed.conflicts.len()
            );
            for c in &composed.conflicts {
                println!(
                    "  CONFLICT [{}] {} :: {} — {}",
                    c.id.short(),
                    c.path,
                    c.key,
                    c.reason
                );
            }
            if fail_on_conflict && composed.has_conflicts() {
                return Err(CliExit::new(2, vepo_core::events::Outcome::Conflict).into());
            }
        }
        Cmd::Conflicts { target, json } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            if d.conflicts.is_empty() {
                if json {
                    println!("[]");
                } else {
                    println!("No conflicts on `{target}`.");
                }
            } else if json {
                println!("{}", serde_json::to_string_pretty(&d.conflicts)?);
            } else {
                let ref_by_id: BTreeMap<String, String> = store
                    .list_refs()
                    .unwrap_or_default()
                    .into_iter()
                    .map(|(n, id)| (id.0, n))
                    .collect();
                for c in &d.conflicts {
                    println!("CONFLICT [{}] {} :: {}", c.id.short(), c.path, c.key);
                    println!("  Reason: {}", c.reason);
                    for (idx, side) in c.sides.iter().enumerate() {
                        let label = ref_by_id
                            .get(&side.delta_id.0)
                            .map(|n| format!("{n} ({})", side.delta_id.short()))
                            .unwrap_or_else(|| side.delta_id.short().to_string());
                        println!("  [side {idx}] {label}");
                        for line in format_conflict_op_preview(&side.op.op) {
                            println!("      {line}");
                        }
                    }
                    println!(
                        "  Resolve: vepo resolve {target} {} --side <0..{}> | --drop",
                        c.id.short(),
                        c.sides.len().saturating_sub(1)
                    );
                }
            }
        }
        Cmd::Resolve {
            target,
            conflict_id,
            side,
            drop,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let conflict = d
                .conflicts
                .iter()
                .find(|c| c.id.as_str() == conflict_id || c.id.short() == conflict_id)
                .context("conflict ID not found on delta")?;
            let prov = Provenance::new("cli", format!("resolve conflict {conflict_id}"));
            let resolved = if drop {
                vepo_core::resolve_conflict(&d, &conflict_id, None, prov)
                    .context("failed to resolve conflict")?
            } else if let Some(idx) = side {
                if idx >= conflict.sides.len() {
                    bail!("side index {idx} out of range");
                }
                vepo_core::resolve_conflict_side(&d, &conflict_id, idx, prov)
                    .context("failed to resolve conflict")?
            } else {
                bail!("pass --side <index> or --drop");
            };
            store.put_delta(&resolved)?;
            store.set_ref(&target, &resolved.id)?;
            println!(
                "Resolved conflict `{conflict_id}` -> `{target}` is now {} ({} remaining conflicts)",
                resolved.id.short(),
                resolved.conflicts.len()
            );
        }
        Cmd::Run {
            target,
            backend,
            vm,
            remote_host,
            remote_repo,
            sudo,
            net_isolate,
            no_sandbox,
            readonly,
            env_file,
            on_mount,
            on_teardown,
            no_capture,
            keep_artifacts,
            writable_deps,
            pty,
            manifest,
            command,
        } => {
            let code = run_in_slot(
                &repo_root,
                op_id,
                RunArgs {
                    target,
                    backend,
                    vm,
                    remote_host,
                    remote_repo,
                    sudo,
                    net_isolate,
                    no_sandbox,
                    readonly,
                    env_file,
                    on_mount,
                    on_teardown,
                    no_capture,
                    keep_artifacts,
                    writable_deps,
                    pty,
                    manifest,
                    command,
                },
            )?;
            if code != 0 {
                return Err(CliExit::new(code, vepo_core::events::Outcome::CommandFailed).into());
            }
        }
        Cmd::Check { delta, args } => {
            let cfg = VepoConfig::load(&repo_root);
            let Some(command) = cfg.check_argv(&args) else {
                bail!(
                    "no `check_cmd` configured: add e.g. `check_cmd = \"scripts/check.sh\"` to {}",
                    repo_root.join("vepo.toml").display()
                );
            };
            let target = match delta.filter(|d| !d.is_empty()).or_else(|| default_check_delta(&repo_root)) {
                Some(t) => t,
                None => bail!(
                    "no Delta given: run `vepo check <delta>` (or set VEPO_DELTA, or run inside a leased Slot)"
                ),
            };
            let started = std::time::Instant::now();
            // Verification must not write into the Delta: run with `--no-capture` (also lets
            // `<delta>` be a plain Git rev). A formatter run by `check_cmd` that rewrites sources
            // therefore changes the throwaway Slot only; check_cmd should verify (`fmt --check`),
            // not fix.
            let code = run_in_slot(
                &repo_root,
                op_id,
                RunArgs {
                    target,
                    backend: "auto".to_string(),
                    vm: None,
                    remote_host: None,
                    remote_repo: None,
                    sudo: false,
                    net_isolate: false,
                    no_sandbox: false,
                    readonly: Vec::new(),
                    env_file: None,
                    on_mount: None,
                    on_teardown: None,
                    no_capture: true,
                    keep_artifacts: false,
                    writable_deps: false,
                    pty: false,
                    manifest: None,
                    command,
                },
            )?;
            eprintln!("{}", check_summary_line(code, started.elapsed()));
            if code != 0 {
                return Err(CliExit::new(code, vepo_core::events::Outcome::CommandFailed).into());
            }
        }
        Cmd::Mount {
            target,
            path,
            poll_ms,
            backend,
            daemon,
            switch,
        } => {
            if let Some(new_delta) = switch {
                mount::cmd_mount_switch(&repo_root, &target, &new_delta)?;
            } else if daemon {
                mount::cmd_mount_daemon(&repo_root, &target, path, poll_ms, &backend)?;
            } else {
                mount::cmd_mount(&repo_root, &target, path, poll_ms, &backend)?;
            }
        }
        Cmd::Unmount { target } => {
            mount::cmd_unmount(&repo_root, &target)?;
        }
        Cmd::Fskit { sub } => match sub {
            FskitCmd::Status { json } => {
                let diag = detect_fskit_status();
                if json {
                    println!("{}", serde_json::to_string_pretty(&diag)?);
                } else {
                    println!("macOS FSKit status:");
                    println!(
                        "  os:        {} (supported={})",
                        diag.os_version.as_deref().unwrap_or("non-macos"),
                        diag.os_supported
                    );
                    println!("  framework: {}", diag.framework_present);
                    println!(
                        "  sdk:       {} (supported={})",
                        diag.sdk_version.as_deref().unwrap_or("unknown"),
                        diag.sdk_supported
                    );
                    println!(
                        "  extension: {} ({})",
                        diag.extension_registered,
                        diag.extension_path.as_deref().unwrap_or("not installed")
                    );
                    println!("  ready:     {}", diag.ready_to_mount);
                    println!("  next:      {}", diag.next_step);
                }
            }
            FskitCmd::Ls => {
                let mounts_dir = repo_root.join(".vepo/fskit/mounts");
                let mut found = 0usize;
                if let Ok(rd) = fs::read_dir(&mounts_dir) {
                    for entry in rd.flatten() {
                        let p = entry.path();
                        if p.extension().and_then(|e| e.to_str()) == Some("json") {
                            if let Ok(raw) = fs::read(&p) {
                                if let Ok(rec) = serde_json::from_slice::<FskitMountRecord>(&raw) {
                                    println!(
                                        "{}  delta={}  mount={}  dev={}",
                                        rec.mount_id,
                                        rec.delta_id,
                                        rec.mount_point.display(),
                                        rec.dev_node
                                    );
                                    found += 1;
                                }
                            }
                        }
                    }
                }
                if found == 0 {
                    println!("No active FSKit mounts.");
                }
            }
            FskitCmd::Switch {
                mount,
                target,
                discard_upper,
            } => {
                #[cfg(unix)]
                {
                    use vepo_project::vfs_server::{VfsRequest, VfsResponse, VfsSocketClient};
                    let rec_path = repo_root
                        .join(".vepo/fskit/mounts")
                        .join(format!("{mount}.json"));
                    let (sock_path, auth_token) = if rec_path.is_file() {
                        let rec: FskitMountRecord = serde_json::from_slice(&fs::read(&rec_path)?)?;
                        (rec.socket_path, rec.auth_token)
                    } else if Path::new(&mount).extension().and_then(|e| e.to_str()) == Some("json")
                    {
                        let rec: FskitMountRecord = serde_json::from_slice(&fs::read(&mount)?)?;
                        (rec.socket_path, rec.auth_token)
                    } else {
                        (PathBuf::from(&mount), String::new())
                    };
                    let mut client = VfsSocketClient::connect(&sock_path, &auth_token)
                        .with_context(|| {
                            format!("failed to connect to FSKit socket {}", sock_path.display())
                        })?;
                    let (resp, _) = client.call(
                        &VfsRequest::SwitchDelta {
                            target: target.clone(),
                            discard_upper,
                        },
                        &[],
                    )?;
                    match resp {
                        VfsResponse::OkSwitchDelta(rep) => {
                            println!(
                                "Switched FSKit mount `{mount}` -> `{}` (gen={}, applied={}, deleted={}, upper={})",
                                rep.delta_id,
                                rep.generation,
                                rep.applied_files,
                                rep.deleted_files,
                                rep.preserved_upper_entries
                            );
                        }
                        VfsResponse::Error { errno, message } => {
                            bail!("FSKit switch failed (errno={errno}): {message}");
                        }
                        other => bail!("unexpected FSKit switch response: {other:?}"),
                    }
                }
                #[cfg(not(unix))]
                {
                    let _ = (mount, target, discard_upper);
                    bail!("vepo fskit switch is only supported on macOS/Unix");
                }
            }
        },
        Cmd::Lease { sub } => match sub {
            LeaseCmd::Start { target, foreground } => {
                lease::cmd_lease_start(&repo_root, &target, foreground)?;
            }
            LeaseCmd::Checkpoint { target } => {
                lease::cmd_lease_checkpoint(&repo_root, &target, Some(op_id))?;
            }
            LeaseCmd::End {
                target,
                no_capture,
                discard_staged,
            } => {
                lease::cmd_lease_end(
                    &repo_root,
                    &target,
                    no_capture,
                    discard_staged,
                    Some(op_id),
                )?;
            }
            LeaseCmd::Ls => {
                lease::cmd_lease_ls(&repo_root)?;
            }
        },
        Cmd::Setup {
            target,
            global,
            shim_dir,
            no_shim,
            uninstall,
        } => match target.as_str() {
            "codex" => setup::setup_codex(
                &repo_root,
                global,
                shim_dir.as_deref(),
                no_shim,
                uninstall,
            )?,
            "codex-app" => setup::setup_codex_app(&repo_root, global, uninstall)?,
            "claude" => setup::setup_claude(&repo_root, global, uninstall)?,
            "t3code" => setup::setup_t3code(&repo_root, uninstall)?,
            "cursor" => setup::setup_cursor(&repo_root, global, uninstall)?,
            "windsurf" => setup::setup_windsurf(&repo_root, global, uninstall)?,
            "zed" => setup::setup_zed(&repo_root, global, uninstall)?,
            "vscode" => setup::setup_vscode(&repo_root, uninstall)?,
            "opencode" => setup::setup_opencode(&repo_root, global, uninstall)?,
            "gemini" => setup::setup_gemini(&repo_root, global, uninstall)?,
            "rg" => setup::setup_rg(shim_dir.as_deref(), uninstall)?,
            "merge-driver" => setup::setup_merge_driver(&repo_root, global, uninstall)?,
            "all" => {
                setup::setup_codex(
                    &repo_root,
                    global,
                    shim_dir.as_deref(),
                    no_shim,
                    uninstall,
                )?;
                setup::setup_claude(&repo_root, global, uninstall)?;
                setup::setup_merge_driver(&repo_root, global, uninstall)?;
                println!(
                    "GUI/IDE hydration targets also available: codex-app, t3code, cursor, windsurf, zed, vscode, opencode, gemini"
                );
            }
            other => bail!(
                "unknown setup target `{other}` (expected: codex, codex-app, claude, t3code, cursor, windsurf, zed, vscode, opencode, gemini, rg, merge-driver, or all)"
            ),
        },
        Cmd::Hydrate {
            from,
            target,
            writable_deps,
            force,
        } => {
            let target_dir = target.unwrap_or_else(|| repo_root.clone());
            let source_repo = if let Some(f) = from {
                f
            } else {
                let out = std::process::Command::new("git")
                    .arg("-C")
                    .arg(&target_dir)
                    .args(["rev-parse", "--git-common-dir"])
                    .output()?;
                if !out.status.success() {
                    bail!("pass `--from <main-repo>` or run `vepo hydrate` inside a linked Git worktree");
                }
                let raw = String::from_utf8_lossy(&out.stdout).trim().to_string();
                let common = PathBuf::from(&raw);
                let abs_common = if common.is_absolute() {
                    common
                } else {
                    target_dir.join(common)
                };
                let canon_common = fs::canonicalize(&abs_common).unwrap_or(abs_common);
                canon_common
                    .parent()
                    .map(Path::to_path_buf)
                    .context("could not infer main repository root from --git-common-dir")?
            };
            let cfg = VepoConfig::load(&source_repo);
            let rep = vepo_project::hydrate_worktree(
                &source_repo,
                &target_dir,
                &cfg.sync_files,
                writable_deps || cfg.writable_deps,
                force,
            )?;
            println!(
                "[vepo hydrate] {} node_modules, {} dist, {} sync_files in {}ms",
                rep.node_modules, rep.dist_dirs, rep.sync_files, rep.elapsed_ms
            );
        }
        Cmd::Slot { sub } => match sub {
            SlotCmd::Create {
                name,
                from_hook,
                base,
                from,
                author,
                json,
            } => {
                let name = if let Some(n) = name {
                    n
                } else if from_hook {
                    let mut buf = String::new();
                    std::io::Read::read_to_string(&mut std::io::stdin(), &mut buf)?;
                    serde_json::from_str::<serde_json::Value>(buf.trim())
                        .ok()
                        .and_then(|v| v.get("name").and_then(|s| s.as_str()).map(str::to_string))
                        .filter(|s| !s.is_empty())
                        .unwrap_or_else(|| format!("slot-{}", std::process::id()))
                } else {
                    bail!("missing <name> (pass a Delta/slot name or --from-hook)");
                };
                validate_delta_name(&name)?;
                let store = match VepoStore::open(&repo_root) {
                    Ok(s) => s,
                    Err(_) => VepoStore::init(&repo_root)?,
                };
                if let Some(existing_id) = store.get_ref_id(&name)? {
                    let existing = store.get_delta(&existing_id)?;
                    if existing.has_conflicts() {
                        bail!(
                            "cannot create slot for conflicted delta `{name}` ({} unresolved conflict(s))",
                            existing.conflicts.len()
                        );
                    }
                    if let Some(rev) = base.as_deref() {
                        let requested_oid = resolve_commit(&repo_root, rev)
                            .with_context(|| format!("failed to resolve --base `{rev}`"))?;
                        if requested_oid != existing.base.git_oid {
                            bail!(
                                "delta `{name}` already exists anchored at {}, which differs from --base `{rev}` ({}); rebase `{name}` or omit --base",
                                &existing.base.git_oid[..existing.base.git_oid.len().min(12)],
                                &requested_oid[..requested_oid.len().min(12)]
                            );
                        }
                    }
                } else if let Some(src) = from.as_deref() {
                    let src_d = store.resolve(src)?;
                    if src_d.has_conflicts() {
                        bail!(
                            "cannot fork conflicted delta `{src}` into slot `{name}` ({} unresolved conflict(s))",
                            src_d.conflicts.len()
                        );
                    }
                    store.fork(src, &name)?;
                } else {
                    let cfg = vepo_core::VepoConfig::load(&repo_root);
                    let base_oid = resolve_effective_base(&repo_root, base.as_deref(), &cfg)?;
                    store.create_delta(
                        Some(&name),
                        vec![],
                        BaseRef {
                            repo_root: repo_root.display().to_string(),
                            git_oid: base_oid,
                        },
                        vec![],
                        Provenance::new(author, format!("slot {name}")),
                    )?;
                }
                let (meta, existed) = lease::start_lease_meta(&repo_root, &name)?;
                if json {
                    let env_map = build_slot_env(&repo_root, &meta);
                    println!(
                        "{}",
                        serde_json::to_string_pretty(&serde_json::json!({
                            "delta": meta.delta,
                            "delta_id": meta.delta_id,
                            "base_oid": meta.base_oid,
                            "slot_index": meta.slot_index,
                            "path": meta.slot_dir,
                            "pid": meta.pid,
                            "reused": existed,
                            "compose_project": meta.compose_project,
                            "services": meta.services,
                            "env": env_map,
                        }))?
                    );
                } else {
                    // Bare path on stdout so `codex -C "$(vepo slot create <name>)"`
                    // and Claude Code `WorktreeCreate` hooks consume it directly.
                    println!("{}", meta.slot_dir);
                }
            }
            SlotCmd::Sync {
                target,
                from_hook,
                json,
            } => {
                let raw_target = resolve_slot_arg_or_hook(target, from_hook)?;
                let Some(raw_target) = raw_target else {
                    return Ok(());
                };
                let effective_repo = find_repo_root_from_slot_path(Path::new(&raw_target))
                    .or_else(|| find_repo_root_from_slot_path(&repo_root))
                    .unwrap_or_else(|| repo_root.clone());
                let (delta_name, slot_dir, resp) =
                    if !raw_target.contains('/') && !raw_target.starts_with('.') {
                        match lease::sync_lease_resp(&effective_repo, &raw_target, Some(op_id)) {
                            Ok(r) => {
                                let sdir = r.slot_dir.clone().unwrap_or_default();
                                (raw_target.clone(), sdir, r)
                            }
                            // A live daemon refused (unsaved Slot writes, overlap): report it,
                            // never retry by another route.
                            Err(e) if !lease::is_lease_socket_unusable(&e) => return Err(e),
                            Err(_) => {
                            let Some(meta) = lease::resolve_slot_target(&effective_repo, &raw_target)? else {
                                if from_hook {
                                    return Ok(());
                                }
                                bail!("no active slot found for `{raw_target}`");
                            };
                            let r = lease::sync_lease_resp(&effective_repo, &meta.delta, Some(op_id))?;
                            (meta.delta, meta.slot_dir, r)
                            }
                        }
                    } else {
                        let Some(meta) = lease::resolve_slot_target(&effective_repo, &raw_target)? else {
                            if from_hook {
                                return Ok(());
                            }
                            bail!("no active slot found for `{raw_target}`");
                        };
                        let r = lease::sync_lease_resp(&effective_repo, &meta.delta, Some(op_id))?;
                        (meta.delta, meta.slot_dir, r)
                    };
                if json {
                    println!(
                        "{}",
                        serde_json::to_string_pretty(&serde_json::json!({
                            "delta": delta_name,
                            "delta_id": resp.delta_id,
                            "slot_index": resp.slot_index,
                            "path": slot_dir,
                            "lifted": resp.lifted,
                            "artifacts_ignored": resp.artifacts_ignored,
                        }))?
                    );
                } else {
                    eprintln!(
                        "Synced slot `{}` (slot={}, lifted={}, artifacts_ignored={})",
                        delta_name, resp.slot_index, resp.lifted, resp.artifacts_ignored
                    );
                }
            }
            SlotCmd::Remove {
                target,
                from_hook,
                no_capture,
                discard_staged,
                drop: drop_ref,
                drop_empty,
                json,
            } => {
                let raw_target = resolve_slot_arg_or_hook(target, from_hook)?;
                let Some(raw_target) = raw_target else {
                    return Ok(());
                };
                let effective_repo = find_repo_root_from_slot_path(Path::new(&raw_target))
                    .or_else(|| find_repo_root_from_slot_path(&repo_root))
                    .unwrap_or_else(|| repo_root.clone());
                let Some(meta) = lease::resolve_slot_target(&effective_repo, &raw_target)? else {
                    if from_hook {
                        return Ok(());
                    }
                    bail!("no active slot found for `{raw_target}`");
                };
                let resp = lease::end_lease_resp(
                    &effective_repo,
                    &meta.delta,
                    !no_capture,
                    discard_staged,
                    Some(op_id),
                )?;
                let mut dropped = false;
                let mut drop_note: Option<&'static str> = None;
                if drop_ref {
                    let store = VepoStore::open(&effective_repo)?;
                    dropped = store.delete_ref(&meta.delta)?;
                } else if drop_empty {
                    let store = VepoStore::open(&effective_repo)?;
                    if let Ok(d) = store.resolve(&meta.delta) {
                        if d.ops.is_empty() {
                            dropped = store.delete_ref_if_matches(&meta.delta, &d.id)?;
                            if !dropped {
                                drop_note =
                                    Some("Task advanced during cleanup. Kept current changes.");
                            }
                        }
                    }
                }
                if json {
                    let mut payload = serde_json::json!({
                        "delta": meta.delta,
                        "slot_index": resp.slot_index,
                        "lifted": resp.lifted,
                        "artifacts_ignored": resp.artifacts_ignored,
                        "dropped": dropped,
                        "preserved_dir": resp.preserved_dir,
                        "preserved_paths": resp.preserved_paths,
                    });
                    if let Some(note) = drop_note {
                        payload["note"] = serde_json::json!(note);
                    }
                    println!("{}", serde_json::to_string_pretty(&payload)?);
                    lease::report_preserved(&meta.delta, &resp);
                } else {
                    if let Some(note) = drop_note {
                        eprintln!("[vepo] {note}");
                    }
                    eprintln!(
                        "Removed slot `{}` (slot={}, lifted={}, artifacts_ignored={}, dropped={})",
                        meta.delta, resp.slot_index, resp.lifted, resp.artifacts_ignored, dropped
                    );
                    lease::report_preserved(&meta.delta, &resp);
                }
            }
            SlotCmd::Path { target } => {
                let effective_repo = find_repo_root_from_slot_path(Path::new(&target))
                    .or_else(|| find_repo_root_from_slot_path(&repo_root))
                    .unwrap_or_else(|| repo_root.clone());
                let Some(meta) = lease::resolve_slot_target(&effective_repo, &target)? else {
                    bail!("no active slot found for `{target}`");
                };
                println!("{}", meta.slot_dir);
            }
            SlotCmd::Env { name } => {
                let effective_repo = find_repo_root_from_slot_path(Path::new(&name))
                    .or_else(|| find_repo_root_from_slot_path(&repo_root))
                    .unwrap_or_else(|| repo_root.clone());
                let Some(meta) = lease::resolve_slot_target(&effective_repo, &name)? else {
                    bail!("no active slot found for `{name}`");
                };
                let shell_escape = |s: &str| -> String {
                    s.replace('\\', "\\\\")
                        .replace('"', "\\\"")
                        .replace('$', "\\$")
                        .replace('`', "\\`")
                };
                for (k, v) in build_slot_env(&effective_repo, &meta) {
                    println!("export {k}=\"{}\"", shell_escape(&v));
                }
            }
            SlotCmd::Ls { json } => {
                let effective_repo =
                    find_repo_root_from_slot_path(&repo_root).unwrap_or_else(|| repo_root.clone());
                let leases = lease::list_active_leases(&effective_repo)?;
                if json {
                    let items: Vec<serde_json::Value> = leases
                        .iter()
                        .map(|m| {
                            serde_json::json!({
                                "delta": m.delta,
                                "delta_id": m.delta_id,
                                "base_oid": m.base_oid,
                                "slot_index": m.slot_index,
                                "path": m.slot_dir,
                                "pid": m.pid,
                            })
                        })
                        .collect();
                    println!("{}", serde_json::to_string_pretty(&items)?);
                } else if leases.is_empty() {
                    println!("(no active slots)");
                } else {
                    for meta in leases {
                        println!(
                            "{:<20} slot={}  pid={}  {}",
                            meta.delta, meta.slot_index, meta.pid, meta.slot_dir
                        );
                    }
                }
            }
            SlotCmd::Seed { base, remove, json } => {
                let effective_repo =
                    find_repo_root_from_slot_path(&repo_root).unwrap_or_else(|| repo_root.clone());
                let cfg = vepo_core::VepoConfig::load(&effective_repo);
                let base_oid = resolve_effective_base(&effective_repo, base.as_deref(), &cfg)?;
                if remove {
                    let (tree_oid, removed) =
                        vepo_project::btrfs_snapshot::remove_seed(&effective_repo, &base_oid)?;
                    if json {
                        println!(
                            "{}",
                            serde_json::to_string_pretty(&serde_json::json!({
                                "tree_oid": tree_oid,
                                "removed": removed,
                            }))?
                        );
                    } else if removed {
                        println!("Removed btrfs seed for tree {tree_oid}");
                    } else {
                        println!("No btrfs seed found for tree {tree_oid}");
                    }
                } else {
                    let report =
                        vepo_project::btrfs_snapshot::build_seed(&effective_repo, &base_oid)?;
                    if json {
                        println!(
                            "{}",
                            serde_json::to_string_pretty(&serde_json::json!({
                                "tree_oid": report.tree_oid,
                                "path": report.path.display().to_string(),
                                "reused": report.reused,
                                "total_ms": report.total_ms,
                                "checkout_ms": report.checkout_ms,
                                "settle_ms": report.settle_ms,
                                "refresh_ms": report.refresh_ms,
                            }))?
                        );
                    } else {
                        println!("{}", report.path.display());
                    }
                }
            }
        },
        Cmd::Apply { target, force } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            if d.has_conflicts() {
                bail!(
                    "cannot apply delta `{target}` with {} unresolved conflict(s)",
                    d.conflicts.len()
                );
            }
            let view = VirtualView::for_delta(&repo_root, &d, store.cas());
            let touched = view.touched_paths();
            if !force {
                let st_out = std::process::Command::new("git")
                    .arg("-C")
                    .arg(&repo_root)
                    .args(["status", "--porcelain"])
                    .output()?;
                let touched_set: std::collections::HashSet<&str> =
                    touched.iter().map(String::as_str).collect();
                for line in String::from_utf8_lossy(&st_out.stdout).lines() {
                    if line.len() < 4 {
                        continue;
                    }
                    let entry_path = line[3..].trim();
                    if touched_set.contains(entry_path) {
                        bail!(
                            "working-tree file `{entry_path}` has local changes that collide with delta `{target}`; pass --force to overwrite"
                        );
                    }
                }
            }
            let mut applied = 0usize;
            for rel in &touched {
                let clean = vepo_core::validate_rel_path(rel)?;
                let dst = repo_root.join(&clean);
                if let Some((bytes, exec)) = view.read_file(&clean)? {
                    if let Some(parent) = dst.parent() {
                        fs::create_dir_all(parent)?;
                    }
                    fs::write(&dst, &bytes)?;
                    #[cfg(unix)]
                    if exec {
                        use std::os::unix::fs::PermissionsExt;
                        let _ = fs::set_permissions(&dst, fs::Permissions::from_mode(0o755));
                    }
                } else if dst.exists() {
                    let _ = fs::remove_file(&dst);
                }
                applied += 1;
            }
            println!(
                "Applied `{target}` ({}) to working tree ({applied} file(s) as unstaged changes).",
                d.id.short()
            );
        }
        Cmd::Serve {
            target,
            port,
            poll_ms,
            command,
        }
        | Cmd::Try {
            target,
            port,
            poll_ms,
            command,
        } => {
            let is_try = is_try_cmd;
            let store = VepoStore::open(&repo_root)?;
            let cfg = VepoConfig::load(&repo_root);
            let eff_command: Vec<String> = if !command.is_empty() {
                command
            } else if let Some(ref pcmd) = cfg.preview_cmd {
                vec!["sh".to_string(), "-c".to_string(), pcmd.clone()]
            } else {
                bail!("pass `-- <command>` or configure `preview_cmd = \"...\"` in vepo.toml");
            };
            let serve_pidfile = serve_proc::pid_dir(store.vepo_dir(), &target);
            for pgid in serve_proc::reap_stale(&serve_pidfile) {
                eprintln!("[vepo serve] killed stale server process group {pgid} from a previous run of `{target}`");
            }
            let mut cur = store.resolve(&target)?;
            if is_try {
                let head = current_head(&repo_root).unwrap_or_default();
                let behind = if cur.base.git_oid != head {
                    format!(
                        " [{}]",
                        vepo_git::ancestry::base_relation(&repo_root, &cur.base.git_oid, &head)
                            .describe("HEAD")
                    )
                } else {
                    String::new()
                };
                let mut counts: BTreeMap<&str, usize> = BTreeMap::new();
                for op in &cur.ops {
                    *counts.entry(op.path.as_str()).or_insert(0) += 1;
                }
                eprintln!(
                    "[vepo try] `{target}` ({}, {} file(s), {} conflict(s)){behind}",
                    cur.id.short(),
                    counts.len(),
                    cur.conflicts.len()
                );
                for (path, n) in &counts {
                    eprintln!("  {path:<50} | {n} op(s)");
                }
            }
            let projector = MacWarmSkeletonProjector::new(&repo_root, &cur.base.git_oid);
            let view = VirtualView::for_delta(&repo_root, &cur, store.cas());
            let mut opts = MountOpts {
                capture_writes: true,
                delta_name: Some(target.clone()),
                env_templates: cfg.env.clone(),
                sync_files: cfg.sync_files.clone(),
                setup_cmd: cfg.setup_cmd.clone(),
                ..Default::default()
            };
            opts.artifact_overlay_dir = vepo_project::find_artifact_cache_dir(&store, &cur);
            let checkout = projector.mount(&view, &opts)?;
            let mut cur_dep_key = MacWarmSkeletonProjector::compute_dep_env_key_from_view(&view);
            let group_ops =
                |ops: &[vepo_core::DeltaOp]| -> BTreeMap<String, Vec<vepo_core::DeltaOp>> {
                    let mut m: BTreeMap<String, Vec<vepo_core::DeltaOp>> = BTreeMap::new();
                    for op in ops {
                        m.entry(op.path.clone()).or_default().push(op.clone());
                    }
                    m
                };
            let mut cur_ops_by_path = group_ops(&cur.ops);

            let eff_port = port.unwrap_or(3000 + checkout.slot_index as u16);
            eprintln!(
                "[vepo serve] mounted `{target}` ({}) at {} (slot={}, port={})",
                cur.id.short(),
                checkout.mount_path.display(),
                checkout.slot_index,
                eff_port
            );

            let _serve_services =
                ServiceLease::start(&repo_root, checkout.slot_index, &cfg.services)?;
            #[cfg(target_os = "macos")]
            let outer_sandboxed = std::process::Command::new("sandbox-exec")
                .args(["-p", "(version 1)(allow default)", "/usr/bin/true"])
                .output()
                .map(|o| {
                    o.status.code() == Some(71)
                        && String::from_utf8_lossy(&o.stderr)
                            .contains("sandbox_apply: Operation not permitted")
                })
                .unwrap_or(false);
            let spawn_server = || -> Result<serve_proc::ServeChild> {
                let mut child_cmd = {
                    #[cfg(target_os = "macos")]
                    {
                        if outer_sandboxed {
                            eprintln!(
                                "[vepo sandbox] WARNING: outer kernel sandbox blocked nested sandbox-exec in serve; running inside slot without inner Seatbelt"
                            );
                            let mut c = std::process::Command::new(&eff_command[0]);
                            c.args(&eff_command[1..]);
                            c
                        } else {
                            let profile = vepo_project::build_macos_seatbelt_profile(
                                &repo_root,
                                &checkout.mount_path,
                                &cfg.readonly_paths,
                                false,
                            )?;
                            let mut c = std::process::Command::new("sandbox-exec");
                            c.arg("-p")
                                .arg(profile)
                                .arg(&eff_command[0])
                                .args(&eff_command[1..]);
                            c
                        }
                    }
                    #[cfg(not(target_os = "macos"))]
                    {
                        let mut c = std::process::Command::new(&eff_command[0]);
                        c.args(&eff_command[1..]);
                        c
                    }
                };
                child_cmd
                    .current_dir(&checkout.mount_path)
                    .env("PORT", eff_port.to_string())
                    .env("VEPO_DELTA", &target)
                    .env("VEPO_SLOT", checkout.slot_index.to_string())
                    .env("VEPO_PORT_OFFSET", (checkout.slot_index * 100).to_string());
                for (k, v) in _serve_services.env() {
                    child_cmd.env(k, v);
                }
                Ok(serve_proc::ServeChild::spawn(
                    &mut child_cmd,
                    &serve_pidfile,
                )?)
            };

            serve_proc::install_signal_handlers();
            let mut child = spawn_server()?;
            let poll_dur = std::time::Duration::from_millis(poll_ms);

            let mut caught_signal: Option<i32> = None;
            let exit_code = loop {
                if let Some(sig) = serve_proc::pending_signal() {
                    caught_signal = Some(sig);
                    break 128 + sig;
                }
                if let Some(status) = child.try_wait()? {
                    break status.code().unwrap_or(0);
                }
                let wake = std::time::Instant::now() + poll_dur;
                while std::time::Instant::now() < wake && serve_proc::pending_signal().is_none() {
                    std::thread::sleep(
                        wake.saturating_duration_since(std::time::Instant::now())
                            .min(std::time::Duration::from_millis(20)),
                    );
                }
                if serve_proc::pending_signal().is_some() {
                    continue;
                }

                // Poll only the ref ID while idle (1-row SQLite PK lookup, zero JSON deserialization).
                let latest_id = match store.get_ref_id(&target) {
                    Ok(Some(id)) => id,
                    _ => continue,
                };
                if latest_id != cur.id {
                    if let Ok(latest) = store.get_delta(&latest_id) {
                        let t_sync = std::time::Instant::now();
                        let latest_view = VirtualView::for_delta(&repo_root, &latest, store.cas());
                        let new_ops_by_path = group_ops(&latest.ops);
                        let base_changed = latest.base.git_oid != cur.base.git_oid;

                        let mut to_sync: std::collections::BTreeSet<String> =
                            std::collections::BTreeSet::new();
                        let mut to_revert: std::collections::BTreeSet<String> =
                            std::collections::BTreeSet::new();

                        if base_changed {
                            // If the delta was rebased onto a new base commit, include paths changed between bases.
                            if let Ok(diff_out) = std::process::Command::new("git")
                                .arg("-C")
                                .arg(&repo_root)
                                .args([
                                    "diff",
                                    "--name-only",
                                    &cur.base.git_oid,
                                    &latest.base.git_oid,
                                ])
                                .output()
                            {
                                if diff_out.status.success() {
                                    for line in String::from_utf8_lossy(&diff_out.stdout).lines() {
                                        if !line.is_empty() {
                                            if new_ops_by_path.contains_key(line) {
                                                to_sync.insert(line.to_string());
                                            } else {
                                                to_revert.insert(line.to_string());
                                            }
                                        }
                                    }
                                }
                            }
                            for p in cur_ops_by_path.keys() {
                                if !new_ops_by_path.contains_key(p) {
                                    to_revert.insert(p.clone());
                                }
                            }
                            for p in new_ops_by_path.keys() {
                                to_sync.insert(p.clone());
                            }
                        } else {
                            // Proportional sync: touch ONLY paths whose ops actually changed or were removed.
                            for (p, old_ops) in &cur_ops_by_path {
                                match new_ops_by_path.get(p) {
                                    None => {
                                        to_revert.insert(p.clone());
                                    }
                                    Some(new_ops) if new_ops != old_ops => {
                                        to_sync.insert(p.clone());
                                    }
                                    Some(_) => {}
                                }
                            }
                            for p in new_ops_by_path.keys() {
                                if !cur_ops_by_path.contains_key(p) {
                                    to_sync.insert(p.clone());
                                }
                            }
                        }

                        // Revert removed paths (e.g. via rewind/unrecord) or update base-changed paths
                        for old_p in &to_revert {
                            if let Ok(clean) = vepo_core::validate_rel_path(old_p) {
                                let dst = checkout.mount_path.join(&clean);
                                let _ = fs::remove_file(&dst);
                                if let Ok(Some((base_b, _))) = vepo_direct::read_base_file(
                                    &repo_root,
                                    Some(&latest.base.git_oid),
                                    &clean,
                                ) {
                                    if let Some(parent) = dst.parent() {
                                        let _ = fs::create_dir_all(parent);
                                    }
                                    let _ = fs::write(&dst, &base_b);
                                }
                            }
                        }

                        // Sync only changed/new paths from latest Delta
                        for rel in &to_sync {
                            if let Ok(clean) = vepo_core::validate_rel_path(rel) {
                                let dst = checkout.mount_path.join(&clean);
                                if let Ok(Some((bytes, _))) = latest_view.read_file(&clean) {
                                    if let Some(parent) = dst.parent() {
                                        let _ = fs::create_dir_all(parent);
                                    }
                                    let _ = fs::write(&dst, &bytes);
                                } else {
                                    let _ = fs::remove_file(&dst);
                                }
                            }
                        }

                        let new_dep_key =
                            MacWarmSkeletonProjector::compute_dep_env_key_from_view(&latest_view);
                        if new_dep_key != cur_dep_key {
                            eprintln!(
                                "[vepo serve] dependencies changed on `{target}` — syncing install and restarting server..."
                            );
                            child.stop();
                            match projector.sync_slot_deps(
                                &checkout.mount_path,
                                &latest_view,
                                &opts,
                            ) {
                                Ok(()) => {
                                    cur_dep_key = new_dep_key;
                                    // A signal that arrived during the sync means: clean up, do not respawn.
                                    if serve_proc::pending_signal().is_none() {
                                        child = spawn_server()?;
                                    }
                                }
                                Err(e) => {
                                    eprintln!(
                                        "[vepo serve] WARNING: dependency sync failed — preview is STALE: {e}"
                                    );
                                    // A signal that arrived during the sync means: clean up, do not respawn.
                                    if serve_proc::pending_signal().is_none() {
                                        child = spawn_server()?;
                                    }
                                }
                            }
                        }

                        let synced_count = to_sync.len() + to_revert.len();
                        eprintln!(
                            "[vepo serve] live-synced `{target}` -> {} ({} file(s) changed) in {}ms",
                            latest.id.short(),
                            synced_count,
                            t_sync.elapsed().as_millis()
                        );
                        cur = latest;
                        cur_ops_by_path = new_ops_by_path;
                    }
                }
            };

            child.stop();
            projector.unmount(checkout)?;
            if is_try {
                eprintln!("[vepo try] Next steps:");
                eprintln!("  Accept:  vepo land {target} --delete -m \"land {target}\"");
                eprintln!("  Discard: vepo drop {target}");
            }
            if caught_signal.is_some() || exit_code != 0 {
                return Err(
                    CliExit::new(exit_code, vepo_core::events::Outcome::CommandFailed).into(),
                );
            }
        }
        Cmd::Rebase {
            target,
            onto,
            force,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let out = std::process::Command::new("git")
                .arg("-C")
                .arg(&repo_root)
                .args(["rev-parse", "--verify", &onto])
                .output()?;
            if !out.status.success() {
                bail!(
                    "failed to resolve `{onto}`: {}",
                    String::from_utf8_lossy(&out.stderr).trim()
                );
            }
            let new_oid = String::from_utf8_lossy(&out.stdout).trim().to_string();
            if d.base.git_oid == new_oid {
                println!(
                    "`{target}` is already anchored at {}",
                    &new_oid[..new_oid.len().min(12)]
                );
                return Ok(());
            }
            check_rebase_relation(&repo_root, &target, &d.base.git_oid, &new_oid, &onto, force)?;
            // Never move a line's base under unsaved work in the User Primary Workspace.
            if let Some(msg) = workspace_mgr::rebase_refusal(&repo_root, &store, &target) {
                eprintln!("Error: {msg}");
                return Err(CliExit::new(7, vepo_core::events::Outcome::CommandFailed).into());
            }

            let new_delta = {
                // Hold the shared publication lock from the first re-lifted blob until the
                // ref moves, so a concurrent `vepo gc` cannot sweep the blobs in between.
                let _pub_guard = store.acquire_pub_lock()?;
                let new_delta =
                    rebase_delta_onto(&repo_root, &store, &target, &d, &new_oid, &onto)?;
                store.cas_ref(&target, &d.id, &new_delta.id)?;
                new_delta
            };
            println!(
                "Rebased `{target}` onto {} -> {} ({} ops, {} conflicts)",
                &new_oid[..new_oid.len().min(12)],
                new_delta.id.short(),
                new_delta.ops.len(),
                new_delta.conflicts.len()
            );
            for c in &new_delta.conflicts {
                println!(
                    "  CONFLICT [{}] {} :: {} — {}",
                    c.id.short(),
                    c.path,
                    c.key,
                    c.reason
                );
            }
        }
        Cmd::Verify {
            deltas,
            mode,
            policy,
            test_paths,
            test_ops,
            test_ids,
            ablate,
            ablate_all,
            allow_opaque_exit_code,
            json,
            backend,
            vm,
            manifest,
            command,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let cfg = VepoConfig::load(&repo_root);
            let (effective_cmd, effective_mode, policy_digest) = if let Some(ref pname) = policy {
                let pol = cfg
                    .verify
                    .get(pname)
                    .ok_or_else(|| anyhow::anyhow!("POLICY_REQUIRED: unknown policy `{pname}` in vepo.toml"))?;
                let cmd = if !command.is_empty() {
                    command.clone()
                } else {
                    pol.command.clone()
                };
                if cmd.is_empty() {
                    bail!("POLICY_REQUIRED: policy `{pname}` has no command");
                }
                let m = if mode != "standard" {
                    mode.clone()
                } else {
                    pol.mode.clone()
                };
                (cmd, m, pol.policy_digest())
            } else if !command.is_empty() {
                let default_ev = if mode == "counterfactual" {
                    vepo_core::EvidenceLevel::StructuredTestIds
                } else {
                    vepo_core::EvidenceLevel::ExitCodeOnly
                };
                let pd = verify_engine::compute_ad_hoc_policy_digest(&mode, &command, default_ev);
                (command.clone(), mode.clone(), pd)
            } else if let Some(pol) = cfg.verify.get("default") {
                (pol.command.clone(), pol.mode.clone(), pol.policy_digest())
            } else {
                bail!("POLICY_REQUIRED: specify `--policy <name>` or `-- <cmd...>`");
            };

            let refs: Vec<&str> = deltas.iter().map(String::as_str).collect();
            let mut pinned_ids = Vec::new();
            for r in &refs {
                if let Ok(d) = store.resolve(r) {
                    pinned_ids.push(d.id.0);
                }
            }
            let composed =
                vepo_direct::compose_resolved(&repo_root, &store, &refs, None, "vepo-verify")?;
            if composed.has_conflicts() {
                eprintln!(
                    "[vepo verify] {} structural conflict(s) detected before execution:",
                    composed.conflicts.len()
                );
                for c in &composed.conflicts {
                    eprintln!(
                        "  CONFLICT [{}] {} :: {} — {}",
                        c.id.short(),
                        c.path,
                        c.key,
                        c.reason
                    );
                }
                return Err(CliExit::new(2, vepo_core::events::Outcome::Conflict).into());
            }
            let (projector, supports_streaming) = select_projector(
                &repo_root,
                &composed.base.git_oid,
                &backend,
                &cfg,
                vm.as_deref(),
                None,
                None,
                false,
                false,
            )?;
            let advisories = assumptions::compute_advisories(
                &repo_root,
                &store,
                if deltas.len() == 1 {
                    Some(deltas[0].as_str())
                } else {
                    None
                },
                &composed,
            )
            .unwrap_or_default();

            if effective_mode == "counterfactual" {
                let matrix = verify_engine::run_counterfactual_verify(
                    &repo_root,
                    &store,
                    &cfg,
                    projector.as_ref(),
                    &composed,
                    pinned_ids,
                    policy,
                    policy_digest,
                    &effective_cmd,
                    &test_paths,
                    &test_ops,
                    &test_ids,
                    &ablate,
                    ablate_all,
                    allow_opaque_exit_code,
                    advisories,
                )?;
                let code = matrix.verdict.exit_code().as_i32();
                if json {
                    println!("{}", serde_json::to_string_pretty(&matrix)?);
                } else {
                    println!(
                        "[vepo verify --counterfactual] verdict={:?} (verdict_id={})",
                        matrix.verdict, matrix.verdict_id
                    );
                    for c in &matrix.checks {
                        println!(
                            "  {:<16} outcome={:<16} exit={} tests={} ({})",
                            c.role, c.outcome, c.exit_code, c.tests_executed, c.log_id
                        );
                    }
                }
                if code != 0 {
                    return Err(CliExit::new(code, vepo_core::events::Outcome::CommandFailed).into());
                }
            } else {
                let t0 = std::time::Instant::now();
                let verify_opts = MountOpts {
                    services: cfg.services.clone(),
                    sync_files: cfg.sync_files.clone(),
                    manifest_path: manifest,
                    stream_output: supports_streaming && !json,
                    setup_cmd: cfg.setup_cmd.clone(),
                    parent_op_id: Some(op_id.to_string()),
                    ..Default::default()
                };
                let outcome = run_in_virtual_checkout(
                    projector.as_ref(),
                    &store,
                    &repo_root,
                    &composed,
                    None,
                    &effective_cmd[0],
                    &effective_cmd[1..],
                    &BTreeMap::new(),
                    &verify_opts,
                    false,
                )?;
                let rec = verify_engine::record_standard_verdict(
                    &repo_root,
                    &store,
                    &cfg,
                    &composed,
                    pinned_ids,
                    policy,
                    policy_digest,
                    &effective_cmd,
                    &outcome.exec.stdout,
                    &outcome.exec.stderr,
                    outcome.exec.exit_code,
                    outcome.new_delta_id.is_some(),
                    t0.elapsed().as_millis() as u64,
                    advisories,
                );
                if json {
                    println!("{}", serde_json::to_string_pretty(&rec)?);
                } else if !verify_opts.stream_output {
                    print!("{}", outcome.exec.stdout);
                    eprint!("{}", outcome.exec.stderr);
                }
                let cold_part = if outcome.cold_ms > 0 {
                    format!("cold={}ms ", outcome.cold_ms)
                } else {
                    String::new()
                };
                if !json {
                    eprintln!(
                        "[vepo verify] composed={} ({} ops) {cold_part}mount={}ms exec={}ms exit={}",
                        composed.id.short(),
                        composed.ops.len(),
                        outcome.mount_ms,
                        outcome.exec.duration_ms,
                        outcome.exec.exit_code
                    );
                }
                if outcome.exec.exit_code != 0 {
                    return Err(CliExit::new(
                        outcome.exec.exit_code,
                        vepo_core::events::Outcome::CommandFailed,
                    )
                    .into());
                }
            }
        }
        Cmd::Compare {
            deltas,
            cross_test,
            test_from,
            policy,
            json,
            command,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let cfg = VepoConfig::load(&repo_root);
            let effective_cmd = if !command.is_empty() {
                command
            } else if let Some(ref pname) = policy {
                cfg.verify
                    .get(pname)
                    .map(|p| p.command.clone())
                    .unwrap_or_default()
            } else {
                cfg.verify
                    .get("default")
                    .map(|p| p.command.clone())
                    .unwrap_or_default()
            };
            if effective_cmd.is_empty() {
                bail!("POLICY_REQUIRED: specify `--policy <name>` or `-- <cmd...>`");
            }
            let mut cands = Vec::new();
            for r in &deltas {
                let d = store.resolve(r)?;
                cands.push((Some(r.clone()), d));
            }
            let tf = if let Some(ref tf_ref) = test_from {
                Some((Some(tf_ref.clone()), store.resolve(tf_ref)?))
            } else {
                None
            };
            let (projector, _) = select_projector(
                &repo_root,
                &cands[0].1.base.git_oid,
                "auto",
                &cfg,
                None,
                None,
                None,
                false,
                false,
            )?;
            let res = verify_engine::run_compare(
                &repo_root,
                &store,
                &cfg,
                projector.as_ref(),
                &cands,
                cross_test,
                tf,
                &effective_cmd,
            )?;
            if json {
                println!("{}", serde_json::to_string_pretty(&res)?);
            } else {
                for cell in &res.matrix {
                    println!(
                        "test={:<16} impl={:<16} outcome={:<14} exit={} ({})",
                        cell.test_source_ref.as_deref().unwrap_or(&cell.test_source_delta_id),
                        cell.impl_ref.as_deref().unwrap_or(&cell.impl_delta_id),
                        cell.outcome,
                        cell.exit_code,
                        cell.log_id
                    );
                }
            }
        }
        Cmd::Assumptions { action } => {
            let store = VepoStore::open(&repo_root)?;
            match action {
                AssumptionsCmd::List { target, json } => {
                    let did = match target {
                        Some(ref t) => Some(store.resolve(t)?.id.0),
                        None => None,
                    };
                    let list = store.list_assumptions(did.as_deref())?;
                    if json {
                        println!("{}", serde_json::to_string_pretty(&list)?);
                    } else if list.is_empty() {
                        println!("No recorded assumptions.");
                    } else {
                        for a in list {
                            println!(
                                "{} [{:?}] query={:?} scope={:?} -> {}",
                                a.assumption_id, a.provenance, a.query, a.scope, a.result_summary
                            );
                        }
                    }
                }
                AssumptionsCmd::Drop { assumption_id } => {
                    if store.drop_assumption(&assumption_id)? {
                        println!("Dropped assumption `{assumption_id}`.");
                    } else {
                        bail!("assumption `{assumption_id}` not found");
                    }
                }
                AssumptionsCmd::Ack {
                    assumption_id,
                    for_delta,
                } => {
                    let cand_id = match for_delta {
                        Some(ref t) => store.resolve(t)?.id.0,
                        None => bail!("specify `--for <delta_id|ref>`"),
                    };
                    store.ack_assumption(&assumption_id, &cand_id)?;
                    println!("Acknowledged `{assumption_id}` for `{cand_id}`.");
                }
            }
        }
        Cmd::Logs {
            log_id,
            offset,
            limit,
            stream,
            json,
        } => {
            let (chunk, next_offset, eof) =
                verify_engine::read_persisted_log(&repo_root, &log_id, &stream, offset, limit)?;
            if json {
                println!(
                    "{}",
                    serde_json::to_string_pretty(&serde_json::json!({
                        "schema_version": vepo_core::SCHEMA_VERSION,
                        "log_id": log_id,
                        "chunk": chunk,
                        "next_offset": next_offset,
                        "eof": eof,
                    }))?
                );
            } else {
                print!("{chunk}");
            }
        }
        Cmd::Redo { target } => {
            let store = VepoStore::open(&repo_root)?;
            match store.redo_op(&target)? {
                Some((prev, next)) => {
                    println!("Redid `{target}`: {} -> {}", prev.short(), next.short());
                }
                None => println!("Nothing to redo for `{target}`."),
            }
        }
        Cmd::HistoryQuery {
            target,
            grep,
            fixed,
            json,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let timeline =
                assumptions::run_history_query(&repo_root, &store, &d, &grep, fixed)?;
            if json {
                println!(
                    "{}",
                    serde_json::to_string_pretty(&serde_json::json!({
                        "schema_version": vepo_core::SCHEMA_VERSION,
                        "timeline": timeline,
                    }))?
                );
            } else {
                for entry in timeline {
                    println!("{entry}");
                }
            }
        }
        Cmd::Export {
            target,
            branch,
            message,
            append,
            merge_parent,
            force,
            push,
            remote,
            pr,
            title,
            body,
            body_file,
            base,
            draft,
            json,
        } => {
            let body = match body_file.as_deref() {
                Some("-") => {
                    let mut buf = String::new();
                    std::io::stdin().read_to_string(&mut buf)?;
                    Some(buf)
                }
                Some(path) => Some(
                    fs::read_to_string(path)
                        .with_context(|| format!("failed to read --body-file `{path}`"))?,
                ),
                None => body,
            };
            let req = export::ExportReq {
                target,
                branch,
                message,
                append,
                merge_parent,
                force,
                push: push || pr,
                remote,
                pr,
                title,
                body,
                base,
                draft,
            };
            // From a Slot the sandboxed process cannot write the repository's `.git` or reach the
            // network: let the host-side lease daemon do the export/push/PR when one is reachable.
            let out = match lease::export_via_lease(&repo_root, &req, Some(op_id))? {
                Some(out) => out,
                None => export::run_export(&repo_root, &req, false)?,
            };
            let short = &out.commit[..out.commit.len().min(12)];
            if json {
                println!(
                    "{}",
                    serde_json::to_string_pretty(&serde_json::json!({
                        "branch": out.branch,
                        "commit": out.commit,
                        "pushed": out.pushed,
                        "remote": out.remote,
                        "pr_url": out.pr_url,
                        "pr_existed": out.pr_existed,
                        "unchanged": out.unchanged,
                        "pr_error": out.pr_error,
                    }))?
                );
            } else {
                let tail = if out.unchanged {
                    " (unchanged since the last export)"
                } else {
                    ""
                };
                match &out.remote {
                    Some(r) if out.pushed => println!(
                        "Exported `{}` -> branch `{}` ({short}) and pushed to `{r}` without touching working tree{tail}",
                        out.target, out.branch
                    ),
                    _ => println!(
                        "Exported `{}` -> branch `{}` ({short}) without touching working tree{tail}",
                        out.target, out.branch
                    ),
                }
                if let Some(err) = &out.pr_error {
                    eprintln!("Pull request not opened: {err}");
                }
                if let Some(url) = &out.pr_url {
                    if out.pr_existed {
                        println!(
                            "Pull request already exists for `{}`; it was updated by the push.",
                            out.branch
                        );
                    }
                    println!("{url}");
                }
            }
            if pr && out.pr_url.is_none() {
                bail!(
                    "could not open or find a pull request for `{}` (the branch itself was pushed)",
                    out.branch
                );
            }
        }
        Cmd::Land {
            target,
            message,
            delete,
            require_verified,
            policy,
            verify_cmd,
            verdict,
            expected_head,
            expected_branch,
            include_new,
            json,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let cfg = VepoConfig::load(&repo_root);
            let d = store.resolve(&target)?;
            if d.has_conflicts() {
                bail!(
                    "UNRESOLVED_CONFLICTS: cannot land delta `{target}` with {} unresolved conflict(s)",
                    d.conflicts.len()
                );
            }
            let mut pin = vepo_git::pin_host_head(&repo_root)?;
            if let Some(ref exp_h) = expected_head {
                if pin.head_oid != *exp_h {
                    return Err(CliExit::new(4, vepo_core::events::Outcome::CommandFailed).into());
                }
            }
            if let Some(ref exp_b) = expected_branch {
                let norm = if exp_b.starts_with("refs/") {
                    exp_b.clone()
                } else {
                    format!("refs/heads/{exp_b}")
                };
                if pin.symbolic_branch_ref.as_deref() != Some(norm.as_str()) {
                    return Err(CliExit::new(4, vepo_core::events::Outcome::CommandFailed).into());
                }
                pin.symbolic_branch_ref = Some(norm);
            }
            let head = pin.head_oid.clone();
            if d.base.git_oid != head {
                bail!(
                    "{}",
                    land_base_mismatch_message(&repo_root, &target, &d.base.git_oid, &head)
                );
            }
            land_consent(&repo_root, &store, &target, &d, include_new, json)?;

            let view = VirtualView::for_delta(&repo_root, &d, store.cas());
            if require_verified {
                let manifests = verify_engine::collect_manifest_contents(&view);
                let deps_fp = cfg.compute_deps_fingerprint(&manifests);
                let tree_oid = format!("tree_{}", &d.id.0[..16.min(d.id.0.len())]);
                let (req_mode, pol_digest, cmd_vec, min_ev, hist_sens) =
                    if let Some(ref pname) = policy {
                        let pol = cfg.verify.get(pname).ok_or_else(|| {
                            anyhow::anyhow!("POLICY_REQUIRED: unknown policy `{pname}`")
                        })?;
                        (
                            pol.mode.clone(),
                            pol.policy_digest(),
                            pol.command.clone(),
                            pol.min_evidence,
                            pol.history_sensitive,
                        )
                    } else if let Some(ref vc) = verify_cmd {
                        let parts: Vec<String> = vc.split_whitespace().map(str::to_string).collect();
                        let pd = verify_engine::compute_ad_hoc_policy_digest(
                            "standard",
                            &parts,
                            vepo_core::EvidenceLevel::ExitCodeOnly,
                        );
                        (
                            "standard".to_string(),
                            pd,
                            parts,
                            vepo_core::EvidenceLevel::ExitCodeOnly,
                            false,
                        )
                    } else if let Some(pol) = cfg.verify.get("default") {
                        (
                            pol.mode.clone(),
                            pol.policy_digest(),
                            pol.command.clone(),
                            pol.min_evidence,
                            pol.history_sensitive,
                        )
                    } else if let Some(ref vid) = verdict {
                        let vrec = store.get_verdict(vid)?.ok_or_else(|| {
                            anyhow::anyhow!("VERIFY_FAILED: verdict `{vid}` not found")
                        })?;
                        (
                            vrec.mode.clone(),
                            vrec.policy_digest.clone(),
                            vrec.command.clone(),
                            vrec.evidence_level,
                            false,
                        )
                    } else {
                        return Err(CliExit::new(2, vepo_core::events::Outcome::CommandFailed).into());
                    };
                let env_fp = cfg.compute_env_fingerprint(&cmd_vec);
                let valid = if let Some(ref vid) = verdict {
                    store.get_verdict(vid)?.filter(|v| {
                        v.pinned_tree_oid == tree_oid
                            && v.policy_digest == pol_digest
                            && v.deps_fingerprint == deps_fp
                            && v.env_fingerprint == env_fp
                            && !v.runner_mutated_inputs
                            && v.evidence_level.meets(min_ev)
                            && ((v.mode == "standard" && v.verdict == "passed")
                                || (v.mode == "counterfactual"
                                    && v.verdict == "reproduced_and_fixed"))
                    })
                } else {
                    store.find_valid_verdict(
                        &tree_oid,
                        &pol_digest,
                        &deps_fp,
                        &env_fp,
                        &req_mode,
                        min_ev,
                        if hist_sens { Some(&head) } else { None },
                    )?
                };
                if valid.is_none() {
                    eprintln!(
                        "[vepo land] --require-verified failed: no valid matching verdict for `{target}` ({})",
                        d.id.short()
                    );
                    return Err(CliExit::new(6, vepo_core::events::Outcome::CommandFailed).into());
                }
            }

            let commit_msg = build_commit_message(&store, message.as_deref(), &target, &d, "Land");
            let oid = if expected_head.is_some() || expected_branch.is_some() || require_verified {
                let (author_name, author_email) = resolve_git_identity(&repo_root);
                let ts = chrono::Utc::now().timestamp();
                let c_oid = vepo_git::write_commit_in_process(
                    &repo_root,
                    &view,
                    &d.base.git_oid,
                    &author_name,
                    &author_email,
                    ts,
                    &commit_msg,
                )?;
                let touched: Vec<String> = view.touched_paths().into_iter().collect();
                match vepo_git::publish_commit_onto_head_cas(&repo_root, &pin, &c_oid, &touched) {
                    Ok(o) => o,
                    Err(vepo_git::PublishCasError::BranchMoved { .. })
                    | Err(vepo_git::PublishCasError::HeadMoved { .. }) => {
                        return Err(CliExit::new(4, vepo_core::events::Outcome::CommandFailed).into());
                    }
                    Err(vepo_git::PublishCasError::DirtyHost(msg)) => {
                        eprintln!("[vepo land] DIRTY_WORKSPACE: {msg}");
                        return Err(CliExit::new(7, vepo_core::events::Outcome::CommandFailed).into());
                    }
                    Err(e) => bail!("{e}"),
                }
            } else {
                fast_land_onto_head(&repo_root, &view, &d.base.git_oid, &commit_msg)?
            };
            let mut ref_deleted = false;
            if delete {
                if store.get_ref_id(&target)? == Some(d.id.clone()) {
                    let _ = store.delete_ref(&target);
                    ref_deleted = true;
                } else {
                    eprintln!(
                        "Warning: retained `{target}` because it was updated to a newer revision during land"
                    );
                }
            }
            if json {
                let advisories =
                    assumptions::compute_advisories(&repo_root, &store, Some(&target), &d)
                        .unwrap_or_default();
                println!(
                    "{}",
                    serde_json::to_string_pretty(&serde_json::json!({
                        "schema_version": vepo_core::SCHEMA_VERSION,
                        "commit_oid": oid,
                        "branch": pin.symbolic_branch_ref,
                        "ref_deleted": ref_deleted,
                        "advisories": advisories,
                    }))?
                );
            } else {
                println!(
                    "Landed `{target}` -> HEAD ({}){}",
                    &oid[..oid.len().min(12)],
                    if ref_deleted {
                        " [ref deleted]"
                    } else if delete {
                        " [ref retained — moved during land]"
                    } else {
                        ""
                    }
                );
            }
        }
        Cmd::Queue {
            deltas,
            verify,
            land,
            delete,
            auto_rebase,
            regen_lockfiles,
            message,
            json,
            strict,
            command,
        } => {
            #[derive(Clone, Debug)]
            struct VerifyOutcome {
                ok: bool,
                exit_code: Option<i32>,
                error_tail: Option<String>,
            }
            enum VerifyCmd {
                Direct(String, Vec<String>),
                Shell(String),
            }
            let has_shell_meta = |s: &str| -> bool {
                s.chars().any(|c| {
                    matches!(
                        c,
                        ' ' | '\t'
                            | '\n'
                            | '|'
                            | '&'
                            | ';'
                            | '<'
                            | '>'
                            | '('
                            | ')'
                            | '$'
                            | '`'
                            | '"'
                            | '\''
                            | '*'
                            | '?'
                            | '['
                            | ']'
                            | '\\'
                    )
                })
            };
            let verify_cmd: Option<VerifyCmd> = if let Some(vcmd) = verify {
                Some(VerifyCmd::Shell(vcmd))
            } else if !command.is_empty() {
                if command.len() == 1 && has_shell_meta(&command[0]) {
                    Some(VerifyCmd::Shell(command[0].clone()))
                } else {
                    Some(VerifyCmd::Direct(
                        command[0].clone(),
                        command[1..].to_vec(),
                    ))
                }
            } else {
                None
            };
            let store = VepoStore::open(&repo_root)?;
            let cfg = VepoConfig::load(&repo_root);
            let lockfiles = cfg.effective_lockfiles();
            let pinned_head = current_head(&repo_root)?;

            let mut pinned_ids: BTreeMap<String, vepo_core::HashId> = BTreeMap::new();
            let mut eligible_deltas: Vec<String> = Vec::new();
            let mut accepted: Vec<String> = Vec::new();
            let mut solo_failed: Vec<String> = Vec::new();
            let mut solo_failures: BTreeMap<String, serde_json::Value> = BTreeMap::new();
            let mut incompatible: Vec<serde_json::Value> = Vec::new();
            let mut final_verified: Option<vepo_core::Delta> = None;

            for name in &deltas {
                let d = store.resolve(name)?;
                if d.base.git_oid != pinned_head {
                    // Same rule as `vepo rebase`: only a base strictly behind HEAD is
                    // re-anchored; any other relation would drop commits the Delta is built on.
                    let rel =
                        vepo_git::ancestry::base_relation(&repo_root, &d.base.git_oid, &pinned_head);
                    if auto_rebase && !rel.is_behind() {
                        solo_failed.push(name.clone());
                        solo_failures.insert(
                            name.clone(),
                            serde_json::json!({
                                "exit_code": serde_json::Value::Null,
                                "error_tail": format!(
                                    "refusing to auto-rebase: {}",
                                    base_mismatch_message(
                                        &rel,
                                        name,
                                        &d.base.git_oid,
                                        &pinned_head,
                                        "queue it",
                                        "",
                                    )
                                ),
                                "base_relation": rel.label(),
                            }),
                        );
                        continue;
                    }
                    if auto_rebase {
                        if let Some(msg) = workspace_mgr::rebase_refusal(&repo_root, &store, name)
                        {
                            solo_failed.push(name.clone());
                            solo_failures.insert(
                                name.clone(),
                                serde_json::json!({
                                    "exit_code": serde_json::Value::Null,
                                    "error_tail": format!("refusing to auto-rebase: {msg}"),
                                }),
                            );
                            continue;
                        }
                        // Shared publication lock across re-lift and ref move (see `rebase`).
                        let _pub_guard = store.acquire_pub_lock()?;
                        let rebased = rebase_delta_onto(
                            &repo_root,
                            &store,
                            name,
                            &d,
                            &pinned_head,
                            "HEAD",
                        )?;
                        if rebased.has_conflicts() {
                            solo_failed.push(name.clone());
                            solo_failures.insert(
                                name.clone(),
                                serde_json::json!({
                                    "exit_code": serde_json::Value::Null,
                                    "error_tail": format!(
                                        "auto-rebase onto {} produced {} conflict(s)",
                                        &pinned_head[..pinned_head.len().min(12)],
                                        rebased.conflicts.len()
                                    ),
                                }),
                            );
                            continue;
                        }
                        let _ = store.cas_ref(name, &d.id, &rebased.id);
                        pinned_ids.insert(name.clone(), rebased.id.clone());
                        eligible_deltas.push(name.clone());
                    } else {
                        bail!(
                            "{}",
                            base_mismatch_message(
                                &rel,
                                name,
                                &d.base.git_oid,
                                &pinned_head,
                                "queue it",
                                " (or pass `--auto-rebase`)",
                            )
                        );
                    }
                } else {
                    pinned_ids.insert(name.clone(), d.id.clone());
                    eligible_deltas.push(name.clone());
                }
            }

            if !eligible_deltas.is_empty() {
                let (projector, _) = select_projector(
                    &repo_root,
                    &pinned_head,
                    "auto",
                    &cfg,
                    None,
                    None,
                    None,
                    false,
                    false,
                )?;
                let verify_opts = MountOpts {
                    capture_writes: false,
                    readonly_slot: true,
                    no_sandbox: cfg.sandbox.as_deref() == Some("off"),
                    direct_seatbelt: true,
                    env_templates: cfg.env.clone(),
                    services: cfg.services.clone(),
                    sync_files: cfg.sync_files.clone(),
                    setup_cmd: cfg.setup_cmd.clone(),
                    parent_op_id: Some(op_id.to_string()),
                    ..Default::default()
                };
                let verify_opts_parallel = MountOpts {
                    direct_seatbelt: false,
                    ..verify_opts.clone()
                };
                let verify_cache: std::sync::Mutex<
                    std::collections::HashMap<Vec<String>, VerifyOutcome>,
                > = std::sync::Mutex::new(std::collections::HashMap::new());
                let pinned_id_strs = |names: &[String]| -> Vec<&str> {
                    names.iter().map(|n| pinned_ids[n].0.as_str()).collect()
                };
                let compose_for_queue = |s: &VepoStore, ids: &[&str]| -> Result<vepo_core::Delta> {
                    let composed =
                        vepo_direct::compose_resolved(&repo_root, s, ids, None, "vepo-queue")?;
                    if regen_lockfiles && composed.has_conflicts() {
                        let all_lockfiles = composed
                            .conflicts
                            .iter()
                            .all(|c| lockfiles.contains_key(&c.path));
                        if all_lockfiles {
                            let clean = vepo_core::Delta::new(
                                vec![composed.id.clone()],
                                composed.base.clone(),
                                composed.ops.clone(),
                                vec![],
                                Provenance::new(
                                    "vepo-queue",
                                    "auto-drop lockfile conflicts for verification",
                                ),
                            );
                            s.put_delta(&clean)?;
                            return Ok(clean);
                        }
                    }
                    Ok(composed)
                };
                let verify_candidate_with_opts = |s: &VepoStore,
                                                  names: &[String],
                                                  cand: &vepo_core::Delta,
                                                  opts: &MountOpts|
                 -> Result<VerifyOutcome> {
                    let mut key: Vec<String> =
                        names.iter().map(|n| pinned_ids[n].0.clone()).collect();
                    key.sort();
                    key.dedup();
                    if let Some(cached) = verify_cache.lock().unwrap().get(&key).cloned() {
                        return Ok(cached);
                    }
                    let res = if cand.has_conflicts() {
                        VerifyOutcome {
                            ok: false,
                            exit_code: None,
                            error_tail: Some(format!(
                                "{} structural conflict(s)",
                                cand.conflicts.len()
                            )),
                        }
                    } else if let Some(ref vcmd) = verify_cmd {
                        let outcome = match vcmd {
                            VerifyCmd::Direct(prog, args) => run_in_virtual_checkout(
                                projector.as_ref(),
                                s,
                                &repo_root,
                                cand,
                                None,
                                prog,
                                args,
                                &BTreeMap::new(),
                                opts,
                                false,
                            )?,
                            VerifyCmd::Shell(cmd_str) => run_in_virtual_checkout(
                                projector.as_ref(),
                                s,
                                &repo_root,
                                cand,
                                None,
                                "sh",
                                &["-c".to_string(), cmd_str.clone()],
                                &BTreeMap::new(),
                                opts,
                                false,
                            )?,
                        };
                        let ok = outcome.exec.exit_code == 0;
                        let error_tail = if ok {
                            None
                        } else {
                            let raw = if !outcome.exec.stderr.trim().is_empty() {
                                outcome.exec.stderr.as_str()
                            } else {
                                outcome.exec.stdout.as_str()
                            };
                            Some(truncate_tail(raw, 1500))
                        };
                        VerifyOutcome {
                            ok,
                            exit_code: Some(outcome.exec.exit_code),
                            error_tail,
                        }
                    } else {
                        VerifyOutcome {
                            ok: true,
                            exit_code: Some(0),
                            error_tail: None,
                        }
                    };
                    verify_cache.lock().unwrap().insert(key, res.clone());
                    Ok(res)
                };
                let verify_candidate = |s: &VepoStore,
                                        names: &[String],
                                        cand: &vepo_core::Delta|
                 -> Result<VerifyOutcome> {
                    verify_candidate_with_opts(s, names, cand, &verify_opts)
                };

                // If a clean warm slot already exists, clone sibling slots BEFORE Wave 1 so
                // `cand_all`'s newly-added intent-to-add files don't pollute sibling slots.
                if verify_cmd.is_some() && eligible_deltas.len() > 1 {
                    let prewarm_n = std::thread::available_parallelism()
                        .map(|n| n.get())
                        .unwrap_or(4)
                        .min(eligible_deltas.len())
                        .max(1);
                    projector.prewarm_slots(prewarm_n);
                }

                let all_ids = pinned_id_strs(&eligible_deltas);
                let cand_all = compose_for_queue(&store, &all_ids)?;
                if verify_candidate(&store, &eligible_deltas, &cand_all)?.ok {
                    accepted = eligible_deltas.clone();
                    final_verified = Some(cand_all);
                } else {
                    // Parallel solo verification across warm flock-safe slots.
                    let solo_results: Vec<Result<VerifyOutcome>> =
                        if verify_cmd.is_some() && eligible_deltas.len() > 1 {
                            let next_idx = std::sync::atomic::AtomicUsize::new(0);
                            let slots: Vec<std::sync::Mutex<Option<Result<VerifyOutcome>>>> =
                                (0..eligible_deltas.len())
                                    .map(|_| std::sync::Mutex::new(None))
                                    .collect();
                            let num_workers = std::thread::available_parallelism()
                                .map(|n| n.get())
                                .unwrap_or(4)
                                .min(eligible_deltas.len())
                                .max(1);
                            // Pre-warm worker slots via O(1) APFS sibling clone from warm slot-0 BEFORE
                            // worker threads acquire exclusive slot locks (prevents concurrent cold rebuilds).
                            projector.prewarm_slots(num_workers);
                            std::thread::scope(|scope| {
                                for _ in 0..num_workers {
                                    scope.spawn(|| {
                                        let worker_store = VepoStore::open_readonly(&repo_root);
                                        loop {
                                            let idx = next_idx.fetch_add(
                                                1,
                                                std::sync::atomic::Ordering::Relaxed,
                                            );
                                            if idx >= eligible_deltas.len() {
                                                break;
                                            }
                                            let name = &eligible_deltas[idx];
                                            let res = match &worker_store {
                                                Ok(ws) => ws
                                                    .get_delta(&pinned_ids[name])
                                                    .map_err(anyhow::Error::from)
                                                    .and_then(|d| {
                                                        verify_candidate_with_opts(
                                                            ws,
                                                            std::slice::from_ref(name),
                                                            &d,
                                                            &verify_opts_parallel,
                                                        )
                                                    }),
                                                Err(e) => Err(anyhow::anyhow!("{e}")),
                                            };
                                            *slots[idx].lock().unwrap() = Some(res);
                                        }
                                    });
                                }
                            });
                            slots
                                .into_iter()
                                .map(|m| m.into_inner().unwrap().unwrap())
                                .collect()
                        } else {
                            eligible_deltas
                                .iter()
                                .map(|name| {
                                    let d = store.get_delta(&pinned_ids[name])?;
                                    verify_candidate(&store, std::slice::from_ref(name), &d)
                                })
                                .collect()
                        };

                    let mut solo_ok: Vec<String> = Vec::new();
                    for (name, res) in eligible_deltas.iter().zip(solo_results) {
                        let v = res?;
                        if v.ok {
                            solo_ok.push(name.clone());
                        } else {
                            solo_failed.push(name.clone());
                            solo_failures.insert(
                                name.clone(),
                                serde_json::json!({
                                    "exit_code": v.exit_code,
                                    "error_tail": v.error_tail,
                                }),
                            );
                        }
                    }
                    // Fast-path: if 1 delta passed solo, it is already verified; if >1 passed solo,
                    // test all solo-passing deltas together in ONE verification run before bisecting!
                    if solo_ok.len() == 1 {
                        let only = solo_ok.remove(0);
                        final_verified = Some(store.get_delta(&pinned_ids[&only])?);
                        accepted.push(only);
                    } else if solo_ok.len() > 1 {
                        let ok_ids = pinned_id_strs(&solo_ok);
                        let cand_ok = compose_for_queue(&store, &ok_ids)?;
                        if verify_candidate(&store, &solo_ok, &cand_ok)?.ok {
                            accepted = solo_ok;
                            final_verified = Some(cand_ok);
                        } else {
                            // Binary bisection to find the maximal compatible subset in O(k log N) checks.
                            let first = solo_ok[0].clone();
                            final_verified = Some(store.get_delta(&pinned_ids[&first])?);
                            accepted.push(first);

                            #[allow(clippy::too_many_arguments)]
                            fn bisect_batch<C, F>(
                                store: &VepoStore,
                                pinned_ids: &BTreeMap<String, vepo_core::HashId>,
                                compose_for_queue: &C,
                                verify_candidate: &F,
                                accepted: &mut Vec<String>,
                                final_verified: &mut Option<vepo_core::Delta>,
                                batch: &[String],
                                known_fails: bool,
                                incompatible: &mut Vec<serde_json::Value>,
                            ) -> Result<()>
                            where
                                C: Fn(&VepoStore, &[&str]) -> Result<vepo_core::Delta>,
                                F: Fn(&VepoStore, &[String], &vepo_core::Delta) -> Result<VerifyOutcome>,
                            {
                                if batch.is_empty() {
                                    return Ok(());
                                }
                                if !known_fails {
                                    let mut trial = accepted.clone();
                                    trial.extend_from_slice(batch);
                                    let trial_ids: Vec<&str> =
                                        trial.iter().map(|n| pinned_ids[n].0.as_str()).collect();
                                    let trial_delta = compose_for_queue(store, &trial_ids)?;
                                    let v = verify_candidate(store, &trial, &trial_delta)?;
                                    if v.ok {
                                        *accepted = trial;
                                        *final_verified = Some(trial_delta);
                                        return Ok(());
                                    }
                                    if batch.len() == 1 {
                                        let reason = if trial_delta.has_conflicts() {
                                            format!(
                                                "{} structural conflict(s)",
                                                trial_delta.conflicts.len()
                                            )
                                        } else {
                                            "passed solo, failed combined verification".to_string()
                                        };
                                        incompatible.push(serde_json::json!({
                                            "delta": batch[0],
                                            "with": accepted,
                                            "reason": reason,
                                            "exit_code": v.exit_code,
                                            "error_tail": v.error_tail,
                                        }));
                                        return Ok(());
                                    }
                                } else if batch.len() == 1 {
                                    let mut trial = accepted.clone();
                                    trial.push(batch[0].clone());
                                    let trial_ids: Vec<&str> =
                                        trial.iter().map(|n| pinned_ids[n].0.as_str()).collect();
                                    let trial_delta = compose_for_queue(store, &trial_ids)?;
                                    let v = verify_candidate(store, &trial, &trial_delta)?;
                                    let reason = if trial_delta.has_conflicts() {
                                        format!(
                                            "{} structural conflict(s)",
                                            trial_delta.conflicts.len()
                                        )
                                    } else {
                                        "passed solo, failed combined verification".to_string()
                                    };
                                    incompatible.push(serde_json::json!({
                                        "delta": batch[0],
                                        "with": accepted,
                                        "reason": reason,
                                        "exit_code": v.exit_code,
                                        "error_tail": v.error_tail,
                                    }));
                                    return Ok(());
                                }

                                let mid = batch.len() / 2;
                                let (left, right) = batch.split_at(mid);
                                let before_len = accepted.len();
                                bisect_batch(
                                    store,
                                    pinned_ids,
                                    compose_for_queue,
                                    verify_candidate,
                                    accepted,
                                    final_verified,
                                    left,
                                    false,
                                    incompatible,
                                )?;
                                let left_all_accepted = accepted.len() == before_len + left.len();
                                bisect_batch(
                                    store,
                                    pinned_ids,
                                    compose_for_queue,
                                    verify_candidate,
                                    accepted,
                                    final_verified,
                                    right,
                                    left_all_accepted,
                                    incompatible,
                                )
                            }

                            bisect_batch(
                                &store,
                                &pinned_ids,
                                &compose_for_queue,
                                &verify_candidate,
                                &mut accepted,
                                &mut final_verified,
                                &solo_ok[1..],
                                true,
                                &mut incompatible,
                            )?;
                        }
                    }
                }
            }

            let is_partial =
                !accepted.is_empty() && (!solo_failed.is_empty() || !incompatible.is_empty());
            let mut landed_oid: Option<String> = None;
            if land && !(strict && is_partial) {
                if let Some(ref verified) = final_verified {
                    let cur_head = current_head(&repo_root)?;
                    if cur_head != pinned_head {
                        bail!(
                            "HEAD moved during queue verification ({} -> {}); refusing to land unverified tree",
                            &pinned_head[..pinned_head.len().min(12)],
                            &cur_head[..cur_head.len().min(12)]
                        );
                    }
                    let view = VirtualView::for_delta(&repo_root, verified, store.cas());
                    let oid = fast_land_onto_head(&repo_root, &view, &pinned_head, &message)?;
                    if delete {
                        for name in &accepted {
                            let pinned = pinned_ids.get(name).cloned();
                            if store.get_ref_id(name)? == pinned {
                                let _ = store.delete_ref(name);
                            } else {
                                eprintln!(
                                    "Warning: retained `{name}` because it was updated during queue verification"
                                );
                            }
                        }
                    }
                    landed_oid = Some(oid);
                }
            }

            if json {
                println!(
                    "{}",
                    serde_json::to_string_pretty(&serde_json::json!({
                        "pinned_head": pinned_head,
                        "accepted": accepted,
                        "solo_failed": solo_failed,
                        "solo_failures": solo_failures,
                        "incompatible": incompatible,
                        "partial": is_partial,
                        "landed_oid": landed_oid,
                    }))?
                );
            } else {
                println!(
                    "Queue summary (pinned {}): accepted=[{}] solo_failed=[{}] incompatible={}",
                    &pinned_head[..pinned_head.len().min(12)],
                    accepted.join(", "),
                    solo_failed.join(", "),
                    incompatible.len()
                );
                for inc in &incompatible {
                    println!(
                        "  INCOMPATIBLE `{}` with [{}]: {}",
                        inc["delta"].as_str().unwrap_or("?"),
                        inc["with"]
                            .as_array()
                            .unwrap()
                            .iter()
                            .filter_map(|v| v.as_str())
                            .collect::<Vec<_>>()
                            .join(", "),
                        inc["reason"].as_str().unwrap_or("?")
                    );
                }
                if let Some(oid) = &landed_oid {
                    let label = if verify_cmd.is_some() {
                        "verified"
                    } else {
                        "unchecked"
                    };
                    println!(
                        "Landed {label} tree -> HEAD ({})",
                        &oid[..oid.len().min(12)]
                    );
                } else if strict && is_partial {
                    // Refusal message emitted below before exiting with code 3.
                } else if !land && !accepted.is_empty() {
                    println!("Not landed (dry-run; pass `--land` before `--` to land onto HEAD)");
                }
            }
            if strict && is_partial {
                eprintln!(
                    "[vepo queue] --strict: refusing partial accept (accepted={}, solo_failed={}, incompatible={}); exiting with code 3",
                    accepted.len(),
                    solo_failed.len(),
                    incompatible.len()
                );
                return Err(CliExit::new(3, vepo_core::events::Outcome::CommandFailed).into());
            }
            if accepted.is_empty() {
                return Err(CliExit::new(1, vepo_core::events::Outcome::CommandFailed).into());
            }
        }
        Cmd::Stats {
            since,
            all,
            json,
            compare,
            build,
        } => {
            stats::cmd_stats(
                since.as_deref(),
                all,
                json,
                compare.as_deref(),
                build.as_deref(),
            )?;
        }
        Cmd::Mcp => {
            let effective_repo = find_repo_root_from_slot_path(&repo_root).unwrap_or(repo_root);
            vepo_mcp::serve_stdio(&effective_repo)?;
        }
        Cmd::MergeDriver {
            base,
            ours,
            theirs,
            path,
            output,
        } => {
            let logical_path = path.unwrap_or_else(|| {
                ours.file_name()
                    .map(|n| n.to_string_lossy().to_string())
                    .unwrap_or_else(|| "file.txt".to_string())
            });
            let base_bytes = fs::read(&base)
                .with_context(|| format!("merge-driver: failed to read base {}", base.display()))?;
            let ours_bytes = fs::read(&ours)
                .with_context(|| format!("merge-driver: failed to read ours {}", ours.display()))?;
            let theirs_bytes = fs::read(&theirs).with_context(|| {
                format!("merge-driver: failed to read theirs {}", theirs.display())
            })?;
            let dest = output.as_ref().unwrap_or(&ours);

            let base_ref = BaseRef {
                repo_root: repo_root.display().to_string(),
                git_oid: "0000000000000000000000000000000000000000".into(),
            };
            let cas =
                vepo_core::CasStore::open(std::env::temp_dir().join("vepo-merge-driver-cas"))?;
            let ops_ours = vepo_lift::lift_file(
                &logical_path,
                Some(&base_bytes),
                Some(&ours_bytes),
                false,
                &cas,
            )?;
            let ops_theirs = vepo_lift::lift_file(
                &logical_path,
                Some(&base_bytes),
                Some(&theirs_bytes),
                false,
                &cas,
            )?;
            let d_ours = vepo_core::Delta::new(
                vec![],
                base_ref.clone(),
                ops_ours,
                vec![],
                Provenance::new("merge-driver", "ours"),
            );
            let d_theirs = vepo_core::Delta::new(
                vec![],
                base_ref,
                ops_theirs,
                vec![],
                Provenance::new("merge-driver", "theirs"),
            );
            let composed = vepo_core::compose_deltas(&[&d_ours, &d_theirs]);
            if composed.conflicts.is_empty() {
                if let Ok(Some((merged, _exec))) = vepo_lift::project_file(
                    &logical_path,
                    Some(&base_bytes),
                    false,
                    &composed.ops,
                    &cas,
                ) {
                    fs::write(dest, merged)?;
                    return Ok(());
                }
            }
            if let (Ok(b_str), Ok(o_str), Ok(t_str)) = (
                std::str::from_utf8(&base_bytes),
                std::str::from_utf8(&ours_bytes),
                std::str::from_utf8(&theirs_bytes),
            ) {
                if let Some(merged) = vepo_core::diff3_merge_nway(b_str, &[o_str, t_str]).or_else(
                    || {
                        vepo_lift::cst_merge::try_cst_merge_3way(
                            &logical_path,
                            b_str,
                            o_str,
                            t_str,
                        )
                    },
                ) {
                    fs::write(dest, merged.as_bytes())?;
                    return Ok(());
                }
            }
            let gm = std::process::Command::new("git")
                .args([
                    "merge-file",
                    "-p",
                    "-L",
                    "ours",
                    "-L",
                    "base",
                    "-L",
                    "theirs",
                ])
                .arg(&ours)
                .arg(&base)
                .arg(&theirs)
                .output();
            match gm {
                Ok(out) if out.status.success() => {
                    fs::write(dest, &out.stdout)?;
                    return Ok(());
                }
                Ok(out) => {
                    // Only overwrite `dest` if git merge-file produced non-empty conflict output
                    // (preserves `ours` intact on binary files or fatal errors!).
                    if !out.stdout.is_empty() {
                        fs::write(dest, &out.stdout)?;
                    } else if dest != &ours {
                        fs::write(dest, &ours_bytes)?;
                    }
                }
                Err(_) => {
                    let mut fallback = Vec::new();
                    fallback.extend_from_slice(
                        b"<<<<<<< ours
",
                    );
                    fallback.extend_from_slice(&ours_bytes);
                    fallback.extend_from_slice(
                        b"
=======
",
                    );
                    fallback.extend_from_slice(&theirs_bytes);
                    fallback.extend_from_slice(
                        b"
>>>>>>> theirs
",
                    );
                    fs::write(dest, fallback)?;
                }
            }
            return Err(CliExit::new(1, vepo_core::events::Outcome::Conflict).into());
        }
        Cmd::BuildIndex { base } => {
            vepo_direct::prebuild_trigram_index(&repo_root, &base);
            let _ = fs::remove_file(index_build_marker(&repo_root, &base));
        }
        Cmd::Switch {
            target,
            detached,
            create,
            save_as,
            json,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let res = workspace_mgr::switch_primary_workspace(
                &repo_root,
                &store,
                target.as_deref(),
                detached.as_deref(),
                create,
                save_as.as_deref(),
            )?;
            if json {
                println!("{}", serde_json::to_string_pretty(&res)?);
            } else {
                println!("{}", res.path);
            }
        }
        Cmd::Workspace { action } => {
            let store = VepoStore::open(&repo_root)?;
            match action {
                WorkspaceCmd::Path => {
                    let p = workspace_mgr::primary_workspace_path(&repo_root);
                    if !p.is_dir() {
                        bail!("User Primary Workspace has not been created yet (run `vepo switch <ref>`)");
                    }
                    println!("{}", p.display());
                }
                WorkspaceCmd::List { json } => {
                    let list = workspace_mgr::refresh_workspace_states(&repo_root, &store)?;
                    if json {
                        println!("{}", serde_json::to_string_pretty(&list)?);
                    } else if list.is_empty() {
                        println!("No managed workspaces.");
                    } else {
                        for ws in list {
                            println!(
                                "{:<16} {:<18} ref={:<16} path={}",
                                ws.workspace_id,
                                ws.state.as_str(),
                                ws.bound_ref.as_deref().unwrap_or("(detached)"),
                                ws.path
                            );
                        }
                    }
                }
                WorkspaceCmd::Stop { all } => {
                    let mut list = workspace_mgr::refresh_workspace_states(&repo_root, &store)?;
                    let mut stopped = 0usize;
                    for ws in &mut list {
                        // The User Primary Workspace runs no worker daemon, and rewriting its
                        // whole record here could race a switch.
                        if ws.class == vepo_core::WorkspaceClass::UserPrimary {
                            continue;
                        }
                        if ws.state == vepo_core::WorkspaceState::IdleClean
                            || (all && ws.state != vepo_core::WorkspaceState::Active)
                        {
                            ws.owner_pid = None;
                            ws.reuse_eligible = false;
                            let _ = store.upsert_workspace(ws);
                            stopped += 1;
                        }
                    }
                    println!("Stopped {stopped} workspace(s).");
                }
                WorkspaceCmd::Recover {
                    workspace_id,
                    as_ref,
                } => {
                    let r = workspace_mgr::recover_workspace(
                        &repo_root,
                        &store,
                        &workspace_id,
                        as_ref.as_deref(),
                    )?;
                    println!(
                        "Recovered workspace `{workspace_id}` -> ref `{}` ({} unsaved change(s) saved, delta {}).",
                        r.ref_name,
                        r.captured_ops,
                        &r.delta_id[..r.delta_id.len().min(12)]
                    );
                }
                WorkspaceCmd::PurgeQuarantined { workspace_id } => {
                    let Some(ws) = store.get_workspace(&workspace_id)? else {
                        bail!("workspace `{workspace_id}` not found");
                    };
                    if !workspace_mgr::needs_recovery(&ws) {
                        bail!(
                            "workspace `{workspace_id}` is `{}` (only quarantined_dirty or crashed_dirty workspaces can be purged)",
                            ws.state.as_str()
                        );
                    }
                    let _ = fs::remove_dir_all(&ws.path);
                    store.remove_workspace(&workspace_id)?;
                    if workspace_id == workspace_mgr::PRIMARY_WORKSPACE_ID {
                        workspace_mgr::clear_transition_journal(&repo_root);
                        let _ = std::process::Command::new("git")
                            .arg("-C")
                            .arg(&repo_root)
                            .args(["worktree", "prune"])
                            .output();
                    }
                    println!("Purged quarantined workspace `{workspace_id}`.");
                }
            }
        }
        Cmd::HelpAll => {
            println!("vepo — All Subcommands");
            println!();
            println!("Core Workflow:");
            println!("  init, setup, doctor, new, slot, hydrate, status, diff, run, compose, conflicts,");
            println!("  resolve, verify, queue, land, export, drop, try, serve, mcp, merge-driver");
            println!();
            println!("Direct Mode (zero-checkout file ops):");
            println!("  read, ls, edit, rm, mv, grep, symbols");
            println!();
            println!("Sessions, Mounts & Leases:");
            println!("  open, mount, unmount, fskit, lease, apply, top, watch");
            println!();
            println!("History, Branching & Maintenance:");
            println!("  fork, list, log, rewind, unrecord, split, rebase, undo, gc, op");
            println!();
            println!("Run `vepo <subcommand> --help` for full flags on any command.");
        }
    }

    Ok(())
}

/// True when the Delta changed dependency inputs (lockfiles, manifests) relative to the host
/// checkout's own files.
fn deps_diverge_from_host(repo_root: &Path, d: &vepo_core::Delta, store: &VepoStore) -> bool {
    let view = VirtualView::for_delta(repo_root, d, store.cas());
    MacWarmSkeletonProjector::compute_dep_env_key_from_view(&view)
        != MacWarmSkeletonProjector::compute_dep_inputs_key_from_host_files(repo_root)
}

/// Marker present while a background index build for (`repo_root`, `base_oid`) is running.
fn index_build_marker(repo_root: &Path, base_oid: &str) -> PathBuf {
    std::env::temp_dir().join(format!(
        "vepo-index-build-{}-{}",
        &base_oid[..base_oid.len().min(16)],
        &blake3::hash(repo_root.to_string_lossy().as_bytes()).to_hex()[..12]
    ))
}

/// Build the grep index for `base_oid` in a detached process so the current `vepo grep` returns
/// as soon as its own (index-free) scan is done. A marker file prevents concurrent duplicate builds.
fn spawn_background_index_build(repo_root: &Path, base_oid: &str) {
    use std::os::unix::process::CommandExt;
    let marker = index_build_marker(repo_root, base_oid);
    if let Ok(meta) = fs::metadata(&marker) {
        let fresh = meta
            .modified()
            .ok()
            .and_then(|m| m.elapsed().ok())
            .is_some_and(|age| age < std::time::Duration::from_secs(120));
        if fresh {
            return;
        }
    }
    let _ = fs::write(&marker, b"");
    let Ok(exe) = std::env::current_exe() else {
        return;
    };
    let _ = std::process::Command::new(exe)
        .arg("-C")
        .arg(repo_root)
        .args(["__build-index", base_oid])
        .stdin(std::process::Stdio::null())
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .process_group(0)
        .spawn();
}

/// Resolve the effective base commit OID for `vepo new` / `vepo slot create`:
/// precedence is explicit `--base` > `VEPO_BASE` env var > `vepo.toml` `default_base` > `HEAD`.
fn resolve_effective_base(
    repo_root: &Path,
    explicit_base: Option<&str>,
    cfg: &vepo_core::VepoConfig,
) -> Result<String> {
    if let Some(rev) = explicit_base {
        return resolve_commit(repo_root, rev)
            .with_context(|| format!("failed to resolve --base `{rev}`"));
    }
    if let Ok(raw) = std::env::var("VEPO_BASE") {
        let rev = raw.trim();
        if !rev.is_empty() {
            return resolve_commit(repo_root, rev)
                .with_context(|| format!("failed to resolve VEPO_BASE `{rev}`"));
        }
    }
    if let Some(rev) = cfg
        .default_base
        .as_deref()
        .map(str::trim)
        .filter(|s| !s.is_empty())
    {
        return resolve_commit(repo_root, rev)
            .with_context(|| format!("failed to resolve vepo.toml default_base `{rev}`"));
    }
    Ok(current_head(repo_root)?)
}

/// True for commands listed in `slot_guidance::HOST_SIDE_COMMANDS`.
fn is_host_side_cmd(cmd: &Cmd) -> bool {
    matches!(
        cmd,
        Cmd::Slot { .. }
            | Cmd::Lease { .. }
            | Cmd::Stats { .. }
            | Cmd::Setup { .. }
            | Cmd::Gc { .. }
            | Cmd::CachePrune { .. }
            | Cmd::SeedTarget { .. }
            | Cmd::HelpAll
            | Cmd::Switch { .. }
            | Cmd::Workspace { .. }
            | Cmd::MergeDriver { .. }
            | Cmd::BuildIndex { .. }
    )
}

/// Walk ancestors of `path` looking for a `.vepo-repo-root` marker written inside
/// `~/.vepo/<repo>/` (or legacy `~/.cache/vepo/skeletons/<repo>/`). This allows `vepo mcp`
/// and `vepo slot sync/remove --from-hook` invoked from inside a slot directory to
/// automatically discover its owning repository.
fn find_repo_root_from_slot_path(path: &Path) -> Option<PathBuf> {
    let start = fs::canonicalize(path).unwrap_or_else(|_| path.to_path_buf());
    for anc in start.ancestors() {
        let marker = anc.join(".vepo-repo-root");
        if marker.is_file() {
            if let Ok(raw) = fs::read_to_string(&marker) {
                let trimmed = raw.trim();
                if !trimmed.is_empty() {
                    let p = PathBuf::from(trimmed);
                    if p.is_dir() {
                        return Some(p);
                    }
                }
            }
        }
    }
    None
}

/// Resolve a slot target either from an explicit CLI argument or from Codex/Claude hook JSON on stdin.
/// Returns `Ok(None)` when `--from-hook` is set and stdin contains no recognized path.
fn resolve_slot_arg_or_hook(target: Option<String>, from_hook: bool) -> Result<Option<String>> {
    if let Some(t) = target {
        return Ok(Some(t));
    }
    if !from_hook {
        bail!("missing <target> (pass a Delta name / slot path, or --from-hook to read hook JSON from stdin)");
    }
    let mut buf = String::new();
    std::io::Read::read_to_string(&mut std::io::stdin(), &mut buf)?;
    let trimmed = buf.trim();
    if trimmed.is_empty() {
        return Ok(None);
    }
    if let Ok(val) = serde_json::from_str::<serde_json::Value>(trimmed) {
        for key in ["worktree_path", "slot_path", "cwd"] {
            if let Some(s) = val.get(key).and_then(|v| v.as_str()) {
                if !s.is_empty() {
                    return Ok(Some(s.to_string()));
                }
            }
        }
    }
    Ok(None)
}

/// Walk upward from `start` looking for `.vepo` first, then `.git` (like git/jj/cargo) [#4].
/// Nearest ancestor that is a vepo store (`.vepo/vepo.db`) or a Git working tree, like Git's own
/// discovery. The Slot pool (`$VEPO_SKELETON_DIR`, default `~/.vepo`) shares the `.vepo` name, so
/// `$HOME` (or any directory holding the pool) is never mistaken for a repository because of it.
fn discover_repo_root(start: &Path) -> Option<PathBuf> {
    let canon = fs::canonicalize(start).unwrap_or_else(|_| start.to_path_buf());
    let pool_dir = std::env::var_os("VEPO_SKELETON_DIR")
        .map(PathBuf::from)
        .or_else(|| std::env::var_os("HOME").map(|h| PathBuf::from(h).join(".vepo")))
        .map(|p| fs::canonicalize(&p).unwrap_or(p));
    for anc in canon.ancestors() {
        if anc.join(".git").exists() {
            return Some(anc.to_path_buf());
        }
        let store = anc.join(".vepo");
        let is_pool = pool_dir.as_ref().is_some_and(|pool| {
            fs::canonicalize(&store)
                .map(|s| &s == pool)
                .unwrap_or(false)
        });
        if !is_pool && store.join("vepo.db").is_file() {
            return Some(anc.to_path_buf());
        }
    }
    None
}

/// Validate a Delta ref name against Git ref-name rules up front [#9].
fn validate_delta_name(name: &str) -> Result<()> {
    if name.is_empty()
        || name.starts_with('-')
        || name.starts_with('/')
        || name.ends_with('/')
        || name.ends_with('.')
        || name.ends_with(".lock")
        || name.contains("..")
        || name.contains("@{")
        || name.contains("//")
        || name.chars().any(|c| {
            c.is_whitespace()
                || c.is_control()
                || matches!(c, '~' | '^' | ':' | '?' | '*' | '[' | '\\')
        })
    {
        bail!(
            "invalid delta name `{name}`: must be a valid Git ref name (no spaces, `..`, `~^:?*[\\`, leading `-`, or `.lock`)"
        );
    }
    Ok(())
}

/// Render a compact, human-readable preview of a conflicted op instead of truncated JSON [#5].
fn format_conflict_op_preview(op: &vepo_core::OpKind) -> Vec<String> {
    let snippet = |s: &str| -> Vec<String> {
        let mut lines: Vec<String> = s.lines().take(5).map(|l| format!("+ {l}")).collect();
        if s.lines().count() > 5 {
            lines.push(format!("  ... ({} lines total)", s.lines().count()));
        }
        lines
    };
    match op {
        vepo_core::OpKind::ReplaceDecl { symbol, text, .. } => {
            let mut out = vec![format!("replace `{symbol}`:")];
            out.extend(snippet(text));
            out
        }
        vepo_core::OpKind::AddDecl { symbol, text, .. } => {
            let mut out = vec![format!("add `{symbol}`:")];
            out.extend(snippet(text));
            out
        }
        vepo_core::OpKind::RemoveDecl { symbol, .. } => vec![format!("remove `{symbol}`")],
        vepo_core::OpKind::ReplaceDoc { symbol, text, .. } => {
            let mut out = vec![format!("doc `{symbol}`:")];
            out.extend(snippet(text));
            out
        }
        vepo_core::OpKind::AddImport { text, .. } => vec![format!("+ {text}")],
        vepo_core::OpKind::RemoveImport { module, symbol, .. } => vec![format!(
            "- import {:?} from `{module}`",
            symbol.as_deref().unwrap_or("*")
        )],
        vepo_core::OpKind::SetKey {
            key_path,
            value_json,
            ..
        } => vec![format!("set `{key_path}` = {value_json}")],
        vepo_core::OpKind::DeleteKey { key_path, .. } => vec![format!("delete `{key_path}`")],
        vepo_core::OpKind::ReplaceAnchor {
            target,
            replacement,
            ..
        } => {
            let mut out = Vec::new();
            for l in target.lines().take(3) {
                out.push(format!("- {l}"));
            }
            for l in replacement.lines().take(3) {
                out.push(format!("+ {l}"));
            }
            out
        }
        vepo_core::OpKind::PutBlob {
            blob, executable, ..
        } => {
            vec![format!("blob {} (exec={executable})", blob.short())]
        }
        vepo_core::OpKind::PutSymlink { target } => vec![format!("symlink -> {target}")],
        vepo_core::OpKind::DeleteFile => vec!["delete file".to_string()],
        vepo_core::OpKind::RenameFile { from } => vec![format!("rename from `{from}`")],
    }
}

/// Deltas that record what vepo found on disk (Slot saves, `vepo run` capture, live mounts,
/// `vepo open` editor saves, `vepo switch` capture) rather than an explicit vepo write.
const DISK_CAPTURE_AUTHORS: &[&str] =
    &["vepo-lease", "vepo-run", "vepo-mount", "vepo-open", "human"];
const CHAIN_LIMIT: usize = 4096;

/// Walk `d`'s first-parent ancestry, newest first, calling `visit` until it returns false.
/// Returns false when the walk stopped at the limit or at an unreadable parent.
fn walk_first_parents(
    store: &VepoStore,
    d: &vepo_core::Delta,
    mut visit: impl FnMut(&vepo_core::Delta) -> bool,
) -> bool {
    let mut cur = d.clone();
    for _ in 0..CHAIN_LIMIT {
        if !visit(&cur) {
            return true;
        }
        let Some(pid) = cur.parents.first() else {
            return true;
        };
        let Ok(parent) = store.get_delta(pid) else {
            return false;
        };
        cur = parent;
    }
    false
}

/// The messages of commits made with Git inside Slots for this Delta, combined (see
/// [`lease::combine_commit_messages`]). Each Slot session records its full list of commits on
/// every save, so the newest record per session is used, sessions in the order they happened,
/// each commit once.
fn slot_commit_message(store: &VepoStore, d: &vepo_core::Delta) -> Option<String> {
    let mut sessions: Vec<lease::SlotCommitRecord> = Vec::new();
    walk_first_parents(store, d, |c| {
        if let Some(rec) = c
            .provenance
            .extra
            .get(lease::SLOT_COMMITS_KEY)
            .and_then(|raw| serde_json::from_str::<lease::SlotCommitRecord>(raw).ok())
        {
            if !sessions.iter().any(|s| s.session == rec.session) {
                sessions.push(rec);
            }
        }
        true
    });
    let mut seen = std::collections::HashSet::new();
    let commits: Vec<lease::SlotCommit> = sessions
        .into_iter()
        .rev()
        .flat_map(|s| s.commits)
        .filter(|c| seen.insert(c.oid.clone()))
        .collect();
    lease::combine_commit_messages(&commits)
}

/// `vepo land` consent: show the files it will add, modify and delete, and require confirmation
/// for new files that were only captured from a Slot's disk.
///
/// A new file (absent at the base) counts as added on purpose when the Delta revision that
/// introduced it was an explicit vepo write (`vepo edit`, MCP edits, `mv`, compose, ...), or when
/// the user staged or committed it with Git inside the Slot. Files introduced by a disk capture
/// (Slot saves, `vepo run`, `vepo open`, live mounts) need `--include-new`, or a "y" on a
/// terminal. The introducing revision is the oldest one in the unbroken first-parent run of
/// revisions that contain the path.
fn land_consent(
    repo_root: &Path,
    store: &VepoStore,
    target: &str,
    d: &vepo_core::Delta,
    include_new: bool,
    json: bool,
) -> Result<()> {
    let view = VirtualView::for_delta(repo_root, d, store.cas());
    let (mut added, mut modified, mut deleted) = (Vec::new(), Vec::new(), Vec::new());
    for rel in view.touched_paths() {
        let at_base =
            vepo_direct::read_base_file(repo_root, Some(&d.base.git_oid), &rel)?.is_some();
        let after = view.read_file(&rel)?.is_some() || view.symlink_target(&rel).is_some();
        match (at_base, after) {
            (false, true) => added.push(rel),
            (true, true) => modified.push(rel),
            (true, false) => deleted.push(rel),
            (false, false) => {}
        }
    }
    if !json {
        eprintln!(
            "`vepo land {target}` will commit {} added, {} modified, {} deleted file(s):",
            added.len(),
            modified.len(),
            deleted.len()
        );
        for (tag, list) in [("A", &added), ("M", &modified), ("D", &deleted)] {
            for p in list.iter() {
                eprintln!("  {tag} {p}");
            }
        }
    }
    if added.is_empty() || include_new {
        return Ok(());
    }

    // Find each new file's introducing revision and any Git add of it in the Slot.
    let mut open: std::collections::BTreeSet<&str> = added.iter().map(String::as_str).collect();
    let mut introduced_by: BTreeMap<String, String> = BTreeMap::new();
    let mut git_added: std::collections::HashSet<String> = std::collections::HashSet::new();
    let mut prev_author: Option<String> = None;
    let complete = walk_first_parents(store, d, |c| {
        if let Some(list) = c.provenance.extra.get(lease::GIT_ADDED_KEY) {
            git_added.extend(list.lines().map(str::to_string));
        }
        let here: std::collections::HashSet<&str> = c.ops.iter().map(|o| o.path.as_str()).collect();
        open.retain(|p| {
            if here.contains(p) {
                true
            } else {
                if let Some(a) = &prev_author {
                    introduced_by.insert((*p).to_string(), a.clone());
                }
                false
            }
        });
        prev_author = Some(c.provenance.author.clone());
        !open.is_empty()
    });
    if complete {
        // Paths still open reached the root revision, which introduced them.
        if let Some(a) = &prev_author {
            for p in &open {
                introduced_by.insert((*p).to_string(), a.clone());
            }
        }
    }
    let unconfirmed: Vec<&String> = added
        .iter()
        .filter(|p| !git_added.contains(*p))
        .filter(|p| {
            introduced_by
                .get(*p)
                .is_none_or(|a| DISK_CAPTURE_AUTHORS.contains(&a.as_str()))
        })
        .collect();
    if unconfirmed.is_empty() {
        return Ok(());
    }
    let list = unconfirmed
        .iter()
        .map(|s| s.as_str())
        .collect::<Vec<_>>()
        .join(", ");
    use std::io::IsTerminal;
    if !json && std::io::stdin().is_terminal() && std::io::stderr().is_terminal() {
        eprint!(
            "{} new file(s) were only captured from the Slot, never added explicitly: {list}\nCommit them too? [y/N] ",
            unconfirmed.len()
        );
        let _ = std::io::Write::flush(&mut std::io::stderr());
        let mut answer = String::new();
        std::io::stdin().read_line(&mut answer)?;
        if matches!(answer.trim().to_ascii_lowercase().as_str(), "y" | "yes") {
            return Ok(());
        }
        bail!("land cancelled; nothing was committed. Remove files you do not want with `vepo rm {target} <path>`.");
    }
    bail!(
        "NEW_FILES_UNCONFIRMED: `vepo land {target}` would add {} new file(s) that were only captured from a Slot's disk, never written with a vepo command or added with Git: {list}. Nothing was committed. Check them with `vepo diff {target}`, then re-run with `--include-new` (or `--yes`) to commit them, or remove the ones you do not want with `vepo rm {target} <path>`.",
        unconfirmed.len()
    );
}

/// Build a commit message with Vepo-Delta / Vepo-Agent provenance trailers [#10].
///
/// The subject and body are, in order of preference: the explicit `-m` message; the messages of
/// commits made with Git inside the Delta's Slots (one commit: its message; several: the first
/// commit's subject, then each commit's message as a `* ` list item); the Delta's own provenance
/// message unless it is a generated one (`new delta`, `slot`, `checkpoint`); otherwise
/// "<prefix> `<target>` from vepo".
fn build_commit_message(
    store: &VepoStore,
    explicit: Option<&str>,
    target: &str,
    delta: &vepo_core::Delta,
    default_prefix: &str,
) -> String {
    let base = match explicit {
        Some(m) if !m.trim().is_empty() => m.trim().to_string(),
        _ => {
            let pmsg = delta.provenance.message.trim();
            if let Some(m) = slot_commit_message(store, delta) {
                m
            } else if !pmsg.is_empty()
                && !pmsg.starts_with("new delta ")
                && !pmsg.starts_with("slot ")
                && !pmsg.starts_with("checkpoint `")
            {
                pmsg.to_string()
            } else {
                format!("{default_prefix} `{target}` from vepo")
            }
        }
    };
    let is_generic = |a: &str| {
        a.is_empty()
            || matches!(
                a,
                "user" | "cli" | "vepo-run" | "vepo-lease" | "vepo-direct"
            )
    };
    let mut agent_author: Option<String> = None;
    let mut cur = delta.clone();
    for _ in 0..64 {
        let a = cur.provenance.author.trim();
        if !is_generic(a) {
            agent_author = Some(a.to_string());
            break;
        }
        let Some(pid) = cur.parents.first() else {
            break;
        };
        let Ok(parent) = store.get_delta(pid) else {
            break;
        };
        cur = parent;
    }
    let mut trailers = vec![format!("Vepo-Delta: {target} ({})", delta.id.short())];
    if let Some(author) = agent_author {
        trailers.push(format!("Vepo-Agent: {author}"));
    }
    format!("{base}\n\n{}", trailers.join("\n"))
}

/// Arguments of `vepo run` (shared with `vepo check`).
struct RunArgs {
    target: String,
    backend: String,
    vm: Option<String>,
    remote_host: Option<String>,
    remote_repo: Option<String>,
    sudo: bool,
    net_isolate: bool,
    no_sandbox: bool,
    readonly: Vec<String>,
    env_file: Option<PathBuf>,
    on_mount: Option<String>,
    on_teardown: Option<String>,
    no_capture: bool,
    keep_artifacts: bool,
    writable_deps: bool,
    pty: bool,
    manifest: Option<PathBuf>,
    command: Vec<String>,
}

/// Run `command` in an ephemeral Slot of `target` and return its exit code (the body of `vepo run`).
fn run_in_slot(repo_root: &Path, op_id: &str, args: RunArgs) -> Result<i32> {
    let RunArgs {
        target,
        backend,
        vm,
        remote_host,
        remote_repo,
        sudo,
        net_isolate,
        no_sandbox,
        readonly,
        env_file,
        on_mount,
        on_teardown,
        no_capture,
        keep_artifacts,
        writable_deps,
        pty,
        manifest,
        command,
    } = args;
    // Fast-path: if an active lease exists for `target` (and no custom backend/readonly/env overrides),
    // execute directly inside the leased slot with 0 full-tree snapshots and 0 redundant DB opens!
    // A `--no-capture` run never does: its writes would stay in the leased Slot and be saved
    // later. `plan_capture_off_run` decides where it executes instead.
    let t_lease_probe = std::time::Instant::now();
    if no_capture {
        match vepo_project::lease_client::plan_capture_off_run(repo_root, &target)
            .map_err(anyhow::Error::msg)?
        {
            // Falls through to the ordinary path below with capture disabled.
            vepo_project::lease_client::CaptureOffExecution::OwnSlot => {}
        }
    } else if (backend == "auto" || backend == "mac-skeleton")
        && (readonly.is_empty() || cfg!(target_os = "linux"))
        && env_file.is_none()
        && on_mount.is_none()
        && on_teardown.is_none()
        && !writable_deps
        && !keep_artifacts
        && !pty
        && !net_isolate
    {
        if let Some(exit_code) = lease::try_run_in_lease(
            repo_root,
            &target,
            &command,
            &readonly,
            no_sandbox,
            manifest.as_deref(),
            Some(op_id),
        )? {
            return Ok(exit_code);
        }
    }
    vepo_project::trace_slot_phase("cli_lease_probe", t_lease_probe);
    let t_init_resolve = std::time::Instant::now();
    let store = VepoStore::open(repo_root)?;
    let resolved = store.resolve(&target);
    // Refuse to execute a conflicted Delta (prevents running stale/base tree with exit 0).
    if let Ok(d_chk) = &resolved {
        if d_chk.has_conflicts() {
            eprintln!(
                "Cannot run `{target}`: {} unresolved conflict(s) (run `vepo conflicts {target}` and `vepo resolve` first)",
                d_chk.conflicts.len()
            );
            return Err(CliExit::new(2, vepo_core::events::Outcome::Conflict).into());
        }
    }
    let cfg = VepoConfig::load(repo_root);
    let effective_no_sandbox = no_sandbox || cfg.sandbox.as_deref() == Some("off");
    let (d, is_git_rev) = match resolved {
        Ok(d) => (d, false),
        Err(e) if no_capture => {
            let oid = resolve_commit(repo_root, &target).map_err(|_| e)?;
            let d = vepo_core::Delta::new(
                vec![],
                BaseRef {
                    repo_root: repo_root.display().to_string(),
                    git_oid: oid,
                },
                vec![],
                vec![],
                Provenance::new("git-ro", format!("run --no-capture on {target}")),
            );
            (d, true)
        }
        Err(e) => return Err(e.into()),
    };
    let (virtual_env_file, env_templates) = match env_file {
        Some(p) => (Some(fs::read_to_string(p)?), BTreeMap::new()),
        None => (None, cfg.env.clone()),
    };
    let mut eff_readonly = cfg.readonly_paths.clone();
    eff_readonly.extend(readonly);
    // The Linux overlay uses the host checkout (including `node_modules`) as its lower
    // layer and cannot give a Delta whose lockfile differs from the host its own
    // dependencies. Use the Slot projector there, which installs and caches them.
    // Linux directory Slots also enforce readonly paths. Network isolation
    // and sudo still need the overlay, which cannot replace host dependencies.
    let effective = if backend == "auto" {
        cfg.backend.as_str()
    } else {
        &backend
    };
    let backend = if cfg!(target_os = "linux")
        && matches!(effective, "auto" | "linux-overlay")
        && deps_diverge_from_host(repo_root, &d, &store)
    {
        if net_isolate || sudo || effective == "linux-overlay" {
            bail!("Linux overlay cannot isolate changed dependencies. Use the directory backend without --net-isolate or --sudo.");
        }
        "mac-skeleton".to_string()
    } else {
        backend
    };
    let (projector, supports_streaming) = select_projector(
        repo_root,
        &d.base.git_oid,
        &backend,
        &cfg,
        vm.as_deref(),
        remote_host.as_deref(),
        remote_repo.as_deref(),
        sudo,
        net_isolate,
    )?;
    let opts = MountOpts {
        virtual_env_file,
        env_templates,
        readonly_paths: eff_readonly,
        on_mount_hook: on_mount.or_else(|| cfg.hooks.on_mount.clone()),
        on_teardown_hook: on_teardown.or_else(|| cfg.hooks.on_teardown.clone()),
        capture_writes: !no_capture,
        artifact_overlay_dir: None,
        writable_deps: writable_deps || cfg.writable_deps,
        install_diverged_deps: false,
        delta_name: Some(target.clone()),
        services: cfg.services.clone(),
        sync_files: cfg.sync_files.clone(),
        manifest_path: manifest,
        stream_output: supports_streaming,
        setup_cmd: cfg.setup_cmd.clone(),
        keep_artifacts,
        pty,
        net_isolate,
        readonly_slot: false,
        no_sandbox: effective_no_sandbox,
        skip_pre_snapshot: false,
        direct_seatbelt: true,
        parent_op_id: Some(op_id.to_string()),
        startup_progress_path: None,
    };
    let ref_update = if is_git_rev {
        None
    } else {
        Some(target.as_str())
    };
    vepo_project::trace_slot_phase("cli_init_resolve", t_init_resolve);
    let outcome = run_in_virtual_checkout(
        projector.as_ref(),
        &store,
        repo_root,
        &d,
        ref_update,
        &command[0],
        &command[1..],
        &BTreeMap::new(),
        &opts,
        !no_capture,
    )?;
    if !opts.stream_output {
        print!("{}", outcome.exec.stdout);
        eprint!("{}", outcome.exec.stderr);
    }
    let cold_part = if outcome.cold_ms > 0 {
        format!("cold={}ms ", outcome.cold_ms)
    } else {
        String::new()
    };
    eprintln!(
        "[vepo] {cold_part}mount={}ms exec={}ms exit={} lifted={} artifacts_ignored={}",
        outcome.mount_ms,
        outcome.exec.duration_ms,
        outcome.exec.exit_code,
        outcome.source_files_lifted.len(),
        outcome.artifact_files_ignored.len(),
    );
    if outcome.exec.exit_code != 0
        && !writable_deps
        && (outcome
            .exec
            .stderr
            .contains("ERR_PNPM_PACKAGE_MANAGER_CREATE_SLOT_DIR")
            || outcome.exec.stderr.contains("ERR_PNPM_CMD_SHIM_WRITE_SHIM"))
    {
        eprintln!(
            "[vepo hint] pnpm tried to mutate read-only node_modules/.pnpm — re-run with --writable-deps"
        );
    }
    Ok(outcome.exec.exit_code)
}

/// Delta used by `vepo check` when none is given: `VEPO_DELTA`, `VEPO_TASK`, or the leased Slot's Delta.
fn default_check_delta(repo_root: &Path) -> Option<String> {
    ["VEPO_DELTA", "VEPO_TASK"]
        .iter()
        .find_map(|k| std::env::var(k).ok().filter(|v| !v.is_empty()))
        .or_else(|| {
            let cwd = std::env::current_dir().ok()?;
            vepo_project::lease_client::discover_slot_meta_for_repo(&cwd, repo_root)
                .map(|m| m.delta)
                .filter(|d| !d.is_empty())
        })
}

/// Final line printed by `vepo check`, e.g. `[vepo check] passed in 12.3s`.
fn check_summary_line(code: i32, wall: std::time::Duration) -> String {
    let secs = wall.as_secs_f64();
    if code == 0 {
        format!("[vepo check] passed in {secs:.1}s")
    } else {
        format!("[vepo check] failed (exit {code}) in {secs:.1}s")
    }
}

/// Build the full slot environment variable map shared by `vepo slot create --json` and `vepo slot env`.
fn build_slot_env(effective_repo: &Path, meta: &lease::LeaseMeta) -> BTreeMap<String, String> {
    let repo_hash8 = vepo_project::cargo_target::repo_hash8(effective_repo);
    let vepo_cache_home = vepo_project::cargo_target::vepo_cache_home();
    // Creates and (for Rust repos) CoW-seeds the Slot's own target dir, same as `vepo run`.
    let cargo_target_dir =
        vepo_project::cargo_target::prepare_slot_cargo_target_dir(effective_repo, meta.slot_index);
    let gocache_dir = vepo_cache_home.join("go-build").join(&repo_hash8);
    let _ = fs::create_dir_all(&gocache_dir);

    let port_offset = meta.slot_index * 100;
    let mut env_map = BTreeMap::new();
    env_map.insert(
        "CARGO_TARGET_DIR".to_string(),
        cargo_target_dir.display().to_string(),
    );
    env_map.insert("GOCACHE".to_string(), gocache_dir.display().to_string());
    env_map.insert("VEPO_DELTA".to_string(), meta.delta.clone());
    env_map.insert("VEPO_BASE_OID".to_string(), meta.base_oid.clone());
    env_map.insert("VEPO_SLOT".to_string(), meta.slot_index.to_string());
    env_map.insert("VEPO_SLOT_DIR".to_string(), meta.slot_dir.clone());
    env_map.insert("VEPO_LEASE_SOCK".to_string(), meta.sock_path.clone());
    env_map.insert("VEPO_PORT_OFFSET".to_string(), port_offset.to_string());
    for (k, v) in vepo_project::prepare_port_offset_overrides(effective_repo, meta.slot_index) {
        env_map.insert(k, v);
    }
    for (k, v) in &meta.services {
        env_map.insert(k.clone(), v.clone());
    }
    env_map
}

/// List pinned mounts under `.vepo/mounts/*` as structured JSON entries.
fn list_pinned_mounts(repo_root: &Path) -> Vec<serde_json::Value> {
    let mounts_dir = repo_root.join(".vepo").join("mounts");
    let Ok(rd) = fs::read_dir(&mounts_dir) else {
        return Vec::new();
    };
    let mut names: Vec<(String, PathBuf)> = Vec::new();
    for entry in rd.flatten() {
        let p = entry.path();
        let Some(name) = p.file_name().and_then(|n| n.to_str()) else {
            continue;
        };
        if name.ends_with(".pid") || name.ends_with(".stop") {
            continue;
        }
        names.push((name.to_string(), p));
    }
    names.sort_by(|a, b| a.0.cmp(&b.0));
    names
        .into_iter()
        .map(|(name, p)| {
            let target = fs::read_link(&p).ok().map(|t| t.display().to_string());
            let pid = fs::read_to_string(mounts_dir.join(format!("{name}.pid")))
                .ok()
                .and_then(|s| s.trim().parse::<u32>().ok());
            serde_json::json!({
                "name": name,
                "path": p.display().to_string(),
                "target": target,
                "pid": pid,
            })
        })
        .collect()
}

/// Find the first executable matching `bin_name` on `$PATH`.
fn find_on_path(bin_name: &str) -> Option<PathBuf> {
    let path_var = std::env::var_os("PATH")?;
    for dir in std::env::split_paths(&path_var) {
        let candidate = dir.join(bin_name);
        if candidate.is_file() {
            #[cfg(unix)]
            {
                use std::os::unix::fs::PermissionsExt;
                if let Ok(meta) = fs::metadata(&candidate) {
                    if meta.permissions().mode() & 0o111 != 0 {
                        return Some(candidate);
                    }
                }
            }
            #[cfg(not(unix))]
            {
                return Some(candidate);
            }
        }
    }
    None
}

/// Compute the VTR7/VSYM2 index cache directory for `repo_root` (matches `vepo-direct`).
fn index_dir_for_repo(repo_root: &Path) -> PathBuf {
    let canon = fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let mut h: u64 = 0xcbf29ce484222325;
    for b in canon.to_string_lossy().as_bytes() {
        h ^= *b as u64;
        h = h.wrapping_mul(0x100000001b3);
    }
    let repo_hash = format!("{h:016x}");
    let base = std::env::var_os("VEPO_INDEX_DIR")
        .map(PathBuf::from)
        .or_else(|| {
            std::env::var_os("HOME").map(|home| {
                PathBuf::from(home)
                    .join(".cache")
                    .join("vepo")
                    .join("indexes")
            })
        })
        .unwrap_or_else(|| std::env::temp_dir().join("vepo-indexes"));
    base.join(repo_hash)
}

#[cfg(target_os = "macos")]
fn is_apfs_filesystem(path: &Path) -> bool {
    use std::ffi::{CStr, CString};
    use std::os::unix::ffi::OsStrExt;
    let Ok(cpath) = CString::new(path.as_os_str().as_bytes()) else {
        return false;
    };
    let mut st: libc::statfs = unsafe { std::mem::zeroed() };
    let rc = unsafe { libc::statfs(cpath.as_ptr(), &mut st) };
    if rc != 0 {
        return false;
    }
    let fstype = unsafe { CStr::from_ptr(st.f_fstypename.as_ptr()) };
    fstype.to_string_lossy().eq_ignore_ascii_case("apfs")
}

/// Detect platform projection backend readiness for `vepo doctor`.
fn detect_backend_readiness(repo_root: &Path) -> serde_json::Value {
    #[cfg(target_os = "macos")]
    {
        let apfs = is_apfs_filesystem(repo_root);
        let fskit = detect_fskit_status();
        serde_json::json!({
            "os": "macos",
            "kind": "mac-skeleton",
            "ready": apfs,
            "apfs": apfs,
            "fskit_ready": fskit.ready_to_mount,
            "fskit_os_version": fskit.os_version,
            "fskit_next_step": fskit.next_step,
        })
    }
    #[cfg(target_os = "linux")]
    {
        let _ = repo_root;
        let overlayfs = fs::read_to_string("/proc/filesystems")
            .map(|s| {
                s.lines()
                    .any(|l| l.split_whitespace().last() == Some("overlay"))
            })
            .unwrap_or(false);
        serde_json::json!({
            "os": "linux",
            "kind": "linux-overlay",
            "ready": overlayfs,
            "overlayfs": overlayfs,
        })
    }
    #[cfg(not(any(target_os = "macos", target_os = "linux")))]
    {
        let _ = repo_root;
        serde_json::json!({
            "os": std::env::consts::OS,
            "kind": "unsupported",
            "ready": false,
        })
    }
}

/// The bracketed base note `vepo status` prints after a Delta (empty when the base is HEAD).
/// Only a base strictly behind HEAD gets `vepo rebase` advice: for any other relation a
/// rebase onto HEAD would drop commits the Delta is built on and turn its edits into
/// conflicts.
fn status_base_note(name: &str, rel: &vepo_git::ancestry::BaseRelation, has_ops: bool) -> String {
    use vepo_git::ancestry::BaseRelation as R;
    match rel {
        R::Same => String::new(),
        R::Behind { .. } if has_ops => {
            format!(" [{} — run `vepo rebase {name}`]", rel.describe("HEAD"))
        }
        R::Behind { .. } => format!(" [{}]", rel.describe("HEAD")),
        R::Ahead { .. } => format!(
            " [{} — no rebase needed; fast-forward the branch to the base before `vepo land`]",
            rel.describe("HEAD")
        ),
        R::Diverged { .. } => format!(
            " [{}; rebasing onto HEAD would drop the base's own commits]",
            rel.describe("HEAD")
        ),
        R::Unrelated | R::Unknown { .. } => format!(" [{}]", rel.describe("HEAD")),
    }
}

/// Why `vepo land` refuses a Delta whose base is not HEAD, with advice that fits the relation.
fn land_base_mismatch_message(repo_root: &Path, target: &str, base: &str, head: &str) -> String {
    let rel = vepo_git::ancestry::base_relation(repo_root, base, head);
    base_mismatch_message(&rel, target, base, head, "land", "")
}

/// Advice for a command (`land`, `queue`) that needs a Delta anchored at HEAD, consistent with
/// what `vepo rebase` accepts: rebase is advised only for a base strictly behind HEAD.
/// `behind_alt` is appended to that advice (e.g. " (or pass `--auto-rebase`)").
fn base_mismatch_message(
    rel: &vepo_git::ancestry::BaseRelation,
    target: &str,
    base: &str,
    head: &str,
    verb: &str,
    behind_alt: &str,
) -> String {
    use vepo_git::ancestry::BaseRelation as R;
    let short = |s: &str| s[..s.len().min(12)].to_string();
    let prefix = format!(
        "delta `{target}` is anchored at {}, but HEAD is {} ({})",
        short(base),
        short(head),
        rel.describe("HEAD")
    );
    match rel {
        R::Behind { .. } | R::Same => {
            format!("{prefix}; run `vepo rebase {target} --onto HEAD` first{behind_alt}")
        }
        R::Ahead { .. } => format!(
            "{prefix}; HEAD lacks commits the Delta is built on. Bring the branch up to the base first (e.g. `git merge --ff-only {}`), then {verb}",
            short(base)
        ),
        R::Diverged { .. } => format!(
            "{prefix}; the base's own commits must be on this branch first (merge or rebase them in with Git), then `vepo rebase {target} --onto HEAD` and {verb}"
        ),
        R::Unrelated => format!(
            "{prefix}; check out a branch that contains the base, or re-anchor explicitly with `vepo rebase {target} --onto HEAD --force`"
        ),
        R::Unknown { .. } => format!(
            "{prefix}; resolve that first, or re-anchor explicitly with `vepo rebase {target} --onto HEAD --force`"
        ),
    }
}

/// Refuse `vepo rebase` when moving the base to `onto` would drop commits the Delta is built
/// on (base ahead of, diverged from, or unrelated to `onto`), unless `force` is set.
fn check_rebase_relation(
    repo_root: &Path,
    target: &str,
    base: &str,
    new_oid: &str,
    onto: &str,
    force: bool,
) -> Result<()> {
    use vepo_git::ancestry::BaseRelation as R;
    let rel = vepo_git::ancestry::base_relation(repo_root, base, new_oid);
    if force {
        if !rel.is_behind() {
            eprintln!(
                "warning: --force: {}; edits that depend on commits only in the base will become conflicts (`vepo undo --ref {target}` restores the Delta)",
                rel.describe(&format!("`{onto}`"))
            );
        }
        return Ok(());
    }
    let what = rel.describe(&format!("`{onto}`"));
    match rel {
        R::Same | R::Behind { .. } => Ok(()),
        R::Ahead { .. } => bail!(
            "refusing to rebase `{target}`: {what}, so the Delta already contains `{onto}` and there is nothing to rebase. Re-anchoring onto the older commit would drop the base's own commits and turn edits that depend on them into conflicts. Pass --force to do it anyway"
        ),
        R::Diverged { .. } => bail!(
            "refusing to rebase `{target}`: {what}. `vepo rebase` carries only the Delta's own edits, so the base's own commits would be dropped and edits that depend on them would become conflicts. Bring those commits onto `{onto}` with Git first, or pass --force"
        ),
        R::Unrelated => bail!(
            "refusing to rebase `{target}`: {what}. Pass --force to re-anchor anyway"
        ),
        R::Unknown { .. } => bail!(
            "refusing to rebase `{target}`: {what}. Pass --force to try anyway"
        ),
    }
}

/// Rebase a Delta onto `new_oid`, storing and returning the new Delta (without moving refs).
fn rebase_delta_onto(
    repo_root: &Path,
    store: &VepoStore,
    target: &str,
    d: &vepo_core::Delta,
    new_oid: &str,
    onto_label: &str,
) -> Result<vepo_core::Delta> {
    let mut by_path: BTreeMap<String, Vec<vepo_core::DeltaOp>> = BTreeMap::new();
    for op in &d.ops {
        by_path.entry(op.path.clone()).or_default().push(op.clone());
    }

    let mut rebased_ops = Vec::new();
    let mut conflicts = d.conflicts.clone();

    for (path, ops) in by_path {
        let old_base = vepo_direct::read_base_file(repo_root, Some(&d.base.git_oid), &path)?;
        let new_base = vepo_direct::read_base_file(repo_root, Some(new_oid), &path)?;
        let (ob_bytes, ob_exec) = match &old_base {
            Some((b, e)) => (Some(b.as_slice()), *e),
            None => (None, false),
        };
        let (nb_bytes, nb_exec) = match &new_base {
            Some((b, e)) => (Some(b.as_slice()), *e),
            None => (None, false),
        };
        let desired_on_old = vepo_lift::project_file(&path, ob_bytes, ob_exec, &ops, store.cas())
            .ok()
            .flatten();

        // [RB-4a] Add/add guard: absent at old base, added differently upstream and in Delta
        if old_base.is_none() && new_base.is_some() && desired_on_old != new_base {
            let sides = ops
                .into_iter()
                .map(|op| vepo_core::ConflictSide {
                    delta_id: d.id.clone(),
                    op,
                })
                .collect();
            conflicts.push(vepo_core::Conflict::new(
                path,
                "rebase:add-add",
                format!(
                    "rebase conflict: file was added differently upstream ({}) and in delta",
                    &new_oid[..new_oid.len().min(12)]
                ),
                sides,
            ));
            continue;
        }
        // [RB-4b] Delete/modify guard: deleted in Delta, modified upstream
        if old_base.is_some()
            && desired_on_old.is_none()
            && new_base.is_some()
            && new_base != old_base
        {
            let sides = ops
                .into_iter()
                .map(|op| vepo_core::ConflictSide {
                    delta_id: d.id.clone(),
                    op,
                })
                .collect();
            conflicts.push(vepo_core::Conflict::new(
                path,
                "rebase:delete-modify",
                format!(
                    "rebase conflict: file deleted in delta was modified upstream ({})",
                    &new_oid[..new_oid.len().min(12)]
                ),
                sides,
            ));
            continue;
        }

        match vepo_lift::project_file(&path, nb_bytes, nb_exec, &ops, store.cas()) {
            Ok(Some((projected, exec))) => {
                let relifted = vepo_lift::lift_file_with_mode(
                    &path,
                    nb_bytes,
                    Some(&projected),
                    nb_exec,
                    exec,
                    store.cas(),
                )?;
                rebased_ops.extend(relifted);
            }
            Ok(None) => {
                rebased_ops.push(vepo_core::DeltaOp {
                    path,
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".to_string(),
                    op: vepo_core::OpKind::DeleteFile,
                });
            }
            Err(_) => {
                let sides = ops
                    .into_iter()
                    .map(|op| vepo_core::ConflictSide {
                        delta_id: d.id.clone(),
                        op,
                    })
                    .collect();
                conflicts.push(vepo_core::Conflict::new(
                    path,
                    "rebase:*",
                    format!(
                        "Upstream commit {} modified the same symbol/hunk as delta `{target}`",
                        &new_oid[..new_oid.len().min(12)]
                    ),
                    sides,
                ));
            }
        }
    }

    let new_delta = vepo_core::Delta::new(
        vec![d.id.clone()],
        BaseRef {
            repo_root: d.base.repo_root.clone(),
            git_oid: new_oid.to_string(),
        },
        rebased_ops,
        conflicts,
        Provenance::new("vepo-rebase", format!("rebase onto {onto_label}")),
    );
    store.put_delta(&new_delta)?;
    Ok(new_delta)
}

/// Test-only barrier between lifting a save and publishing its Delta. Debug builds only: when
/// `VEPO_TEST_PUBLISH_BARRIER` names a directory, write `<site>.reached` there and wait (at most
/// 60 s) for `<site>.release`. Release builds compile this to nothing.
pub(crate) fn test_publish_barrier(site: &str) {
    #[cfg(debug_assertions)]
    if let Some(dir) = std::env::var_os("VEPO_TEST_PUBLISH_BARRIER") {
        let dir = PathBuf::from(dir);
        let _ = fs::write(dir.join(format!("{site}.reached")), b"");
        let release = dir.join(format!("{site}.release"));
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(60);
        while !release.exists() && std::time::Instant::now() < deadline {
            std::thread::sleep(std::time::Duration::from_millis(10));
        }
    }
    #[cfg(not(debug_assertions))]
    let _ = site;
}

/// Return the last `max_chars` characters of `s` (UTF-8 safe, trimmed).
fn truncate_tail(s: &str, max_chars: usize) -> String {
    let trimmed = s.trim();
    let total = trimmed.chars().count();
    if total <= max_chars {
        trimmed.to_string()
    } else {
        trimmed.chars().skip(total - max_chars).collect()
    }
}

mod assumptions;
mod export;
mod lease;
#[cfg(target_os = "linux")]
mod linux_watcher;

mod mount;

mod rg_shim;

mod serve_proc;

mod setup;

mod stats;
mod verify_engine;
mod workspace_mgr;

use crate::build::build_info;
use crate::types::{DeltaOp, OpKind, OpTier};
use chrono::{DateTime, NaiveDate, Utc};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::OnceLock;

pub const EVENT_SCHEMA_VERSION: u32 = 1;
const RETENTION_DAYS: i64 = 90;

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct EventBuild {
    pub sha: String,
    pub dirty: bool,
}

impl EventBuild {
    pub fn current() -> Self {
        let info = build_info();
        Self {
            sha: info.sha.to_string(),
            dirty: info.dirty,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum CommandKind {
    Init,
    New,
    Fork,
    Status,
    Doctor,
    Watch,
    Top,
    List,
    Drop,
    Gc,
    Log,
    Op,
    Undo,
    Rewind,
    Unrecord,
    Read,
    Grep,
    Symbols,
    Ls,
    Edit,
    Rm,
    Mv,
    Split,
    Open,
    Diff,
    Compose,
    Conflicts,
    Resolve,
    Run,
    Mount,
    Unmount,
    Fskit,
    Lease,
    Slot,
    Setup,
    Hydrate,
    Serve,
    Try,
    Apply,
    Rebase,
    Verify,
    Export,
    Land,
    Queue,
    MergeDriver,
    BuildIndex,
    Other,
}

impl CommandKind {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Init => "init",
            Self::New => "new",
            Self::Fork => "fork",
            Self::Status => "status",
            Self::Doctor => "doctor",
            Self::Watch => "watch",
            Self::Top => "top",
            Self::List => "list",
            Self::Drop => "drop",
            Self::Gc => "gc",
            Self::Log => "log",
            Self::Op => "op",
            Self::Undo => "undo",
            Self::Rewind => "rewind",
            Self::Unrecord => "unrecord",
            Self::Read => "read",
            Self::Grep => "grep",
            Self::Symbols => "symbols",
            Self::Ls => "ls",
            Self::Edit => "edit",
            Self::Rm => "rm",
            Self::Mv => "mv",
            Self::Split => "split",
            Self::Open => "open",
            Self::Diff => "diff",
            Self::Compose => "compose",
            Self::Conflicts => "conflicts",
            Self::Resolve => "resolve",
            Self::Run => "run",
            Self::Mount => "mount",
            Self::Unmount => "unmount",
            Self::Fskit => "fskit",
            Self::Lease => "lease",
            Self::Slot => "slot",
            Self::Setup => "setup",
            Self::Hydrate => "hydrate",
            Self::Serve => "serve",
            Self::Try => "try",
            Self::Apply => "apply",
            Self::Rebase => "rebase",
            Self::Verify => "verify",
            Self::Export => "export",
            Self::Land => "land",
            Self::Queue => "queue",
            Self::MergeDriver => "merge_driver",
            Self::BuildIndex => "build_index",
            Self::Other => "other",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum McpToolKind {
    VepoDeltaCreate,
    VepoDeltaList,
    VepoRead,
    VepoGrep,
    VepoFindFiles,
    VepoContext,
    VepoFindSymbol,
    VepoSymbols,
    VepoEdit,
    VepoBatchEdit,
    VepoCompose,
    VepoVariantGroup,
    VepoRun,
    VepoExport,
    VepoStatus,
    VepoDiff,
    VepoConflicts,
    VepoResolve,
    VepoVerify,
    VepoRm,
    VepoMv,
    VepoRewind,
    Unknown,
}

impl McpToolKind {
    pub fn from_tool_name(name: &str) -> Self {
        match name {
            "vepo_delta_create" => Self::VepoDeltaCreate,
            "vepo_delta_list" => Self::VepoDeltaList,
            "vepo_read" => Self::VepoRead,
            "vepo_grep" => Self::VepoGrep,
            "vepo_find_files" => Self::VepoFindFiles,
            "vepo_context" => Self::VepoContext,
            "vepo_find_symbol" => Self::VepoFindSymbol,
            "vepo_symbols" => Self::VepoSymbols,
            "vepo_edit" => Self::VepoEdit,
            "vepo_batch_edit" => Self::VepoBatchEdit,
            "vepo_compose" => Self::VepoCompose,
            "vepo_variant_group" => Self::VepoVariantGroup,
            "vepo_run" | "vepo_check" => Self::VepoRun,
            "vepo_export" => Self::VepoExport,
            "vepo_status" => Self::VepoStatus,
            "vepo_diff" => Self::VepoDiff,
            "vepo_conflicts" => Self::VepoConflicts,
            "vepo_resolve" => Self::VepoResolve,
            "vepo_verify" => Self::VepoVerify,
            "vepo_rm" => Self::VepoRm,
            "vepo_mv" => Self::VepoMv,
            "vepo_rewind" => Self::VepoRewind,
            _ => Self::Unknown,
        }
    }

    pub fn as_str(self) -> &'static str {
        match self {
            Self::VepoDeltaCreate => "vepo_delta_create",
            Self::VepoDeltaList => "vepo_delta_list",
            Self::VepoRead => "vepo_read",
            Self::VepoGrep => "vepo_grep",
            Self::VepoFindFiles => "vepo_find_files",
            Self::VepoContext => "vepo_context",
            Self::VepoFindSymbol => "vepo_find_symbol",
            Self::VepoSymbols => "vepo_symbols",
            Self::VepoEdit => "vepo_edit",
            Self::VepoBatchEdit => "vepo_batch_edit",
            Self::VepoCompose => "vepo_compose",
            Self::VepoVariantGroup => "vepo_variant_group",
            Self::VepoRun => "vepo_run",
            Self::VepoExport => "vepo_export",
            Self::VepoStatus => "vepo_status",
            Self::VepoDiff => "vepo_diff",
            Self::VepoConflicts => "vepo_conflicts",
            Self::VepoResolve => "vepo_resolve",
            Self::VepoVerify => "vepo_verify",
            Self::VepoRm => "vepo_rm",
            Self::VepoMv => "vepo_mv",
            Self::VepoRewind => "vepo_rewind",
            Self::Unknown => "unknown",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Outcome {
    Ok,
    NotFound,
    NotInitialized,
    Conflict,
    ConcurrentUpdate,
    BaseMismatch,
    InvalidInput,
    HeadMoved,
    CommandFailed,
    Timeout,
    Io,
    Git,
    Store,
    Lease,
    Other,
}

impl Outcome {
    pub fn is_ok(self) -> bool {
        self == Self::Ok
    }

    pub fn as_str(self) -> &'static str {
        match self {
            Self::Ok => "ok",
            Self::NotFound => "not_found",
            Self::NotInitialized => "not_initialized",
            Self::Conflict => "conflict",
            Self::ConcurrentUpdate => "concurrent_update",
            Self::BaseMismatch => "base_mismatch",
            Self::InvalidInput => "invalid_input",
            Self::HeadMoved => "head_moved",
            Self::CommandFailed => "command_failed",
            Self::Timeout => "timeout",
            Self::Io => "io",
            Self::Git => "git",
            Self::Store => "store",
            Self::Lease => "lease",
            Self::Other => "other",
        }
    }

    /// Map a `StoreError` directly to a privacy-safe category enum without substring matching.
    pub fn from_store_error(err: &crate::store::StoreError) -> Self {
        use crate::store::StoreError as E;
        match err {
            E::NotFound(_) => Self::NotFound,
            E::NotInitialized(_) | E::NotInitializedLinkedWorktree { .. } => Self::NotInitialized,
            E::ConcurrentUpdate { .. } | E::RefExists(_) => Self::ConcurrentUpdate,
            E::BaseMismatch { .. } => Self::BaseMismatch,
            E::InvalidPath(_)
            | E::AmbiguousPrefix { .. }
            | E::ImmutableTarget { .. }
            | E::Refused(_) => Self::InvalidInput,
            E::Io(_) => Self::Io,
            E::Sql(_) | E::Cas(_) | E::Json(_) => Self::Store,
        }
    }

    /// Map an arbitrary error message to a small privacy-safe category enum.
    /// The message itself is never persisted.
    pub fn from_error_message(msg: &str) -> Self {
        let lower = msg.to_ascii_lowercase();
        if lower.contains("not initialized") || lower.contains("run `vepo init`") {
            Self::NotInitialized
        } else if lower.contains("changed concurrently") || lower.contains("concurrent") {
            Self::ConcurrentUpdate
        } else if lower.contains("git head is at")
            || lower.contains("head moved")
            || lower.contains("moved head")
            || lower.contains("switched away from")
            || lower.contains("checkout is in progress")
            || lower.contains("unborn head")
            || lower.contains("git operation is in progress")
        {
            Self::HeadMoved
        } else if lower.contains("different base") || lower.contains("base mismatch") {
            Self::BaseMismatch
        } else if lower.contains("conflict") {
            Self::Conflict
        } else if lower.contains("timed out") || lower.contains("timeout") {
            Self::Timeout
        } else if lower.contains("not found")
            || lower.contains("no such file")
            || lower.contains("unknown delta")
            || lower.contains("does not exist")
        {
            Self::NotFound
        } else if lower.contains("invalid")
            || lower.contains("missing")
            || lower.contains("already exists")
            || lower.contains("must be")
            || lower.contains("cannot be empty")
        {
            Self::InvalidInput
        } else if lower.contains("lease") || lower.contains("slot") {
            Self::Lease
        } else if lower.contains("sqlite") || lower.contains("cas error") {
            Self::Store
        } else if lower.contains("git ") || lower.contains("git:") {
            Self::Git
        } else if lower.contains("permission denied")
            || lower.contains("i/o error")
            || lower.contains("broken pipe")
        {
            Self::Io
        } else {
            Self::Other
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum RunWarmth {
    Cold,
    Warm,
    Unknown,
}

/// How a run obtained its checkout. A fresh private checkout may still
/// reuse source or build caches. The separate leased flag takes precedence.
#[derive(
    Debug, Clone, Copy, Default, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize,
)]
#[serde(rename_all = "snake_case")]
pub enum RunContext {
    PrivateBuild,
    PrivateDiagnostic,
    Projected,
    /// Legacy events, callers without context, and future contexts.
    #[default]
    #[serde(other)]
    Unknown,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ExitClass {
    Zero,
    NonZero,
    Signal,
    Error,
}

impl ExitClass {
    pub fn from_exit_code(code: i32) -> Self {
        if code == 0 {
            Self::Zero
        } else if code >= 128 {
            Self::Signal
        } else if code < 0 {
            Self::Error
        } else {
            Self::NonZero
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SaveOrigin {
    Run,
    LeaseCheckpoint,
    LeaseAutosave,
    LeaseEnd,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Language {
    TypeScript,
    JavaScript,
    Rust,
    Python,
    Go,
    Ruby,
    Swift,
    Vue,
    Erb,
    Json,
    Yaml,
    Toml,
    Ipynb,
    Markdown,
    Other,
}

impl Language {
    pub fn from_path(path: &str) -> Self {
        let Some(ext) = Path::new(path).extension().and_then(|e| e.to_str()) else {
            return Self::Other;
        };
        match ext.to_ascii_lowercase().as_str() {
            "ts" | "tsx" | "mts" | "cts" => Self::TypeScript,
            "js" | "jsx" | "mjs" | "cjs" => Self::JavaScript,
            "rs" => Self::Rust,
            "py" => Self::Python,
            "go" => Self::Go,
            "rb" | "rake" | "gemspec" => Self::Ruby,
            "swift" => Self::Swift,
            "vue" => Self::Vue,
            "erb" => Self::Erb,
            "json" => Self::Json,
            "yaml" | "yml" => Self::Yaml,
            "toml" => Self::Toml,
            "ipynb" => Self::Ipynb,
            "md" | "markdown" => Self::Markdown,
            _ => Self::Other,
        }
    }

    pub fn as_str(self) -> &'static str {
        match self {
            Self::TypeScript => "typescript",
            Self::JavaScript => "javascript",
            Self::Rust => "rust",
            Self::Python => "python",
            Self::Go => "go",
            Self::Ruby => "ruby",
            Self::Swift => "swift",
            Self::Vue => "vue",
            Self::Erb => "erb",
            Self::Json => "json",
            Self::Yaml => "yaml",
            Self::Toml => "toml",
            Self::Ipynb => "ipynb",
            Self::Markdown => "markdown",
            Self::Other => "other",
        }
    }
}

#[derive(Debug, Default, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct TierCounts {
    pub declaration: u32,
    pub line: u32,
    pub blob: u32,
}

impl TierCounts {
    pub fn add_op(&mut self, op: &DeltaOp) {
        if matches!(op.op, OpKind::DeleteFile) {
            return;
        }
        match op.tier {
            OpTier::Structural => self.declaration = self.declaration.saturating_add(1),
            OpTier::Anchored => self.line = self.line.saturating_add(1),
            OpTier::Blob => self.blob = self.blob.saturating_add(1),
        }
    }

    pub fn total(self) -> u64 {
        self.declaration as u64 + self.line as u64 + self.blob as u64
    }
}

/// Counts from a compute report. Keep step identities and output out of telemetry.
#[derive(Debug, Default, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct IntegrationSteps {
    pub executed: u64,
    pub cache_hit: u64,
    pub batch_hit: u64,
    pub inflight_coalesced: u64,
    pub early_cutoff: u64,
    pub skipped_failed_dep: u64,
}

impl IntegrationSteps {
    pub fn saturating_add_assign(&mut self, other: Self) {
        self.executed = self.executed.saturating_add(other.executed);
        self.cache_hit = self.cache_hit.saturating_add(other.cache_hit);
        self.batch_hit = self.batch_hit.saturating_add(other.batch_hit);
        self.inflight_coalesced = self
            .inflight_coalesced
            .saturating_add(other.inflight_coalesced);
        self.early_cutoff = self.early_cutoff.saturating_add(other.early_cutoff);
        self.skipped_failed_dep = self
            .skipped_failed_dep
            .saturating_add(other.skipped_failed_dep);
    }
}

/// Final disposition of a background integration attempt. Never store diagnostic text.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum IntegrationOutcome {
    Passed,
    Failed,
    Mutated,
    Conflict,
    Integrated,
    Superseded,
    #[serde(other)]
    Unknown,
}

impl IntegrationOutcome {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Passed => "passed",
            Self::Failed => "failed",
            Self::Mutated => "mutated",
            Self::Conflict => "conflict",
            Self::Integrated => "integrated",
            Self::Superseded => "superseded",
            Self::Unknown => "unknown",
        }
    }
}

/// Which vepo entry point observed a leased process running outside its Slot.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SlotBypassSurface {
    Cli,
    RgShim,
    Mcp,
}

impl SlotBypassSurface {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Cli => "cli",
            Self::RgShim => "rg_shim",
            Self::Mcp => "mcp",
        }
    }
}

/// Parsed Slot operation only. Never include the target or hook input.
/// Hook sync includes invocations which found no active Slot.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SlotOperation {
    Create,
    Sync,
    SyncHook,
    Remove,
    Path,
    Env,
    Ls,
    Seed,
    #[serde(other)]
    Unclassified,
}

impl SlotOperation {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Create => "create",
            Self::Sync => "sync",
            Self::SyncHook => "sync_hook",
            Self::Remove => "remove",
            Self::Path => "path",
            Self::Env => "env",
            Self::Ls => "ls",
            Self::Seed => "seed",
            Self::Unclassified => "unclassified",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case")]
pub enum EventKind {
    Command {
        command: CommandKind,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        slot_operation: Option<SlotOperation>,
        outcome: Outcome,
        duration_us: u64,
    },
    Run {
        total_us: u64,
        exec_us: u64,
        mount_us: u64,
        warmth: RunWarmth,
        #[serde(default)]
        context: RunContext,
        leased: bool,
        capture: bool,
        exit_class: ExitClass,
    },
    Save {
        origin: SaveOrigin,
        outcome: Outcome,
        duration_us: u64,
        files_added: u32,
        files_modified: u32,
        files_deleted: u32,
        tiers_by_lang: BTreeMap<Language, TierCounts>,
        large_change: bool,
        large_delete: bool,
    },
    McpTool {
        tool: McpToolKind,
        outcome: Outcome,
        duration_us: u64,
    },
    Integration {
        outcome: IntegrationOutcome,
        queue_us: u64,
        duration_us: u64,
        additional_checks: u64,
        checks_reused: u64,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        steps: Option<IntegrationSteps>,
    },
    /// One direct CLI compute batch, without candidate identities or step output.
    ComputeBatch {
        candidates: u64,
        failed_steps: u64,
        wall_ms: u64,
        child_cpu_ms: u64,
        steps: IntegrationSteps,
    },
    /// A process holding a live lease ran with its cwd outside its Slot. Carries no paths.
    SlotBypass { surface: SlotBypassSurface },
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Event {
    pub schema: u32,
    pub time: DateTime<Utc>,
    pub build: EventBuild,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub repo_id: Option<String>,
    pub op_id: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub parent_op_id: Option<String>,
    #[serde(flatten)]
    pub kind: EventKind,
}

/// Returns `false` when `VEPO_EVENTS=off` (case-insensitive).
pub fn events_enabled() -> bool {
    match std::env::var("VEPO_EVENTS") {
        Ok(v) => !v.trim().eq_ignore_ascii_case("off"),
        Err(_) => true,
    }
}

/// Default data directory (`~/.local/share/vepo`) ignoring `VEPO_DATA_DIR`.
pub fn default_data_dir() -> Option<PathBuf> {
    std::env::var_os("HOME")
        .filter(|h| !h.is_empty())
        .map(|h| PathBuf::from(h).join(".local").join("share").join("vepo"))
}

/// Effective data directory (`$VEPO_DATA_DIR` or `~/.local/share/vepo`).
pub fn data_dir() -> Option<PathBuf> {
    if let Some(override_dir) = std::env::var_os("VEPO_DATA_DIR") {
        if !override_dir.is_empty() {
            return Some(PathBuf::from(override_dir));
        }
    }
    default_data_dir()
}

/// Directory containing daily `.jsonl` event files.
pub fn events_dir() -> Option<PathBuf> {
    data_dir().map(|d| d.join("events"))
}

fn process_seed() -> &'static [u8; 32] {
    static SEED: OnceLock<[u8; 32]> = OnceLock::new();
    SEED.get_or_init(|| {
        let mut buf = [0u8; 32];
        #[cfg(unix)]
        {
            use std::io::Read;
            if let Ok(mut f) = fs::File::open("/dev/urandom") {
                if f.read_exact(&mut buf).is_ok() {
                    return buf;
                }
            }
        }
        let mut hasher = blake3::Hasher::new();
        hasher.update(&std::process::id().to_le_bytes());
        if let Ok(dur) = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH) {
            hasher.update(&dur.as_nanos().to_le_bytes());
        }
        *hasher.finalize().as_bytes()
    })
}

fn random_hex(num_bytes: usize) -> String {
    static COUNTER: AtomicU64 = AtomicU64::new(1);
    let seq = COUNTER.fetch_add(1, Ordering::Relaxed);
    let mut hasher = blake3::Hasher::new();
    hasher.update(process_seed());
    hasher.update(&seq.to_le_bytes());
    let hex = hasher.finalize().to_hex();
    hex[..(num_bytes * 2).min(hex.len())].to_string()
}

/// Generate a random 16-hex-char operation ID.
pub fn new_op_id() -> String {
    random_hex(8)
}

/// Validate a cross-process operation ID (e.g. `LeaseReq.run_id`).
/// Only ASCII hex strings of length 8..=64 are accepted; arbitrary strings are rejected
/// so untrusted IPC payloads can never inject free-form text into event files.
pub fn sanitize_op_id(raw: &str) -> Option<String> {
    let trimmed = raw.trim();
    if (8..=64).contains(&trimmed.len()) && trimmed.bytes().all(|b| b.is_ascii_hexdigit()) {
        Some(trimmed.to_ascii_lowercase())
    } else {
        None
    }
}

/// Read or create the random repository ID stored in `<repo_root>/.vepo/store-id`.
/// Never creates `.vepo/` if the repository is not initialized; never returns an error.
pub fn repo_id(repo_root: &Path) -> Option<String> {
    let vepo_dir = repo_root.join(".vepo");
    if !vepo_dir.is_dir() {
        return None;
    }
    let id_path = vepo_dir.join("store-id");
    if let Ok(raw) = fs::read_to_string(&id_path) {
        let trimmed = raw.trim();
        if !trimmed.is_empty() && trimmed.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Some(trimmed.to_string());
        }
    }
    let candidate = random_hex(16);
    let write_res = OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(&id_path)
        .and_then(|mut f| f.write_all(format!("{candidate}\n").as_bytes()));
    match write_res {
        Ok(()) => Some(candidate),
        Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => fs::read_to_string(&id_path)
            .ok()
            .map(|s| s.trim().to_string())
            .filter(|s| !s.is_empty() && s.bytes().all(|b| b.is_ascii_hexdigit())),
        Err(_) => None,
    }
}

/// Append one event line to `<events_dir>/<UTC-date>.jsonl`.
/// Never panics and never returns an error; silently drops on any failure.
pub fn record(event: &Event) {
    if !events_enabled() {
        return;
    }
    let _ = try_record(event);
}

fn try_record(event: &Event) -> Option<()> {
    let dir = events_dir()?;
    ensure_dir_0700(&dir)?;

    let now_date = event.time.date_naive();
    let filename = format!("{}.jsonl", now_date.format("%Y-%m-%d"));
    let path = dir.join(filename);

    let mut line = serde_json::to_vec(event).ok()?;
    line.push(b'\n');

    let mut opts = OpenOptions::new();
    opts.create(true).append(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        opts.mode(0o600);
    }
    let mut file = opts.open(&path).ok()?;
    file.write_all(&line).ok()?;

    static PRUNED: AtomicBool = AtomicBool::new(false);
    if PRUNED
        .compare_exchange(false, true, Ordering::Relaxed, Ordering::Relaxed)
        .is_ok()
    {
        prune_old_event_files(&dir, now_date);
    }
    Some(())
}

fn ensure_dir_0700(dir: &Path) -> Option<()> {
    if !dir.exists() {
        fs::create_dir_all(dir).ok()?;
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let _ = fs::set_permissions(dir, fs::Permissions::from_mode(0o700));
            if let Some(parent) = dir.parent() {
                if parent.file_name().and_then(|s| s.to_str()) == Some("vepo") {
                    let _ = fs::set_permissions(parent, fs::Permissions::from_mode(0o700));
                }
            }
        }
    }
    Some(())
}

/// Delete event files matching `YYYY-MM-DD.jsonl` strictly older than 90 days.
pub fn prune_old_event_files(dir: &Path, today: NaiveDate) {
    let Ok(entries) = fs::read_dir(dir) else {
        return;
    };
    for entry in entries.flatten() {
        let name = entry.file_name();
        let Some(name_str) = name.to_str() else {
            continue;
        };
        if let Some(date) = parse_event_filename(name_str) {
            if (today - date).num_days() > RETENTION_DAYS {
                let _ = fs::remove_file(entry.path());
            }
        }
    }
}

pub fn parse_event_filename(name: &str) -> Option<NaiveDate> {
    if name.len() != 16 || !name.ends_with(".jsonl") {
        return None;
    }
    NaiveDate::parse_from_str(&name[..10], "%Y-%m-%d").ok()
}

pub fn make_event(
    repo_root: Option<&Path>,
    op_id: String,
    parent_op_id: Option<String>,
    kind: EventKind,
) -> Event {
    Event {
        schema: EVENT_SCHEMA_VERSION,
        time: Utc::now(),
        build: EventBuild::current(),
        repo_id: repo_root.and_then(repo_id),
        op_id,
        parent_op_id: parent_op_id.and_then(|p| sanitize_op_id(&p)),
        kind,
    }
}

pub fn record_command(
    repo_root: Option<&Path>,
    op_id: &str,
    command: CommandKind,
    outcome: Outcome,
    duration_us: u64,
) {
    record_command_with_slot(repo_root, op_id, command, None, outcome, duration_us);
}

pub fn record_command_with_slot(
    repo_root: Option<&Path>,
    op_id: &str,
    command: CommandKind,
    slot_operation: Option<SlotOperation>,
    outcome: Outcome,
    duration_us: u64,
) {
    if !events_enabled() {
        return;
    }
    let ev = make_event(
        repo_root,
        op_id.to_string(),
        None,
        EventKind::Command {
            command,
            slot_operation,
            outcome,
            duration_us,
        },
    );
    record(&ev);
}

#[allow(clippy::too_many_arguments)]
pub fn record_run(
    repo_root: Option<&Path>,
    op_id: &str,
    parent_op_id: Option<&str>,
    total_us: u64,
    exec_us: u64,
    mount_us: u64,
    warmth: RunWarmth,
    leased: bool,
    capture: bool,
    exit_class: ExitClass,
) {
    record_run_with_context(
        repo_root,
        op_id,
        parent_op_id,
        total_us,
        exec_us,
        mount_us,
        warmth,
        RunContext::Unknown,
        leased,
        capture,
        exit_class,
    );
}

#[allow(clippy::too_many_arguments)]
pub fn record_run_with_context(
    repo_root: Option<&Path>,
    op_id: &str,
    parent_op_id: Option<&str>,
    total_us: u64,
    exec_us: u64,
    mount_us: u64,
    warmth: RunWarmth,
    context: RunContext,
    leased: bool,
    capture: bool,
    exit_class: ExitClass,
) {
    if !events_enabled() {
        return;
    }
    let ev = make_event(
        repo_root,
        op_id.to_string(),
        parent_op_id.map(str::to_string),
        EventKind::Run {
            total_us,
            exec_us,
            mount_us,
            warmth,
            context,
            leased,
            capture,
            exit_class,
        },
    );
    record(&ev);
}

#[allow(clippy::too_many_arguments)]
pub fn record_save(
    repo_root: Option<&Path>,
    parent_op_id: Option<&str>,
    origin: SaveOrigin,
    outcome: Outcome,
    duration_us: u64,
    files_added: u32,
    files_modified: u32,
    files_deleted: u32,
    tiers_by_lang: BTreeMap<Language, TierCounts>,
) {
    if !events_enabled() {
        return;
    }
    let total_changed = files_added
        .saturating_add(files_modified)
        .saturating_add(files_deleted);
    let ev = make_event(
        repo_root,
        new_op_id(),
        parent_op_id.map(str::to_string),
        EventKind::Save {
            origin,
            outcome,
            duration_us,
            files_added,
            files_modified,
            files_deleted,
            tiers_by_lang,
            large_change: total_changed >= 100,
            large_delete: files_deleted >= 50,
        },
    );
    record(&ev);
}

/// Record that a leased process ran outside its Slot. At most one event per process
/// (a session can invoke vepo thousands of times; each process reports once).
pub fn record_slot_bypass(
    repo_root: Option<&Path>,
    parent_op_id: Option<&str>,
    surface: SlotBypassSurface,
) {
    static REPORTED: AtomicBool = AtomicBool::new(false);
    if !events_enabled() || REPORTED.swap(true, Ordering::Relaxed) {
        return;
    }
    let ev = make_event(
        repo_root,
        new_op_id(),
        parent_op_id.map(str::to_string),
        EventKind::SlotBypass { surface },
    );
    record(&ev);
}

/// Record one background attempt independently of any tool calls that observe it.
pub fn record_integration(
    repo_root: &Path,
    outcome: IntegrationOutcome,
    queue_us: u64,
    duration_us: u64,
    additional_checks: u64,
    checks_reused: u64,
    steps: Option<IntegrationSteps>,
) {
    if !events_enabled() {
        return;
    }
    let ev = make_event(
        Some(repo_root),
        new_op_id(),
        None,
        EventKind::Integration {
            outcome,
            queue_us,
            duration_us,
            additional_checks,
            checks_reused,
            steps,
        },
    );
    record(&ev);
}

/// Record a direct `vepo compute batch` report separately from background integration.
pub fn record_compute_batch(
    repo_root: &Path,
    candidates: u64,
    failed_steps: u64,
    wall_ms: u64,
    child_cpu_ms: u64,
    steps: IntegrationSteps,
) {
    if !events_enabled() {
        return;
    }
    let ev = make_event(
        Some(repo_root),
        new_op_id(),
        None,
        EventKind::ComputeBatch {
            candidates,
            failed_steps,
            wall_ms,
            child_cpu_ms,
            steps,
        },
    );
    record(&ev);
}

pub fn record_mcp_tool(
    repo_root: Option<&Path>,
    op_id: &str,
    tool: McpToolKind,
    outcome: Outcome,
    duration_us: u64,
) {
    if !events_enabled() {
        return;
    }
    let ev = make_event(
        repo_root,
        op_id.to_string(),
        None,
        EventKind::McpTool {
            tool,
            outcome,
            duration_us,
        },
    );
    record(&ev);
}

/// Add newly-created or modified lifted ops for a single modified file into `tiers_by_lang`.
/// Ops already present identically in `prev_ops` are skipped so repeated saves of an
/// already-modified file (e.g. `lease_autosave` ticks) do not re-count untouched ops.
pub fn accumulate_lifted_tiers(
    tiers_by_lang: &mut BTreeMap<Language, TierCounts>,
    path: &str,
    lifted: &[DeltaOp],
    prev_ops: &[DeltaOp],
) {
    let mut counts = TierCounts::default();
    for op in lifted {
        if prev_ops.contains(op) {
            continue;
        }
        counts.add_op(op);
    }
    if counts.total() == 0 {
        return;
    }
    let entry = tiers_by_lang.entry(Language::from_path(path)).or_default();
    entry.declaration = entry.declaration.saturating_add(counts.declaration);
    entry.line = entry.line.saturating_add(counts.line);
    entry.blob = entry.blob.saturating_add(counts.blob);
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    #[test]
    fn variant_group_tool_has_a_stable_event_label() {
        let name = "vepo_variant_group";
        let tool = McpToolKind::from_tool_name(name);
        assert_eq!(tool, McpToolKind::VepoVariantGroup);
        assert_eq!(tool.as_str(), name);
        let value = serde_json::to_value(tool).unwrap();
        assert_eq!(value, name);
        assert_eq!(serde_json::from_value::<McpToolKind>(value).unwrap(), tool);
        assert_eq!(
            McpToolKind::from_tool_name("vepo_variant_group_extra"),
            McpToolKind::Unknown
        );
    }

    #[test]
    fn integration_payload_contains_only_outcome_timings_and_counts() {
        for outcome in [
            IntegrationOutcome::Passed,
            IntegrationOutcome::Failed,
            IntegrationOutcome::Mutated,
            IntegrationOutcome::Conflict,
            IntegrationOutcome::Integrated,
            IntegrationOutcome::Superseded,
            IntegrationOutcome::Unknown,
        ] {
            let kind = EventKind::Integration {
                outcome,
                queue_us: 10,
                duration_us: 50,
                additional_checks: 7,
                checks_reused: 1,
                steps: None,
            };
            let row = serde_json::to_value(&kind).unwrap();
            assert_eq!(
                row,
                serde_json::json!({
                    "kind": "integration", "outcome": outcome.as_str(),
                    "queue_us": 10, "duration_us": 50, "additional_checks": 7, "checks_reused": 1
                })
            );
            assert_eq!(serde_json::from_value::<EventKind>(row).unwrap(), kind);
        }
    }

    #[test]
    fn compute_batch_payload_contains_only_counts_and_timings() {
        let kind = EventKind::ComputeBatch {
            candidates: 8,
            failed_steps: 1,
            wall_ms: 25,
            child_cpu_ms: 42,
            steps: IntegrationSteps {
                executed: 2,
                cache_hit: 3,
                batch_hit: 4,
                inflight_coalesced: 5,
                early_cutoff: 6,
                skipped_failed_dep: 7,
            },
        };
        let row = serde_json::to_value(&kind).unwrap();
        assert_eq!(
            row,
            serde_json::json!({
                "kind": "compute_batch", "candidates": 8, "failed_steps": 1,
                "wall_ms": 25, "child_cpu_ms": 42,
                "steps": {
                    "executed": 2, "cache_hit": 3, "batch_hit": 4,
                    "inflight_coalesced": 5, "early_cutoff": 6, "skipped_failed_dep": 7
                }
            })
        );
        assert_eq!(serde_json::from_value::<EventKind>(row).unwrap(), kind);
    }

    #[test]
    fn integration_steps_round_trip_only_counts_and_saturate() {
        let steps = IntegrationSteps {
            executed: 1,
            cache_hit: 2,
            batch_hit: 3,
            inflight_coalesced: 4,
            early_cutoff: 5,
            skipped_failed_dep: 6,
        };
        let kind = EventKind::Integration {
            outcome: IntegrationOutcome::Failed,
            queue_us: 2,
            duration_us: 3,
            additional_checks: 0,
            checks_reused: 0,
            steps: Some(steps),
        };
        let row = serde_json::to_value(&kind).unwrap();
        assert_eq!(
            row["steps"],
            serde_json::json!({
                "executed": 1, "cache_hit": 2, "batch_hit": 3,
                "inflight_coalesced": 4, "early_cutoff": 5, "skipped_failed_dep": 6
            })
        );
        assert_eq!(serde_json::from_value::<EventKind>(row).unwrap(), kind);

        let mut total = IntegrationSteps::default();
        total.saturating_add_assign(steps);
        assert_eq!(total, steps);
        total.saturating_add_assign(IntegrationSteps {
            executed: u64::MAX,
            ..Default::default()
        });
        assert_eq!(total.executed, u64::MAX);
        assert_eq!(total.cache_hit, 2);
    }

    #[test]
    fn future_integration_outcome_keeps_latency_sample() {
        let row = serde_json::json!({
            "schema": 1, "time": "2026-12-15T12:00:00Z",
            "build": {"sha": "abcdef0", "dirty": false}, "op_id": "01234567",
            "kind": "integration", "outcome": "future_outcome",
            "queue_us": 12, "duration_us": 34, "additional_checks": 0, "checks_reused": 0
        });
        let event: Event = serde_json::from_value(row).unwrap();
        assert_eq!(
            event.kind,
            EventKind::Integration {
                outcome: IntegrationOutcome::Unknown,
                queue_us: 12,
                duration_us: 34,
                additional_checks: 0,
                checks_reused: 0,
                steps: None,
            }
        );
    }

    #[test]
    fn run_context_accepts_legacy_and_future_schema_one_events() {
        let mut row = serde_json::json!({
            "schema": 1, "time": "2026-12-15T12:00:00Z",
            "build": {"sha": "abcdef0", "dirty": false}, "op_id": "01234567",
            "kind": "run", "total_us": 100, "exec_us": 60, "mount_us": 30,
            "warmth": "cold", "leased": false, "capture": false, "exit_class": "zero"
        });
        for (tag, expected) in [
            (None, RunContext::Unknown),
            (Some("future_context"), RunContext::Unknown),
            (Some("private_build"), RunContext::PrivateBuild),
            (Some("private_diagnostic"), RunContext::PrivateDiagnostic),
            (Some("projected"), RunContext::Projected),
        ] {
            if let Some(tag) = tag {
                row["context"] = tag.into();
            }
            let event: Event = serde_json::from_value(row.clone()).unwrap();
            let EventKind::Run {
                context, warmth, ..
            } = event.kind
            else {
                panic!("expected run event");
            };
            assert_eq!(context, expected);
            assert_eq!(warmth, RunWarmth::Cold);
            if expected != RunContext::Unknown {
                assert_eq!(serde_json::to_value(event).unwrap(), row);
            }
        }
    }

    #[test]
    fn language_from_path_maps_extensions() {
        assert_eq!(Language::from_path("src/app.tsx"), Language::TypeScript);
        assert_eq!(Language::from_path("lib/util.mjs"), Language::JavaScript);
        assert_eq!(Language::from_path("src/main.rs"), Language::Rust);
        assert_eq!(Language::from_path("pkg/mod.py"), Language::Python);
        assert_eq!(Language::from_path("cmd/main.go"), Language::Go);
        assert_eq!(Language::from_path("app/model.rb"), Language::Ruby);
        assert_eq!(Language::from_path("App.swift"), Language::Swift);
        assert_eq!(Language::from_path("App.vue"), Language::Vue);
        assert_eq!(Language::from_path("view.html.erb"), Language::Erb);
        assert_eq!(Language::from_path("package.json"), Language::Json);
        assert_eq!(Language::from_path("pnpm-lock.yaml"), Language::Yaml);
        assert_eq!(Language::from_path("Cargo.toml"), Language::Toml);
        assert_eq!(Language::from_path("nb.ipynb"), Language::Ipynb);
        assert_eq!(Language::from_path("README.md"), Language::Markdown);
        assert_eq!(Language::from_path("Makefile"), Language::Other);
    }

    #[test]
    fn repo_id_skips_uninitialized_and_persists_once_initialized() {
        let dir = TempDir::new().unwrap();
        assert_eq!(repo_id(dir.path()), None);
        assert!(!dir.path().join(".vepo").exists());

        fs::create_dir(dir.path().join(".vepo")).unwrap();
        let first = repo_id(dir.path()).expect("should create store-id");
        let second = repo_id(dir.path()).expect("should read existing store-id");
        assert_eq!(first, second);
        assert_eq!(first.len(), 32);
    }

    #[test]
    fn prune_only_removes_old_matching_event_files() {
        let dir = TempDir::new().unwrap();
        let today = NaiveDate::from_ymd_opt(2026, 12, 15).unwrap();
        let old = dir.path().join("2026-09-10.jsonl");
        let boundary = dir.path().join("2026-09-16.jsonl");
        let recent = dir.path().join("2026-12-14.jsonl");
        let unrelated = dir.path().join("notes.jsonl");
        let bad_date = dir.path().join("not-a-date.jsonl");

        for p in [&old, &boundary, &recent, &unrelated, &bad_date] {
            fs::write(p, "{}\n").unwrap();
        }
        prune_old_event_files(dir.path(), today);
        assert!(!old.exists(), "96-day-old event file should be pruned");
        assert!(boundary.exists(), "90-day-old event file should remain");
        assert!(recent.exists());
        assert!(unrelated.exists(), "non-matching file must not be touched");
        assert!(bad_date.exists(), "non-date file must not be touched");
    }
}

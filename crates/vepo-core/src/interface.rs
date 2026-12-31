//! Canonical v1.0 interface types, exit codes, error envelopes, and validation rules
//! shared across `vepo-cli`, `vepo-mcp`, `vepo-core`, `vepo-git`, `vepo-direct`, and `vepo-project`.

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

/// Normative JSON schema version for all v1.0 CLI `--json` and MCP responses.
pub const SCHEMA_VERSION: u32 = 1;

/// Standard CLI exit codes (§3.2 of `docs/INTERFACE_SPEC.md`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(i32)]
pub enum ExitCode {
    Ok = 0,
    Error = 1,
    Usage = 2,
    Conflict = 3,
    Stale = 4,
    Inconclusive = 5,
    VerifyFailed = 6,
    Retryable = 7,
    Partial = 8,
    RunInfraError = 125,
}

impl ExitCode {
    pub fn as_i32(self) -> i32 {
        self as i32
    }
}

/// Standard machine-readable error codes (§6.4 of `docs/INTERFACE_SPEC.md`).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum ErrorCode {
    CaptureFailed,
    SyncIncomplete,
    NotInitialized,
    InternalError,
    TargetRequired,
    ImmutableTarget,
    AmbiguousTarget,
    UnknownRef,
    RefExists,
    BaseMismatch,
    PolicyRequired,
    UnresolvedConflicts,
    Conflict,
    StaleRead,
    StaleDelta,
    HeadMoved,
    BranchMoved,
    Inconclusive,
    LockBusy,
    DirtyWorkspace,
    Timeout,
    Cancelled,
    SandboxUnavailable,
    RunInfraError,
}

impl ErrorCode {
    pub fn exit_code(self) -> ExitCode {
        match self {
            Self::CaptureFailed
            | Self::SyncIncomplete
            | Self::NotInitialized
            | Self::InternalError => ExitCode::Error,
            Self::TargetRequired
            | Self::ImmutableTarget
            | Self::AmbiguousTarget
            | Self::UnknownRef
            | Self::RefExists
            | Self::BaseMismatch
            | Self::PolicyRequired
            | Self::UnresolvedConflicts => ExitCode::Usage,
            Self::Conflict => ExitCode::Conflict,
            Self::StaleRead | Self::StaleDelta | Self::HeadMoved | Self::BranchMoved => {
                ExitCode::Stale
            }
            Self::Inconclusive => ExitCode::Inconclusive,
            Self::LockBusy | Self::DirtyWorkspace | Self::Timeout | Self::Cancelled => {
                ExitCode::Retryable
            }
            Self::SandboxUnavailable | Self::RunInfraError => ExitCode::RunInfraError,
        }
    }

    pub fn is_recoverable(self) -> bool {
        matches!(
            self,
            Self::StaleRead
                | Self::StaleDelta
                | Self::HeadMoved
                | Self::BranchMoved
                | Self::LockBusy
                | Self::DirtyWorkspace
                | Self::Timeout
                | Self::Cancelled
                | Self::Conflict
                | Self::TargetRequired
                | Self::ImmutableTarget
                | Self::AmbiguousTarget
                | Self::PolicyRequired
                | Self::UnresolvedConflicts
                | Self::SyncIncomplete
        )
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ErrorBody {
    pub code: ErrorCode,
    pub message: String,
    pub recoverable: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub hint: Option<String>,
    #[serde(default, skip_serializing_if = "serde_json::Value::is_null")]
    pub details: serde_json::Value,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ErrorEnvelope {
    pub schema_version: u32,
    pub error: ErrorBody,
}

impl ErrorEnvelope {
    pub fn new(code: ErrorCode, message: impl Into<String>) -> Self {
        Self {
            schema_version: SCHEMA_VERSION,
            error: ErrorBody {
                code,
                message: message.into(),
                recoverable: code.is_recoverable(),
                hint: None,
                details: serde_json::Value::Null,
            },
        }
    }

    pub fn with_hint(mut self, hint: impl Into<String>) -> Self {
        self.error.hint = Some(hint.into());
        self
    }

    pub fn with_details(mut self, details: serde_json::Value) -> Self {
        self.error.details = details;
        self
    }
}

// ---------------------------------------------------------------------------
// Core Enumerations (§6.1)
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum WorkspaceClass {
    UserPrimary,
    PrivateSession,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum WorkspaceState {
    Active,
    IdleClean,
    CrashedDirty,
    QuarantinedDirty,
}

impl WorkspaceState {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Active => "active",
            Self::IdleClean => "idle_clean",
            Self::CrashedDirty => "crashed_dirty",
            Self::QuarantinedDirty => "quarantined_dirty",
        }
    }

    pub fn parse(s: &str) -> Option<Self> {
        match s {
            "active" => Some(Self::Active),
            "idle_clean" => Some(Self::IdleClean),
            "crashed_dirty" => Some(Self::CrashedDirty),
            "quarantined_dirty" => Some(Self::QuarantinedDirty),
            _ => None,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum WorkerTier {
    Live,
    Warm,
    Cold,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ObservedView {
    WorkspaceDisk,
    BoundDelta,
    LatestRef,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum VerificationStatus {
    Verified,
    CounterfactualVerified,
    Untested,
    Stale,
    Inconclusive,
    Failed,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum JobState {
    Queued,
    Running,
    Succeeded,
    Failed,
    Cancelled,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ConflictStrategy {
    Ours,
    Theirs,
    Custom,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum EvidenceLevel {
    ExitCodeOnly = 0,
    StructuredCounts = 1,
    StructuredTestIds = 2,
}

impl EvidenceLevel {
    pub fn meets(self, min: Self) -> bool {
        self >= min
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AssumptionKind {
    Grep,
    Context,
    Read,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AssumptionProvenance {
    McpGrep,
    McpContext,
    McpRead,
    CliGrep,
    CliContext,
    CliRead,
    RgShim,
    HarnessHook,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Completeness {
    Complete,
    Incomplete,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum ReplayOutcome {
    Unchanged,
    Changed,
    Incomplete,
    Unavailable,
    InvalidatedBySelf,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum StandardVerdict {
    Passed,
    Failed,
    Inconclusive,
}

impl StandardVerdict {
    pub fn exit_code(self) -> ExitCode {
        match self {
            Self::Passed => ExitCode::Ok,
            Self::Failed => ExitCode::VerifyFailed,
            Self::Inconclusive => ExitCode::Inconclusive,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum CounterfactualVerdict {
    ReproducedAndFixed,
    NotReproduced,
    StillFailing,
    AblationPassed,
    Inconclusive,
}

impl CounterfactualVerdict {
    pub fn exit_code(self) -> ExitCode {
        match self {
            Self::ReproducedAndFixed => ExitCode::Ok,
            Self::NotReproduced | Self::StillFailing | Self::AblationPassed => {
                ExitCode::VerifyFailed
            }
            Self::Inconclusive => ExitCode::Inconclusive,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum InconclusiveReason {
    SplitAmbiguous,
    NoTestOps,
    NoImplOps,
    SetupOrCompileError,
    ZeroTestsExecuted,
    OpaqueExitCode,
    FlakyRerun,
}

// ---------------------------------------------------------------------------
// Domain Schemas (§6.2 & §6.3)
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct DiskAccounting {
    pub logical_mb: f64,
    pub physical_mb: f64,
    pub shared_mb: f64,
    pub unknown: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WorkspaceInfo {
    pub workspace_id: String,
    pub class: WorkspaceClass,
    pub state: WorkspaceState,
    pub path: String,
    pub bound_ref: Option<String>,
    pub bound_delta_id: Option<String>,
    pub owner_pid: Option<u32>,
    pub deps_fingerprint: Option<String>,
    pub readiness: WorkerTier,
    pub last_used_at: String,
    pub idle_sec: u64,
    pub pending_writes: bool,
    pub reuse_eligible: bool,
    pub rss_mb: u64,
    pub disk: DiskAccounting,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct ExecutionPhasesMs {
    pub acquire: u64,
    pub project: u64,
    pub deps: u64,
    pub exec: u64,
    pub capture: u64,
    pub cleanup: u64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExecutionMeta {
    pub worker_tier: WorkerTier,
    pub previous_delta_id: Option<String>,
    pub changed_paths_count: usize,
    pub reuse_reason: String,
    pub deps_synced: bool,
    pub total_ms: u64,
    pub phases_ms: ExecutionPhasesMs,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OverlapAdvisory {
    pub sibling_ref: String,
    pub sibling_delta_id: String,
    pub shared_base: bool,
    pub paths: Vec<String>,
    pub symbols: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StaleAssumptionAdvisory {
    pub assumption_id: String,
    pub kind: AssumptionKind,
    pub provenance: AssumptionProvenance,
    pub query: String,
    pub scope: Option<String>,
    pub completeness: Completeness,
    pub replay_outcome: ReplayOutcome,
    pub uncertainty_reasons: Vec<String>,
    pub before_summary: String,
    pub after_summary: String,
    pub introduced_by_delta_id: Option<String>,
    pub introduced_by_ref: Option<String>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct Advisories {
    pub overlaps: Vec<OverlapAdvisory>,
    pub stale_assumptions: Vec<StaleAssumptionAdvisory>,
}

impl Advisories {
    pub fn is_empty(&self) -> bool {
        self.overlaps.is_empty() && self.stale_assumptions.is_empty()
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AssumptionRecord {
    pub assumption_id: String,
    pub kind: AssumptionKind,
    pub provenance: AssumptionProvenance,
    pub observed_view: ObservedView,
    pub bound_delta_id: String,
    pub dirty_overlay_digest: Option<String>,
    pub query: String,
    pub scope: Option<String>,
    pub options: BTreeMap<String, serde_json::Value>,
    pub completeness: Completeness,
    pub result_digest: String,
    pub result_summary: String,
    pub created_at: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VerdictRecord {
    pub schema_version: u32,
    pub verdict_id: String,
    pub mode: String, // "standard" | "counterfactual"
    pub pinned_base_oid: String,
    pub pinned_delta_ids: Vec<String>,
    pub candidate_delta_id: String,
    pub pinned_tree_oid: String,
    pub policy: Option<String>,
    pub policy_digest: String,
    pub command: Vec<String>,
    pub deps_fingerprint: String,
    pub env_fingerprint: String,
    pub runner_mutated_inputs: bool,
    pub evidence_level: EvidenceLevel,
    pub verdict: String,
    pub exit_code: i32,
    pub tests_executed: usize,
    pub failed_test_ids: Vec<String>,
    pub inconclusive_reason: Option<InconclusiveReason>,
    pub log_id: String,
    pub created_at: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub execution: Option<ExecutionMeta>,
    #[serde(default)]
    pub advisories: Advisories,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CounterfactualSplit {
    pub method: String,
    pub test_ops: Vec<String>,
    pub impl_ops: Vec<String>,
    pub regression_test_ids: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CounterfactualCheck {
    pub role: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub removed_op: Option<String>,
    pub candidate_delta_id: String,
    pub outcome: String,
    pub exit_code: i32,
    pub tests_executed: usize,
    pub failed_test_ids: Vec<String>,
    pub passed_test_ids: Vec<String>,
    pub skipped_test_ids: Vec<String>,
    pub setup_or_compile_error: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub execution: Option<ExecutionMeta>,
    pub log_id: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CounterfactualMatrix {
    pub schema_version: u32,
    pub verdict_id: String,
    pub mode: String,
    pub pinned_base_oid: String,
    pub pinned_delta_ids: Vec<String>,
    pub candidate_delta_id: String,
    pub pinned_tree_oid: String,
    pub policy: Option<String>,
    pub policy_digest: String,
    pub command: Vec<String>,
    pub deps_fingerprint: String,
    pub env_fingerprint: String,
    pub runner_mutated_inputs: bool,
    pub evidence_level: EvidenceLevel,
    pub runner_parser: String,
    pub split: CounterfactualSplit,
    pub verdict: CounterfactualVerdict,
    pub uncertainty_reasons: Vec<String>,
    pub checks: Vec<CounterfactualCheck>,
    pub inconclusive_reason: Option<InconclusiveReason>,
    pub advisories: Advisories,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GrepMatchItem {
    pub path: String,
    pub line: usize,
    pub column: usize,
    pub text: String,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub context_before: Vec<String>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub context_after: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GrepResult {
    pub schema_version: u32,
    pub delta_id: String,
    pub observed_view: ObservedView,
    pub matches: Vec<GrepMatchItem>,
    pub complete: bool,
    pub incomplete_reason: Option<String>,
    pub assumption_id: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DeltaListItem {
    pub ref_name: String,
    pub delta_id: String,
    pub base_oid: String,
    pub parents: Vec<String>,
    pub verification_status: VerificationStatus,
    pub updated_at: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SwitchResult {
    pub schema_version: u32,
    pub path: String,
    pub previous_ref: Option<String>,
    pub ref_name: Option<String>,
    pub delta_id: String,
    pub detached: bool,
    pub captured_ops: usize,
    pub execution: ExecutionMeta,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct StatusResult {
    pub schema_version: u32,
    pub host_head_oid: String,
    pub deltas: Vec<DeltaListItem>,
    pub workspaces: Vec<WorkspaceInfo>,
    pub advisories: Advisories,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RunResult {
    pub schema_version: u32,
    pub delta_id: String,
    pub child_exit_code: i32,
    pub stdout: String,
    pub stderr: String,
    pub truncated: bool,
    pub log_id: String,
    pub captured_ops: usize,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub execution: Option<ExecutionMeta>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct JobHandle {
    pub schema_version: u32,
    pub job_id: String,
    pub log_id: String,
    pub state: JobState,
    pub elapsed_ms: u64,
    pub result_kind: String,
    pub result: Option<serde_json::Value>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct QueueAccepted {
    pub ref_name: String,
    pub delta_id: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct QueueRejected {
    pub ref_name: String,
    pub delta_id: String,
    pub rejection_reason: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub failing_check_log_id: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct QueueResult {
    pub schema_version: u32,
    pub pinned_base_oid: String,
    pub final_candidate_delta_id: Option<String>,
    pub final_tree_oid: Option<String>,
    pub verdict_id: Option<String>,
    pub accepted: Vec<QueueAccepted>,
    pub rejected: Vec<QueueRejected>,
    pub landed_commit_oid: Option<String>,
    pub advisories: Advisories,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CompareCandidate {
    pub ref_name: Option<String>,
    pub delta_id: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CompareCell {
    pub test_source_delta_id: String,
    pub test_source_ref: Option<String>,
    pub impl_delta_id: String,
    pub impl_ref: Option<String>,
    pub outcome: String,
    pub exit_code: i32,
    pub log_id: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CompareResult {
    pub schema_version: u32,
    pub pinned_base_oid: String,
    pub candidates: Vec<CompareCandidate>,
    pub matrix: Vec<CompareCell>,
}

// ---------------------------------------------------------------------------
// Persisted logs (`vepo logs` / `vepo_logs`)
// ---------------------------------------------------------------------------

/// The `stream` values `vepo logs --stream` and the `vepo_logs` MCP tool accept.
pub const LOG_STREAMS: [&str; 3] = ["stdout", "stderr", "combined"];

/// Checks a caller-supplied log `stream`: one of [`LOG_STREAMS`], or an error naming them. Callers
/// run this before [`persisted_log_path`], which reads the combined log for any other name.
pub fn validate_log_stream(stream: &str) -> Result<&'static str, String> {
    LOG_STREAMS
        .into_iter()
        .find(|known| *known == stream)
        .ok_or_else(|| {
            format!(
                "unknown log stream `{stream}` (expected one of: {})",
                LOG_STREAMS.join(", ")
            )
        })
}

/// Path of one persisted log stream, `<repo>/.vepo/logs/<log_id>.<stream>`.
///
/// `log_id` comes straight from the command line or an MCP client, so it must be
/// a single file name: `None` for anything that could leave the logs directory.
/// Any `stream` other than `stdout` or `stderr` reads the combined log.
pub fn persisted_log_path(
    repo_root: &std::path::Path,
    log_id: &str,
    stream: &str,
) -> Option<std::path::PathBuf> {
    let plain = !log_id.is_empty()
        && !log_id.starts_with('.')
        && log_id
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'_' | b'-' | b'.'));
    if !plain {
        return None;
    }
    let ext = match stream {
        "stdout" => "stdout",
        "stderr" => "stderr",
        _ => "combined",
    };
    Some(
        repo_root
            .join(".vepo")
            .join("logs")
            .join(format!("{log_id}.{ext}")),
    )
}

// ---------------------------------------------------------------------------
// Ref Name Validation (§1.1 — git check-ref-format + no delta_id collision)
// ---------------------------------------------------------------------------

/// Shortest Delta ID prefix accepted as a target (§1.1: "unambiguous ≥8-char prefix").
pub const MIN_DELTA_ID_PREFIX_LEN: usize = 8;
/// Length of a full Delta ID (hex-encoded BLAKE3).
pub const DELTA_ID_LEN: usize = 64;

/// Returns true if `s` has the syntax of a `delta_id` or `delta_id` prefix: 8 to 64 hex digits,
/// as IDs are stored and printed today, optionally in the spec's `d_<hex>` spelling. This is
/// purely syntactic; it does not say that such a Delta exists.
pub fn looks_like_delta_id(s: &str) -> bool {
    let hex = s.strip_prefix("d_").unwrap_or(s);
    (MIN_DELTA_ID_PREFIX_LEN..=DELTA_ID_LEN).contains(&hex.len())
        && hex.bytes().all(|b| b.is_ascii_hexdigit())
}

/// Validate a ref name against `git check-ref-format` rules under `refs/vepo/<name>`
/// and ensure it cannot collide with `delta_id` syntax. This is the only ref-name validator:
/// the CLI, drafts and flow plans all call it.
pub fn validate_ref_name(name: &str) -> Result<(), String> {
    if name.is_empty() {
        return Err("ref name cannot be empty".into());
    }
    if looks_like_delta_id(name) {
        return Err(format!(
            "ref name `{name}` is reserved for Delta IDs (8 to 64 hex digits, with or without a `d_` prefix); add a non-hex character"
        ));
    }
    if name.starts_with('-') {
        return Err(format!(
            "invalid ref name `{name}`: a leading `-` would be read as a command-line option"
        ));
    }
    if name.starts_with('/') || name.ends_with('/') || name.ends_with('.') {
        return Err(format!(
            "invalid ref name `{name}`: invalid leading/trailing character"
        ));
    }
    if name.contains("//") || name.contains("..") || name.contains("@{") || name == "@" {
        return Err(format!(
            "invalid ref name `{name}`: contains forbidden Git ref sequence"
        ));
    }
    for ch in name.chars() {
        if ch.is_control()
            || ch.is_whitespace()
            || matches!(ch, '~' | '^' | ':' | '?' | '*' | '[' | '\\')
        {
            return Err(format!(
                "invalid ref name `{name}`: contains forbidden character `{ch}`"
            ));
        }
    }
    for seg in name.split('/') {
        if seg.is_empty() || seg.starts_with('.') || seg.ends_with(".lock") {
            return Err(format!(
                "invalid ref name `{name}`: segment `{seg}` violates Git ref rules"
            ));
        }
    }
    Ok(())
}

/// Check whether `candidate` has a Git directory/file (D/F) ref collision with any existing ref.
pub fn check_ref_df_collision<'a, I>(candidate: &str, existing: I) -> Result<(), String>
where
    I: IntoIterator<Item = &'a str>,
{
    let cand_prefix = format!("{candidate}/");
    for ex in existing {
        if ex == candidate {
            continue;
        }
        if ex.starts_with(&cand_prefix) || candidate.starts_with(&format!("{ex}/")) {
            return Err(format!(
                "ref `{candidate}` has a directory/file collision with existing ref `{ex}` under refs/vepo/"
            ));
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn validate_log_stream_rejects_undocumented_names() {
        for stream in LOG_STREAMS {
            assert_eq!(validate_log_stream(stream), Ok(stream));
        }
        for stream in ["", "out", "STDOUT", "stdout ", "combined.bak"] {
            let err = validate_log_stream(stream).unwrap_err();
            assert!(err.contains("stdout, stderr, combined"), "{err}");
        }
    }

    #[test]
    fn persisted_log_path_stays_inside_the_logs_directory() {
        let repo = std::path::Path::new("/repo");
        let logs = repo.join(".vepo").join("logs");
        assert_eq!(
            persisted_log_path(repo, "log_0123456789abcdef", "stdout"),
            Some(logs.join("log_0123456789abcdef.stdout"))
        );
        assert_eq!(
            persisted_log_path(repo, "log_k1", "anything"),
            Some(logs.join("log_k1.combined"))
        );
        for escaping in [
            "", "..", "../vepo", "a/b", "/etc/x", "a\\b", ".hidden", "a\0b",
        ] {
            assert_eq!(
                persisted_log_path(repo, escaping, "stderr"),
                None,
                "{escaping:?}"
            );
        }
    }

    #[test]
    fn validates_ref_names_and_df_collisions() {
        assert!(validate_ref_name("fix-auth").is_ok());
        assert!(validate_ref_name("feat/oauth-2").is_ok());
        assert!(validate_ref_name("a//b").is_err());
        assert!(validate_ref_name("a/.b").is_err());
        assert!(validate_ref_name("feat.lock").is_err());
        assert!(validate_ref_name("d_12345678").is_err());
        assert!(validate_ref_name("a..b").is_err());
        assert!(validate_ref_name("-x").is_err());

        assert!(check_ref_df_collision("feat/sub", ["feat"].into_iter()).is_err());
        assert!(check_ref_df_collision("feat", ["feat/sub"].into_iter()).is_err());
        assert!(check_ref_df_collision("feat-2", ["feat"].into_iter()).is_ok());
    }

    #[test]
    fn delta_id_syntax_is_bare_hex_and_reserved_from_ref_names() {
        let full = "91fe5ecee654".repeat(6)[..64].to_string();
        // What `vepo` prints: full 64-hex IDs and their 12-hex short form.
        for id in [&full[..], &full[..12], &full[..8], "DEADBEEF", "d_12345678"] {
            assert!(looks_like_delta_id(id), "{id}");
            assert!(validate_ref_name(id).is_err(), "{id}");
        }
        // Too short, too long, or containing any non-hex character: ordinary names.
        let too_long = format!("{full}0");
        for name in [
            "abc123",
            "beef",
            "deadbee",
            "fix-auth",
            "feat/oauth-2",
            "bbn-plan-a",
            "w2-store",
            "deadbeef-fix",
            "feat/deadbeef",
            "deadbeefg",
            "d_1234567",
            "d_main",
            "HEAD",
            "main",
            "recovered/fix-auth-20261231T000000Z",
            too_long.as_str(),
        ] {
            assert!(!looks_like_delta_id(name), "{name}");
            assert!(validate_ref_name(name).is_ok(), "{name}");
        }
    }
}

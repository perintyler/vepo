//! Opt-in local usage trace recorder (`VEPO_TRACE_LOG=/path/to/trace.jsonl`).
//!
//! Unlike `vepo_core::events` (which is always-on and strictly privacy-scrubbed of
//! paths, patterns, and command arguments), this module is **disabled by default**
//! and only writes when `VEPO_TRACE_LOG` is explicitly set. Its purpose is to
//! record real `rg` shim, `vepo` CLI, and `vepo mcp` invocations locally so they
//! can be replayed differentially against shimmed/refactored implementations
//! (e.g. `scripts/replay_trace.py`).

use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::{Path, PathBuf};

pub const TRACE_SCHEMA_VERSION: u32 = 1;
const MAX_MCP_ARGS_BYTES: usize = 64 * 1024;
const MAX_ERROR_BYTES: usize = 512;

/// Safe, non-secret environment variables relevant to shim/CLI/MCP routing.
const ALLOWLISTED_ENV_VARS: &[&str] = &[
    "VEPO_DELTA",
    "VEPO_TASK",
    "VEPO_SLOT",
    "VEPO_SLOT_DIR",
    "VEPO_LEASE",
    "VEPO_NO_SHIM",
    "VEPO_NO_RG_SHIM",
    "VEPO_NO_HOOKS",
    "VEPO_SLOT_PREWARM",
    "RIPGREP_CONFIG_PATH",
];

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct TraceBuild {
    pub sha: String,
    pub dirty: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "surface", rename_all = "snake_case")]
pub enum TracePayload {
    RgShim {
        args: Vec<String>,
        mode: String,
        reason: String,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        exit_code: Option<i32>,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        stdout_bytes: Option<usize>,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        stdout_lines: Option<usize>,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        stdout_blake3: Option<String>,
    },
    Cli {
        args: Vec<String>,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        command: Option<String>,
        exit_code: i32,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        outcome: Option<String>,
    },
    Mcp {
        tool: String,
        arguments: serde_json::Value,
        ok: bool,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        result_bytes: Option<usize>,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        result_blake3: Option<String>,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        error: Option<String>,
    },
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct TraceRecord {
    pub schema: u32,
    pub time: DateTime<Utc>,
    pub build: TraceBuild,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub cwd: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub repo_root: Option<String>,
    pub duration_us: u64,
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub env: BTreeMap<String, String>,
    #[serde(flatten)]
    pub payload: TracePayload,
}

/// Returns the configured trace log path when `VEPO_TRACE_LOG` is set and non-empty.
pub fn trace_log_path() -> Option<PathBuf> {
    let raw = std::env::var_os("VEPO_TRACE_LOG")?;
    if raw.is_empty() {
        return None;
    }
    if let Some(s) = raw.to_str() {
        let trimmed = s.trim();
        if trimmed.is_empty() {
            return None;
        }
        return Some(PathBuf::from(trimmed));
    }
    Some(PathBuf::from(raw))
}

/// Fast check for whether trace recording is enabled.
#[inline]
pub fn is_enabled() -> bool {
    trace_log_path().is_some()
}

fn collect_safe_env() -> BTreeMap<String, String> {
    let mut env = BTreeMap::new();
    for key in ALLOWLISTED_ENV_VARS {
        if let Ok(val) = std::env::var(key) {
            if !val.is_empty() {
                env.insert((*key).to_string(), val);
            }
        }
    }
    env
}

fn current_build() -> TraceBuild {
    let bi = crate::build_info();
    TraceBuild {
        sha: bi.sha.to_string(),
        dirty: bi.dirty,
    }
}

fn canonical_cwd_string(cwd: Option<&Path>) -> Option<String> {
    let raw = cwd
        .map(PathBuf::from)
        .or_else(|| std::env::current_dir().ok())?;
    let canon = fs::canonicalize(&raw).unwrap_or(raw);
    Some(canon.display().to_string())
}

fn write_record_to_path(path: &Path, rec: &TraceRecord) {
    if let Some(parent) = path.parent() {
        if !parent.as_os_str().is_empty() {
            let _ = fs::create_dir_all(parent);
        }
    }
    let Ok(mut line) = serde_json::to_string(rec) else {
        return;
    };
    line.push('\n');

    let mut opts = OpenOptions::new();
    opts.create(true).append(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        opts.mode(0o600);
    }
    let Ok(mut f) = opts.open(path) else {
        return;
    };
    #[cfg(unix)]
    {
        use std::os::unix::io::AsRawFd;
        let fd = f.as_raw_fd();
        let locked = unsafe { libc::flock(fd, libc::LOCK_EX) } == 0;
        let _ = f.write_all(line.as_bytes());
        if locked {
            unsafe {
                libc::flock(fd, libc::LOCK_UN);
            }
        }
    }
    #[cfg(not(unix))]
    {
        let _ = f.write_all(line.as_bytes());
    }
}

fn record_payload_to_path(
    path: &Path,
    cwd: Option<&Path>,
    repo_root: Option<&Path>,
    duration_us: u64,
    payload: TracePayload,
) {
    let rec = TraceRecord {
        schema: TRACE_SCHEMA_VERSION,
        time: Utc::now(),
        build: current_build(),
        cwd: canonical_cwd_string(cwd),
        repo_root: repo_root.map(|p| p.display().to_string()),
        duration_us,
        env: collect_safe_env(),
        payload,
    };
    write_record_to_path(path, &rec);
}

fn truncate_utf8(s: &str, max_bytes: usize) -> String {
    if s.len() <= max_bytes {
        return s.to_string();
    }
    let mut end = max_bytes;
    while end > 0 && !s.is_char_boundary(end) {
        end -= 1;
    }
    format!("{}...", &s[..end])
}

fn bound_mcp_arguments(arguments: &serde_json::Value) -> serde_json::Value {
    match serde_json::to_string(arguments) {
        Ok(serialized) if serialized.len() > MAX_MCP_ARGS_BYTES => {
            serde_json::json!({
                "_truncated": true,
                "bytes": serialized.len(),
            })
        }
        _ => arguments.clone(),
    }
}

/// Record an `rg` shim invocation (either fast-path or fallback).
#[allow(clippy::too_many_arguments)]
pub fn record_rg_shim(
    cwd: Option<&Path>,
    repo_root: Option<&Path>,
    args: &[String],
    mode: &str,
    reason: &str,
    duration_us: u64,
    exit_code: Option<i32>,
    stdout: Option<&str>,
) {
    let Some(path) = trace_log_path() else {
        return;
    };
    let (stdout_bytes, stdout_lines, stdout_blake3) = match stdout {
        Some(s) => (
            Some(s.len()),
            Some(s.lines().count()),
            Some(blake3::hash(s.as_bytes()).to_hex().to_string()),
        ),
        None => (None, None, None),
    };
    record_payload_to_path(
        &path,
        cwd,
        repo_root,
        duration_us,
        TracePayload::RgShim {
            args: args.to_vec(),
            mode: mode.to_string(),
            reason: reason.to_string(),
            exit_code,
            stdout_bytes,
            stdout_lines,
            stdout_blake3,
        },
    );
}

/// Record a `vepo` CLI invocation.
pub fn record_cli(
    repo_root: Option<&Path>,
    args: &[String],
    command: Option<&str>,
    exit_code: i32,
    outcome: Option<&str>,
    duration_us: u64,
) {
    let Some(path) = trace_log_path() else {
        return;
    };
    record_payload_to_path(
        &path,
        None,
        repo_root,
        duration_us,
        TracePayload::Cli {
            args: args.to_vec(),
            command: command.map(str::to_string),
            exit_code,
            outcome: outcome.map(str::to_string),
        },
    );
}

/// Record a `vepo mcp` tool invocation.
pub fn record_mcp(
    repo_root: Option<&Path>,
    tool: &str,
    arguments: &serde_json::Value,
    ok: bool,
    result_text: Option<&str>,
    error: Option<&str>,
    duration_us: u64,
) {
    let Some(path) = trace_log_path() else {
        return;
    };
    let (result_bytes, result_blake3) = match result_text {
        Some(s) => (
            Some(s.len()),
            Some(blake3::hash(s.as_bytes()).to_hex().to_string()),
        ),
        None => (None, None),
    };
    let truncated_error = error.map(|e| truncate_utf8(e, MAX_ERROR_BYTES));
    record_payload_to_path(
        &path,
        None,
        repo_root,
        duration_us,
        TracePayload::Mcp {
            tool: tool.to_string(),
            arguments: bound_mcp_arguments(arguments),
            ok,
            result_bytes,
            result_blake3,
            error: truncated_error,
        },
    );
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::Mutex;
    use tempfile::TempDir;

    static ENV_LOCK: Mutex<()> = Mutex::new(());

    #[test]
    fn write_and_roundtrip_trace_records() {
        let dir = TempDir::new().unwrap();
        let path = dir.path().join("nested").join("trace.jsonl");

        let rg_rec = TraceRecord {
            schema: TRACE_SCHEMA_VERSION,
            time: Utc::now(),
            build: TraceBuild {
                sha: "deadbeef".into(),
                dirty: false,
            },
            cwd: Some("/tmp/slot-0".into()),
            repo_root: Some("/tmp/repo".into()),
            duration_us: 1234,
            env: BTreeMap::from([("VEPO_DELTA".into(), "work".into())]),
            payload: TracePayload::RgShim {
                args: vec!["-n".into(), "foo".into(), "src".into()],
                mode: "fast_path".into(),
                reason: "ok".into(),
                exit_code: Some(0),
                stdout_bytes: Some(12),
                stdout_lines: Some(1),
                stdout_blake3: Some(blake3::hash(b"src/a.rs:1:x").to_hex().to_string()),
            },
        };
        write_record_to_path(&path, &rg_rec);

        let cli_rec = TraceRecord {
            schema: TRACE_SCHEMA_VERSION,
            time: Utc::now(),
            build: TraceBuild {
                sha: "deadbeef".into(),
                dirty: false,
            },
            cwd: Some("/tmp/repo".into()),
            repo_root: Some("/tmp/repo".into()),
            duration_us: 5678,
            env: BTreeMap::new(),
            payload: TracePayload::Cli {
                args: vec!["status".into(), "--json".into()],
                command: Some("status".into()),
                exit_code: 0,
                outcome: Some("ok".into()),
            },
        };
        write_record_to_path(&path, &cli_rec);

        let mcp_rec = TraceRecord {
            schema: TRACE_SCHEMA_VERSION,
            time: Utc::now(),
            build: TraceBuild {
                sha: "deadbeef".into(),
                dirty: false,
            },
            cwd: Some("/tmp/repo".into()),
            repo_root: Some("/tmp/repo".into()),
            duration_us: 9012,
            env: BTreeMap::from([("VEPO_TASK".into(), "feat".into())]),
            payload: TracePayload::Mcp {
                tool: "vepo_grep".into(),
                arguments: serde_json::json!({"pattern": "foo"}),
                ok: true,
                result_bytes: Some(42),
                result_blake3: Some(blake3::hash(b"match").to_hex().to_string()),
                error: None,
            },
        };
        write_record_to_path(&path, &mcp_rec);

        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mode = fs::metadata(&path).unwrap().permissions().mode() & 0o777;
            assert_eq!(
                mode, 0o600,
                "trace file must be created with 0600 permissions"
            );
        }

        let raw = fs::read_to_string(&path).unwrap();
        let lines: Vec<&str> = raw.lines().collect();
        assert_eq!(lines.len(), 3);
        let parsed0: TraceRecord = serde_json::from_str(lines[0]).unwrap();
        let parsed1: TraceRecord = serde_json::from_str(lines[1]).unwrap();
        let parsed2: TraceRecord = serde_json::from_str(lines[2]).unwrap();
        assert_eq!(parsed0, rg_rec);
        assert_eq!(parsed1, cli_rec);
        assert_eq!(parsed2, mcp_rec);
        assert!(lines[0].contains("\"surface\":\"rg_shim\""));
        assert!(lines[1].contains("\"surface\":\"cli\""));
        assert!(lines[2].contains("\"surface\":\"mcp\""));
    }

    #[test]
    fn truncate_utf8_respects_char_boundaries() {
        // Each '🦀' is 4 bytes; 200 crabs = 800 bytes > 512.
        let s = "🦀".repeat(200);
        let out = truncate_utf8(&s, MAX_ERROR_BYTES);
        assert!(out.ends_with("..."));
        assert!(out.len() <= MAX_ERROR_BYTES + 3);
        assert_eq!(out.trim_end_matches("...").len() % 4, 0);
    }

    #[test]
    fn bound_mcp_arguments_truncates_oversized_payload() {
        let small = serde_json::json!({"path": "src/main.rs"});
        assert_eq!(bound_mcp_arguments(&small), small);

        let huge = serde_json::json!({"content": "a".repeat(MAX_MCP_ARGS_BYTES + 100)});
        let bounded = bound_mcp_arguments(&huge);
        assert_eq!(bounded["_truncated"], serde_json::json!(true));
        assert!(bounded["bytes"].as_u64().unwrap() as usize > MAX_MCP_ARGS_BYTES);
    }

    #[test]
    fn env_allowlist_and_trace_log_path_toggle() {
        let _guard = ENV_LOCK.lock().unwrap();
        let prev_trace = std::env::var_os("VEPO_TRACE_LOG");
        let prev_task = std::env::var_os("VEPO_TASK");
        let prev_secret = std::env::var_os("OPENAI_API_KEY");

        std::env::remove_var("VEPO_TRACE_LOG");
        assert!(!is_enabled());
        assert!(trace_log_path().is_none());

        std::env::set_var("VEPO_TRACE_LOG", "   ");
        assert!(!is_enabled());

        std::env::set_var("VEPO_TRACE_LOG", "/tmp/vepo-test-trace.jsonl");
        assert!(is_enabled());
        assert_eq!(
            trace_log_path(),
            Some(PathBuf::from("/tmp/vepo-test-trace.jsonl"))
        );

        std::env::set_var("VEPO_TASK", "my-task");
        std::env::set_var("OPENAI_API_KEY", "sk-secret-do-not-record");
        let safe = collect_safe_env();
        assert_eq!(safe.get("VEPO_TASK").map(String::as_str), Some("my-task"));
        assert!(!safe.contains_key("OPENAI_API_KEY"));

        match prev_trace {
            Some(v) => std::env::set_var("VEPO_TRACE_LOG", v),
            None => std::env::remove_var("VEPO_TRACE_LOG"),
        }
        match prev_task {
            Some(v) => std::env::set_var("VEPO_TASK", v),
            None => std::env::remove_var("VEPO_TASK"),
        }
        match prev_secret {
            Some(v) => std::env::set_var("OPENAI_API_KEY", v),
            None => std::env::remove_var("OPENAI_API_KEY"),
        }
    }
}

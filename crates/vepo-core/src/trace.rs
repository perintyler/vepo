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

/// Safe, non-secret environment variables relevant to shim/CLI/MCP routing.
const ALLOWLISTED_ENV_VARS: &[&str] = &[
    "VEPO_DELTA",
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
    let s = raw.to_string_lossy();
    let trimmed = s.trim();
    if trimmed.is_empty() {
        return None;
    }
    Some(PathBuf::from(trimmed))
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
    if let Ok(mut f) = OpenOptions::new().create(true).append(true).open(path) {
        let _ = f.write_all(line.as_bytes());
    }
}

fn record_payload(
    cwd: Option<&Path>,
    repo_root: Option<&Path>,
    duration_us: u64,
    payload: TracePayload,
) {
    let Some(path) = trace_log_path() else {
        return;
    };
    let resolved_cwd = cwd
        .map(PathBuf::from)
        .or_else(|| std::env::current_dir().ok())
        .map(|p| p.display().to_string());
    let rec = TraceRecord {
        schema: TRACE_SCHEMA_VERSION,
        time: Utc::now(),
        build: current_build(),
        cwd: resolved_cwd,
        repo_root: repo_root.map(|p| p.display().to_string()),
        duration_us,
        env: collect_safe_env(),
        payload,
    };
    write_record_to_path(&path, &rec);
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
    if !is_enabled() {
        return;
    }
    let (stdout_bytes, stdout_lines, stdout_blake3) = match stdout {
        Some(s) => (
            Some(s.len()),
            Some(s.lines().count()),
            Some(blake3::hash(s.as_bytes()).to_hex().to_string()),
        ),
        None => (None, None, None),
    };
    record_payload(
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
    if !is_enabled() {
        return;
    }
    record_payload(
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
    if !is_enabled() {
        return;
    }
    let (result_bytes, result_blake3) = match result_text {
        Some(s) => (
            Some(s.len()),
            Some(blake3::hash(s.as_bytes()).to_hex().to_string()),
        ),
        None => (None, None),
    };
    let truncated_error = error.map(|e| {
        if e.len() > 512 {
            let mut end = 512;
            while !e.is_char_boundary(end) {
                end -= 1;
            }
            format!("{}...", &e[..end])
        } else {
            e.to_string()
        }
    });
    record_payload(
        None,
        repo_root,
        duration_us,
        TracePayload::Mcp {
            tool: tool.to_string(),
            arguments: arguments.clone(),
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
    use tempfile::TempDir;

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

        let raw = fs::read_to_string(&path).unwrap();
        let lines: Vec<&str> = raw.lines().collect();
        assert_eq!(lines.len(), 2);
        let parsed0: TraceRecord = serde_json::from_str(lines[0]).unwrap();
        let parsed1: TraceRecord = serde_json::from_str(lines[1]).unwrap();
        assert_eq!(parsed0, rg_rec);
        assert_eq!(parsed1, cli_rec);
        assert!(lines[0].contains("\"surface\":\"rg_shim\""));
        assert!(lines[1].contains("\"surface\":\"cli\""));
    }
}

//! The streaming and finite APIs use the same complete snapshot.
use crate::diagnostic::Diagnostic;
use anyhow::{ensure, Result};
use serde::{Deserialize, Deserializer, Serialize};
use std::collections::HashSet;

pub const MAX_LINE_BYTES: usize = 65_536;

#[derive(Debug, Clone, PartialEq, Eq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Snapshot {
    pub generation: u64,
    pub checks: Vec<Check>,
}

/// Equality includes every execution option, including the order of inputs.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Check {
    pub key: String,
    pub inputs: Vec<String>,
    pub argv: Vec<String>,
    #[serde(
        default,
        deserialize_with = "installation",
        skip_serializing_if = "Option::is_none"
    )]
    pub installation: Option<String>,
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub sdk_build: bool,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub readonly_paths: Vec<String>,
}

// Only omission selects source-only execution. An explicit null must not
// downgrade a malformed frozen request.
fn installation<'de, D: Deserializer<'de>>(d: D) -> Result<Option<String>, D::Error> {
    String::deserialize(d).map(Some)
}

pub fn validate_jobs(jobs: usize) -> Result<()> {
    ensure!((1..=4).contains(&jobs), "live jobs must be between 1 and 4");
    Ok(())
}

fn full_id(id: &str) -> bool {
    id.len() == 64
        && id
            .bytes()
            .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
}

impl Snapshot {
    pub fn validate(&self) -> Result<()> {
        ensure!(self.generation > 0, "generation must be positive");
        ensure!(
            (1..=32).contains(&self.checks.len()),
            "expected 1 to 32 live checks"
        );
        let mut keys = HashSet::new();
        for check in &self.checks {
            ensure!(
                (1..=64).contains(&check.key.len())
                    && check
                        .key
                        .bytes()
                        .all(|b| b.is_ascii_alphanumeric() || b"._-".contains(&b)),
                "invalid live check key"
            );
            ensure!(keys.insert(&check.key), "duplicate live check key");
            let mut inputs = HashSet::new();
            ensure!(
                (1..=16).contains(&check.inputs.len())
                    && check
                        .inputs
                        .iter()
                        .all(|id| full_id(id) && inputs.insert(id)),
                "expected 1 to 16 distinct full Delta IDs"
            );
            ensure!(
                !check.sdk_build || check.installation.is_some(),
                "sdk_build requires a frozen installation"
            );
            if let Some(id) = &check.installation {
                ensure!(full_id(id), "expected full installation ID");
            }
            ensure!(
                (1..=128).contains(&check.argv.len())
                    && !check.argv[0].trim().is_empty()
                    && check.argv.iter().all(|arg| !arg.contains('\0')),
                "invalid live argv"
            );
            ensure!(check.readonly_paths.len() <= 128, "too many readonly paths");
            for path in &check.readonly_paths {
                ensure!(
                    vepo_core::validate_rel_path(path)? == *path,
                    "expected canonical readonly path"
                );
            }
        }
        // The finite API has no line framing. Bound its decoded request too.
        ensure!(
            serde_json::to_vec(self)?.len() <= MAX_LINE_BYTES,
            "live snapshot too large"
        );
        Ok(())
    }
}

/// Decode one frame without the terminating LF. Queue admission validates
/// the resulting snapshot for both streaming and finite callers.
pub fn parse_snapshot(line: &[u8]) -> Result<Snapshot> {
    ensure!(line.len() <= MAX_LINE_BYTES, "live snapshot too large");
    // Decode directly to reject duplicate fields. Derived struct parsers also
    // accept positional arrays, so require JSON objects explicitly.
    let snapshot: Snapshot = serde_json::from_slice(line)?;
    let raw: serde_json::Value = serde_json::from_slice(line)?;
    ensure!(
        raw["checks"]
            .as_array()
            .is_some_and(|v| v.iter().all(serde_json::Value::is_object)),
        "expected JSON objects for snapshot and checks"
    );
    Ok(snapshot)
}

#[derive(Serialize)]
#[serde(tag = "event", rename_all = "snake_case")]
pub enum Event {
    Accepted {
        generation: u64,
    },
    Started {
        generation: u64,
        key: String,
        inputs: Vec<String>,
        integrated: String,
    },
    Superseded {
        generation: u64,
        key: String,
        inputs: Vec<String>,
    },
    Finished {
        generation: u64,
        started_generation: u64,
        key: String,
        inputs: Vec<String>,
        integrated: String,
        diagnostic: Option<Diagnostic>,
        error: Option<String>,
        stale: bool,
    },
    Failed {
        generation: u64,
        started_generation: u64,
        key: String,
        inputs: Vec<String>,
        integrated: String,
        diagnostic: Option<Diagnostic>,
        error: Option<String>,
        stale: bool,
    },
    Cancelled {
        generation: u64,
        started_generation: u64,
        key: String,
        inputs: Vec<String>,
        integrated: String,
        diagnostic: Option<Diagnostic>,
        error: Option<String>,
        stale: bool,
    },
    Summary {
        generation: u64,
        success: bool,
    },
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn valid() -> String {
        json!({"generation":1,"checks":[{"key":"unit","inputs":["a".repeat(64)],"argv":["python3","-IB"]}]}).to_string()
    }

    #[test]
    fn virtual_source_live_limits() {
        let mut line = valid().into_bytes();
        line.resize(MAX_LINE_BYTES, b' ');
        let mut snapshot = parse_snapshot(&line).unwrap();
        snapshot.validate().unwrap();
        line.push(b' ');
        assert!(parse_snapshot(&line).is_err());
        assert!(parse_snapshot(b"").is_err());
        snapshot.checks[0].installation = Some("b".repeat(64));
        snapshot.checks[0].readonly_paths.push("lib/src".into());
        snapshot.validate().unwrap();
        for inputs in [
            vec![],
            vec!["d".repeat(63)],
            vec!["A".repeat(64)],
            (0..17).map(|i| format!("{i:064x}")).collect(),
        ] {
            snapshot.checks[0].inputs = inputs;
            assert!(snapshot.validate().is_err());
        }
        snapshot.checks[0].inputs = vec!["a".repeat(64)];
        snapshot.validate().unwrap();
        for argv in [
            vec![],
            vec![" ".into()],
            vec!["python".into(), "a\0b".into()],
            vec!["x".into(); 129],
            vec!["x".repeat(MAX_LINE_BYTES)],
        ] {
            snapshot.checks[0].argv = argv;
            assert!(snapshot.validate().is_err());
        }
    }

    #[test]
    fn virtual_source_live_rejects_ambiguous_snapshots() {
        let record = valid();
        for extra in [
            r#""capture":false"#,
            r#""key":"unit""#,
            r#""sdk_build":null"#,
            r#""sdk_build":"false""#,
            r#""sdk_build":true"#,
            r#""installation":null"#,
            r#""installation":"bad""#,
            r#""readonly_paths":["../x"]"#,
        ] {
            let malformed = record.replace(r#""key":"#, &format!(r#"{extra},"key":"#));
            assert!(parse_snapshot(malformed.as_bytes())
                .and_then(|s| s.validate())
                .is_err());
        }
        let duplicate = record.replace(r#""generation":"#, r#""generation":2,"generation":"#);
        assert!(parse_snapshot(duplicate.as_bytes()).is_err());
        let array =
            json!({"generation":1,"checks":[["unit",["a".repeat(64)],["python3"]]]}).to_string();
        assert!(parse_snapshot(array.as_bytes()).is_err());
        let mut snapshot = parse_snapshot(record.as_bytes()).unwrap();
        snapshot.checks.push(snapshot.checks[0].clone());
        assert!(snapshot.validate().is_err());
        snapshot.checks[1].key = "other".into();
        snapshot.validate().unwrap();
        snapshot.checks[1].inputs.push("a".repeat(64));
        assert!(snapshot.validate().is_err());
    }
}

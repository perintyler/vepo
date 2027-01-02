//! Reconcile private observations and isolate minimal failing subsets in input order.
mod consistency;
mod search;
pub use consistency::reconcile;
pub use search::{diagnosis, next};

use crate::RunOutcome;
use anyhow::Result;
use serde_json::{json, Value};
use std::collections::BTreeMap;
use vepo_core::{HashId, VepoConfig};

/// Recognize setup failures in the combined stdout and stderr of a test.
pub fn setup_or_compile_error(combined: &str) -> bool {
    combined.contains("error[E")
        || combined.contains("could not compile")
        || combined.contains("ModuleNotFoundError:")
        || combined.contains("ImportError:")
        || combined.contains("SyntaxError:")
        || combined.contains("ERROR collecting ")
        || combined.contains("Cannot find module ")
}

/// Classify a repeatable diagnostic without retaining output or writing logs.
/// A caller relying on log persistence must first verify that the log is complete.
pub fn classify(cfg: &VepoConfig, res: &RunOutcome, complete: bool) -> Value {
    let exec = &res.exec;
    let code = exec.exit_code;
    let (outcome, reason) = match code {
        _ if !complete => ("inconclusive", Some("incomplete log")),
        _ if res.inputs_changed != Some(false) => {
            ("inconclusive", Some("input integrity unknown or changed"))
        }
        // A successful probe may itself return a compiler diagnostic.
        0 => ("pass", None),
        _ if setup_or_compile_error(&format!("{}\n{}", exec.stdout, exec.stderr)) => {
            ("inconclusive", Some("setup or compile error"))
        }
        // The readonly launcher can exit 1 before the check even starts.
        1 if !cfg.readonly_paths.is_empty()
            && exec.stderr.lines().any(|line| {
                ["unshare:", "mount:", "vepo: --readonly", "sandbox-exec:"]
                    .iter()
                    .any(|prefix| line.starts_with(prefix))
            }) =>
        {
            ("inconclusive", Some("readonly setup failed"))
        }
        1 => ("fail", None),
        _ => ("inconclusive", Some("unexpected exit code")),
    };
    json!({
        "outcome": outcome, "reason": reason,
        "exit_code": code,
        "input_digest": res.input_digest, "auxiliary_digest": res.auxiliary_digest,
        "duration_ms": exec.duration_ms,
    })
}

/// Read validated experiment masks and their reconciled outcomes.
pub fn observe(rows: &[Value]) -> Vec<(u64, Option<bool>)> {
    rows.iter()
        .map(|row| {
            (
                row["mask"].as_u64().expect("validated mask"),
                match row["check"]["outcome"].as_str() {
                    Some("pass") => Some(true),
                    Some("fail") => Some(false),
                    _ => None,
                },
            )
        })
        .collect()
}

/// Run the queue search to completion or until its budget is exhausted.
pub fn diagnose(
    names: &[String],
    pins: &BTreeMap<String, HashId>,
    budget: usize,
    existing: impl Iterator<Item = (Vec<String>, Value)>,
    check: impl FnMut(&[String]) -> Result<Value>,
) -> Value {
    diagnose_until(names, pins, budget, existing, check, || false)
        .expect("uninterrupted queue search")
}

/// Search up to 16 distinct pinned revisions. The caller validates names, pins
/// and budget, and supplies observations from the same ordered check only.
/// Stop before the next private checkout or withhold the final report if cancelled.
pub fn diagnose_until(
    names: &[String],
    pins: &BTreeMap<String, HashId>,
    budget: usize,
    existing: impl Iterator<Item = (Vec<String>, Value)>,
    mut check: impl FnMut(&[String]) -> Result<Value>,
    stop: impl Fn() -> bool,
) -> Option<Value> {
    let n = names.len();
    let members = |mask: u64| -> Vec<String> {
        names
            .iter()
            .enumerate()
            .filter(|(i, _)| mask & (1 << i) != 0)
            .map(|(_, name)| name.clone())
            .collect()
    };
    let sources: Vec<_> = names
        .iter()
        .map(|name| json!({"name": name, "delta_id": pins[name].0}))
        .collect();
    let mut raw = Vec::new();
    for (ids, mut row) in existing {
        let mask = names.iter().enumerate().fold(0u64, |bits, (i, name)| {
            if ids.contains(&pins[name].0) {
                bits | (1 << i)
            } else {
                bits
            }
        });
        // The same set in a different order may compose differently.
        if !members(mask)
            .iter()
            .map(|name| &pins[name].0)
            .eq(ids.iter())
        {
            continue;
        }
        row["mask"] = mask.into();
        raw.push(row);
    }
    raw.sort_by_key(|row| row["mask"].as_u64());
    let reused = raw.len();
    loop {
        let mut rows = raw.clone();
        consistency::reconcile(&mut rows, &mut []);
        let observed = observe(&rows);
        let spent = raw.len() - reused;
        let next = search::next(n, &observed, usize::from(spent < budget));
        let Some(&mask) = next.first() else {
            let mut report = search::diagnosis(n, &observed);
            let masks = report["minimal_failures"].take();
            report["minimal_failures"] = json!(masks
                .as_array()
                .unwrap()
                .iter()
                .map(|m| members(m.as_u64().unwrap()))
                .collect::<Vec<_>>());
            report["minimal_masks"] = masks;
            report["sources"] = json!(sources);
            report["checks_reused"] = reused.into();
            report["additional_checks"] = spent.into();
            report["budget"] = budget.into();
            report["observations"] = rows.into();
            return (!stop()).then_some(report);
        };
        if stop() {
            return None;
        }
        let mut row = check(&members(mask)).unwrap_or_else(
            |_| json!({"check":{"outcome":"inconclusive","reason":"subset preparation or execution failed"}}),
        );
        row["mask"] = mask.into();
        raw.push(row);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn stop_discards_result_and_prevents_more_checkouts() {
        let names = vec![String::from("a"), String::from("b")];
        let pins = names
            .iter()
            .map(|n| (n.clone(), HashId(n.clone())))
            .collect();
        let calls = std::cell::Cell::new(0);
        let result = diagnose_until(
            &names,
            &pins,
            8,
            std::iter::empty(),
            |_| {
                calls.set(calls.get() + 1);
                Ok(
                    json!({"check":{"outcome":"pass","input_digest":"base","auxiliary_digest":"worker"}}),
                )
            },
            || calls.get() != 0,
        );
        assert!(result.is_none());
        assert_eq!(calls.get(), 1);
    }
}

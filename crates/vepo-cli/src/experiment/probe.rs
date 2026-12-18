use anyhow::{ensure, Context, Result};
use serde::{Deserialize, Deserializer, Serialize};
use serde_json::{json, Value};
use std::collections::BTreeSet;
use std::io::Read;
use std::path::Path;

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Case {
    pub input: String,
    #[serde(
        default,
        deserialize_with = "expectation",
        skip_serializing_if = "Option::is_none"
    )]
    pub expected: Option<String>,
}

// Only omission opts out of comparison. A typo such as null must not weaken a regression.
fn expectation<'de, D: Deserializer<'de>>(d: D) -> Result<Option<String>, D::Error> {
    String::deserialize(d).map(Some)
}

pub(super) fn load(path: &Path) -> Result<Vec<Case>> {
    const LIMIT: usize = 256 * 1024;
    let mut bytes = Vec::new();
    std::fs::File::open(path)?
        .take((LIMIT + 1) as u64)
        .read_to_end(&mut bytes)?;
    ensure!(bytes.len() <= LIMIT, "cases file exceeds 256 KiB");
    let cases: Vec<Case> = serde_json::from_slice(&bytes).context("invalid probe cases")?;
    ensure!(
        (1..=32).contains(&cases.len()),
        "expected 1 to 32 probe cases"
    );
    let mut seen = BTreeSet::new();
    for case in &cases {
        ensure!(
            case.input.len() <= 4096 && !case.input.contains('\0'),
            "probe input must fit in 4096 bytes without NUL"
        );
        ensure!(seen.insert(&case.input), "duplicate probe input");
        if let Some(expected) = &case.expected {
            ensure!(
                super::runner::exact_stdout(expected).is_some(),
                "expected stdout must fit in 4096 bytes without U+FFFD"
            );
        }
    }
    Ok(cases)
}

pub(super) fn classify(mask: u64, case: &Case, mut result: Value) -> Value {
    result["mask"] = json!(mask);
    result["input"] = json!(case.input);
    result["expected"] = json!(case.expected);
    if result["outcome"] != "pass" || !result["stdout"].is_string() {
        result["outcome"] = json!("inconclusive");
        if result["reason"].is_null() {
            result["reason"] = json!("probe failed or stdout unavailable");
        }
    } else if case.expected.is_some() && result["stdout"] != result["expected"] {
        result["outcome"] = json!("fail");
        result["reason"] = json!("stdout mismatch");
    }
    result
}

pub(super) fn disagreements(cases: &[Case], probes: &[Value], passing: &[u64]) -> Vec<Value> {
    let mut differences = Vec::new();
    for case in cases {
        let mut observations = Vec::new();
        let mut distinct = BTreeSet::new();
        for probe in probes {
            let (Some(mask), Some(stdout)) = (probe["mask"].as_u64(), probe["stdout"].as_str())
            else {
                continue;
            };
            if !mask.is_power_of_two()
                || !passing.contains(&mask)
                || probe["input"] != case.input
                || !matches!(probe["outcome"].as_str(), Some("pass" | "fail"))
            {
                continue;
            }
            distinct.insert(stdout);
            observations.push(json!({"mask":mask,"stdout":stdout,"regression":{"input":case.input,"expected":stdout}}));
        }
        if distinct.len() > 1 {
            differences.push(json!({"input":case.input,"observations":observations}));
        }
    }
    differences
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn invalid_cases_cannot_silently_disable_regressions() {
        let file = tempfile::NamedTempFile::new().unwrap();
        for bad in [
            json!([]),
            json!([{"input":"x","expected":null}]),
            json!([{"input":"x","expect":"a"}]),
            json!([{"input":"x"},{"input":"x"}]),
            json!([{"input":"a\0b"}]),
            json!([{"input":"x","expected":"é".repeat(2049)}]),
        ] {
            std::fs::write(file.path(), bad.to_string()).unwrap();
            assert!(load(file.path()).is_err());
        }
    }

    #[test]
    fn promote_only_complete_observations_from_passing_candidates() {
        let case = Case {
            input: String::new(),
            expected: Some("x".into()),
        };
        let observe = |mask, outcome, stdout| {
            classify(
                mask,
                &case,
                json!({"outcome":outcome,"stdout":stdout,"log_id":"proof"}),
            )
        };
        let mut rows = vec![
            observe(1, "pass", Some("x")),
            observe(2, "fail", Some("other")),
            observe(4, "pass", None),
            observe(8, "pass", Some("different")),
        ];
        let cases = std::slice::from_ref(&case);
        assert!(disagreements(cases, &rows, &[1, 2, 4]).is_empty());
        rows.push(observe(16, "pass", Some("x\n")));
        assert_eq!(rows[4]["outcome"], "fail");
        assert_eq!(rows[4]["log_id"], "proof");
        let differences = disagreements(cases, &rows, &[1, 2, 4, 16]);
        let observations = differences[0]["observations"].as_array().unwrap();
        assert_eq!(observations.len(), 2);
        assert_eq!(
            observations[1]["regression"],
            json!({"input":"","expected":"x\n"})
        );
    }
}

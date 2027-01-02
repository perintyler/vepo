//! Describe observed alternatives in one current integration snapshot.
//! Never schedule a check or copy checker messages into the shared report.
use serde_json::{json, Value};

// The session has already refreshed author pins and removed obsolete entries.
// Bind each terminal result to that snapshot before comparing it with a sibling.
fn usable(row: &Value, status: &str) -> bool {
    let build = &row["build_inputs"];
    row["status"] == status
        && row.get("execution").is_none()
        && row.get("steps").is_none()
        && row["runner_mutated_inputs"] == false
        && row["verified"] == (status == "passed")
        && matches!(
            (status, row["exit_code"].as_i64()),
            ("passed", Some(0)) | ("failed", Some(1..=125))
        )
        && row["target"] == row["base_oid"]
        && row["target"] == build["base_oid"]
        && row["profile"] == build["profile"]
        && row["ids"] == row["pinned_delta_ids"]
        && row["ids"] == build["pinned_delta_ids"]
        && row["input_digest"] == build["projected_digest"]
        && row["delta_id"] == build["delta_id"]
        && ["build_id", "target", "profile", "input_digest", "delta_id"]
            .iter()
            .all(|&key| row[key].as_str().is_some_and(|s| !s.is_empty()))
}

// Plan validation fixes the order of groups. Keep every other name *and*
// revision fixed. A shared pin under another alias is not a replacement.
fn difference(failed: &Value, passed: &Value) -> Option<usize> {
    if failed["target"] != passed["target"]
        || failed["profile"] != passed["profile"]
        || failed["input_digest"] == passed["input_digest"]
        || failed["delta_id"] == passed["delta_id"]
        || failed["build_id"] == passed["build_id"]
    {
        return None;
    }
    let n = failed["names"].as_array()?.len();
    if [&failed["ids"], &passed["names"], &passed["ids"]]
        .iter()
        .any(|a| a.as_array().map(Vec::len) != Some(n))
    {
        return None;
    }
    let mut changed = None;
    for i in 0..n {
        let name_changed = failed["names"][i] != passed["names"][i];
        let pin_changed = failed["ids"][i] != passed["ids"][i];
        if name_changed != pin_changed || (name_changed && changed.replace(i).is_some()) {
            return None;
        }
    }
    changed
}

pub(super) fn passing_substitutions(rows: &[Value], compute_plan: bool) -> Vec<Value> {
    // Compute digests include outputs and skipped downstream steps. Distinct
    // digests therefore cannot establish that the checked source differed.
    if compute_plan {
        return Vec::new();
    }
    let passing: Vec<_> = rows
        .iter()
        .enumerate()
        .filter(|(_, r)| usable(r, "passed"))
        .collect();
    let mut observed = Vec::new();
    for (failed_index, failed) in rows.iter().enumerate().filter(|(_, r)| usable(r, "failed")) {
        for &(passed_index, passed) in &passing {
            if let Some(i) = difference(failed, passed) {
                observed.push(json!({
                    "failed_index":failed_index, "passed_index":passed_index,
                    "failed_build_id":failed["build_id"],
                    "passed_build_id":passed["build_id"],
                    "from":{"name":failed["names"][i], "delta_id":failed["ids"][i]},
                    "to":{"name":passed["names"][i], "delta_id":passed["ids"][i]},
                }));
            }
        }
    }
    observed
}

#[cfg(test)]
mod tests {
    use super::*;

    fn row(status: &str, name: &str, pin: &str) -> Value {
        let ids = json!([pin, "fixed"]);
        json!({
            "names":[name,"shared"],"ids":ids,"pinned_delta_ids":ids,
            "target":"main","base_oid":"main","profile":"p",
            "status":status,"exit_code":if status == "passed" {0} else {1},
            "runner_mutated_inputs":false,"verified":status == "passed",
            "build_id":status,"input_digest":status,"delta_id":status,
            "build_inputs":{"base_oid":"main","profile":"p","delta_id":status,"pinned_delta_ids":ids,"projected_digest":status}
        })
    }

    #[test]
    fn substitutions_exclude_virtual_results_with_identical_inputs_and_different_artifacts() {
        let mut rows = [row("failed", "a", "a1"), row("passed", "b", "b1")];
        // The plan alone rules out comparisons, even without per-row markers.
        assert!(passing_substitutions(&rows, true).is_empty());
        for (row, artifact) in rows.iter_mut().zip(["one", "two"]) {
            row["execution"] = json!("virtual");
            row["steps"] = json!([{"compute_key":"same","artifact_digest":artifact}]);
        }
        assert!(passing_substitutions(&rows, true).is_empty());
        // A virtual result unexpectedly mixed into a native report is also unusable.
        rows[0] = row("failed", "a", "a1");
        assert!(passing_substitutions(&rows, false).is_empty());
    }

    #[test]
    fn substitutions_reject_unobserved_or_mutated_native_inputs_and_invalid_exits() {
        let rows = [row("failed", "a", "a1"), row("passed", "b", "b1")];
        for i in 0..2 {
            let mut pair = rows.clone();
            pair[i]
                .as_object_mut()
                .unwrap()
                .remove("runner_mutated_inputs");
            assert!(passing_substitutions(&pair, false).is_empty());
            for (field, value) in [
                ("runner_mutated_inputs", json!(true)),
                ("runner_mutated_inputs", Value::Null),
                ("verified", json!(i == 0)),
                ("exit_code", json!(i)),
                ("exit_code", json!(-1)),
                ("exit_code", json!(127)),
                ("exit_code", json!(137)),
                ("build_id", Value::Null),
            ] {
                let mut pair = rows.clone();
                pair[i][field] = value;
                assert!(
                    passing_substitutions(&pair, false).is_empty(),
                    "{i} {field}"
                );
            }
        }
    }

    #[test]
    fn substitutions_index_exact_rows_when_companion_names_alias() {
        let failed = row("failed", "a", "a1");
        let passed = row("passed", "b", "b1");
        let mut alias_failed = failed.clone();
        let mut alias_passed = passed.clone();
        alias_failed["names"][1] = json!("alias");
        alias_passed["names"][1] = json!("alias");
        let rows = [
            failed,
            alias_failed,
            json!({"status":"pending"}),
            passed,
            alias_passed,
        ];
        let pairs = passing_substitutions(&rows, false);
        assert_eq!(pairs.len(), 2);
        assert_eq!(pairs[0]["failed_index"], 0);
        assert_eq!(pairs[0]["passed_index"], 3);
        assert_eq!(pairs[1]["failed_index"], 1);
        assert_eq!(pairs[1]["passed_index"], 4);
        assert_eq!(pairs[0]["passed_build_id"], pairs[1]["passed_build_id"]);
    }

    #[test]
    fn substitutions_require_two_complete_comparable_observations() {
        let failed = row("failed", "a", "a1");
        let passed = row("passed", "b", "b1");
        assert_eq!(
            passing_substitutions(&[failed.clone(), passed.clone()], false),
            vec![json!({
                "failed_index":0, "passed_index":1,
                "failed_build_id":"failed", "passed_build_id":"passed",
                "from":{"name":"a","delta_id":"a1"}, "to":{"name":"b","delta_id":"b1"}
            })]
        );
        let reject = |other: Value| {
            assert!(passing_substitutions(&[failed.clone(), other], false).is_empty())
        };
        for status in [
            "pending",
            "stale",
            "unknown",
            "conflict",
            "integrated",
            "mutated",
            "cancelled",
        ] {
            let mut other = passed.clone();
            other["status"] = json!(status);
            reject(other);
        }
        reject(row("passed", "a", "a2"));
        reject(row("passed", "b", "a1"));
        for field in ["target", "profile", "input_digest"] {
            let mut other = passed.clone();
            let changed = if field == "input_digest" {
                "failed"
            } else {
                "different"
            };
            other[field] = json!(changed);
            other["base_oid"] = other["target"].clone();
            other["build_inputs"]["base_oid"] = other["target"].clone();
            other["build_inputs"]["profile"] = other["profile"].clone();
            other["build_inputs"]["projected_digest"] = other["input_digest"].clone();
            reject(other);
        }
        let mut other = passed;
        other["ids"][1] = json!("stale");
        reject(other.clone());
        other["pinned_delta_ids"] = other["ids"].clone();
        other["build_inputs"]["pinned_delta_ids"] = other["ids"].clone();
        reject(other.clone());
        other["names"][1] = json!("another");
        reject(other);
    }
}

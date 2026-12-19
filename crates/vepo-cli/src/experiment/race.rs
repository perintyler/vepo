use super::runner;
use anyhow::Result;
use serde_json::{json, Value};
use std::path::Path;
use std::sync::atomic::{AtomicUsize, Ordering};
use vepo_core::{Delta, VepoConfig, VepoStore};

pub(super) fn run(
    root: &Path,
    cfg: &VepoConfig,
    command: &[String],
    candidates: &[Delta],
    jobs: usize,
    observed: &[Value],
) -> Result<Value> {
    let next = AtomicUsize::new(0);
    let worker = || -> Result<Vec<(usize, Value)>> {
        let store = VepoStore::open(root)?;
        let mut results = Vec::new();
        loop {
            let i = next.fetch_add(1, Ordering::Relaxed);
            let Some(candidate) = candidates.get(i) else {
                break;
            };
            let check = if candidate.has_conflicts() {
                json!({"outcome":"inconclusive","reason":"composition conflict"})
            } else {
                runner::run(root, &store, cfg, candidate, command)
            };
            let replay = if check["outcome"] == "pass" && !candidate.has_conflicts() {
                runner::run(root, &store, cfg, candidate, command)
            } else {
                json!({"outcome":"skipped","reason":"candidate check did not pass"})
            };
            let verified = matches_digest_pair(&check, &replay)
                && check["outcome"] == "pass"
                && replay["outcome"] == "pass";
            results.push((
                i,
                json!({"id":candidate.id.0,"check":check,"replay":replay,"verified":verified}),
            ));
        }
        Ok(results)
    };
    let workers = jobs.max(1).min(candidates.len().max(1));
    let mut all = std::thread::scope(|scope| -> Result<Vec<_>> {
        let handles: Vec<_> = (0..workers).map(|_| scope.spawn(worker)).collect();
        let mut all = Vec::new();
        for handle in handles {
            all.extend(handle.join().expect("race worker panicked")?);
        }
        Ok(all)
    })?;
    all.sort_unstable_by_key(|(i, _)| *i);
    let mut rows: Vec<Value> = all.into_iter().map(|(_, row)| row).collect();
    invalidate_inconsistent(&mut rows);
    for row in &mut rows {
        if row["verified"] == true
            && observed.iter().any(|prior| {
                let check = &prior["check"];
                matches!(check["outcome"].as_str(), Some("pass" | "fail"))
                    && (row["check"]["auxiliary_digest"] != check["auxiliary_digest"]
                        || (check["outcome"] == "fail"
                            && matches_digest_pair(check, &row["check"])))
            })
        {
            row["verified"] = json!(false);
            row["reason"] = json!("incompatible or contradictory diagnostic evidence");
        }
    }
    let recommended_id = rows
        .iter()
        .find(|r| r["verified"] == true)
        .map(|r| r["id"].clone());
    Ok(json!({"rows":rows,"recommended_id":recommended_id}))
}

fn matches_digest_pair(check: &Value, replay: &Value) -> bool {
    let Some(source) = check["input_digest"].as_str() else {
        return false;
    };
    let Some(auxiliary) = check["auxiliary_digest"].as_str() else {
        return false;
    };
    !source.is_empty()
        && !auxiliary.is_empty()
        && replay["input_digest"].as_str() == Some(source)
        && replay["auxiliary_digest"].as_str() == Some(auxiliary)
}

fn invalidate_inconsistent(rows: &mut [Value]) {
    // Candidate checks with identical complete inputs must agree. Replay observations
    // are also compared when present; a disagreement invalidates the whole group.
    let mut groups: std::collections::BTreeMap<(String, String), Vec<usize>> =
        std::collections::BTreeMap::new();
    for (i, row) in rows.iter().enumerate() {
        let check = &row["check"];
        if let (Some(source), Some(auxiliary)) = (
            check["input_digest"].as_str(),
            check["auxiliary_digest"].as_str(),
        ) {
            if !source.is_empty() && !auxiliary.is_empty() {
                groups
                    .entry((source.to_owned(), auxiliary.to_owned()))
                    .or_default()
                    .push(i);
            }
        }
    }
    for indices in groups.into_values() {
        let outcomes: std::collections::BTreeSet<(String, Option<String>)> = indices
            .iter()
            .map(|&i| {
                (
                    rows[i]["check"]["outcome"]
                        .as_str()
                        .unwrap_or("")
                        .to_owned(),
                    rows[i]["replay"]["outcome"].as_str().map(str::to_owned),
                )
            })
            .collect();
        if outcomes.len() > 1 {
            for i in indices {
                rows[i]["verified"] = json!(false);
                rows[i]["check"]["reason"] = json!("inconsistent outcomes on identical inputs");
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn requires_matching_nonempty_digests() {
        let check = json!({"input_digest":"src","auxiliary_digest":"aux"});
        assert!(matches_digest_pair(
            &check,
            &json!({"input_digest":"src","auxiliary_digest":"aux"})
        ));
        assert!(!matches_digest_pair(
            &check,
            &json!({"input_digest":"other","auxiliary_digest":"aux"})
        ));
        assert!(!matches_digest_pair(
            &json!({"input_digest":"","auxiliary_digest":"aux"}),
            &check
        ));
        assert!(!matches_digest_pair(&json!({"input_digest":"src"}), &check));
    }

    #[test]
    fn identical_inputs_with_conflicting_results_are_withheld() {
        let mut rows = vec![
            json!({"check":{"input_digest":"s","auxiliary_digest":"a","outcome":"pass"},"replay":{"outcome":"pass"},"verified":true}),
            json!({"check":{"input_digest":"s","auxiliary_digest":"a","outcome":"fail"},"replay":{"outcome":"skipped"},"verified":false}),
        ];
        invalidate_inconsistent(&mut rows);
        assert!(rows.iter().all(|r| r["verified"] == false));
        assert!(rows
            .iter()
            .all(|r| r["check"]["reason"] == "inconsistent outcomes on identical inputs"));
    }
}

use super::runner;
use anyhow::Result;
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::path::Path;
use std::sync::atomic::{AtomicUsize, Ordering};
use vepo_core::{Delta, VepoConfig, VepoStore};

pub(super) fn run(
    root: &Path,
    cfg: &VepoConfig,
    command: &[String],
    candidates: &[Delta],
    jobs: usize,
    raw_observed: &[Value],
    observed: &mut [Value],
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
    reconcile(&mut rows, raw_observed, observed);
    let recommended_id = rows
        .iter()
        .find(|r| r["verified"] == true)
        .map(|r| r["id"].clone());
    Ok(json!({"rows":rows,"recommended_id":recommended_id}))
}

fn digest_pair(check: &Value) -> Option<(&str, &str)> {
    let source = check["input_digest"].as_str()?;
    let auxiliary = check["auxiliary_digest"].as_str()?;
    (!source.is_empty() && !auxiliary.is_empty()).then_some((source, auxiliary))
}

fn matches_digest_pair(check: &Value, replay: &Value) -> bool {
    digest_pair(check).is_some_and(|pair| digest_pair(replay) == Some(pair))
}

fn outcome(check: &Value) -> Option<bool> {
    match check["outcome"].as_str() {
        Some("pass") => Some(true),
        Some("fail") => Some(false),
        _ => None,
    }
}

fn reconcile(rows: &mut [Value], raw_observed: &[Value], observed: &mut [Value]) {
    // The screen and replay can use different auxiliary inputs. Attribute
    // each conclusive result to the pair it actually checked.
    let appearances = raw_observed
        .iter()
        .map(|row| &row["check"])
        .chain(rows.iter().flat_map(|row| [&row["check"], &row["replay"]]));
    let mut outcomes = BTreeMap::new();
    for check in appearances {
        if let (Some((source, aux)), Some(passed)) = (digest_pair(check), outcome(check)) {
            let by_context = outcomes
                .entry(source.to_owned())
                .or_insert_with(BTreeMap::new);
            let verdict = by_context.entry(aux.to_owned()).or_insert(Some(passed));
            if *verdict != Some(passed) {
                *verdict = None;
            }
        }
    }
    let contradicts = |check: &Value| {
        outcome(check).is_some()
            && digest_pair(check).is_some_and(|(source, aux)| {
                outcomes.get(source).and_then(|contexts| contexts.get(aux)) == Some(&None)
            })
    };
    let reason = "inconsistent observations on identical inputs";
    for row in observed {
        if contradicts(&row["check"]) {
            row["check"]["outcome"] = json!("inconclusive");
            row["check"]["reason"] = json!(reason);
        }
    }
    for row in rows {
        if contradicts(&row["check"]) || contradicts(&row["replay"]) {
            row["verified"] = json!(false);
            row["reason"] = json!(reason);
        } else if row["verified"] == true
            && raw_observed.iter().any(|prior| {
                let check = &prior["check"];
                outcome(check).is_some()
                    && row["check"]["auxiliary_digest"] != check["auxiliary_digest"]
            })
        {
            row["verified"] = json!(false);
            row["reason"] = json!("incompatible diagnostic evidence");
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
    fn replay_conflict_applies_to_its_own_inputs_and_the_diagnostic_rows() {
        let passes = json!({"input_digest":"s","auxiliary_digest":"a","outcome":"pass"});
        let mut rows = [
            json!({"check":passes,"replay":passes,"verified":true}),
            json!({
                "check":{"input_digest":"s","auxiliary_digest":"b","outcome":"pass"},
                "replay":{"input_digest":"s","auxiliary_digest":"a","outcome":"fail"},
                "verified":false
            }),
        ];
        let mut observed = [json!({"mask":0,"check":passes})];
        reconcile(&mut rows, &observed.clone(), &mut observed);
        assert!(rows.iter().all(|r| r["verified"] == false));
        assert!(rows
            .iter()
            .all(|r| r["reason"] == "inconsistent observations on identical inputs"));
        assert_eq!(observed[0]["check"]["outcome"], "inconclusive");
    }
}

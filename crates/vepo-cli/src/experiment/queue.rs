//! Reconcile the queue's private checks before spending a caller's extra
//! subset budget. Nothing in this report is an acceptance or publication gate.
use super::{consistency, observe, search};
use anyhow::Result;
use serde_json::{json, Value};
use std::collections::BTreeMap;
use vepo_core::HashId;

pub(crate) fn diagnose(
    names: &[String],
    pins: &BTreeMap<String, HashId>,
    budget: usize,
    existing: impl Iterator<Item = (Vec<String>, Value)>,
    mut check: impl FnMut(&[String]) -> Result<Value>,
) -> Value {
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
            return report;
        };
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
    fn setup_errors_are_bounded_and_do_not_identify_a_culprit() {
        let names = ["a".to_string(), "b".to_string()];
        let pins = names
            .iter()
            .map(|n| (n.clone(), HashId(n.clone())))
            .collect();
        let result = diagnose(&names, &pins, 8, std::iter::empty(), |_| {
            anyhow::bail!("setup output: {}", "sentinel".repeat(1000))
        });
        assert_eq!(result["base"], Value::Null);
        assert_eq!(result["complete"], false);
        assert_eq!(result["additional_checks"], 1);
        assert_eq!(result["minimal_failures"], json!([]));
        assert!(!result.to_string().contains("sentinel"));
    }

    #[test]
    fn conflicting_executions_on_identical_sources_invalidate_earlier_checks() {
        let names = ["a".to_string(), "b".to_string()];
        let pins = names
            .iter()
            .map(|n| (n.clone(), HashId(n.clone())))
            .collect();
        let row = |digest: &str, outcome: &str| {
            json!({"check": {
                "outcome":outcome, "input_digest":digest, "auxiliary_digest":"stable"
            }})
        };
        let prior = [
            (names.to_vec(), row("ab", "fail")),
            (vec![names[0].clone()], row("identical", "fail")),
            (vec![names[1].clone()], row("identical", "pass")),
        ];
        let result = diagnose(&names, &pins, 8, prior.into_iter(), |subset| {
            assert!(subset.is_empty());
            Ok(row("base", "pass"))
        });
        assert_eq!(result["base"], true);
        assert_eq!(result["complete"], false);
        assert_eq!(result["minimal_failures"], json!([]));
        assert_eq!(result["unresolved_count"], 2);
    }
}

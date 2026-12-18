use serde_json::Value;
use std::collections::BTreeMap;

fn demote(result: &mut Value, reason: &str) {
    result["outcome"] = "inconclusive".into();
    result["reason"] = reason.into();
}

// Distinct subsets can project identical bytes. If repeated observations
// disagree, no member of the group is reliable, including the first.
fn reconcile_group<'a>(results: impl Iterator<Item = &'a mut Value>, field: &str) {
    let mut groups = BTreeMap::new();
    let mut contexts = std::collections::BTreeSet::new();
    for r in results {
        if !matches!(r["outcome"].as_str(), Some("pass" | "fail")) {
            continue;
        }
        let Some(digest) = r["input_digest"].as_str() else {
            demote(r, "missing input digest");
            continue;
        };
        let Some(context) = r["auxiliary_digest"].as_str() else {
            demote(r, "missing auxiliary digest");
            continue;
        };
        contexts.insert(context.to_owned());
        let key = (digest.to_owned(), r["input"].as_str().map(str::to_owned));
        groups.entry(key).or_insert_with(Vec::new).push(r);
    }
    for group in groups.into_values() {
        if contexts.len() > 1 {
            for r in group {
                demote(r, "auxiliary inputs differ across trials");
            }
        } else if group.iter().any(|r| r[field] != group[0][field]) {
            for r in group {
                demote(r, "inconsistent observations on identical inputs");
            }
        }
    }
}

pub(super) fn reconcile(rows: &mut [Value], probes: &mut [Value]) {
    reconcile_group(rows.iter_mut().map(|row| &mut row["check"]), "outcome");
    reconcile_group(probes.iter_mut(), "stdout");
    for probe in probes {
        if let Some(row) = rows.iter().find(|r| r["mask"] == probe["mask"]) {
            let check = &row["check"];
            let digest = &check["input_digest"];
            if digest.is_string()
                && (digest != &probe["input_digest"]
                    || check["auxiliary_digest"] != probe["auxiliary_digest"])
                && probe["outcome"] != "inconclusive"
            {
                demote(probe, "probe and check used different inputs");
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn differing_auxiliary_inputs_invalidate_comparisons_even_when_sources_differ() {
        let mut rows = [
            json!({"mask":1,"check":{"input_digest":"a","auxiliary_digest":"worker1","outcome":"pass"}}),
            json!({"mask":2,"check":{"input_digest":"b","auxiliary_digest":"worker2","outcome":"fail"}}),
        ];
        let mut probes = [
            json!({"mask":1,"input_digest":"a","auxiliary_digest":"worker1","input":"x","outcome":"pass","stdout":"1"}),
            json!({"mask":2,"input_digest":"b","auxiliary_digest":"worker2","input":"x","outcome":"pass","stdout":"2"}),
        ];
        reconcile(&mut rows, &mut probes);
        for result in rows.iter().map(|r| &r["check"]).chain(&probes) {
            assert_eq!(result["outcome"], "inconclusive");
            assert_eq!(result["reason"], "auxiliary inputs differ across trials");
        }
    }

    #[test]
    fn contradicting_evidence_is_withheld_without_losing_logs() {
        let mut rows = [
            json!({"mask":1,"check":{"input_digest":"a","outcome":"pass","log_id":"log_1"}}),
            json!({"mask":2,"check":{"input_digest":"a","outcome":"fail"}}),
            json!({"mask":4,"check":{"input_digest":"b","outcome":"pass"}}),
        ];
        let mut probes = [
            json!({"mask":1,"input_digest":"a","input":"x","outcome":"pass","stdout":"1"}),
            json!({"mask":2,"input_digest":"a","input":"x","outcome":"pass","stdout":"2"}),
            json!({"mask":4,"input_digest":"c","input":"x","outcome":"pass","stdout":"3"}),
            json!({"mask":1,"input_digest":"a","input":"y","outcome":"fail","stdout":"4"}),
            json!({"mask":4,"input_digest":"b","input":"x","outcome":"pass","stdout":"5"}),
        ];
        for check in rows
            .iter_mut()
            .map(|row| &mut row["check"])
            .chain(&mut probes)
        {
            check["auxiliary_digest"] = json!("common");
        }
        reconcile(&mut rows, &mut probes);
        assert_eq!(rows[0]["check"]["log_id"], "log_1");
        assert_eq!(rows[0]["check"]["outcome"], "inconclusive");
        assert_eq!(rows[1]["check"]["outcome"], "inconclusive");
        assert_eq!(rows[2]["check"]["outcome"], "pass");
        assert!(probes[..3].iter().all(|p| p["outcome"] == "inconclusive"));
        assert_eq!(probes[3]["outcome"], "fail");
        assert_eq!(probes[4]["outcome"], "pass");
    }
}

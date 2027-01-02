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

pub fn reconcile(rows: &mut [Value], probes: &mut [Value]) {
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

use serde_json::{json, Value};

/// Each distinct mask has one observation. Edges refer to actual trials by
/// mask; a failure after removal says nothing about unrelated contexts.
pub(super) fn analyze(rows: &[(u64, Option<bool>)]) -> Value {
    let mut dependencies = Vec::new();
    let mut repairs = Vec::new();
    for &(failing, _) in rows.iter().filter(|row| row.1 == Some(false)) {
        for &(passing, _) in rows.iter().filter(|row| row.1 == Some(true)) {
            if passing & failing != failing {
                continue;
            }
            let added = passing ^ failing;
            if added.is_power_of_two() {
                dependencies
                    .push(json!({"passing": passing, "failing": failing, "removed": added}));
            }

            // Count observed failures in the interval instead of enumerating
            // the potentially exponential number of intermediate masks.
            let mut failures = 0u128;
            let mut smaller_pass = false;
            for &(mask, outcome) in rows {
                if mask == passing || mask & failing != failing || mask & passing != mask {
                    continue;
                }
                match outcome {
                    Some(true) => {
                        smaller_pass = true;
                        break;
                    }
                    Some(false) => failures += 1,
                    None => {}
                }
            }
            if !smaller_pass {
                // Includes the original failure and excludes the passing endpoint.
                let complete = failures + 1 == 1u128 << added.count_ones();
                repairs.push(json!({
                    "failing": failing, "passing": passing, "added": added,
                    "minimal": complete.then_some(true),
                }));
            }
        }
    }
    json!({"dependencies": dependencies, "repairs": repairs})
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn finds_alternative_repairs_and_only_observed_dependencies() {
        // Either bit 2 alone or bits 0 and 1 together repair the base.
        // Mask 7 also passes but adds unnecessary changes to both repairs.
        let report = analyze(&[
            (0, Some(false)),
            (1, Some(false)),
            (2, Some(false)),
            (7, Some(true)),
            (3, Some(true)),
            (4, Some(true)),
        ]);
        assert_eq!(
            report["dependencies"],
            json!([
                {"passing":4,"failing":0,"removed":4},
                {"passing":3,"failing":1,"removed":2},
                {"passing":3,"failing":2,"removed":1}
            ])
        );
        assert_eq!(
            report["repairs"],
            json!([
                {"failing":0,"passing":3,"added":3,"minimal":true},
                {"failing":0,"passing":4,"added":4,"minimal":true},
                {"failing":1,"passing":3,"added":2,"minimal":true},
                {"failing":2,"passing":3,"added":1,"minimal":true}
            ])
        );
    }

    #[test]
    fn missing_and_inconclusive_intermediates_leave_minimality_unknown() {
        let report = analyze(&[
            (8, Some(false)),
            (9, None),
            (11, Some(true)),
            (3, Some(false)),
        ]);
        assert_eq!(
            report,
            json!({
                "dependencies":[{"passing":11,"failing":3,"removed":8}],
                "repairs":[
                    {"failing":8,"passing":11,"added":3,"minimal":null},
                    {"failing":3,"passing":11,"added":8,"minimal":true}
                ]
            })
        );
    }

    #[test]
    fn sparse_search_does_not_enumerate_the_power_set() {
        let report = analyze(&[(0, Some(false)), (u64::MAX, Some(true))]);
        assert_eq!(report["repairs"][0]["added"], u64::MAX);
        assert!(report["repairs"][0]["minimal"].is_null());
    }
}

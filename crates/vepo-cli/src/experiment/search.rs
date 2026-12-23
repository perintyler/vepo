use serde_json::{json, Value};

/// Return a bounded batch of subsets worth checking next.
///
/// The empty set must pass before the full set and any further isolation work
/// are scheduled. Failures prune only their strict supersets: a failure says
/// nothing about removing changes from that failing combination.
pub(super) fn next(n: usize, observed: &[(u64, Option<bool>)], limit: usize) -> Vec<u64> {
    if !(1..=16).contains(&n) || limit == 0 {
        return Vec::new();
    }

    let full = (1u64 << n) - 1;
    let known: std::collections::HashMap<u64, Option<bool>> = observed.iter().copied().collect();
    match known.get(&0) {
        None => return vec![0],
        Some(Some(true)) => {}
        Some(Some(false)) | Some(None) => return Vec::new(),
    }

    let mut result = Vec::with_capacity(limit);
    if !known.contains_key(&full) {
        result.push(full);
    }
    if result.len() == limit {
        return result;
    }

    // Cardinality order makes each batch useful for finding small failures.
    // Enumerating at most 2^16 masks keeps both time and memory bounded.
    for cardinality in 0..=n {
        for mask in 0..=full {
            if mask.count_ones() as usize != cardinality || mask == full {
                continue;
            }
            push_candidate(mask, &known, observed, &mut result, limit);
            if result.len() == limit {
                return result;
            }
        }
    }
    result
}

fn push_candidate(
    mask: u64,
    known: &std::collections::HashMap<u64, Option<bool>>,
    observed: &[(u64, Option<bool>)],
    result: &mut Vec<u64>,
    limit: usize,
) {
    if known.contains_key(&mask) || is_pruned(mask, observed) || result.len() == limit {
        return;
    }
    result.push(mask);
}

fn is_pruned(mask: u64, observed: &[(u64, Option<bool>)]) -> bool {
    observed.iter().any(|&(failure, outcome)| {
        outcome == Some(false) && failure != mask && mask & failure == failure
    })
}

/// Summarize certified minimal failures and the remaining search space.
pub(super) fn diagnosis(n: usize, observed: &[(u64, Option<bool>)]) -> Value {
    if !(1..=16).contains(&n) {
        return json!({
            "minimal_failures": [], "complete": false, "unresolved_count": 0,
            "pruned_count": 0, "base": null
        });
    }

    let full = (1u64 << n) - 1;
    let known: std::collections::HashMap<u64, Option<bool>> = observed
        .iter()
        .copied()
        .filter(|(mask, _)| *mask <= full)
        .collect();
    let base = known.get(&0).copied().flatten();
    let mut minimal = Vec::new();
    if base == Some(true) {
        for (&failure, &outcome) in &known {
            if outcome != Some(false) {
                continue;
            }
            let mut subset = (failure - 1) & failure;
            let mut certified = true;
            loop {
                if known.get(&subset) != Some(&Some(true)) {
                    certified = false;
                    break;
                }
                if subset == 0 {
                    break;
                }
                subset = (subset - 1) & failure;
            }
            if certified {
                minimal.push(failure);
            }
        }
    }
    minimal.sort_unstable();

    let mut pruned_count = 0usize;
    let mut unresolved_count = 0usize;
    for mask in 0..=full {
        if known.get(&mask).is_some_and(Option::is_some) {
            continue;
        }
        if is_pruned(mask, observed) {
            pruned_count += 1;
        } else {
            unresolved_count += 1;
        }
    }
    let complete = base == Some(true) && unresolved_count == 0;
    json!({
        "minimal_failures": minimal,
        "complete": complete,
        "unresolved_count": unresolved_count,
        "pruned_count": pruned_count,
        "base": base
    })
}

#[cfg(test)]
mod tests {
    use super::{diagnosis, next};
    use serde_json::json;

    #[test]
    fn schedules_base_then_full_and_cardinality_batches() {
        assert_eq!(next(4, &[], 10), vec![0]);
        assert_eq!(next(4, &[(0, Some(true))], 3), vec![15, 1, 2]);
        assert_eq!(
            next(4, &[(0, Some(true)), (15, Some(true)), (1, Some(true))], 5),
            vec![2, 4, 8, 3, 5]
        );
    }

    #[test]
    fn failures_prune_only_strict_supersets_and_unknown_is_not_proof() {
        let observed = [(0, Some(true)), (1, Some(false)), (2, None)];
        assert_eq!(next(3, &observed, 8), vec![7, 4, 6]);
        let result = diagnosis(3, &observed);
        assert_eq!(result["minimal_failures"], json!([1]));
        assert_eq!(result["pruned_count"], 3);
        assert_eq!(result["unresolved_count"], 3);
        assert_eq!(result["complete"], false);
    }

    #[test]
    fn unknown_supersets_of_failures_do_not_prevent_complete_minimality() {
        let report = diagnosis(
            2,
            &[
                (0, Some(true)),
                (1, Some(false)),
                (2, Some(true)),
                (3, None),
            ],
        );
        assert_eq!(report["minimal_failures"], json!([1]));
        assert_eq!(report["complete"], true);
        assert_eq!(report["unresolved_count"], 0);
        assert_eq!(report["pruned_count"], 1);
    }

    #[test]
    fn certifies_failure_only_after_every_strict_subset_passes() {
        let result = diagnosis(
            3,
            &[
                (0, Some(true)),
                (1, Some(true)),
                (2, Some(true)),
                (3, Some(false)),
                (4, Some(true)),
                (5, Some(false)),
                (6, Some(false)),
                (7, Some(false)),
            ],
        );
        assert_eq!(result["minimal_failures"], json!([3, 5, 6]));
        assert_eq!(result["complete"], true);
        assert_eq!(result["unresolved_count"], 0);
        assert_eq!(result["pruned_count"], 0);
    }

    #[test]
    fn exhaustive_tables_match_direct_minimality_and_partition() {
        // All 3^4 outcome tables on a two-bit space, including unknowns.
        for mut encoded in 0..81usize {
            let mut rows = Vec::new();
            for mask in 0..4u64 {
                let outcome = match encoded % 3 {
                    0 => None,
                    1 => Some(true),
                    _ => Some(false),
                };
                encoded /= 3;
                rows.push((mask, outcome));
            }
            let report = diagnosis(2, &rows);
            let base_pass = rows[0].1 == Some(true);
            let expected: Vec<_> = rows
                .iter()
                .filter_map(|&(mask, outcome)| {
                    if !base_pass || outcome != Some(false) {
                        return None;
                    }
                    (0..4u64)
                        .all(|sub| {
                            sub == mask || sub & mask != sub || rows[sub as usize].1 == Some(true)
                        })
                        .then_some(mask)
                })
                .collect();
            assert_eq!(report["minimal_failures"], json!(expected));
            let covered = report["unresolved_count"].as_u64().unwrap()
                + report["pruned_count"].as_u64().unwrap()
                + rows.iter().filter(|(_, o)| o.is_some()).count() as u64;
            assert_eq!(covered, 4);
        }
    }

    #[test]
    fn bounded_for_maximum_supported_width_and_invalid_widths() {
        assert_eq!(next(16, &[(0, Some(true))], 7).len(), 7);
        assert_eq!(next(17, &[], 7), Vec::<u64>::new());
        assert_eq!(next(0, &[], 7), Vec::<u64>::new());
    }
}

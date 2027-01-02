use serde_json::{json, Value};

/// Return a bounded batch of subsets worth checking next.
///
/// The empty set must pass before the full set and any further isolation work
/// are scheduled. Failures prune only their strict supersets: a failure says
/// nothing about removing changes from that failing combination.
pub fn next(n: usize, observed: &[(u64, Option<bool>)], limit: usize) -> Vec<u64> {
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
pub fn diagnosis(n: usize, observed: &[(u64, Option<bool>)]) -> Value {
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

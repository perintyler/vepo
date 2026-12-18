/// Pair each addition to the empty set with the corresponding removal from
/// the full set. Visit smaller additions first, even under a tight budget.
pub(super) fn plan(n: usize, budget: usize) -> Vec<u64> {
    let full = (1u64 << n) - 1;
    let mut masks = vec![0, full];
    // Even positions form a breadth-first queue. Only append bits above the
    // highest set bit, so each combination has exactly one parent.
    let mut i = 0;
    while i < masks.len() && masks.len() < budget {
        let parent = masks[i];
        i += 2;
        for bit in (u64::BITS - parent.leading_zeros()) as usize..n {
            let next = parent | (1 << bit);
            let other = full ^ next;
            // Choose one representative per pair, breaking ties by mask.
            if (next.count_ones(), next) > (other.count_ones(), other) {
                break;
            }
            masks.extend([next, other]);
            if masks.len() >= budget {
                break;
            }
        }
    }
    masks.truncate(budget);
    masks
}

#[cfg(test)]
mod tests {
    use super::plan;
    use std::collections::BTreeSet;

    #[test]
    fn alternates_small_additions_with_matching_removals() {
        assert_eq!(plan(4, 11), [0, 15, 1, 14, 2, 13, 4, 11, 8, 7, 3]);
    }

    #[test]
    fn budgets_preserve_a_unique_prefix_and_exhaust_small_spaces() {
        for n in 1..=32 {
            let full = (1u64 << n) - 1;
            let masks = plan(n, 256);
            assert_eq!(masks.len() as u64, 256.min(full + 1));
            assert!(masks.iter().all(|&m| m <= full));
            assert_eq!(masks.iter().collect::<BTreeSet<_>>().len(), masks.len());
            for budget in 2..=256 {
                assert_eq!(plan(n, budget), masks[..budget.min(masks.len())]);
            }
        }
    }
}

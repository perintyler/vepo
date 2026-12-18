/// Prioritize the endpoints, candidates in isolation, then leave-one-out checks.
/// Fill the remaining budget breadth-first, even for a space of 2^32 subsets.
pub(super) fn plan(n: usize, budget: usize) -> Vec<u64> {
    let full = (1_u64 << n) - 1;
    let mut masks = vec![0, full];
    if n == 1 {
        return masks;
    }
    let singles = (0..n).map(|i| 1_u64 << i);
    masks.extend(singles.clone().take(budget - masks.len()));
    if n > 2 {
        masks.extend(singles.map(|bit| full ^ bit).take(budget - masks.len()));
    }

    // Extend each subset only above its highest bit, giving it a unique parent.
    let mut cursor = 2;
    while cursor < masks.len() && masks.len() < budget {
        let mask = masks[cursor];
        cursor += 1;
        if mask.count_ones() as usize + 1 >= n - 1 {
            continue;
        }
        let children = (mask.ilog2() as usize + 1..n).map(|i| mask | (1_u64 << i));
        masks.extend(children.take(budget - masks.len()));
    }
    masks
}

#[cfg(test)]
mod tests {
    use super::plan;
    use std::collections::BTreeSet;

    #[test]
    fn prioritizes_singletons_and_ablations_then_small_subsets() {
        assert_eq!(
            plan(5, 15),
            [0, 31, 1, 2, 4, 8, 16, 30, 29, 27, 23, 15, 3, 5, 9]
        );
    }

    #[test]
    fn spends_budget_once_per_subset_and_stops_at_exhaustion() {
        for n in 1..=32 {
            let space = 1_u64 << n;
            let masks = plan(n, 256);
            assert_eq!(masks.len(), space.min(256) as usize);
            assert_eq!(masks.iter().collect::<BTreeSet<_>>().len(), masks.len());
            assert!(masks.iter().all(|&mask| mask < space));
            for budget in 2..256 {
                assert_eq!(plan(n, budget), masks[..budget.min(masks.len())]);
            }
        }
    }
}

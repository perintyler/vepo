pub(super) use vepo_project::isolation::{diagnosis, next};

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

pub(crate) use vepo_project::isolation::diagnose;

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::{json, Value};
    use vepo_core::HashId;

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

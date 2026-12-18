use super::*;

#[test]
fn refuses_partial_probe_coverage_and_duplicate_revisions() {
    let repo = Repo::new();
    repo.vepo(&["fork", "alpha", "alias"]);
    fs::write(repo.0.path().join("repo/cases.json"), r#"[{"input":"x"}]"#).unwrap();
    for (other, budget, reason) in [("enable", "3", "--budget"), ("alias", "4", "duplicate")] {
        let out = repo.raw(&[
            "experiment",
            "alpha",
            other,
            "--budget",
            budget,
            "--probe",
            "./probe.sh",
            "--cases",
            "cases.json",
            "--",
            "true",
        ]);
        assert!(!out.status.success());
        assert!(
            String::from_utf8_lossy(&out.stderr).contains(reason),
            "{out:?}"
        );
    }
}

#[test]
fn preserves_literal_arguments_and_withholds_unreliable_evidence() {
    let repo = Repo::new();
    let probe = repo.0.path().join("probe.sh");
    fs::write(
        &probe,
        r#"#!/bin/sh
case "$1" in
    big) printf '%4097s' "$(cat mode)" ;;
    binary) printf '\377%s' "$(cat mode)" ;;
    *) printf '%s' "$1" ;;
esac
"#,
    )
    .unwrap();
    fs::set_permissions(&probe, fs::Permissions::from_mode(0o755)).unwrap();
    let literal = "--flag='$(printf expanded)' \"quoted\"\n ";
    let cases = json!([{"input":literal,"expected":literal},{"input":"big"},{"input":"binary"}]);
    fs::write(repo.0.path().join("repo/cases.json"), cases.to_string()).unwrap();
    let report: Value = serde_json::from_str(&repo.vepo(&[
        "experiment",
        "alpha",
        "enable",
        "--probe",
        probe.to_str().unwrap(),
        "--cases",
        "cases.json",
        "--",
        "sh",
        "-c",
        r#"if [ "$(cat mode)" = first ] && [ "$(cat limit)" = 1 ]; then exit 2; fi"#,
    ]))
    .unwrap();
    let full = &by_mask(&report["rows"], 3)["check"];
    assert_eq!(full["exit_code"], 2);
    assert_eq!(full["outcome"], "inconclusive");
    for field in ["dependencies", "repairs", "disagreements"] {
        assert_eq!(report[field], json!([]));
    }
    let probes = report["probes"].as_array().unwrap();
    assert_eq!(probes.len(), 6);
    for mask in [1, 2] {
        let probe = |input: &str| {
            probes
                .iter()
                .find(|row| row["mask"] == mask && row["input"] == input)
                .unwrap()
        };
        assert_eq!(probe(literal)["stdout"], literal);
        assert_eq!(probe(literal)["outcome"], "pass");
        for input in ["big", "binary"] {
            let row = probe(input);
            assert_eq!(row["exit_code"], 0, "{row}");
            assert!(row["stdout"].is_null());
            assert_eq!(row["outcome"], "inconclusive");
        }
    }
}

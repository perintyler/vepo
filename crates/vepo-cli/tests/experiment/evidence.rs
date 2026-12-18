use super::*;

#[test]
fn parallel_slot_numbers_cannot_make_an_empty_delta_a_repair() {
    let repo = Repo::new();
    fs::write(
        repo.0.path().join("repo/vepo.toml"),
        "[env]\nNUMBER = \"{{slot}}\"\n",
    )
    .unwrap();
    repo.git(&["commit", "-qam", "render the slot number"]);
    repo.vepo(&["new", "empty"]);
    let report: Value = serde_json::from_str(&repo.vepo(&[
        "experiment",
        "empty",
        "--jobs",
        "2",
        "--",
        "sh",
        "-c",
        "cat .env; sleep 0.2; grep -q NUMBER=1 .env",
    ]))
    .unwrap();

    // Either worker may claim slot 1. Both arms have the same source.
    let base = &by_mask(&report["rows"], 0)["check"];
    let empty = &by_mask(&report["rows"], 1)["check"];
    assert!(
        base["outcome"] == "inconclusive"
            || empty["outcome"] == "inconclusive"
            || (base["stdout"] == empty["stdout"] && base["outcome"] == empty["outcome"]),
        "{report}"
    );
    assert_eq!(report["dependencies"], json!([]));
    assert_eq!(report["repairs"], json!([]));
}

#[test]
fn successful_probe_can_report_a_syntax_error_as_data() {
    let repo = Repo::new();
    let probe = repo.0.path().join("diagnostic.sh");
    fs::write(
        &probe,
        r#"#!/bin/sh
if grep -q first mode; then printf 'SyntaxError: on'; else printf 'SyntaxError: off'; fi
"#,
    )
    .unwrap();
    fs::set_permissions(&probe, fs::Permissions::from_mode(0o755)).unwrap();
    fs::write(
        repo.0.path().join("repo/cases.json"),
        r#"[{"input":"x","expected":"SyntaxError: on"}]"#,
    )
    .unwrap();
    let report: Value = serde_json::from_str(&repo.vepo(&[
        "experiment",
        "alpha",
        "beta",
        "--probe",
        probe.to_str().unwrap(),
        "--cases",
        "cases.json",
        "--",
        "true",
    ]))
    .unwrap();
    assert_eq!(by_mask(&report["probes"], 1)["outcome"], "pass", "{report}");
    assert_eq!(by_mask(&report["probes"], 2)["outcome"], "fail", "{report}");
    let observations = &report["disagreements"][0]["observations"];
    assert_eq!(
        by_mask(observations, 2)["regression"],
        json!({"input":"x","expected":"SyntaxError: off"})
    );
}

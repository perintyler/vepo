//! Exercise pinned evidence and replay through the real diagnostic backend.
#![cfg(unix)]

use serde_json::{json, Value};
use std::{
    fs,
    os::unix::fs::PermissionsExt,
    process::{Command, Output},
};

struct Repo(tempfile::TempDir);

impl Repo {
    fn new() -> Self {
        let repo = Self(tempfile::tempdir().unwrap());
        let root = repo.0.path().join("repo");
        fs::create_dir(&root).unwrap();
        repo.git(&["init", "-qb", "main"]);
        fs::write(root.join("vepo.toml"), "backend = \"mac-skeleton\"\n").unwrap();
        fs::write(root.join("mode"), "off\n").unwrap();
        fs::write(root.join("limit"), "0\n").unwrap();
        let probe = root.join("probe.sh");
        fs::write(
            &probe,
            "#!/bin/sh\nprintf '%s: %s\\n' \"$(cat mode)\" \"$1\"\n",
        )
        .unwrap();
        fs::set_permissions(&probe, fs::Permissions::from_mode(0o755)).unwrap();
        repo.git(&["add", "."]);
        repo.git(&["commit", "-qm", "fixture"]);
        repo.vepo(&["init"]);
        for (name, file, before, after) in [
            ("alpha", "mode", "off", "first"),
            ("beta", "mode", "off", "second"),
            ("enable", "limit", "0", "1"),
        ] {
            repo.vepo(&["new", name]);
            repo.vepo(&["edit", name, file, "--replace", before, "--with", after]);
        }
        repo
    }

    fn command(&self, program: &str) -> Command {
        let home = self.0.path();
        let mut cmd = Command::new(program);
        cmd.current_dir(home.join("repo"))
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", home)
            .env("VEPO_DATA_DIR", home.join("data"))
            .env("VEPO_SKELETON_DIR", home.join("pool"))
            .env("VEPO_NO_SHIM", "1")
            .env("GIT_AUTHOR_NAME", "Fixture")
            .env("GIT_AUTHOR_EMAIL", "fixture@example.invalid")
            .env("GIT_COMMITTER_NAME", "Fixture")
            .env("GIT_COMMITTER_EMAIL", "fixture@example.invalid");
        cmd
    }

    fn git(&self, args: &[&str]) {
        let out = self.command("git").args(args).output().unwrap();
        assert!(out.status.success(), "{args:?}: {out:?}");
    }

    fn raw(&self, args: &[&str]) -> Output {
        self.command(env!("CARGO_BIN_EXE_vepo"))
            .args(args)
            .output()
            .unwrap()
    }

    fn vepo(&self, args: &[&str]) -> String {
        let out = self.raw(args);
        assert!(out.status.success(), "{args:?}: {out:?}");
        String::from_utf8(out.stdout).unwrap()
    }
}

fn by_mask(rows: &Value, mask: u64) -> &Value {
    rows.as_array()
        .unwrap()
        .iter()
        .find(|row| row["mask"] == mask)
        .unwrap_or_else(|| panic!("missing mask {mask}: {rows}"))
}

#[test]
fn alternatives_repair_the_same_failure_but_conflict_together() {
    let repo = Repo::new();
    let result: Value = serde_json::from_str(&repo.vepo(&[
        "experiment",
        "alpha",
        "beta",
        "enable",
        "--jobs",
        "2",
        "--",
        "sh",
        "-c",
        r#"test "$(cat mode)" != off && test "$(cat limit)" = 1"#,
    ]))
    .unwrap();
    let rows = &result["rows"];
    assert_eq!(rows.as_array().unwrap().len(), 8);
    for mask in [0, 1, 2, 4] {
        assert_eq!(by_mask(rows, mask)["check"]["outcome"], "fail", "{result}");
    }
    for mask in [3, 7] {
        assert_eq!(
            by_mask(rows, mask)["check"]["outcome"],
            "inconclusive",
            "{result}"
        );
    }
    for passing in [5, 6] {
        let check = &by_mask(rows, passing)["check"];
        assert_eq!(check["outcome"], "pass", "{result}");
        assert!(check["log_id"].as_str().unwrap().starts_with("log_"));
        assert!(result["repairs"]
            .as_array()
            .unwrap()
            .contains(&json!({"failing":0, "passing":passing, "added":passing, "minimal":true})));
        for removed in [4, passing ^ 4] {
            assert!(result["dependencies"].as_array().unwrap().contains(
                &json!({"passing":passing, "failing":passing ^ removed, "removed":removed})
            ));
        }
    }
    assert_eq!(result["dependencies"].as_array().unwrap().len(), 4);
}

#[test]
fn promote_exact_output_then_replay_all_candidates_after_refs_move() {
    let repo = Repo::new();
    let input = "-$(echo surprise) ' \"\nnext line";
    let cases = repo.0.path().join("repo/cases.json");
    let experiment = |a: &str, b: &str, case: Value| -> Value {
        fs::write(&cases, json!([case]).to_string()).unwrap();
        serde_json::from_str(&repo.vepo(&[
            "experiment",
            a,
            b,
            "--jobs",
            "2",
            "--probe",
            "./probe.sh",
            "--cases",
            "cases.json",
            "--",
            "sh",
            "-c",
            r#"test "$(cat mode)" != off"#,
        ]))
        .unwrap()
    };
    let report = experiment("alpha", "beta", json!({"input":input}));
    let difference = &report["disagreements"][0];
    assert_eq!(difference["input"], input, "{report}");
    let preferred = &by_mask(&difference["observations"], 1)["regression"];
    assert_eq!(
        preferred,
        &json!({"input":input, "expected":format!("first: {input}\n")})
    );
    for (name, old) in [("alpha", "first"), ("beta", "second")] {
        repo.vepo(&["edit", name, "mode", "--replace", old, "--with", "moved"]);
    }
    let id = |i: usize| report["inputs"][i]["id"].as_str().unwrap();
    let replay = experiment(id(0), id(1), preferred.clone());
    assert_eq!(replay["probes"].as_array().unwrap().len(), 2);
    assert_eq!(by_mask(&replay["probes"], 1)["outcome"], "pass", "{replay}");
    assert_eq!(by_mask(&replay["probes"], 2)["outcome"], "fail", "{replay}");
    assert_eq!(
        by_mask(&replay["probes"], 2)["stdout"],
        format!("second: {input}\n")
    );
}

#[path = "experiment/adversary.rs"]
mod adversary;

#[path = "experiment/stacked.rs"]
mod stacked;

#[path = "experiment/evidence.rs"]
mod evidence;

#[test]
fn review_rejects_wrong_test_and_replays_pinned_repairs() {
    let repo = Repo::new();
    let bundle = repo.0.path().join("review evidence");
    let output = repo.vepo(&[
        "review",
        "alpha",
        "--repair",
        "beta",
        "--replay-clean",
        "--expect-test",
        "required",
        "--out",
        bundle.to_str().unwrap(),
        "--json",
        "--",
        "sh",
        "-c",
        r#"
            case "$(cat mode)" in
                off) echo 'test baseline ... ok' ;;
                first) echo 'test wrong ... ok' ;;
                second) echo 'test required ... ok' ;;
            esac
        "#,
    ]);
    let report: Value = serde_json::from_str(&output).unwrap();
    assert_eq!(report["approval_eligible"], false);
    assert_eq!(report["rows"][0]["status"], "passed");
    assert_eq!(report["rows"][1]["exit_code"], 0);
    assert_eq!(report["rows"][1]["status"], "false_pass_detected");
    assert_eq!(report["repairs"][0]["verified_on_clean_replay"], true);
    for (name, old) in [("alpha", "first"), ("beta", "second")] {
        repo.vepo(&["edit", name, "mode", "--replace", old, "--with", "moved"]);
    }
    let replay = repo
        .command("sh")
        .arg(bundle.join("replay.sh"))
        .output()
        .unwrap();
    assert!(replay.status.success(), "{replay:?}");
    let replay: Value = serde_json::from_slice(&replay.stdout).unwrap();
    assert_eq!(replay["head_id"], report["head_id"]);
    assert_eq!(
        replay["repairs"][0]["repair_id"],
        report["repairs"][0]["repair_id"]
    );
    assert_eq!(replay["rows"][1]["status"], "false_pass_detected");
    assert_eq!(replay["repairs"][0]["verified_on_clean_replay"], true);
}

#[test]
fn review_missing_oracle_is_materialized_but_not_executed() {
    let repo = Repo::new();
    let output = repo.vepo(&["review", "alpha", "--json", "--", "./missing-oracle"]);
    let report: Value = serde_json::from_str(&output).unwrap();
    let coverage = &report["coverage"];
    assert_eq!(coverage["requested_cells"], 2);
    assert_eq!(coverage["materializations"], 2);
    assert_eq!(coverage["executed_cells"], 0);
    assert_eq!(coverage["skipped_cells"], 2);
    assert_eq!(coverage["inconclusive_cells"], 2);
    assert_eq!(report["approval_eligible"], false);
    for row in report["rows"].as_array().unwrap() {
        assert_eq!(row["status"], "missing_tool");
    }
}

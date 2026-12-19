//! Exercise search planning, resume, and race reporting through the CLI.
#![cfg(unix)]

use serde_json::Value;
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
        fs::write(root.join("left"), "base\n").unwrap();
        fs::write(root.join("right"), "base\n").unwrap();
        fs::write(root.join("repair"), "none\n").unwrap();
        let probe = root.join("probe.sh");
        fs::write(
            &probe,
            "#!/bin/sh\nif [ \"$(cat left)\" = A ] && [ \"$(cat right)\" = B ]; then exit 1; fi\nexit 0\n",
        )
        .unwrap();
        fs::set_permissions(&probe, fs::Permissions::from_mode(0o755)).unwrap();
        repo.git(&["add", "."]);
        repo.git(&["commit", "-qm", "fixture"]);
        repo.vepo(&["init"]);
        for (name, file, before, after) in [
            ("a", "left", "base", "A"),
            ("b", "right", "base", "B"),
            ("fix1", "repair", "none", "one"),
            ("fix2", "repair", "none", "two"),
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

    fn run(&self, args: &[&str]) -> Value {
        let out = self.raw(args);
        assert!(out.status.success(), "{args:?}: {out:?}");
        serde_json::from_slice(&out.stdout).unwrap()
    }

    fn args<'a>(&self, rest: &'a [&'a str]) -> Vec<&'a str> {
        self.args_with(rest, &["sh", "probe.sh"])
    }

    fn args_with<'a>(&self, rest: &'a [&'a str], command: &'a [&'a str]) -> Vec<&'a str> {
        self.args_mode(true, true, rest, command)
    }

    fn args_mode<'a>(
        &self,
        search: bool,
        repairs: bool,
        rest: &'a [&'a str],
        command: &'a [&'a str],
    ) -> Vec<&'a str> {
        let mut args = vec!["experiment", "a", "b"];
        if search {
            args.push("--search");
        }
        args.extend(["--budget", "4", "--jobs", "2", "--context", "fixture-v1"]);
        if repairs {
            args.extend(["--repair", "fix1", "--repair", "fix2"]);
        }
        args.extend_from_slice(rest);
        args.push("--");
        args.extend_from_slice(command);
        args
    }

    fn vepo(&self, args: &[&str]) -> String {
        let out = self.raw(args);
        assert!(out.status.success(), "{args:?}: {out:?}");
        String::from_utf8(out.stdout).unwrap()
    }
}

fn row(report: &Value, mask: u64) -> &Value {
    report["rows"]
        .as_array()
        .unwrap()
        .iter()
        .find(|row| row["mask"] == mask)
        .unwrap_or_else(|| panic!("missing mask {mask}: {report}"))
}

#[test]
fn search_diagnoses_interaction_and_resume_reuses_conclusive_rows_but_reruns_race() {
    let repo = Repo::new();
    let report = repo.run(&repo.args(&[]));
    assert_eq!(report["rows"].as_array().unwrap().len(), 4, "{report}");
    assert_eq!(
        report["diagnosis"]["minimal_failures"],
        serde_json::json!([3])
    );
    assert_eq!(report["diagnosis"]["complete"], true);
    let race_id = report["race"]["recommended_id"].clone();
    assert!(race_id.is_string());
    assert_eq!(race_id, report["race"]["rows"][0]["id"]);
    assert!(report["race"]["rows"]
        .as_array()
        .unwrap()
        .iter()
        .all(|r| r["verified"] == true));

    let report_path = repo.0.path().join("search.json");
    fs::write(&report_path, serde_json::to_vec(&report).unwrap()).unwrap();
    let path = report_path.to_str().unwrap();
    let resumed = repo.run(&repo.args(&["--resume", path]));
    assert_eq!(resumed["rows"].as_array().unwrap().len(), 4, "{resumed}");
    assert!(resumed["rows"]
        .as_array()
        .unwrap()
        .iter()
        .all(|r| r["reused"] == true));
    assert_eq!(resumed["race"]["recommended_id"], race_id);
    assert_ne!(
        resumed["race"]["rows"][0]["replay"]["log_id"],
        report["race"]["rows"][0]["replay"]["log_id"],
        "race must execute again on resume"
    );
    assert!(resumed["race"]["rows"]
        .as_array()
        .unwrap()
        .iter()
        .all(|r| r["verified"] == true));
}

#[test]
fn explicit_masks_and_partial_resume_fill_only_missing_work() {
    let repo = Repo::new();
    let first = repo.run(&repo.args_mode(false, false, &["--masks", "0,3"], &["sh", "probe.sh"]));
    assert_eq!(first["rows"].as_array().unwrap().len(), 2, "{first}");
    assert_eq!(row(&first, 0)["mask"], 0);
    assert_eq!(row(&first, 3)["mask"], 3);

    let report_path = repo.0.path().join("partial.json");
    fs::write(&report_path, serde_json::to_vec(&first).unwrap()).unwrap();
    let path = report_path.to_str().unwrap();
    let completed = repo.run(&repo.args(&["--resume", path]));
    assert_eq!(
        completed["rows"].as_array().unwrap().len(),
        4,
        "{completed}"
    );
    assert_eq!(row(&completed, 0)["reused"], true);
    assert_eq!(row(&completed, 3)["reused"], true);
    assert_eq!(row(&completed, 1)["reused"], false);
    assert_eq!(row(&completed, 2)["reused"], false);
    assert_eq!(completed["diagnosis"]["complete"], true);
}

#[test]
fn resume_rejects_context_drift_and_search_preserves_unknown_rows() {
    let repo = Repo::new();
    // An explicit bad command produces inconclusive cells, which must not be
    // treated as reusable conclusive work when a complete search is resumed.
    let args = repo.args_with(&[], &["sh", "-c", "exit 127"]);
    let partial = repo.run(&args);
    assert_eq!(partial["diagnosis"]["complete"], false, "{partial}");

    let report_path = repo.0.path().join("partial.json");
    fs::write(&report_path, serde_json::to_vec(&partial).unwrap()).unwrap();
    let resume = ["--resume", report_path.to_str().unwrap()];
    let mut drift = repo.args_with(&resume, &["sh", "-c", "exit 127"]);
    let retry = repo.run(&drift);
    assert_eq!(retry["planner"]["reused"], 0);
    assert!(retry["race"]["recommended_id"].is_null());
    let context = drift.iter().position(|arg| *arg == "fixture-v1").unwrap();
    drift[context] = "fixture-v2";
    let out = repo.raw(&drift);
    assert!(!out.status.success(), "context drift was accepted: {out:?}");
}

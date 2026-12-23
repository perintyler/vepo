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

#[test]
fn contradictory_inputs_stay_inconclusive_across_search_rounds() {
    let repo = Repo::new();
    for (name, message) in [("copy1", "first copy"), ("copy2", "second copy")] {
        repo.vepo(&["new", name]);
        repo.vepo(&[
            "edit",
            name,
            "left",
            "--replace",
            "base",
            "--with",
            "A",
            "-m",
            message,
        ]);
    }
    let marker = repo.0.path().join("observed");
    let report = repo.run(&[
        "experiment",
        "a",
        "copy1",
        "copy2",
        "b",
        "--search",
        "--jobs",
        "1",
        "--budget",
        "6",
        "--",
        "sh",
        "-c",
        r#"if [ "$(cat left)" != A ]; then exit 0; fi
           if [ "$(cat right)" = B ] || [ -e "$1" ]; then exit 1; fi
           touch "$1""#,
        "check",
        marker.to_str().unwrap(),
    ]);

    for mask in [1, 2, 4] {
        let check = &row(&report, mask)["check"];
        assert_eq!(
            check["input_digest"],
            row(&report, 1)["check"]["input_digest"]
        );
        assert_eq!(check["outcome"], "inconclusive", "{report}");
        assert_eq!(
            check["reason"],
            "inconsistent observations on identical inputs"
        );
    }
    assert_eq!(
        report["diagnosis"]["minimal_failures"],
        serde_json::json!([])
    );
}

#[test]
fn repair_contradicting_the_full_check_withholds_all_recommendations() {
    let repo = Repo::new();
    repo.vepo(&["new", "equivalent"]);
    for (file, change) in [("left", "A"), ("right", "B")] {
        repo.vepo(&[
            "edit",
            "equivalent",
            file,
            "--replace",
            "base",
            "--with",
            change,
        ]);
    }
    let marker = repo.0.path().join("observed");
    let report = repo.run(&[
        "experiment",
        "a",
        "b",
        "--search",
        "--jobs",
        "1",
        "--repair",
        "equivalent",
        "--repair",
        "fix1",
        "--",
        "sh",
        "-c",
        r#"if [ "$(cat left)" = A ] && [ "$(cat right)" = B ] && [ ! -e "$1" ]; then
               touch "$1" || exit 2
               exit 1
           fi"#,
        "check",
        marker.to_str().unwrap(),
    ]);

    let full = &row(&report, 3)["check"];
    let repairs = &report["race"]["rows"];
    assert_eq!(full["input_digest"], repairs[0]["check"]["input_digest"]);
    assert_eq!(full["outcome"], "inconclusive", "{report}");
    assert_eq!(repairs[0]["verified"], false);
    assert_eq!(repairs[1]["verified"], true);
    assert!(report["race"]["recommended_id"].is_null(), "{report}");
    assert_eq!(
        report["diagnosis"]["minimal_failures"],
        serde_json::json!([])
    );
}

#[test]
fn resume_checks_executable_candidates_after_an_unexecutable_path_entry() {
    let repo = Repo::new();
    let first = repo.0.path().join("first");
    let second = repo.0.path().join("second");
    fs::create_dir(&first).unwrap();
    fs::create_dir(&second).unwrap();
    let attempted = first.join("fixture-oracle");
    let executed = second.join("fixture-oracle");
    fs::write(&attempted, "#!/bin/sh\nexit 1\n").unwrap();
    fs::set_permissions(&attempted, fs::Permissions::from_mode(0o644)).unwrap();
    fs::write(&executed, "#!/bin/sh\nexit 0\n").unwrap();
    fs::set_permissions(&executed, fs::Permissions::from_mode(0o755)).unwrap();
    let paths = std::env::var_os("PATH").unwrap();
    let path = std::env::join_paths(
        [first, second]
            .into_iter()
            .chain(std::env::split_paths(&paths)),
    )
    .unwrap();
    let experiment = |args: &[&str]| {
        repo.command(env!("CARGO_BIN_EXE_vepo"))
            .env("PATH", &path)
            .args(["experiment", "a", "--masks", "0", "--context", "fixture"])
            .args(args)
            .args(["--", "fixture-oracle"])
            .output()
            .unwrap()
    };
    let output = experiment(&[]);
    assert!(output.status.success(), "{output:?}");
    let initial: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(row(&initial, 0)["check"]["outcome"], "pass", "{initial}");
    let prior = repo.0.path().join("prior.json");
    fs::write(&prior, output.stdout).unwrap();
    let resume = &["--resume", prior.to_str().unwrap()];
    assert!(experiment(resume).status.success());

    fs::write(&executed, "#!/bin/sh\nexit 1\n").unwrap();
    let output = experiment(resume);
    assert!(!output.status.success(), "{output:?}");
    assert!(String::from_utf8_lossy(&output.stderr).contains("stale resume identity"));

    fs::write(&executed, "#!/bin/sh\nexit 0\n").unwrap();
    fs::set_permissions(&attempted, fs::Permissions::from_mode(0o755)).unwrap();
    let output = experiment(resume);
    assert!(!output.status.success(), "{output:?}");
    assert!(String::from_utf8_lossy(&output.stderr).contains("stale resume identity"));
}

#[test]
fn resumable_experiments_require_slot_independent_env_templates() {
    let repo = Repo::new();
    let config = repo.0.path().join("repo/vepo.toml");
    let command = ["experiment", "a", "--masks", "0", "--context", "fixture"];
    for value in ["{{slot}}", "{{port_offset}}", "{{3000 + slot}}"] {
        fs::write(
            &config,
            format!("backend = \"mac-skeleton\"\n[env]\nMODE = \"{value}\"\n"),
        )
        .unwrap();
        let args = [command.as_slice(), &["--", "cat", ".env"]].concat();
        let out = repo.raw(&args);
        assert!(!out.status.success(), "{out:?}");
        assert!(String::from_utf8_lossy(&out.stderr).contains("slot-dependent [env] templates"));
    }
    let ordinary = repo.run(&["experiment", "a", "--masks", "0", "--", "cat", ".env"]);
    assert_eq!(row(&ordinary, 0)["check"]["outcome"], "pass");
    assert!(ordinary["resume_key"].is_null());

    fs::write(
        config,
        "backend = \"mac-skeleton\"\n[env]\nMODE = \"{{delta}}\"\n",
    )
    .unwrap();
    let args = [command.as_slice(), &["--", "cat", ".env"]].concat();
    let first = repo.run(&args);
    assert_eq!(row(&first, 0)["check"]["stdout"], "MODE=delta\n");
    let prior = repo.0.path().join("static-env.json");
    fs::write(&prior, serde_json::to_vec(&first).unwrap()).unwrap();
    let args = [
        command.as_slice(),
        &["--resume", prior.to_str().unwrap(), "--", "cat", ".env"],
    ]
    .concat();
    assert_eq!(row(&repo.run(&args), 0)["reused"], true);
}

/// A check with output, so the sealed logs have content. Mask 3 fails.
const PRINTING: &[&str] = &["sh", "-c", "cat left right; sh probe.sh"];

impl Repo {
    /// Run `experiment a b --masks 0,3` with extra variables, and with the
    /// context `fixture-v1` unless `rest` supplies another.
    fn seeded(&self, env: &[(&str, &str)], rest: &[&str]) -> Output {
        let context: &[&str] = match rest.contains(&"--context") {
            true => &[],
            false => &["--context", "fixture-v1"],
        };
        self.command(env!("CARGO_BIN_EXE_vepo"))
            .envs(env.iter().copied())
            .args(["experiment", "a", "b", "--masks", "0,3", "--jobs", "1"])
            .args(context)
            .args(rest)
            .arg("--")
            .args(PRINTING)
            .output()
            .unwrap()
    }

    fn save(&self, name: &str, report: &Value) -> String {
        let path = self.0.path().join(name);
        fs::write(&path, serde_json::to_vec(report).unwrap()).unwrap();
        path.to_str().unwrap().to_owned()
    }

    /// A resumable report with a passing base and a failing full set.
    fn prior(&self, env: &[(&str, &str)]) -> (Value, String) {
        let report = json(&self.seeded(env, &[]));
        assert_eq!(row(&report, 0)["check"]["outcome"], "pass", "{report}");
        assert_eq!(row(&report, 3)["check"]["outcome"], "fail", "{report}");
        assert!(report["resume_key"].as_str().unwrap().starts_with("v2:"));
        let path = self.save("prior.json", &report);
        (report, path)
    }

    fn log(&self, report: &Value, mask: u64, stream: &str) -> std::path::PathBuf {
        let id = row(report, mask)["check"]["log_id"].as_str().unwrap();
        self.0
            .path()
            .join("repo/.vepo/logs")
            .join(format!("{id}.{stream}"))
    }
}

fn json(out: &Output) -> Value {
    assert!(out.status.success(), "{out:?}");
    serde_json::from_slice(&out.stdout).unwrap()
}

/// The refusal text. A refused resume must print no report at all.
fn refusal(out: &Output) -> String {
    assert!(!out.status.success(), "resume was accepted: {out:?}");
    assert!(out.stdout.is_empty(), "{out:?}");
    String::from_utf8(out.stderr.clone()).unwrap()
}

fn all_reused(report: &Value) -> bool {
    report["planner"]["executed"] == 0
        && report["rows"]
            .as_array()
            .unwrap()
            .iter()
            .all(|row| row["reused"] == true)
}

#[test]
fn resume_refuses_a_row_edited_from_fail_to_pass() {
    let repo = Repo::new();
    let (mut report, path) = repo.prior(&[]);
    assert!(all_reused(&json(&repo.seeded(&[], &["--resume", &path]))));

    let check = &mut report["rows"][1]["check"];
    assert_eq!(check["outcome"], "fail");
    check["outcome"] = "pass".into();
    check["exit_code"] = 0.into();
    let path = repo.save("edited.json", &report);
    let error = refusal(&repo.seeded(&[], &["--resume", &path]));
    assert!(error.contains("corrupt prior row seal"), "{error}");
}

#[test]
fn resume_refuses_an_edited_log() {
    let repo = Repo::new();
    let (report, path) = repo.prior(&[]);
    let stdout = repo.log(&report, 0, "stdout");
    assert_eq!(fs::read(&stdout).unwrap(), b"base\nbase\n");

    // One stream alone no longer agrees with the combined log.
    fs::write(&stdout, "BASE\nbase\n").unwrap();
    let error = refusal(&repo.seeded(&[], &["--resume", &path]));
    assert!(error.contains("inconsistent local log"), "{error}");

    // A consistent rewrite of both files is caught by the row seal.
    fs::write(repo.log(&report, 0, "combined"), "BASE\nbase\n").unwrap();
    let error = refusal(&repo.seeded(&[], &["--resume", &path]));
    assert!(error.contains("corrupt prior row seal"), "{error}");

    fs::write(&stdout, "base\nbase\n").unwrap();
    fs::write(repo.log(&report, 0, "combined"), "base\nbase\n").unwrap();
    assert!(all_reused(&json(&repo.seeded(&[], &["--resume", &path]))));
}

#[test]
fn resume_refuses_a_missing_log() {
    let repo = Repo::new();
    let (report, path) = repo.prior(&[]);
    for stream in ["stdout", "stderr", "combined"] {
        let log = repo.log(&report, 3, stream);
        let bytes = fs::read(&log).unwrap();
        fs::remove_file(&log).unwrap();
        let error = refusal(&repo.seeded(&[], &["--resume", &path]));
        assert!(error.contains(&format!("missing {stream} log")), "{error}");
        fs::write(&log, bytes).unwrap();
    }
    assert!(all_reused(&json(&repo.seeded(&[], &["--resume", &path]))));
}

#[test]
fn resume_names_a_changed_context() {
    let repo = Repo::new();
    let (_, path) = repo.prior(&[]);
    let out = repo.seeded(&[], &["--resume", &path, "--context", "fixture-v2"]);
    let error = refusal(&out);
    assert!(
        error.contains("stale resume identity: differs in context\n"),
        "{error}"
    );
}

#[test]
fn resume_names_changed_environment_variables_without_values() {
    let repo = Repo::new();
    let before = [
        ("FIXTURE_TOKEN", "first-secret-value"),
        ("FIXTURE_GONE", "departing-secret-value"),
    ];
    let (report, path) = repo.prior(&before);
    assert!(all_reused(&json(
        &repo.seeded(&before, &["--resume", &path])
    )));
    let text = report.to_string();
    assert!(text.contains("FIXTURE_TOKEN"), "{text}");
    assert!(!text.contains("secret-value"), "{text}");

    let after = [
        ("FIXTURE_TOKEN", "second-secret-value"),
        ("FIXTURE_NEW", "arriving-secret-value"),
    ];
    let error = refusal(&repo.seeded(&after, &["--resume", &path]));
    assert!(
        error.contains(
            "stale resume identity: differs in environment \
             (changed: FIXTURE_TOKEN; added: FIXTURE_NEW; removed: FIXTURE_GONE)\n"
        ),
        "{error}"
    );
    assert!(!error.contains("secret-value"), "{error}");

    // A report stripped of its recorded digests still fails closed.
    let mut bare = report.clone();
    bare.as_object_mut().unwrap().remove("resume_identity");
    let path = repo.save("bare.json", &bare);
    assert!(all_reused(&json(
        &repo.seeded(&before, &["--resume", &path])
    )));
    let error = refusal(&repo.seeded(&after, &["--resume", &path]));
    assert!(error.contains("stale resume identity\n"), "{error}");
}

#[test]
fn resume_ignores_session_noise_but_not_whether_a_session_exists() {
    let repo = Repo::new();
    let before = [
        ("_", "/usr/bin/first"),
        ("SHLVL", "1"),
        ("OLDPWD", "/first"),
        ("TERM_SESSION_ID", "first-tab"),
        ("ITERM_SESSION_ID", "w0t0p0:first"),
        ("WINDOWID", "1"),
        ("TMUX_PANE", "%1"),
        ("STY", "1.ttys001.host"),
        ("SSH_TTY", "/dev/ttys001"),
        ("SSH_CLIENT", "192.0.2.1 50000 22"),
        ("SSH_CONNECTION", "192.0.2.1 50000 192.0.2.2 22"),
        ("XPC_SERVICE_NAME", "first"),
    ];
    let (_, path) = repo.prior(&before);
    // Another tab of the same kind of session: new values, and the three
    // shell-maintained variables may be absent altogether.
    let after: Vec<_> = before[3..]
        .iter()
        .map(|(name, _)| (*name, "other"))
        .collect();
    assert!(all_reused(&json(
        &repo.seeded(&after, &["--resume", &path])
    )));

    // Leaving SSH or tmux is a different kind of session and is named.
    let local: Vec<_> = after
        .iter()
        .copied()
        .filter(|(name, _)| !["SSH_CONNECTION", "TMUX_PANE"].contains(name))
        .collect();
    let error = refusal(&repo.seeded(&local, &["--resume", &path]));
    assert!(
        error.contains("differs in environment (removed: SSH_CONNECTION, TMUX_PANE)\n"),
        "{error}"
    );

    // Output width can change what a check prints, so it stays in the identity.
    let mut wide = after.clone();
    wide.push(("COLUMNS", "200"));
    let error = refusal(&repo.seeded(&wide, &["--resume", &path]));
    assert!(
        error.contains("differs in environment (added: COLUMNS)\n"),
        "{error}"
    );
}

/// The report of a run that finished its checks but lost the ability to resume.
fn degraded(out: &Output, reason: &str) -> Value {
    let report = json(out);
    let warning = String::from_utf8_lossy(&out.stderr);
    assert!(
        warning.contains("warning: this report cannot seed --resume"),
        "{warning}"
    );
    assert!(warning.contains(reason), "{warning}");
    assert_eq!(report["resumable"], false, "{report}");
    assert!(report["resume_error"].as_str().unwrap().contains(reason));
    assert!(report["resume_key"].is_null() && report["resume_identity"].is_null());
    let rows = report["rows"].as_array().unwrap();
    assert!(rows.iter().all(|row| row["seal"].is_null()), "{report}");
    assert!(
        rows.iter().all(|row| row["check"]["outcome"] == "pass"),
        "{report}"
    );
    report
}

#[test]
fn finished_run_reports_results_without_resume_when_a_log_vanishes() {
    let repo = Repo::new();
    let home = repo.0.path();
    // Checks cannot write to the repository, so the second check only waits
    // (for at most 20 s) while this test removes the first check's stdout log.
    let script = r#"cat left; [ "$(cat left)" = A ] || exit 0; touch "$1/ready"
        for _ in $(seq 400); do [ -e "$1/go" ] && exit 0; sleep 0.05; done; exit 3"#;
    let run = |rest: &[&str]| {
        repo.command(env!("CARGO_BIN_EXE_vepo"))
            .args(["experiment", "a", "--masks", "0,1", "--jobs", "1"])
            .args(["--context", "fixture"])
            .args(rest)
            .args(["--", "sh", "-c", script, "check", home.to_str().unwrap()])
            .stdout(std::process::Stdio::piped())
            .stderr(std::process::Stdio::piped())
            .spawn()
            .unwrap()
    };
    let mut child = run(&[]);
    while !home.join("ready").exists() {
        assert!(child.try_wait().unwrap().is_none(), "exited before mask 1");
        std::thread::sleep(std::time::Duration::from_millis(20));
    }
    let logs: Vec<_> = fs::read_dir(home.join("repo/.vepo/logs"))
        .unwrap()
        .map(|entry| entry.unwrap().path())
        .filter(|path| path.extension().is_some_and(|ext| ext == "stdout"))
        .collect();
    assert_eq!(logs.len(), 1, "{logs:?}");
    fs::remove_file(&logs[0]).unwrap();
    fs::write(home.join("go"), "").unwrap();
    let out = child.wait_with_output().unwrap();
    let run = |rest: &[&str]| run(rest).wait_with_output().unwrap();
    let report = degraded(&out, "cannot seal mask 0: missing stdout log");
    assert_eq!(report["rows"].as_array().unwrap().len(), 2, "{report}");

    let path = repo.save("degraded.json", &report);
    let error = refusal(&run(&["--resume", &path]));
    assert!(
        error.contains("prior report is marked non-resumable"),
        "{error}"
    );
    // Removing the marker does not help: there is no key and no seal.
    let mut stripped = report.clone();
    stripped.as_object_mut().unwrap().remove("resumable");
    let path = repo.save("stripped.json", &stripped);
    let error = refusal(&run(&["--resume", &path]));
    assert!(error.contains("prior report has no resume key"), "{error}");
}

#[test]
fn finished_run_reports_results_without_resume_when_the_identity_changes() {
    let repo = Repo::new();
    let tools = repo.0.path().join("tools");
    fs::create_dir(&tools).unwrap();
    let oracle = tools.join("fixture-oracle");
    // The check executable changes while the experiment runs.
    fs::write(&oracle, "#!/bin/sh\necho '# changed' >> \"$0\"\nexit 0\n").unwrap();
    fs::set_permissions(&oracle, fs::Permissions::from_mode(0o755)).unwrap();
    let paths = std::env::var_os("PATH").unwrap();
    let path = std::env::join_paths([tools].into_iter().chain(std::env::split_paths(&paths)));
    let path = path.unwrap();
    let run = |rest: &[&str]| {
        repo.command(env!("CARGO_BIN_EXE_vepo"))
            .env("PATH", &path)
            .args(["experiment", "a", "--masks", "0", "--context", "fixture"])
            .args(rest)
            .args(["--", "fixture-oracle"])
            .output()
            .unwrap()
    };
    let reason = "experiment identity changed during execution: differs in executables";
    let report = degraded(&run(&[]), reason);

    // Even with a key that matches the next run, the marker alone refuses it.
    fs::write(&oracle, "#!/bin/sh\nexit 0\n").unwrap();
    let good = json(&run(&[]));
    let mut marked = good.clone();
    marked["resumable"] = false.into();
    for (name, report) in [("degraded.json", &report), ("marked.json", &marked)] {
        let path = repo.save(name, report);
        let error = refusal(&run(&["--resume", &path]));
        assert!(
            error.contains("prior report is marked non-resumable"),
            "{error}"
        );
    }
    let path = repo.save("good.json", &good);
    assert!(all_reused(&json(&run(&["--resume", &path]))));
}

#[test]
fn inconclusive_rows_are_rerun_and_never_reused() {
    let repo = Repo::new();
    let marker = repo.0.path().join("attempted");
    // The first check of `a` ends with an unknown exit code; later ones pass.
    let script = r#"if [ "$(cat left)" = A ] && [ ! -e "$1" ]; then touch "$1"; exit 2; fi"#;
    let run = |rest: &[&str]| {
        let out = repo
            .command(env!("CARGO_BIN_EXE_vepo"))
            .args(["experiment", "a", "--masks", "0,1", "--jobs", "1"])
            .args(["--context", "fixture"])
            .args(rest)
            .args(["--", "sh", "-c", script, "check", marker.to_str().unwrap()])
            .output()
            .unwrap();
        json(&out)
    };
    let first = run(&[]);
    assert_eq!(row(&first, 0)["check"]["outcome"], "pass", "{first}");
    assert_eq!(
        row(&first, 1)["check"]["outcome"],
        "inconclusive",
        "{first}"
    );
    assert!(row(&first, 0)["seal"].is_string() && row(&first, 1)["seal"].is_null());

    // Borrowing a valid seal does not make the unknown row reusable either.
    let mut sealed = first.clone();
    sealed["rows"][1]["seal"] = row(&first, 0)["seal"].clone();
    for (name, prior) in [("first.json", &first), ("sealed.json", &sealed)] {
        let path = repo.save(name, prior);
        let next = run(&["--resume", &path]);
        assert_eq!(row(&next, 0)["reused"], true, "{next}");
        assert_eq!(row(&next, 1)["reused"], false, "{next}");
        assert_eq!(row(&next, 1)["check"]["outcome"], "pass", "{next}");
        assert_ne!(
            row(&next, 1)["check"]["log_id"],
            row(&first, 1)["check"]["log_id"]
        );
        assert_eq!(next["planner"]["reused"], 1);
        assert_eq!(next["planner"]["executed"], 1);
    }
}

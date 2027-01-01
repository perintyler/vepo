//! The command's exit status describes the observed working tree. It cannot
//! authorize a commit without independent evidence about that tree.
#![cfg(unix)]

use serde_json::Value;
use std::{fs, process::Command};

struct Fixture(tempfile::TempDir);

impl Fixture {
    fn new() -> Self {
        Self::with_config("")
    }

    fn with_config(config: &str) -> Self {
        let f = Self(tempfile::tempdir().unwrap());
        let root = f.0.path().join("repo");
        fs::create_dir(&root).unwrap();
        f.git(&["init", "-qb", "main"]);
        fs::write(root.join(".gitignore"), ".vepo/\n").unwrap();
        // Exercise the native path even on Linux hosts with overlayfs.
        fs::write(
            root.join("vepo.toml"),
            format!("backend = \"mac-skeleton\"\n{config}"),
        )
        .unwrap();
        fs::write(root.join("source"), "base\n").unwrap();
        fs::write(root.join("marker"), "alpha\n").unwrap();
        fs::write(root.join("tracked.log"), "tracked\n").unwrap();
        f.git(&["add", "."]);
        fs::write(root.join(".gitignore"), ".vepo/\n*.log\n").unwrap();
        f.git(&["add", ".gitignore"]);
        f.git(&["commit", "-qm", "fixture"]);
        f.ok(&["init"]);
        f.ok(&["new", "alpha"]);
        f.ok(&["new", "beta"]);
        f.ok(&[
            "edit",
            "beta",
            "marker",
            "--replace",
            "alpha",
            "--with",
            "beta",
        ]);
        f
    }

    fn run(&self, program: &str, args: &[&str]) -> (i32, String, String) {
        self.run_env(program, args, &[])
    }

    fn run_env(
        &self,
        program: &str,
        args: &[&str],
        extra: &[(&str, &str)],
    ) -> (i32, String, String) {
        let home = self.0.path();
        let out = Command::new(program)
            .current_dir(home.join("repo"))
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", home)
            .env("TMPDIR", home)
            .env("VEPO_DATA_DIR", home.join("data"))
            .env("VEPO_SKELETON_DIR", home.join("pool"))
            .env("VEPO_NO_SHIM", "1")
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("GIT_CONFIG_COUNT", "2")
            .env("GIT_CONFIG_KEY_0", "user.name")
            .env("GIT_CONFIG_VALUE_0", "Fixture")
            .env("GIT_CONFIG_KEY_1", "user.email")
            .env("GIT_CONFIG_VALUE_1", "fixture@example.invalid")
            .envs(extra.iter().copied())
            .args(args)
            .output()
            .unwrap();
        let result = (
            out.status.code().unwrap(),
            String::from_utf8(out.stdout).unwrap(),
            String::from_utf8(out.stderr).unwrap(),
        );
        eprintln!("{program} {args:?} => {result:?}");
        result
    }

    fn git(&self, args: &[&str]) -> String {
        let (code, stdout, _) = self.run("git", args);
        assert_eq!(code, 0);
        stdout
    }

    fn ok(&self, args: &[&str]) -> String {
        let (code, stdout, _) = self.run(env!("CARGO_BIN_EXE_vepo"), args);
        assert_eq!(code, 0);
        stdout
    }

    fn head_and_tree(&self) -> String {
        self.git(&["rev-parse", "HEAD", "HEAD^{tree}"])
    }

    fn refusal(&self, args: &[&str]) {
        let before = self.head_and_tree();
        let (rc, _, err) = self.run(env!("CARGO_BIN_EXE_vepo"), args);
        assert_eq!(self.head_and_tree(), before);
        assert_eq!(rc, 6);
        assert!(err.contains("VERIFIED_LAND_UNAVAILABLE"), "{err}");
    }
}

#[test]
fn queue_host_pins_reject_branch_switch_at_same_commit() {
    let f = Fixture::new();
    let queue = || -> Value {
        serde_json::from_str(&f.ok(&["queue", "--json", "beta", "--", "true"])).unwrap()
    };
    let before = f.head_and_tree();
    let report = queue();
    let head = report["pinned_head"].as_str().unwrap();
    let branch = report["pinned_branch"].as_str().unwrap();
    let id = report["accepted_delta_ids"][0].as_str().unwrap();
    assert_eq!(branch, "refs/heads/main");
    f.git(&["checkout", "-qb", "other"]);
    assert_eq!(f.head_and_tree(), before);
    let (rc, _, err) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "land",
            id,
            "--expected-delta-id",
            id,
            "--expected-head",
            head,
            "--expected-branch",
            branch,
            "--json",
        ],
    );
    assert_eq!(rc, 4, "{err}");
    assert!(err.contains("current branch"), "{err}");
    assert_eq!(f.head_and_tree(), before);
    assert_eq!(f.git(&["rev-parse", "main"]).trim(), head);
    f.git(&["checkout", "-q", "--detach"]);
    let detached = queue();
    assert_eq!(detached.get("pinned_branch"), Some(&Value::Null));
    assert_eq!(detached["pinned_head"], head);
}

#[test]
fn compose_reports_exact_inputs_and_land_rejects_a_shadowed_candidate() {
    let f = Fixture::new();
    f.ok(&[
        "edit",
        "alpha",
        "source",
        "--replace",
        "base",
        "--with",
        "new",
    ]);
    let pin = |name| {
        let row: Value = serde_json::from_str(&f.ok(&["read", name, "source", "--json"])).unwrap();
        row["delta_id"].as_str().unwrap().to_owned()
    };
    let alpha = pin("alpha");
    let beta = pin("beta");
    let candidate: Value =
        serde_json::from_str(&f.ok(&["compose", "beta", "alpha", "--json", "--fail-on-conflict"]))
            .unwrap();
    assert_eq!(
        candidate["pinned_delta_ids"],
        serde_json::json!([beta, alpha])
    );
    assert_eq!(candidate["clean"], true);
    let id = candidate["delta_id"].as_str().unwrap();
    assert_eq!(id.len(), 64);
    let before = f.head_and_tree();
    // A mutable name can shadow an exact ID, even after a caller checked the composition.
    let store = vepo_core::VepoStore::open(f.0.path().join("repo")).unwrap();
    let shadow = store.resolve("alpha").unwrap().id;
    store.create_ref(id, &shadow).unwrap();
    let (rc, _, err) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["land", id, "--expected-delta-id", id, "--delete"],
    );
    assert_eq!(rc, 4, "{err}");
    assert!(err.contains("STALE_DELTA"));
    assert_eq!(f.head_and_tree(), before);
    assert!(store.delete_ref_if_matches(id, &shadow).unwrap());
    f.ok(&["land", id, "--expected-delta-id", id, "--json"]);
    assert_eq!(f.git(&["show", "HEAD:source"]), "new\n");
    assert_eq!(f.git(&["show", "HEAD:marker"]), "beta\n");
}

const WRITE: &str = r#"
import os, sys
from pathlib import Path
p = Path("source")
s = p.stat()
assert p.read_bytes() == b"base\n"
p.write_bytes(b"edit\n")
mtime = s.st_mtime_ns + int(sys.argv[1])
os.utime(p, ns=(s.st_atime_ns, mtime))
assert p.stat().st_mtime_ns == mtime and p.read_bytes() == b"edit\n"
"#;

fn replay(offset: &str) {
    let f = Fixture::new();
    f.ok(&[
        "verify", "alpha", "--", "python3", "-I", "-B", "-c", WRITE, offset,
    ]);
    for task in ["alpha", "beta"] {
        assert_eq!(f.ok(&["read", task, "source"]), "base\n");
    }
    let probe = "cat source marker; test \"$(cat source)\" = edit || exit 41";
    let before = f.head_and_tree();
    let (rc, stdout, _) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["verify", "beta", "--json", "--", "sh", "-c", probe],
    );
    let record: Value = serde_json::from_str(&stdout).unwrap();
    let observed = f.ok(&[
        "logs",
        record["log_id"].as_str().unwrap(),
        "--stream",
        "stdout",
    ]);
    let (land, _, error) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["land", "beta", "--require-verified"],
    );
    let after = f.head_and_tree();
    let (direct, actual, _) = f.run("sh", &["-c", probe]);
    assert_eq!(direct, 41);
    assert_eq!(actual, "base\nalpha\n");
    assert_eq!(after, before);
    assert_eq!(rc, 41);
    assert_eq!(record["exit_code"], 41);
    assert_eq!(record["verdict"], "failed");
    assert_eq!(observed, "base\nbeta\n");
    assert_eq!(land, 6);
    assert!(error.contains("VERIFIED_LAND_UNAVAILABLE"));
}

#[test]
fn preserved_mtime_cannot_authorize_a_different_tree() {
    replay("0");
}

#[test]
fn changed_mtime_control() {
    replay("2000000000");
}

#[test]
fn mutating_check_is_diagnostic_only() {
    let f = Fixture::new();
    let out = f.ok(&[
        "verify",
        "beta",
        "--json",
        "--",
        "sh",
        "-c",
        "echo modified > source && cat source",
    ]);
    let record: Value = serde_json::from_str(&out).unwrap();
    assert_eq!(record["verdict"], "passed");
    assert_eq!(
        f.ok(&[
            "logs",
            record["log_id"].as_str().unwrap(),
            "--stream",
            "stdout"
        ]),
        "modified\n"
    );
    assert_eq!(f.ok(&["read", "beta", "source"]), "base\n");
    f.refusal(&["land", "beta", "--require-verified", "--delete"]);
    assert_eq!(record["publication_eligible"], false);
    assert_eq!(record["runner_mutated_inputs"], true);
    assert_eq!(f.ok(&["read", "beta", "marker"]), "beta\n");
}

#[test]
fn standard_verdict_keeps_child_exit_and_rejects_masked_test_failure() {
    let f = Fixture::new();
    let bin = env!("CARGO_BIN_EXE_vepo");
    let masked = "echo 'test example ... FAILED' >&2; exit 0";
    let args = ["sh", "-c", masked, "cargo", "test"];
    let (rc, out, _) = f.run(
        bin,
        &[&["verify", "beta", "--json", "--"][..], &args].concat(),
    );
    let report: Value = serde_json::from_str(&out).unwrap();
    assert_eq!(rc, 6);
    assert_eq!(report["exit_code"], 0);
    assert_eq!(report["verdict"], "failed");
    assert_eq!(report["tests_executed"], 1);
    assert_eq!(report["failed_test_ids"], serde_json::json!(["example"]));
    assert_eq!(report["publication_eligible"], false);
    let (plain_rc, _, _) = f.run(bin, &[&["verify", "beta", "--"][..], &args].concat());
    assert_eq!(plain_rc, rc);
    let matrix: Value = serde_json::from_str(
        &f.ok(&[&["compare", "alpha", "beta", "--json", "--"][..], &args].concat()),
    )
    .unwrap();
    let rows = matrix["matrix"].as_array().unwrap();
    assert_eq!(rows.len(), 2);
    assert!(rows
        .iter()
        .all(|row| row["outcome"] == "assertion_fail" && row["exit_code"] == 0));
}

#[test]
fn standard_verdict_quiet_cargo_preserves_counts_without_inventing_ids() {
    let f = Fixture::new();
    let bin = env!("CARGO_BIN_EXE_vepo");
    for (summary, expected_code, expected) in [
        ("ok. 1 passed; 0 failed", 0, "passed"),
        ("FAILED. 0 passed; 1 failed", 6, "failed"),
    ] {
        let script = format!("echo 'test result: {summary}; 0 ignored; 0 measured; 2 filtered out; finished in 0.00s'; exit 0");
        let (rc, out, _) = f.run(
            bin,
            &[
                "verify", "beta", "--json", "--", "sh", "-c", &script, "cargo", "test", "--quiet",
            ],
        );
        let report: Value = serde_json::from_str(&out).unwrap();
        assert_eq!(rc, expected_code);
        assert_eq!(report["exit_code"], 0);
        assert_eq!(report["verdict"], expected);
        assert_eq!(report["evidence_level"], "structured_counts");
        assert_eq!(report["tests_executed"], 1);
        assert_eq!(report["failed_test_ids"], serde_json::json!([]));
    }
}

#[test]
fn standard_verdict_zero_tests_and_nonzero_child_are_distinct() {
    let f = Fixture::new();
    let bin = env!("CARGO_BIN_EXE_vepo");
    let (rc, out, _) = f.run(
        bin,
        &[
            "verify",
            "beta",
            "--json",
            "--",
            "sh",
            "-c",
            "echo 'test skipped ... ignored'",
            "cargo",
            "test",
        ],
    );
    let report: Value = serde_json::from_str(&out).unwrap();
    assert_eq!(rc, 5);
    assert_eq!(report["exit_code"], 0);
    assert_eq!(report["verdict"], "inconclusive");
    assert_eq!(report["inconclusive_reason"], "zero_tests_executed");
    let (rc, out, _) = f.run(
        bin,
        &["verify", "beta", "--json", "--", "sh", "-c", "exit 27"],
    );
    let report: Value = serde_json::from_str(&out).unwrap();
    assert_eq!(rc, 27);
    assert_eq!(report["exit_code"], 27);
    assert_eq!(report["verdict"], "failed");
    assert_eq!(report["evidence_level"], "exit_code_only");
}

#[test]
fn clean_diagnostic_does_not_enable_automatic_publication() {
    let f = Fixture::with_config("[verify.default]\ncommand = [\"true\"]\n");
    let out = f.ok(&["verify", "beta", "--policy", "default", "--json"]);
    let verdict: Value = serde_json::from_str(&out).unwrap();
    assert_eq!(verdict["verdict"], "passed");
    f.refusal(&["land", "beta", "--require-verified"]);
    assert_eq!(verdict["publication_eligible"], false);
    assert_eq!(verdict["runner_mutated_inputs"], false);
    // Removed legacy flags fail as unrecognized CLI usage (exit 2) without publishing.
    let (rc_pol, _, _) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["land", "beta", "--policy", "default"],
    );
    assert_eq!(rc_pol, 2);
    let (rc_ver, _, _) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "land",
            "beta",
            "--verdict",
            verdict["verdict_id"].as_str().unwrap(),
        ],
    );
    assert_eq!(rc_ver, 2);
    f.refusal(&["land", "beta", "--verify-cmd", "true"]);
    f.ok(&["land", "beta"]);
    assert_eq!(f.git(&["show", "HEAD:marker"]), "beta\n");
}

#[test]
fn queue_does_not_supply_the_next_checks_source() {
    let f = Fixture::new();
    f.ok(&[
        "queue",
        "alpha",
        "--",
        "sh",
        "-c",
        "echo queued > source && grep -q queued source",
    ]);
    f.ok(&[
        "verify",
        "beta",
        "--",
        "sh",
        "-c",
        "test \"$(cat source)\" = base",
    ]);
}

#[test]
fn queue_cannot_publish_or_delete_on_a_passing_check() {
    let f = Fixture::new();
    let before = f.head_and_tree();
    let (rc1, _, _) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["queue", "beta", "--land", "--delete", "--", "true"],
    );
    assert_eq!(rc1, 2);
    let (rc2, _, _) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["queue", "beta", "--land", "--auto-rebase", "--json"],
    );
    assert_eq!(rc2, 2);
    assert_eq!(f.head_and_tree(), before);
    assert_eq!(f.ok(&["read", "beta", "marker"]), "beta\n");
}

#[test]
fn capture_preserves_same_time_edit() {
    let f = Fixture::new();
    f.ok(&[
        "run", "alpha", "--", "python3", "-I", "-B", "-c", WRITE, "0",
    ]);
    assert_eq!(f.ok(&["read", "alpha", "source"]), "edit\n");
    f.ok(&["verify", "alpha", "--", "grep", "-qx", "edit", "source"]);
    f.ok(&["verify", "beta", "--", "grep", "-qx", "base", "source"]);
}

#[test]
fn capture_preserves_tracked_ignored_deletion() {
    let f = Fixture::new();
    f.ok(&["run", "alpha", "--", "rm", "tracked.log"]);
    f.ok(&["verify", "alpha", "--", "sh", "-c", "test ! -e tracked.log"]);
    f.ok(&[
        "verify",
        "beta",
        "--",
        "sh",
        "-c",
        "grep -qx tracked tracked.log && grep -qx base source",
    ]);
}

#[test]
fn switching_branches_does_not_make_a_pass_reusable() {
    let f = Fixture::new();
    f.ok(&["verify", "beta", "--", "true"]);
    let head = f.git(&["rev-parse", "HEAD"]);
    f.git(&["checkout", "-qb", "other"]);
    f.refusal(&[
        "land",
        "beta",
        "--require-verified",
        "--expected-head",
        head.trim(),
        "--expected-branch",
        "main",
    ]);
    assert_eq!(f.git(&["rev-parse", "main"]), head);
}

#[test]
fn private_jobs_discard_writes_and_never_reuse_a_source_path() {
    let f = Fixture::new();
    let (code, first, _) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "verify",
            "alpha",
            "--",
            "sh",
            "-c",
            "pwd -P; mkdir -p target; echo bad > target/foreign; echo dirty > source; exit 42",
        ],
    );
    assert_eq!(code, 42);
    let path = std::path::Path::new(first.trim());
    assert!(path.is_absolute());
    assert!(!path.exists(), "failed check retained {path:?}");
    let second = f.ok(&[
        "verify",
        "beta",
        "--",
        "sh",
        "-c",
        "pwd -P; test ! -e target/foreign && grep -qx base source && grep -qx beta marker",
    ]);
    assert_ne!(first.trim(), second.trim());
    assert!(!std::path::Path::new(second.trim()).exists());
    assert_eq!(f.ok(&["read", "alpha", "source"]), "base\n");
}

#[test]
fn private_jobs_ignore_artifacts_but_build_runs_keep_the_handoff() {
    let f = Fixture::with_config("check_cmd = 'test ! -e dist/marker.js'\n");
    f.ok(&[
        "run",
        "beta",
        "--no-capture",
        "--keep-artifacts",
        "--",
        "sh",
        "-c",
        "mkdir -p dist && echo cache > dist/marker.js",
    ]);
    assert_eq!(
        f.ok(&["run", "beta", "--no-capture", "--", "cat", "dist/marker.js"]),
        "cache\n"
    );
    f.ok(&["verify", "beta", "--", "test", "!", "-e", "dist/marker.js"]);
    f.ok(&["queue", "beta", "--", "test", "!", "-e", "dist/marker.js"]);
    f.ok(&["check", "beta"]);
    let root = f.0.path().join("repo");
    fs::create_dir_all(root.join("dist")).unwrap();
    fs::write(root.join("dist/marker.js"), "tracked\n").unwrap();
    f.git(&["add", "-f", "dist/marker.js"]);
    f.git(&["commit", "-qm", "track build output"]);
    f.ok(&["rebase", "beta"]);
    fs::write(root.join("dist/marker.js"), "dirty host\n").unwrap();
    for args in [
        &["verify", "beta", "--", "cat", "dist/marker.js"][..],
        &["run", "beta", "--no-capture", "--", "cat", "dist/marker.js"],
    ] {
        assert_eq!(f.ok(args), "tracked\n");
    }
    assert_eq!(
        fs::read_to_string(root.join("dist/marker.js")).unwrap(),
        "dirty host\n"
    );
}

#[test]
fn private_jobs_reject_source_drift_after_setup() {
    let f = Fixture::with_config("setup_cmd = 'echo modified > source'\n");
    f.ok(&["run", "beta", "--", "sh", "-c", "echo '{}' > package.json"]);
    let (code, out, err) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["verify", "beta", "--", "echo", "ran-child"],
    );
    assert_ne!(code, 0);
    assert!(!out.contains("ran-child"));
    assert!(err.contains("SOURCE_MISMATCH"), "{err}");
}

#[test]
fn private_jobs_compare_candidates_in_separate_directories() {
    let f = Fixture::new();
    let out = f.ok(&[
        "compare",
        "alpha",
        "beta",
        "--json",
        "--",
        "sh",
        "-c",
        "pwd -P; cat marker; mkdir -p target; test ! -e target/stale && touch target/stale",
    ]);
    let comparison: Value = serde_json::from_str(&out).unwrap();
    let cells = comparison["matrix"].as_array().unwrap();
    assert_eq!(cells.len(), 2);
    let mut roots = std::collections::BTreeSet::new();
    for cell in cells {
        assert_eq!(cell["exit_code"], 0);
        let text = f.ok(&[
            "logs",
            cell["log_id"].as_str().unwrap(),
            "--stream",
            "stdout",
        ]);
        let (root, name) = text.split_once('\n').unwrap();
        assert_eq!(name.trim(), cell["impl_ref"].as_str().unwrap());
        assert!(!std::path::Path::new(root).exists());
        assert!(roots.insert(root.to_owned()));
    }
}

#[test]
fn private_jobs_hooks_cannot_silently_change_the_inputs() {
    let f = Fixture::new();
    let (code, out, err) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "run",
            "--no-capture",
            "beta",
            "--on-mount",
            "echo hook > source",
            "--",
            "echo",
            "ran-child",
        ],
    );
    assert_ne!(code, 0);
    assert!(!out.contains("ran-child"));
    assert!(err.contains("SOURCE_MISMATCH"), "{err}");
    assert_eq!(
        fs::read_to_string(f.0.path().join("repo/source")).unwrap(),
        "base\n"
    );
}

#[test]
fn private_jobs_reject_unsupported_verification_backend() {
    let f = Fixture::new();
    let (code, out, err) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "verify",
            "beta",
            "--backend",
            "linux-overlay",
            "--",
            "echo",
            "ran-child",
        ],
    );
    assert_ne!(code, 0);
    assert!(!out.contains("ran-child"));
    assert!(err.contains("PRIVATE_EXECUTION_UNAVAILABLE"), "{err}");
}

#[path = "verification_boundary/rebase_links.rs"]
mod rebase_links;

#[path = "verification_boundary/warm_pool.rs"]
mod warm_pool;

#[path = "verification_boundary/capture_save.rs"]
mod capture_save;

#[cfg(any(target_os = "macos", target_os = "linux"))]
#[path = "verification_boundary/strict.rs"]
mod strict_publication;

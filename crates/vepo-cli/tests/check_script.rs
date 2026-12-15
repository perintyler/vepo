//! Crate selection of `scripts/check.sh` (dry-run mode: prints the commands, runs no cargo step).
use std::path::PathBuf;
use std::process::Command;

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../..")
        .canonicalize()
        .unwrap()
}

/// Run the script in dry-run mode for the given changed paths; returns (exit code, stdout).
fn dry_run(changed: &[&str]) -> (i32, String) {
    let out = Command::new("bash")
        .arg(repo_root().join("scripts/check.sh"))
        .env("CHECK_DRY_RUN", "1")
        .env("CHECK_CHANGED_FILES", changed.join("\n"))
        .env_remove("CHECK_ALL")
        .output()
        .expect("run scripts/check.sh");
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).to_string(),
    )
}

fn would_run(out: &str) -> Vec<&str> {
    out.lines()
        .filter_map(|l| l.strip_prefix("would run: "))
        .collect()
}

const FMT: &str = "cargo fmt --all -- --check";
const ALL: &str = "vepo-cli vepo-core vepo-direct vepo-git vepo-lift vepo-mcp vepo-project";

#[test]
fn only_vepo_mcp_changed_tests_mcp_and_cli() {
    let (code, out) = dry_run(&["crates/vepo-mcp/src/lib.rs"]);
    assert_eq!(code, 0, "{out}");
    assert_eq!(
        would_run(&out),
        vec![
            FMT,
            "cargo clippy -p vepo-mcp --all-targets -- -D warnings",
            "cargo test -p vepo-cli -p vepo-mcp",
        ],
        "{out}"
    );
    assert!(out.contains("check passed in "), "{out}");
}

#[test]
fn vepo_core_changed_tests_every_dependent() {
    let (code, out) = dry_run(&["crates/vepo-core/src/config.rs"]);
    assert_eq!(code, 0, "{out}");
    let steps = would_run(&out);
    assert_eq!(steps.len(), 3, "{out}");
    assert_eq!(
        steps[1],
        "cargo clippy -p vepo-core --all-targets -- -D warnings"
    );
    let pkgs: Vec<String> = ALL.split(' ').map(|c| format!("-p {c}")).collect();
    assert_eq!(steps[2], format!("cargo test {}", pkgs.join(" ")));
}

#[test]
fn docs_and_markdown_only_runs_fmt_only() {
    let (code, out) = dry_run(&["README.md", "docs/BENCHMARKS.md", "scripts/bench.py"]);
    assert_eq!(code, 0, "{out}");
    assert_eq!(would_run(&out), vec![FMT], "{out}");
    assert!(out.contains("formatting check only"), "{out}");
}

#[test]
fn cargo_lock_change_checks_all_crates() {
    for file in [
        "Cargo.lock",
        "Cargo.toml",
        ".github/workflows/ci.yml",
        "vepo.toml",
    ] {
        let (code, out) = dry_run(&[file]);
        assert_eq!(code, 0, "{out}");
        let steps = would_run(&out);
        assert_eq!(steps.len(), 3, "{file}: {out}");
        let pkgs: Vec<String> = ALL.split(' ').map(|c| format!("-p {c}")).collect();
        assert_eq!(
            steps[1],
            format!(
                "cargo clippy {} --all-targets -- -D warnings",
                pkgs.join(" ")
            ),
            "{file}"
        );
        assert_eq!(steps[2], format!("cargo test {}", pkgs.join(" ")), "{file}");
    }
}

#[test]
fn extra_args_go_to_the_test_step_and_check_all_overrides_changes() {
    let out = Command::new("bash")
        .arg(repo_root().join("scripts/check.sh"))
        .arg("my_filter")
        .env("CHECK_DRY_RUN", "1")
        .env("CHECK_ALL", "1")
        .env_remove("CHECK_CHANGED_FILES")
        .output()
        .unwrap();
    let out = String::from_utf8_lossy(&out.stdout).to_string();
    let steps = would_run(&out);
    assert_eq!(steps.len(), 3, "{out}");
    assert!(steps[2].ends_with(" -- my_filter"), "{out}");
    assert!(steps[2].contains("-p vepo-core"), "{out}");
}

#[test]
fn script_run_by_cli_tests_selects_vepo_cli() {
    let (code, out) = dry_run(&["scripts/vepo-wt"]);
    assert_eq!(code, 0, "{out}");
    assert!(out.contains("scripts/vepo-wt -> vepo-cli"), "{out}");
}

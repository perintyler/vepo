//! Crate selection of `scripts/check.sh` (dry-run mode: prints the commands, runs no cargo step).
use std::fs;
use std::path::{Path, PathBuf};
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

fn fixture_command(root: &Path, program: &str) -> Command {
    let mut command = Command::new(program);
    command.current_dir(root);
    for (key, _) in std::env::vars_os() {
        if key.to_string_lossy().starts_with("GIT_") {
            command.env_remove(key);
        }
    }
    command
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .env("GIT_CONFIG_GLOBAL", "/dev/null");
    command
}

fn run_fixture_command(command: &mut Command) -> String {
    let out = command.output().unwrap();
    let stdout = String::from_utf8_lossy(&out.stdout);
    assert!(
        out.status.success(),
        "{command:?} exited with {}\n{stdout}\n{}",
        out.status,
        String::from_utf8_lossy(&out.stderr),
    );
    stdout.into_owned()
}

#[cfg(unix)]
#[test]
fn git_changed_paths_keep_control_characters_inside_filenames() {
    let temp = tempfile::tempdir().unwrap();
    let root = temp.path();

    fs::create_dir(root.join("scripts")).unwrap();
    for script in ["check.sh", "check-select.py"] {
        fs::copy(
            repo_root().join("scripts").join(script),
            root.join("scripts").join(script),
        )
        .unwrap();
    }

    fs::write(
        root.join("Cargo.toml"),
        "[workspace]\nmembers = [\"crates/*\"]\nresolver = \"2\"\n",
    )
    .unwrap();
    for (name, dependencies) in [
        ("check-lib", ""),
        ("check-other", ""),
        (
            "check-app",
            "\n[dependencies]\ncheck-lib = { path = \"../check-lib\" }\n",
        ),
    ] {
        let dir = root.join("crates").join(name);
        fs::create_dir_all(dir.join("src")).unwrap();
        fs::write(
            dir.join("Cargo.toml"),
            format!("[package]\nname = \"{name}\"\nversion = \"0.1.0\"\n{dependencies}"),
        )
        .unwrap();
        fs::write(dir.join("src/lib.rs"), "").unwrap();
    }

    fs::write(root.join(".gitignore"), "/Cargo.lock\n").unwrap();
    let tracked = root.join(
        "crates/check-lib/src/tracked\nCLIPPY=check-app\nTEST=check-app\nWHY=INJECTED\nsource.rs",
    );
    fs::write(&tracked, "// before\n").unwrap();
    run_fixture_command(fixture_command(root, "git").args(["init", "--quiet", "--template="]));
    run_fixture_command(fixture_command(root, "git").args(["add", "."]));
    run_fixture_command(fixture_command(root, "git").args([
        "-c",
        "user.name=Check Test",
        "-c",
        "user.email=check-test@example.invalid",
        "commit",
        "--quiet",
        "-m",
        "fixture",
    ]));

    fs::write(tracked, "// after\n").unwrap();
    #[cfg(target_os = "linux")]
    let untracked = {
        use std::os::unix::ffi::OsStrExt;
        std::ffi::OsStr::from_bytes(b"crates/check-other/src/new\xff\rfile\t.rs")
    };
    #[cfg(not(target_os = "linux"))]
    let untracked = "crates/check-other/src/new\rfile\t.rs";
    fs::write(root.join(untracked), "").unwrap();
    fs::create_dir(root.join("docs")).unwrap();
    fs::write(root.join("docs/note\nCargo.toml"), "").unwrap();

    let out = run_fixture_command(
        fixture_command(root, "bash")
            .args(["-O", "xpg_echo", "scripts/check.sh"])
            .env("CHECK_BASE", "HEAD")
            .env("CHECK_DRY_RUN", "1")
            .env("CARGO_NET_OFFLINE", "true")
            .env_remove("CHECK_ALL")
            .env_remove("CHECK_CHANGED_FILES"),
    );

    assert!(out.contains(", 3 changed path(s)"), "{out}");
    assert_eq!(
        would_run(&out),
        vec![
            FMT,
            "cargo clippy -p check-lib -p check-other --all-targets -- -D warnings",
            "cargo test -p check-app -p check-lib -p check-other",
        ],
        "{out}",
    );
    for (path, package) in [
        ("crates/check-lib/src/tracked", "check-lib"),
        ("crates/check-other/src/new", "check-other"),
    ] {
        assert!(
            out.lines().any(|line| {
                line.starts_with("check: ")
                    && line.contains(path)
                    && line.ends_with(&format!(" -> {package}"))
            }),
            "{out}",
        );
    }
    assert!(!out.contains("\ncheck: INJECTED"), "{out}");
    assert!(
        !out.chars().any(|ch| ch.is_control() && ch != '\n'),
        "{out}"
    );
}

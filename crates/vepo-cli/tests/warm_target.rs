//! Cargo builds stay warm within an owner. One-shot jobs have separate cache policy.
#![cfg(unix)]

use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output, Stdio};
use tempfile::TempDir;

fn vepo_bin() -> PathBuf {
    PathBuf::from(env!("CARGO_BIN_EXE_vepo"))
}

fn run(cwd: &Path, bin: impl AsRef<Path>, args: &[&str], home: &Path) -> Output {
    Command::new(bin.as_ref())
        .args(args)
        .current_dir(cwd)
        .env("HOME", home)
        .env_remove("CARGO_TARGET_DIR")
        .env_remove("CARGO_BUILD_TARGET_DIR")
        .env_remove("CARGO_BUILD_BUILD_DIR")
        .stdin(Stdio::null())
        .output()
        .unwrap_or_else(|e| panic!("failed to run {:?}: {e}", args))
}

fn run_ok(cwd: &Path, bin: impl AsRef<Path>, args: &[&str], home: &Path) -> String {
    let out = run(cwd, bin, args, home);
    assert!(
        out.status.success(),
        "{args:?} failed\nstdout:\n{}\nstderr:\n{}",
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8_lossy(&out.stdout).to_string()
}

/// Removes a Slot when dropped, so a failing assertion never leaves a lease daemon behind.
struct SlotGuard {
    repo: PathBuf,
    home: PathBuf,
    name: &'static str,
}

impl Drop for SlotGuard {
    fn drop(&mut self) {
        let _ = run(
            &self.repo,
            vepo_bin(),
            &["slot", "remove", self.name, "--no-capture"],
            &self.home,
        );
    }
}

fn export_value(env_out: &str, key: &str) -> String {
    let prefix = format!("export {key}=\"");
    env_out
        .lines()
        .find_map(|l| l.strip_prefix(&prefix)?.strip_suffix('"'))
        .unwrap_or_else(|| panic!("missing {key} in:\n{env_out}"))
        .to_string()
}

/// A one-crate Rust repo whose `target/` is already built (the "warm primary checkout").
struct Fixture {
    _tmp: TempDir,
    repo: PathBuf,
    home: PathBuf,
}

fn fixture() -> Fixture {
    fixture_with_source("pub fn f() -> u32 { 1 }\n")
}

fn fixture_with_source(source: &str) -> Fixture {
    let tmp = TempDir::new().unwrap();
    // Deliberately not canonicalized: on macOS `/var/...` is a symlink to `/private/var/...`.
    let repo = tmp.path().join("repo");
    let home = tmp.path().join("home");
    fs::create_dir_all(repo.join("src")).unwrap();
    fs::create_dir_all(&home).unwrap();
    fs::write(
        repo.join("Cargo.toml"),
        "[package]\nname = \"warmdemo\"\nversion = \"0.1.0\"\nedition = \"2021\"\n",
    )
    .unwrap();
    fs::write(repo.join("src/lib.rs"), source).unwrap();
    fs::write(repo.join(".gitignore"), "target/\n").unwrap();
    let git = |args: &[&str]| {
        let out = Command::new("git")
            .args(args)
            .current_dir(&repo)
            .output()
            .unwrap();
        assert!(out.status.success(), "git {args:?}");
    };
    git(&["init", "-q", "-b", "main"]);
    git(&["config", "user.email", "t@vepo.dev"]);
    git(&["config", "user.name", "t"]);
    git(&["add", "."]);
    git(&["commit", "-q", "-m", "init"]);
    let b = Command::new("cargo")
        .args(["build", "--offline", "-q"])
        .current_dir(&repo)
        .env_remove("CARGO_TARGET_DIR")
        .env_remove("CARGO_BUILD_TARGET_DIR")
        .env_remove("CARGO_BUILD_BUILD_DIR")
        .output()
        .unwrap();
    assert!(b.status.success(), "{}", String::from_utf8_lossy(&b.stderr));
    // `build/` exists in both Cargo target layouts (`.fingerprint/` and `deps/` only in the old one).
    assert!(repo.join("target/debug/build").is_dir());
    run_ok(&repo, vepo_bin(), &["init"], &home);
    Fixture {
        _tmp: tmp,
        repo,
        home,
    }
}

fn expected_repo_cache(f: &Fixture) -> PathBuf {
    f.home
        .join(".cache/vepo/cargo-target")
        .join(vepo_project::cargo_target::repo_hash8(&f.repo))
}

#[test]
fn vepo_run_exports_seeded_per_slot_cargo_target_dir() {
    let f = fixture();
    let print = [
        "run",
        "--no-capture",
        "HEAD",
        "--",
        "sh",
        "-c",
        "printf %s \"$CARGO_TARGET_DIR\"",
    ];
    let ctd = PathBuf::from(run_ok(&f.repo, vepo_bin(), &print, &f.home));
    assert_eq!(ctd.parent().unwrap(), expected_repo_cache(&f));
    assert!(ctd
        .file_name()
        .unwrap()
        .to_string_lossy()
        .starts_with("slot-"));
    // Instant with reflink; where the filesystem cannot reflink the copy lands in the background.
    wait_for("seed from the warm primary target/", || {
        ctd.join("debug/build").is_dir()
    });
    // A second run reuses the directory and never re-seeds over existing content.
    fs::write(ctd.join("keep"), "x").unwrap();
    let again = PathBuf::from(run_ok(&f.repo, vepo_bin(), &print, &f.home));
    assert_eq!(again, ctd);
    assert!(ctd.join("keep").is_file());
}

#[test]
fn slot_env_json_and_target_symlink_agree() {
    let f = fixture();
    let v = vepo_bin();
    let _guard = SlotGuard {
        repo: f.repo.clone(),
        home: f.home.clone(),
        name: "w1",
    };
    let json = run_ok(&f.repo, &v, &["slot", "create", "w1", "--json"], &f.home);
    let create: serde_json::Value = serde_json::from_str(&json).unwrap();
    let ctd = PathBuf::from(create["env"]["CARGO_TARGET_DIR"].as_str().unwrap());
    let slot_dir = PathBuf::from(create["path"].as_str().unwrap());
    let env_out = run_ok(&f.repo, &v, &["slot", "env", "w1"], &f.home);
    assert_eq!(
        PathBuf::from(export_value(&env_out, "CARGO_TARGET_DIR")),
        ctd
    );
    assert_eq!(ctd, slot_dir.join(".git/vepo-cache/cargo"));
    assert!(!ctd.join("debug/build").exists());

    // An agent shell started in the Slot with no env at all resolves `target/` to the same dir.
    assert_eq!(fs::read_link(slot_dir.join("target")).unwrap(), ctd);
    // ... and it neither shows up in `git status` nor is captured into the Delta.
    let status = Command::new("git")
        .args(["status", "--porcelain"])
        .current_dir(&slot_dir)
        .output()
        .unwrap();
    let status = String::from_utf8_lossy(&status.stdout);
    assert!(
        !status.contains("target"),
        "git status shows target: {status}"
    );

    let b = run(&slot_dir, "cargo", &["build", "--offline", "-q"], &f.home);
    assert!(b.status.success(), "{}", String::from_utf8_lossy(&b.stderr));
    run_ok(&f.repo, &v, &["slot", "remove", "w1"], &f.home);
    assert!(!ctd.exists());
    drop(_guard);
    let diff = run_ok(&f.repo, &v, &["diff", "w1", "--ops-only"], &f.home);
    assert!(
        !diff.contains("target"),
        "target captured into delta: {diff}"
    );
}

#[test]
fn two_slots_build_concurrently_in_separate_dirs() {
    let f = fixture();
    let v = vepo_bin();
    let _guards: Vec<SlotGuard> = ["c1", "c2"]
        .into_iter()
        .map(|name| SlotGuard {
            repo: f.repo.clone(),
            home: f.home.clone(),
            name,
        })
        .collect();
    let mut dirs = Vec::new();
    for name in ["c1", "c2"] {
        let p = PathBuf::from(run_ok(&f.repo, &v, &["slot", "create", name], &f.home).trim());
        dirs.push(p);
    }
    let kids: Vec<_> = dirs
        .iter()
        .map(|d| {
            Command::new("cargo")
                .args(["build", "--offline", "-q"])
                .current_dir(d)
                .env("HOME", &f.home)
                .env_remove("CARGO_TARGET_DIR")
                .env_remove("CARGO_BUILD_TARGET_DIR")
                .env_remove("CARGO_BUILD_BUILD_DIR")
                .spawn()
                .unwrap()
        })
        .collect();
    for mut k in kids {
        assert!(k.wait().unwrap().success());
    }
    let t0 = fs::read_link(dirs[0].join("target")).unwrap();
    let t1 = fs::read_link(dirs[1].join("target")).unwrap();
    assert_ne!(t0, t1, "Slots must not share one target dir");
    for t in [&t0, &t1] {
        assert!(t.join("debug/libwarmdemo.rlib").is_file());
    }
}

fn run_env(cwd: &Path, args: &[&str], home: &Path, envs: &[(&str, &str)]) -> String {
    let out = Command::new(vepo_bin())
        .args(args)
        .current_dir(cwd)
        .env("HOME", home)
        .env_remove("CARGO_TARGET_DIR")
        .env_remove("CARGO_BUILD_TARGET_DIR")
        .env_remove("CARGO_BUILD_BUILD_DIR")
        .envs(envs.iter().copied())
        .stdin(Stdio::null())
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "{args:?} failed\n{}",
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8_lossy(&out.stdout).to_string()
}

fn wait_for(what: &str, mut cond: impl FnMut() -> bool) {
    let deadline = std::time::Instant::now() + std::time::Duration::from_secs(60);
    while !cond() {
        assert!(std::time::Instant::now() < deadline, "timed out: {what}");
        std::thread::sleep(std::time::Duration::from_millis(50));
    }
}

/// The one-shot cache still supports background seeding without reflink.
#[cfg(target_os = "linux")]
#[test]
fn without_reflink_the_copy_happens_in_the_background() {
    let f = fixture();
    let ctd = PathBuf::from(
        run_env(
            &f.repo,
            &[
                "run",
                "--no-capture",
                "HEAD",
                "--",
                "sh",
                "-c",
                "printf %s \"$CARGO_TARGET_DIR\"",
            ],
            &f.home,
            &[("VEPO_CARGO_TARGET_SEED_NO_REFLINK", "1")],
        )
        .trim(),
    );
    wait_for("background copy to land", || {
        ctd.join("debug/build").is_dir()
    });
    // No staging dir is left behind, and the primary's lock files were not copied.
    let repo_dir = ctd.parent().unwrap();
    for e in fs::read_dir(repo_dir).unwrap().flatten() {
        assert!(
            !e.file_name().to_string_lossy().starts_with(".seed-"),
            "staging left: {:?}",
            e.path()
        );
    }
    assert!(!ctd.join("debug/.cargo-lock").exists());
}

/// A source that cannot be copied (here: over the size cap) is recorded once; later `vepo run`s do
/// not retry until the source changes.
#[cfg(target_os = "linux")]
#[test]
fn a_skipped_seed_is_not_retried_on_every_run() {
    let f = fixture();
    let envs = [
        ("VEPO_CARGO_TARGET_SEED_NO_REFLINK", "1"),
        ("VEPO_CARGO_TARGET_SEED_MAX_GB", "0"),
    ];
    let args = ["run", "--no-capture", "HEAD", "--", "true"];
    run_env(&f.repo, &args, &f.home, &envs);
    let repo_dir = expected_repo_cache(&f);
    let marker = || {
        fs::read_dir(&repo_dir)
            .unwrap()
            .flatten()
            .map(|e| e.path())
            .find(|p| p.to_string_lossy().ends_with(".seed-skip"))
    };
    wait_for("skip marker", || marker().is_some());
    let marker = marker().unwrap();
    let before = fs::read_to_string(&marker).unwrap();
    let mtime = fs::metadata(&marker).unwrap().modified().unwrap();
    std::thread::sleep(std::time::Duration::from_millis(50));
    run_env(&f.repo, &args, &f.home, &envs);
    std::thread::sleep(std::time::Duration::from_millis(300));
    assert_eq!(fs::read_to_string(&marker).unwrap(), before);
    assert_eq!(fs::metadata(&marker).unwrap().modified().unwrap(), mtime);
    let slot = marker
        .file_name()
        .unwrap()
        .to_string_lossy()
        .trim_start_matches('.')
        .trim_end_matches(".seed-skip")
        .to_string();
    assert!(
        fs::read_dir(repo_dir.join(slot)).unwrap().next().is_none(),
        "skipped seed left content"
    );
}

#[test]
fn restoring_base_after_a_passing_delta_runs_the_base_tests() {
    let f = fixture_with_source("#[test] fn only_base() { panic!() }\n");
    let v = vepo_bin();
    run_ok(&f.repo, &v, &["new", "passing"], &f.home);
    run_ok(
        &f.repo,
        &v,
        &[
            "edit",
            "passing",
            "src/lib.rs",
            "--replace",
            "only_base() { panic!() }",
            "--with",
            "only_delta() {}",
        ],
        &f.home,
    );
    let test = |name: &str| {
        run(
            &f.repo,
            &v,
            &[
                "run",
                "--no-capture",
                name,
                "--",
                "cargo",
                "test",
                "--offline",
                "--lib",
            ],
            &f.home,
        )
    };
    let pass = test("passing");
    assert!(
        pass.status.success()
            && String::from_utf8_lossy(&pass.stdout).contains("test only_delta ... ok"),
        "{pass:?}"
    );
    let fail = test("HEAD");
    assert!(
        fail.status.code() == Some(101)
            && String::from_utf8_lossy(&fail.stdout).contains("test only_base ... FAILED"),
        "{fail:?}"
    );
}

#[test]
fn overlapping_private_builds_do_not_reuse_another_deltas_test_binary() {
    check_overlapping_builds(false);
}

#[test]
fn cargo_config_cannot_share_private_intermediates() {
    check_overlapping_builds(true);
}

fn check_overlapping_builds(config: bool) {
    let f = fixture();
    let v = vepo_bin();
    let inherited = f.home.join("parent-target");
    if config {
        fs::create_dir_all(f.home.join(".cargo")).unwrap();
        fs::write(
            f.home.join(".cargo/config.toml"),
            format!("[build]\nbuild-dir = {inherited:?}\n"),
        )
        .unwrap();
    }
    // Simulate running two reviews from a shell inside the same leased Slot.
    let start = |name: &str, script: &str| {
        run_ok(&f.repo, &v, &["new", name], &f.home);
        let source = format!("#[test] fn {name}() {{}}");
        run_ok(
            &f.repo,
            &v,
            &[
                "edit",
                name,
                "src/lib.rs",
                "--replace",
                "pub fn f() -> u32 { 1 }",
                "--with",
                &source,
            ],
            &f.home,
        );
        let mut cmd = Command::new(&v);
        for key in [
            "CARGO_TARGET_DIR",
            "CARGO_BUILD_TARGET_DIR",
            "CARGO_BUILD_BUILD_DIR",
        ] {
            if config {
                cmd.env_remove(key);
            } else {
                cmd.env(key, &inherited);
            }
        }
        cmd.current_dir(&f.repo)
            .env("HOME", &f.home)
            .args(["run", "--no-capture", name, "--", "sh", "-ec", script])
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap()
    };
    // Project A first, but compile B first. With a shared target, A's older
    // source looks fresh against B's dep-info and Cargo runs B's test again.
    let a = start(
        "only_a",
        r#"
        echo "$CARGO_TARGET_DIR" > "$HOME/ready"
        for i in $(seq 1 600); do
            if test -f "$HOME/go"; then exec cargo test --offline --lib; fi
            sleep 0.1
        done
        exit 1
    "#,
    );
    wait_for("first checkout", || f.home.join("ready").exists());
    let b = start(
        "only_b",
        r#"
        echo "$CARGO_TARGET_DIR" > "$HOME/second"
        exec cargo test --offline --lib
    "#,
    )
    .wait_with_output()
    .unwrap();
    fs::write(f.home.join("go"), "").unwrap();
    let a = a.wait_with_output().unwrap();
    for (out, name) in [(b, "only_b"), (a, "only_a")] {
        let stdout = String::from_utf8_lossy(&out.stdout);
        assert!(
            out.status.success() && stdout.contains(&format!("test {name} ... ok")),
            "expected {name}: {stdout}\n{}",
            String::from_utf8_lossy(&out.stderr)
        );
    }
    assert_ne!(
        fs::read(f.home.join("ready")).unwrap(),
        fs::read(f.home.join("second")).unwrap()
    );
    assert!(!inherited.exists());
}

#[test]
fn delayed_worker_cannot_seed_an_active_checkout() {
    let f = fixture();
    let bin = vepo_bin();
    let args = [
        "run",
        "--no-capture",
        "HEAD",
        "--",
        "sh",
        "-ec",
        r#"test ! -e "$CARGO_TARGET_DIR/debug/libwarmdemo.rlib"
           VEPO_CARGO_TARGET_SEED=auto "$1" seed-target --repo "$2" --slot 0
           test ! -e "$CARGO_TARGET_DIR/debug/libwarmdemo.rlib"
           echo "$CARGO_TARGET_DIR""#,
        "sh",
        bin.to_str().unwrap(),
        f.repo.to_str().unwrap(),
    ];
    let target = run_env(
        &f.repo,
        &args,
        &f.home,
        &[("VEPO_CARGO_TARGET_SEED", "off")],
    );
    let target = Path::new(target.trim());
    assert!(target.ends_with("slot-0"));
    run_ok(
        &f.repo,
        bin,
        &[
            "seed-target",
            "--repo",
            f.repo.to_str().unwrap(),
            "--slot",
            "0",
        ],
        &f.home,
    );
    assert!(target.join("debug/libwarmdemo.rlib").is_file());
}

//! `vepo check`: runs `check_cmd` from vepo.toml in a Slot of a Delta without capturing writes.
mod common;

use std::fs;
use std::path::Path;
use std::process::Command;
use tempfile::TempDir;

fn vepo(cwd: &Path, args: &[&str], envs: &[(&str, &str)]) -> (i32, String, String) {
    let _ = common::ensure_isolated_data_dir();
    let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
    cmd.current_dir(cwd)
        .args(args)
        .env_remove("VEPO_DELTA")
        .env_remove("VEPO_TASK");
    for (k, v) in envs {
        cmd.env(k, v);
    }
    let out = cmd.output().expect("spawn vepo");
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).to_string(),
        String::from_utf8_lossy(&out.stderr).to_string(),
    )
}

fn git(cwd: &Path, args: &[&str]) {
    let st = Command::new("git")
        .current_dir(cwd)
        .args(args)
        .status()
        .unwrap();
    assert!(st.success(), "git {args:?}");
}

/// Tiny repo with one Delta `d1`; `check_cmd` (if any) is written to vepo.toml.
fn setup(check_cmd: Option<&str>) -> TempDir {
    let dir = TempDir::new().unwrap();
    let p = dir.path();
    git(p, &["init", "-q", "-b", "main"]);
    git(p, &["config", "user.email", "vepo@test.local"]);
    git(p, &["config", "user.name", "vepo"]);
    fs::write(p.join("app.txt"), "hello\n").unwrap();
    if let Some(c) = check_cmd {
        fs::write(p.join("vepo.toml"), format!("check_cmd = {c:?}\n")).unwrap();
    }
    git(p, &["add", "."]);
    git(p, &["commit", "-q", "-m", "init"]);
    assert_eq!(vepo(p, &["init"], &[]).0, 0);
    assert_eq!(vepo(p, &["new", "d1"], &[]).0, 0);
    dir
}

#[test]
fn check_passes_prints_output_and_wall_time() {
    let dir = setup(Some("echo checking; test -f app.txt"));
    let (code, out, err) = vepo(dir.path(), &["check", "d1"], &[]);
    assert_eq!(code, 0, "stdout={out} stderr={err}");
    assert!(out.contains("checking"), "{out}");
    let last = err.lines().last().unwrap();
    assert!(last.starts_with("[vepo check] passed in "), "{err}");
    assert!(last.ends_with('s'), "{last}");
}

#[test]
fn check_propagates_failing_exit_code() {
    let dir = setup(Some("echo nope >&2; exit 7"));
    let (code, _out, err) = vepo(dir.path(), &["check", "d1"], &[]);
    assert_eq!(code, 7, "{err}");
    assert!(err.contains("nope"), "{err}");
    let last = err.lines().last().unwrap();
    assert!(
        last.starts_with("[vepo check] failed (exit 7) in "),
        "{err}"
    );
}

#[test]
fn check_without_check_cmd_explains_what_to_add() {
    let dir = setup(None);
    let (code, out, err) = vepo(dir.path(), &["check", "d1"], &[]);
    assert_ne!(code, 0);
    assert!(out.is_empty(), "{out}");
    assert!(err.contains("check_cmd"), "{err}");
    assert!(err.contains("vepo.toml"), "{err}");
}

#[test]
fn check_appends_extra_args_to_check_cmd() {
    let dir = setup(Some("echo got"));
    let (code, out, err) = vepo(dir.path(), &["check", "d1", "--", "one", "two words"], &[]);
    assert_eq!(code, 0, "{err}");
    assert!(out.contains("got one two words"), "{out}");
    // Shell metacharacters in extra args stay literal.
    let (code, out, _) = vepo(dir.path(), &["check", "d1", "--", "$HOME;x"], &[]);
    assert_eq!(code, 0);
    assert!(out.contains("got $HOME;x"), "{out}");
}

#[test]
fn check_does_not_capture_source_writes_into_the_delta() {
    let dir = setup(Some("echo changed > app.txt; echo new > created.txt"));
    let p = dir.path();
    let before = vepo(p, &["diff", "d1"], &[]);
    let (code, _out, err) = vepo(p, &["check", "d1"], &[]);
    assert_eq!(code, 0, "{err}");
    assert!(err.contains("lifted=0"), "{err}");
    let after = vepo(p, &["diff", "d1"], &[]);
    assert_eq!(before, after);
    assert!(!after.1.contains("created.txt"), "{}", after.1);
    // And nothing leaked into the host checkout.
    assert_eq!(fs::read_to_string(p.join("app.txt")).unwrap(), "hello\n");
    assert!(!p.join("created.txt").exists());
}

#[test]
fn check_defaults_delta_from_env_and_requires_one_otherwise() {
    let dir = setup(Some("echo delta=$VEPO_DELTA"));
    let p = dir.path();
    let (code, out, err) = vepo(p, &["check"], &[("VEPO_DELTA", "d1")]);
    assert_eq!(code, 0, "{err}");
    assert!(out.contains("delta=d1"), "{out}");

    let (code, _out, err) = vepo(p, &["check"], &[]);
    assert_ne!(code, 0);
    assert!(err.contains("vepo check <delta>"), "{err}");
}

#[test]
fn check_accepts_a_git_rev() {
    let dir = setup(Some("test -f app.txt"));
    let (code, _out, err) = vepo(dir.path(), &["check", "HEAD"], &[]);
    assert_eq!(code, 0, "{err}");
    assert!(err.contains("[vepo check] passed in "), "{err}");
}

#[cfg(unix)]
#[test]
fn check_uses_the_config_it_validated() {
    assert_admitted_config(
        &["check", "d1"],
        "check_cmd = 'exit 17'",
        "check_cmd = 'exit 23'",
    );
}

#[cfg(unix)]
#[test]
fn run_uses_the_config_it_validated() {
    assert_admitted_config(
        &[
            "run",
            "d1",
            "--no-capture",
            "--",
            "sh",
            "-c",
            r#". ./.env && exit "$ADMITTED_CODE""#,
        ],
        "[env]\nADMITTED_CODE = '17'",
        "[env]\nADMITTED_CODE = '23'",
    );
}

#[cfg(unix)]
fn assert_admitted_config(args: &[&str], admitted: &str, changed: &str) {
    use std::io::Write;
    use std::os::unix::fs::OpenOptionsExt;
    use std::time::{Duration, Instant};

    let dir = setup(None);
    let config = dir.path().join("vepo.toml");
    let replacement = dir.path().join("replacement");
    fs::write(&replacement, changed).unwrap();
    assert!(Command::new("mkfifo")
        .arg(&config)
        .status()
        .unwrap()
        .success());

    let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
    common::clear_slot_environment(&mut cmd);
    let mut child = cmd.current_dir(dir.path()).args(args).spawn().unwrap();
    let deadline = Instant::now() + Duration::from_secs(30);
    let mut supplied = false;
    loop {
        if let Some(status) = child.try_wait().unwrap() {
            assert!(
                supplied,
                "{args:?} exited before reading its config: {status}"
            );
            assert_eq!(status.code(), Some(17));
            break;
        }
        if Instant::now() >= deadline {
            let _ = child.kill();
            let _ = child.wait();
            panic!("{args:?} timed out (supplied config: {supplied})");
        }
        if !supplied {
            // A successful nonblocking open proves the first reader has opened
            // the FIFO. Replace its path before sending any bytes, so a second
            // open would always see the other valid config.
            match fs::OpenOptions::new()
                .write(true)
                .custom_flags(libc::O_NONBLOCK)
                .open(&config)
            {
                Ok(mut pipe) => {
                    fs::rename(&replacement, &config).unwrap();
                    pipe.write_all(admitted.as_bytes()).unwrap();
                    supplied = true;
                }
                Err(e) if e.raw_os_error() == Some(libc::ENXIO) => {}
                Err(e) => panic!("opening config pipe: {e}"),
            }
        }
        std::thread::sleep(Duration::from_millis(10));
    }
}

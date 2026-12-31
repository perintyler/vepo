//! An `ephemeral-cmd` service runs in its own process group, so the terminal's Ctrl-C does not
//! reach it and only vepo can stop it. These tests start one through the real CLI and end the
//! vepo process by signal: whether vepo handles the signal (`serve`) or dies of it (`run`,
//! and any command on SIGKILL), no process of the service may be left behind.
#![cfg(unix)]

use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::time::{Duration, Instant};
use tempfile::TempDir;

struct Fixture {
    _tmp: TempDir,
    root: PathBuf,
    repo: PathBuf,
}

impl Fixture {
    fn new() -> Self {
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let fx = Self {
            repo: root.join("repo"),
            root,
            _tmp: tmp,
        };
        fs::create_dir_all(&fx.repo).unwrap();
        // A compound command: `sh` is the service's process and the server is its child.
        let pids = fx.root.join("service.pids");
        fs::write(
            fx.repo.join("vepo.toml"),
            format!(
                "[services.web]\nmode = \"ephemeral-cmd\"\nenv_var = \"WEB\"\ncmd = \"sleep 300 & echo $$ $! > '{0}.tmp' && mv '{0}.tmp' '{0}'; wait\"\n",
                pids.display()
            ),
        )
        .unwrap();
        for args in [
            &["init", "-q", "-b", "main"][..],
            &["add", "."],
            &[
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@example.invalid",
                "commit",
                "-q",
                "-m",
                "init",
            ],
        ] {
            let out = Command::new("git")
                .args(args)
                .current_dir(&fx.repo)
                .output()
                .unwrap();
            assert!(out.status.success(), "git {args:?}");
        }
        for args in [&["init"][..], &["new", "svc"]] {
            let out = fx.vepo(args).output().unwrap();
            assert!(
                out.status.success(),
                "vepo {args:?}: {}",
                String::from_utf8_lossy(&out.stderr)
            );
        }
        fx
    }

    fn vepo(&self, args: &[&str]) -> Command {
        let home = self.root.join("home");
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.args(args)
            .current_dir(&self.repo)
            .stdin(Stdio::null())
            .env("HOME", &home)
            .env("VEPO_DATA_DIR", home.join("vepo-data"))
            .env("VEPO_CACHE_DIR", home.join("vepo-cache"))
            .env("VEPO_SKELETON_DIR", self.root.join("skeletons"))
            .env("VEPO_INDEX_DIR", self.root.join("index"))
            .env("VEPO_LEASE_AUTOSAVE_SECS", "0");
        for name in [
            "VEPO_BASE",
            "VEPO_TASK",
            "VEPO_DELTA",
            "VEPO_SLOT",
            "VEPO_SLOT_DIR",
            "VEPO_LEASE_SOCK",
        ] {
            cmd.env_remove(name);
        }
        cmd
    }
}

fn alive(pid: libc::pid_t) -> bool {
    unsafe { libc::kill(pid, 0) == 0 }
}

fn wait_until(what: &str, mut cond: impl FnMut() -> bool) -> bool {
    let deadline = Instant::now() + Duration::from_secs(60);
    while Instant::now() < deadline {
        if cond() {
            return true;
        }
        std::thread::sleep(Duration::from_millis(20));
    }
    eprintln!("timed out waiting for {what}");
    false
}

fn read_pids(path: &Path) -> Vec<libc::pid_t> {
    fs::read_to_string(path)
        .unwrap_or_default()
        .split_whitespace()
        .map(|p| p.parse().unwrap())
        .collect()
}

/// Starts `vepo <subcommand> svc -- <long-running command>`, waits for the service, sends
/// `signal` to vepo and checks that vepo and every service process are gone.
fn service_is_gone_after(subcommand: &str, signal: libc::c_int) {
    let fx = Fixture::new();
    let service_pids = fx.root.join("service.pids");
    let command_pid = fx.root.join("command.pid");
    let script = format!("echo $$ > '{}'; exec sleep 120", command_pid.display());
    let mut vepo: Child = fx
        .vepo(&[subcommand, "svc", "--", "sh", "-c", &script])
        .stdout(Stdio::null())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();

    let started = wait_until("the service and the command", || {
        read_pids(&service_pids).len() == 2 && !read_pids(&command_pid).is_empty()
    });
    let service = read_pids(&service_pids);
    let command = read_pids(&command_pid);
    let cleanup = |vepo: &mut Child| {
        for pid in service.iter().chain(&command) {
            unsafe { libc::kill(*pid, libc::SIGKILL) };
        }
        let _ = vepo.kill();
        let _ = vepo.wait();
    };
    if !started {
        cleanup(&mut vepo);
        let mut err = String::new();
        use std::io::Read;
        let _ = vepo.stderr.take().unwrap().read_to_string(&mut err);
        panic!("vepo {subcommand} never started the service and the command: {err}");
    }
    assert!(service.iter().all(|pid| alive(*pid)), "{service:?}");

    unsafe { libc::kill(vepo.id() as libc::pid_t, signal) };
    let exited = wait_until("vepo to exit", || matches!(vepo.try_wait(), Ok(Some(_))));
    let gone = wait_until("the service to stop", || !service.iter().any(|p| alive(*p)));
    let left: Vec<_> = service.iter().filter(|p| alive(**p)).collect();
    cleanup(&mut vepo);
    assert!(exited, "vepo {subcommand} did not exit on signal {signal}");
    assert!(
        gone,
        "service processes {left:?} outlived vepo {subcommand} after signal {signal}"
    );
}

#[test]
fn run_interrupted_stops_its_service() {
    service_is_gone_after("run", libc::SIGINT);
}

#[test]
fn run_terminated_stops_its_service() {
    service_is_gone_after("run", libc::SIGTERM);
}

/// SIGKILL cannot be handled: the service's own watcher is what stops it.
#[test]
fn run_killed_stops_its_service() {
    service_is_gone_after("run", libc::SIGKILL);
}

#[test]
fn serve_interrupted_stops_its_service() {
    service_is_gone_after("serve", libc::SIGINT);
}

#[test]
fn serve_terminated_stops_its_service() {
    service_is_gone_after("serve", libc::SIGTERM);
}

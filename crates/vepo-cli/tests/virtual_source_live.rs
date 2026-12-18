//! Exercise the public sessions with real pipes. Events, not elapsed time, synchronize admissions.
#![cfg(unix)]
use serde_json::{json, Value};
use std::{
    io::{BufRead, BufReader, Write},
    process::{Child, Command, Stdio},
    sync::mpsc::{channel, Receiver, RecvTimeoutError},
    time::Duration,
};

const VEPO: &str = env!("CARGO_BIN_EXE_vepo");
const LIMIT: Duration = Duration::from_secs(30);

struct Repo(tempfile::TempDir);

impl Repo {
    fn command(&self, bin: &str, args: &[&str]) -> Command {
        let mut cmd = Command::new(bin);
        cmd.args(args)
            .current_dir(self.0.path())
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", self.0.path())
            .env("VEPO_DATA_DIR", self.0.path().join("data"))
            .env("GIT_CONFIG_NOSYSTEM", "1");
        cmd
    }

    fn new() -> Self {
        let repo = Self(tempfile::tempdir().unwrap());
        for (bin, args) in [
            ("git", &["init", "-qb", "main"][..]),
            (
                "git",
                &[
                    "-c",
                    "user.name=Test",
                    "-c",
                    "user.email=t@example.invalid",
                    "commit",
                    "--allow-empty",
                    "-qm",
                    "base",
                ],
            ),
            (VEPO, &["init"]),
            (VEPO, &["new", "a"]),
        ] {
            let out = repo.command(bin, args).output().unwrap();
            assert!(out.status.success(), "{args:?} {out:?}");
        }
        repo
    }

    fn snapshot(&self) -> Value {
        let out = self
            .command(VEPO, &["op", "log", "--ref", "a", "-l", "1", "--json"])
            .output()
            .unwrap();
        assert!(out.status.success(), "{out:?}");
        let log: Value = serde_json::from_slice(&out.stdout).unwrap();
        let id = log[0]["new_delta_id"].as_str().unwrap();
        json!({"generation":1,"checks":[{"key":"unit","inputs":[id],"argv":["/usr/bin/false"]}]})
    }

    fn stream(&self, args: &[&str]) -> Stream {
        self.read_events(args, usize::MAX)
    }

    fn read_events(&self, args: &[&str], count: usize) -> Stream {
        use std::os::fd::AsFd;
        let child = self
            .command(VEPO, args)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        // Keep the original pipe so a test can close it after the last requested event.
        let fd = child
            .stdout
            .as_ref()
            .unwrap()
            .as_fd()
            .try_clone_to_owned()
            .unwrap();
        let reader = BufReader::new(std::fs::File::from(fd));
        let (tx, rx) = channel();
        std::thread::spawn(move || {
            for line in reader.lines().take(count) {
                if tx.send(line.unwrap()).is_err() {
                    break;
                }
            }
        });
        Stream { child, rx }
    }
}

struct Stream {
    child: Child,
    rx: Receiver<String>,
}

impl Drop for Stream {
    fn drop(&mut self) {
        let _ = self.child.kill();
        let _ = self.child.wait();
    }
}

impl Stream {
    fn send(&mut self, value: &Value) {
        writeln!(self.child.stdin.as_mut().unwrap(), "{value}").unwrap();
    }

    fn next(&self) -> Value {
        let line = self
            .rx
            .recv_timeout(LIMIT)
            .expect("expected JSON before EOF");
        serde_json::from_str(&line).unwrap_or_else(|_| panic!("unexpected stdout {line}"))
    }

    fn expect(&self, kind: &str, generation: u64) -> Value {
        let event = self.next();
        assert_eq!(event["event"], kind, "{event}");
        assert_eq!(event["generation"], generation, "{event}");
        event
    }

    fn done(&mut self, success: bool) {
        assert_eq!(
            self.rx.recv_timeout(LIMIT),
            Err(RecvTimeoutError::Disconnected)
        );
        let start = std::time::Instant::now();
        let status = loop {
            if let Some(status) = self.child.try_wait().unwrap() {
                break status;
            }
            assert!(start.elapsed() < LIMIT, "child failed to shut down");
            std::thread::sleep(Duration::from_millis(20));
        };
        assert!(status.code().is_some(), "{status}");
        assert_eq!(status.success(), success, "{status}");
    }
}

#[test]
fn virtual_source_live_stream_drains_on_eof_and_reruns_finished_jobs() {
    let repo = Repo::new();
    let mut snapshot = repo.snapshot();
    let mut live = repo.stream(&["live", "--jobs", "1"]);
    for generation in [1, 2] {
        snapshot["generation"] = json!(generation);
        live.send(&snapshot);
        if generation == 2 {
            drop(live.child.stdin.take());
        }
        live.expect("accepted", generation);
        let inputs = &snapshot["checks"][0]["inputs"];
        let start = live.expect("started", generation);
        assert_eq!(&start["inputs"], inputs);
        assert_eq!(start["integrated"], inputs[0]);
        let failure = live.expect("failed", generation);
        assert_eq!(failure["key"], "unit");
        assert_eq!(failure["started_generation"], generation);
        assert_eq!(failure["stale"], false);
        assert_eq!(&failure["inputs"], inputs);
        #[cfg(not(target_os = "linux"))]
        assert!(
            failure["error"].as_str().unwrap().contains("Linux"),
            "{failure}"
        );
    }
    assert_eq!(live.expect("summary", 2)["success"], false);
    live.done(false);
}

#[test]
fn virtual_source_live_rejects_partial_admission_and_bad_lanes() {
    let repo = Repo::new();
    for jobs in ["0", "5"] {
        let mut live = repo.stream(&["live", "--jobs", jobs]);
        live.done(false);
    }
    for invalid in ["a", &"f".repeat(64)] {
        let mut snapshot = repo.snapshot();
        snapshot["checks"]
            .as_array_mut()
            .unwrap()
            .push(json!({"key":"other","inputs":[invalid],"argv":["/usr/bin/true"]}));
        let mut live = repo.stream(&["live"]);
        live.send(&snapshot);
        drop(live.child.stdin.take());
        assert_eq!(live.expect("summary", 0)["success"], false);
        live.done(false);
    }
}

#[test]
fn virtual_source_live_fault_and_interrupt_exit_with_stdin_open() {
    let repo = Repo::new();
    let snapshot = repo.snapshot();
    for interrupt in [false, true] {
        let mut live = repo.stream(&["live"]);
        live.send(&snapshot);
        live.expect("accepted", 1);
        live.expect("started", 1);
        live.expect("failed", 1);
        if interrupt {
            // The process is our unreaped child.
            assert_eq!(
                unsafe { libc::kill(live.child.id() as i32, libc::SIGINT) },
                0
            );
        } else {
            live.send(&snapshot);
        }
        assert_eq!(live.expect("summary", 1)["success"], false);
        live.done(false);
    }
}

#[test]
fn virtual_source_live_broken_output_with_stdin_open() {
    let repo = Repo::new();
    let mut live = repo.read_events(&["live"], 3);
    live.send(&repo.snapshot());
    live.expect("accepted", 1);
    live.expect("started", 1);
    live.expect("failed", 1);
    drop(live.child.stdout.take());
    live.done(false);
}

#[test]
fn virtual_source_live_mcp_finite_and_capture_refusal() {
    let repo = Repo::new();
    let snapshot = repo.snapshot();
    let mut mcp = repo.stream(&["mcp"]);
    for id in [1, 2] {
        let mut args = json!({"snapshot":snapshot,"jobs":2});
        if id == 1 {
            args["capture"] = json!(true);
        }
        mcp.send(&json!({"jsonrpc":"2.0","method":"tools/call","id":id,"params":{"name":"vepo_live","arguments":args}}));
        let reply = mcp.next();
        assert_eq!(reply["id"], id);
        let result = &reply["result"];
        let text = result["content"][0]["text"].as_str().unwrap();
        if id == 1 {
            assert_eq!(result["isError"], true, "{reply}");
            assert!(text.contains("unknown live option"), "{text}");
        } else {
            let report: Value = serde_json::from_str(text).unwrap_or_else(|_| panic!("{text}"));
            assert_eq!(report["passed"], false);
            assert_eq!(report["events"][2]["event"], "failed", "{report}");
            assert_eq!(
                report["events"][2]["inputs"],
                snapshot["checks"][0]["inputs"]
            );
            assert_eq!(report["events"][3]["event"], "summary");
        }
    }
    drop(mcp.child.stdin.take());
    mcp.done(true);
}

#[cfg(target_os = "linux")]
mod linux {
    use super::*;
    use std::{fs, path::PathBuf, time::Instant};

    fn held(repo: &Repo) -> Value {
        let mut snapshot = repo.snapshot();
        snapshot["checks"][0]["argv"] = json!([
            "/usr/bin/python3",
            "-IB",
            "-c",
            r#"
import pathlib, time
assert not pathlib.Path('.release').exists()
pathlib.Path('.ready').touch()
deadline = time.monotonic() + 60
while not pathlib.Path('.release').exists():
    assert time.monotonic() < deadline
    time.sleep(.02)
"#
        ]);
        snapshot
    }

    // Same private FUSE rendezvous as scripts/virtual-pnpm/check.py.
    fn ready(repo: &Repo) -> PathBuf {
        let start = Instant::now();
        let registry = repo.0.path().join(".vepo/pnpm-runs");
        loop {
            if let Ok(entries) = fs::read_dir(&registry) {
                for entry in entries {
                    let root = entry.unwrap().path().join("root");
                    if root.join(".ready").is_file() {
                        return root;
                    }
                }
            }
            assert!(
                start.elapsed() < LIMIT,
                "missing FUSE marker in {registry:?}"
            );
            std::thread::sleep(Duration::from_millis(20));
        }
    }

    fn retired(repo: &Repo) {
        assert!(fs::read_dir(repo.0.path().join(".vepo/pnpm-runs"))
            .unwrap()
            .next()
            .is_none());
        assert!(!repo.0.path().join(".ready").exists());
    }

    #[test]
    #[ignore = "requires Linux FUSE and bubblewrap"]
    fn virtual_source_live_reversion_needs_fresh_success() {
        let repo = Repo::new();
        let mut live = repo.stream(&["live", "--jobs", "1"]);
        let mut a = held(&repo);
        live.send(&a);
        live.expect("accepted", 1);
        live.expect("started", 1);
        let first = ready(&repo);

        // Change argv only. No lane is free to start generation 2.
        let mut b = repo.snapshot();
        b["generation"] = json!(2);
        live.send(&b);
        live.expect("accepted", 2);
        live.expect("superseded", 1);
        a["generation"] = json!(3);
        live.send(&a);
        live.expect("accepted", 3);
        live.expect("superseded", 2);
        drop(live.child.stdin.take());

        fs::write(first.join(".release"), "").unwrap();
        let stale = live.expect("finished", 1);
        assert_eq!(stale["stale"], true);
        assert_eq!(stale["inputs"], a["checks"][0]["inputs"]);
        assert_eq!(stale["diagnostic"]["receipt"]["retired"], true);
        live.expect("started", 3);
        let second = ready(&repo);
        assert_ne!(first, second);
        fs::write(second.join(".release"), "").unwrap();
        let current = live.expect("finished", 3);
        assert_eq!(current["started_generation"], 3);
        assert_eq!(current["stale"], false);
        assert_eq!(current["inputs"], a["checks"][0]["inputs"]);
        assert_eq!(current["diagnostic"]["receipt"]["retired"], true);
        assert_eq!(live.expect("summary", 3)["success"], true);
        live.done(true);
        retired(&repo);
    }

    #[test]
    #[ignore = "requires Linux FUSE and bubblewrap"]
    fn virtual_source_live_mcp_disconnect_retires_without_next_request() {
        let repo = Repo::new();
        let snapshot = held(&repo);
        for eof in [false, true] {
            // This client disappears before the finite call can send any reply.
            let mut mcp = repo.read_events(&["mcp"], 0);
            mcp.send(&json!({"jsonrpc":"2.0","method":"tools/call","id":42,"params":{"name":"vepo_live","arguments":{"snapshot":snapshot}}}));
            if eof {
                drop(mcp.child.stdin.take());
            }
            ready(&repo);
            drop(mcp.child.stdout.take());
            mcp.done(false);
            retired(&repo);
        }
    }

    #[test]
    #[ignore = "requires Linux FUSE and bubblewrap"]
    fn virtual_source_live_cancel_active_cli_and_mcp() {
        let repo = Repo::new();
        let snapshot = held(&repo);
        let mut live = repo.stream(&["live"]);
        live.send(&snapshot);
        live.expect("accepted", 1);
        live.expect("started", 1);
        ready(&repo);
        assert_eq!(
            unsafe { libc::kill(live.child.id() as i32, libc::SIGINT) },
            0
        );
        assert_eq!(
            live.expect("cancelled", 1)["inputs"],
            snapshot["checks"][0]["inputs"]
        );
        assert_eq!(live.expect("summary", 1)["success"], false);
        live.done(false);
        retired(&repo);

        let mut broken = repo.read_events(&["live"], 2);
        broken.send(&snapshot);
        broken.expect("accepted", 1);
        broken.expect("started", 1);
        ready(&repo);
        drop(broken.child.stdout.take());
        broken.done(false);
        retired(&repo);

        let mut mcp = repo.stream(&["mcp"]);
        mcp.send(&json!({"jsonrpc":"2.0","method":"tools/call","id":42,"params":{"name":"vepo_live","arguments":{"snapshot":snapshot}}}));
        ready(&repo);
        mcp.send(
            &json!({"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":42}}),
        );
        let reply = mcp.next();
        assert_eq!(reply["id"], 42);
        assert_eq!(reply["result"]["isError"], true, "{reply}");
        assert!(
            reply["result"]["content"][0]["text"]
                .as_str()
                .unwrap()
                .contains("cancel"),
            "{reply}"
        );
        retired(&repo);
        drop(mcp.child.stdin.take());
        mcp.done(true);
    }
}

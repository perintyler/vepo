#![cfg(target_os = "linux")]
use serde_json::{json, Value};
use std::{
    fs,
    io::Write,
    process::{Child, Command, Stdio},
    time::{Duration, Instant},
};

const BIN: &str = env!("CARGO_BIN_EXE_vepo");
struct Repo(tempfile::TempDir);
struct Watch(Child);
impl Drop for Watch {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}
impl Repo {
    fn cmd(&self, bin: &str, args: &[&str]) -> Command {
        let mut c = Command::new(bin);
        c.current_dir(self.0.path())
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", self.0.path())
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .args(args);
        c
    }
    fn run(&self, args: &[&str], ok: bool) -> String {
        let o = self.cmd(BIN, args).output().unwrap();
        assert!(
            o.status.code().is_some() && o.status.success() == ok,
            "{args:?} {o:?}"
        );
        String::from_utf8(o.stdout).unwrap()
    }
    fn init() -> (Self, Value) {
        let repo = Repo(tempfile::tempdir().unwrap());
        for a in [
            vec!["init", "-qb", "main"],
            vec![
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "commit",
                "--allow-empty",
                "-qm",
                "seed",
            ],
        ] {
            assert!(repo.cmd("git", &a).output().unwrap().status.success());
        }
        repo.run(&["init"], true);
        let base = repo
            .cmd("git", &["rev-parse", "HEAD"])
            .output()
            .unwrap()
            .stdout;
        for role in ["lib", "one", "two"] {
            repo.run(&["new", role], true);
        }
        let plan = json!({"base":String::from_utf8(base).unwrap().trim(),
 "roles":{"lib":["api"],"one":["choice"],"two":["choice"]},
 "artifact_dir":"dist","checks":[
 {"key":"build","inputs":["lib"],"argv":["sh","-ec","mkdir dist; cp api dist/x"]},
 {"key":"a","inputs":["lib","one"],"argv":["sh","-ec","test ! -w dist/x; cat dist/x choice"]},
 {"key":"b","inputs":["lib","two"],"argv":["sh","-ec","test ! -w dist/x; cat dist/x choice"]}]});
        (repo, plan)
    }
    fn plan(&self, p: &Value) {
        fs::write(self.0.path().join("plan.json"), p.to_string()).unwrap();
    }
    fn edit(&self, role: &str, path: &str, s: &str) -> String {
        let mut c = self
            .cmd(BIN, &["edit", role, path, "--stdin"])
            .stdin(Stdio::piped())
            .stdout(Stdio::null())
            .spawn()
            .unwrap();
        c.stdin.take().unwrap().write_all(s.as_bytes()).unwrap();
        assert!(c.wait().unwrap().success());
        let v: Value =
            serde_json::from_str(&self.run(&["read", role, path, "--json"], true)).unwrap();
        v["delta_id"].as_str().unwrap().to_string()
    }
    fn submit(&self, r: &str, id: &str, ok: bool) {
        self.run(&["team", "submit", r, id], ok);
    }
    fn finished(&self, key: &str) -> Value {
        let t = Instant::now();
        loop {
            let v: Value = serde_json::from_str(&self.run(&["team", "status"], true)).unwrap();
            if v["checks"][key]["event"] == "finished" {
                return v["checks"][key].clone();
            }
            assert!(
                t.elapsed() < Duration::from_secs(10) && v["checks"][key]["event"] != "failed",
                "{v}"
            );
            std::thread::sleep(Duration::from_millis(10));
        }
    }
}

#[test]
fn virtual_source_team_invalid_contracts() {
    let (r, p) = Repo::init();
    for inputs in [
        json!(["one", "two"]),
        json!(["one"]),
        json!(["lib", "unknown"]),
    ] {
        let mut bad = p.clone();
        bad["checks"][1]["inputs"] = inputs;
        r.plan(&bad);
        r.run(&["team", "watch", "plan.json"], false);
        assert!(!r.0.path().join(".vepo/team.sock").exists());
    }
}

#[test]
#[ignore = "requires Linux FUSE and bubblewrap"]
fn virtual_source_team_fixed_build_and_approval() {
    let (r, p) = Repo::init();
    r.plan(&p);
    let mut watch = Watch(
        r.cmd(BIN, &["team", "watch", "plan.json"])
            .stdout(Stdio::null())
            .spawn()
            .unwrap(),
    );
    let start = Instant::now();
    while !r.0.path().join(".vepo/team.sock").exists() {
        assert!(start.elapsed() < Duration::from_secs(5));
        std::thread::sleep(Duration::from_millis(10));
    }
    let lib = r.edit("lib", "api", "X");
    let one = r.edit("one", "choice", "1");
    r.submit("lib", &lib, true);
    r.submit("one", &one, true);
    let first = r.finished("a");
    assert_eq!(first["stdout"], "X1");
    assert_eq!(first["base"], p["base"]);
    assert_eq!(first.get("installation"), Some(&Value::Null));
    assert!(first["command_digest"].is_string());
    assert_eq!(first["retired"], true);
    let old = first["attempt"].as_str().unwrap();
    let mut edit = r
        .cmd(
            BIN,
            &[
                "edit",
                "one",
                "choice",
                "--stdin",
                "--submit",
                "--expected-delta-id",
                &one,
            ],
        )
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    edit.stdin.take().unwrap().write_all(b"2").unwrap();
    let edited = edit.wait_with_output().unwrap();
    assert!(edited.status.success(), "{edited:?}");
    let receipt: Value = serde_json::from_slice(&edited.stdout).unwrap();
    assert_eq!(receipt["generation"], 2);
    r.submit("one", &one, false);

    r.run(&["team", "approve", "a", old, "--as", "stale"], false);
    let current = r.finished("a");
    assert_eq!(current["stdout"], "X2");
    assert_ne!(current["artifact"], Value::Null);
    assert_eq!(first["artifact"], current["artifact"]);
    let attempt = current["attempt"].as_str().unwrap();
    r.run(&["team", "approve", "a", attempt, "--as", "saved"], true);
    r.run(&["team", "approve", "a", attempt, "--as", "saved"], false);
    assert_eq!(r.run(&["read", "saved", "choice"], true).trim(), "2");
    let alt = r.edit("two", "choice", "3");
    r.submit("two", &alt, true);
    assert_eq!(r.finished("b")["stdout"], "X3");
    let bad = r.edit("two", "other", "bad");
    r.submit("two", &bad, false);
    let changed = r.edit("lib", "api", "Y");
    r.submit("lib", &changed, false);
    // Signal our own test process while the Child handle is still held.
    unsafe {
        libc::kill(watch.0.id() as i32, libc::SIGINT);
    }
    let start = Instant::now();
    while watch.0.try_wait().unwrap().is_none() {
        assert!(start.elapsed() < Duration::from_secs(10));
        std::thread::sleep(Duration::from_millis(10));
    }
    assert!(!r.0.path().join(".vepo/team.sock").exists());
}

use serde_json::{json, Value};
use std::{
    io::{BufRead, BufReader, Write},
    process::{Child, Command, Stdio},
    sync::mpsc,
    thread,
    time::{Duration, Instant},
};

// A missing flush should fail the test without leaving a waiting process.
struct Stream(Child);

impl Drop for Stream {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

#[test]
fn responses_arrive_before_eof_and_recover_after_errors() {
    let dir = tempfile::tempdir().unwrap();
    let cmd = |bin: &str| {
        let mut c = Command::new(bin);
        c.current_dir(dir.path())
            .env_clear()
            .env("HOME", dir.path())
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("GIT_CONFIG_NOSYSTEM", "1");
        c
    };
    let vepo = env!("CARGO_BIN_EXE_vepo");
    let run = |bin: &str, args: &[&str]| {
        let output = cmd(bin).args(args).output().unwrap();
        assert!(output.status.success(), "{args:?}: {output:?}");
        output.stdout
    };
    run("git", &["init", "-qb", "main"]);
    run("git", &["config", "user.name", "Fixture"]);
    run("git", &["config", "user.email", "fixture@example.invalid"]);
    std::fs::write(dir.path().join("lib.rs"), "fn ready() {}\n").unwrap();
    std::fs::write(dir.path().join("other.rs"), "fn other() {}\n").unwrap();
    run("git", &["add", "lib.rs", "other.rs"]);
    run("git", &["commit", "-qm", "fixture"]);
    run(vepo, &["init"]);
    run(vepo, &["new", "base"]);
    let pin = || {
        let file: Value =
            serde_json::from_slice(&run(vepo, &["read", "base", "lib.rs", "--json"])).unwrap();
        file["delta_id"].as_str().unwrap().to_owned()
    };
    let clean = pin();
    let expected: Value = serde_json::from_slice(&run(
        vepo,
        &["syntax", "--delta", &clean, "lib.rs", "--json"],
    ))
    .unwrap();
    let mut stream = Stream(
        cmd(vepo)
            .args(["syntax", "--stream"])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .unwrap(),
    );
    let mut stdin = stream.0.stdin.take().unwrap();
    let stdout = stream.0.stdout.take().unwrap();
    let (tx, rx) = mpsc::channel();
    let reader = thread::spawn(move || {
        for line in BufReader::new(stdout).lines() {
            if tx.send(line.unwrap()).is_err() {
                break;
            }
        }
    });
    const TIMEOUT: Duration = Duration::from_secs(15);
    let mut ask = |line: &str| -> Value {
        writeln!(stdin, "{line}").unwrap();
        let reply = rx.recv_timeout(TIMEOUT).expect("missing syntax response");
        serde_json::from_str(&reply).unwrap()
    };
    let request = |id: &str| json!({"deltas":[id],"paths":["lib.rs"]}).to_string();
    let first = ask(&request(&clean));
    assert_eq!(first["report"], expected);
    assert_eq!(first["parses"], 1);
    // A different file advances the guard without changing the cached source.
    let start: Value =
        serde_json::from_slice(&run(vepo, &["draft", "start", "idea", "--from", &clean])).unwrap();
    let old = start["heads"][0]["token"].as_str().unwrap();
    let draft = |token: &str| json!({"name":"idea", "token":token});
    let query = |token: &str| json!({"drafts":[draft(token)], "paths":["other.rs"]}).to_string();
    let warm = ask(&query(old));
    assert_eq!(warm["parses"], 1);
    let mut checked = warm["report"]["results"][0].clone();
    assert_eq!(checked["status"], "clean");
    assert_eq!(checked["delta_id"], clean);
    assert_eq!(checked["draft"], draft(old));

    std::fs::write(
        dir.path().join("edit.json"),
        json!([{"path":"lib.rs","start_byte":0,"end_byte":0,"content":"// updated\n"}]).to_string(),
    )
    .unwrap();
    let edit: Value = serde_json::from_slice(&run(
        vepo,
        &[
            "draft",
            "edit",
            "idea",
            "--token",
            old,
            "--edits",
            "edit.json",
        ],
    ))
    .unwrap();
    let current = edit["heads"][0]["token"].as_str().unwrap();
    assert_ne!(old, current);
    let stale = ask(&query(old));
    assert_eq!(stale["parses"], 0);
    assert_eq!(stale["report"]["results"][0]["status"], "unavailable");
    assert_eq!(stale["report"]["results"][0]["draft"], draft(old));
    let rebound = ask(&query(current));
    assert_eq!(rebound["parses"], 0);
    checked["draft"] = draft(current);
    assert_eq!(rebound["report"]["results"], json!([checked]));

    for invalid in [
        "{",
        &request("base"),
        &json!([[clean], [], ["lib.rs"]]).to_string(),
        &json!({"drafts":[["idea",clean]],"paths":["lib.rs"]}).to_string(),
        &json!({"deltas":[clean],"paths":["lib.rs"],"extra":true}).to_string(),
        &format!(r#"{{"deltas":["{clean}"],"paths":[],"paths":["lib.rs"]}}"#),
        &format!(
            r#"{{"drafts":[{{"name":"a","name":"b","token":"{clean}"}}],"paths":["lib.rs"]}}"#
        ),
    ] {
        let rejection = ask(invalid);
        assert!(rejection["error"].is_string());
        assert!(rejection.get("report").is_none());
    }
    run(
        vepo,
        &[
            "edit",
            "base",
            "lib.rs",
            "--replace",
            "ready() {}",
            "--with",
            "broken(",
        ],
    );
    let broken = pin();
    let failure = ask(&request(&broken));
    assert_eq!(failure["parses"], 1);
    assert_eq!(failure["report"]["results"][0]["delta_id"], broken);
    assert_eq!(failure["report"]["results"][0]["status"], "parse_error");
    let repeat = ask(&request(&clean));
    assert_eq!(repeat["report"], expected);
    assert_eq!(repeat["parses"], 0);

    drop(stdin);
    let deadline = Instant::now() + TIMEOUT;
    while stream.0.try_wait().unwrap().is_none() {
        assert!(Instant::now() < deadline, "stream did not exit after EOF");
        thread::sleep(Duration::from_millis(10));
    }
    assert!(stream.0.wait().unwrap().success());
    reader.join().unwrap();
    assert!(rx.try_recv().is_err(), "unexpected extra response");
}

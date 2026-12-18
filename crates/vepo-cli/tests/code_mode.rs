//! Keep sibling requests on a single real MCP connection. A release file lets us move
//! the author's ref during verification without racing a sleep.
#![cfg(unix)]
use serde_json::{json, Value};
use std::{
    fs,
    io::{BufRead, BufReader, Write},
    process::{Child, Command, Stdio},
    sync::mpsc::{channel, Receiver},
    time::{Duration, Instant},
};
const LIMIT: Duration = Duration::from_secs(30);

struct Client {
    child: Child,
    replies: Receiver<String>,
}
impl Drop for Client {
    fn drop(&mut self) {
        let _ = self.child.kill();
        let _ = self.child.wait();
    }
}
impl Client {
    fn send(&mut self, msg: Value) {
        writeln!(self.child.stdin.as_mut().unwrap(), "{msg}").unwrap();
    }
    fn call(&mut self, id: u64, name: &str, args: Value) {
        self.send(json!({"jsonrpc":"2.0","id":id,"method":"tools/call","params":{"name":name,"arguments":args}}))
    }
    fn recv(&self, id: u64) -> Value {
        let line = self.replies.recv_timeout(LIMIT).unwrap();
        let response: Value = serde_json::from_str(&line).unwrap();
        assert_eq!(response["id"], id, "{response}");
        assert!(
            response["result"]["structuredContent"].is_object(),
            "{response}"
        );
        response["result"].clone()
    }
}
fn command(temp: &tempfile::TempDir, bin: &str) -> Command {
    let mut cmd = Command::new(bin);
    cmd.current_dir(temp.path().join("repo"))
        .env_clear()
        .env("PATH", std::env::var_os("PATH").unwrap())
        .env("HOME", temp.path())
        .env("VEPO_DATA_DIR", temp.path().join("events"))
        .env("GIT_CONFIG_NOSYSTEM", "1");
    cmd
}

fn connect(temp: &tempfile::TempDir) -> Client {
    fs::create_dir(temp.path().join("repo")).unwrap();
    let vepo = env!("CARGO_BIN_EXE_vepo");
    for (bin, args) in [
        ("git", &["init", "-qb", "main"][..]),
        (
            "git",
            &[
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "commit",
                "--allow-empty",
                "-qm",
                "seed",
            ],
        ),
        (vepo, &["init"]),
    ] {
        let out = command(temp, bin).args(args).output().unwrap();
        assert!(out.status.success(), "{out:?}");
    }
    let mut child = command(temp, vepo)
        .arg("mcp")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let reader = BufReader::new(child.stdout.take().unwrap());
    let (tx, replies) = channel();
    std::thread::spawn(move || {
        for line in reader.lines() {
            if tx.send(line.unwrap()).is_err() {
                break;
            }
        }
    });
    Client { child, replies }
}

#[test]
fn guarded_retry_and_cancel_leave_other_checks_intact() {
    let temp = tempfile::tempdir().unwrap();
    let root = temp.path().join("repo");
    let mut client = connect(&temp);
    client.call(1, "vepo_delta_create", json!({"name":"left"}));
    let base = client.recv(1)["structuredContent"]["delta_id"].clone();
    client.call(
        2,
        "vepo_edit",
        json!({"delta":"left","expected_delta_id":base,"path":"left.txt","content":"one"}),
    );
    let saved = client.recv(2)["structuredContent"]["delta_id"].clone();
    assert_ne!(saved, base);
    client.call(
        3,
        "vepo_edit",
        json!({"delta":"left","expected_delta_id":base,"path":"left.txt","content":"overwrite"}),
    );
    let rejected = client.recv(3);
    assert_eq!(rejected["isError"], true, "{rejected}");
    assert_eq!(
        rejected["structuredContent"]["code"], "STALE_READ",
        "{rejected}"
    );
    client.call(4, "vepo_read", json!({"delta":"left","path":"left.txt"}));
    let current = client.recv(4);
    assert_eq!(current["structuredContent"]["delta_id"], saved);
    assert_eq!(current["structuredContent"]["content"], "one");

    client.call(5, "vepo_delta_create", json!({"name":"right"}));
    let right = client.recv(5)["structuredContent"]["delta_id"].clone();
    client.call(6, "vepo_compose", json!({"deltas":[saved,right]}));
    let preview = client.recv(6)["structuredContent"]["delta_id"].clone();
    assert!(preview.is_string());

    // Delay one job until the same connection has served another. The ready file
    // is created only after the runner has pinned its input.
    let release = temp.path().join("release");
    let start_job = |client: &mut Client, id: u64, delta: Value| {
        let ready = temp.path().join(format!("ready-{id}"));
        let wait = json!([
            "/bin/sh",
            "-c",
            r#": > "$1"; i=0; until test -f "$2"; do i=$((i+1)); test "$i" -lt 600 || exit 1; sleep 0.05; done"#,
            "wait",
            ready,
            release
        ]);
        client.call(id, "vepo_verify", json!({"deltas":[delta],"command":wait}));
        let start = Instant::now();
        while !ready.exists() {
            assert!(start.elapsed() < LIMIT, "verification did not start");
            std::thread::sleep(Duration::from_millis(10));
        }
    };

    start_job(&mut client, 7, json!("left"));
    client.call(
        8,
        "vepo_edit",
        json!({"delta":"left","expected_delta_id":saved,"path":"left.txt","content":"two"}),
    );
    let advanced = client.recv(8)["structuredContent"]["delta_id"].clone();
    assert!(advanced.is_string() && advanced != saved);
    fs::write(&release, b"go").unwrap();
    let stale = client.recv(7);
    let report = &stale["structuredContent"];
    assert_eq!(report["status"], "stale", "{stale}");
    assert_eq!(report["delta_id"], saved);
    assert_eq!(report["exit_code"], 0);
    assert_eq!(report["verified"], false);
    fs::remove_file(&release).unwrap();

    start_job(&mut client, 9, saved.clone());
    client
        .send(json!({"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":9}}));
    // A failed sibling must leave the connection available. Retry only the check
    // against the immutable preview after its author's name has advanced.
    client.call(
        10,
        "vepo_verify",
        json!({"deltas":[preview],"command":["/bin/sh","-c","exit 23"]}),
    );
    let failed = client.recv(10);
    let failure = &failed["structuredContent"];
    assert_eq!(failure["status"], "failed", "{failed}");
    assert_eq!(failure["verified"], false);
    assert_eq!(failure["exit_code"], 23);
    assert_eq!(failure["delta_id"], preview);
    assert!(failure["build_id"].is_string());

    client.call(
        11,
        "vepo_verify",
        json!({"deltas":[preview],"command":["/bin/sh","-c","test \"$(cat left.txt)\" = one"]}),
    );
    let sibling = client.recv(11);
    let pass = &sibling["structuredContent"];
    assert_eq!(pass["verified"], true, "{sibling}");
    assert_eq!(pass["delta_id"], preview);
    assert!(pass["build_id"].is_string());
    assert_ne!(pass["build_id"], failure["build_id"]);
    fs::write(&release, b"go").unwrap();
    let stopped = client.recv(9);
    assert_eq!(
        stopped["structuredContent"]["status"], "cancelled",
        "{stopped}"
    );
    assert_eq!(stopped["structuredContent"]["delta_id"], saved);
    assert_eq!(stopped["structuredContent"]["verified"], false);
    client.call(12, "vepo_read", json!({"delta":"left","path":"left.txt"}));
    let current = client.recv(12);
    assert_eq!(current["structuredContent"]["delta_id"], advanced);
    assert_eq!(current["structuredContent"]["content"], "two");
    assert!(!root.join("left.txt").exists());
}

#[test]
fn retry_submission_without_replaying_the_edit() {
    let temp = tempfile::tempdir().unwrap();
    let mut client = connect(&temp);
    client.call(1, "vepo_delta_create", json!({"name":"left"}));
    let base = client.recv(1)["structuredContent"]["delta_id"].clone();
    client.call(
        2,
        "vepo_batch_edit",
        json!({"delta":"left","expected_delta_id":base,"submit":true,
            "edits":[{"path":"left.txt","content":"one"}]}),
    );
    let response = client.recv(2);
    assert_ne!(response["isError"], true, "{response}");
    let edit = &response["structuredContent"];
    assert_eq!(edit["submission"]["status"], "error", "{response}");
    assert!(edit["submission"]["error"].is_string());
    let saved = &edit["delta_id"];
    assert!(saved.is_string() && *saved != base);
    let retry = json!({"delta":"left","delta_id":saved});

    #[cfg(target_os = "linux")]
    let _watcher = {
        struct Watch(Child);
        impl Drop for Watch {
            fn drop(&mut self) {
                let _ = self.0.kill();
                let _ = self.0.wait();
            }
        }
        // Leave right unselected so testing submission needs neither FUSE nor bubblewrap.
        let head = command(&temp, "git")
            .args(["rev-parse", "HEAD"])
            .output()
            .unwrap();
        let plan = json!({"base":String::from_utf8(head.stdout).unwrap().trim(),
            "roles":{"left":["left.txt"],"right":["right.txt"]},
            "checks":[{"key":"pair","inputs":["left","right"],"argv":["true"]}]});
        fs::write(temp.path().join("plan.json"), plan.to_string()).unwrap();
        let mut watch = Watch(
            command(&temp, env!("CARGO_BIN_EXE_vepo"))
                .args(["team", "watch", "../plan.json"])
                .stdout(Stdio::null())
                .spawn()
                .unwrap(),
        );
        let start = Instant::now();
        while !temp.path().join("repo/.vepo/team.sock").exists() {
            assert!(watch.0.try_wait().unwrap().is_none() && start.elapsed() < LIMIT);
            std::thread::sleep(Duration::from_millis(10));
        }
        watch
    };
    for id in [3, 4] {
        client.call(id, "vepo_team_submit", retry.clone());
        let result = client.recv(id);
        let receipt = &result["structuredContent"];
        assert_eq!(&receipt["delta_id"], saved, "{result}");
        if cfg!(target_os = "linux") {
            assert_eq!(receipt["submission"]["status"], "submitted", "{result}");
            assert_eq!(&receipt["submission"]["team"]["selected"]["left"], saved);
        } else {
            assert_eq!(receipt["submission"]["status"], "error", "{result}");
        }
    }
    client.call(5, "vepo_read", json!({"delta":"left","path":"left.txt"}));
    let current = client.recv(5);
    assert_eq!(&current["structuredContent"]["delta_id"], saved);
    assert_eq!(current["structuredContent"]["content"], "one");

    #[cfg(target_os = "linux")]
    {
        // The watcher must reject a delayed retry once the role is reassigned.
        client.call(
            6,
            "vepo_edit",
            json!({"delta":"left","expected_delta_id":saved,
            "submit":true,"path":"left.txt","content":"two"}),
        );
        let next = client.recv(6);
        let edit = &next["structuredContent"];
        assert_eq!(edit["submission"]["status"], "submitted", "{next}");
        assert_ne!(edit["delta_id"], *saved);
        client.call(7, "vepo_team_submit", retry);
        let delayed = client.recv(7);
        assert_eq!(
            delayed["structuredContent"]["submission"]["status"], "error",
            "{delayed}"
        );
        client.call(8, "vepo_team_status", json!({}));
        let team = client.recv(8);
        assert_eq!(
            team["structuredContent"]["selected"]["left"], edit["delta_id"],
            "{team}"
        );
    }
}

#[test]
#[cfg_attr(
    target_os = "linux",
    ignore = "needs /dev/fuse, fusermount3, bwrap and user namespaces"
)]
fn virtual_verify_requires_the_exact_view_without_checkout_fallback() {
    let temp = tempfile::tempdir().unwrap();
    let mut client = connect(&temp);
    client.call(1, "vepo_delta_create", json!({"name":"work"}));
    let base = client.recv(1)["structuredContent"]["delta_id"].clone();
    client.call(
        2,
        "vepo_edit",
        json!({
            "delta":"work","expected_delta_id":base,"path":"input","content":"saved"
        }),
    );
    let saved = client.recv(2)["structuredContent"]["delta_id"].clone();
    assert!(saved.is_string() && saved != base);
    client.call(3, "vepo_verify", json!({
        "deltas":["work"],
        "virtual_compute":{"steps":[
            {"name":"producer","command":["/bin/sh","-ec","mkdir out; cat input > out/value"],"outputs":["out"]},
            {"name":"consumer","command":["/bin/sh","-ec",r#"test ! -e input && test "$(cat out/value)" = saved"#],"inputs":{"PathPrefixes":[]},"deps":["producer"]}
        ]}
    }));
    let response = client.recv(3);
    let report = &response["structuredContent"];
    assert_eq!(report["delta_id"], saved, "{response}");
    assert_eq!(report["execution"], "virtual");
    assert_eq!(report["publication_eligible"], false);
    if cfg!(target_os = "linux") {
        assert_eq!(report["status"], "passed", "{response}");
        assert_eq!(report["steps"][1]["delta_id"], saved);
        assert!(report["steps"][0]["artifact_digest"].is_string());
    } else {
        assert_eq!(report["status"], "error", "{response}");
        assert_eq!(report["verified"], false);
        assert!(report["reason"].as_str().unwrap().contains("Linux"));
    }
    assert!(!temp.path().join("repo/out").exists());
}

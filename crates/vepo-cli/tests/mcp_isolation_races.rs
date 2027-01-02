//! A failed full check can go stale or be cancelled while diagnosis is running.
#![cfg(unix)]

use serde_json::{json, Value};
use std::{
    fs,
    io::{BufRead, BufReader, Write},
    process::{Command, Stdio},
    sync::mpsc,
    thread,
    time::{Duration, Instant},
};

#[test]
fn cancellation_during_isolation_discards_diagnosis() {
    race(true);
}

#[test]
fn ref_movement_during_isolation_invalidates_verification() {
    race(false);
}

fn race(cancel: bool) {
    let home = tempfile::tempdir().unwrap();
    let repo = home.path().join("repo");
    let scratch = home.path().join("jobs");
    fs::create_dir(&repo).unwrap();
    fs::create_dir(&scratch).unwrap();
    let command = |program: &str| {
        let mut cmd = Command::new(program);
        cmd.current_dir(&repo)
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", home.path())
            .env("TMPDIR", &scratch)
            .env("VEPO_DATA_DIR", home.path().join("data"))
            .env("VEPO_SKELETON_DIR", home.path().join("pool"))
            .env("VEPO_NO_SHIM", "1");
        cmd
    };
    let run = |program: &str, args: &[&str]| {
        let out = command(program).args(args).output().unwrap();
        assert!(out.status.success(), "{args:?}: {out:?}");
    };
    let bin = env!("CARGO_BIN_EXE_vepo");
    run("git", &["init", "-qb", "main"]);
    fs::write(repo.join("vepo.toml"), "backend = \"mac-skeleton\"\n").unwrap();
    for name in ["a", "b"] {
        fs::write(repo.join(name), "0").unwrap();
    }
    // Only the supplemental base check reaches the gate. Keep the handshake
    // outside the source projection and bound the wait if the client dies.
    fs::write(
        repo.join("check.sh"),
        r#"case "$(cat a b)" in
  11) exit 1 ;;
  00)
    : > "$TMPDIR/ready" || exit 2
    i=0
    while [ ! -f "$TMPDIR/release" ]; do
      i=$((i + 1))
      [ "$i" -lt 1500 ] || exit 2
      sleep 0.02
    done ;;
esac
exit 0
"#,
    )
    .unwrap();
    run("git", &["add", "."]);
    run(
        "git",
        &[
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.org",
            "commit",
            "-qm",
            "base",
        ],
    );
    run(bin, &["init"]);
    for name in ["a", "b"] {
        run(bin, &["new", name]);
        run(bin, &["edit", name, name, "--replace", "0", "--with", "1"]);
    }
    let store = vepo_core::VepoStore::open_readonly(&repo).unwrap();
    let ids = ["a", "b"].map(|name| store.resolve(name).unwrap().id.0);
    let mut child = command(bin)
        .arg("mcp")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let mut input = child.stdin.take().unwrap();
    let output = child.stdout.take().unwrap();
    let (tx, rx) = mpsc::channel();
    let reader = thread::spawn(move || {
        for line in BufReader::new(output).lines() {
            let response: Value = serde_json::from_str(&line.unwrap()).unwrap();
            if tx.send(response).is_err() {
                break;
            }
        }
    });
    let timeout = Duration::from_secs(30);
    writeln!(
        input,
        "{}",
        json!({
            "jsonrpc":"2.0","id":1,"method":"tools/call","params":{
                "name":"vepo_verify","arguments":{
                    "deltas":["a","b"],"command":["sh","check.sh"],"isolate_budget":3
                }
            }
        })
    )
    .unwrap();
    let start = Instant::now();
    let gate = loop {
        if let Some(dir) = fs::read_dir(&scratch)
            .unwrap()
            .map(|entry| entry.unwrap().path().join("t"))
            .find(|dir| dir.join("ready").is_file())
        {
            break dir;
        }
        if let Ok(response) = rx.try_recv() {
            panic!("unexpected reply before supplemental check: {response}");
        }
        assert!(
            start.elapsed() < timeout,
            "supplemental check never started"
        );
        thread::sleep(Duration::from_millis(10));
    };
    if cancel {
        writeln!(
            input,
            "{}",
            json!({"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":1}})
        )
        .unwrap();
        // The stdio reader handles notifications and ping in order.
        writeln!(
            input,
            "{}",
            json!({"jsonrpc":"2.0","id":2,"method":"ping","params":{}})
        )
        .unwrap();
        assert_eq!(rx.recv_timeout(timeout).unwrap()["id"], 2);
    } else {
        run(
            bin,
            &[
                "edit",
                "a",
                "a",
                "--replace",
                "1",
                "--with",
                "2",
                "--expected-delta-id",
                &ids[0],
            ],
        );
    }
    fs::write(gate.join("release"), "").unwrap();
    let response = rx.recv_timeout(timeout).unwrap();
    drop(input);
    assert!(child.wait().unwrap().success());
    reader.join().unwrap();
    assert_eq!(response["id"], 1);
    let report = &response["result"]["structuredContent"];
    assert_eq!(
        report["status"],
        if cancel { "cancelled" } else { "stale" },
        "{response}"
    );
    assert_eq!(report["pinned_delta_ids"], json!(ids));
    assert_eq!(report["verified"], false);
    assert_eq!(report["publication_eligible"], false);
    assert!(report.get("isolation").is_none(), "{report}");
    assert!(!gate.exists(), "private scratch directory leaked");
}

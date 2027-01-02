//! A locally observed upstream change must not move HEAD, a Delta, or user edits.
#![cfg(unix)]

use serde_json::{json, Value};
use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::process::{Command, Stdio};

const VEPO: &str = env!("CARGO_BIN_EXE_vepo");
const UPSTREAM: &str = "refs/remotes/origin/main";

struct Watch(std::process::Child);
impl Drop for Watch {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

// A stalled watcher or an unflushed JSON line must fail within a deadline.
// The child guard also reaps the process if a fixture assertion panics.
fn watch_target(mut command: Command, initial: &Value, advance: impl FnOnce() -> String) -> Value {
    let mut watch = Watch(
        command
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .spawn()
            .unwrap(),
    );
    let stdout = watch.0.stdout.take().unwrap();
    let (send, recv) = std::sync::mpsc::channel();
    std::thread::spawn(move || {
        for line in BufReader::new(stdout).lines().take(2) {
            if send.send(line).is_err() {
                break;
            }
        }
    });
    let snapshot = || {
        let line = recv
            .recv_timeout(std::time::Duration::from_secs(15))
            .expect("status watch timed out or exited before a complete line")
            .unwrap();
        serde_json::from_str::<Value>(&line).unwrap()
    };
    assert_eq!(&snapshot(), initial);
    let tip = advance();
    let changed = snapshot();
    assert_eq!(changed["target_ref"], UPSTREAM);
    assert_eq!(changed["target_oid"], tip);
    changed
}

#[test]
fn cached_main_motion_is_advisory_in_cli_and_mcp() {
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path().canonicalize().unwrap();
    let repo = root.join("repo");
    fs::create_dir(&repo).unwrap();
    let trace = root.join("git.jsonl");
    let command = |bin: &str, args: &[&str]| {
        let mut cmd = Command::new(bin);
        cmd.current_dir(&repo)
            .args(args)
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", &root)
            .env("VEPO_DATA_DIR", root.join("data"))
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("GIT_ALLOW_PROTOCOL", "")
            .env("GIT_TRACE2_EVENT", &trace);
        cmd
    };
    let run = |bin: &str, args: &[&str], input: &str| {
        let mut child = command(bin, args)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        child
            .stdin
            .take()
            .unwrap()
            .write_all(input.as_bytes())
            .unwrap();
        let out = child.wait_with_output().unwrap();
        assert!(out.status.success(), "{bin} {args:?}: {out:?}");
        String::from_utf8(out.stdout).unwrap()
    };
    let git = |args: &[&str]| run("git", args, "").trim().to_owned();
    let cli = |args: &[&str]| run(VEPO, args, "");
    let status = || serde_json::from_str::<Value>(&cli(&["status", "--json"])).unwrap();
    let mcp = |args: Value| {
        let rpc = json!({"jsonrpc":"2.0","id":1,"method":"tools/call",
            "params":{"name":"vepo_status","arguments":args}});
        let reply: Value = serde_json::from_str(&run(VEPO, &["mcp"], &format!("{rpc}\n"))).unwrap();
        reply["result"].clone()
    };

    git(&["init", "-qb", "main"]);
    git(&["config", "user.name", "Fixture"]);
    git(&["config", "user.email", "fixture@example.invalid"]);
    git(&["remote", "add", "origin", "."]);
    let file = repo.join("a.txt");
    fs::write(&file, "base\n").unwrap();
    git(&["add", "a.txt"]);
    git(&["commit", "-qm", "initial"]);
    git(&["checkout", "-qb", "feature"]);
    git(&["commit", "--allow-empty", "-qm", "feature"]);
    let head = git(&["rev-parse", "HEAD"]);
    git(&["update-ref", UPSTREAM, &head]);
    cli(&["init"]);
    cli(&["new", "work"]);
    cli(&[
        "edit",
        "work",
        "a.txt",
        "--replace",
        "base",
        "--with",
        "private",
    ]);
    let initial = status();
    let id = initial["deltas"][0]["id"].as_str().unwrap();
    assert_eq!(initial["deltas"][0]["target_relation"], "same");
    assert_eq!(initial["deltas"][0]["target_advanced"], false);

    // Simulate a fetch without any transport. Leave both staged and unstaged
    // changes at the very path edited by the virtual writer.
    fs::write(&file, "upstream\n").unwrap();
    git(&["add", "a.txt"]);
    let tree = git(&["write-tree"]);
    fs::write(&file, "unstaged\n").unwrap();
    for (parent, relation, ahead, note) in [
        ("HEAD", "behind", 0, "1 commit behind"),
        ("main", "diverged", 1, "diverged from"),
    ] {
        let tip = git(&["commit-tree", &tree, "-p", parent, "-m", "remote"]);
        let mut refs = String::new();
        let mut advance = || {
            git(&["update-ref", UPSTREAM, &tip]);
            refs = git(&["show-ref", "--head"]);
            tip.clone()
        };
        if relation == "behind" {
            let changed = watch_target(
                command(VEPO, &["status", "--watch-target", "--json"]),
                &initial,
                advance,
            );
            assert_eq!(changed["head"], initial["head"]);
            let delta = &changed["deltas"][0];
            assert_eq!(delta["id"], initial["deltas"][0]["id"]);
            assert_eq!(delta["target_relation"], "behind");
            assert_eq!(delta["target_advanced"], true);
        } else {
            advance();
        }
        let text = cli(&["status"]);
        assert!(text.contains(&format!("{note} {UPSTREAM}")), "{text}");
        assert!(!text.contains("vepo rebase"), "{text}");
        let report = status();
        let remote = mcp(json!({}));
        for (s, key) in [(&report, "id"), (&remote["structuredContent"], "delta_id")] {
            assert_eq!(s["head"], head);
            assert_eq!(s["target_ref"], UPSTREAM);
            assert_eq!(s["target_oid"], tip);
            let d = &s["deltas"][0];
            assert_eq!(d["name"], "work");
            assert_eq!(d[key], id);
            assert_eq!(d["base_oid"], head);
            assert_eq!(d["base_relation"], "same");
            assert_eq!(d["behind_head"], false);
            assert_eq!(d["target_relation"], relation);
            assert_eq!(d["target_commits_ahead"], ahead);
            assert_eq!(d["target_commits_behind"], 1);
            assert_eq!(d["target_advanced"], relation == "behind");
        }
        assert_eq!(report["deltas"][0]["rebase_recommended"], false);
        assert_eq!(cli(&["read", "work", "a.txt"]), "private\n");
        assert_eq!(git(&["show-ref", "--head"]), refs);
        assert_eq!(git(&["show", ":a.txt"]), "upstream");
        assert_eq!(fs::read_to_string(&file).unwrap(), "unstaged\n");
    }

    let local = "refs/heads/feature";
    let explicit: Value =
        serde_json::from_str(&cli(&["status", "--json", "--target-ref", local])).unwrap();
    for s in [
        explicit,
        mcp(json!({"target_ref":local}))["structuredContent"].clone(),
    ] {
        assert_eq!(s["target_oid"], head);
        assert_eq!(s["deltas"][0]["target_relation"], "same");
    }
    let missing = mcp(json!({"target_ref":"refs/heads/missing"}));
    assert_eq!(
        missing["structuredContent"]["deltas"][0]["target_relation"],
        "unknown"
    );
    for invalid in [json!(""), json!(1)] {
        assert_eq!(mcp(json!({"target_ref":invalid}))["isError"], true);
    }

    // The same bytes can reach local HEAD while origin/main has independent
    // work. A local match cannot justify discarding the virtual proposal.
    fs::write(&file, "private\n").unwrap();
    git(&["add", "a.txt"]);
    git(&["commit", "-qm", "match saved changes locally"]);
    let refs = git(&["show-ref", "--head"]);
    let text = cli(&["status"]);
    assert!(text.contains("match local HEAD"), "{text}");
    assert!(
        text.contains(&format!("diverged from {UPSTREAM}")),
        "{text}"
    );
    assert!(
        !text.contains("safe to") && !text.contains("vepo drop"),
        "{text}"
    );
    let landed = &status()["deltas"][0];
    assert_eq!(landed["id"], id);
    assert_eq!(landed["base_relation"], "behind");
    assert_eq!(landed["target_relation"], "diverged");
    assert_eq!(landed["target_advanced"], false);
    assert_eq!(cli(&["read", "work", "a.txt"]), "private\n");
    assert_eq!(git(&["show-ref", "--head"]), refs);

    // Keep one large operation warm while changing a different saved ref.
    // The watcher should agree with a fresh one-shot summary after a target move.
    let large = (0..500)
        .map(|i| i.to_string())
        .collect::<Vec<_>>()
        .join("-");
    cli(&["new", "stable"]);
    cli(&[
        "edit",
        "stable",
        "a.txt",
        "--replace",
        "private",
        "--with",
        &large,
    ]);
    let summary =
        || serde_json::from_str::<Value>(&cli(&["status", "--summary", "--json"])).unwrap();
    let before = summary();
    let after = watch_target(
        command(VEPO, &["status", "--summary", "--watch-target", "--json"]),
        &before,
        || {
            cli(&[
                "edit",
                "work",
                "a.txt",
                "--replace",
                "private",
                "--with",
                "revised",
            ]);
            git(&["commit", "--allow-empty", "-qm", "new local head"]);
            let next = git(&["rev-parse", "HEAD"]);
            git(&["update-ref", UPSTREAM, &next]);
            next
        },
    );
    assert_ne!(before["head"], after["head"]);
    assert_ne!(before["deltas"], after["deltas"]);
    assert_eq!(after, summary());

    // A failed network attempt can still leave all refs unchanged.
    for line in fs::read_to_string(trace).unwrap().lines() {
        let event: Value = serde_json::from_str(line).unwrap();
        if event["event"] == "cmd_name" {
            assert!(
                !matches!(event["name"].as_str(), Some("fetch" | "pull" | "ls-remote")),
                "{line}"
            );
        }
    }
}

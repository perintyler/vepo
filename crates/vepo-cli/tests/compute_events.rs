//! Live compute feedback must describe the same pinned work as the final batch.
#![cfg(unix)]
mod common;

use serde_json::{json, Value};
use std::fs;
use std::io::{BufRead, BufReader};
use std::process::{Command, Stdio};

fn normalize(mut batch: Value) -> Value {
    let fields = batch.as_object_mut().unwrap();
    fields.remove("total_wall_ms");
    fields.remove("total_cpu_ms");
    for steps in fields
        .get_mut("reports")
        .unwrap()
        .as_object_mut()
        .unwrap()
        .values_mut()
    {
        for step in steps.as_array_mut().unwrap() {
            let report = step.as_object_mut().unwrap();
            report.remove("duration_ms");
            report.remove("cpu_ms");
        }
    }
    batch
}

fn input_repo() -> tempfile::TempDir {
    common::ensure_isolated_data_dir();
    let repo = tempfile::tempdir().unwrap();
    let root = repo.path();
    fs::write(root.join("input"), "slow\n").unwrap();
    for args in [
        &["init", "-q", "-b", "main"][..],
        &["add", "input"],
        &[
            "-c",
            "user.email=test@example.org",
            "-c",
            "user.name=test",
            "commit",
            "-qm",
            "base",
        ],
    ] {
        assert!(Command::new("git")
            .current_dir(root)
            .args(args)
            .status()
            .unwrap()
            .success());
    }
    run(root, &["init"]);
    repo
}

fn vepo(root: &std::path::Path) -> Command {
    let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
    cmd.current_dir(root)
        .env_remove("VEPO_DELTA")
        .env_remove("VEPO_TASK");
    cmd
}

fn run(root: &std::path::Path, args: &[&str]) -> Vec<u8> {
    let output = vepo(root).args(args).output().unwrap();
    assert!(output.status.success(), "{args:?}: {output:?}");
    output.stdout
}

#[test]
fn failed_step_is_flushed_while_peer_waits_and_keeps_original_revision() {
    let repo = input_repo();
    let root = repo.path();
    let run = |args: &[&str]| run(root, args);
    let gate = tempfile::tempdir().unwrap();
    let release = gate.path().join("release");
    run(&["new", "slow"]);
    run(&["new", "fast"]);
    run(&[
        "edit",
        "fast",
        "input",
        "--replace",
        "slow",
        "--with",
        "fast",
    ]);
    let store = vepo_core::VepoStore::open(root).unwrap();
    let slow = store.resolve("slow").unwrap().id;
    let fast = store.resolve("fast").unwrap().id;

    // Each side waits at most ten seconds. Buffering until batch completion
    // forces the slow action to exit 99 instead of reaching its normal output.
    let script = r#"
        wait_for() {
            i=0
            until test -f "$1"; do
                i=$((i+1))
                test "$i" -le 200 || exit 99
                sleep 0.05
            done
        }
        if grep -q fast input; then
            wait_for "$GATE/started"
            echo diagnostic >&2
            exit 7
        fi
        touch "$GATE/started"
        wait_for "$GATE/release"
        cat input
    "#;
    let plan = json!({"steps": [{
        "name": "check", "inputs": {"PathPrefixes": ["input"]},
        "command": ["sh", "-ec", script], "env": {"GATE": gate.path()}, "cacheable": false
    }]});
    fs::write(root.join("plan.json"), plan.to_string()).unwrap();
    let args = [
        "compute",
        "batch",
        "slow",
        "fast",
        "--plan",
        "plan.json",
        "--jobs",
        "2",
    ];
    fs::write(&release, "").unwrap();
    let baseline: Value = serde_json::from_slice(&run(&[&args[..], &["--json"]].concat())).unwrap();
    fs::remove_file(&release).unwrap();
    fs::remove_file(gate.path().join("started")).unwrap();

    let mut child = vepo(root)
        .args(args)
        .arg("--jsonl")
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let mut lines = BufReader::new(child.stdout.take().unwrap())
        .lines()
        .map(|line| serde_json::from_str::<Value>(&line.unwrap()).unwrap());
    let first = lines.next().unwrap();
    assert_eq!(first["type"], "step");
    assert_eq!(first["label"], "fast");
    assert_eq!(first["report"]["delta_id"], fast.as_str());
    assert_eq!(first["report"]["exit_code"], 7);
    assert_eq!(first["report"]["stderr"], "diagnostic\n");

    run(&[
        "edit",
        "slow",
        "input",
        "--replace",
        "slow",
        "--with",
        "moved",
        "--expected-delta-id",
        slow.as_str(),
    ]);
    assert_ne!(store.resolve("slow").unwrap().id, slow);
    fs::write(&release, "").unwrap();
    let second = lines.next().unwrap();
    assert_eq!(second["type"], "step");
    assert_eq!(second["label"], "slow");
    assert_eq!(second["report"]["delta_id"], slow.as_str());
    assert_eq!(second["report"]["exit_code"], 0);
    assert_eq!(second["report"]["stdout"], "slow\n");
    let mut last = lines.next().unwrap();
    assert_eq!(last["type"], "complete");
    assert!(lines.next().is_none());
    assert!(child.wait().unwrap().success());
    let batch = last["batch"].take();
    assert_eq!(batch["failed_count"], 1);
    assert_eq!(batch["reports"]["fast"][0], first["report"]);
    assert_eq!(batch["reports"]["slow"][0], second["report"]);
    assert_eq!(normalize(batch), normalize(baseline));
}

#[test]
fn retained_stream_keeps_parent_through_drop_and_gc_without_blocking_publication() {
    let repo = input_repo();
    let root = repo.path();
    let gate = tempfile::tempdir().unwrap();
    let release = gate.path().join("release");
    let store = vepo_core::VepoStore::open(root).unwrap();
    run(root, &["new", "seed"]);
    let parent = store.resolve("seed").unwrap().id;
    let names = ["one", "two", "three"];
    let choices = names.map(|name| {
        json!({
            "name":name, "edits":[{"path":"input","replace":"slow","with":name}]
        })
    });
    fs::write(
        root.join("choices.json"),
        serde_json::to_vec(&choices).unwrap(),
    )
    .unwrap();
    let receipt: Value = serde_json::from_slice(&run(
        root,
        &[
            "fork",
            "seed",
            "--expected-delta-id",
            parent.as_str(),
            "--variants",
            "choices.json",
            "--retain-group",
            "--json",
        ],
    ))
    .unwrap();
    let group = receipt["group"].as_str().unwrap();
    let (_, expected) = store.load_variant_group(group).unwrap();
    assert!(store.delete_ref("seed").unwrap());

    // With one worker, hold the second action so a third choice is still
    // queued when the group disappears. Buffering the stream times out here.
    let script = r#"
        if ! mkdir "$GATE/first" 2>/dev/null; then
            touch "$GATE/waiting"
            i=0
            until test -f "$GATE/release"; do
                i=$((i+1))
                test "$i" -le 200 || exit 99
                sleep 0.05
            done
        fi
        cat input
    "#;
    let plan = json!({"steps": [{
        "name":"check","inputs":{"PathPrefixes":["input"]},
        "command":["sh","-ec",script],"env":{"GATE":gate.path()},"cacheable":false
    }]});
    fs::write(root.join("plan.json"), plan.to_string()).unwrap();

    struct Pending(std::process::Child, std::path::PathBuf);
    impl Drop for Pending {
        fn drop(&mut self) {
            let _ = fs::write(&self.1, "");
            if matches!(self.0.try_wait(), Ok(None)) {
                let _ = self.0.kill();
                let _ = self.0.wait();
            }
        }
    }
    let child = vepo(root)
        .args(["compute", "batch", "--variant-group", group])
        .args(names)
        .args(["--plan", "plan.json", "--jsonl", "--jobs", "1"])
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let mut pending = Pending(child, release);
    let mut lines = BufReader::new(pending.0.stdout.take().unwrap())
        .lines()
        .map(|line| serde_json::from_str::<Value>(&line.unwrap()).unwrap());
    let first = lines.next().unwrap();
    assert_eq!(first["type"], "step");
    let waiting = gate.path().join("waiting");
    let deadline = std::time::Instant::now() + std::time::Duration::from_secs(10);
    while !waiting.exists() {
        assert!(std::time::Instant::now() < deadline && pending.0.try_wait().unwrap().is_none());
        std::thread::sleep(std::time::Duration::from_millis(10));
    }
    // A second publisher alone would not detect a shared publication lock.
    let lock = fs::File::open(root.join(".vepo/gc.lock")).unwrap();
    lock.try_lock()
        .expect("execution held the publication lock");
    drop(lock);
    store.drop_variant_group(group).unwrap();
    assert!(store.list_refs().unwrap().is_empty());
    store.gc_prune_unreferenced(false).unwrap();
    assert_eq!(store.get_delta(&parent).unwrap().id, parent);
    fs::write(&pending.1, "").unwrap();

    let mut events: Vec<_> = std::iter::once(first).chain(lines).collect();
    assert!(pending.0.wait().unwrap().success());
    let last = events.pop().unwrap();
    assert_eq!(last["type"], "complete");
    assert_eq!(last["batch"]["failed_count"], 0);
    assert_eq!(events.len(), names.len());
    for (name, child) in expected {
        let event = events.iter().find(|e| e["label"] == name).unwrap();
        assert_eq!(event["type"], "step");
        assert_eq!(event["report"]["delta_id"], child.id.as_str());
        assert_eq!(event["report"]["stdout"], format!("{name}\n"));
        assert_eq!(last["batch"]["reports"][&name][0], event["report"]);
    }
    store.gc_prune_unreferenced(false).unwrap();
    assert!(matches!(
        store.get_delta(&parent),
        Err(vepo_core::StoreError::NotFound(_))
    ));
}

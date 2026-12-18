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

#[test]
fn failed_step_is_flushed_while_peer_waits_and_keeps_original_revision() {
    common::ensure_isolated_data_dir();
    let repo = tempfile::tempdir().unwrap();
    let root = repo.path();
    let gate = tempfile::tempdir().unwrap();
    let release = gate.path().join("release");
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
    let vepo = || {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.current_dir(root)
            .env_remove("VEPO_DELTA")
            .env_remove("VEPO_TASK");
        cmd
    };
    let run = |args: &[&str]| {
        let output = vepo().args(args).output().unwrap();
        assert!(output.status.success(), "{args:?}: {output:?}");
        output.stdout
    };
    run(&["init"]);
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

    let mut child = vepo()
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

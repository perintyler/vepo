//! Two publishers both observe a free destination. Only one may create it.
use super::{Fixture, FRESH};
use std::{fs, path::PathBuf};

const SITE: &str = "ref-create";
const FILE: &str = "src/lib.ts";

fn lose_race(f: &Fixture, cmd: &[&str]) {
    let child = f.pause_writer(cmd, SITE);
    assert_eq!(f.store().get_ref_id("kept").unwrap(), None);
    f.ok(&["new", "kept"]);
    f.ok(&["edit", "kept", FILE, "--replace", "a + b", "--with", "42"]);
    let winner = f.store().resolve("kept").unwrap().id;
    let history = f.history_ids("kept");
    let out = f.resume_writer(child, SITE);
    if cmd[0] == "slot" && out.status.success() {
        f.ok(&["slot", "remove", "kept"]);
    }
    let after = f.store().get_ref_id("kept").unwrap();
    eprintln!(
        "{cmd:?}: winner={winner}, current={after:?}, before={history:?}, after={:?}",
        f.history_ids("kept")
    );
    assert_eq!(after.as_ref(), Some(&winner));
    let by_id = f.ok(&["read", winner.as_str(), FILE]);
    assert!(by_id.contains("return 42;"));
    assert_eq!(f.ok(&["read", "kept", FILE]), by_id);
    assert_eq!(history, f.history_ids("kept"));
    assert!(!out.status.success());
    assert!(
        String::from_utf8_lossy(&out.stderr).contains("already exists"),
        "{out:?}"
    );
}

#[test]
fn new_refuses_a_concurrent_creator() {
    lose_race(&Fixture::new(), &["new", "kept"]);
}

#[test]
fn fork_refuses_a_concurrent_creator() {
    lose_race(&Fixture::new(), &["fork", "work", "kept"]);
}

#[test]
fn slot_creation_refuses_a_concurrent_creator() {
    lose_race(&Fixture::new(), &["slot", "create", "kept"]);
}

#[test]
fn slot_from_refuses_a_concurrent_creator() {
    lose_race(
        &Fixture::new(),
        &["slot", "create", "kept", "--from", "work"],
    );
}

#[test]
fn split_does_not_remove_ops_when_its_new_name_is_taken() {
    let f = Fixture::new();
    f.edit("fresh", FRESH);
    let input = f.store().resolve("work").unwrap();
    lose_race(
        &f,
        &["split", "work", "--into", "kept", "--op", &input.ops[0].key],
    );
    assert_eq!(f.store().resolve("work").unwrap().id, input.id);
    assert_eq!(f.read("fresh").unwrap(), FRESH);
}

#[test]
fn recover_does_not_replace_another_writers_rescue() {
    let f = Fixture::new();
    let ws = PathBuf::from(f.ok(&["switch", "work"]).trim());
    fs::write(ws.join("fresh"), FRESH).unwrap();
    lose_race(
        &f,
        &["workspace", "recover", "user-primary", "--as", "kept"],
    );
    assert_eq!(fs::read_to_string(ws.join("fresh")).unwrap(), FRESH);
    f.ok(&["workspace", "recover", "user-primary", "--as", "retry"]);
    assert_eq!(f.ok(&["read", "retry", "fresh"]), FRESH);
}

#[test]
fn refused_rescue_keeps_the_interrupted_switch_journal() {
    let f = Fixture::new();
    let ws = PathBuf::from(f.ok(&["switch", "work"]).trim());
    fs::write(ws.join("fresh"), FRESH).unwrap();
    f.ok(&["new", "other"]);
    let mut writer = f.pause_writer(&["switch", "other"], "workspace-commit");
    writer.kill().unwrap();
    assert!(!writer.wait().unwrap().success());
    let journal = f.repo.join(".vepo/workspaces/primary.transition.json");
    let before = fs::read(&journal).unwrap();
    lose_race(
        &f,
        &["workspace", "recover", "user-primary", "--as", "kept"],
    );
    assert_eq!(fs::read(journal).unwrap(), before);
    assert!(!f.run(&["switch", "other"]).status.success());
    assert_eq!(fs::read_to_string(ws.join("fresh")).unwrap(), FRESH);
    f.ok(&["workspace", "recover", "user-primary", "--as", "retry"]);
    assert_eq!(f.ok(&["read", "retry", "fresh"]), FRESH);
}

#[test]
fn switch_keeps_the_saved_source_and_journal_when_creation_loses() {
    let f = Fixture::new();
    let ws = PathBuf::from(f.ok(&["switch", "work"]).trim());
    fs::write(ws.join("fresh"), FRESH).unwrap();
    lose_race(&f, &["switch", "--create", "kept"]);
    let journal = f.repo.join(".vepo/workspaces/primary.transition.json");
    assert!(journal.is_file());
    assert_eq!(f.read("fresh").unwrap(), FRESH);
    assert_eq!(fs::read_to_string(ws.join("fresh")).unwrap(), FRESH);
    assert!(!f.run(&["switch", "kept"]).status.success());
    f.ok(&["workspace", "recover", "user-primary", "--as", "retry"]);
    assert_eq!(f.ok(&["read", "retry", "fresh"]), FRESH);
    assert!(!journal.exists());
}

#[test]
fn existing_switch_and_explicit_force_still_work() {
    let f = Fixture::new();
    f.edit("fresh", FRESH);
    let id = f.store().resolve("work").unwrap().id;
    let ws = PathBuf::from(f.ok(&["switch", "--create", "work"]).trim());
    assert_eq!(fs::read_to_string(ws.join("fresh")).unwrap(), FRESH);
    assert_eq!(f.store().get_ref_id("work").unwrap().as_ref(), Some(&id));
    f.ok(&["new", "kept"]);
    f.ok(&["fork", "work", "kept", "--force"]);
    assert_eq!(f.store().resolve("kept").unwrap().id, id);
    f.ok(&["new", "kept", "--force"]);
    assert!(f.store().resolve("kept").unwrap().ops.is_empty());
    assert_eq!(f.history_ids("kept").len(), 3);
}

#[test]
fn rescue_requires_absence_even_when_a_racing_fork_has_the_same_id() {
    let f = Fixture::new();
    let ws = PathBuf::from(f.ok(&["switch", "work"]).trim());
    fs::write(ws.join("fresh"), FRESH).unwrap();
    let child = f.pause_writer(
        &["workspace", "recover", "user-primary", "--as", "kept"],
        "workspace-blob",
    );
    f.ok(&["fork", "work", "kept"]);
    let history = f.history_ids("kept");
    let out = f.resume_writer(child, "workspace-blob");
    assert!(!out.status.success());
    assert_eq!(history, f.history_ids("kept"));
    assert_eq!(
        f.store().resolve("kept").unwrap().id,
        f.store().resolve("work").unwrap().id
    );
    assert_eq!(fs::read_to_string(ws.join("fresh")).unwrap(), FRESH);
}

#[test]
fn losing_a_first_switch_leaves_no_phantom_binding() {
    let f = Fixture::new();
    lose_race(&f, &["switch", "--create", "kept"]);
    assert!(f.store().get_workspace("user-primary").unwrap().is_none());
    assert!(!f
        .repo
        .join(".vepo/workspaces/primary.transition.json")
        .exists());
    let ws = PathBuf::from(f.ok(&["switch", "kept"]).trim());
    assert!(fs::read_to_string(ws.join(FILE))
        .unwrap()
        .contains("return 42;"));
}

#[test]
fn mcp_new_and_fork_require_explicit_force() {
    use serde_json::{json, Value};
    use std::{io::Write, process::Stdio};
    let f = Fixture::new();
    f.edit("fresh", FRESH);
    let mut mcp = f
        .vepo()
        .arg("mcp")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let mut stdin = mcp.stdin.take().unwrap();
    for (i, args) in [
        json!({"name":"kept"}),
        json!({"name":"kept","from":"work"}),
        json!({"name":"kept","from":"work","force":true}),
        json!({"name":"kept"}),
        json!({"name":"kept","force":true}),
    ]
    .iter()
    .enumerate()
    {
        writeln!(
            stdin,
            "{}",
            json!({"jsonrpc":"2.0","method":"tools/call","id":i,
            "params":{"name":"vepo_delta_create","arguments":args}})
        )
        .unwrap();
    }
    drop(stdin);
    let out = mcp.wait_with_output().unwrap();
    assert!(out.status.success());
    let replies = String::from_utf8(out.stdout).unwrap();
    let errors: Vec<_> = replies
        .lines()
        .map(|line| {
            let v: Value = serde_json::from_str(line).unwrap();
            assert!(v["result"].is_object(), "{v}");
            v["result"]["isError"] == true
        })
        .collect();
    assert_eq!(errors, [false, true, false, true, false], "{replies}");
    let history = f.store().list_op_log(10, Some("kept")).unwrap();
    assert_eq!(history.len(), 3);
    assert_eq!(
        history[1].new_delta_id.as_deref(),
        Some(f.store().resolve("work").unwrap().id.as_str())
    );
    assert!(f.store().resolve("kept").unwrap().ops.is_empty());
}

#[test]
fn new_receipt_identifies_creation_after_ref_and_head_advance() {
    let f = Fixture::new();
    let base = vepo_git::pin_host_head(&f.repo).unwrap().head_oid;
    let args = ["new", "created", "--json"];
    let child = f.pause_writer(&args, "new-receipt");
    let created = f.store().resolve("created").unwrap();
    f.ok(&[
        "edit",
        "created",
        FILE,
        "--replace",
        "a + b",
        "--with",
        "42",
        "--expected-delta-id",
        created.id.as_str(),
    ]);
    let newer = f.store().resolve("created").unwrap().id;
    let advance = std::process::Command::new("git")
        .current_dir(&f.repo)
        .args(["commit", "--allow-empty", "-qm", "advance HEAD"])
        .output()
        .unwrap();
    let out = f.resume_writer(child, "new-receipt");
    assert!(advance.status.success(), "{advance:?}");
    assert!(out.status.success(), "{out:?}");
    assert_ne!(vepo_git::pin_host_head(&f.repo).unwrap().head_oid, base);
    assert_eq!(created.base.git_oid, base);
    assert_ne!(newer, created.id);
    let receipt: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(
        receipt,
        serde_json::json!({
            "name": "created", "delta_id": created.id.as_str(), "base_oid": base
        })
    );

    let duplicate = f.run(&args);
    assert!(!duplicate.status.success(), "{duplicate:?}");
    assert!(duplicate.stdout.is_empty(), "{duplicate:?}");
    assert_eq!(f.store().resolve("created").unwrap().id, newer);
}

#[test]
fn edit_receipt_identifies_its_write_after_the_ref_advances() {
    let f = Fixture::new();
    let before = f.store().resolve("work").unwrap().id;
    let original = f.read(FILE).unwrap();
    let child = f.pause_writer(
        &[
            "edit",
            "work",
            FILE,
            "--replace",
            "a + b",
            "--with",
            "42",
            "--expected-delta-id",
            before.as_str(),
            "--json",
        ],
        "edit-receipt",
    );
    let written = f.store().resolve("work").unwrap().id;
    f.edit(FILE, "export const newer = true;\n");
    let newer = f.store().resolve("work").unwrap().id;
    let out = f.resume_writer(child, "edit-receipt");
    assert!(out.status.success(), "{out:?}");
    assert_ne!(written, before);
    assert_ne!(newer, written);
    let receipt: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(receipt["previous_delta_id"], before.as_str());
    assert_eq!(receipt["delta_id"], written.as_str());
    assert_eq!(
        f.ok(&["read", written.as_str(), FILE]),
        original.replace("a + b", "42")
    );
    assert_eq!(f.store().resolve("work").unwrap().id, newer);
    assert_eq!(f.read(FILE).unwrap(), "export const newer = true;\n");
}

fn variants_race(compete: impl FnOnce(&Fixture)) {
    let f = Fixture::new();
    let pin = f.store().resolve("work").unwrap().id;
    let plan = f.ctl.join("variants.json");
    fs::write(
        &plan,
        r#"[
            {"name":"first","edits":[{"path":"tool","content":"candidate one"}]},
            {"name":"second","edits":[{"path":"tool","content":"candidate two"}]}
        ]"#,
    )
    .unwrap();
    let child = f.pause_writer(
        &[
            "fork",
            "work",
            "--expected-delta-id",
            pin.as_str(),
            "--variants",
            plan.to_str().unwrap(),
            "--json",
        ],
        "fork-variants",
    );
    let state = || {
        ["work", "first", "second"]
            .map(|name| (f.store().get_ref_id(name).unwrap(), f.history_ids(name)))
    };
    let initial = state();
    assert_eq!(initial[0].0.as_ref(), Some(&pin));
    assert_eq!(initial[1], (None, Vec::new()));
    assert_eq!(initial[2], (None, Vec::new()));
    compete(&f);
    let winner = state();
    assert_ne!(winner, initial);
    let out = f.resume_writer(child, "fork-variants");
    assert!(!out.status.success(), "{out:?}");
    assert_eq!(state(), winner, "failed batch changed a ref or its history");
}

#[test]
fn variants_recheck_source_after_preparing_children() {
    variants_race(|f| {
        f.edit(FILE, "export const newer = true;\n");
    });
}

#[test]
fn variants_leave_no_first_ref_when_another_writer_claims_the_second() {
    variants_race(|f| {
        f.ok(&["new", "second"]);
    });
}

//! Git is already published when optional ref cleanup runs.
use super::Fixture;
use std::process::Command;

const SITE: &str = "land-delete";
const FILE: &str = "src/lib.ts";
const ARGS: &[&str] = &["land", "work", "--delete", "--json", "-m", "fixture"];

fn setup() -> Fixture {
    let f = Fixture::new();
    f.edit(FILE, "export const accepted = true;\n");
    f
}

fn landed(f: &Fixture) -> String {
    let out = Command::new("git")
        .current_dir(&f.repo)
        .args(["show", "HEAD:src/lib.ts"])
        .output()
        .unwrap();
    assert!(out.status.success());
    assert_eq!(out.stdout, b"export const accepted = true;\n");
    let head = Command::new("git")
        .current_dir(&f.repo)
        .args(["rev-parse", "HEAD"])
        .output()
        .unwrap();
    assert!(head.status.success());
    String::from_utf8(head.stdout).unwrap().trim().to_owned()
}

#[test]
fn unchanged_ref_is_deleted() {
    let f = setup();
    let out: serde_json::Value = serde_json::from_str(&f.ok(ARGS)).unwrap();
    assert_eq!(out["commit_oid"], landed(&f));
    assert_eq!(out["ref_deleted"], true);
    assert!(f.store().get_ref_id("work").unwrap().is_none());
    assert_eq!(
        f.store().list_op_log(1, Some("work")).unwrap()[0].action,
        "delete"
    );
}

fn changed_ref(removed: bool) {
    let f = setup();
    let child = f.pause_writer(ARGS, SITE);
    let commit = landed(&f);
    if removed {
        f.ok(&["drop", "work"]);
    } else {
        f.edit("newer", "another writer\n");
    }
    let winner = f.store().get_ref_id("work").unwrap();
    let history = f.history_ids("work");
    let out = f.resume_writer(child, SITE);
    let current = f.store().get_ref_id("work").unwrap();
    eprintln!(
        "winner={winner:?}, current={current:?}, history={history:?}, after={:?}",
        f.history_ids("work")
    );
    assert_eq!(current, winner);
    assert_eq!(f.history_ids("work"), history);
    assert!(out.status.success());
    let json: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    assert_eq!(json["commit_oid"], commit);
    assert_eq!(json["ref_deleted"], false);
    if !removed {
        assert_eq!(f.read("newer").unwrap(), "another writer\n");
        assert!(String::from_utf8_lossy(&out.stderr).contains("retained"));
    }
}

#[test]
fn a_newer_ref_is_kept() {
    changed_ref(false);
}

#[test]
fn missing_ref_is_not_reported_as_deleted() {
    changed_ref(true);
}

#[test]
fn cleanup_failure_reports_the_published_commit() {
    let f = setup();
    let history = f.history_ids("work");
    let script = r#"import sqlite3
db=sqlite3.connect('.vepo/vepo.db')
db.execute("CREATE TRIGGER refuse BEFORE DELETE ON refs BEGIN SELECT RAISE(ABORT,'fixture refusal'); END")
db.commit()"#;
    assert!(Command::new("python3")
        .current_dir(&f.repo)
        .args(["-I", "-B", "-c", script])
        .status()
        .unwrap()
        .success());
    let out = f.run(ARGS);
    let commit = landed(&f);
    let err = String::from_utf8_lossy(&out.stderr);
    eprintln!("commit={commit}, result={out:?}");
    assert!(!out.status.success());
    assert!(
        err.contains(&commit) && err.contains("fixture refusal") && err.contains("cleanup"),
        "{err}"
    );
    assert_eq!(f.history_ids("work"), history);
    assert!(f.store().get_ref_id("work").unwrap().is_some());
}

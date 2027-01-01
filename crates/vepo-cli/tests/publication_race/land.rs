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

fn git(f: &Fixture, args: &[&str]) -> String {
    let out = Command::new("git")
        .current_dir(&f.repo)
        .args(args)
        .output()
        .unwrap();
    assert!(out.status.success(), "{args:?}: {out:?}");
    String::from_utf8(out.stdout).unwrap().trim_end().to_owned()
}

#[test]
fn land_uses_raw_base_even_when_no_delta_leaf_is_read() {
    for edited in [false, true] {
        let f = Fixture::new();
        if edited {
            f.edit(FILE, "export const accepted = true;\n");
        }
        let base = git(&f, &["rev-parse", "HEAD"]);
        git(&f, &["checkout", "-qb", "overlay"]);
        std::fs::write(f.repo.join("unwanted"), "local replacement").unwrap();
        git(&f, &["add", "unwanted"]);
        git(&f, &["commit", "-qm", "overlay"]);
        git(&f, &["checkout", "-q", "main"]);
        git(&f, &["replace", "HEAD", "overlay"]);
        // This setting activates replacement lookup in the pinned gix release.
        git(&f, &["config", "core.useReplaceRefs", "false"]);

        f.ok(ARGS);
        let changed = git(
            &f,
            &["--no-replace-objects", "diff", "--name-only", &base, "HEAD"],
        );
        assert_eq!(changed, if edited { FILE } else { "" });
        assert!(!f.repo.join("unwanted").exists());
    }
}

#[test]
fn ordinary_land_refuses_same_oid_branch_switch() {
    let f = setup();
    let before = git(&f, &["rev-parse", "HEAD"]);
    let child = f.pause_writer(ARGS, "land-before-cas");
    git(&f, &["checkout", "-qb", "other"]);
    let out = f.resume_writer(child, "land-before-cas");
    assert_eq!(out.status.code(), Some(4), "{out:?}");
    assert_eq!(git(&f, &["rev-parse", "main"]), before);
    assert_eq!(git(&f, &["rev-parse", "other"]), before);
    assert!(git(&f, &["status", "--porcelain", "-uno"]).is_empty());
    assert!(f.store().get_ref_id("work").unwrap().is_some());
}

#[test]
fn ordinary_land_preserves_unrelated_index_and_worktree_edits_and_notifies_after_unlock() {
    use std::os::unix::fs::PermissionsExt;
    let f = Fixture::new();
    let path = f.repo.join("unrelated");
    std::fs::write(&path, "old").unwrap();
    git(&f, &["add", "unrelated"]);
    git(&f, &["commit", "-qm", "other file"]);
    let before = git(&f, &["rev-parse", "HEAD"]);
    f.ok(&["rebase", "work"]);
    f.edit(FILE, "export const accepted = true;\n");
    std::fs::write(&path, "staged").unwrap();
    git(&f, &["add", "unrelated"]);
    std::fs::write(&path, "unstaged").unwrap();
    let hook = f.repo.join(".git/hooks/post-merge");
    std::fs::create_dir_all(hook.parent().unwrap()).unwrap();
    std::fs::write(
        &hook,
        r#"#!/bin/sh
set -eu
test "$1" = 0
test ! -e .git/HEAD.lock
test ! -e .git/index.lock
echo hook-output
git rev-parse HEAD >.git/hook-result
exit 13
"#,
    )
    .unwrap();
    std::fs::set_permissions(&hook, std::fs::Permissions::from_mode(0o755)).unwrap();
    let out = f.run(ARGS);
    assert!(out.status.success(), "{out:?}");
    let json: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    let head = landed(&f);
    assert_eq!(json["commit_oid"], head);
    assert!(String::from_utf8_lossy(&out.stderr)
        .contains(&format!("already published Git commit {head}")));
    assert_eq!(
        std::fs::read_to_string(f.repo.join(".git/hook-result"))
            .unwrap()
            .trim(),
        head
    );
    assert_eq!(git(&f, &["rev-parse", "ORIG_HEAD"]), before);
    assert_eq!(git(&f, &["show", "HEAD:unrelated"]), "old");
    assert_eq!(git(&f, &["show", ":unrelated"]), "staged");
    assert_eq!(std::fs::read_to_string(path).unwrap(), "unstaged");
}

#[test]
fn ordinary_land_refuses_ignored_collision_even_when_it_arrives_after_selection() {
    let f = setup();
    f.edit("generated", "incoming");
    let before = git(&f, &["rev-parse", "HEAD"]);
    let child = f.pause_writer(ARGS, "land-before-cas");
    std::fs::write(f.repo.join(".git/info/exclude"), "generated\n").unwrap();
    std::fs::write(f.repo.join("generated"), "local").unwrap();
    git(&f, &["check-ignore", "generated"]);
    let out = f.resume_writer(child, "land-before-cas");
    assert_eq!(out.status.code(), Some(7), "{out:?}");
    assert_eq!(git(&f, &["rev-parse", "HEAD"]), before);
    assert_eq!(
        std::fs::read_to_string(f.repo.join("generated")).unwrap(),
        "local"
    );
    assert!(f.store().get_ref_id("work").unwrap().is_some());
}

#[test]
fn ordinary_land_preserves_ignored_descendant_of_replaced_directory() {
    let f = Fixture::new();
    f.ok(&["rm", "work", FILE]);
    f.edit("src", "replacement");
    let before = git(&f, &["rev-parse", "HEAD"]);
    let tracked = std::fs::read(f.repo.join(FILE)).unwrap();
    let child = f.pause_writer(ARGS, "land-before-cas");
    let local = f.repo.join("src/generated");
    std::fs::write(f.repo.join(".git/info/exclude"), "src/generated\n").unwrap();
    std::fs::write(&local, "local").unwrap();
    git(&f, &["check-ignore", "src/generated"]);
    let out = f.resume_writer(child, "land-before-cas");
    assert_eq!(out.status.code(), Some(7), "{out:?}");
    assert_eq!(git(&f, &["rev-parse", "HEAD"]), before);
    assert_eq!(std::fs::read(f.repo.join(FILE)).unwrap(), tracked);
    assert_eq!(std::fs::read(&local).unwrap(), b"local");
    assert!(f.store().get_ref_id("work").unwrap().is_some());

    std::fs::remove_file(local).unwrap();
    f.ok(ARGS);
    assert_eq!(std::fs::read(f.repo.join("src")).unwrap(), b"replacement");
}

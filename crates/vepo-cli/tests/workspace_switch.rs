//! `vepo switch` / `vepo workspace` (User Primary Workspace) correctness.
//!
//! One test per defect found in the 15 December 2026 product review, plus a randomized
//! sequence test. The invariant every test checks: after any switch the workspace directory
//! (tracked files, untracked files, Git index and HEAD) equals the target line's view, and the
//! previous line's unsaved work is saved into the previous line only.

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempDir;

mod common;

fn vepo_bin() -> &'static str {
    let _ = common::ensure_isolated_data_dir();
    env!("CARGO_BIN_EXE_vepo")
}

fn run(cwd: &Path, bin: &str, args: &[&str], stdin: Option<&str>) -> (i32, String, String) {
    run_env(cwd, bin, args, stdin, &[])
}

fn run_env(
    cwd: &Path,
    bin: &str,
    args: &[&str],
    stdin: Option<&str>,
    env: &[(&str, &str)],
) -> (i32, String, String) {
    let mut cmd = Command::new(bin);
    cmd.current_dir(cwd)
        .args(args)
        .envs(env.iter().copied())
        .env("GIT_AUTHOR_DATE", "2026-01-01T00:00:00Z")
        .env("GIT_COMMITTER_DATE", "2026-01-01T00:00:00Z")
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    if stdin.is_some() {
        cmd.stdin(Stdio::piped());
    }
    let mut child = cmd.spawn().expect("spawn failed");
    if let Some(data) = stdin {
        child
            .stdin
            .as_mut()
            .unwrap()
            .write_all(data.as_bytes())
            .unwrap();
    }
    let out = child.wait_with_output().unwrap();
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).to_string(),
        String::from_utf8_lossy(&out.stderr).to_string(),
    )
}

fn git(cwd: &Path, args: &[&str]) -> String {
    let (rc, out, err) = run(cwd, "git", args, None);
    assert_eq!(rc, 0, "git {args:?} failed: {err}");
    out
}

fn vepo_ok(cwd: &Path, args: &[&str]) -> String {
    let (rc, out, err) = run(cwd, vepo_bin(), args, None);
    assert_eq!(rc, 0, "vepo {args:?} failed (rc={rc}): {out} {err}");
    out
}

/// `vepo read <line> <path>`, `None` when the file is absent in that line.
fn read_line_file(repo: &Path, line: &str, path: &str) -> Option<String> {
    let (rc, out, _) = run(repo, vepo_bin(), &["read", line, path], None);
    (rc == 0).then_some(out)
}

/// Repository with `a.txt`, `b.txt`, `src/calc.py` on `main`, `.gitignore` ignoring `*.log`
/// and `target/`, and vepo initialised.
fn setup() -> TempDir {
    let dir = TempDir::new().unwrap();
    let p = dir.path();
    git(p, &["init", "-q", "-b", "main"]);
    git(p, &["config", "user.email", "vepo@test.local"]);
    git(p, &["config", "user.name", "vepo"]);
    fs::create_dir_all(p.join("src")).unwrap();
    fs::write(p.join("a.txt"), "a base\n").unwrap();
    fs::write(p.join("b.txt"), "b base\n").unwrap();
    fs::write(p.join("src/calc.py"), "def add(a, b):\n    return a + b\n").unwrap();
    fs::write(p.join(".gitignore"), "*.log\ntarget/\n").unwrap();
    git(p, &["add", "."]);
    git(p, &["commit", "-q", "-m", "init"]);
    vepo_ok(p, &["init"]);
    dir
}

fn switch(repo: &Path, target: &str) -> PathBuf {
    let out = vepo_ok(repo, &["switch", target]);
    PathBuf::from(out.trim())
}

fn status_porcelain(ws: &Path) -> String {
    git(ws, &["status", "--porcelain", "-uall"])
}

fn workspace_entry(repo: &Path) -> serde_json::Value {
    let out = vepo_ok(repo, &["workspace", "list", "--json"]);
    let list: serde_json::Value = serde_json::from_str(&out).unwrap();
    list.as_array()
        .unwrap()
        .iter()
        .find(|w| w["workspace_id"] == "user-primary")
        .cloned()
        .expect("user-primary workspace listed")
}

// Defect 1: the outgoing line's edits and untracked files stayed on disk and the next switch
// saved them into the wrong Delta.
#[test]
fn switch_resets_previous_line_and_never_mixes_lines() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    vepo_ok(p, &["new", "B"]);

    let ws = switch(p, "A");
    fs::write(ws.join("a.txt"), "a edited in A\n").unwrap();
    fs::write(ws.join("NOTES.txt"), "notes for A\n").unwrap();
    fs::create_dir_all(ws.join("newdir/deep")).unwrap();
    fs::write(ws.join("newdir/deep/x.txt"), "x for A\n").unwrap();

    let ws_b = switch(p, "B");
    assert_eq!(ws_b, ws);
    // A's work was saved into A ...
    assert_eq!(
        read_line_file(p, "A", "a.txt").as_deref(),
        Some("a edited in A\n")
    );
    assert_eq!(
        read_line_file(p, "A", "NOTES.txt").as_deref(),
        Some("notes for A\n")
    );
    assert_eq!(
        read_line_file(p, "A", "newdir/deep/x.txt").as_deref(),
        Some("x for A\n"),
        "untracked files inside new directories must be captured file by file"
    );
    // ... and is gone from the directory, which now shows B (= base).
    assert_eq!(fs::read_to_string(ws.join("a.txt")).unwrap(), "a base\n");
    assert!(
        !ws.join("NOTES.txt").exists(),
        "A's untracked file left on disk"
    );
    assert!(
        !ws.join("newdir").exists(),
        "A's untracked directory left on disk"
    );
    assert_eq!(
        status_porcelain(&ws),
        "",
        "B's view must be clean against its base"
    );

    // Work on B, switch back to A: B gets only B's edit.
    fs::write(ws.join("b.txt"), "b edited in B\n").unwrap();
    switch(p, "A");
    assert_eq!(
        read_line_file(p, "B", "b.txt").as_deref(),
        Some("b edited in B\n")
    );
    assert_eq!(read_line_file(p, "B", "a.txt").as_deref(), Some("a base\n"));
    assert_eq!(
        read_line_file(p, "B", "NOTES.txt"),
        None,
        "A's file leaked into B"
    );
    assert_eq!(read_line_file(p, "B", "newdir/deep/x.txt"), None);
    // The directory shows A again.
    assert_eq!(
        fs::read_to_string(ws.join("a.txt")).unwrap(),
        "a edited in A\n"
    );
    assert_eq!(
        fs::read_to_string(ws.join("NOTES.txt")).unwrap(),
        "notes for A\n"
    );
    assert_eq!(fs::read_to_string(ws.join("b.txt")).unwrap(), "b base\n");
}

// Defect 1 (second half of "never lost"): capture replaced the line's earlier ops with only the
// paths that changed on disk, dropping edits made with `vepo edit` that were not re-edited.
#[test]
fn switch_capture_keeps_earlier_ops_of_the_line() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    vepo_ok(p, &["new", "B"]);
    let (rc, _, err) = run(
        p,
        vepo_bin(),
        &["edit", "A", "b.txt", "--stdin"],
        Some("b via edit\n"),
    );
    assert_eq!(rc, 0, "{err}");

    let ws = switch(p, "A");
    assert_eq!(
        fs::read_to_string(ws.join("b.txt")).unwrap(),
        "b via edit\n"
    );
    fs::write(ws.join("a.txt"), "a on disk\n").unwrap();
    switch(p, "B");
    assert_eq!(
        read_line_file(p, "A", "a.txt").as_deref(),
        Some("a on disk\n")
    );
    assert_eq!(
        read_line_file(p, "A", "b.txt").as_deref(),
        Some("b via edit\n"),
        "an earlier op of A was dropped by the capture"
    );
}

// Defect 2: switching between lines with different bases never moved the workspace HEAD.
#[test]
fn switch_moves_head_index_and_tree_to_target_base() {
    let dir = setup();
    let p = dir.path();
    let main_oid = git(p, &["rev-parse", "HEAD"]).trim().to_string();
    git(p, &["checkout", "-q", "-b", "upstream"]);
    fs::write(p.join("up.txt"), "only upstream\n").unwrap();
    fs::write(p.join("a.txt"), "a upstream\n").unwrap();
    git(p, &["add", "."]);
    git(p, &["commit", "-q", "-m", "upstream"]);
    let up_oid = git(p, &["rev-parse", "HEAD"]).trim().to_string();
    git(p, &["checkout", "-q", "main"]);

    vepo_ok(p, &["new", "onmain"]);
    vepo_ok(p, &["new", "ahead", "--base", "upstream"]);

    let ws = switch(p, "onmain");
    assert_eq!(git(&ws, &["rev-parse", "HEAD"]).trim(), main_oid);
    let ws = switch(p, "ahead");
    assert_eq!(
        git(&ws, &["rev-parse", "HEAD"]).trim(),
        up_oid,
        "HEAD not moved"
    );
    assert_eq!(
        fs::read_to_string(ws.join("up.txt")).unwrap(),
        "only upstream\n"
    );
    assert_eq!(
        fs::read_to_string(ws.join("a.txt")).unwrap(),
        "a upstream\n"
    );
    assert_eq!(status_porcelain(&ws), "");
    assert_eq!(git(&ws, &["diff", "--cached", "--name-only"]), "");

    fs::write(ws.join("up.txt"), "edited on ahead\n").unwrap();
    let ws = switch(p, "onmain");
    assert_eq!(git(&ws, &["rev-parse", "HEAD"]).trim(), main_oid);
    assert!(
        !ws.join("up.txt").exists(),
        "upstream-only file left behind"
    );
    assert_eq!(fs::read_to_string(ws.join("a.txt")).unwrap(), "a base\n");
    assert_eq!(status_porcelain(&ws), "");
    assert_eq!(
        read_line_file(p, "ahead", "up.txt").as_deref(),
        Some("edited on ahead\n")
    );
    assert_eq!(read_line_file(p, "onmain", "up.txt"), None);
}

// Defect 3: the workspace was always `crashed_dirty` because its owner was the exited
// `vepo switch` process.
#[test]
fn switch_leaves_workspace_in_a_truthful_state() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    let ws = switch(p, "A");
    let w = workspace_entry(p);
    assert_eq!(w["state"], "idle_clean", "fresh switch reported as {w}");
    assert_eq!(w["pending_writes"], false);

    fs::write(ws.join("a.txt"), "unsaved\n").unwrap();
    let w = workspace_entry(p);
    assert_eq!(
        w["state"], "active",
        "dirty workspace must not be idle_clean: {w}"
    );
    assert_eq!(w["pending_writes"], true);
}

// Defect 4: every vepo command inside the workspace failed with "run `vepo init`".
#[test]
fn vepo_commands_work_inside_primary_workspace() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    let ws = switch(p, "A");
    let (rc, out, err) = run(&ws, vepo_bin(), &["status"], None);
    assert_eq!(rc, 0, "status inside workspace failed: {out} {err}");
    assert!(!err.contains("vepo init"), "{err}");
    assert!(out.contains('A'), "{out}");
    let (rc, out, err) = run(&ws.join("src"), vepo_bin(), &["read", "A", "a.txt"], None);
    assert_eq!(rc, 0, "read inside workspace subdir failed: {err}");
    assert_eq!(out, "a base\n");
    assert!(
        !ws.join(".vepo").exists(),
        "nested store created inside the workspace"
    );
}

// Defect 5: the workspace marker file showed up in `git status`.
#[test]
fn workspace_marker_is_excluded_from_git_status() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    let ws = switch(p, "A");
    assert!(ws.join(".vepo-slot-meta").is_file());
    assert_eq!(status_porcelain(&ws), "", "marker visible to git status");
}

// Defect 6: `workspace recover --as X` reported success without creating X and marked a dirty
// workspace `idle_clean`.
#[test]
fn workspace_recover_as_saves_work_into_a_new_ref() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    vepo_ok(p, &["new", "B"]);
    let ws = switch(p, "A");
    fs::write(ws.join("unique.txt"), "rescue me\n").unwrap();
    fs::write(ws.join("a.txt"), "a rescued\n").unwrap();

    // Recovering into another existing line would mix lines: refused, nothing changes.
    let (rc, _, err) = run(
        p,
        vepo_bin(),
        &["workspace", "recover", "user-primary", "--as", "B"],
        None,
    );
    assert_ne!(rc, 0, "recover into an existing other line must refuse");
    assert!(err.contains("REF_EXISTS"), "{err}");
    assert_eq!(read_line_file(p, "B", "unique.txt"), None);

    let out = vepo_ok(
        p,
        &["workspace", "recover", "user-primary", "--as", "saved"],
    );
    assert!(out.contains("saved"), "{out}");
    assert_eq!(
        read_line_file(p, "saved", "unique.txt").as_deref(),
        Some("rescue me\n")
    );
    assert_eq!(
        read_line_file(p, "saved", "a.txt").as_deref(),
        Some("a rescued\n")
    );
    assert_eq!(
        read_line_file(p, "A", "unique.txt"),
        None,
        "recovered work leaked into A"
    );
    let w = workspace_entry(p);
    assert_eq!(w["bound_ref"], "saved");
    assert_eq!(w["state"], "idle_clean");
    // The directory still holds the work, now as `saved`'s view.
    assert_eq!(
        fs::read_to_string(ws.join("unique.txt")).unwrap(),
        "rescue me\n"
    );
}

// A capture that conflicts with a concurrent change to the same line quarantines the workspace
// without touching disk; further switches refuse, and recovery only goes into a new ref.
#[test]
fn conflicting_capture_quarantines_and_recovers_into_new_ref_only() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    vepo_ok(p, &["new", "B"]);
    let ws = switch(p, "A");
    fs::write(ws.join("a.txt"), "a from workspace\n").unwrap();
    let (rc, _, err) = run(
        p,
        vepo_bin(),
        &["edit", "A", "a.txt", "--stdin"],
        Some("a from edit\n"),
    );
    assert_eq!(rc, 0, "{err}");

    let (rc, _, err) = run(p, vepo_bin(), &["switch", "B"], None);
    assert_ne!(rc, 0);
    assert!(err.contains("CONFLICT"), "{err}");
    assert_eq!(
        fs::read_to_string(ws.join("a.txt")).unwrap(),
        "a from workspace\n"
    );
    assert_eq!(
        read_line_file(p, "A", "a.txt").as_deref(),
        Some("a from edit\n")
    );

    let (rc, _, err) = run(p, vepo_bin(), &["switch", "B"], None);
    assert_ne!(rc, 0);
    assert!(err.contains("QUARANTINED"), "{err}");
    let (rc, _, err) = run(
        p,
        vepo_bin(),
        &["workspace", "recover", "user-primary"],
        None,
    );
    assert_ne!(
        rc, 0,
        "recovering a quarantined workspace into its own line must refuse"
    );
    assert!(err.contains("QUARANTINED"), "{err}");

    vepo_ok(
        p,
        &["workspace", "recover", "user-primary", "--as", "rescued"],
    );
    assert_eq!(
        read_line_file(p, "rescued", "a.txt").as_deref(),
        Some("a from workspace\n")
    );
    assert_eq!(
        read_line_file(p, "A", "a.txt").as_deref(),
        Some("a from edit\n")
    );
    switch(p, "B");
    assert_eq!(fs::read_to_string(ws.join("a.txt")).unwrap(), "a base\n");
}

// Work vepo cannot attribute (a Git-ignored file where the target line has a file) is never
// overwritten: the switch refuses before saving or changing anything.
#[test]
fn switch_refuses_to_overwrite_unattributable_ignored_file() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    vepo_ok(p, &["new", "B"]);
    let (rc, _, err) = run(
        p,
        vepo_bin(),
        &["edit", "B", "local.log", "--stdin"],
        Some("from B\n"),
    );
    assert_eq!(rc, 0, "{err}");

    let ws = switch(p, "A");
    fs::write(ws.join("local.log"), "my private log\n").unwrap();
    fs::write(ws.join("a.txt"), "a dirty\n").unwrap();
    fs::create_dir_all(ws.join("target")).unwrap();
    fs::write(ws.join("target/cache.bin"), "build cache\n").unwrap();
    let (rc, out, err) = run(p, vepo_bin(), &["switch", "B"], None);
    assert_ne!(rc, 0, "switch must refuse: {out}");
    assert!(err.contains("local.log"), "{err}");
    assert_eq!(
        fs::read_to_string(ws.join("local.log")).unwrap(),
        "my private log\n"
    );
    assert_eq!(fs::read_to_string(ws.join("a.txt")).unwrap(), "a dirty\n");
    assert_eq!(workspace_entry(p)["bound_ref"], "A");

    // Once the user moves the file away, the switch goes through and keeps ignored build caches.
    fs::remove_file(ws.join("local.log")).unwrap();
    switch(p, "B");
    assert_eq!(
        fs::read_to_string(ws.join("local.log")).unwrap(),
        "from B\n"
    );
    assert_eq!(
        fs::read_to_string(ws.join("target/cache.bin")).unwrap(),
        "build cache\n"
    );
    assert_eq!(
        read_line_file(p, "A", "a.txt").as_deref(),
        Some("a dirty\n")
    );
}

fn edit_line(repo: &Path, line: &str, path: &str, content: &str) {
    let (rc, _, err) = run(
        repo,
        vepo_bin(),
        &["edit", line, path, "--stdin"],
        Some(content),
    );
    assert_eq!(rc, 0, "vepo edit {line} {path}: {err}");
}

// Review blocker 1: a switch killed after saving the outgoing line but before the workspace
// record was updated left the record naming the outgoing line's old Delta, so the next switch
// captured the half-written directory (the target's files) into the outgoing line.
#[test]
fn interrupted_switch_never_saves_target_content_into_outgoing_line() {
    let dir = setup();
    let p = dir.path();
    for l in ["A", "B", "C"] {
        vepo_ok(p, &["new", l]);
    }
    for f in ["b1.txt", "b2.txt", "b3.txt"] {
        edit_line(p, "B", f, &format!("{f} of B\n"));
    }
    edit_line(p, "B", "a.txt", "a of B\n");
    let ws = switch(p, "A");
    fs::write(ws.join("a.txt"), "a of A\n").unwrap();
    fs::write(ws.join("NOTE.txt"), "note of A\n").unwrap();

    let (rc, out, err) = run_env(
        p,
        vepo_bin(),
        &["switch", "B"],
        None,
        &[("VEPO_TEST_ABORT_SWITCH_AFTER_WRITES", "2")],
    );
    assert_eq!(
        rc, 86,
        "the test hook must kill the switch mid-write: {out} {err}"
    );
    // A's work was saved before anything was written ...
    assert_eq!(read_line_file(p, "A", "a.txt").as_deref(), Some("a of A\n"));
    assert_eq!(
        read_line_file(p, "A", "NOTE.txt").as_deref(),
        Some("note of A\n")
    );
    // ... and the record says a transition was interrupted.
    assert_eq!(workspace_entry(p)["state"], "quarantined_dirty");

    let (rc, _, err) = run(p, vepo_bin(), &["switch", "C"], None);
    assert_ne!(rc, 0, "switch after an interrupted switch must refuse");
    assert!(
        err.contains("QUARANTINED") && err.contains("interrupted"),
        "{err}"
    );
    let (rc, _, err) = run(
        p,
        vepo_bin(),
        &["workspace", "recover", "user-primary"],
        None,
    );
    assert_ne!(rc, 0, "recovering into the outgoing line must refuse");
    assert!(err.contains("QUARANTINED"), "{err}");

    vepo_ok(
        p,
        &["workspace", "recover", "user-primary", "--as", "rescued"],
    );
    switch(p, "C");
    for f in ["b1.txt", "b2.txt", "b3.txt"] {
        assert_eq!(read_line_file(p, "A", f), None, "B's {f} reached A");
    }
    assert_eq!(read_line_file(p, "A", "a.txt").as_deref(), Some("a of A\n"));
    assert_eq!(
        read_line_file(p, "B", "NOTE.txt"),
        None,
        "A's file reached B"
    );
    assert_eq!(read_line_file(p, "B", "a.txt").as_deref(), Some("a of B\n"));
    assert_eq!(fs::read_to_string(ws.join("a.txt")).unwrap(), "a base\n");
    assert!(!ws.join("NOTE.txt").exists());
}

// Review blocker 2: `workspace list` rewrote the whole record from a copy read without the
// lock, which can put an old binding back over a concurrent switch. With the lock held (as a
// switch holds it) list must not write anything.
#[test]
fn workspace_list_does_not_rewrite_record_while_switch_holds_lock() {
    use std::os::unix::io::AsRawFd;
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    let ws = switch(p, "A");
    fs::write(ws.join("a.txt"), "dirty\n").unwrap();

    let lock = fs::OpenOptions::new()
        .read(true)
        .write(true)
        .open(p.join(".vepo/workspaces/primary.lock"))
        .unwrap();
    assert_eq!(
        unsafe { libc::flock(lock.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) },
        0
    );
    let w = workspace_entry(p);
    assert_eq!(
        w["state"], "idle_clean",
        "record rewritten under a held lock: {w}"
    );
    let (rc, _, err) = run(p, vepo_bin(), &["switch", "A"], None);
    assert_ne!(rc, 0);
    assert!(err.contains("LOCK_BUSY"), "{err}");
    unsafe { libc::flock(lock.as_raw_fd(), libc::LOCK_UN) };
    drop(lock);

    let w = workspace_entry(p);
    assert_eq!(w["state"], "active", "{w}");
    assert_eq!(w["bound_ref"], "A");
}

// Should-fix: --save-as is refused when the workspace is on a ref (it used to be ignored) and
// never merges into an existing ref.
#[test]
fn save_as_is_only_for_detached_workspaces_and_only_new_refs() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    vepo_ok(p, &["new", "B"]);
    edit_line(p, "A", "a.txt", "a of A\n");
    let ws = switch(p, "A");
    fs::write(ws.join("b.txt"), "b on A\n").unwrap();
    let (rc, _, err) = run(p, vepo_bin(), &["switch", "B", "--save-as", "X"], None);
    assert_ne!(rc, 0);
    assert!(err.contains("SAVE_AS_NOT_DETACHED"), "{err}");
    assert_eq!(fs::read_to_string(ws.join("b.txt")).unwrap(), "b on A\n");

    let out = vepo_ok(p, &["switch", "B", "--json"]);
    let _ = out;
    let a_id = {
        let out = vepo_ok(p, &["switch", "A", "--json"]);
        let v: serde_json::Value = serde_json::from_str(&out).unwrap();
        v["delta_id"].as_str().unwrap().to_string()
    };
    vepo_ok(p, &["switch", "--detached", &a_id]);
    fs::write(ws.join("detached.txt"), "detached work\n").unwrap();
    let (rc, _, err) = run(p, vepo_bin(), &["switch", "B", "--save-as", "B"], None);
    assert_ne!(rc, 0, "merging detached work into existing B must refuse");
    assert!(err.contains("REF_EXISTS"), "{err}");
    assert_eq!(read_line_file(p, "B", "detached.txt"), None);
    vepo_ok(p, &["switch", "B", "--save-as", "fresh"]);
    assert_eq!(
        read_line_file(p, "fresh", "detached.txt").as_deref(),
        Some("detached work\n")
    );
    assert_eq!(
        read_line_file(p, "fresh", "b.txt").as_deref(),
        Some("b on A\n")
    );
}

// Should-fix: a dropped or re-created ref is never silently (re)filled with the workspace's
// work, and `vepo drop` refuses while the workspace holds unsaved work for the ref.
#[test]
fn dropped_or_recreated_ref_does_not_receive_workspace_work() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    vepo_ok(p, &["new", "B"]);
    let ws = switch(p, "A");
    fs::write(ws.join("a.txt"), "unsaved for A\n").unwrap();

    let (rc, _, err) = run(p, vepo_bin(), &["drop", "A"], None);
    assert_eq!(
        rc, 7,
        "drop of the workspace's dirty line must refuse: {err}"
    );
    assert!(err.contains("DIRTY_WORKSPACE"), "{err}");
    vepo_ok(p, &["drop", "A", "--force"]);

    let (rc, _, err) = run(p, vepo_bin(), &["switch", "B"], None);
    assert_ne!(rc, 0);
    assert!(err.contains("REF_MISSING"), "{err}");
    vepo_ok(p, &["new", "A"]);
    let (rc, _, err) = run(p, vepo_bin(), &["switch", "B"], None);
    assert_ne!(rc, 0);
    assert!(err.contains("REF_REPLACED"), "{err}");
    assert_eq!(read_line_file(p, "A", "a.txt").as_deref(), Some("a base\n"));
    assert_eq!(
        fs::read_to_string(ws.join("a.txt")).unwrap(),
        "unsaved for A\n"
    );

    vepo_ok(p, &["workspace", "recover", "user-primary", "--as", "kept"]);
    assert_eq!(
        read_line_file(p, "kept", "a.txt").as_deref(),
        Some("unsaved for A\n")
    );
    switch(p, "B");
    assert_eq!(read_line_file(p, "A", "a.txt").as_deref(), Some("a base\n"));
}

// Review round 2: saving into a line that was rebased used to compose ops onto the old base,
// silently undoing the rebase. `vepo rebase` now refuses a line the workspace holds unsaved
// work for, and a line rebased under a projection is never saved into (BASE_CHANGED).
#[test]
fn rebased_line_is_never_put_back_on_its_old_base() {
    let dir = setup();
    let p = dir.path();
    vepo_ok(p, &["new", "A"]);
    vepo_ok(p, &["new", "B"]);
    edit_line(p, "A", "b.txt", "b of A\n");
    let ws = switch(p, "A");
    fs::write(ws.join("a.txt"), "unsaved for A\n").unwrap();
    fs::write(p.join("src/calc.py"), "def add(a, b):\n    return b + a\n").unwrap();
    git(p, &["commit", "-q", "-am", "main moves"]);

    // 1. Workspace on A with unsaved work: `vepo rebase A` refuses (exit 7), nothing changes.
    let (rc, _, err) = run(p, vepo_bin(), &["rebase", "A"], None);
    assert_eq!(
        rc, 7,
        "rebase under unsaved workspace work must refuse: {err}"
    );
    assert!(err.contains("DIRTY_WORKSPACE"), "{err}");
    assert_eq!(
        fs::read_to_string(ws.join("a.txt")).unwrap(),
        "unsaved for A\n"
    );

    // 2. Workspace on A and clean: the rebase is allowed. Edits made afterwards in the
    //    workspace (still projected on the old base) are never saved into the rebased A.
    git(&ws, &["checkout", "--", "a.txt"]);
    vepo_ok(p, &["rebase", "A"]);
    let m2 = git(p, &["rev-parse", "HEAD"]).trim().to_string();
    fs::write(ws.join("a.txt"), "edited on the old base\n").unwrap();
    let (rc, _, err) = run(p, vepo_bin(), &["switch", "B"], None);
    assert_ne!(rc, 0, "saving into a rebased line must refuse");
    assert!(err.contains("BASE_CHANGED"), "{err}");
    assert_eq!(workspace_entry(p)["state"], "quarantined_dirty");
    assert_eq!(read_line_file(p, "A", "a.txt").as_deref(), Some("a base\n"));
    assert_eq!(read_line_file(p, "A", "b.txt").as_deref(), Some("b of A\n"));
    assert_eq!(
        fs::read_to_string(ws.join("a.txt")).unwrap(),
        "edited on the old base\n"
    );

    // The work is recoverable, and A is still on its new base.
    vepo_ok(p, &["workspace", "recover", "user-primary", "--as", "kept"]);
    assert_eq!(
        read_line_file(p, "kept", "a.txt").as_deref(),
        Some("edited on the old base\n")
    );
    switch(p, "A");
    assert_eq!(
        git(&ws, &["rev-parse", "HEAD"]).trim(),
        m2,
        "A's rebase was undone"
    );
    assert_eq!(fs::read_to_string(ws.join("a.txt")).unwrap(), "a base\n");
    assert_eq!(fs::read_to_string(ws.join("b.txt")).unwrap(), "b of A\n");
    assert_eq!(
        fs::read_to_string(ws.join("src/calc.py")).unwrap(),
        "def add(a, b):\n    return b + a\n"
    );
}

/// Tiny deterministic PRNG (xorshift64*), so the sequence test needs no extra crates.
struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        self.0.wrapping_mul(0x2545_F491_4F6C_DD1D)
    }
    fn below(&mut self, n: usize) -> usize {
        (self.next() % n as u64) as usize
    }
}

/// One path's content in a model: `F-:<text>` regular file, `Fx:<text>` executable file,
/// `L:<target>` symlink.
type View = BTreeMap<String, String>;

fn disk_entry(ws: &Path, rel: &str) -> Option<String> {
    use std::os::unix::fs::PermissionsExt;
    let full = ws.join(rel);
    let meta = fs::symlink_metadata(&full).ok()?;
    if meta.file_type().is_symlink() {
        return Some(format!(
            "L:{}",
            fs::read_link(&full).unwrap().to_string_lossy()
        ));
    }
    if !meta.is_file() {
        return None;
    }
    let exec = meta.permissions().mode() & 0o111 != 0;
    Some(format!(
        "{}:{}",
        if exec { "Fx" } else { "F-" },
        fs::read_to_string(&full).unwrap()
    ))
}

fn disk_view(ws: &Path, paths: &BTreeSet<String>) -> View {
    paths
        .iter()
        .filter_map(|rel| disk_entry(ws, rel).map(|e| (rel.clone(), e)))
        .collect()
}

/// Remove `rel` (file, symlink or directory tree) and empty parents, as a person would.
fn remove_any(ws: &Path, rel: &str) {
    let full = ws.join(rel);
    match fs::symlink_metadata(&full) {
        Ok(m) if m.is_dir() => fs::remove_dir_all(&full).unwrap(),
        Ok(_) => fs::remove_file(&full).unwrap(),
        Err(_) => {}
    }
}

/// Make room for a file at `rel`: drop model entries that are its parent paths or live under it.
fn clear_conflicts(ws: &Path, model: &mut View, rel: &str) {
    let under = format!("{rel}/");
    let conflicting: Vec<String> = model
        .keys()
        .filter(|k| k.starts_with(&under) || rel.starts_with(&format!("{k}/")))
        .cloned()
        .collect();
    for k in conflicting {
        remove_any(ws, &k);
        model.remove(&k);
    }
    let full = ws.join(rel);
    if fs::symlink_metadata(&full).is_ok_and(|m| m.is_dir()) {
        fs::remove_dir_all(&full).unwrap();
    }
    let mut parent = Path::new(rel).parent();
    while let Some(par) = parent.filter(|x| !x.as_os_str().is_empty()) {
        let f = ws.join(par);
        if fs::symlink_metadata(&f).is_ok_and(|m| !m.is_dir()) {
            fs::remove_file(&f).unwrap();
        }
        parent = par.parent();
    }
}

/// What `vepo read` prints for a model entry.
fn read_form(entry: &str) -> String {
    entry.split_once(':').unwrap().1.to_string()
}

/// Random edits (tracked edits, deletions, new untracked files in new directories, executable
/// bits, symlinks, file <-> directory changes, Git-ignored files) and random switches across lines
/// with two different bases, some of them killed mid-write and recovered into a new line. After
/// every completed switch the directory must equal the target line's model, ignored files must be
/// untouched, and the outgoing line's saved content must equal its own model; at the end every
/// line equals its model.
#[test]
fn randomized_switch_sequences_never_lose_or_mix_work() {
    use std::os::unix::fs::PermissionsExt;
    for seed in [0x9E37_79B9_7F4A_7C15u64, 1234567, 0xDEAD_BEEF, 42] {
        let dir = setup();
        let p = dir.path();
        git(p, &["checkout", "-q", "-b", "upstream"]);
        fs::write(p.join("up.txt"), "upstream only\n").unwrap();
        fs::write(p.join("b.txt"), "b upstream\n").unwrap();
        git(p, &["add", "."]);
        git(p, &["commit", "-q", "-m", "upstream"]);
        git(p, &["checkout", "-q", "main"]);

        let base_main: View = [
            ("a.txt", "a base\n"),
            ("b.txt", "b base\n"),
            ("src/calc.py", "def add(a, b):\n    return a + b\n"),
            (".gitignore", "*.log\ntarget/\n"),
        ]
        .into_iter()
        .map(|(k, v)| (k.to_string(), format!("F-:{v}")))
        .collect();
        let mut base_up = base_main.clone();
        base_up.insert("up.txt".into(), "F-:upstream only\n".into());
        base_up.insert("b.txt".into(), "F-:b upstream\n".into());

        let mut lines: Vec<String> = vec!["l0".into(), "l1".into(), "l2".into()];
        let mut models: BTreeMap<String, View> = BTreeMap::new();
        let mut on_upstream: BTreeSet<String> = BTreeSet::new();
        vepo_ok(p, &["new", "l0"]);
        vepo_ok(p, &["new", "l1"]);
        vepo_ok(p, &["new", "l2", "--base", "upstream"]);
        models.insert("l0".into(), base_main.clone());
        models.insert("l1".into(), base_main.clone());
        models.insert("l2".into(), base_up.clone());
        on_upstream.insert("l2".into());

        let candidate_new = [
            "new1.txt",
            "dir/new2.txt",
            "dir/sub/new3.txt",
            "z.txt",
            "node",
            "node/child.txt",
        ];
        let mut known: BTreeSet<String> = base_up.keys().cloned().collect();
        known.extend(candidate_new.iter().map(|s| s.to_string()));
        known.insert("link".into());
        let ignored_paths = ["scratch.log", "target/out.bin"];
        let mut ignored: BTreeMap<String, String> = BTreeMap::new();

        let mut rng = Rng(seed);
        let mut current = "l0".to_string();
        let ws = switch(p, &current);
        let mut interrupts = 0;
        for step in 0..30 {
            let ctx = format!("seed {seed} step {step}");
            match rng.below(10) {
                0 | 1 => {
                    // write a file of the current view (or a new one; may turn a file into a
                    // directory or back)
                    let model = models.get_mut(&current).unwrap();
                    let path = if rng.below(2) == 0 {
                        let keys: Vec<_> = model
                            .iter()
                            .filter(|(k, v)| *k != ".gitignore" && v.starts_with('F'))
                            .map(|(k, _)| k.clone())
                            .collect();
                        keys[rng.below(keys.len())].clone()
                    } else {
                        candidate_new[rng.below(candidate_new.len())].to_string()
                    };
                    clear_conflicts(&ws, model, &path);
                    let text = format!("{current} {ctx}\n");
                    let full = ws.join(&path);
                    let exec = model.get(&path).is_some_and(|e| e.starts_with("Fx"));
                    remove_any(&ws, &path);
                    fs::create_dir_all(full.parent().unwrap()).unwrap();
                    fs::write(&full, &text).unwrap();
                    if exec {
                        fs::set_permissions(&full, fs::Permissions::from_mode(0o755)).unwrap();
                    }
                    model.insert(path, format!("{}:{text}", if exec { "Fx" } else { "F-" }));
                }
                2 => {
                    // delete a file of the current view
                    let model = models.get_mut(&current).unwrap();
                    let keys: Vec<_> = model
                        .keys()
                        .filter(|k| *k != ".gitignore")
                        .cloned()
                        .collect();
                    if !keys.is_empty() {
                        let path = keys[rng.below(keys.len())].clone();
                        remove_any(&ws, &path);
                        model.remove(&path);
                    }
                }
                3 => {
                    // toggle the executable bit of a regular file
                    let model = models.get_mut(&current).unwrap();
                    let keys: Vec<_> = model
                        .iter()
                        .filter(|(k, v)| *k != ".gitignore" && v.starts_with('F'))
                        .map(|(k, _)| k.clone())
                        .collect();
                    if !keys.is_empty() {
                        let path = keys[rng.below(keys.len())].clone();
                        let entry = model[&path].clone();
                        let to_exec = entry.starts_with("F-");
                        let mode = if to_exec { 0o755 } else { 0o644 };
                        fs::set_permissions(ws.join(&path), fs::Permissions::from_mode(mode))
                            .unwrap();
                        model.insert(
                            path,
                            format!(
                                "{}:{}",
                                if to_exec { "Fx" } else { "F-" },
                                read_form(&entry)
                            ),
                        );
                    }
                }
                4 => {
                    // (re)point a symlink
                    let model = models.get_mut(&current).unwrap();
                    let target = ["a.txt", "b.txt", "missing-target"][rng.below(3)];
                    clear_conflicts(&ws, model, "link");
                    remove_any(&ws, "link");
                    std::os::unix::fs::symlink(target, ws.join("link")).unwrap();
                    model.insert("link".into(), format!("L:{target}"));
                }
                5 => {
                    // a Git-ignored local file: belongs to no line and must survive switches
                    let path = ignored_paths[rng.below(ignored_paths.len())];
                    let text = format!("ignored {ctx}\n");
                    let full = ws.join(path);
                    fs::create_dir_all(full.parent().unwrap()).unwrap();
                    fs::write(&full, &text).unwrap();
                    ignored.insert(path.to_string(), text);
                }
                6 => {
                    // another line advances outside the workspace (`vepo edit`)
                    let others: Vec<String> =
                        lines.iter().filter(|l| **l != current).cloned().collect();
                    let line = others[rng.below(others.len())].clone();
                    let path = ["new1.txt", "z.txt", "dir/new2.txt"][rng.below(3)];
                    let model = models.get_mut(&line).unwrap();
                    if model.keys().any(|k| k.starts_with(&format!("{path}/")))
                        || model.get(path).is_some_and(|e| !e.starts_with("F-"))
                    {
                        continue;
                    }
                    let text = format!("{line} via edit {ctx}\n");
                    edit_line(p, &line, path, &text);
                    model.insert(path.to_string(), format!("F-:{text}"));
                }
                _ => {
                    let outgoing = current.clone();
                    let target = lines[rng.below(lines.len())].clone();
                    let interrupt = rng.below(5) == 0;
                    let abort_at = rng.below(3).to_string();
                    let env: Vec<(&str, &str)> = if interrupt {
                        vec![("VEPO_TEST_ABORT_SWITCH_AFTER_WRITES", abort_at.as_str())]
                    } else {
                        vec![]
                    };
                    let (rc, out, err) = run_env(p, vepo_bin(), &["switch", &target], None, &env);
                    // The outgoing line holds exactly its own work, whether or not the switch
                    // finished.
                    for path in &known {
                        assert_eq!(
                            read_line_file(p, &outgoing, path),
                            models[&outgoing].get(path).map(|e| read_form(e)),
                            "{ctx}: `{outgoing}` saved wrong content for {path}"
                        );
                    }
                    if rc == 86 {
                        // Killed mid-write: the workspace must refuse to switch and recover
                        // into a new line whose content is exactly what is on disk.
                        interrupts += 1;
                        let (rc2, _, err2) = run(p, vepo_bin(), &["switch", &outgoing], None);
                        assert_ne!(rc2, 0, "{ctx}: switch after interruption must refuse");
                        assert!(err2.contains("QUARANTINED"), "{ctx}: {err2}");
                        let rescued = format!("r{step}");
                        vepo_ok(
                            p,
                            &["workspace", "recover", "user-primary", "--as", &rescued],
                        );
                        let view = disk_view(&ws, &known);
                        models.insert(rescued.clone(), view);
                        if on_upstream.contains(&outgoing) {
                            on_upstream.insert(rescued.clone());
                        }
                        lines.push(rescued.clone());
                        current = rescued;
                    } else {
                        assert_eq!(rc, 0, "{ctx}: switch to {target} failed: {out} {err}");
                        current = target;
                    }
                    assert_eq!(
                        disk_view(&ws, &known),
                        models[&current],
                        "{ctx}: directory differs from `{current}`"
                    );
                    for (path, text) in &ignored {
                        assert_eq!(
                            fs::read_to_string(ws.join(path)).ok().as_ref(),
                            Some(text),
                            "{ctx}: ignored file {path} changed"
                        );
                    }
                    let upstream = on_upstream.contains(&current);
                    let expected_head = git(
                        p,
                        &["rev-parse", if upstream { "upstream" } else { "main" }],
                    );
                    assert_eq!(
                        git(&ws, &["rev-parse", "HEAD"]),
                        expected_head,
                        "{ctx}: HEAD"
                    );
                    assert_eq!(
                        git(&ws, &["diff", "--cached", "--name-only"]),
                        "",
                        "{ctx}: index"
                    );
                    let base = if upstream { &base_up } else { &base_main };
                    let dirty: BTreeSet<String> = status_porcelain(&ws)
                        .lines()
                        .map(|l| l[3..].to_string())
                        .collect();
                    let expect_dirty: BTreeSet<String> = known
                        .iter()
                        .filter(|k| base.get(*k) != models[&current].get(*k))
                        .cloned()
                        .collect();
                    assert_eq!(dirty, expect_dirty, "{ctx}: git status");
                }
            }
        }
        // Save the current line too, then check every line's stored content.
        let other = lines.iter().find(|l| **l != current).unwrap().clone();
        switch(p, &other);
        for line in &lines {
            for path in &known {
                assert_eq!(
                    read_line_file(p, line, path),
                    models[line].get(path).map(|e| read_form(e)),
                    "seed {seed}: `{line}` holds wrong content for {path}"
                );
            }
        }
        eprintln!(
            "seed {seed}: {} lines, {interrupts} interrupted switches",
            lines.len()
        );
    }
}

#[cfg(unix)]
#[test]
fn switch_reconciliation_distinguishes_link_from_file_with_identical_bytes() {
    let dir = setup();
    let repo = dir.path();
    fs::write(repo.join("kind"), b"target").unwrap();
    git(repo, &["add", "kind"]);
    git(repo, &["commit", "-qm", "add kind"]);
    vepo_ok(repo, &["new", "a"]);
    vepo_ok(repo, &["new", "b"]);
    let ws = switch(repo, "a");
    fs::remove_file(ws.join("kind")).unwrap();
    std::os::unix::fs::symlink("target", ws.join("kind")).unwrap();
    switch(repo, "b");
    assert!(ws.join("kind").symlink_metadata().unwrap().is_file());
    assert_eq!(fs::read(ws.join("kind")).unwrap(), b"target");
    switch(repo, "a");
    assert_eq!(fs::read_link(ws.join("kind")).unwrap(), Path::new("target"));
}

#[cfg(unix)]
#[test]
fn switch_reconciliation_directory_replaced_by_git_link_is_a_leaf() {
    let dir = setup();
    let repo = dir.path();
    for name in ["real", "dir"] {
        fs::create_dir(repo.join(name)).unwrap();
        fs::write(repo.join(name).join("file"), name).unwrap();
    }
    std::os::unix::fs::symlink("real", repo.join("old")).unwrap();
    git(repo, &["add", "dir", "real", "old"]);
    git(repo, &["commit", "-qm", "link and directory"]);
    vepo_ok(repo, &["new", "a"]);
    vepo_ok(repo, &["new", "b"]);
    vepo_ok(repo, &["rm", "b", "dir/file"]);
    vepo_ok(repo, &["mv", "b", "old", "dir"]);
    let ws = switch(repo, "a");
    switch(repo, "b");
    assert_eq!(fs::read_link(ws.join("dir")).unwrap(), Path::new("real"));
    switch(repo, "a");
    assert_eq!(fs::read(ws.join("dir/file")).unwrap(), b"dir");
    assert_eq!(fs::read(ws.join("real/file")).unwrap(), b"real");
}

#[cfg(unix)]
#[test]
fn switch_reconciliation_non_utf8_recovery_preserves_link_and_explains_retry() {
    use std::os::unix::ffi::OsStrExt;
    let dir = setup();
    let repo = dir.path();
    let raw = std::ffi::OsStr::from_bytes(&[0xff]);
    std::os::unix::fs::symlink(raw, repo.join("old")).unwrap();
    git(repo, &["add", "old"]);
    git(repo, &["commit", "-qm", "raw link"]);
    vepo_ok(repo, &["new", "A"]);
    vepo_ok(repo, &["new", "B"]);
    vepo_ok(repo, &["mv", "B", "old", "a"]);
    edit_line(repo, "B", "z", "after link");
    let ws = switch(repo, "A");
    let (rc, out, err) = run_env(
        repo,
        vepo_bin(),
        &["switch", "B"],
        None,
        &[("VEPO_TEST_ABORT_SWITCH_AFTER_WRITES", "2")],
    );
    assert_eq!(rc, 86, "{out} {err}");
    let args = ["workspace", "recover", "user-primary", "--as", "rescued"];
    let (rc, out, err) = run(repo, vepo_bin(), &args, None);
    assert_ne!(rc, 0, "{out} {err}");
    assert!(err.contains("Move the link itself"), "{out} {err}");
    assert_eq!(fs::read_link(ws.join("a")).unwrap(), Path::new(raw));
    let outside = tempfile::tempdir().unwrap();
    fs::rename(ws.join("a"), outside.path().join("saved")).unwrap();
    vepo_ok(repo, &args);
    assert_eq!(
        fs::read_link(outside.path().join("saved")).unwrap(),
        Path::new(raw)
    );
}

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
    let mut cmd = Command::new(bin);
    cmd.current_dir(cwd)
        .args(args)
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

type View = BTreeMap<String, String>;

fn disk_view(ws: &Path, paths: &BTreeSet<String>) -> View {
    paths
        .iter()
        .filter_map(|rel| {
            fs::read_to_string(ws.join(rel))
                .ok()
                .map(|c| (rel.clone(), c))
        })
        .collect()
}

/// Random edits (tracked edits, deletions, new untracked files in new directories) and random
/// switches across lines with two different bases. After every switch the directory must equal
/// the target line's model and every line's saved content must equal its own model.
#[test]
fn randomized_switch_sequences_never_lose_or_mix_work() {
    for seed in [0x9E37_79B9_7F4A_7C15u64, 7, 1234567, 0xDEAD_BEEF] {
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
        .map(|(k, v)| (k.to_string(), v.to_string()))
        .collect();
        let mut base_up = base_main.clone();
        base_up.insert("up.txt".into(), "upstream only\n".into());
        base_up.insert("b.txt".into(), "b upstream\n".into());

        let lines = ["l0", "l1", "l2"];
        let mut models: BTreeMap<&str, View> = BTreeMap::new();
        vepo_ok(p, &["new", "l0"]);
        vepo_ok(p, &["new", "l1"]);
        vepo_ok(p, &["new", "l2", "--base", "upstream"]);
        models.insert("l0", base_main.clone());
        models.insert("l1", base_main.clone());
        models.insert("l2", base_up.clone());

        let mut known: BTreeSet<String> = base_up.keys().cloned().collect();
        let candidate_new = ["new1.txt", "dir/new2.txt", "dir/sub/new3.txt", "z.txt"];
        known.extend(candidate_new.iter().map(|s| s.to_string()));

        let mut rng = Rng(seed);
        let mut current = "l0";
        let ws = switch(p, current);
        for step in 0..24 {
            match rng.below(6) {
                0 | 1 => {
                    // edit an existing file of the current view (or create a new one)
                    let model = models.get_mut(current).unwrap();
                    let path = if rng.below(2) == 0 && !model.is_empty() {
                        let keys: Vec<_> = model
                            .keys()
                            .filter(|k| *k != ".gitignore")
                            .cloned()
                            .collect();
                        keys[rng.below(keys.len())].clone()
                    } else {
                        candidate_new[rng.below(candidate_new.len())].to_string()
                    };
                    let content = format!("{current} step {step} seed {seed}\n");
                    let full = ws.join(&path);
                    fs::create_dir_all(full.parent().unwrap()).unwrap();
                    fs::write(&full, &content).unwrap();
                    model.insert(path, content);
                }
                2 => {
                    // delete a file of the current view
                    let model = models.get_mut(current).unwrap();
                    let keys: Vec<_> = model
                        .keys()
                        .filter(|k| *k != ".gitignore")
                        .cloned()
                        .collect();
                    if !keys.is_empty() {
                        let path = keys[rng.below(keys.len())].clone();
                        fs::remove_file(ws.join(&path)).unwrap();
                        model.remove(&path);
                    }
                }
                3 => {
                    // another line advances outside the workspace (`vepo edit`)
                    let others: Vec<&str> =
                        lines.iter().copied().filter(|l| *l != current).collect();
                    let line = others[rng.below(others.len())];
                    let path = candidate_new[rng.below(candidate_new.len())];
                    let content = format!("{line} via edit step {step} seed {seed}\n");
                    let (rc, _, err) = run(
                        p,
                        vepo_bin(),
                        &["edit", line, path, "--stdin"],
                        Some(&content),
                    );
                    assert_eq!(rc, 0, "{err}");
                    models
                        .get_mut(line)
                        .unwrap()
                        .insert(path.to_string(), content);
                }
                _ => {
                    let outgoing = current;
                    let target = lines[rng.below(lines.len())];
                    let ws2 = switch(p, target);
                    assert_eq!(ws2, ws);
                    current = target;
                    assert_eq!(
                        disk_view(&ws, &known),
                        models[current],
                        "seed {seed} step {step}: directory differs from `{current}`"
                    );
                    let expected_head = git(
                        p,
                        &[
                            "rev-parse",
                            if current == "l2" { "upstream" } else { "main" },
                        ],
                    );
                    assert_eq!(
                        git(&ws, &["rev-parse", "HEAD"]),
                        expected_head,
                        "seed {seed} step {step}: HEAD"
                    );
                    assert_eq!(
                        git(&ws, &["diff", "--cached", "--name-only"]),
                        "",
                        "seed {seed} step {step}: index"
                    );
                    let base = if current == "l2" {
                        &base_up
                    } else {
                        &base_main
                    };
                    let dirty: BTreeSet<String> = status_porcelain(&ws)
                        .lines()
                        .map(|l| l[3..].to_string())
                        .collect();
                    let expect_dirty: BTreeSet<String> = known
                        .iter()
                        .filter(|k| base.get(*k) != models[current].get(*k))
                        .cloned()
                        .collect();
                    assert_eq!(dirty, expect_dirty, "seed {seed} step {step}: git status");
                    // The outgoing line holds exactly its own work.
                    for path in &known {
                        assert_eq!(
                            read_line_file(p, outgoing, path).as_ref(),
                            models[outgoing].get(path),
                            "seed {seed} step {step}: `{outgoing}` saved wrong content for {path}"
                        );
                    }
                }
            }
        }
        // Save the current line too, then check every line's stored content.
        let other = lines.iter().find(|l| **l != current).unwrap();
        switch(p, other);
        for line in lines {
            for path in &known {
                assert_eq!(
                    read_line_file(p, line, path).as_ref(),
                    models[line].get(path),
                    "seed {seed}: `{line}` holds wrong content for {path}"
                );
            }
        }
    }
}

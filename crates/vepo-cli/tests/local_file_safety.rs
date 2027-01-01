//! vepo must never lose or commit a user's local files without consent.
//!
//! One test per defect from the 15 December 2026 product review (review B, T7-T11):
//! 1. gitignored local files in a Slot (`.env`, `build/local.env`) survive `slot remove`;
//! 2. `vepo land` previews its changes and asks before adding files that were only captured
//!    from disk;
//! 3. `vepo drop` refuses while the Delta's Slot holds unsaved work (`--force` saves it first);
//! 4. a commit made with Git inside a Slot keeps its message through `land`;
//! 5. after `vepo rebase`, the open Slot's refusal explains what reopening does to local files,
//!    and reopening keeps them.
//!
//! Every test runs in a temporary repository with its own Slot pool.

use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempDir;

mod common;

struct Fixture {
    repo: TempDir,
    pool: TempDir,
    slots: std::cell::RefCell<Vec<String>>,
    env: std::cell::RefCell<Vec<(String, String)>>,
}

impl Fixture {
    fn new() -> Self {
        Self::with_repo("build/\n.env\n", &[])
    }

    /// A repository with this `.gitignore` and these extra tracked files.
    fn with_repo(gitignore: &str, files: &[(&str, &str)]) -> Self {
        let _ = common::ensure_isolated_data_dir();
        let repo = TempDir::new().unwrap();
        let pool = TempDir::new().unwrap();
        let p = repo.path();
        git(p, &["init", "-q", "-b", "main"]);
        fs::create_dir_all(p.join("src")).unwrap();
        fs::write(
            p.join("src/calc.ts"),
            "export function add(a: number, b: number): number {\n  return a + b;\n}\n",
        )
        .unwrap();
        fs::write(p.join(".gitignore"), gitignore).unwrap();
        for (rel, body) in files {
            fs::create_dir_all(p.join(rel).parent().unwrap()).unwrap();
            fs::write(p.join(rel), body).unwrap();
        }
        git(p, &["add", "."]);
        git(p, &["commit", "-qm", "init"]);
        let f = Self {
            repo,
            pool,
            slots: Default::default(),
            env: Default::default(),
        };
        f.ok(&["init"]);
        f
    }

    fn path(&self) -> &Path {
        self.repo.path()
    }

    fn vepo_in(&self, cwd: &Path, args: &[&str], stdin: Option<&str>) -> (i32, String, String) {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.current_dir(cwd)
            .args(args)
            .env("VEPO_SKELETON_DIR", self.pool.path())
            .env("VEPO_LEASE_AUTOSAVE_SECS", "0")
            .env("VEPO_SLOT_PREWARM", "0")
            .envs(
                self.env
                    .borrow()
                    .iter()
                    .map(|(k, v)| (k.as_str(), v.as_str())),
            )
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .stdin(if stdin.is_some() {
                Stdio::piped()
            } else {
                Stdio::null()
            });
        let mut child = cmd.spawn().unwrap();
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

    fn vepo(&self, args: &[&str]) -> (i32, String, String) {
        self.vepo_in(self.path(), args, None)
    }

    fn ok(&self, args: &[&str]) -> String {
        let (rc, out, err) = self.vepo(args);
        assert_eq!(rc, 0, "vepo {args:?} failed\nstdout: {out}\nstderr: {err}");
        out
    }

    fn slot_create(&self, name: &str) -> PathBuf {
        let out = self.ok(&["slot", "create", name]);
        self.slots.borrow_mut().push(name.to_string());
        PathBuf::from(out.trim())
    }

    fn recovery_dirs(&self) -> Vec<PathBuf> {
        let mut found = Vec::new();
        for e in fs::read_dir(self.pool.path()).unwrap().flatten() {
            if e.file_name().to_string_lossy().starts_with(".recovery-") {
                found.push(e.path());
            }
        }
        found
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        for name in self.slots.borrow().iter() {
            let _ = self.vepo(&["slot", "remove", name, "--no-capture"]);
        }
    }
}

fn git(dir: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .current_dir(dir)
        .args(["-c", "user.name=t", "-c", "user.email=t@t"])
        .args(args)
        .env("GIT_CONFIG_GLOBAL", "/dev/null")
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "git {args:?}: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8_lossy(&out.stdout).trim().to_string()
}

/// T7: `slot remove` must not silently delete gitignored local files. Files that are not build
/// output or dependencies are moved to a recovery folder named in the output; build output
/// (`build/app.js`) is still dropped.
#[test]
fn slot_remove_keeps_ignored_local_files_in_a_reported_recovery_folder() {
    let f = Fixture::new();
    let slot = f.slot_create("feat");
    fs::create_dir_all(slot.join("build")).unwrap();
    fs::write(slot.join("build/local.env"), "API_KEY=local\n").unwrap();
    fs::write(slot.join("build/app.js"), "compiled\n").unwrap();
    fs::write(slot.join(".env"), "SECRET=1\n").unwrap();

    let (rc, out, err) = f.vepo(&["slot", "remove", "feat"]);
    assert_eq!(rc, 0, "{out}{err}");
    f.slots.borrow_mut().clear();

    let dirs = f.recovery_dirs();
    assert_eq!(
        dirs.len(),
        1,
        "expected one recovery folder, got {dirs:?}\n{err}"
    );
    let rec = &dirs[0];
    assert_eq!(
        fs::read_to_string(rec.join("build/local.env")).unwrap(),
        "API_KEY=local\n"
    );
    assert_eq!(fs::read_to_string(rec.join(".env")).unwrap(), "SECRET=1\n");
    assert!(
        !rec.join("build/app.js").exists(),
        "build output is disposable and must not be kept"
    );
    let shown = fs::canonicalize(rec).unwrap();
    assert!(
        err.contains(&rec.display().to_string()) || err.contains(&shown.display().to_string()),
        "the recovery folder must be reported: {err}"
    );
    assert!(
        err.contains("build/local.env") && err.contains(".env"),
        "{err}"
    );
}

/// T8: `land` lists what it will add, modify and delete, and refuses to commit files that were
/// only captured from a Slot's disk until the user confirms (`--include-new` without a
/// terminal). Files added with an explicit vepo write need no confirmation.
#[test]
fn land_previews_and_requires_consent_for_captured_new_files() {
    let f = Fixture::new();
    let slot = f.slot_create("feat");
    fs::write(
        slot.join("src/calc.ts"),
        "export function add(a: number, b: number): number {\n  return a + b;\n}\nexport const two = 2;\n",
    )
    .unwrap();
    fs::write(slot.join("TODO.md"), "scratch\n").unwrap();
    f.ok(&["slot", "remove", "feat"]);
    f.slots.borrow_mut().clear();
    let (rc, _, err) = f.vepo_in(
        f.path(),
        &["edit", "feat", "docs/explicit.md", "--stdin"],
        Some("written on purpose\n"),
    );
    assert_eq!(rc, 0, "{err}");

    let head_before = git(f.path(), &["rev-parse", "HEAD"]);
    let (rc, out, err) = f.vepo(&["land", "feat"]);
    assert_ne!(
        rc, 0,
        "land must not commit captured new files silently\n{out}{err}"
    );
    assert_eq!(git(f.path(), &["rev-parse", "HEAD"]), head_before);
    assert!(err.contains("--include-new"), "{err}");
    assert!(err.contains("TODO.md"), "{err}");
    assert!(err.lines().any(|l| l.trim() == "A TODO.md"), "{err}");
    assert!(
        err.lines().any(|l| l.trim() == "M src/calc.ts"),
        "preview must list modified files: {err}"
    );
    // The explicitly written file is in the preview but is not one that needs confirmation.
    assert!(
        err.lines().any(|l| l.trim() == "A docs/explicit.md"),
        "{err}"
    );
    let refusal = err
        .lines()
        .find(|l| l.contains("--include-new"))
        .unwrap_or_default();
    assert!(!refusal.contains("docs/explicit.md"), "{err}");

    let (rc, out, err) = f.vepo(&["land", "feat", "--include-new"]);
    assert_eq!(rc, 0, "{out}{err}");
    let files = git(f.path(), &["ls-tree", "-r", "--name-only", "HEAD"]);
    assert!(files.lines().any(|l| l == "TODO.md"), "{files}");
    assert!(files.lines().any(|l| l == "docs/explicit.md"), "{files}");
}

#[test]
fn land_consent_checks_captured_files_in_every_compose_parent() {
    let f = Fixture::new();
    let slot = f.slot_create("disk");
    fs::write(slot.join("scratch.txt"), "private").unwrap();
    fs::write(slot.join("staged.txt"), "intentional").unwrap();
    git(&slot, &["add", "staged.txt"]);
    f.ok(&["slot", "remove", "disk"]);
    f.slots.borrow_mut().clear();
    f.ok(&["new", "manual"]);
    let (rc, _, err) = f.vepo_in(
        f.path(),
        &["edit", "manual", "manual.txt", "--stdin"],
        Some("intentional"),
    );
    assert_eq!(rc, 0, "{err}");

    let before = git(f.path(), &["rev-parse", "HEAD"]);
    for (first, second, candidate) in [("manual", "disk", "right"), ("disk", "manual", "left")] {
        f.ok(&[
            "compose",
            first,
            second,
            "--as",
            candidate,
            "--fail-on-conflict",
        ]);
        let (rc, _, err) = f.vepo(&["land", candidate, "--json"]);
        assert_ne!(rc, 0, "published unconfirmed file from {candidate}");
        assert!(
            err.contains("NEW_FILES_UNCONFIRMED") && err.contains("Git: scratch.txt."),
            "{err}"
        );
        assert_eq!(git(f.path(), &["rev-parse", "HEAD"]), before);
    }
    f.ok(&["land", "right", "--include-new"]);
    assert_eq!(git(f.path(), &["show", "HEAD:scratch.txt"]), "private");
}

#[test]
fn land_consent_allows_staged_and_explicit_additions_in_nested_compositions() {
    let f = Fixture::new();
    let slot = f.slot_create("disk");
    fs::write(slot.join("staged.txt"), "staged").unwrap();
    git(&slot, &["add", "staged.txt"]);
    f.ok(&["slot", "remove", "disk"]);
    f.slots.borrow_mut().clear();
    for name in ["one", "two"] {
        f.ok(&["new", name]);
        let (rc, _, err) = f.vepo_in(f.path(), &["edit", name, name, "--stdin"], Some("explicit"));
        assert_eq!(rc, 0, "{err}");
    }
    f.ok(&[
        "compose",
        "one",
        "disk",
        "--as",
        "inner",
        "--fail-on-conflict",
    ]);
    f.ok(&[
        "compose",
        "two",
        "inner",
        "--as",
        "outer",
        "--fail-on-conflict",
    ]);
    f.ok(&["land", "outer"]);
    for name in ["one", "two", "staged.txt"] {
        assert!(f.path().join(name).is_file(), "{name}");
    }
}

/// T9: `drop` refuses while the Delta's Slot holds unsaved work; `--force` saves the Slot's work
/// into a recoverable ref, closes the Slot and drops the Delta.
#[test]
fn drop_refuses_with_unsaved_slot_work_and_force_saves_it() {
    let f = Fixture::new();
    let slot = f.slot_create("feat");
    fs::write(slot.join("WIP.md"), "unsaved work\n").unwrap();

    let (rc, out, err) = f.vepo(&["drop", "feat"]);
    assert_ne!(rc, 0, "drop must refuse\n{out}{err}");
    assert!(err.contains("WIP.md"), "{err}");
    assert!(err.contains(&slot.display().to_string()), "{err}");
    assert!(err.contains("--force"), "{err}");
    // The Delta still exists and its Slot can still be saved and removed.
    f.ok(&["diff", "feat"]);
    assert_eq!(
        fs::read_to_string(slot.join("WIP.md")).unwrap(),
        "unsaved work\n"
    );

    let (rc, out, err) = f.vepo(&["drop", "feat", "--force"]);
    assert_eq!(rc, 0, "{out}{err}");
    f.slots.borrow_mut().clear();
    let all = format!("{out}{err}");
    let start = all.find("recovered/").expect("recovered ref is reported");
    let name: String = all[start..]
        .chars()
        .take_while(|c| !c.is_whitespace() && *c != '`')
        .collect();
    assert_eq!(f.ok(&["read", &name, "WIP.md"]), "unsaved work\n");
    let (rc, _, _) = f.vepo(&["diff", "feat"]);
    assert_ne!(rc, 0, "`feat` is dropped");
    // No Slot is left bound to the dropped Delta.
    let (_, ls, _) = f.vepo(&["slot", "ls", "--json"]);
    assert!(!ls.contains("\"feat\""), "{ls}");
}

/// T10: a commit made with Git inside a Slot carries its message into the Delta and into the
/// landed commit. Several commits combine in order under the first commit's subject.
#[test]
fn git_commit_messages_made_in_a_slot_reach_the_landed_commit() {
    let f = Fixture::new();
    let slot = f.slot_create("feat");
    fs::write(
        slot.join("src/calc.ts"),
        "export function add(a: number, b: number): number {\n  return a + b;\n}\nexport function mul(a: number, b: number): number {\n  return a * b;\n}\n",
    )
    .unwrap();
    // Save the edit first, so the commit itself changes no file vepo has not seen.
    f.ok(&["slot", "sync", "feat"]);
    git(
        &slot,
        &[
            "commit",
            "-qam",
            "Add mul helper\n\nMultiplies two numbers.",
        ],
    );
    fs::write(
        slot.join("src/calc.ts"),
        "export function add(a: number, b: number): number {\n  return a + b;\n}\nexport function mul(a: number, b: number): number {\n  return a * b; // product\n}\n",
    )
    .unwrap();
    git(&slot, &["commit", "-qam", "Document mul"]);
    f.ok(&["slot", "remove", "feat"]);
    f.slots.borrow_mut().clear();

    f.ok(&["land", "feat"]);
    let msg = git(f.path(), &["log", "-1", "--format=%B"]);
    assert!(
        msg.starts_with("Add mul helper"),
        "landed message must use the Slot commit's subject: {msg}"
    );
    assert!(msg.contains("Multiplies two numbers."), "{msg}");
    assert!(msg.contains("Document mul"), "{msg}");
    assert!(!msg.contains("checkpoint"), "{msg}");
}

/// T11 (+T7): after `vepo rebase`, the open Slot refuses to sync with a message that says what
/// reopening does to local files, and reopening (remove + create) keeps the ignored `.env`.
#[test]
fn rebase_refusal_explains_reopen_and_reopen_keeps_local_files() {
    let f = Fixture::new();
    let slot = f.slot_create("feat");
    fs::write(
        slot.join("src/calc.ts"),
        "export function add(a: number, b: number): number {\n  return a + b;\n}\nexport const one = 1;\n",
    )
    .unwrap();
    f.ok(&["slot", "sync", "feat"]);
    fs::write(slot.join(".env"), "TOKEN=abc\n").unwrap();

    fs::write(f.path().join("other.txt"), "upstream\n").unwrap();
    git(f.path(), &["add", "other.txt"]);
    git(f.path(), &["commit", "-qm", "upstream"]);
    f.ok(&["rebase", "feat"]);

    let (rc, out, err) = f.vepo(&["slot", "sync", "feat"]);
    assert_ne!(rc, 0, "{out}{err}");
    assert!(err.contains("slot remove feat"), "{err}");
    assert!(err.contains("slot create feat"), "{err}");
    assert!(
        err.contains("recovery") && err.contains(".env"),
        "the refusal must say what happens to ignored local files: {err}"
    );

    f.ok(&["slot", "remove", "feat"]);
    f.slots.borrow_mut().clear();
    let dirs = f.recovery_dirs();
    assert_eq!(dirs.len(), 1, "{dirs:?}");
    assert_eq!(
        fs::read_to_string(dirs[0].join(".env")).unwrap(),
        "TOKEN=abc\n"
    );

    let slot = f.slot_create("feat");
    assert_eq!(
        fs::read_to_string(slot.join("other.txt")).unwrap(),
        "upstream\n"
    );
    assert!(fs::read_to_string(slot.join("src/calc.ts"))
        .unwrap()
        .contains("export const one = 1;"));
}

/// Review blocker: a repository that tracks `build/` (not gitignored). A new file there is the
/// user's source, not build output: it is reported as unsaved (so `drop` refuses), saved by a
/// save, and never deleted by a Slot reset.
#[test]
fn new_file_in_a_tracked_build_directory_is_source_not_output() {
    let f = Fixture::with_repo(".env\n", &[("build/ci/run.sh", "#!/bin/sh\necho run\n")]);
    let slot = f.slot_create("feat");
    fs::write(slot.join("build/ci/new.sh"), "#!/bin/sh\necho new\n").unwrap();

    let (rc, out, err) = f.vepo(&["drop", "feat"]);
    assert_ne!(rc, 0, "drop must see the unsaved file\n{out}{err}");
    assert!(err.contains("build/ci/new.sh"), "{err}");
    assert_eq!(
        fs::read_to_string(slot.join("build/ci/new.sh")).unwrap(),
        "#!/bin/sh\necho new\n"
    );

    f.ok(&["slot", "remove", "feat"]);
    f.slots.borrow_mut().clear();
    assert_eq!(
        f.ok(&["read", "feat", "build/ci/new.sh"]),
        "#!/bin/sh\necho new\n",
        "the save must keep a new file in a tracked build/ directory"
    );
}

/// If a local file cannot be moved to the recovery folder, `slot remove` fails, the Slot stays
/// open and findable with the file in place, and a retry after the cause is fixed keeps it.
#[test]
fn recovery_move_failure_keeps_the_slot_open_and_findable() {
    let f = Fixture::new();
    let flag = f.pool.path().join("fail-moves");
    f.env.borrow_mut().extend([
        ("VEPO_TEST_HOOKS".to_string(), "1".to_string()),
        (
            "VEPO_TEST_FAIL_RECOVERY_MOVE".to_string(),
            flag.display().to_string(),
        ),
    ]);
    let slot = f.slot_create("feat");
    fs::write(slot.join(".env"), "SECRET=1\n").unwrap();
    fs::write(&flag, "").unwrap();

    let (rc, out, err) = f.vepo(&["slot", "remove", "feat"]);
    assert_ne!(rc, 0, "{out}{err}");
    assert!(err.contains("still open"), "{err}");
    assert_eq!(fs::read_to_string(slot.join(".env")).unwrap(), "SECRET=1\n");
    let ls = f.ok(&["slot", "ls", "--json"]);
    assert!(ls.contains("\"feat\""), "the Slot must stay findable: {ls}");

    fs::remove_file(&flag).unwrap();
    f.ok(&["slot", "remove", "feat"]);
    f.slots.borrow_mut().clear();
    let dirs = f.recovery_dirs();
    assert_eq!(dirs.len(), 1, "{dirs:?}");
    assert_eq!(
        fs::read_to_string(dirs[0].join(".env")).unwrap(),
        "SECRET=1\n"
    );
}

/// `vepo gc` never deletes a pooled Slot that carries the dirty marker.
#[test]
fn gc_keeps_a_slot_marked_dirty() {
    let f = Fixture::new();
    let slot = f.slot_create("feat");
    f.ok(&["slot", "remove", "feat"]);
    f.slots.borrow_mut().clear();
    // Neither HEAD nor any ref is at the Slot's base any more, so gc would otherwise remove it.
    f.ok(&["drop", "feat"]);
    fs::write(f.path().join("next.txt"), "next\n").unwrap();
    git(f.path(), &["add", "next.txt"]);
    git(f.path(), &["commit", "-qm", "next"]);
    // A successfully closed owner leaves no idle checkout. Simulate an interrupted one.
    fs::create_dir_all(&slot).unwrap();
    fs::write(
        slot.join(".vepo-skeleton-ready"),
        git(f.path(), &["rev-parse", "HEAD^"]),
    )
    .unwrap();
    fs::write(slot.join(".vepo-slot-dirty"), "crashed").unwrap();
    fs::write(slot.join("only-copy.txt"), "work\n").unwrap();
    let out = f.ok(&["gc"]);
    assert!(slot.join("only-copy.txt").is_file(), "{out}");
}

#[test]
fn slot_transition_saves_edited_tracked_glob_overlay_to_recovery() {
    let f = Fixture::with_repo(
        "",
        &[
            ("vepo.toml", "sync_files = [\"config/*.txt\"]\n"),
            ("config/settings.txt", "base\n"),
        ],
    );
    fs::write(f.path().join("config/settings.txt"), "host\n").unwrap();
    let slot = f.slot_create("feat");
    let path = slot.join("config/settings.txt");
    assert_eq!(fs::read_to_string(&path).unwrap(), "host\n");
    fs::write(&path, "private\n").unwrap();
    f.ok(&["slot", "sync", "feat"]);
    f.ok(&["slot", "remove", "feat"]);
    f.slots.borrow_mut().clear();
    assert_eq!(
        f.ok(&["read", "feat", "config/settings.txt"]).trim(),
        "base"
    );
    assert_eq!(
        fs::read_to_string(f.recovery_dirs()[0].join("config/settings.txt")).unwrap(),
        "private\n"
    );
}

#[test]
fn live_slot_ignores_stay_local_across_checkpoint_and_release() {
    let f = Fixture::new();
    let slot = f.slot_create("local-rules");
    // Warm the classifier before any of the Slot-only rules exist.
    fs::write(slot.join("warm.txt"), "saved").unwrap();
    f.ok(&["lease", "checkpoint", "local-rules"]);
    fs::create_dir_all(slot.join("plans/nested")).unwrap();
    fs::write(slot.join("plans/.gitignore"), "*\n!shared.txt\n").unwrap();
    fs::write(slot.join("plans/nested/private.txt"), "private notes").unwrap();
    fs::write(slot.join("plans/shared.txt"), "shared").unwrap();
    fs::write(
        slot.join(".gitignore"),
        "build/\n.env\n/private.txt\n/src/calc.ts\n/warm.txt\n",
    )
    .unwrap();
    fs::write(slot.join("private.txt"), "root local").unwrap();
    fs::write(slot.join("src/calc.ts"), "tracked").unwrap();
    fs::write(slot.join("warm.txt"), "delta").unwrap();
    f.ok(&["lease", "checkpoint", "local-rules"]);
    let verify = || {
        for path in [
            "plans/.gitignore",
            "plans/nested/private.txt",
            "private.txt",
        ] {
            let (rc, out, err) = f.vepo(&["read", "local-rules", path]);
            assert!(
                rc != 0 && err.contains("file not found"),
                "{path} unexpectedly saved or unreadable: {out}{err}"
            );
        }
        for (path, expected) in [
            ("plans/shared.txt", "shared"),
            ("src/calc.ts", "tracked"),
            ("warm.txt", "delta"),
        ] {
            assert_eq!(f.ok(&["read", "local-rules", path]), expected);
        }
    };
    verify();
    f.ok(&["slot", "remove", "local-rules"]);
    f.slots.borrow_mut().clear();
    verify();
    let dirs = f.recovery_dirs();
    assert_eq!(dirs.len(), 1);
    for (path, expected) in [
        ("plans/nested/private.txt", "private notes"),
        ("private.txt", "root local"),
    ] {
        assert_eq!(fs::read_to_string(dirs[0].join(path)).unwrap(), expected);
    }
    assert!(dirs[0].join("plans/.gitignore").exists());
}

#[test]
fn land_consent_keeps_newline_names_distinct() {
    let f = Fixture::new();
    let slot = f.slot_create("names");
    fs::write(slot.join("other\nextra.txt"), "staged").unwrap();
    fs::write(slot.join("extra.txt"), "disk only").unwrap();
    git(&slot, &["add", "--", "other\nextra.txt"]);
    f.ok(&["slot", "remove", "names"]);
    f.slots.borrow_mut().clear();
    let (rc, _, err) = f.vepo(&["land", "names"]);
    assert_ne!(rc, 0);
    let refusal = err.split("NEW_FILES_UNCONFIRMED").nth(1).unwrap();
    assert!(refusal.contains("Git: extra.txt."), "{err}");
}

#[test]
fn land_consent_does_not_cross_a_saved_deletion() {
    let f = Fixture::new();
    let slot = f.slot_create("new-life");
    for name in ["keep", "target.txt"] {
        fs::write(slot.join(name), "staged").unwrap();
    }
    git(&slot, &["add", "keep", "target.txt"]);
    f.ok(&["lease", "checkpoint", "new-life"]);
    git(&slot, &["rm", "-f", "target.txt"]);
    f.ok(&["lease", "checkpoint", "new-life"]);
    assert_ne!(f.vepo(&["read", "new-life", "target.txt"]).0, 0);
    fs::write(slot.join("target.txt"), "new disk file").unwrap();
    f.ok(&["slot", "remove", "new-life"]);
    f.slots.borrow_mut().clear();
    let before = git(f.path(), &["rev-parse", "HEAD"]);
    let (rc, _, err) = f.vepo(&["land", "new-life"]);
    assert_ne!(rc, 0, "old staging must not authorize a different addition");
    assert!(
        err.contains("NEW_FILES_UNCONFIRMED") && err.contains("Git: target.txt."),
        "{err}"
    );
    assert_eq!(git(f.path(), &["rev-parse", "HEAD"]), before);
}

#[test]
fn slot_sync_captures_files_despite_uncommitted_host_gitignore() {
    let f = Fixture::new();
    // Simulate an uncommitted `.gitignore` edit in the primary checkout ignoring `research/`.
    let mut gi = fs::read_to_string(f.path().join(".gitignore")).unwrap_or_default();
    gi.push_str("\nresearch/\n");
    fs::write(f.path().join(".gitignore"), gi).unwrap();

    // The Slot is projected from committed HEAD (whose `.gitignore` does NOT ignore `research/`).
    let slot = f.slot_create("import-research");
    fs::create_dir_all(slot.join("research/sub")).unwrap();
    fs::write(slot.join("research/a.md"), "# A\n").unwrap();
    fs::write(slot.join("research/b.md"), "# B\n").unwrap();
    fs::write(slot.join("research/sub/c.md"), "# C\n").unwrap();

    let out = f.ok(&["slot", "sync", "import-research", "--json"]);
    let report: serde_json::Value = serde_json::from_str(&out).unwrap();
    assert_eq!(report["lifted"], 3, "expected all 3 files lifted: {report}");
    assert_eq!(
        report["artifacts_ignored"], 0,
        "uncommitted host .gitignore must not cause Slot files to be ignored: {report}"
    );

    // Independent manifest check: every path round-trips byte-for-byte via immutable reads.
    for (rel, expected) in [
        ("research/a.md", "# A\n"),
        ("research/b.md", "# B\n"),
        ("research/sub/c.md", "# C\n"),
    ] {
        let got = f.ok(&["read", "import-research", rel]);
        assert_eq!(got, expected, "mismatch on {rel}");
    }
}

#[cfg(target_os = "macos")]
#[test]
fn macos_run_fails_closed_on_no_sandbox_readonly_and_blocks_seatbelt_spoof() {
    let f = Fixture::new();
    f.ok(&["new", "sbx"]);

    // 1. `--no-sandbox` with `--readonly` must fail closed, never silently drop read-only protection.
    let (rc, _, err) = f.vepo(&[
        "run",
        "sbx",
        "--no-sandbox",
        "--readonly",
        "src/calc.ts",
        "--",
        "sh",
        "-c",
        "echo hacked > src/calc.ts",
    ]);
    assert_ne!(rc, 0, "expected --no-sandbox --readonly refusal");
    assert!(
        err.contains("--no-sandbox"),
        "expected explicit refusal message, got: {err}"
    );
    assert!(f
        .ok(&["read", "sbx", "src/calc.ts"])
        .contains("export function add"));

    // 2. A command exiting 71 and printing `sandbox_apply: Operation not permitted` must NOT be
    //    re-run unsandboxed.
    let (rc, _, _) = f.vepo(&[
        "run",
        "sbx",
        "--",
        "sh",
        "-c",
        "echo once >> spoof.txt; echo 'sandbox-exec: sandbox_apply: Operation not permitted' >&2; exit 71",
    ]);
    assert_eq!(rc, 71);
    assert_eq!(
        f.ok(&["read", "sbx", "spoof.txt"]),
        "once\n",
        "command must execute once, not retry unsandboxed"
    );
}

//! A vepo store belongs to one checkout. A linked Git worktree (`git worktree add`) of an
//! initialised checkout has no store, and commands there must say where the store is instead of
//! only "not initialized". They must not use that store silently: `new`, `land`, `status` and
//! others read `HEAD` and the files of the checkout they run in.
#![cfg(unix)]

use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempDir;

struct Fixture {
    _tmp: TempDir,
    root: PathBuf,
    main: PathBuf,
}

impl Fixture {
    /// A repository at `main` with one commit and no vepo store.
    fn new() -> Self {
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let fx = Self {
            main: root.join("main"),
            root,
            _tmp: tmp,
        };
        fs::create_dir_all(&fx.main).unwrap();
        git(&fx.main, &["init", "-q", "-b", "main"]);
        git(&fx.main, &["config", "user.email", "wt@vepo.test"]);
        git(&fx.main, &["config", "user.name", "vepo"]);
        fs::write(fx.main.join("a.txt"), "one\n").unwrap();
        git(&fx.main, &["add", "a.txt"]);
        git(&fx.main, &["commit", "-q", "-m", "one"]);
        fx
    }

    /// `git worktree add` a linked worktree of `main` on a new branch.
    fn worktree(&self, name: &str) -> PathBuf {
        let path = self.root.join(name);
        git(
            &self.main,
            &["worktree", "add", "-q", "-b", name, path.to_str().unwrap()],
        );
        path
    }

    fn vepo(&self, cwd: &Path, args: &[&str]) -> (i32, String, String) {
        let home = self.root.join("home");
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.args(args)
            .current_dir(cwd)
            .env("HOME", &home)
            .env("VEPO_DATA_DIR", home.join("vepo-data"))
            .env("VEPO_CACHE_DIR", home.join("vepo-cache"))
            .env("VEPO_SKELETON_DIR", self.root.join("skeletons"))
            .env("VEPO_INDEX_DIR", self.root.join("index"))
            .env("VEPO_LEASE_AUTOSAVE_SECS", "0")
            .stdin(Stdio::null());
        for name in [
            "VEPO_BASE",
            "VEPO_TASK",
            "VEPO_DELTA",
            "VEPO_SLOT",
            "VEPO_SLOT_DIR",
            "VEPO_LEASE_SOCK",
        ] {
            cmd.env_remove(name);
        }
        let out = cmd.output().unwrap();
        (
            out.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&out.stdout).to_string(),
            String::from_utf8_lossy(&out.stderr).to_string(),
        )
    }

    fn vepo_ok(&self, cwd: &Path, args: &[&str]) -> String {
        let (rc, out, err) = self.vepo(cwd, args);
        assert_eq!(
            rc, 0,
            "vepo {args:?} failed\nstdout:\n{out}\nstderr:\n{err}"
        );
        out
    }
}

fn git(cwd: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .args(args)
        .current_dir(cwd)
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "git {args:?} failed: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8_lossy(&out.stdout).trim().to_string()
}

fn plain_message(dir: &Path) -> String {
    format!(
        "Error: vepo not initialized at {} (run `vepo init`)\n",
        dir.display()
    )
}

#[test]
fn linked_worktree_of_an_initialised_checkout_names_the_store() {
    let fx = Fixture::new();
    fx.vepo_ok(&fx.main, &["init"]);
    fx.vepo_ok(&fx.main, &["new", "in-main"]);
    let wt = fx.worktree("wt");
    let main = fx.main.display().to_string();

    let (rc, out, err) = fx.vepo(&wt, &["list"]);
    assert_eq!(rc, 1, "{out}{err}");
    assert_eq!(out, "");
    assert_eq!(
        err,
        format!(
            "Error: vepo not initialized at {wt}: this is a linked Git worktree of {main}, and \
             the vepo store is in that checkout. To use that store, rerun as `vepo -C {main} \
             <command>` (commands then use that checkout's HEAD and files, not this worktree's). \
             For a separate store here that shares no Deltas with it, run `vepo init`\n",
            wt = wt.display()
        )
    );

    // Every command that needs the store says the same, from the worktree and below it, and none
    // reads or writes the main checkout's store or creates one here.
    let sub = wt.join("sub");
    fs::create_dir(&sub).unwrap();
    for (cwd, args) in [
        (&wt, &["status"][..]),
        (&wt, &["new", "from-wt"]),
        (&wt, &["diff", "in-main"]),
        (&wt, &["land", "in-main"]),
        (&wt, &["export", "in-main", "--branch", "x"]),
        (&wt, &["gc"]),
        (&sub, &["list"]),
    ] {
        let (rc, _, err) = fx.vepo(cwd, args);
        assert_ne!(rc, 0, "vepo {args:?} succeeded");
        assert!(
            err.contains(&format!("linked Git worktree of {main}"))
                && err.contains(&format!("`vepo -C {main} <command>`")),
            "vepo {args:?}: {err}"
        );
    }
    assert!(!wt.join(".vepo").join("vepo.db").exists());
    assert_eq!(git(&wt, &["rev-parse", "--abbrev-ref", "HEAD"]), "wt");

    let doctor = fx.vepo_ok(&wt, &["doctor"]);
    assert!(
        doctor.contains(&format!("linked Git worktree of {main}")),
        "{doctor}"
    );

    // `-C` reaches the main checkout's store from the worktree.
    let listed = fx.vepo_ok(&wt, &["-C", &main, "list"]);
    assert!(listed.starts_with("in-main "), "{listed}");
    assert!(!listed.contains("from-wt"), "{listed}");

    // A store of its own is separate, and ends the hint.
    fx.vepo_ok(&wt, &["init"]);
    fx.vepo_ok(&wt, &["new", "in-wt"]);
    let listed = fx.vepo_ok(&wt, &["list"]);
    assert!(
        listed.starts_with("in-wt ") && !listed.contains("in-main"),
        "{listed}"
    );
    let listed = fx.vepo_ok(&fx.main, &["list"]);
    assert!(
        listed.starts_with("in-main ") && !listed.contains("in-wt"),
        "{listed}"
    );
    let doctor = fx.vepo_ok(&wt, &["doctor"]);
    assert!(!doctor.contains("linked Git worktree"), "{doctor}");
}

/// `vepo slot create` has always initialised a store where it runs (the `--from-hook` path
/// relies on it). In a linked worktree that makes a second store, so it must say so.
#[test]
fn slot_create_in_a_linked_worktree_says_it_makes_a_separate_store() {
    let fx = Fixture::new();
    fx.vepo_ok(&fx.main, &["init"]);
    fx.vepo_ok(&fx.main, &["new", "in-main"]);
    let wt = fx.worktree("wt");

    let (rc, out, err) = fx.vepo(&wt, &["slot", "create", "task"]);
    let slot = PathBuf::from(out.trim());
    let has_tree = slot.join("a.txt").is_file();
    let listed_in_slot = fx.vepo(&slot, &["list"]);
    let (again_rc, _, again_err) = fx.vepo(&wt, &["slot", "create", "task"]);
    fx.vepo_ok(&wt, &["slot", "remove", "task"]);
    assert_eq!(rc, 0, "{err}");
    assert_eq!(
        out.lines().count(),
        1,
        "stdout is the Slot path only: {out}"
    );
    assert!(has_tree, "{out}");
    assert!(
        err.contains(&format!(
            "creating a separate vepo store in linked Git worktree {}; it shares no Deltas with the store in {}",
            wt.display(),
            fx.main.display()
        )),
        "{err}"
    );
    // The Slot belongs to the worktree's store, and the note is not repeated once it exists.
    assert_eq!(listed_in_slot.0, 0, "{}", listed_in_slot.2);
    assert!(
        listed_in_slot.1.starts_with("task "),
        "{}",
        listed_in_slot.1
    );
    assert_eq!(again_rc, 0, "{again_err}");
    assert!(!again_err.contains("separate vepo store"), "{again_err}");
    let listed = fx.vepo_ok(&fx.main, &["list"]);
    assert!(
        listed.starts_with("in-main ") && !listed.contains("task"),
        "{listed}"
    );

    // No note in a main checkout that has no store yet.
    let other = Fixture::new();
    let (rc, _, err) = other.vepo(&other.main, &["slot", "create", "task"]);
    other.vepo_ok(&other.main, &["slot", "remove", "task"]);
    assert_eq!(rc, 0, "{err}");
    assert!(!err.contains("separate vepo store"), "{err}");
}

#[test]
fn message_is_unchanged_when_no_checkout_is_initialised() {
    let fx = Fixture::new();
    let wt = fx.worktree("wt");
    for dir in [&wt, &fx.main] {
        let (rc, out, err) = fx.vepo(dir, &["list"]);
        assert_eq!((rc, out.as_str()), (1, ""), "{err}");
        assert_eq!(err, plain_message(dir));
        let doctor = fx.vepo_ok(dir, &["doctor"]);
        assert!(!doctor.contains("linked Git worktree"), "{doctor}");
    }
}

#[test]
fn main_checkout_and_its_slot_are_unaffected_by_a_linked_worktree() {
    let fx = Fixture::new();
    fx.vepo_ok(&fx.main, &["init"]);
    fx.vepo_ok(&fx.main, &["new", "line"]);
    let _wt = fx.worktree("wt");

    let listed = fx.vepo_ok(&fx.main, &["list"]);
    assert!(listed.starts_with("line "), "{listed}");
    let doctor = fx.vepo_ok(&fx.main, &["doctor"]);
    assert!(!doctor.contains("linked Git worktree"), "{doctor}");

    // A Slot finds its repository's store from inside the Slot directory.
    let created = fx.vepo_ok(&fx.main, &["slot", "create", "line"]);
    let slot = PathBuf::from(created.lines().last().unwrap().trim());
    assert!(slot.join("a.txt").is_file(), "{created}");
    let (rc, listed, err) = fx.vepo(&slot, &["list"]);
    let (status_rc, status, status_err) = fx.vepo(&slot, &["status"]);
    fx.vepo_ok(&fx.main, &["slot", "remove", "line"]);
    assert_eq!(rc, 0, "{err}");
    assert!(listed.starts_with("line "), "{listed}");
    assert_eq!(status_rc, 0, "{status_err}");
    assert!(status.contains(&fx.main.display().to_string()), "{status}");
}

#[test]
fn bare_repositories_and_odd_git_files_keep_the_plain_message() {
    let fx = Fixture::new();
    fx.vepo_ok(&fx.main, &["init"]);

    // A bare clone and a worktree of it: no checkout holds a store.
    let bare = fx.root.join("bare.git");
    git(
        &fx.root,
        &[
            "clone",
            "-q",
            "--bare",
            fx.main.to_str().unwrap(),
            "bare.git",
        ],
    );
    let bare_wt = fx.root.join("bare-wt");
    git(
        &bare,
        &[
            "worktree",
            "add",
            "-q",
            "-b",
            "bw",
            bare_wt.to_str().unwrap(),
        ],
    );
    let (rc, _, err) = fx.vepo(&bare_wt, &["list"]);
    assert_eq!(rc, 1);
    assert_eq!(err, plain_message(&bare_wt));
    let (rc, _, err) = fx.vepo(&bare, &["list"]);
    assert_eq!(rc, 1);
    assert_eq!(err, plain_message(&bare));

    // A linked worktree whose Git metadata is gone or malformed.
    for (i, text) in [
        "gitdir: /nonexistent/worktrees/x\n",
        "gitdir:\n",
        "not a git file\n",
        "",
    ]
    .iter()
    .enumerate()
    {
        let odd = fx.root.join(format!("odd-{i}"));
        fs::create_dir(&odd).unwrap();
        fs::write(odd.join(".git"), text).unwrap();
        let (rc, _, err) = fx.vepo(&odd, &["list"]);
        assert_eq!(rc, 1, "{text:?}");
        assert_eq!(err, plain_message(&odd), "{text:?}");
    }

    // A pruned worktree: the main checkout no longer exists.
    let wt = fx.worktree("wt");
    fs::rename(&fx.main, fx.root.join("moved")).unwrap();
    let (rc, _, err) = fx.vepo(&wt, &["list"]);
    assert_eq!(rc, 1);
    assert_eq!(err, plain_message(&wt));
}

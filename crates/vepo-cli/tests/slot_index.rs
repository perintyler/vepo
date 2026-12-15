//! A Delta captures working files. Staged bytes may exist only in a Slot's Git index.
#![cfg(unix)]

use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};

struct Repo {
    home: tempfile::TempDir,
    root: PathBuf,
}

impl Repo {
    fn new() -> Self {
        let home = tempfile::tempdir().unwrap();
        let root = home.path().join("repo");
        fs::create_dir(&root).unwrap();
        let repo = Self { home, root };
        repo.git(&repo.root, &["init", "-qb", "main"]);
        fs::write(repo.root.join("tracked"), "base\n").unwrap();
        fs::write(repo.root.join(".gitignore"), ".vepo/\n").unwrap();
        repo.git(&repo.root, &["add", "."]);
        repo.git(&repo.root, &["commit", "-qm", "base"]);
        repo.run(env!("CARGO_BIN_EXE_vepo"), &repo.root, &["init"]);
        repo
    }

    fn command(&self, exe: &str, dir: &Path) -> Command {
        let mut cmd = Command::new(exe);
        for (key, _) in std::env::vars_os() {
            if key.to_string_lossy().starts_with("VEPO_")
                || key.to_string_lossy().starts_with("GIT_")
            {
                cmd.env_remove(key);
            }
        }
        cmd.current_dir(dir)
            .env("HOME", self.home.path())
            .env("VEPO_SKELETON_DIR", self.home.path().join("pool"))
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("GIT_AUTHOR_NAME", "Test")
            .env("GIT_COMMITTER_NAME", "Test")
            .env("GIT_AUTHOR_EMAIL", "test@example.invalid")
            .env("GIT_COMMITTER_EMAIL", "test@example.invalid");
        cmd
    }

    fn run(&self, exe: &str, dir: &Path, args: &[&str]) -> String {
        let out = self.command(exe, dir).args(args).output().unwrap();
        assert!(
            out.status.success(),
            "{args:?}: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8(out.stdout).unwrap().trim().to_owned()
    }

    fn git(&self, dir: &Path, args: &[&str]) -> String {
        self.run("git", dir, args)
    }

    fn slot(&self, args: &[&str]) -> String {
        self.run(
            env!("CARGO_BIN_EXE_vepo"),
            &self.root,
            &[&["slot"][..], args].concat(),
        )
    }

    fn refused(&self, slot: &Path, flags: &[&str]) -> String {
        let Output { status, stderr, .. } = self
            .command(env!("CARGO_BIN_EXE_vepo"), &self.root)
            .args(["slot", "remove", "alpha"])
            .args(flags)
            .output()
            .unwrap();
        assert!(
            !status.success(),
            "released a Slot with private index state"
        );
        assert_eq!(Path::new(&self.slot(&["path", "alpha"])), slot);
        String::from_utf8(stderr).unwrap()
    }

    fn check_beta(&self, alpha: &Path) {
        let beta = PathBuf::from(self.slot(&["create", "beta"]));
        assert_ne!(alpha, beta);
        assert_eq!(
            self.git(&beta, &["write-tree"]),
            self.git(&self.root, &["rev-parse", "HEAD^{tree}"])
        );
        assert_eq!(self.git(&beta, &["status", "--porcelain"]), "");
        self.slot(&["remove", "beta"]);
    }
}

#[test]
fn release_preserves_partial_stage_even_after_sync_and_with_drop() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    fs::write(a.join("tracked"), "staged\n").unwrap();
    repo.git(&a, &["add", "tracked"]);
    fs::write(a.join("tracked"), "working\n").unwrap();
    repo.slot(&["sync", "alpha"]);
    assert!(repo.refused(&a, &[]).contains("git diff --cached"));
    repo.refused(&a, &["--no-capture", "--drop"]);
    repo.check_beta(&a);
    assert_eq!(repo.git(&a, &["show", ":tracked"]), "staged");
    assert_eq!(fs::read_to_string(a.join("tracked")).unwrap(), "working\n");
    repo.git(&a, &["restore", "--staged", "tracked"]);
    repo.slot(&["remove", "alpha"]);
    let reopened = PathBuf::from(repo.slot(&["create", "alpha"]));
    assert_eq!(
        fs::read_to_string(reopened.join("tracked")).unwrap(),
        "working\n"
    );
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn old_pool_index_is_neither_reused_nor_erased() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    repo.slot(&["remove", "alpha"]);
    // A previous version left staged changes behind even when disk bytes matched HEAD.
    fs::write(a.join("tracked"), "only in index\n").unwrap();
    repo.git(&a, &["add", "tracked"]);
    fs::write(a.join("tracked"), "base\n").unwrap();
    repo.check_beta(&a);
    repo.run(
        env!("CARGO_BIN_EXE_vepo"),
        &repo.root,
        &["drop", "alpha", "beta"],
    );
    repo.git(&repo.root, &["commit", "--allow-empty", "-qm", "new base"]);
    repo.run(env!("CARGO_BIN_EXE_vepo"), &repo.root, &["gc"]);
    assert_eq!(repo.git(&a, &["show", ":tracked"]), "only in index");
}

#[test]
fn index_lock_and_missing_index_block_even_uncaptured_release() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    let dir = PathBuf::from(repo.git(&a, &["rev-parse", "--absolute-git-dir"]));
    let index = dir.join("index");
    let lock = dir.join("index.lock");
    fs::write(&lock, "").unwrap();
    repo.refused(&a, &["--no-capture"]);
    fs::remove_file(lock).unwrap();
    fs::rename(&index, index.with_extension("saved")).unwrap();
    repo.refused(&a, &["--no-capture"]);
    fs::rename(index.with_extension("saved"), &index).unwrap();
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn commit_inside_slot_is_still_capturable() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    repo.git(&a, &["mv", "tracked", "renamed"]);
    repo.refused(&a, &[]);
    repo.git(&a, &["commit", "-qm", "rename"]);
    repo.slot(&["remove", "alpha"]);
    let reopened = PathBuf::from(repo.slot(&["create", "alpha"]));
    assert_eq!(
        fs::read_to_string(reopened.join("renamed")).unwrap(),
        "base\n"
    );
    assert!(!reopened.join("tracked").exists());
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn caller_index_is_never_a_slot_index() {
    let repo = Repo::new();
    fs::write(repo.root.join("tracked"), "host staged").unwrap();
    repo.git(&repo.root, &["add", "tracked"]);
    fs::write(repo.root.join("tracked"), "base\n").unwrap();
    let out = repo
        .command(env!("CARGO_BIN_EXE_vepo"), &repo.root)
        .env("GIT_INDEX_FILE", repo.root.join(".git/index"))
        .args(["slot", "create", "alpha"])
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    let slot = PathBuf::from(String::from_utf8(out.stdout).unwrap().trim());
    assert_eq!(repo.git(&slot, &["show", ":tracked"]), "base");
    repo.slot(&["remove", "alpha"]);
    assert_eq!(repo.git(&repo.root, &["show", ":tracked"]), "host staged");
}

#[test]
fn index_legacy_pool_preserves_staged_bytes_on_mount_and_gc() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    repo.slot(&["remove", "alpha"]);
    let legacy = a.parent().unwrap().join("0123456789ab");
    fs::create_dir(&legacy).unwrap();
    let old = legacy.join("slot-0");
    fs::rename(a, &old).unwrap();
    fs::write(old.join("tracked"), "legacy staged").unwrap();
    repo.git(&old, &["add", "tracked"]);
    fs::write(old.join("tracked"), "base\n").unwrap();
    repo.check_beta(&old);
    repo.run(env!("CARGO_BIN_EXE_vepo"), &repo.root, &["gc"]);
    assert_eq!(repo.git(&old, &["show", ":tracked"]), "legacy staged");
    assert!(!vepo_project::cache_prune::remove_owned_pool_contents(
        legacy.parent().unwrap(),
        &|p| fs::remove_dir_all(p)
    )
    .unwrap());
    assert_eq!(repo.git(&old, &["show", ":tracked"]), "legacy staged");
}

#[test]
fn index_release_keeps_committed_delta_addition() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    fs::write(a.join("new"), "draft").unwrap();
    repo.slot(&["remove", "alpha"]);
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    fs::write(a.join("new"), "committed").unwrap();
    repo.git(&a, &["add", "new"]);
    repo.git(&a, &["commit", "-qm", "new file"]);
    repo.slot(&["remove", "alpha"]);
    assert_eq!(repo.git(&a, &["diff", "--cached", "--name-only"]), "");
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    assert_eq!(fs::read_to_string(a.join("new")).unwrap(), "committed");
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn index_private_directory_without_checkout_stays_recoverable() {
    let repo = Repo::new();
    let slot = PathBuf::from(repo.slot(&["create", "alpha"]));
    repo.slot(&["remove", "alpha"]);
    let pool = slot.parent().unwrap();
    let moved = repo.home.path().join("saved");
    fs::rename(&slot, &moved).unwrap();
    fs::write(moved.join("tracked"), "private").unwrap();
    repo.git(&moved, &["add", "tracked"]);
    assert!(!vepo_project::mac_skeleton::slot_available(&slot));
    assert!(
        !vepo_project::cache_prune::remove_owned_pool_contents(pool, &|p| fs::remove_dir_all(p))
            .unwrap()
    );
    assert_eq!(repo.git(&moved, &["show", ":tracked"]), "private");
    repo.git(&moved, &["restore", "--staged", "tracked"]);
    assert!(vepo_project::mac_skeleton::slot_available(&slot));
}

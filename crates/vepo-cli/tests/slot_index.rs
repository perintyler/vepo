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

    fn manual_slot(&self) -> PathBuf {
        let created = self
            .command(env!("CARGO_BIN_EXE_vepo"), &self.root)
            .env("VEPO_LEASE_AUTOSAVE_SECS", "0")
            .env("VEPO_LAZY_SLOT", "0")
            .args(["slot", "create", "alpha"])
            .output()
            .unwrap();
        assert!(created.status.success(), "{created:?}");
        PathBuf::from(String::from_utf8(created.stdout).unwrap().trim())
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
fn repeated_slot_sync_tracks_structural_edits_and_external_revisions() {
    use vepo_core::{OpKind, VepoStore};
    use vepo_direct::VirtualView;

    let repo = Repo::new();
    let source = |value| format!("export function value() {{ return {value}; }}\n");
    let paths: Vec<_> = (0..40).map(|i| format!("module{i}.ts")).collect();
    for path in &paths {
        fs::write(repo.root.join(path), source(0)).unwrap();
    }
    repo.git(&repo.root, &["add", "*.ts"]);
    repo.git(&repo.root, &["commit", "-qm", "modules"]);
    let base = repo.git(&repo.root, &["rev-parse", "HEAD"]);
    let slot = repo.manual_slot();
    let store = VepoStore::open(&repo.root).unwrap();
    let sync = |lifted: usize| {
        let reply: serde_json::Value =
            serde_json::from_str(&repo.slot(&["sync", "alpha", "--json"])).unwrap();
        let saved = store.resolve("alpha").unwrap();
        assert_eq!(reply["lifted"], lifted);
        assert_eq!(reply["delta_id"], saved.id.as_str());
        assert_eq!(saved.base.git_oid, base);
        saved
    };

    for path in &paths {
        fs::write(slot.join(path), source(1)).unwrap();
    }
    let first = sync(paths.len());
    assert_eq!(first.ops.len(), paths.len());
    assert!(first
        .ops
        .iter()
        .all(|op| matches!(op.op, OpKind::ReplaceDecl { .. })));
    for _ in 0..3 {
        assert_eq!(sync(0).id, first.id);
    }

    let path = slot.join(&paths[0]);
    let mtime = path.metadata().unwrap().modified().unwrap();
    fs::write(&path, source(2)).unwrap();
    fs::File::open(&path).unwrap().set_modified(mtime).unwrap();
    let rewritten = sync(1);
    assert_ne!(rewritten.id, first.id);
    assert_eq!(sync(0).id, rewritten.id);

    // Advance the saved ref without changing the Slot. A disjoint local
    // rewrite must survive the next sync alongside the externally edited file.
    repo.run(
        env!("CARGO_BIN_EXE_vepo"),
        &repo.root,
        &[
            "edit",
            "alpha",
            &paths[0],
            "--replace",
            "return 2;",
            "--with",
            "return 3;",
            "--expected-delta-id",
            rewritten.id.as_str(),
        ],
    );
    let external = store.resolve("alpha").unwrap();
    assert_eq!(fs::read_to_string(&path).unwrap(), source(2));
    fs::write(slot.join(&paths[1]), source(4)).unwrap();
    let combined = sync(1);
    assert!(combined.parents.contains(&external.id));
    assert_eq!(sync(0).id, combined.id);
    let view = VirtualView::for_delta(&repo.root, &combined, store.cas());
    for (i, path) in paths.iter().enumerate() {
        let expected = source(match i {
            0 => 3,
            1 => 4,
            _ => 1,
        });
        assert_eq!(
            view.read_file(path).unwrap().unwrap().0,
            expected.as_bytes()
        );
        assert_eq!(fs::read_to_string(slot.join(path)).unwrap(), expected);
        assert_eq!(fs::read_to_string(repo.root.join(path)).unwrap(), source(0));
    }
    assert_eq!(repo.git(&slot, &["rev-parse", "HEAD"]), base);
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn repeated_slot_sync_distinguishes_owned_tracked_and_new_ignored_paths() {
    use std::os::unix::fs::PermissionsExt;
    use vepo_core::VepoStore;
    use vepo_direct::VirtualView;

    let repo = Repo::new();
    fs::write(repo.root.join("tool"), "run\n").unwrap();
    repo.git(&repo.root, &["add", "tool"]);
    repo.git(&repo.root, &["commit", "-qm", "tool"]);
    let slot = repo.manual_slot();
    let store = VepoStore::open(&repo.root).unwrap();
    let sync = |lifted: usize| {
        let reply: serde_json::Value =
            serde_json::from_str(&repo.slot(&["sync", "alpha", "--json"])).unwrap();
        let saved = store.resolve("alpha").unwrap();
        assert_eq!(reply["lifted"], lifted, "{reply}");
        assert_eq!(reply["delta_id"], saved.id.as_str());
        saved
    };

    fs::write(slot.join("owned"), "first\n").unwrap();
    let first = sync(1);
    // A new ignore rule applies to scratch, but cannot hide a Delta addition,
    // a tracked deletion or a tracked executable-bit change.
    fs::write(
        slot.join(".gitignore"),
        ".vepo/\nowned\nscratch\ntracked\ntool\n",
    )
    .unwrap();
    fs::write(slot.join("owned"), "second\n").unwrap();
    fs::write(slot.join("scratch"), "ignored\n").unwrap();
    fs::write(slot.join("new"), "added\n").unwrap();
    fs::remove_file(slot.join("tracked")).unwrap();
    let mode =
        |bits| fs::set_permissions(slot.join("tool"), fs::Permissions::from_mode(bits)).unwrap();
    mode(0o755);
    let second = sync(5);
    assert_ne!(first.id, second.id);
    let view = VirtualView::for_delta(&repo.root, &second, store.cas());
    for (path, bytes, executable) in [
        ("owned", "second\n", false),
        ("new", "added\n", false),
        ("tool", "run\n", true),
    ] {
        assert_eq!(
            view.read_file(path).unwrap(),
            Some((bytes.as_bytes().to_vec(), executable)),
            "{path}"
        );
    }
    for path in ["tracked", "scratch"] {
        assert_eq!(view.read_file(path).unwrap(), None, "{path}");
    }
    fs::write(slot.join("scratch"), "still ignored\n").unwrap();
    assert_eq!(sync(0).id, second.id);

    // Reverting to the base removes prior operations. A recreated ignored
    // path no longer belongs to the Delta after its deletion is saved.
    fs::remove_file(slot.join("owned")).unwrap();
    fs::write(slot.join("tracked"), "base\n").unwrap();
    mode(0o644);
    let third = sync(3);
    let view = VirtualView::for_delta(&repo.root, &third, store.cas());
    assert_eq!(view.read_file("owned").unwrap(), None);
    assert_eq!(
        view.read_file("tracked").unwrap(),
        Some((b"base\n".to_vec(), false))
    );
    assert_eq!(
        view.read_file("tool").unwrap(),
        Some((b"run\n".to_vec(), false))
    );
    fs::write(slot.join("owned"), "now ignored\n").unwrap();
    assert_eq!(sync(0).id, third.id);
    repo.slot(&["remove", "alpha"]);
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
    // Only a capture job creates the old idle pool layout now.
    assert!(!a.exists());
    repo.run(
        env!("CARGO_BIN_EXE_vepo"),
        &repo.root,
        &["run", "--backend", "mac-skeleton", "alpha", "--", "true"],
    );
    assert!(a.join(".git").is_file());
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
    repo.refused(&a, &["--no-capture"]);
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
    // Only a capture job creates the old idle pool layout now.
    assert!(!a.exists());
    repo.run(
        env!("CARGO_BIN_EXE_vepo"),
        &repo.root,
        &["run", "--backend", "mac-skeleton", "alpha", "--", "true"],
    );
    assert!(a.join(".git").is_file());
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
    assert!(!a.exists());
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    assert_eq!(repo.git(&a, &["diff", "--cached", "--name-only"]), "");
    assert_eq!(fs::read_to_string(a.join("new")).unwrap(), "committed");
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn index_private_directory_without_checkout_stays_recoverable() {
    let repo = Repo::new();
    let slot = PathBuf::from(repo.slot(&["create", "alpha"]));
    repo.slot(&["remove", "alpha"]);
    // Only a capture job creates the old idle pool layout now.
    assert!(!slot.exists());
    repo.run(
        env!("CARGO_BIN_EXE_vepo"),
        &repo.root,
        &["run", "--backend", "mac-skeleton", "alpha", "--", "true"],
    );
    assert!(slot.join(".git").is_file());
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

#[test]
fn git_add_matching_worktree_releases_captures_and_stays_isolated() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    fs::write(a.join("tracked"), "staged-tracked\n").unwrap();
    fs::write(a.join("added.txt"), "staged-new\n").unwrap();
    fs::write(a.join("unstaged.txt"), "disk-only\n").unwrap();
    repo.git(&a, &["add", "tracked", "added.txt"]);

    // Without capture, staged changes are still protected unless --discard-staged is passed.
    let err = repo.refused(&a, &["--no-capture"]);
    assert!(err.contains("git diff --cached"), "stderr: {err}");
    assert!(err.contains("--discard-staged"), "stderr: {err}");

    // With capture ON, staged entries matching the working tree are captured and unstaged cleanly.
    repo.slot(&["remove", "alpha"]);

    // The next Slot reuses the warm slot cleanly with zero leaked staged entries.
    let beta = PathBuf::from(repo.slot(&["create", "beta"]));
    assert_eq!(beta, a);
    assert_eq!(
        repo.git(&beta, &["write-tree"]),
        repo.git(&repo.root, &["rev-parse", "HEAD^{tree}"])
    );
    assert_eq!(repo.git(&beta, &["diff", "--cached", "--name-only"]), "");
    assert_eq!(repo.git(&beta, &["status", "--porcelain"]), "");
    repo.slot(&["remove", "beta"]);

    // Reopening `alpha` restores all captured files (both staged and unstaged).
    let reopened = PathBuf::from(repo.slot(&["create", "alpha"]));
    assert_eq!(
        fs::read_to_string(reopened.join("tracked")).unwrap(),
        "staged-tracked\n"
    );
    assert_eq!(
        fs::read_to_string(reopened.join("added.txt")).unwrap(),
        "staged-new\n"
    );
    assert_eq!(
        fs::read_to_string(reopened.join("unstaged.txt")).unwrap(),
        "disk-only\n"
    );
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn staged_diverging_from_worktree_refuses_until_discard_staged() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));

    // 1. Staged content differs from working tree (e.g. edited after `git add` / `git add -p`).
    fs::write(a.join("tracked"), "staged-only\n").unwrap();
    repo.git(&a, &["add", "tracked"]);
    fs::write(a.join("tracked"), "working-copy\n").unwrap();
    let err = repo.refused(&a, &[]);
    assert!(err.contains("git diff --cached"), "stderr: {err}");
    assert!(err.contains("--discard-staged"), "stderr: {err}");
    assert_eq!(repo.git(&a, &["show", ":tracked"]), "staged-only");
    assert_eq!(
        fs::read_to_string(a.join("tracked")).unwrap(),
        "working-copy\n"
    );

    // 2. `git rm --cached` leaves the file on disk while deleting it in the index: also diverges.
    repo.git(&a, &["restore", "--staged", "tracked"]);
    repo.git(&a, &["rm", "--cached", "tracked"]);
    let err = repo.refused(&a, &[]);
    assert!(err.contains("git diff --cached"), "stderr: {err}");
    assert!(err.contains("--discard-staged"), "stderr: {err}");

    // 3. Index lock still blocks even when `--discard-staged` is passed.
    let git_dir = PathBuf::from(repo.git(&a, &["rev-parse", "--absolute-git-dir"]));
    let lock = git_dir.join("index.lock");
    fs::write(&lock, "").unwrap();
    repo.refused(&a, &["--discard-staged"]);
    fs::remove_file(&lock).unwrap();

    // 4. Explicit `--discard-staged` releases the Slot, captures working tree, and leaves a clean index.
    repo.slot(&["remove", "alpha", "--discard-staged"]);
    let beta = PathBuf::from(repo.slot(&["create", "beta"]));
    assert_eq!(beta, a);
    assert_eq!(
        repo.git(&beta, &["write-tree"]),
        repo.git(&repo.root, &["rev-parse", "HEAD^{tree}"])
    );
    assert_eq!(repo.git(&beta, &["status", "--porcelain"]), "");
    repo.slot(&["remove", "beta"]);

    let reopened = PathBuf::from(repo.slot(&["create", "alpha"]));
    assert_eq!(
        fs::read_to_string(reopened.join("tracked")).unwrap(),
        "working-copy\n"
    );
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn force_staged_ignored_file_refuses_before_moving_or_unstaging() {
    let repo = Repo::new();
    // Add `build/` to `.gitignore` on base so `build/out.txt` is ignored by checkpoints.
    fs::write(repo.root.join(".gitignore"), ".vepo/\nbuild/\n").unwrap();
    repo.git(&repo.root, &["add", ".gitignore"]);
    repo.git(&repo.root, &["commit", "-qm", "ignore build"]);

    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    fs::create_dir_all(a.join("build")).unwrap();
    fs::write(a.join("build/out.txt"), "artifact\n").unwrap();
    repo.git(&a, &["add", "-f", "build/out.txt"]);

    // Even though the staged blob matches disk, `build/out.txt` is ignored and not captured
    // into the Delta, so release must refuse before moving files or unstaging.
    let err = repo.refused(&a, &[]);
    assert!(err.contains("build/out.txt"), "stderr: {err}");
    assert!(err.contains("git diff --cached"), "stderr: {err}");
    assert!(err.contains("--discard-staged"), "stderr: {err}");
    assert_eq!(repo.git(&a, &["show", ":build/out.txt"]), "artifact");
    assert_eq!(
        fs::read_to_string(a.join("build/out.txt")).unwrap(),
        "artifact\n"
    );

    // Explicit `--discard-staged` releases the Slot and leaves the warm slot index clean.
    repo.slot(&["remove", "alpha", "--discard-staged"]);
    let beta = PathBuf::from(repo.slot(&["create", "beta"]));
    assert_eq!(beta, a);
    assert_eq!(
        repo.git(&beta, &["write-tree"]),
        repo.git(&repo.root, &["rev-parse", "HEAD^{tree}"])
    );
    assert_eq!(repo.git(&beta, &["status", "--porcelain"]), "");
    repo.slot(&["remove", "beta"]);
}

#[test]
fn fresh_owner_rotation_with_live_peer_and_late_descriptor() {
    use std::io::Write;
    let repo = Repo::new();
    fs::write(
        repo.root.join("vepo.toml"),
        r#"
sync_files = [".env"]
[services.fixture]
mode = "ephemeral-cmd"
cmd = "echo $$ > {dir}/ready && exec sleep 90"
env_var = "FIXTURE_DIR"
env_template = "{dir}"
"#,
    )
    .unwrap();
    fs::write(repo.root.join(".env"), "host").unwrap();
    let open = |name: &str| {
        let json: serde_json::Value =
            serde_json::from_str(&repo.slot(&["create", name, "--json"])).unwrap();
        let get = |k: &str| PathBuf::from(json["env"][k].as_str().unwrap());
        let svc = get("FIXTURE_DIR");
        for _ in 0..100 {
            if svc.join("ready").exists() {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(20));
        }
        assert!(svc.join("ready").is_file());
        (
            PathBuf::from(json["path"].as_str().unwrap()),
            get("CARGO_TARGET_DIR"),
            get("GOCACHE"),
            svc,
        )
    };
    let (a, cargo, go, first) = open("alpha");
    let (peer, _, _, peer_svc) = open("peer");
    fs::write(peer.join("tracked"), "peer").unwrap();
    fs::create_dir_all(a.join("node_modules/tool")).unwrap();
    fs::write(a.join("node_modules/tool/run"), "echo alpha").unwrap();
    assert_eq!(repo.run("sh", &a, &["node_modules/tool/run"]), "alpha");
    for cache in [&cargo, &go] {
        fs::create_dir_all(cache).unwrap();
        fs::write(cache.join("private"), "alpha").unwrap();
    }
    fs::write(a.join(".env"), "private").unwrap();
    fs::write(a.join("tracked"), "stage").unwrap();
    repo.git(&a, &["add", "tracked"]);
    fs::write(a.join("tracked"), "alpha").unwrap();
    repo.refused(&a, &[]);
    assert_eq!(repo.git(&a, &["show", ":tracked"]), "stage");
    assert_eq!(PathBuf::from(repo.slot(&["path", "alpha"])), a);
    assert!(cargo.join("private").is_file() && first.join("ready").is_file());
    repo.git(&a, &["restore", "--staged", "tracked"]);
    let mut fd = fs::OpenOptions::new()
        .write(true)
        .open(a.join("tracked"))
        .unwrap();
    repo.slot(&["remove", "alpha"]);
    let (b, bc, bg, second) = open("beta");
    fd.write_all(b"late!").unwrap();
    let actual = fs::read_to_string(b.join("tracked")).unwrap();
    let leaked = bc.join("private").exists()
        || bg.join("private").exists()
        || b.join("node_modules/tool/run").exists();
    assert_eq!(fs::read_to_string(b.join(".env")).unwrap(), "host");
    assert!(!first.exists());
    assert_ne!(first, second);
    repo.slot(&["remove", "beta", "--no-capture"]);
    let (back, _, _, _) = open("alpha");
    assert_eq!(fs::read_to_string(back.join("tracked")).unwrap(), "alpha");
    assert_eq!(fs::read_to_string(peer.join("tracked")).unwrap(), "peer");
    assert!(peer_svc.join("ready").exists());
    repo.slot(&["remove", "peer"]);
    repo.slot(&["remove", "alpha"]);
    assert_eq!(actual, "base\n");
    assert!(!leaked, "a mutable cache or package survived handoff");
}

#[test]
fn fresh_owner_refuses_to_destroy_a_stash() {
    let repo = Repo::new();
    let a = PathBuf::from(repo.slot(&["create", "alpha"]));
    fs::write(a.join("tracked"), "private").unwrap();
    repo.git(&a, &["stash", "push", "-q"]);
    repo.refused(&a, &[]);
    assert_eq!(repo.git(&a, &["show", "stash:tracked"]), "private");
    repo.git(&a, &["stash", "pop", "-q"]);
    repo.slot(&["remove", "alpha"]);
}

#[test]
fn fresh_owner_executes_the_package_for_its_lock() {
    let repo = Repo::new();
    fs::write(repo.root.join("package.json"), "{}").unwrap();
    fs::write(repo.root.join("package-lock.json"), "echo base").unwrap();
    fs::write(
        repo.root.join("vepo.toml"),
        "setup_cmd = 'mkdir -p node_modules/tool && cp package-lock.json node_modules/tool/run'\n",
    )
    .unwrap();
    repo.git(
        &repo.root,
        &["add", "package.json", "package-lock.json", "vepo.toml"],
    );
    repo.git(&repo.root, &["commit", "-qm", "package"]);
    fs::create_dir_all(repo.root.join("node_modules/tool")).unwrap();
    fs::write(repo.root.join("node_modules/tool/run"), "echo base").unwrap();
    let v = env!("CARGO_BIN_EXE_vepo");
    repo.run(v, &repo.root, &["new", "alpha"]);
    repo.run(
        v,
        &repo.root,
        &[
            "edit",
            "alpha",
            "package-lock.json",
            "--replace",
            "echo base",
            "--with",
            "echo alpha",
        ],
    );
    for (name, value) in [("alpha", "alpha"), ("beta", "base"), ("alpha", "alpha")] {
        let slot = PathBuf::from(repo.slot(&["create", name]));
        let got = repo.run("sh", &slot, &["node_modules/tool/run"]);
        fs::write(slot.join("node_modules/tool/run"), "echo changed").unwrap();
        repo.slot(&["remove", name]);
        assert_eq!(got, value);
        assert_eq!(
            repo.run("sh", &repo.root, &["node_modules/tool/run"]),
            "base"
        );
    }
}

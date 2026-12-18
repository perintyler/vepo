//! End-to-end tests for reclaiming Slot pools belonging to deleted repositories during `vepo gc`.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use tempfile::TempDir;

fn git(dir: &Path, args: &[&str]) {
    let out = Command::new("git")
        .current_dir(dir)
        .args(args)
        .output()
        .expect("spawn git");
    assert!(
        out.status.success(),
        "git {args:?} failed in {}: {}",
        dir.display(),
        String::from_utf8_lossy(&out.stderr)
    );
}

fn init_repo(dir: &Path) {
    fs::create_dir_all(dir).unwrap();
    git(dir, &["init", "-q", "-b", "main"]);
    git(dir, &["config", "user.email", "test@example.com"]);
    git(dir, &["config", "user.name", "Test"]);
    fs::write(dir.join("tracked.txt"), "hello\n").unwrap();
    git(dir, &["add", "."]);
    git(dir, &["commit", "-qm", "init"]);
}

fn vepo(
    home: &Path,
    skel_dir: Option<&Path>,
    repo: &Path,
    args: &[&str],
) -> (bool, String, String) {
    let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
    cmd.current_dir(repo)
        .args(args)
        .env("HOME", home)
        .env_remove("CARGO_TARGET_DIR")
        .env_remove("VEPO_DEP_CACHE_DIR")
        .env_remove("VEPO_CACHE_AUTO_PRUNE")
        .env("VEPO_CACHE_AUTO_PRUNE", "0");
    if let Some(skel) = skel_dir {
        cmd.env("VEPO_SKELETON_DIR", skel);
    } else {
        cmd.env_remove("VEPO_SKELETON_DIR");
    }
    let out = cmd.output().expect("spawn vepo");
    (
        out.status.success(),
        String::from_utf8_lossy(&out.stdout).into_owned(),
        String::from_utf8_lossy(&out.stderr).into_owned(),
    )
}

fn vepo_ok(home: &Path, skel_dir: Option<&Path>, repo: &Path, args: &[&str]) -> String {
    let (ok, stdout, stderr) = vepo(home, skel_dir, repo, args);
    assert!(
        ok,
        "vepo {args:?} failed in {}:\nstdout:\n{stdout}\nstderr:\n{stderr}",
        repo.display()
    );
    stdout
}

fn create_and_release_slot(
    home: &Path,
    skel_dir: Option<&Path>,
    repo: &Path,
    delta: &str,
) -> (PathBuf, PathBuf) {
    vepo_ok(home, skel_dir, repo, &["init"]);
    vepo_ok(home, skel_dir, repo, &["new", delta]);
    let out = vepo_ok(home, skel_dir, repo, &["slot", "create", delta]);
    let slot_path = PathBuf::from(out.lines().last().unwrap().trim());
    assert!(
        slot_path.is_dir(),
        "slot dir missing: {}",
        slot_path.display()
    );
    let pool_path = slot_path.parent().unwrap().to_path_buf();
    let marker = pool_path.join(".vepo-repo-root");
    assert!(
        marker.is_file(),
        "pool must record .vepo-repo-root: {}",
        marker.display()
    );
    let canon_repo = fs::canonicalize(repo).unwrap();
    let recorded = fs::read_to_string(&marker).unwrap();
    assert_eq!(
        PathBuf::from(recorded.trim()),
        canon_repo,
        "pool .vepo-repo-root must match canonical repo root"
    );
    vepo_ok(home, skel_dir, repo, &["slot", "remove", delta]);
    assert!(!slot_path.exists());
    // Exercise the legacy gitfile + alternates layout through a native capture job.
    vepo_ok(
        home,
        skel_dir,
        repo,
        &["run", "--backend", "mac-skeleton", delta, "--", "true"],
    );
    assert!(slot_path.join(".git").is_file());
    (pool_path, slot_path)
}

#[test]
fn gc_reclaims_real_slot_pool_after_repo_deleted_and_supports_dry_run() {
    let td = TempDir::new().unwrap();
    let home = td.path().join("home");
    fs::create_dir_all(&home).unwrap();

    let host_repo = td.path().join("host-repo");
    let deleted_repo = td.path().join("deleted-repo");
    let live_repo = td.path().join("live-repo");
    init_repo(&host_repo);
    init_repo(&deleted_repo);
    init_repo(&live_repo);

    vepo_ok(&home, None, &host_repo, &["init"]);
    let (orphan_pool, orphan_slot) = create_and_release_slot(&home, None, &deleted_repo, "d1");
    let (live_pool, live_slot) = create_and_release_slot(&home, None, &live_repo, "d2");

    // Verify this is a real Slot with isolated .git-slots/slot-0 and alternates pointing to deleted_repo.
    assert!(orphan_slot.join(".git").is_file());
    assert!(orphan_pool
        .join(".git-slots")
        .join(orphan_slot.file_name().unwrap())
        .join("objects/info/alternates")
        .is_file());

    // Delete the source repository completely.
    fs::remove_dir_all(&deleted_repo).unwrap();
    assert!(!deleted_repo.exists());

    // 1. `--dry-run` previews reclamation without deleting anything.
    let dry_out = vepo_ok(&home, None, &host_repo, &["gc", "--dry-run"]);
    assert!(
        dry_out.contains(&orphan_pool.display().to_string()),
        "dry-run should mention orphaned pool {}, got:\n{dry_out}",
        orphan_pool.display()
    );
    assert!(
        orphan_pool.exists(),
        "dry-run must not delete orphaned pool"
    );
    assert!(live_pool.exists(), "dry-run must not touch live repo pool");

    // 2. Plain `vepo gc` reclaims the orphaned pool and leaves live pools untouched.
    let gc_json = vepo_ok(&home, None, &host_repo, &["gc", "--json"]);
    let parsed: serde_json::Value = serde_json::from_str(&gc_json).unwrap();
    assert!(
        parsed["removed_skeletons"].as_u64().unwrap_or(0) >= 1,
        "expected at least 1 removed skeleton in gc --json, got: {gc_json}"
    );
    assert!(
        !orphan_pool.exists(),
        "orphaned pool {} must be reclaimed by `vepo gc`",
        orphan_pool.display()
    );
    assert!(
        live_pool.exists() && live_slot.exists(),
        "live repo pool {} must remain untouched",
        live_pool.display()
    );
}

#[cfg(unix)]
#[test]
fn gc_never_deletes_orphaned_pool_with_locked_or_dirty_slot() {
    use std::os::unix::io::AsRawFd;

    let td = TempDir::new().unwrap();
    let home = td.path().join("home");
    fs::create_dir_all(&home).unwrap();

    let host_repo = td.path().join("host-repo");
    let deleted_repo = td.path().join("deleted-repo");
    init_repo(&host_repo);
    init_repo(&deleted_repo);
    vepo_ok(&home, None, &host_repo, &["init"]);

    let (orphan_pool, orphan_slot) = create_and_release_slot(&home, None, &deleted_repo, "d1");
    let slot_name = orphan_slot.file_name().unwrap().to_string_lossy();
    let lock_path = orphan_pool.join(format!("{slot_name}.lock"));

    // Delete the source repo while a process still holds the Slot lock.
    fs::remove_dir_all(&deleted_repo).unwrap();
    let lock_file = fs::OpenOptions::new()
        .create(true)
        .read(true)
        .write(true)
        .truncate(false)
        .open(&lock_path)
        .unwrap();
    assert_eq!(
        unsafe { libc::flock(lock_file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) },
        0,
        "failed to acquire test flock"
    );

    // Dry-run and real gc must skip the locked pool.
    let dry_json = vepo_ok(&home, None, &host_repo, &["gc", "--dry-run", "--json"]);
    let dry_v: serde_json::Value = serde_json::from_str(&dry_json).unwrap();
    assert!(
        dry_v["skipped_busy_skeletons"].as_u64().unwrap_or(0) >= 1,
        "dry-run should report skipped busy pool: {dry_json}"
    );

    let gc_json = vepo_ok(&home, None, &host_repo, &["gc", "--json"]);
    let gc_v: serde_json::Value = serde_json::from_str(&gc_json).unwrap();
    assert!(
        gc_v["skipped_busy_skeletons"].as_u64().unwrap_or(0) >= 1,
        "gc should report skipped busy pool: {gc_json}"
    );
    assert!(
        orphan_pool.exists() && orphan_slot.exists(),
        "locked orphaned pool must never be deleted"
    );

    // Release lock, but mark the Slot dirty: must still be preserved.
    drop(lock_file);
    fs::write(orphan_slot.join(".vepo-slot-dirty"), "1").unwrap();
    vepo_ok(&home, None, &host_repo, &["gc"]);
    assert!(
        orphan_pool.exists() && orphan_slot.exists(),
        "dirty orphaned pool must never be deleted"
    );

    // Once clean and unlocked, `vepo gc` reclaims it.
    fs::remove_file(orphan_slot.join(".vepo-slot-dirty")).unwrap();
    vepo_ok(&home, None, &host_repo, &["gc"]);
    assert!(
        !orphan_pool.exists(),
        "clean unlocked orphaned pool should now be reclaimed"
    );
}

#[test]
fn gc_never_deletes_unknown_origin_empty_marker_relative_marker_or_symlink_pools() {
    let td = TempDir::new().unwrap();
    let home = td.path().join("home");
    let skel = td.path().join("custom-skels");
    fs::create_dir_all(&home).unwrap();
    fs::create_dir_all(&skel).unwrap();

    let host_repo = td.path().join("host-repo");
    init_repo(&host_repo);
    vepo_ok(&home, Some(&skel), &host_repo, &["init"]);

    // 1. Pool-like dir with no `.vepo-repo-root` (unknown origin).
    let no_marker = skel.join("unknown-repo");
    fs::create_dir_all(no_marker.join("slot-0")).unwrap();
    fs::write(no_marker.join("slot-0/keep.txt"), "keep").unwrap();

    // 2. Pool-like dir with an empty `.vepo-repo-root` (corrupted/truncated marker).
    let empty_marker = skel.join("empty-marker-repo");
    fs::create_dir_all(empty_marker.join("slot-0")).unwrap();
    fs::write(empty_marker.join(".vepo-repo-root"), "   \n").unwrap();

    // 3. Pool-like dir with a relative `.vepo-repo-root` (ambiguous origin).
    let rel_marker = skel.join("relative-marker-repo");
    fs::create_dir_all(rel_marker.join("slot-0")).unwrap();
    fs::write(rel_marker.join(".vepo-repo-root"), "relative/path/gone").unwrap();

    // 4. Symlink inside skeleton base pointing at an external directory with a fake marker.
    let ext_target = td.path().join("external-target");
    fs::create_dir_all(ext_target.join("slot-0")).unwrap();
    fs::write(ext_target.join(".vepo-repo-root"), "/nonexistent/gone").unwrap();
    fs::write(ext_target.join("slot-0/keep.txt"), "keep").unwrap();
    #[cfg(unix)]
    std::os::unix::fs::symlink(&ext_target, skel.join("linked-pool")).unwrap();

    // Run both `vepo gc` and `vepo gc --all`.
    vepo_ok(&home, Some(&skel), &host_repo, &["gc"]);
    vepo_ok(&home, Some(&skel), &host_repo, &["gc", "--all"]);

    assert!(no_marker.join("slot-0/keep.txt").is_file());
    assert!(empty_marker.join("slot-0").is_dir());
    assert!(rel_marker.join("slot-0").is_dir());
    assert!(ext_target.join("slot-0/keep.txt").is_file());
}

#[test]
fn gc_reclaims_orphaned_pool_under_vepo_skeleton_dir_and_preserves_staged_worktree_slot() {
    let td = TempDir::new().unwrap();
    let home = td.path().join("home");
    let skel = td.path().join("skels");
    fs::create_dir_all(&home).unwrap();
    fs::create_dir_all(&skel).unwrap();

    let main_repo = td.path().join("main-repo");
    init_repo(&main_repo);
    vepo_ok(&home, Some(&skel), &main_repo, &["init"]);

    // Create a git worktree whose shared object store lives in `main_repo/.git/objects`.
    let wt_clean = td.path().join("wt-clean");
    let wt_staged = td.path().join("wt-staged");
    git(
        &main_repo,
        &[
            "worktree",
            "add",
            "-q",
            "-b",
            "b-clean",
            wt_clean.to_str().unwrap(),
        ],
    );
    git(
        &main_repo,
        &[
            "worktree",
            "add",
            "-q",
            "-b",
            "b-staged",
            wt_staged.to_str().unwrap(),
        ],
    );

    let (clean_pool, _) = create_and_release_slot(&home, Some(&skel), &wt_clean, "dc");
    let (staged_pool, staged_slot) = create_and_release_slot(&home, Some(&skel), &wt_staged, "ds");

    // Stage a private change inside `staged_slot` before its worktree is deleted.
    fs::write(staged_slot.join("tracked.txt"), "staged secret\n").unwrap();
    git(&staged_slot, &["add", "tracked.txt"]);

    // Delete both worktrees (main_repo and its `.git/objects` still exist).
    git(
        &main_repo,
        &["worktree", "remove", "--force", wt_clean.to_str().unwrap()],
    );
    git(
        &main_repo,
        &["worktree", "remove", "--force", wt_staged.to_str().unwrap()],
    );
    assert!(!wt_clean.exists() && !wt_staged.exists());

    // `vepo gc` reclaims the clean deleted-worktree pool, while preserving the one with staged changes.
    vepo_ok(&home, Some(&skel), &main_repo, &["gc"]);
    assert!(
        !clean_pool.exists(),
        "clean deleted-worktree pool should be reclaimed"
    );
    assert!(
        staged_pool.exists() && staged_slot.exists(),
        "deleted-worktree pool with verifiable staged changes must be preserved"
    );
}

#[test]
fn gc_preserves_orphaned_slot_with_relative_alternates_or_local_objects_and_dry_run_no_locks() {
    let td = TempDir::new().unwrap();
    let home = td.path().join("home");
    let skel = td.path().join("skels");
    fs::create_dir_all(&home).unwrap();
    fs::create_dir_all(&skel).unwrap();

    let main_repo = td.path().join("main-repo");
    init_repo(&main_repo);
    vepo_ok(&home, Some(&skel), &main_repo, &["init"]);

    // 1. Deleted worktree whose Slot uses a RELATIVE `objects/info/alternates` pointing to
    //    `main_repo/.git/objects` and holds staged changes must be preserved.
    let wt_rel = td.path().join("wt-rel");
    git(
        &main_repo,
        &[
            "worktree",
            "add",
            "-q",
            "-b",
            "b-rel",
            wt_rel.to_str().unwrap(),
        ],
    );
    let (rel_pool, rel_slot) = create_and_release_slot(&home, Some(&skel), &wt_rel, "drel");
    let slot_git = rel_pool
        .join(".git-slots")
        .join(rel_slot.file_name().unwrap());
    // Rewrite alternates to a relative path from `<slot_git>/objects` to `main_repo/.git/objects`.
    // Layout: <td.path()>/skels/<pool>/.git-slots/<slot>/objects -> 5 levels up is <td.path()>.
    fs::write(
        slot_git.join("objects/info/alternates"),
        "../../../../../main-repo/.git/objects\n",
    )
    .unwrap();
    fs::write(rel_slot.join("tracked.txt"), "relative alt staged\n").unwrap();
    git(&rel_slot, &["add", "tracked.txt"]);
    git(
        &main_repo,
        &["worktree", "remove", "--force", wt_rel.to_str().unwrap()],
    );

    // 2. Orphaned pool containing a standalone git Slot (no `objects/info/alternates`, local
    //    `.git/objects` exists) with staged changes must be preserved.
    let standalone_pool = skel.join("orphan-standalone");
    let standalone_slot = standalone_pool.join("slot-0");
    init_repo(&standalone_slot);
    fs::write(
        standalone_pool.join(".vepo-repo-root"),
        "/nonexistent/vepo-standalone-gone\n",
    )
    .unwrap();
    fs::write(standalone_slot.join("tracked.txt"), "local staged\n").unwrap();
    git(&standalone_slot, &["add", "tracked.txt"]);

    // 3. Dry-run on an orphaned pool without a `.lock` file must NOT create `slot-0.lock`.
    let no_lock_pool = skel.join("orphan-no-lock");
    fs::create_dir_all(no_lock_pool.join("slot-0")).unwrap();
    fs::write(
        no_lock_pool.join(".vepo-repo-root"),
        "/nonexistent/vepo-dry-run-gone\n",
    )
    .unwrap();
    vepo_ok(&home, Some(&skel), &main_repo, &["gc", "--dry-run"]);
    assert!(
        !no_lock_pool.join("slot-0.lock").exists(),
        "vepo gc --dry-run must not create slot-0.lock"
    );

    vepo_ok(&home, Some(&skel), &main_repo, &["gc"]);
    assert!(
        !no_lock_pool.exists(),
        "clean lockless orphaned pool should be reclaimed"
    );
    assert!(
        rel_pool.exists() && rel_slot.exists(),
        "orphaned slot with live relative alternates and staged changes must be preserved"
    );
    assert!(
        standalone_pool.exists() && standalone_slot.exists(),
        "orphaned slot with local .git/objects and staged changes must be preserved"
    );
}

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use tempfile::TempDir;

fn vepo_bin() -> PathBuf {
    PathBuf::from(env!("CARGO_BIN_EXE_vepo"))
}

fn git(dir: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .arg("-C")
        .arg(dir)
        .args(args)
        .output()
        .expect("git command should run");
    assert!(
        out.status.success(),
        "git {:?} failed in {}: stdout={} stderr={}",
        args,
        dir.display(),
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8_lossy(&out.stdout).trim_end().to_string()
}

fn init_source_repo(dir: &Path) -> (String, String, String) {
    git(dir, &["init", "-b", "main"]);
    git(dir, &["config", "user.name", "Vepo Test"]);
    git(dir, &["config", "user.email", "test@vepo.dev"]);

    fs::create_dir_all(dir.join("src")).unwrap();
    fs::write(dir.join("src/keep.txt"), "unchanged\n").unwrap();
    fs::write(dir.join("src/edit.txt"), "before edit\n").unwrap();
    fs::write(dir.join("src/delete_me.txt"), "to be deleted\n").unwrap();
    fs::write(dir.join("src/make_exec.sh"), "#!/bin/sh\necho hi\n").unwrap();
    fs::write(dir.join("src/drop_exec.sh"), "#!/bin/sh\necho bye\n").unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(
            dir.join("src/make_exec.sh"),
            fs::Permissions::from_mode(0o644),
        )
        .unwrap();
        fs::set_permissions(
            dir.join("src/drop_exec.sh"),
            fs::Permissions::from_mode(0o755),
        )
        .unwrap();
        std::os::unix::fs::symlink("keep.txt", dir.join("src/link_keep")).unwrap();
    }

    git(dir, &["add", "."]);
    git(dir, &["commit", "-m", "initial commit"]);
    let commit1 = git(dir, &["rev-parse", "HEAD"]);
    let tree_oid = git(dir, &["rev-parse", "HEAD^{tree}"]);

    // Second commit with identical tree OID to verify seeds are keyed by tree OID, never commit OID.
    git(dir, &["commit", "--allow-empty", "-m", "same tree commit"]);
    let commit2 = git(dir, &["rev-parse", "HEAD"]);
    assert_ne!(commit1, commit2);
    assert_eq!(git(dir, &["rev-parse", "HEAD^{tree}"]), tree_oid);

    (commit1, commit2, tree_oid)
}

#[test]
fn btrfs_snapshot_tree_oid_keyed_not_commit_oid() {
    let td = TempDir::new().unwrap();
    let (commit1, commit2, tree_oid) = init_source_repo(td.path());

    let resolved1 = vepo_project::btrfs_snapshot::resolve_tree_oid(td.path(), &commit1);
    let resolved2 = vepo_project::btrfs_snapshot::resolve_tree_oid(td.path(), &commit2);
    assert_eq!(resolved1.as_deref(), Some(tree_oid.as_str()));
    assert_eq!(resolved2.as_deref(), Some(tree_oid.as_str()));
}

#[test]
fn btrfs_snapshot_dependency_project_takes_existing_path() {
    let td = TempDir::new().unwrap();
    let (commit1, _, _) = init_source_repo(td.path());
    let store = vepo_core::VepoStore::init(td.path()).unwrap();
    let delta = store
        .create_delta(
            Some("d1"),
            vec![],
            vepo_core::BaseRef {
                repo_root: td.path().display().to_string(),
                git_oid: commit1.clone(),
            },
            vec![],
            vepo_core::Provenance::new("test", "elig"),
        )
        .unwrap();
    let view = vepo_direct::VirtualView::for_delta(td.path(), &delta, store.cas());
    let opts = vepo_project::MountOpts::default();

    // Clean source-only repo is eligible.
    assert!(vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));

    // Adding setup_cmd disqualifies.
    let mut opts_setup = opts.clone();
    opts_setup.setup_cmd = Some("echo hi".into());
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts_setup
    ));

    // Adding Cargo.toml disqualifies.
    fs::write(td.path().join("Cargo.toml"), "[package]\nname = \"x\"\n").unwrap();
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));
    fs::remove_file(td.path().join("Cargo.toml")).unwrap();

    // Adding package.json disqualifies.
    fs::write(td.path().join("package.json"), "{\"name\":\"x\"}\n").unwrap();
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));
    fs::remove_file(td.path().join("package.json")).unwrap();

    // Adding node_modules disqualifies.
    fs::create_dir_all(td.path().join("node_modules")).unwrap();
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));
    fs::remove_dir_all(td.path().join("node_modules")).unwrap();

    // `opts.writable_deps = true` disqualifies.
    let mut opts_writable = opts.clone();
    opts_writable.writable_deps = true;
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts_writable
    ));
}

#[test]
fn btrfs_snapshot_nested_dependency_and_base_only_manifests_excluded() {
    let td = TempDir::new().unwrap();
    let (commit1, _, _) = init_source_repo(td.path());
    let store = vepo_core::VepoStore::init(td.path()).unwrap();
    let delta = store
        .create_delta(
            Some("d-nested"),
            vec![],
            vepo_core::BaseRef {
                repo_root: td.path().display().to_string(),
                git_oid: commit1.clone(),
            },
            vec![],
            vepo_core::Provenance::new("test", "nested"),
        )
        .unwrap();
    let view = vepo_direct::VirtualView::for_delta(td.path(), &delta, store.cas());
    let opts = vepo_project::MountOpts::default();

    assert!(vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));

    // Nested `frontend/package.json` + `frontend/node_modules` disqualifies.
    fs::create_dir_all(td.path().join("frontend/node_modules")).unwrap();
    fs::write(
        td.path().join("frontend/package.json"),
        "{\"name\":\"frontend\"}\n",
    )
    .unwrap();
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));
    fs::remove_file(td.path().join("frontend/package.json")).unwrap();
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));
    fs::remove_dir_all(td.path().join("frontend")).unwrap();

    // Nested `apps/web/dist` directory disqualifies.
    fs::create_dir_all(td.path().join("apps/web/dist")).unwrap();
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));
    fs::remove_dir_all(td.path().join("apps")).unwrap();

    // Nested `crates/foo/Cargo.toml` disqualifies.
    fs::create_dir_all(td.path().join("crates/foo")).unwrap();
    fs::write(
        td.path().join("crates/foo/Cargo.toml"),
        "[package]\nname = \"foo\"\n",
    )
    .unwrap();
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view,
        &opts
    ));
    fs::remove_dir_all(td.path().join("crates")).unwrap();

    // Base-OID-only `.gitmodules` (present in base commit, deleted from host working tree) disqualifies.
    fs::write(
        td.path().join(".gitmodules"),
        "[submodule \"sub\"]\n\tpath = sub\n\turl = https://example.com/sub.git\n",
    )
    .unwrap();
    git(td.path(), &["add", ".gitmodules"]);
    git(td.path(), &["commit", "-m", "add gitmodules"]);
    let sub_commit = git(td.path(), &["rev-parse", "HEAD"]);
    fs::remove_file(td.path().join(".gitmodules")).unwrap();
    let delta_sub = store
        .create_delta(
            Some("d-sub"),
            vec![],
            vepo_core::BaseRef {
                repo_root: td.path().display().to_string(),
                git_oid: sub_commit,
            },
            vec![],
            vepo_core::Provenance::new("test", "sub"),
        )
        .unwrap();
    let view_sub = vepo_direct::VirtualView::for_delta(td.path(), &delta_sub, store.cas());
    assert!(!vepo_project::btrfs_snapshot::is_source_only_eligible(
        td.path(),
        &view_sub,
        &opts
    ));
}

#[test]
fn btrfs_snapshot_falls_through_without_seed() {
    let td = TempDir::new().unwrap();
    let repo = td.path().join("repo");
    fs::create_dir_all(&repo).unwrap();
    let (_c1, _c2, _tree) = init_source_repo(&repo);
    let state = td.path().join("state");
    fs::create_dir_all(&state).unwrap();

    let out = Command::new(vepo_bin())
        .arg("-C")
        .arg(&repo)
        .args(["slot", "create", "fallback-test"])
        .env("VEPO_BTRFS_SNAPSHOT", "1")
        .env("VEPO_SKELETON_DIR", state.join("skeletons"))
        .env("VEPO_INDEX_DIR", state.join("index"))
        .env("VEPO_CACHE_DIR", state.join("cache"))
        .env("VEPO_DEP_CACHE_DIR", state.join("deps"))
        .env("VEPO_NO_SHIM", "1")
        .env("VEPO_SLOT_PREWARM", "0")
        .output()
        .expect("vepo slot create should run");
    assert!(
        out.status.success(),
        "fallback slot create failed: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    let slot_path = PathBuf::from(String::from_utf8_lossy(&out.stdout).trim());
    assert!(slot_path.is_dir());
    assert!(
        !slot_path
            .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
            .exists(),
        "without a seed, Slot must fall through to existing path"
    );
    let status = git(&slot_path, &["status", "--porcelain"]);
    assert!(
        status.is_empty(),
        "expected clean git status, got: {status}"
    );

    let rm = Command::new(vepo_bin())
        .arg("-C")
        .arg(&repo)
        .args(["slot", "remove", "fallback-test", "--drop"])
        .env("VEPO_SKELETON_DIR", state.join("skeletons"))
        .env("VEPO_INDEX_DIR", state.join("index"))
        .env("VEPO_CACHE_DIR", state.join("cache"))
        .env("VEPO_DEP_CACHE_DIR", state.join("deps"))
        .env("VEPO_NO_SHIM", "1")
        .output()
        .expect("vepo slot remove should run");
    assert!(rm.status.success());
}

/// Every entry of a Slot outside `.git` and vepo's `.vepo-*` markers: path, kind, exec bit,
/// and file bytes or symlink target.
#[cfg(target_os = "linux")]
fn tree_listing(dir: &Path) -> Vec<(String, String)> {
    use std::os::unix::fs::PermissionsExt;
    let mut out = Vec::new();
    let mut stack = vec![dir.to_path_buf()];
    while let Some(cur) = stack.pop() {
        for e in fs::read_dir(&cur).unwrap().flatten() {
            let name = e.file_name().to_string_lossy().to_string();
            if cur == dir && (name == ".git" || name.starts_with(".vepo-")) {
                continue;
            }
            let p = e.path();
            let rel = p.strip_prefix(dir).unwrap().to_string_lossy().to_string();
            let meta = fs::symlink_metadata(&p).unwrap();
            let desc = if meta.file_type().is_symlink() {
                format!("link {}", fs::read_link(&p).unwrap().display())
            } else if meta.is_dir() {
                stack.push(p.clone());
                "dir".to_string()
            } else {
                let exec = meta.permissions().mode() & 0o111 != 0;
                format!(
                    "file exec={exec} {}",
                    String::from_utf8_lossy(&fs::read(&p).unwrap())
                )
            };
            out.push((rel, desc));
        }
    }
    out.sort();
    out
}

/// Runs `vepo` against `repo` with every cache under `state`, so tests never share a pool.
fn vepo_in(repo: &Path, state: &Path, args: &[&str], btrfs: bool) -> std::process::Output {
    let mut cmd = Command::new(vepo_bin());
    cmd.arg("-C")
        .arg(repo)
        .args(args)
        .env("VEPO_SKELETON_DIR", state.join("skeletons"))
        .env("VEPO_BTRFS_SEED_DIR", state.join("seeds"))
        .env("VEPO_INDEX_DIR", state.join("index"))
        .env("VEPO_CACHE_DIR", state.join("cache"))
        .env("VEPO_DEP_CACHE_DIR", state.join("deps"))
        .env("VEPO_DATA_DIR", state.join("data"))
        .env("VEPO_NO_SHIM", "1")
        .env("VEPO_SLOT_PREWARM", "0")
        .env("VEPO_LAZY_SLOT", "0")
        .env_remove("VEPO_LEASE_SOCK")
        .env("VEPO_BTRFS_SNAPSHOT", if btrfs { "1" } else { "0" });
    cmd.output().expect("vepo command should run")
}

fn vepo_ok(repo: &Path, state: &Path, args: &[&str], btrfs: bool) -> String {
    let out = vepo_in(repo, state, args, btrfs);
    assert!(
        out.status.success(),
        "vepo {args:?} failed: stdout={} stderr={}",
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8_lossy(&out.stdout).trim().to_string()
}

/// Slot bookkeeping and index state, printed when a Slot-reuse assertion fails.
fn slot_diag(repo: &Path, slot: &Path) -> String {
    let read = |p: PathBuf| fs::read_to_string(p).unwrap_or_else(|e| format!("<{e}>"));
    let git_raw = |args: &[&str]| {
        Command::new("git")
            .arg("-C")
            .arg(slot)
            .env("GIT_OPTIONAL_LOCKS", "0")
            .args(args)
            .output()
            .map(|o| String::from_utf8_lossy(&o.stdout).to_string())
            .unwrap_or_default()
    };
    let mut logs = String::new();
    if let Ok(rd) = fs::read_dir(repo.join(".vepo/leases")) {
        for e in rd.flatten() {
            if e.file_name().to_string_lossy().ends_with(".log") {
                logs.push_str(&format!("{}:\n{}\n", e.path().display(), read(e.path())));
            }
        }
    }
    format!(
        "file exists={} newdir exists={}\nintent-added=[{}]\napplied=[{}]\nls-files -s newdir=[{}]\nstatus=[{}]\nleases:\n{logs}",
        slot.join("newdir/sub/added.txt").exists(),
        slot.join("newdir").exists(),
        read(slot.join(".vepo-slot-intent-added")),
        read(slot.join(".vepo-slot-applied")),
        git_raw(&["ls-files", "-s", "--", "newdir"]),
        git_raw(&["status", "--porcelain", "-uall"]),
    )
}

/// Verifier item d: a released Slot reused by another Delta must not keep the directories
/// that only the previous Delta's added files needed (`newdir/sub`). Git never tracks
/// directories, so a fresh checkout of the base has none of them. Runs on the native path
/// on every platform; the snapshot path shares this `mount()`/`unmount()` code, and the
/// Linux btrfs suite below repeats the check on snapshot Slots.
#[test]
fn reused_slot_drops_empty_dirs_left_by_previous_delta() {
    let td = TempDir::new().unwrap();
    let root = fs::canonicalize(td.path()).unwrap();
    let repo = root.join("repo");
    let state = root.join("state");
    fs::create_dir_all(&repo).unwrap();
    fs::create_dir_all(&state).unwrap();
    init_source_repo(&repo);
    let added = root.join("added.txt");
    fs::write(&added, "added by delta\n").unwrap();

    vepo_ok(&repo, &state, &["init"], false);
    vepo_ok(&repo, &state, &["new", "adds-dir"], false);
    vepo_ok(
        &repo,
        &state,
        &[
            "edit",
            "adds-dir",
            "newdir/sub/added.txt",
            "--file",
            added.to_str().unwrap(),
        ],
        false,
    );
    let slot = PathBuf::from(vepo_ok(
        &repo,
        &state,
        &["slot", "create", "adds-dir"],
        false,
    ));
    assert_eq!(
        fs::read_to_string(slot.join("newdir/sub/added.txt")).unwrap(),
        "added by delta\n"
    );
    vepo_ok(&repo, &state, &["slot", "remove", "adds-dir"], false);
    let after_release = slot_diag(&repo, &slot);
    // Release may or may not revert the Delta's paths (that depends on the watcher); if it
    // removed the file, it must not leave the directories behind.
    if !slot.join("newdir/sub/added.txt").exists() {
        assert!(
            !slot.join("newdir").exists(),
            "release removed newdir/sub/added.txt but left its empty directories\n{after_release}"
        );
    }

    vepo_ok(&repo, &state, &["new", "clean"], false);
    let reused = PathBuf::from(vepo_ok(&repo, &state, &["slot", "create", "clean"], false));
    assert_eq!(reused, slot, "the only released Slot should be reused");
    assert!(
        !reused.join("newdir").exists(),
        "reused Slot keeps `newdir` from the previous Delta"
    );
    assert_eq!(
        git(&reused, &["status", "--porcelain", "-uall"]),
        "",
        "reused Slot is not clean\n--- after release:\n{after_release}\n--- after reuse:\n{}",
        slot_diag(&repo, &reused)
    );
    // Base directories are untouched.
    assert!(reused.join("src/keep.txt").is_file());
    vepo_ok(&repo, &state, &["slot", "remove", "clean", "--drop"], false);
    vepo_ok(&repo, &state, &["drop", "adds-dir"], false);
}

/// Root cause of the macOS CI failure of the test above: the lease watcher did not ignore
/// `.vepo-slot-intent-added`. When it caught `mount()` writing that marker (timing-dependent),
/// the marker was lifted into the user's Delta as a file, and release "reverted" it by deleting
/// it, so the intent-to-add index entry it tracked was never removed (a stray ` D` on reuse).
/// Rewriting the marker during the session makes the watcher see it deterministically.
#[test]
fn slot_intent_marker_is_never_captured_or_reverted() {
    let td = TempDir::new().unwrap();
    let root = fs::canonicalize(td.path()).unwrap();
    let repo = root.join("repo");
    let state = root.join("state");
    fs::create_dir_all(&repo).unwrap();
    fs::create_dir_all(&state).unwrap();
    init_source_repo(&repo);
    let added = root.join("added.txt");
    fs::write(&added, "added by delta\n").unwrap();

    vepo_ok(&repo, &state, &["init"], false);
    vepo_ok(&repo, &state, &["new", "adds"], false);
    vepo_ok(
        &repo,
        &state,
        &[
            "edit",
            "adds",
            "newdir/added.txt",
            "--file",
            added.to_str().unwrap(),
        ],
        false,
    );
    let slot = PathBuf::from(vepo_ok(&repo, &state, &["slot", "create", "adds"], false));
    let marker = slot.join(".vepo-slot-intent-added");
    let content = fs::read_to_string(&marker).expect("mount writes the intent marker");
    std::thread::sleep(std::time::Duration::from_millis(1500));
    fs::write(&marker, &content).unwrap();
    std::thread::sleep(std::time::Duration::from_millis(1500));
    vepo_ok(&repo, &state, &["slot", "remove", "adds"], false);

    let ops = vepo_ok(&repo, &state, &["diff", "adds", "--ops-only"], false);
    assert!(
        !ops.contains(".vepo-slot-intent-added"),
        "vepo's own marker was captured into the Delta:\n{ops}"
    );
    vepo_ok(&repo, &state, &["new", "clean"], false);
    let reused = PathBuf::from(vepo_ok(&repo, &state, &["slot", "create", "clean"], false));
    assert_eq!(reused, slot);
    assert_eq!(
        git(&reused, &["status", "--porcelain", "-uall"]),
        "",
        "reused Slot is not clean\n{}",
        slot_diag(&repo, &reused)
    );
    vepo_ok(&repo, &state, &["slot", "remove", "clean", "--drop"], false);
}

/// Verifier item e: a Slot renamed aside to `.trash-*` whose background deleter died is
/// reclaimed by `vepo gc`, which otherwise never sweeps an active pool's trash.
#[test]
fn gc_reclaims_leftover_trash_in_slot_pool() {
    let td = TempDir::new().unwrap();
    let root = fs::canonicalize(td.path()).unwrap();
    let repo = root.join("repo");
    let state = root.join("state");
    fs::create_dir_all(&repo).unwrap();
    fs::create_dir_all(&state).unwrap();
    init_source_repo(&repo);

    let slot = PathBuf::from(vepo_ok(&repo, &state, &["slot", "create", "pool"], false));
    let pool = slot.parent().unwrap().to_path_buf();
    let trash = pool.join(".trash-999999-1");
    fs::create_dir_all(trash.join("src/deep")).unwrap();
    fs::write(trash.join("src/deep/file.txt"), "half deleted\n").unwrap();
    // A `.trash-*` symlink to a directory outside the pool: gc removes the link only.
    let outside = root.join("outside");
    fs::create_dir_all(outside.join("keep")).unwrap();
    fs::write(outside.join("keep/file.txt"), "must survive\n").unwrap();
    let trash_link = pool.join(".trash-999999-2");
    #[cfg(unix)]
    std::os::unix::fs::symlink(&outside, &trash_link).unwrap();
    vepo_ok(&repo, &state, &["slot", "remove", "pool"], false);
    assert!(!slot.exists());
    vepo_ok(
        &repo,
        &state,
        &["run", "--backend", "mac-skeleton", "pool", "--", "true"],
        false,
    );
    vepo_ok(&repo, &state, &["drop", "pool"], false);
    assert!(slot.is_dir());

    vepo_ok(&repo, &state, &["gc", "--dry-run"], false);
    assert!(trash.exists(), "--dry-run must not delete");
    vepo_ok(&repo, &state, &["gc"], false);
    assert!(!trash.exists(), "gc left {} behind", trash.display());
    assert_eq!(
        fs::read_to_string(outside.join("keep/file.txt")).unwrap(),
        "must survive\n",
        "gc deleted through a `.trash-*` symlink"
    );
    #[cfg(unix)]
    assert!(
        trash_link.symlink_metadata().is_err(),
        "gc should remove the `.trash-*` link itself"
    );
    // The warm Slot at HEAD's base is kept by design.
    assert!(slot.is_dir(), "gc must keep the warm Slot at HEAD's base");
}

#[cfg(target_os = "linux")]
#[test]
fn btrfs_snapshot_live_correctness_suite() {
    use std::os::unix::fs::PermissionsExt;

    let btrfs_base = std::env::var_os("VEPO_TEST_BTRFS_DIR")
        .map(PathBuf::from)
        .filter(|p| vepo_project::btrfs_snapshot::is_btrfs(p))
        .or_else(|| {
            // `is_btrfs` answers for the nearest existing ancestor, so on a
            // btrfs root a missing `/work` would otherwise be chosen.
            let p = PathBuf::from("/work");
            (p.is_dir() && vepo_project::btrfs_snapshot::is_btrfs(&p)).then_some(p)
        });
    let Some(btrfs_base) = btrfs_base else {
        eprintln!("skipping btrfs_snapshot_live_correctness_suite: no btrfs filesystem found");
        return;
    };

    let td = tempfile::tempdir_in(&btrfs_base).unwrap();
    let repo = td.path().join("repo");
    fs::create_dir_all(&repo).unwrap();
    let (commit1, commit2, tree_oid) = init_source_repo(&repo);

    let state = td.path().join("state");
    let skel_dir = state.join("skeletons");
    let seed_dir = state.join("seeds");
    fs::create_dir_all(&skel_dir).unwrap();
    fs::create_dir_all(&seed_dir).unwrap();

    let run_vepo = |cwd: &Path, args: &[&str], enable_btrfs: bool| {
        let mut cmd = Command::new(vepo_bin());
        cmd.arg("-C")
            .arg(cwd)
            .args(args)
            .env("VEPO_SKELETON_DIR", &skel_dir)
            .env("VEPO_BTRFS_SEED_DIR", &seed_dir)
            .env("VEPO_INDEX_DIR", state.join("index"))
            .env("VEPO_CACHE_DIR", state.join("cache"))
            .env("VEPO_DEP_CACHE_DIR", state.join("deps"))
            .env("VEPO_NO_SHIM", "1")
            .env("VEPO_SLOT_PREWARM", "0");
        if enable_btrfs {
            cmd.env("VEPO_BTRFS_SNAPSHOT", "1");
        } else {
            cmd.env("VEPO_BTRFS_SNAPSHOT", "0");
        }
        cmd.output().expect("vepo command should execute")
    };

    // 1. Build seed for commit1's tree OID.
    let seed_out = run_vepo(&repo, &["slot", "seed", "--base", &commit1, "--json"], true);
    assert!(
        seed_out.status.success(),
        "vepo slot seed failed: {}",
        String::from_utf8_lossy(&seed_out.stderr)
    );
    let seed_json: serde_json::Value =
        serde_json::from_slice(&seed_out.stdout).expect("valid seed json");
    assert_eq!(seed_json["tree_oid"].as_str(), Some(tree_oid.as_str()));
    assert_eq!(seed_json["reused"].as_bool(), Some(false));
    let seed_path = PathBuf::from(seed_json["path"].as_str().unwrap());
    assert!(seed_path.is_dir());

    // Seed must be read-only (kernel rejects writes).
    assert!(
        fs::write(seed_path.join("should_fail.txt"), "nope").is_err(),
        "read-only btrfs seed must reject writes"
    );

    // 2. Create a Delta anchored at commit1 with edits, deletions, mode changes, and a new file.
    let store = vepo_core::VepoStore::init(&repo).unwrap();
    let edit_blob = store.cas().put(b"after edit\n").unwrap();
    let make_exec_blob = store.cas().put(b"#!/bin/sh\necho hi\n").unwrap();
    let drop_exec_blob = store.cas().put(b"#!/bin/sh\necho bye\n").unwrap();
    let new_blob = store.cas().put(b"brand new\n").unwrap();
    store
        .create_delta(
            Some("delta-a"),
            vec![],
            vepo_core::BaseRef {
                repo_root: repo.display().to_string(),
                git_oid: commit1.clone(),
            },
            vec![
                vepo_core::DeltaOp {
                    path: "src/edit.txt".into(),
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".into(),
                    op: vepo_core::OpKind::PutBlob {
                        blob: edit_blob,
                        executable: false,
                        base_hash: None,
                    },
                },
                vepo_core::DeltaOp {
                    path: "src/delete_me.txt".into(),
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".into(),
                    op: vepo_core::OpKind::DeleteFile,
                },
                vepo_core::DeltaOp {
                    path: "src/make_exec.sh".into(),
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".into(),
                    op: vepo_core::OpKind::PutBlob {
                        blob: make_exec_blob,
                        executable: true,
                        base_hash: None,
                    },
                },
                vepo_core::DeltaOp {
                    path: "src/drop_exec.sh".into(),
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".into(),
                    op: vepo_core::OpKind::PutBlob {
                        blob: drop_exec_blob,
                        executable: false,
                        base_hash: None,
                    },
                },
                vepo_core::DeltaOp {
                    path: "src/added.txt".into(),
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".into(),
                    op: vepo_core::OpKind::PutBlob {
                        blob: new_blob,
                        executable: false,
                        base_hash: None,
                    },
                },
                vepo_core::DeltaOp {
                    path: "src/link_added".into(),
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".into(),
                    op: vepo_core::OpKind::PutSymlink {
                        target: "added.txt".into(),
                    },
                },
            ],
            vepo_core::Provenance::new("test", "delta-a"),
        )
        .unwrap();

    // 2b. Default-off gating: with VEPO_BTRFS_SNAPSHOT unset or "0", an existing valid seed
    // on btrfs must be ignored and cold Slot creation must take the native path.
    for mode in [None, Some("0")] {
        let name = match mode {
            None => "default-off-unset",
            Some(_) => "default-off-zero",
        };
        let off_skel = state.join(format!("skeletons-{name}"));
        fs::create_dir_all(&off_skel).unwrap();
        let mut cmd = Command::new(vepo_bin());
        cmd.arg("-C")
            .arg(&repo)
            .args(["slot", "create", name, "--base", &commit1])
            .env("VEPO_SKELETON_DIR", &off_skel)
            .env("VEPO_BTRFS_SEED_DIR", &seed_dir)
            .env("VEPO_INDEX_DIR", state.join("index"))
            .env("VEPO_CACHE_DIR", state.join("cache"))
            .env("VEPO_DEP_CACHE_DIR", state.join("deps"))
            .env("VEPO_NO_SHIM", "1")
            .env("VEPO_SLOT_PREWARM", "0");
        match mode {
            None => {
                cmd.env_remove("VEPO_BTRFS_SNAPSHOT");
            }
            Some(v) => {
                cmd.env("VEPO_BTRFS_SNAPSHOT", v);
            }
        }
        let off_out = cmd.output().expect("vepo slot create should execute");
        assert!(
            off_out.status.success(),
            "default-off slot create ({name}) failed: {}",
            String::from_utf8_lossy(&off_out.stderr)
        );
        let off_slot = PathBuf::from(String::from_utf8_lossy(&off_out.stdout).trim());
        assert!(
            !off_slot
                .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
                .exists(),
            "VEPO_BTRFS_SNAPSHOT={mode:?} must ignore existing valid seed on btrfs"
        );
        let rm_off = Command::new(vepo_bin())
            .arg("-C")
            .arg(&repo)
            .args(["slot", "remove", name, "--drop"])
            .env("VEPO_SKELETON_DIR", &off_skel)
            .env("VEPO_BTRFS_SEED_DIR", &seed_dir)
            .env("VEPO_INDEX_DIR", state.join("index"))
            .env("VEPO_CACHE_DIR", state.join("cache"))
            .env("VEPO_DEP_CACHE_DIR", state.join("deps"))
            .env("VEPO_NO_SHIM", "1")
            .output()
            .expect("vepo slot remove should execute");
        assert!(rm_off.status.success());
    }

    // 3. Open Slot A from the btrfs snapshot.
    let a_out = run_vepo(&repo, &["slot", "create", "delta-a"], true);
    assert!(
        a_out.status.success(),
        "slot create delta-a failed: {}",
        String::from_utf8_lossy(&a_out.stderr)
    );
    let slot_a = PathBuf::from(String::from_utf8_lossy(&a_out.stdout).trim());
    assert!(
        slot_a
            .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
            .is_file(),
        "Slot A must have been created via btrfs snapshot"
    );

    // Verify HEAD, slot-local `.git/config` `[include]` + `core.checkStat = minimal`, and index.
    assert_eq!(git(&slot_a, &["rev-parse", "HEAD"]), commit1);
    assert_eq!(git(&slot_a, &["config", "--get", "user.name"]), "Vepo Test");
    assert_eq!(
        git(&slot_a, &["config", "--get", "core.checkStat"]),
        "minimal"
    );
    assert!(
        git(&slot_a, &["diff", "--cached", "--name-only"]).is_empty(),
        "staged index must match base HEAD"
    );

    // Verify Delta edits, deletions, mode changes, symlinks, and new file.
    assert_eq!(
        fs::read_to_string(slot_a.join("src/keep.txt")).unwrap(),
        "unchanged\n"
    );
    assert_eq!(
        fs::read_link(slot_a.join("src/link_keep")).unwrap(),
        PathBuf::from("keep.txt")
    );
    assert_eq!(
        fs::read_link(slot_a.join("src/link_added")).unwrap(),
        PathBuf::from("added.txt")
    );
    assert_eq!(
        fs::read_to_string(slot_a.join("src/edit.txt")).unwrap(),
        "after edit\n"
    );
    assert!(!slot_a.join("src/delete_me.txt").exists());
    assert_eq!(
        fs::read_to_string(slot_a.join("src/added.txt")).unwrap(),
        "brand new\n"
    );
    assert_ne!(
        fs::metadata(slot_a.join("src/make_exec.sh"))
            .unwrap()
            .permissions()
            .mode()
            & 0o111,
        0,
        "make_exec.sh must be executable"
    );
    assert_eq!(
        fs::metadata(slot_a.join("src/drop_exec.sh"))
            .unwrap()
            .permissions()
            .mode()
            & 0o111,
        0,
        "drop_exec.sh must not be executable"
    );

    // Verify `git status --porcelain` shows ONLY the Delta's changes.
    let status_a = git(&slot_a, &["status", "--porcelain"]);
    let mut status_lines: Vec<&str> = status_a.lines().collect();
    status_lines.sort();
    assert_eq!(
        status_lines,
        vec![
            " A src/added.txt",
            " A src/link_added",
            " D src/delete_me.txt",
            " M src/drop_exec.sh",
            " M src/edit.txt",
            " M src/make_exec.sh",
        ],
        "git status in Slot A must show only Delta changes; got:\n{status_a}"
    );

    // 4. Open Slot B concurrently from the SAME seed, anchored at commit2 (different commit, same tree!).
    let b_out = run_vepo(
        &repo,
        &["slot", "create", "delta-b", "--base", &commit2],
        true,
    );
    assert!(
        b_out.status.success(),
        "slot create delta-b failed: {}",
        String::from_utf8_lossy(&b_out.stderr)
    );
    let slot_b = PathBuf::from(String::from_utf8_lossy(&b_out.stdout).trim());
    assert_ne!(slot_a, slot_b);
    assert!(
        slot_b
            .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
            .is_file(),
        "Slot B must reuse the same tree-OID seed even for a different commit OID"
    );
    assert_eq!(git(&slot_b, &["rev-parse", "HEAD"]), commit2);
    assert!(
        git(&slot_b, &["status", "--porcelain"]).is_empty(),
        "Slot B with empty Delta must have completely clean git status"
    );

    // 5. Isolation: edits in Slot A and Slot B do not leak into each other or the seed.
    fs::write(slot_a.join("src/keep.txt"), "mutated in A\n").unwrap();
    fs::write(slot_b.join("src/keep.txt"), "mutated in B\n").unwrap();
    assert_eq!(
        fs::read_to_string(slot_a.join("src/keep.txt")).unwrap(),
        "mutated in A\n"
    );
    assert_eq!(
        fs::read_to_string(slot_b.join("src/keep.txt")).unwrap(),
        "mutated in B\n"
    );
    assert_eq!(
        fs::read_to_string(seed_path.join("src/keep.txt")).unwrap(),
        "unchanged\n"
    );

    // 5b. Verifier item c: the same Delta opened in a live native Slot and a live snapshot
    // Slot gives the same index, the same `git status` and the same tree. (The verifier's
    // comparison released the native Slot first, so it diffed a reverted tree against a
    // live one.) Undo the step-5 scratch write first so both Slots hold only the Delta.
    fs::write(slot_a.join("src/keep.txt"), "unchanged\n").unwrap();
    assert!(run_vepo(&repo, &["slot", "sync", "delta-a"], true)
        .status
        .success());
    let native_skel = state.join("skeletons-native");
    fs::create_dir_all(&native_skel).unwrap();
    let run_native = |args: &[&str]| {
        Command::new(vepo_bin())
            .arg("-C")
            .arg(&repo)
            .args(args)
            .env("VEPO_SKELETON_DIR", &native_skel)
            .env("VEPO_BTRFS_SEED_DIR", &seed_dir)
            .env("VEPO_INDEX_DIR", state.join("index"))
            .env("VEPO_CACHE_DIR", state.join("cache"))
            .env("VEPO_DEP_CACHE_DIR", state.join("deps"))
            .env("VEPO_NO_SHIM", "1")
            .env("VEPO_SLOT_PREWARM", "0")
            .env("VEPO_BTRFS_SNAPSHOT", "0")
            .output()
            .expect("vepo command should execute")
    };
    assert!(
        run_vepo(&repo, &["fork", "delta-a", "delta-a-native"], true)
            .status
            .success()
    );
    let n_out = run_native(&["slot", "create", "delta-a-native"]);
    assert!(
        n_out.status.success(),
        "native slot create failed: {}",
        String::from_utf8_lossy(&n_out.stderr)
    );
    let slot_n = PathBuf::from(String::from_utf8_lossy(&n_out.stdout).trim());
    assert!(!slot_n
        .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
        .exists());
    assert_eq!(
        git(&slot_n, &["ls-files", "-s"]),
        git(&slot_a, &["ls-files", "-s"]),
        "`git ls-files -s` differs between native and snapshot Slot of one Delta"
    );
    let sorted_status = |dir: &Path| {
        let mut v: Vec<String> = git(dir, &["status", "--porcelain", "-uall"])
            .lines()
            .map(str::to_string)
            .collect();
        v.sort();
        v
    };
    assert_eq!(sorted_status(&slot_n), sorted_status(&slot_a));
    assert_eq!(
        tree_listing(&slot_n),
        tree_listing(&slot_a),
        "native and snapshot Slot trees differ for one Delta"
    );
    assert!(run_native(&["slot", "remove", "delta-a-native", "--drop"])
        .status
        .success());

    // 6. Release both slots cleanly.
    assert!(
        run_vepo(&repo, &["slot", "remove", "delta-a", "--drop"], true)
            .status
            .success()
    );
    assert!(
        run_vepo(&repo, &["slot", "remove", "delta-b", "--drop"], true)
            .status
            .success()
    );

    // 6b. Verifier item d on a snapshot Slot: reusing it for another Delta drops the empty
    // directories the previous Delta's added file needed. Both Deltas sit on HEAD (commit2),
    // whose only warm Slot is Slot B's snapshot, so the second one reuses the first's Slot.
    let added_src = td.path().join("dir-added.txt");
    fs::write(&added_src, "added by delta\n").unwrap();
    assert!(run_vepo(&repo, &["new", "dir-a"], true).status.success());
    assert!(run_vepo(
        &repo,
        &[
            "edit",
            "dir-a",
            "newdir/sub/added.txt",
            "--file",
            added_src.to_str().unwrap()
        ],
        true
    )
    .status
    .success());
    let da_out = run_vepo(&repo, &["slot", "create", "dir-a"], true);
    assert!(da_out.status.success());
    let slot_da = PathBuf::from(String::from_utf8_lossy(&da_out.stdout).trim());
    assert!(slot_da
        .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
        .is_file());
    assert!(slot_da.join("newdir/sub/added.txt").is_file());
    assert!(run_vepo(&repo, &["slot", "remove", "dir-a"], true)
        .status
        .success());
    if !slot_da.join("newdir/sub/added.txt").exists() {
        assert!(!slot_da.join("newdir").exists());
    }
    assert!(run_vepo(&repo, &["new", "dir-b"], true).status.success());
    let db_out = run_vepo(&repo, &["slot", "create", "dir-b"], true);
    assert!(db_out.status.success());
    let slot_db = PathBuf::from(String::from_utf8_lossy(&db_out.stdout).trim());
    assert_eq!(slot_db, slot_da, "dir-b should reuse dir-a's snapshot Slot");
    assert!(
        !slot_db.join("newdir").exists(),
        "reused snapshot Slot keeps `newdir` from the previous Delta"
    );
    assert!(git(&slot_db, &["status", "--porcelain", "-uall"]).is_empty());
    assert!(
        run_vepo(&repo, &["slot", "remove", "dir-b", "--drop"], true)
            .status
            .success()
    );
    let _ = run_vepo(&repo, &["drop", "dir-a"], true);

    // 7. Dependency-bearing project must take the existing path even when seed exists & flag is on.
    let dep_repo = td.path().join("dep-repo");
    fs::create_dir_all(&dep_repo).unwrap();
    git(&dep_repo, &["init", "-b", "main"]);
    git(&dep_repo, &["config", "user.name", "Vepo Test"]);
    git(&dep_repo, &["config", "user.email", "test@vepo.dev"]);
    fs::write(dep_repo.join("package.json"), "{\"name\":\"dep-test\"}\n").unwrap();
    fs::write(dep_repo.join("index.js"), "console.log('hi');\n").unwrap();
    git(&dep_repo, &["add", "."]);
    git(&dep_repo, &["commit", "-m", "init dep repo"]);
    let dep_seed = run_vepo(&dep_repo, &["slot", "seed", "--json"], true);
    assert!(dep_seed.status.success());
    let dep_out = run_vepo(&dep_repo, &["slot", "create", "dep-slot"], true);
    assert!(
        dep_out.status.success(),
        "dep slot create failed: {}",
        String::from_utf8_lossy(&dep_out.stderr)
    );
    let dep_slot = PathBuf::from(String::from_utf8_lossy(&dep_out.stdout).trim());
    assert!(
        !dep_slot
            .join(vepo_project::btrfs_snapshot::SLOT_BTRFS_MARKER)
            .exists(),
        "dependency-bearing project must take existing path, not btrfs snapshot"
    );
    assert!(
        run_vepo(&dep_repo, &["slot", "remove", "dep-slot", "--drop"], true)
            .status
            .success()
    );

    // 8. Seed removal works unprivileged.
    let rm_seed = run_vepo(
        &repo,
        &["slot", "seed", "--remove", "--base", &commit1],
        true,
    );
    assert!(
        rm_seed.status.success(),
        "vepo slot seed --remove failed: {}",
        String::from_utf8_lossy(&rm_seed.stderr)
    );
    assert!(!seed_path.exists(), "seed directory should be removed");
    let _ = run_vepo(&dep_repo, &["slot", "seed", "--remove"], true);
    let _ = vepo_project::btrfs_snapshot::remove_subvolume(&slot_a);
    let _ = vepo_project::btrfs_snapshot::remove_subvolume(&slot_b);

    // 9. Corrupt/incomplete seed_dir recovery: pre-create an empty/invalid directory at
    // `seed_dir/<tree_oid>` and verify `vepo slot seed` recovers and builds a valid RO seed.
    fs::create_dir_all(&seed_path).unwrap();
    fs::write(seed_path.join("junk.txt"), "corrupt\n").unwrap();
    assert!(!vepo_project::btrfs_snapshot::is_valid_seed(
        &seed_path, &tree_oid
    ));
    let recover_out = run_vepo(&repo, &["slot", "seed", "--base", &commit1, "--json"], true);
    assert!(
        recover_out.status.success(),
        "build_seed must recover from corrupt seed_dir: {}",
        String::from_utf8_lossy(&recover_out.stderr)
    );
    let recover_json: serde_json::Value =
        serde_json::from_slice(&recover_out.stdout).expect("valid recover seed json");
    assert_eq!(recover_json["reused"].as_bool(), Some(false));
    assert!(vepo_project::btrfs_snapshot::is_valid_seed(
        &seed_path, &tree_oid
    ));
    assert!(
        fs::write(seed_path.join("should_fail.txt"), "nope").is_err(),
        "recovered seed must be read-only"
    );
    assert!(run_vepo(
        &repo,
        &["slot", "seed", "--remove", "--base", &commit1],
        true
    )
    .status
    .success());
}

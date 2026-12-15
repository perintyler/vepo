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

#[cfg(target_os = "linux")]
#[test]
fn btrfs_snapshot_live_correctness_suite() {
    use std::os::unix::fs::PermissionsExt;

    let btrfs_base = std::env::var_os("VEPO_TEST_BTRFS_DIR")
        .map(PathBuf::from)
        .filter(|p| vepo_project::btrfs_snapshot::is_btrfs(p))
        .or_else(|| {
            let p = PathBuf::from("/work");
            vepo_project::btrfs_snapshot::is_btrfs(&p).then_some(p)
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

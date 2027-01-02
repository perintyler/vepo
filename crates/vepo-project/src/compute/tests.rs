use super::*;
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::process::Command;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use tempfile::TempDir;
use vepo_core::{BaseRef, DeltaOp, OpKind, OpTier, Provenance, VepoStore};

fn git(dir: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .args(args)
        .current_dir(dir)
        .env("GIT_AUTHOR_NAME", "Vepo Test")
        .env("GIT_AUTHOR_EMAIL", "test@vepo.dev")
        .env("GIT_COMMITTER_NAME", "Vepo Test")
        .env("GIT_COMMITTER_EMAIL", "test@vepo.dev")
        .output()
        .expect("git command failed to spawn");
    assert!(
        out.status.success(),
        "git {:?} failed: {}",
        args,
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8_lossy(&out.stdout).trim().to_string()
}

fn init_git_repo(files: &[(&str, &str)]) -> (TempDir, VepoStore, String) {
    let dir = TempDir::new().unwrap();
    let root = dir.path();
    git(root, &["init", "-q"]);
    for (rel, content) in files {
        let p = root.join(rel);
        if let Some(parent) = p.parent() {
            fs::create_dir_all(parent).unwrap();
        }
        fs::write(&p, content).unwrap();
    }
    git(root, &["add", "."]);
    git(root, &["commit", "-q", "-m", "initial"]);
    let head = git(root, &["rev-parse", "HEAD"]);
    let store = VepoStore::init(root).unwrap();
    (dir, store, head)
}

fn make_blob_op(store: &VepoStore, path: &str, content: &[u8], executable: bool) -> DeltaOp {
    let blob = store.put_blob(content).unwrap();
    DeltaOp {
        path: path.to_string(),
        tier: OpTier::Blob,
        key: "file:*".to_string(),
        op: OpKind::PutBlob {
            blob,
            executable,
            base_hash: None,
        },
    }
}

fn make_delete_op(path: &str) -> DeltaOp {
    DeltaOp {
        path: path.to_string(),
        tier: OpTier::Blob,
        key: "file:*".to_string(),
        op: OpKind::DeleteFile,
    }
}

fn create_delta(
    store: &VepoStore,
    root: &Path,
    name: &str,
    base_oid: &str,
    ops: Vec<DeltaOp>,
) -> String {
    let d = store
        .create_delta(
            Some(name),
            vec![],
            BaseRef {
                repo_root: root.display().to_string(),
                git_oid: base_oid.to_string(),
            },
            ops,
            Provenance::new("test", name),
        )
        .unwrap();
    d.id.0
}

#[test]
fn concurrent_cold_selectors_share_the_same_base_tree() {
    let (dir, store, head) = init_git_repo(&[("src/lib.rs", "pub fn f() {}")]);
    let root = dir.path();
    create_delta(&store, root, "cold", &head, vec![]);
    let delta = store.resolve("cold").unwrap();
    let cache = BaseMerkleCache::new();
    let barrier = std::sync::Barrier::new(8);
    let cas = store.cas();
    std::thread::scope(|scope| {
        let handles: Vec<_> = (0..8)
            .map(|_| {
                scope.spawn(|| {
                    barrier.wait();
                    cache
                        .input_tree(root, &delta, cas, &InputSpec::FullTree)
                        .unwrap()
                })
            })
            .collect();
        let trees: Vec<_> = handles.into_iter().map(|h| h.join().unwrap()).collect();
        assert!(trees.iter().all(|tree| Arc::ptr_eq(tree, &trees[0])));
    });
}

#[test]
fn virtual_source_uses_the_keyed_tree_for_lookup_listing_and_delta_edits() {
    use crate::vfs_engine::{VfsEngine, VfsError, ROOT_INO};
    let (dir, store, head) = init_git_repo(&[
        ("src/base.rs", "base"),
        ("src/private.txt", "secret"),
        ("gone/only.rs", "deleted"),
        ("private/hidden.txt", "secret"),
    ]);
    let root = dir.path();
    fs::write(root.join("src/base.rs"), "dirty").unwrap();
    create_delta(
        &store,
        root,
        "selected",
        &head,
        vec![
            make_delete_op("gone/only.rs"),
            make_blob_op(&store, "src/fresh.rs", b"new", true),
            make_blob_op(&store, "src/extra.txt", b"hidden", false),
            make_blob_op(&store, "other/extra.txt", b"hidden", false),
        ],
    );
    let delta = store.resolve("selected").unwrap();
    let view = vepo_direct::VirtualView::for_delta(root, &delta, store.cas());
    let tree = BaseMerkleCache::new()
        .input_tree(
            root,
            &delta,
            store.cas(),
            &InputSpec::Globs(vec!["**/*.rs".into()]),
        )
        .unwrap();
    let collision = BTreeMap::from([(
        "src/base.rs/pkg".into(),
        crate::vfs_engine::DeltaEntry::Symlink { target: ".".into() },
    )]);
    assert!(matches!(
        VfsEngine::for_compute(
            &view,
            &crate::MountOpts::default(),
            tree.clone(),
            Arc::new(crate::vfs_engine::PackageLayer::new(
                collision,
                BTreeMap::new()
            )),
        ),
        Err(VfsError::AlreadyExists)
    ));
    let mut fs =
        VfsEngine::for_compute(&view, &crate::MountOpts::default(), tree, Arc::default()).unwrap();
    let list = |fs: &mut VfsEngine, ino| {
        fs.readdir(ino, 0, 0)
            .unwrap()
            .0
            .into_iter()
            .map(|entry| entry.name)
            .collect::<Vec<_>>()
    };
    assert_eq!(list(&mut fs, ROOT_INO), ["src"]);
    for name in [".git", "gone", "private", "other"] {
        assert!(matches!(fs.lookup(ROOT_INO, name), Err(VfsError::NotFound)));
    }
    let src = fs.lookup(ROOT_INO, "src").unwrap().ino;
    assert_eq!(list(&mut fs, src), ["base.rs", "fresh.rs"]);
    for name in ["private.txt", "extra.txt"] {
        assert!(matches!(fs.lookup(src, name), Err(VfsError::NotFound)));
    }
    let base = fs.lookup(src, "base.rs").unwrap();
    assert_eq!(fs.read(base.ino, 0, 100).unwrap(), b"base");
    let fresh = fs.lookup(src, "fresh.rs").unwrap();
    assert_eq!(fs.read(fresh.ino, 0, 100).unwrap(), b"new");
    assert_ne!(fresh.mode & 0o111, 0);
    for file in [base, fresh] {
        assert_eq!(file.mtime_sec, 0);
        assert_eq!(file.mode & 0o222, 0);
        assert!(matches!(
            fs.write(file.ino, 0, b"change"),
            Err(VfsError::PermissionDenied)
        ));
    }
    let scratch = fs.create_file(src, "private.txt", 0o644).unwrap();
    fs.write(scratch.ino, 0, b"local").unwrap();
    assert_eq!(fs.read(scratch.ino, 0, 100).unwrap(), b"local");
    assert!(!fs.source_guard().load(Ordering::Acquire));

    // Force a keyed path missing from the pinned revision. Even if a tool
    // treats the failed lookup as optional, the runner must reject its result.
    let missing = MerkleNode::from_leaves([("missing".to_string(), [0; 32])]);
    let mut broken =
        VfsEngine::for_compute(&view, &crate::MountOpts::default(), missing, Arc::default())
            .unwrap();
    let failed = broken.source_guard();
    assert!(broken.lookup(ROOT_INO, "missing").is_err());
    assert!(failed.load(Ordering::Acquire));
}

#[test]
fn virtual_package_index_shares_only_readonly_inputs() {
    use crate::vfs_engine::{DeltaEntry, PackageLayer, VfsEngine, VfsError, ROOT_INO};
    let (dir, store, head) = init_git_repo(&[("client/package.json", "{}")]);
    let root = dir.path();
    create_delta(&store, root, "d", &head, vec![]);
    let delta = store.resolve("d").unwrap();
    let view = vepo_direct::VirtualView::for_delta(root, &delta, store.cas());
    let tree = BaseMerkleCache::new()
        .input_tree(root, &delta, store.cas(), &InputSpec::FullTree)
        .unwrap();
    let packages = Arc::new(PackageLayer::new(
        BTreeMap::from([
            (
                "client/node_modules/bin".into(),
                DeltaEntry::File {
                    bytes: Arc::new(b"tool".to_vec()),
                    executable: true,
                },
            ),
            (
                "client/node_modules/link".into(),
                DeltaEntry::Symlink {
                    target: "bin".into(),
                },
            ),
        ]),
        BTreeMap::from([(
            "client/package.json".into(),
            std::time::Duration::from_secs(9),
        )]),
    ));
    let open =
        |tree| VfsEngine::for_compute(&view, &crate::MountOpts::default(), tree, packages.clone());
    let mut first = open(tree.clone()).unwrap();
    let mut second = open(tree).unwrap();
    assert_eq!(Arc::strong_count(&packages), 3);
    let private = first.create_file(ROOT_INO, "scratch", 0o644).unwrap();
    first.write(private.ino, 0, b"private").unwrap();
    assert!(matches!(
        second.lookup(ROOT_INO, "scratch"),
        Err(VfsError::NotFound)
    ));
    for fs in [&mut first, &mut second] {
        let client = fs.lookup(ROOT_INO, "client").unwrap().ino;
        assert_eq!(fs.lookup(client, "package.json").unwrap().mtime_sec, 9);
        let modules = fs.lookup(client, "node_modules").unwrap().ino;
        let names: Vec<_> = fs
            .readdir(modules, 0, 0)
            .unwrap()
            .0
            .into_iter()
            .map(|entry| entry.name)
            .collect();
        assert_eq!(names, ["bin", "link"]);
        let bin = fs.lookup(modules, "bin").unwrap();
        assert_ne!(bin.mode & 0o111, 0);
        assert_eq!(fs.read(bin.ino, 0, 100).unwrap(), b"tool");
        assert!(matches!(
            fs.write(bin.ino, 0, b"changed"),
            Err(VfsError::PermissionDenied)
        ));
        let link = fs.lookup(modules, "link").unwrap();
        assert_eq!(fs.readlink(link.ino).unwrap(), "bin");
    }
    drop((first, second));
    assert_eq!(Arc::strong_count(&packages), 1);
    let collision = MerkleNode::from_leaves([("client/node_modules/bin".into(), [0; 32])]);
    assert!(matches!(open(collision), Err(VfsError::AlreadyExists)));
}

fn basic_step(name: &str, cmd: &str) -> ComputeSpec {
    ComputeSpec {
        name: name.to_string(),
        command: vec!["sh".into(), "-c".into(), cmd.into()],
        inputs: InputSpec::FullTree,
        outputs: vec![],
        deps: vec![],
        env: BTreeMap::new(),
        readonly_paths: vec![],
        toolchain: ToolchainSpec::default(),
        cacheable: true,
    }
}

#[test]
fn plan_validation_rejects_invalid_dags_and_sorts_valid_dag() {
    // Valid diamond DAG: a -> b, a -> c, b & c -> d
    let json = r#"{
        "steps": [
            {"name": "d", "command": ["echo", "d"], "deps": ["b", "c"]},
            {"name": "b", "command": ["echo", "b"], "deps": ["a"]},
            {"name": "c", "command": ["echo", "c"], "deps": ["a"]},
            {"name": "a", "command": ["echo", "a"], "outputs": ["dist/a.out"]}
        ]
    }"#;
    let plan = ComputePlan::from_json_str(json).unwrap();
    let order = plan.validate().unwrap();
    let names: Vec<&str> = order.iter().map(|&i| plan.steps[i].name.as_str()).collect();
    assert_eq!(names[0], "a");
    assert_eq!(names[3], "d");

    // Empty name
    let mut bad = plan.clone();
    bad.steps[0].name = "  ".into();
    assert!(bad.validate().is_err());

    // Duplicate name
    let mut dup = plan.clone();
    dup.steps[1].name = "a".into();
    assert!(dup.validate().is_err());

    // Unknown dep
    let mut unk = plan.clone();
    unk.steps[0].deps.push("ghost".into());
    assert!(unk.validate().is_err());

    // Cycle: a -> d -> b -> a
    let mut cyc = plan.clone();
    cyc.steps[3].deps.push("d".into());
    assert!(cyc.validate().is_err());

    // Invalid output path
    let mut bad_out = plan.clone();
    bad_out.steps[3].outputs = vec!["../escape".into()];
    assert!(bad_out.validate().is_err());

    let mut git_out = plan.clone();
    git_out.steps[3].outputs = vec![".git/hooks".into()];
    assert!(git_out.validate().is_err());
}

#[test]
fn multi_variant_coexistence_does_not_thrash() {
    let (dir, store, head) = init_git_repo(&[("src/val.txt", "base\n")]);
    let root = dir.path();

    create_delta(
        &store,
        root,
        "variant-a",
        &head,
        vec![make_blob_op(&store, "src/val.txt", b"alpha\n", false)],
    );
    create_delta(
        &store,
        root,
        "variant-b",
        &head,
        vec![make_blob_op(&store, "src/val.txt", b"beta\n", false)],
    );

    let mut step = basic_step(
        "emit",
        "mkdir -p out && cat src/val.txt > out/res.txt && cat out/res.txt",
    );
    step.outputs = vec!["out/res.txt".into()];
    let plan = ComputePlan { steps: vec![step] };

    let engine = ComputeEngine::open(root).unwrap();

    // Cold run for A and B
    let r_a1 = engine.run_plan(&store, "variant-a", &plan).unwrap();
    assert_eq!(r_a1[0].status, StepStatus::Executed);
    assert_eq!(r_a1[0].stdout.trim(), "alpha");

    let r_b1 = engine.run_plan(&store, "variant-b", &plan).unwrap();
    assert_eq!(r_b1[0].status, StepStatus::Executed);
    assert_eq!(r_b1[0].stdout.trim(), "beta");

    // Re-run A then B: BOTH must hit the cache (no thrashing!)
    let r_a2 = engine.run_plan(&store, "variant-a", &plan).unwrap();
    assert_eq!(r_a2[0].status, StepStatus::CacheHit);
    assert_eq!(r_a2[0].stdout.trim(), "alpha");
    assert_eq!(r_a2[0].artifact_digest, r_a1[0].artifact_digest);

    let r_b2 = engine.run_plan(&store, "variant-b", &plan).unwrap();
    assert_eq!(r_b2[0].status, StepStatus::CacheHit);
    assert_eq!(r_b2[0].stdout.trim(), "beta");
    assert_eq!(r_b2[0].artifact_digest, r_b1[0].artifact_digest);

    let stats = engine.stats().unwrap();
    assert_eq!(stats.action_count, 2);
    assert_eq!(stats.total_hits, 2);
}

#[test]
fn cross_rebase_divergent_base_cache_hit() {
    let (dir, store, base1) = init_git_repo(&[
        ("src/app.txt", "hello-v1\n"),
        ("docs/readme.md", "docs-v1\n"),
    ]);
    let root = dir.path();

    // Advance git HEAD to a different commit touching an unrelated file (simulating rebase/divergent base).
    fs::write(root.join("docs/readme.md"), "docs-v2-unrelated\n").unwrap();
    git(root, &["add", "docs/readme.md"]);
    git(root, &["commit", "-q", "-m", "unrelated docs update"]);
    let base2 = git(root, &["rev-parse", "HEAD"]);
    assert_ne!(base1, base2);

    // Delta 1 anchored at base1; Delta 2 anchored at base2 — identical `src/` contents!
    create_delta(
        &store,
        root,
        "d-base1",
        &base1,
        vec![make_blob_op(
            &store,
            "src/app.txt",
            b"shared-content\n",
            false,
        )],
    );
    create_delta(
        &store,
        root,
        "d-base2",
        &base2,
        vec![make_blob_op(
            &store,
            "src/app.txt",
            b"shared-content\n",
            false,
        )],
    );

    let mut step = basic_step("check-src", "cat src/app.txt");
    step.inputs = InputSpec::PathPrefixes(vec!["src".into()]);
    let plan = ComputePlan { steps: vec![step] };

    let engine = ComputeEngine::open(root).unwrap();

    let r1 = engine.run_plan(&store, "d-base1", &plan).unwrap();
    assert_eq!(r1[0].status, StepStatus::Executed);
    assert_eq!(r1[0].stdout.trim(), "shared-content");

    // Different base_oid, identical input content -> MUST be CacheHit!
    let r2 = engine.run_plan(&store, "d-base2", &plan).unwrap();
    assert_eq!(r2[0].status, StepStatus::CacheHit);
    assert_eq!(r2[0].compute_key, r1[0].compute_key);
    assert_eq!(r2[0].stdout.trim(), "shared-content");
}

#[test]
fn selected_and_complete_workspaces_never_reuse_each_others_verdicts() {
    for selected_first in [false, true] {
        let (dir, store, head) = init_git_repo(&[("src/value", "one\n"), ("note", "visible\n")]);
        let root = dir.path();
        create_delta(&store, root, "base", &head, vec![]);
        let unrelated = create_delta(
            &store,
            root,
            "unrelated",
            &head,
            vec![make_blob_op(&store, "note", b"changed\n", false)],
        );
        let changed = create_delta(
            &store,
            root,
            "changed",
            &head,
            vec![make_blob_op(&store, "src/value", b"two\n", false)],
        );
        let native = ComputeEngine::open(root).unwrap();
        let selected = ComputeEngine::open_selected(root).unwrap();
        for inputs in [
            InputSpec::PathPrefixes(vec!["src".into()]),
            InputSpec::Globs(vec!["src/*".into()]),
            InputSpec::FullTree,
        ] {
            // Same recipe, same hashed files. Only the selected workspace
            // actually omits note when the selector excludes it.
            let full = inputs == InputSpec::FullTree;
            let mut step = basic_step(
                "read",
                "cat src/value && if test -e note; then cat note; fi",
            );
            step.inputs = inputs;
            let plan = ComputePlan { steps: vec![step] };
            let run = |engine: &ComputeEngine, label: &str| {
                let mut reports = engine.run_plan(&store, label, &plan).unwrap();
                assert_eq!(reports.len(), 1);
                let report = reports.pop().unwrap();
                assert_eq!(report.exit_code, 0, "{}", report.stderr);
                report
            };
            let (projected, complete) = if selected_first {
                (run(&selected, "base"), run(&native, "base"))
            } else {
                let complete = run(&native, "base");
                (run(&selected, "base"), complete)
            };
            assert_eq!(projected.status, StepStatus::Executed);
            assert_eq!(complete.status, StepStatus::Executed);
            assert_ne!(projected.compute_key, complete.compute_key);
            assert_eq!(complete.stdout, "one\nvisible\n");
            assert_eq!(
                projected.stdout,
                if full { "one\nvisible\n" } else { "one\n" }
            );
            for (engine, first) in [(&native, &complete), (&selected, &projected)] {
                let hit = run(engine, "base");
                assert_eq!(hit.status, StepStatus::CacheHit);
                assert_eq!(hit.stdout, first.stdout);
                assert_eq!(hit.compute_key, first.compute_key);
            }
            let other = run(&selected, "unrelated");
            assert_eq!(other.delta_id, unrelated);
            if full {
                assert_eq!(other.status, StepStatus::Executed);
                assert_eq!(other.stdout, "one\nchanged\n");
            } else {
                assert_eq!(other.status, StepStatus::CacheHit);
                assert_eq!(other.compute_key, projected.compute_key);
                assert_eq!(other.stdout, "one\n");
            }
            let edit = run(&selected, "changed");
            assert_eq!(edit.delta_id, changed);
            assert_eq!(edit.status, StepStatus::Executed);
            assert_ne!(edit.compute_key, projected.compute_key);
            assert_eq!(edit.stdout, if full { "two\nvisible\n" } else { "two\n" });
        }
    }
}

#[test]
fn selected_plan_matches_isolated_steps_for_overlapping_and_disjoint_inputs() {
    let (dir, store, head) = init_git_repo(&[
        ("src/main.rs", "main"),
        ("src/pkg/lib.rs", "old"),
        ("src/pkg/note", "note"),
        ("src/pkg/gone.rs", "gone"),
        ("docs/index", "docs"),
    ]);
    let root = dir.path();
    let id = create_delta(
        &store,
        root,
        "edited",
        &head,
        vec![
            make_blob_op(&store, "src/pkg/lib.rs", b"edited", false),
            make_blob_op(&store, "src/pkg/new.rs", b"new", true),
            make_delete_op("src/pkg/gone.rs"),
        ],
    );
    fs::write(root.join("docs/index"), "dirty").unwrap();
    let delta = store.resolve(&id).unwrap();
    let view = vepo_direct::VirtualView::for_delta(root, &delta, store.cas());
    let cases = [
        (
            "source",
            InputSpec::PathPrefixes(vec!["src".into()]),
            "maineditednotenew",
        ),
        (
            "package",
            InputSpec::PathPrefixes(vec!["src/pkg".into()]),
            "editednotenew",
        ),
        (
            "rust",
            InputSpec::Globs(vec!["src/**/*.rs".into()]),
            "maineditednew",
        ),
        ("docs", InputSpec::PathPrefixes(vec!["docs".into()]), "docs"),
    ];
    let mut steps = Vec::new();
    let mut expected = BTreeMap::new();
    for (name, inputs, output) in cases {
        let mut step = basic_step(
            name,
            r#"set -e
            for path in src/main.rs src/pkg/lib.rs src/pkg/note src/pkg/new.rs src/pkg/gone.rs docs/index; do
                if test -f "$path"; then cat "$path"; fi
            done > result
            cat result"#,
        );
        step.inputs = inputs;
        step.outputs.push("result".into());
        let single = ComputePlan {
            steps: vec![step.clone()],
        };
        let engine = ComputeEngine::open_selected(root).unwrap();
        let report = engine
            .run_plan(&store, &id, &single)
            .unwrap()
            .pop()
            .unwrap();
        assert_eq!(report.status, StepStatus::Executed, "{}", report.stderr);
        assert_eq!(report.stdout, output);
        assert_eq!(
            report.input_digest,
            compute_input_digest(&view, &step.inputs, &BTreeMap::new(), None).unwrap()
        );
        assert!(report.artifact_digest.is_some());
        expected.insert(name, report);
        steps.push(step);
    }

    // Cold plan execution must not be satisfied by any of the isolated actions.
    let engine = ComputeEngine::open_selected(root).unwrap();
    engine.prune(0).unwrap();
    let plan = ComputePlan { steps };
    for status in [StepStatus::Executed, StepStatus::CacheHit] {
        let batch = engine
            .run_batch(&store, std::slice::from_ref(&id), &plan, 2)
            .unwrap();
        let reports = &batch.reports[&id];
        let mut remaining = expected.clone();
        for report in reports {
            let single = remaining.remove(report.step_name.as_str()).unwrap();
            assert_eq!(report.status, status, "{}", report.stderr);
            assert_eq!(report.compute_key, single.compute_key);
            assert_eq!(report.recipe_digest, single.recipe_digest);
            assert_eq!(report.input_digest, single.input_digest);
            assert_eq!(report.artifact_digest, single.artifact_digest);
            assert_eq!(report.stdout, single.stdout);
            assert_eq!(report.exit_code, 0);
        }
        assert!(remaining.is_empty());
    }
}

#[test]
fn selected_workspace_rejects_unselected_path_conflicts_before_cache_lookup() {
    let (dir, store, head) = init_git_repo(&[("src/value", "one\n"), ("note", "file")]);
    let root = dir.path();
    create_delta(&store, root, "valid", &head, vec![]);
    // Both candidates select identical bytes, but the second writes a child
    // of a tracked file without deleting the file first.
    create_delta(
        &store,
        root,
        "invalid",
        &head,
        vec![make_blob_op(&store, "note/child", b"content", false)],
    );
    let engine = ComputeEngine::open_selected(root).unwrap();
    let mut step = basic_step("read", "cat src/value");
    step.inputs = InputSpec::PathPrefixes(vec!["src".into()]);
    let plan = ComputePlan { steps: vec![step] };
    let reject = || {
        let before = engine.stats().unwrap();
        let err = engine.run_plan(&store, "invalid", &plan).unwrap_err();
        assert!(err.to_string().contains("path conflict"), "{err}");
        let after = engine.stats().unwrap();
        assert_eq!(after.action_count, before.action_count);
        assert_eq!(after.total_hits, before.total_hits);
    };

    reject();
    let warm = engine.run_plan(&store, "valid", &plan).unwrap();
    assert_eq!(warm[0].status, StepStatus::Executed);
    assert_eq!(warm[0].exit_code, 0);
    reject();
}

#[test]
fn selected_workspace_refuses_unpinned_and_observed_inputs_before_a_warm_hit() {
    let (dir, store, head) = init_git_repo(&[("src/value", "one\n")]);
    let root = dir.path();
    create_delta(&store, root, "pinned", &head, vec![]);
    create_delta(&store, root, "unborn", "UNBORN", vec![]);
    let selected = ComputeEngine::open_selected(root).unwrap();
    let native = ComputeEngine::open(root).unwrap();
    let mut step = basic_step("read", "cat src/value");
    step.inputs = InputSpec::PathPrefixes(vec!["src".into()]);
    let pinned = ComputePlan {
        steps: vec![step.clone()],
    };
    let mut observed = step;
    observed.inputs = InputSpec::Observed {
        always_keyed: vec![],
        ignored: vec![],
    };
    let traced = ComputePlan {
        steps: vec![observed],
    };
    // The unpinned view has identical src bytes. The observed selector is
    // valid in the native executor and already has a successful entry.
    assert_eq!(
        selected.run_plan(&store, "pinned", &pinned).unwrap()[0].exit_code,
        0
    );
    assert_eq!(
        native.run_plan(&store, "pinned", &traced).unwrap()[0].exit_code,
        0
    );
    let before = selected.stats().unwrap();
    for (label, plan) in [("unborn", &pinned), ("pinned", &traced)] {
        let err = selected.run_plan(&store, label, plan).unwrap_err();
        assert!(matches!(err, ComputeError::InvalidPlan(_)), "{err}");
    }
    let after = selected.stats().unwrap();
    assert_eq!(after.action_count, before.action_count);
    assert_eq!(after.total_hits, before.total_hits);
}

#[test]
fn early_cutoff_skips_downstream_when_upstream_artifact_unchanged() {
    let (dir, store, head) = init_git_repo(&[
        ("src/code.txt", "# initial comment\nVALUE=42\n"),
        (
            "tests/verify.sh",
            "grep -q '^VALUE=42$' dist/compiled.txt && echo PASS\n",
        ),
    ]);
    let root = dir.path();

    // Delta 1: original source
    create_delta(&store, root, "ec-1", &head, vec![]);
    // Delta 2: comment-only change to src/code.txt
    create_delta(
        &store,
        root,
        "ec-2",
        &head,
        vec![make_blob_op(
            &store,
            "src/code.txt",
            b"# updated comment only!\nVALUE=42\n",
            false,
        )],
    );

    // Step 1 ("build") strips comments from src/code.txt -> dist/compiled.txt
    let mut build = basic_step(
        "build",
        "mkdir -p dist && grep -v '^#' src/code.txt > dist/compiled.txt",
    );
    build.inputs = InputSpec::PathPrefixes(vec!["src".into()]);
    build.outputs = vec!["dist/compiled.txt".into()];

    // Step 2 ("test") depends on "build" and only keys on `tests/` + upstream artifact digest!
    let mut test_step = basic_step("test", "sh tests/verify.sh");
    test_step.inputs = InputSpec::PathPrefixes(vec!["tests".into()]);
    test_step.deps = vec!["build".into()];

    let plan = ComputePlan {
        steps: vec![build, test_step],
    };

    let engine = ComputeEngine::open(root).unwrap();

    // Run on ec-1: both build and test execute.
    let r1 = engine.run_plan(&store, "ec-1", &plan).unwrap();
    assert_eq!(r1[0].step_name, "build");
    assert_eq!(r1[0].status, StepStatus::Executed);
    assert_eq!(r1[1].step_name, "test");
    assert_eq!(r1[1].status, StepStatus::Executed);
    assert_eq!(r1[1].stdout.trim(), "PASS");

    // Run on ec-2 (comment-only change):
    // - `build` MUST re-execute (input changed) and produce identical artifact_digest.
    // - `test` MUST get EarlyCutoff (upstream rebuilt with identical output digest -> skipped!).
    let r2 = engine.run_plan(&store, "ec-2", &plan).unwrap();
    assert_eq!(r2[0].step_name, "build");
    assert_eq!(r2[0].status, StepStatus::Executed);
    assert_eq!(r2[0].artifact_digest, r1[0].artifact_digest);

    assert_eq!(r2[1].step_name, "test");
    assert_eq!(r2[1].status, StepStatus::EarlyCutoff);
    assert_eq!(r2[1].compute_key, r1[1].compute_key);
    assert_eq!(r2[1].stdout.trim(), "PASS");
}

// Only the parent writes the gate, outside the input tree and job sandbox.
// The loop bound turns a scheduler deadlock into a distinct exit code.
fn gated_failure(gate: &Path) -> ComputeSpec {
    let mut step = basic_step(
        "check",
        r#"read label < value || exit 98
        if [ "$label" = B ]; then echo free; exit 0; fi
        i=0
        until [ -r "$GATE" ]; do
            i=$((i + 1))
            [ "$i" -le 200 ] || exit 99
            sleep 0.05
        done
        echo released
        exit 7"#,
    );
    step.env
        .insert("GATE".into(), gate.to_str().unwrap().into());
    step
}

#[test]
fn duplicate_actions_leave_a_worker_for_an_independent_delta() {
    let (dir, store, head) = init_git_repo(&[("value", "A\n")]);
    let root = dir.path();
    let a = create_delta(&store, root, "a", &head, vec![]);
    let peer = create_delta(&store, root, "peer", &head, vec![]);
    let b = create_delta(
        &store,
        root,
        "b",
        &head,
        vec![make_blob_op(&store, "value", b"B\n", false)],
    );
    let batch =
        engine::PinnedBatch::resolve(&store, &["a".into(), "peer".into(), "b".into()]).unwrap();
    let engine = ComputeEngine::open(root).unwrap();
    let signals = TempDir::new().unwrap();
    let gate = signals.path().join("b-finished");
    let mut child = basic_step("child", "cat value");
    child.deps.push("check".into());
    let plan = ComputePlan {
        steps: vec![gated_failure(&gate), child],
    };

    // If the duplicate consumes the second worker, B cannot release A.
    let result = engine
        .run_pinned_observed(&batch, &plan, 2, |label, step| {
            if label == "b" && step.step_name == "check" {
                fs::write(&gate, b"done").unwrap();
            }
            Ok(())
        })
        .unwrap();
    let free = &result.reports["b"];
    assert_eq!(free[0].delta_id, b);
    assert_eq!(free[0].stdout, "free\n");
    assert_eq!(free[1].stdout, "B\n");
    assert_eq!(result.failed_count, 4);
    assert_eq!(result.executed_count, 3);
    assert_eq!(result.coalesced_count, 1);
    let statuses = [
        result.reports["a"][0].status,
        result.reports["peer"][0].status,
    ];
    assert!(statuses.contains(&StepStatus::InflightCoalesced));
    assert!(statuses.contains(&StepStatus::Executed));
    let key = &result.reports["a"][0].compute_key;
    assert_ne!(key, &free[0].compute_key);
    for (label, id) in [("a", a), ("peer", peer)] {
        let reports = &result.reports[label];
        assert_eq!(reports.len(), 2);
        assert_eq!(reports[0].delta_id, id);
        assert_eq!(&reports[0].compute_key, key);
        assert_eq!(reports[0].exit_code, 7);
        assert_eq!(reports[0].stdout, "released\n");
        assert_eq!(reports[1].delta_id, id);
        assert_eq!(reports[1].status, StepStatus::SkippedFailedDep);
    }
    let retry = engine.run_plan(&store, "peer", &plan).unwrap();
    assert_eq!(retry[0].status, StepStatus::Executed);
    assert_eq!(retry[0].exit_code, 7);
    assert_eq!(retry[1].status, StepStatus::SkippedFailedDep);
    assert_eq!(engine.stats().unwrap().action_count, 2);
}

#[test]
fn retained_batch_shares_selected_inputs_without_publishing_children() {
    let (dir, store, head) = init_git_repo(&[
        ("src/a", "one\n"),
        ("src/b", "two\n"),
        ("note", "x"),
        ("other", "y"),
    ]);
    let root = dir.path();
    create_delta(&store, root, "base", &head, vec![]);
    let parent = store.resolve("base").unwrap();
    let rows =
        [("first", "note"), ("second", "other"), ("changed", "src/b")].map(|(name, path)| {
            let child = vepo_core::Delta::new(
                vec![parent.id.clone()],
                parent.base.clone(),
                vec![make_delete_op(path)],
                vec![],
                Provenance::new("test", name),
            );
            (String::from(name), child)
        });
    let group = store
        .store_variant_group("base", &parent.id, &rows)
        .unwrap();
    assert!(store.delete_ref_if_matches("base", &parent.id).unwrap());
    let labels = ["second", "changed", "first"].map(String::from);
    let batch = engine::PinnedBatch::resolve_group(&store, &group, &labels).unwrap();
    let mut step = basic_step("read", "cat src/*");
    step.inputs = InputSpec::PathPrefixes(vec!["src".into()]);
    let plan = ComputePlan { steps: vec![step] };
    let engine = ComputeEngine::open_selected(root).unwrap();

    // Only the third deletion affects the selected workspace. A hit must
    // still identify the requesting child, including on a fully warm run.
    for expected_executions in [2, 0] {
        let result = engine.run_pinned(&batch, &plan, 2).unwrap();
        assert_eq!(result.failed_count, 0);
        assert_eq!(result.executed_count, expected_executions);
        assert_eq!(
            result.cache_hit_count + result.coalesced_count,
            3 - expected_executions
        );
        assert_eq!(result.reports.len(), 3);
        for (name, child) in &rows {
            let reports = &result.reports[name];
            assert_eq!(reports.len(), 1);
            assert_eq!(reports[0].delta_id, child.id.as_str());
            assert_eq!(
                reports[0].stdout,
                if name == "changed" {
                    "one\n"
                } else {
                    "one\ntwo\n"
                }
            );
            assert!(store.resolve(child.id.as_str()).is_err());
        }
        assert!(store.list_refs().unwrap().is_empty());
    }
}

#[test]
fn batch_only_policy_isolates_identical_recipes_and_distinct_inputs() {
    let (dir, store, head) = init_git_repo(&[("value", "one\n")]);
    let root = dir.path();
    let a = create_delta(&store, root, "a", &head, vec![]);
    let b = create_delta(&store, root, "b", &head, vec![]);
    let c = create_delta(
        &store,
        root,
        "c",
        &head,
        vec![make_blob_op(&store, "value", b"two\n", false)],
    );
    let batch =
        engine::PinnedBatch::resolve(&store, &["a".into(), "b".into(), "c".into()]).unwrap();
    let engine = ComputeEngine::open(root)
        .unwrap()
        .with_batch_only_steps(vec!["temporary".into()]);
    // Names alone do not distinguish action keys. A completed persistent
    // result cannot satisfy the temporary step, or vice versa.
    let plan = ComputePlan {
        steps: vec![
            basic_step("temporary", "cat value"),
            basic_step("persistent", "cat value"),
        ],
    };
    for warm in [false, true] {
        let result = engine.run_pinned(&batch, &plan, 1).unwrap();
        assert_eq!(result.failed_count, 0);
        assert_eq!(result.executed_count, if warm { 2 } else { 4 });
        assert_eq!(result.cache_hit_count, if warm { 4 } else { 2 });
        assert_eq!(result.coalesced_count, 0);
        let mut temporary_hits = 0;
        let mut persistent_hits = 0;
        for (label, id, value) in [("a", &a, "one\n"), ("b", &b, "one\n"), ("c", &c, "two\n")] {
            let reports = &result.reports[label];
            assert_eq!(reports.len(), 2);
            for report in reports {
                assert_eq!(&report.delta_id, id);
                assert_eq!(report.stdout, value);
                match report.step_name.as_str() {
                    "temporary" if report.status == StepStatus::BatchHit => {
                        assert_ne!(label, "c");
                        temporary_hits += 1;
                    }
                    "temporary" => assert_eq!(report.status, StepStatus::Executed),
                    "persistent" if report.status == StepStatus::CacheHit => {
                        assert!(warm || label != "c");
                        persistent_hits += 1;
                    }
                    "persistent" => assert_eq!(report.status, StepStatus::Executed),
                    name => panic!("unexpected step {name}"),
                }
            }
        }
        assert_eq!(temporary_hits, 1);
        assert_eq!(persistent_hits, if warm { 3 } else { 1 });
        assert_eq!(engine.stats().unwrap().action_count, 2);
    }
}

#[test]
fn batch_only_concurrent_invocations_keep_separate_leaders_and_observers() {
    use std::sync::{Condvar, Mutex};

    let (dir, store, head) = init_git_repo(&[("value", "one\n")]);
    let root = dir.path();
    let ids = ["a", "b", "c", "d"].map(|name| create_delta(&store, root, name, &head, vec![]));
    let engine = ComputeEngine::open(root)
        .unwrap()
        .with_batch_only_steps(vec!["check".into()]);
    let plan = ComputePlan {
        steps: vec![basic_step("check", "pwd")],
    };
    let leaders = Mutex::new(0);
    let entered = Condvar::new();
    let run = |labels: [&str; 2], expected: &[String]| {
        let local = VepoStore::open(root).unwrap();
        let batch = engine::PinnedBatch::resolve(&local, &labels.map(String::from)).unwrap();
        let seen = Mutex::new(BTreeMap::new());
        let result = engine
            .run_pinned_observed(&batch, &plan, 2, |label, report| {
                assert!(seen
                    .lock()
                    .unwrap()
                    .insert(label.to_owned(), report.clone())
                    .is_none());
                if report.status == StepStatus::Executed {
                    // Keep both invocations live after publishing their local result.
                    // The timeout only bounds a missing leader or deadlock.
                    let mut count = leaders.lock().unwrap();
                    *count += 1;
                    entered.notify_all();
                    let (count, _) = entered
                        .wait_timeout_while(count, std::time::Duration::from_secs(30), |n| *n < 2)
                        .unwrap();
                    assert_eq!(*count, 2);
                }
                Ok(())
            })
            .unwrap();
        assert_eq!(result.failed_count, 0);
        assert_eq!(result.executed_count, 1);
        assert_eq!(result.cache_hit_count + result.coalesced_count, 1);
        let reports = seen.into_inner().unwrap();
        assert_eq!(reports.len(), 2);
        for (label, id) in labels.into_iter().zip(expected) {
            assert_eq!(&reports[label].delta_id, id);
            assert_eq!(reports[label], result.reports[label][0]);
            assert_ne!(reports[label].status, StepStatus::CacheHit);
        }
        assert_eq!(reports[labels[0]].stdout, reports[labels[1]].stdout);
        reports[labels[0]].stdout.clone()
    };
    std::thread::scope(|scope| {
        let left = scope.spawn(|| run(["a", "b"], &ids[..2]));
        let right = run(["c", "d"], &ids[2..]);
        assert_ne!(
            left.join().unwrap(),
            right,
            "expected separate job directories"
        );
    });
    assert_eq!(engine.stats().unwrap().action_count, 0);
}
#[test]
fn batch_only_rechecks_artifacts_before_delivering_a_serial_hit() {
    let (dir, store, head) = init_git_repo(&[("value", "one\n")]);
    let root = dir.path();
    let ids = ["a", "b"].map(|name| create_delta(&store, root, name, &head, vec![]));
    let batch = engine::PinnedBatch::resolve(&store, &ids).unwrap();
    let engine = ComputeEngine::open(root)
        .unwrap()
        .with_batch_only_steps(vec!["produce".into()]);
    let mut step = basic_step("produce", "cat value > out.txt");
    step.outputs.push("out.txt".into());
    let plan = ComputePlan { steps: vec![step] };

    // One worker guarantees that the first observer finishes before reuse.
    // Keep the length unchanged to exercise verification of the file contents.
    let delivered = std::sync::Mutex::new(Vec::new());
    let err = engine
        .run_pinned_observed(&batch, &plan, 1, |_, report| {
            let mut statuses = delivered.lock().unwrap();
            statuses.push(report.status);
            if statuses.len() == 1 {
                let digest = report
                    .artifact_digest
                    .as_deref()
                    .expect("producer artifact");
                let path = engine
                    .store()
                    .cas()
                    .artifact_dir(digest)
                    .join("files/out.txt");
                assert_eq!(fs::read(&path)?, b"one\n");
                fs::write(path, b"two\n")?;
            }
            Ok(())
        })
        .unwrap_err();
    assert!(matches!(err, ComputeError::ArtifactIntegrity(_)), "{err}");
    assert_eq!(delivered.into_inner().unwrap(), [StepStatus::Executed]);
}

#[test]
fn batch_only_failures_execute_again_and_skip_each_dependent() {
    let (dir, store, head) = init_git_repo(&[("value", "one\n")]);
    let root = dir.path();
    let ids = ["a", "b"].map(|name| create_delta(&store, root, name, &head, vec![]));
    let engine = ComputeEngine::open(root)
        .unwrap()
        .with_batch_only_steps(vec!["check".into()]);
    let mut child = basic_step("after", "true");
    child.deps.push("check".into());
    let plan = ComputePlan {
        steps: vec![basic_step("check", "exit 7"), child],
    };
    // With one worker the second request arrives after the first failure.
    let result = engine.run_batch(&store, &ids, &plan, 1).unwrap();
    assert_eq!(result.executed_count, 2);
    assert_eq!(result.cache_hit_count, 0);
    assert_eq!(result.coalesced_count, 0);
    for id in &ids {
        let reports = &result.reports[id];
        assert_eq!(reports[0].status, StepStatus::Executed);
        assert_eq!(reports[0].exit_code, 7);
        assert_eq!(reports[1].status, StepStatus::SkippedFailedDep);
    }
    assert_eq!(engine.stats().unwrap().action_count, 0);
}

#[test]
fn batch_only_rejects_invalid_steps_before_running_their_prerequisite() {
    let (dir, store, head) = init_git_repo(&[("value", "one\n")]);
    let id = create_delta(&store, dir.path(), "input", &head, vec![]);
    let batch = engine::PinnedBatch::resolve(&store, &[id]).unwrap();
    let mut step = basic_step("check", "cat value");
    step.deps.push("prepare".into());
    let mut disabled = step.clone();
    disabled.cacheable = false;
    let mut observed = step.clone();
    observed.inputs = InputSpec::Observed {
        always_keyed: vec![],
        ignored: vec![],
    };
    for (name, step) in [("missing", step), ("check", disabled), ("check", observed)] {
        let engine = ComputeEngine::open(dir.path())
            .unwrap()
            .with_batch_only_steps(vec![name.into()]);
        let plan = ComputePlan {
            steps: vec![basic_step("prepare", "true"), step],
        };
        plan.validate().unwrap();
        let reports = AtomicUsize::new(0);
        let err = engine
            .run_pinned_observed(&batch, &plan, 1, |_, _| {
                reports.fetch_add(1, Ordering::Relaxed);
                Ok(())
            })
            .unwrap_err();
        assert!(matches!(err, ComputeError::InvalidPlan(_)), "{err}");
        assert_eq!(reports.load(Ordering::Relaxed), 0);
        assert_eq!(engine.stats().unwrap().action_count, 0);
    }
}

#[test]
fn shared_action_reports_each_requested_step_name() {
    let (dir, store, head) = init_git_repo(&[("value", "A\n")]);
    create_delta(&store, dir.path(), "one", &head, vec![]);
    let batch = engine::PinnedBatch::resolve(&store, &["one".into()]).unwrap();
    let engine = ComputeEngine::open(dir.path()).unwrap();
    let signals = TempDir::new().unwrap();
    let gate = signals.path().join("free");
    let check = gated_failure(&gate);
    let mut alias = check.clone();
    alias.name = "alias".into();
    let plan = ComputePlan {
        steps: vec![check, alias, basic_step("independent", "true")],
    };
    let result = engine
        .run_pinned_observed(&batch, &plan, 2, |_, step| {
            if step.step_name == "independent" {
                fs::write(&gate, b"done").unwrap();
            }
            Ok(())
        })
        .unwrap();
    let reports = &result.reports["one"];
    assert_eq!(
        reports
            .iter()
            .map(|r| r.step_name.as_str())
            .collect::<Vec<_>>(),
        ["check", "alias", "independent"]
    );
    assert_eq!(reports[0].compute_key, reports[1].compute_key);
    assert_eq!((reports[0].exit_code, reports[1].exit_code), (7, 7));
    assert_eq!(result.coalesced_count, 1);
    assert_eq!(result.executed_count, 2);
}

#[test]
fn singleflight_deduplicates_eight_concurrent_misses() {
    let (dir, store, head) = init_git_repo(&[("src/input.txt", "shared\n")]);
    let root = dir.path();

    let mut delta_names = Vec::new();
    for i in 0..8 {
        let name = format!("sf-{i}");
        // Each delta has a distinct ref name but identical `src/input.txt` content!
        create_delta(&store, root, &name, &head, vec![]);
        delta_names.push(name);
    }

    // Use a marker file outside the workspace? No — count executions via an atomic in a
    // direct Singleflight test AND via run_batch with a sleep command so all 8 collide!
    let mut step = basic_step(
        "slow-check",
        "sleep 0.15 && mkdir -p out && cat src/input.txt > out/a.txt && echo ok",
    );
    step.outputs = vec!["out/a.txt".into()];
    let plan = ComputePlan { steps: vec![step] };

    let engine = ComputeEngine::open(root).unwrap();
    let batch = engine.run_batch(&store, &delta_names, &plan, 8).unwrap();

    assert_eq!(batch.failed_count, 0);
    assert_eq!(
        batch.executed_count, 1,
        "expected exactly 1 execution across 8 concurrent misses, got executed={}, coalesced={}, cache_hit={}",
        batch.executed_count, batch.coalesced_count, batch.cache_hit_count
    );
    assert_eq!(
        batch.coalesced_count + batch.cache_hit_count,
        7,
        "expected 7 coalesced/hit results"
    );
    // With 150ms sleep and 8 threads launched simultaneously, all 7 others should coalesce in-flight.
    assert!(
        batch.coalesced_count >= 5,
        "expected majority of concurrent callers to coalesce in-flight, got {}",
        batch.coalesced_count
    );

    // Also verify the raw Singleflight primitive directly with a barrier across 8 threads:
    // strictly 1 leader, strictly 7 coalesced!
    let sf_dir = TempDir::new().unwrap();
    let sf = Arc::new(singleflight::Singleflight::<String>::new(sf_dir.path()));
    let exec_counter = Arc::new(AtomicUsize::new(0));
    let barrier = Arc::new(std::sync::Barrier::new(8));

    let handles: Vec<_> = (0..8)
        .map(|_| {
            let sf = Arc::clone(&sf);
            let exec_counter = Arc::clone(&exec_counter);
            let barrier = Arc::clone(&barrier);
            std::thread::spawn(move || {
                barrier.wait();
                sf.run(
                    "same-key",
                    || Ok(None),
                    || {
                        exec_counter.fetch_add(1, Ordering::SeqCst);
                        std::thread::sleep(std::time::Duration::from_millis(80));
                        Ok("result-42".to_string())
                    },
                )
                .unwrap()
            })
        })
        .collect();

    let mut leaders = 0usize;
    let mut coalesced = 0usize;
    for h in handles {
        let res = h.join().unwrap();
        assert_eq!(res.value, "result-42");
        if res.coalesced {
            coalesced += 1;
        } else {
            leaders += 1;
        }
    }
    assert_eq!(exec_counter.load(Ordering::SeqCst), 1);
    assert_eq!(leaders, 1);
    assert_eq!(coalesced, 7);
}

#[test]
fn invalidation_soundness_across_all_mutation_kinds() {
    let (dir, store, head) =
        init_git_repo(&[("src/main.sh", "echo v1\n"), ("src/helper.txt", "helper\n")]);
    let root = dir.path();

    create_delta(&store, root, "base-d", &head, vec![]);
    // 1. Content change
    create_delta(
        &store,
        root,
        "content-change",
        &head,
        vec![make_blob_op(&store, "src/main.sh", b"echo v2\n", false)],
    );
    // 2. File addition
    create_delta(
        &store,
        root,
        "file-add",
        &head,
        vec![make_blob_op(&store, "src/extra.txt", b"new\n", false)],
    );
    // 3. File deletion
    create_delta(
        &store,
        root,
        "file-del",
        &head,
        vec![make_delete_op("src/helper.txt")],
    );
    // 4. Executable mode flip (same bytes, executable = true)
    create_delta(
        &store,
        root,
        "mode-flip",
        &head,
        vec![make_blob_op(&store, "src/main.sh", b"echo v1\n", true)],
    );

    let engine = ComputeEngine::open(root).unwrap();

    let base_plan = ComputePlan {
        steps: vec![basic_step("run", "sh src/main.sh")],
    };
    let r_base = engine.run_plan(&store, "base-d", &base_plan).unwrap();
    assert_eq!(r_base[0].status, StepStatus::Executed);

    // Content change -> CacheMiss (Executed)
    let r_content = engine
        .run_plan(&store, "content-change", &base_plan)
        .unwrap();
    assert_eq!(r_content[0].status, StepStatus::Executed);
    assert_ne!(r_content[0].compute_key, r_base[0].compute_key);

    // File addition -> CacheMiss (Executed)
    let r_add = engine.run_plan(&store, "file-add", &base_plan).unwrap();
    assert_eq!(r_add[0].status, StepStatus::Executed);
    assert_ne!(r_add[0].compute_key, r_base[0].compute_key);

    // File deletion -> CacheMiss (Executed)
    let r_del = engine.run_plan(&store, "file-del", &base_plan).unwrap();
    assert_eq!(r_del[0].status, StepStatus::Executed);
    assert_ne!(r_del[0].compute_key, r_base[0].compute_key);

    // Executable mode flip -> CacheMiss (Executed)
    let r_mode = engine.run_plan(&store, "mode-flip", &base_plan).unwrap();
    assert_eq!(r_mode[0].status, StepStatus::Executed);
    assert_ne!(r_mode[0].compute_key, r_base[0].compute_key);

    // 5. Readonly policy change -> CacheMiss (Executed)
    let mut ro_step = basic_step("run", "sh src/main.sh");
    ro_step.readonly_paths = vec!["src/helper.txt".into()];
    let ro_plan = ComputePlan {
        steps: vec![ro_step],
    };
    let r_ro = engine.run_plan(&store, "base-d", &ro_plan).unwrap();
    assert_eq!(r_ro[0].status, StepStatus::Executed);
    assert_ne!(r_ro[0].compute_key, r_base[0].compute_key);

    // 6. Command change -> CacheMiss (Executed)
    let cmd_plan = ComputePlan {
        steps: vec![basic_step("run", "sh src/main.sh && echo extra")],
    };
    let r_cmd = engine.run_plan(&store, "base-d", &cmd_plan).unwrap();
    assert_eq!(r_cmd[0].status, StepStatus::Executed);
    assert_ne!(r_cmd[0].compute_key, r_base[0].compute_key);
}

#[test]
fn failed_producer_is_never_cached_and_skips_dependents() {
    let (dir, store, head) = init_git_repo(&[("src/a.txt", "hello\n")]);
    let root = dir.path();
    create_delta(&store, root, "fail-d", &head, vec![]);

    let mut fail_step = basic_step("failing", "mkdir -p out && echo bad > out/x.txt && exit 3");
    fail_step.outputs = vec!["out/x.txt".into()];

    let mut downstream = basic_step("after", "echo should-not-run");
    downstream.deps = vec!["failing".into()];

    let plan = ComputePlan {
        steps: vec![fail_step, downstream],
    };

    let engine = ComputeEngine::open(root).unwrap();

    // First run: fails with exit 3, downstream skipped.
    let r1 = engine.run_plan(&store, "fail-d", &plan).unwrap();
    assert_eq!(r1[0].status, StepStatus::Executed);
    assert_eq!(r1[0].exit_code, 3);
    assert!(r1[0].artifact_digest.is_none());
    assert_eq!(r1[1].status, StepStatus::SkippedFailedDep);

    // Second run: MUST execute again (NEVER cached!), and cache must remain empty.
    let r2 = engine.run_plan(&store, "fail-d", &plan).unwrap();
    assert_eq!(r2[0].status, StepStatus::Executed);
    assert_eq!(r2[0].exit_code, 3);
    assert_eq!(engine.stats().unwrap().action_count, 0);
}

#[cfg(unix)]
fn check_interrupted_output(virtual_mode: bool) {
    let (dir, store, head) = init_git_repo(&[("state", "broken\n")]);
    let root = dir.path();
    let broken = create_delta(&store, root, "broken", &head, vec![]);
    let repaired = create_delta(
        &store,
        root,
        "repaired",
        &head,
        vec![make_blob_op(&store, "state", b"fixed\n", false)],
    );
    let (engine, work) = if virtual_mode {
        (ComputeEngine::open_virtual(root).unwrap(), "mounts")
    } else {
        (ComputeEngine::open(root).unwrap(), "jobs")
    };
    // Kill the producer with its output still open, without racing an
    // external signal against the write. Confirm the write was reached.
    let mut produce = basic_step(
        "produce",
        r#"set -e
        read state < state
        exec 3>result
        printf part >&3
        printf started
        if [ "$state" = broken ]; then kill -KILL $$; fi
        printf ' two' >&3"#,
    );
    produce.command[0] = "/bin/sh".into();
    produce.outputs = vec!["result".into()];
    let mut consume = basic_step("consume", "cat result");
    consume.command[0] = "/bin/sh".into();
    consume.deps = vec!["produce".into()];
    let plan = ComputePlan {
        steps: vec![produce, consume],
    };
    let check_failure = || {
        let steps = engine.run_plan(&store, &broken, &plan).unwrap();
        assert_eq!(steps[0].delta_id, broken);
        assert_eq!(steps[0].status, StepStatus::Executed);
        assert_eq!(steps[0].stdout, "started");
        assert_ne!(steps[0].exit_code, 0);
        assert!(steps[0].artifact_digest.is_none());
        assert_eq!(steps[1].status, StepStatus::SkippedFailedDep);
        let jobs = engine.store().compute_root().join(work);
        assert!(fs::read_dir(jobs).unwrap().next().is_none());
    };
    check_failure();
    assert_eq!(engine.stats().unwrap().action_count, 0);
    let cas = engine.store().cas();
    assert!(!fs::read_dir(cas.artifacts_dir()).unwrap().any(|e| e
        .unwrap()
        .path()
        .join("manifest.json")
        .exists()));

    let steps = engine.run_plan(&store, &repaired, &plan).unwrap();
    assert!(steps[0].artifact_digest.is_some());
    assert_eq!(steps[1].delta_id, repaired);
    assert_eq!(steps[1].exit_code, 0);
    assert_eq!(steps[1].stdout, "part two");
    check_failure();
}

#[cfg(unix)]
#[test]
fn killed_producer_never_publishes_partial_output() {
    check_interrupted_output(false);
}

#[cfg(target_os = "linux")]
#[test]
#[ignore = "requires Linux FUSE, bubblewrap and user namespaces"]
fn virtual_killed_producer_never_publishes_partial_output() {
    check_interrupted_output(true);
}

#[test]
fn prune_evicts_lru_artifacts_and_reclaims_space() {
    let (dir, store, head) = init_git_repo(&[("src/in.txt", "v0\n")]);
    let root = dir.path();

    let mut step = basic_step(
        "gen",
        "mkdir -p out && dd if=/dev/zero of=out/blob.bin bs=1024 count=32 2>/dev/null && cat src/in.txt >> out/blob.bin",
    );
    step.outputs = vec!["out/blob.bin".into()];
    let plan = ComputePlan { steps: vec![step] };
    let engine = ComputeEngine::open(root).unwrap();

    for i in 0..3 {
        let name = format!("p-{i}");
        create_delta(
            &store,
            root,
            &name,
            &head,
            vec![make_blob_op(
                &store,
                "src/in.txt",
                format!("payload-{i}\n").as_bytes(),
                false,
            )],
        );
        let r = engine.run_plan(&store, &name, &plan).unwrap();
        assert_eq!(r[0].status, StepStatus::Executed);
        assert!(r[0].artifact_digest.is_some());
    }

    let before = engine.stats().unwrap();
    assert_eq!(before.action_count, 3);
    assert_eq!(before.artifact_count, 3);
    assert!(before.artifact_bytes >= 3 * 32 * 1024);

    // Prune down to ~40 KB -> should keep at most 1 artifact and reclaim >= 64 KB.
    let reclaimed = engine.prune(40 * 1024).unwrap();
    assert!(
        reclaimed >= 64 * 1024,
        "expected >= 64KB reclaimed, got {reclaimed}"
    );

    let after = engine.stats().unwrap();
    assert!(after.artifact_bytes <= 40 * 1024);
    assert!(after.artifact_count <= 1);
}

#[cfg(unix)]
#[test]
fn symlink_escape_rejected_in_publish_and_materialize() {
    let dir = TempDir::new().unwrap();
    let compute_root = dir.path().join("compute");
    let cas = ArtifactCas::open(&compute_root).unwrap();

    // Create an outside target directory and a workspace with a symlink ancestor `out -> outside`.
    let outside = TempDir::new().unwrap();
    fs::write(outside.path().join("secret.txt"), "top-secret").unwrap();

    let ws_pub = TempDir::new().unwrap();
    std::os::unix::fs::symlink(outside.path(), ws_pub.path().join("out")).unwrap();

    // Publishing through a symlink ancestor MUST be rejected!
    let pub_res = cas.publish_outputs(ws_pub.path(), &["out/secret.txt".into()]);
    assert!(
        pub_res.is_err(),
        "expected symlink ancestor escape to be rejected during publish_outputs"
    );

    // Now publish a legitimate artifact `out/good.txt` and try materializing into a workspace
    // where `out` is a symlink pointing outside!
    let ws_legit = TempDir::new().unwrap();
    fs::create_dir_all(ws_legit.path().join("out")).unwrap();
    fs::write(ws_legit.path().join("out/good.txt"), "legit").unwrap();
    let digest = cas
        .publish_outputs(ws_legit.path(), &["out/good.txt".into()])
        .unwrap()
        .unwrap();

    let ws_mat = TempDir::new().unwrap();
    std::os::unix::fs::symlink(outside.path(), ws_mat.path().join("out")).unwrap();
    let mat_res = cas.materialize_artifact(&digest, ws_mat.path(), true);
    assert!(
        mat_res.is_err(),
        "expected symlink ancestor escape to be rejected during materialize_artifact"
    );
    assert!(
        !outside.path().join("good.txt").exists(),
        "materialize_artifact must not write through symlink outside workspace"
    );
}

#[test]
fn non_canonical_path_prefixes_rejected_and_dot_slash_normalized() {
    let (dir, store, head) = init_git_repo(&[("src/a.txt", "hello\n"), ("docs/b.txt", "doc\n")]);
    let root = dir.path();
    create_delta(&store, root, "norm-d", &head, vec![]);

    // Reject `..`, absolute `/src`, and `src//a`
    for bad_prefix in ["../escape", "/abs/src", "src/../etc", "src//sub", "a\\b"] {
        let mut s = basic_step("bad", "echo hi");
        s.inputs = InputSpec::PathPrefixes(vec![bad_prefix.into()]);
        let plan = ComputePlan { steps: vec![s] };
        assert!(
            plan.validate().is_err(),
            "expected non-canonical prefix {bad_prefix:?} to be rejected"
        );
    }

    // `./src` and `src/` must normalize identically to `src` and match `src/a.txt`!
    let d = store.resolve("norm-d").unwrap();
    let view = vepo_direct::VirtualView::for_delta(root, &d, store.cas());
    let upstream = BTreeMap::new();

    let dig_clean = compute_input_digest(
        &view,
        &InputSpec::PathPrefixes(vec!["src".into()]),
        &upstream,
        None,
    )
    .unwrap();
    let dig_dot_slash = compute_input_digest(
        &view,
        &InputSpec::PathPrefixes(vec!["./src/".into()]),
        &upstream,
        None,
    )
    .unwrap();
    assert_eq!(dig_clean, dig_dot_slash);

    // Changing `src/a.txt` must change the `./src/` digest (proving it didn't silently match 0 files).
    create_delta(
        &store,
        root,
        "norm-d2",
        &head,
        vec![make_blob_op(&store, "src/a.txt", b"changed\n", false)],
    );
    let d2 = store.resolve("norm-d2").unwrap();
    let view2 = vepo_direct::VirtualView::for_delta(root, &d2, store.cas());
    let dig_changed = compute_input_digest(
        &view2,
        &InputSpec::PathPrefixes(vec!["./src/".into()]),
        &upstream,
        None,
    )
    .unwrap();
    assert_ne!(dig_dot_slash, dig_changed);
}

#[test]
fn invalid_globs_rejected_in_plan_validation() {
    let mut bad_glob = basic_step("g", "echo hi");
    bad_glob.inputs = InputSpec::Globs(vec!["src/[unclosed".into()]);
    let plan = ComputePlan {
        steps: vec![bad_glob],
    };
    assert!(plan.validate().is_err());

    let mut bad_obs = basic_step("o", "echo hi");
    bad_obs.inputs = InputSpec::Observed {
        always_keyed: vec![],
        ignored: vec!["[broken".into()],
    };
    let plan2 = ComputePlan {
        steps: vec![bad_obs],
    };
    assert!(plan2.validate().is_err());
}

#[test]
fn observed_without_trace_hashes_all_non_ignored_files() {
    let (dir, store, head) = init_git_repo(&[
        ("src/main.txt", "main-v1\n"),
        ("src/other.txt", "other-v1\n"),
        ("logs/debug.log", "log-v1\n"),
    ]);
    let root = dir.path();

    create_delta(&store, root, "obs-base", &head, vec![]);
    // Mutate a non-always_keyed, non-ignored file (`src/other.txt`)
    create_delta(
        &store,
        root,
        "obs-mut-other",
        &head,
        vec![make_blob_op(&store, "src/other.txt", b"other-v2\n", false)],
    );
    // Mutate an ignored file (`logs/debug.log`)
    create_delta(
        &store,
        root,
        "obs-mut-ignored",
        &head,
        vec![make_blob_op(&store, "logs/debug.log", b"log-v2\n", false)],
    );

    let spec = InputSpec::Observed {
        always_keyed: vec!["src/main.txt".into()],
        ignored: vec!["logs/**".into()],
    };
    let upstream = BTreeMap::new();

    let d_base = store.resolve("obs-base").unwrap();
    let d_other = store.resolve("obs-mut-other").unwrap();
    let d_ign = store.resolve("obs-mut-ignored").unwrap();

    let h_base = compute_input_digest(
        &vepo_direct::VirtualView::for_delta(root, &d_base, store.cas()),
        &spec,
        &upstream,
        None,
    )
    .unwrap();
    let h_other = compute_input_digest(
        &vepo_direct::VirtualView::for_delta(root, &d_other, store.cas()),
        &spec,
        &upstream,
        None,
    )
    .unwrap();
    let h_ign = compute_input_digest(
        &vepo_direct::VirtualView::for_delta(root, &d_ign, store.cas()),
        &spec,
        &upstream,
        None,
    )
    .unwrap();

    // Without trace, `src/other.txt` MUST still be hashed (no false cache hit!).
    assert_ne!(h_base, h_other);
    // Ignored `logs/debug.log` change MUST NOT invalidate!
    assert_eq!(h_base, h_ign);
}

#[cfg(unix)]
#[test]
fn large_pinned_base_hash_matches_direct_reads_inside_and_outside_rayon() {
    use std::os::unix::fs::symlink;

    let (dir, store, _) = init_git_repo(&[("README", "outside src"), ("src/note.txt", "note")]);
    let root = dir.path();
    let sub = root.join("src/sub");
    fs::create_dir(&sub).unwrap();
    let mut sources = Vec::new();
    for i in 0..160 {
        let path = format!("src/sub/mod{i}.rs");
        fs::write(root.join(&path), format!("// source {i}\n")).unwrap();
        sources.push(path);
    }
    symlink("mod0.rs", sub.join("alias.rs")).unwrap();
    sources.push("src/sub/alias.rs".into());
    git(root, &["add", "src"]);
    git(root, &["update-index", "--chmod=+x", "src/sub/mod1.rs"]);
    git(root, &["commit", "-q", "-m", "pinned tree"]);
    let pinned = git(root, &["rev-parse", "HEAD"]);
    create_delta(&store, root, "large", &pinned, vec![]);

    // Neither the newer HEAD nor dirty files should enter a cold base hash.
    fs::remove_file(sub.join("alias.rs")).unwrap();
    fs::write(sub.join("mod0.rs"), "new HEAD").unwrap();
    git(root, &["add", "src"]);
    git(root, &["commit", "-q", "-m", "advance HEAD"]);
    fs::write(sub.join("mod2.rs"), "dirty").unwrap();
    fs::write(sub.join("extra.rs"), "untracked").unwrap();

    let delta = store.resolve("large").unwrap();
    let cas = store.cas();
    let view = vepo_direct::VirtualView::for_delta(root, &delta, cas);
    assert!(matches!(
        view.leaf("src/sub/mod1.rs").unwrap(),
        vepo_direct::source::Leaf::File(_, true)
    ));
    assert!(matches!(
        view.leaf("src/sub/alias.rs").unwrap(),
        vepo_direct::source::Leaf::Link(_)
    ));
    let upstream = BTreeMap::new();
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(2)
        .build()
        .unwrap();
    let mut src = sources.clone();
    src.push("src/note.txt".into());
    let mut all = src.clone();
    all.push("README".into());
    for (spec, paths) in [
        (InputSpec::FullTree, all),
        (InputSpec::Globs(vec!["src/**/*.rs".into()]), sources),
        (InputSpec::PathPrefixes(vec!["src".into()]), src),
        (InputSpec::Globs(vec!["missing/**".into()]), vec![]),
    ] {
        // Read the known paths individually, independent of base enumeration and filtering.
        let expected = MerkleNode::from_leaves(paths.into_iter().map(|path| {
            let leaf = view.leaf(&path).unwrap();
            let digest = hash_leaf(&path, &leaf).unwrap();
            (path, digest)
        }))
        .digest_with_artifacts(&upstream);
        let cold_hash = || {
            BaseMerkleCache::new()
                .compute_input_digest(root, &delta, cas, &spec, &upstream)
                .unwrap()
        };
        assert_eq!(cold_hash(), expected, "outside Rayon: {spec:?}");
        assert_eq!(pool.install(cold_hash), expected, "inside Rayon: {spec:?}");
    }
}

#[test]
fn merkle_ok_input_digest_matches_full_tree_digest_across_mutations() {
    let (dir, store, head) = init_git_repo(&[
        ("src/a.rs", "pub fn a() {}\n"),
        ("src/sub/b.rs", "pub fn b() {}\n"),
        ("src/sub/c.rs", "pub fn c() {}\n"),
        ("docs/readme.md", "hello\n"),
    ]);
    let root = dir.path();

    // Create deltas exercising: empty, modify, add nested, delete, mode flip, rename, symlink.
    create_delta(&store, root, "m-empty", &head, vec![]);
    create_delta(
        &store,
        root,
        "m-edit-add-del",
        &head,
        vec![
            make_blob_op(&store, "src/a.rs", b"pub fn a() { 1 }\n", true),
            make_blob_op(&store, "src/new/d.rs", b"pub fn d() {}\n", false),
            make_delete_op("src/sub/c.rs"),
        ],
    );
    create_delta(
        &store,
        root,
        "m-rename-and-link",
        &head,
        vec![
            make_delete_op("src/sub/b.rs"),
            DeltaOp {
                path: "src/moved_b.rs".into(),
                tier: OpTier::Blob,
                key: "file:*".into(),
                op: OpKind::RenameFile {
                    from: "src/sub/b.rs".into(),
                },
            },
            DeltaOp {
                path: "src/link_a".into(),
                tier: OpTier::Blob,
                key: "file:*".into(),
                op: OpKind::PutSymlink {
                    target: "a.rs".into(),
                },
            },
        ],
    );

    let merkle_cache = BaseMerkleCache::new();
    let mut upstream = BTreeMap::new();
    upstream.insert("dep-a".into(), "deadbeef".into());

    let specs = [
        InputSpec::FullTree,
        InputSpec::PathPrefixes(vec!["src".into()]),
        InputSpec::Globs(vec!["src/**/*.rs".into()]),
        InputSpec::Observed {
            always_keyed: vec!["src/a.rs".into()],
            ignored: vec!["docs/**".into()],
        },
    ];

    for spec in &specs {
        for name in ["m-empty", "m-edit-add-del", "m-rename-and-link"] {
            let delta = store.resolve(name).unwrap();
            let view = vepo_direct::VirtualView::for_delta(root, &delta, store.cas());
            let expected = compute_input_digest(&view, spec, &upstream, None).unwrap();
            let actual = merkle_cache
                .compute_input_digest(root, &delta, store.cas(), spec, &upstream)
                .unwrap();
            assert_eq!(
                actual, expected,
                "BaseMerkleCache diverged from full-tree hash for delta={name} spec={spec:?}"
            );
        }
    }

    // Verify base trees were actually memoized (1 entry per InputSpec for the shared base_oid).
    assert_eq!(merkle_cache.len(), specs.len());
}

#[test]
fn native_nested_output_roots_are_captured_once_and_restored() {
    let (dir, store, head) = init_git_repo(&[("source", "hello")]);
    let root = dir.path();
    create_delta(&store, root, "nested", &head, vec![]);
    let mut producer = basic_step("producer", "mkdir dist && cat source > dist/index.js");
    producer.outputs = vec!["dist".into(), "dist/index.js".into()];
    let mut consumer = basic_step("consumer", "cat dist/index.js");
    consumer.deps = vec!["producer".into()];
    let plan = ComputePlan {
        steps: vec![producer, consumer],
    };
    let engine = ComputeEngine::open(root).unwrap();
    let reports = engine.run_plan(&store, "nested", &plan).unwrap();
    assert_eq!(reports[1].stdout, "hello");
    let digest = reports[0].artifact_digest.as_deref().unwrap();
    let manifest = engine.store().cas().verify_artifact(digest).unwrap();
    assert_eq!(manifest.entries.len(), 2);
    assert_eq!(manifest.entries[0].rel_path, "dist");
    assert_eq!(manifest.entries[1].rel_path, "dist/index.js");
}

#[test]
fn uncacheable_producer_passes_outputs_to_downstream_step() {
    let (dir, store, head) = init_git_repo(&[("src/in.txt", "hello-uncacheable\n")]);
    let root = dir.path();
    create_delta(&store, root, "uncache-d", &head, vec![]);

    let mut produce = basic_step("produce", "mkdir -p dist && cat src/in.txt > dist/out.txt");
    produce.cacheable = false;
    produce.outputs = vec!["dist/out.txt".into()];

    let mut consume = basic_step("consume", "cat dist/out.txt");
    consume.deps = vec!["produce".into()];

    let plan = ComputePlan {
        steps: vec![produce, consume],
    };

    let engine = ComputeEngine::open(root).unwrap();

    // First run: both execute; uncacheable producer publishes artifact for consumer.
    let r1 = engine.run_plan(&store, "uncache-d", &plan).unwrap();
    assert_eq!(r1[0].step_name, "produce");
    assert_eq!(r1[0].status, StepStatus::Executed);
    assert_eq!(r1[0].exit_code, 0);
    assert!(r1[0].artifact_digest.is_some());
    assert_eq!(r1[1].step_name, "consume");
    assert_eq!(r1[1].status, StepStatus::Executed);
    assert_eq!(r1[1].exit_code, 0);
    assert_eq!(r1[1].stdout.trim(), "hello-uncacheable");

    // Second run: producer MUST still execute (never cached in SQLite), while consumer
    // receives the same artifact digest and skips execution via cache/early-cutoff.
    let r2 = engine.run_plan(&store, "uncache-d", &plan).unwrap();
    assert_eq!(r2[0].status, StepStatus::Executed);
    assert_eq!(r2[0].artifact_digest, r1[0].artifact_digest);
    assert!(matches!(
        r2[1].status,
        StepStatus::CacheHit | StepStatus::EarlyCutoff
    ));
    assert_eq!(r2[1].stdout.trim(), "hello-uncacheable");

    // Only the cacheable consumer step should be recorded in SQLite.
    let stats = engine.stats().unwrap();
    assert_eq!(stats.action_count, 1);
}

#[test]
fn dir_to_file_replacement_in_delta_succeeds() {
    let (dir, store, head) = init_git_repo(&[("pkg/sub.txt", "nested\n")]);
    let root = dir.path();

    // Replace directory `pkg/` with a regular file `pkg`.
    create_delta(
        &store,
        root,
        "dir-to-file",
        &head,
        vec![
            make_delete_op("pkg/sub.txt"),
            make_blob_op(&store, "pkg", b"now-a-file\n", false),
        ],
    );

    let step = basic_step("read-pkg", "cat pkg");
    let plan = ComputePlan { steps: vec![step] };
    let engine = ComputeEngine::open(root).unwrap();

    let res = engine.run_plan(&store, "dir-to-file", &plan).unwrap();
    assert_eq!(res[0].exit_code, 0);
    assert_eq!(res[0].stdout.trim(), "now-a-file");
}

#[test]
fn corrupt_base_tree_directory_self_heals() {
    let (dir, store, head) = init_git_repo(&[("src/hello.txt", "from-git\n")]);
    let root = dir.path();
    create_delta(&store, root, "heal-d", &head, vec![]);

    let engine = ComputeEngine::open(root).unwrap();

    // Simulate a corrupt/interrupted base extraction: directory exists without `<head>.ready`.
    let corrupt_base = root.join(".vepo/compute/bases").join(&head);
    let ready_marker = root
        .join(".vepo/compute/bases")
        .join(format!("{head}.ready"));
    fs::create_dir_all(&corrupt_base).unwrap();
    fs::write(corrupt_base.join("junk.txt"), "corrupt\n").unwrap();
    assert!(!ready_marker.exists());

    let step = basic_step("check-base", "test ! -e junk.txt && cat src/hello.txt");
    let plan = ComputePlan { steps: vec![step] };

    let res = engine.run_plan(&store, "heal-d", &plan).unwrap();
    assert_eq!(res[0].exit_code, 0);
    assert_eq!(res[0].stdout.trim(), "from-git");
    assert!(ready_marker.is_file());
}

mod blind_review_key_exec_tests {
    use super::*;
    use crate::compute::key::resolve_toolchain_with_env;
    use std::collections::HashMap;

    #[test]
    fn empty_path_prefixes_never_collides_with_root_dot_prefix() {
        let (dir, store, head) =
            init_git_repo(&[("src/a.txt", "alpha\n"), ("README.md", "hello\n")]);
        let root = dir.path();
        create_delta(&store, root, "pfx-d", &head, vec![]);
        let delta = store.resolve("pfx-d").unwrap();

        let empty_spec = InputSpec::PathPrefixes(vec![]);
        let dot_spec = InputSpec::PathPrefixes(vec![".".into()]);

        // Canonical selector bytes and keys must be strictly distinct.
        assert_ne!(
            empty_spec.canonical_selector_bytes(),
            dot_spec.canonical_selector_bytes()
        );
        assert_ne!(empty_spec.canonical_key(), dot_spec.canonical_key());

        // Recipe digests must include the encoded InputSpec selector.
        let mut step_empty = basic_step("run", "echo ok");
        step_empty.inputs = empty_spec.clone();
        let mut step_dot = basic_step("run", "echo ok");
        step_dot.inputs = dot_spec.clone();
        let tc = BTreeMap::new();
        assert_ne!(
            recipe_digest(&step_empty, &tc).unwrap(),
            recipe_digest(&step_dot, &tc).unwrap()
        );

        // Shared BaseMerkleCache must never alias PathPrefixes([]) with PathPrefixes(["."]).
        let upstream = BTreeMap::new();
        let cache = BaseMerkleCache::new();
        let d_empty = cache
            .compute_input_digest(root, &delta, store.cas(), &empty_spec, &upstream)
            .unwrap();
        let d_dot = cache
            .compute_input_digest(root, &delta, store.cas(), &dot_spec, &upstream)
            .unwrap();
        assert_ne!(d_empty, d_dot);
        assert_eq!(cache.len(), 2);

        // Reverse order in a fresh cache must also stay distinct and match full-tree computation.
        let cache_rev = BaseMerkleCache::new();
        let d_dot_rev = cache_rev
            .compute_input_digest(root, &delta, store.cas(), &dot_spec, &upstream)
            .unwrap();
        let d_empty_rev = cache_rev
            .compute_input_digest(root, &delta, store.cas(), &empty_spec, &upstream)
            .unwrap();
        assert_eq!(d_empty, d_empty_rev);
        assert_eq!(d_dot, d_dot_rev);

        // End-to-end ComputeEngine must not falsely cache-hit between the two selectors.
        let engine = ComputeEngine::open(root).unwrap();
        let r_empty = engine
            .run_plan(
                &store,
                "pfx-d",
                &ComputePlan {
                    steps: vec![step_empty],
                },
            )
            .unwrap();
        let r_dot = engine
            .run_plan(
                &store,
                "pfx-d",
                &ComputePlan {
                    steps: vec![step_dot],
                },
            )
            .unwrap();
        assert_ne!(r_empty[0].compute_key, r_dot[0].compute_key);
        assert_eq!(r_empty[0].status, StepStatus::Executed);
        assert_eq!(r_dot[0].status, StepStatus::Executed);
    }

    #[test]
    fn noncanonical_globs_like_dot_slash_are_rejected() {
        let noncanonical = [
            "",
            ".",
            "./src/**",
            "/src/**",
            "src/../other/**",
            "../escape/**",
            "src/./foo/**",
            "src//foo/**",
            "src\\foo/**",
        ];

        for pat in noncanonical {
            let mut s_glob = basic_step("g", "echo hi");
            s_glob.inputs = InputSpec::Globs(vec![pat.into()]);
            assert!(
                ComputePlan {
                    steps: vec![s_glob]
                }
                .validate()
                .is_err(),
                "expected InputSpec::Globs({pat:?}) to be rejected"
            );

            let mut s_obs_ign = basic_step("oi", "echo hi");
            s_obs_ign.inputs = InputSpec::Observed {
                always_keyed: vec![],
                ignored: vec![pat.into()],
            };
            assert!(
                ComputePlan {
                    steps: vec![s_obs_ign]
                }
                .validate()
                .is_err(),
                "expected InputSpec::Observed ignored={pat:?} to be rejected"
            );

            let mut s_obs_ak = basic_step("oa", "echo hi");
            s_obs_ak.inputs = InputSpec::Observed {
                always_keyed: vec![pat.into()],
                ignored: vec![],
            };
            assert!(
                ComputePlan {
                    steps: vec![s_obs_ak]
                }
                .validate()
                .is_err(),
                "expected InputSpec::Observed always_keyed={pat:?} to be rejected"
            );
        }

        // Canonical globs must remain valid.
        let mut ok_glob = basic_step("ok-g", "echo hi");
        ok_glob.inputs = InputSpec::Globs(vec!["src/**/*.rs".into()]);
        assert!(ComputePlan {
            steps: vec![ok_glob]
        }
        .validate()
        .is_ok());

        let mut ok_obs = basic_step("ok-o", "echo hi");
        ok_obs.inputs = InputSpec::Observed {
            always_keyed: vec!["Cargo.toml".into()],
            ignored: vec!["target/**".into()],
        };
        assert!(ComputePlan {
            steps: vec![ok_obs]
        }
        .validate()
        .is_ok());
    }

    #[cfg(unix)]
    #[test]
    fn toolchain_resolution_uses_step_env_path_not_host_path() {
        use std::os::unix::fs::PermissionsExt;

        let (dir, store, head) = init_git_repo(&[("src/a.txt", "hello\n")]);
        let root = dir.path();
        create_delta(&store, root, "tc-env-d", &head, vec![]);

        let tools_dir = TempDir::new().unwrap();
        let bin_a = tools_dir.path().join("bin_a");
        let bin_b = tools_dir.path().join("bin_b");
        fs::create_dir_all(&bin_a).unwrap();
        fs::create_dir_all(&bin_b).unwrap();

        let tool_name = "vepo-blind-review-custom-tool";
        let tool_a = bin_a.join(tool_name);
        let tool_b = bin_b.join(tool_name);
        fs::write(&tool_a, "#!/bin/sh\necho tool-from-a\n").unwrap();
        fs::write(&tool_b, "#!/bin/sh\necho tool-from-b\n").unwrap();
        fs::set_permissions(&tool_a, fs::Permissions::from_mode(0o755)).unwrap();
        fs::set_permissions(&tool_b, fs::Permissions::from_mode(0o755)).unwrap();

        let base_path = crate::compute::key::DEFAULT_COMPUTE_PATH;

        // Relative binary path containing `/` must be rejected (repo-local tools belong in inputs).
        let mut batch_cache = HashMap::new();
        let rel_spec = ToolchainSpec {
            binaries: vec!["local_tools/rel-tool".into()],
            installation_id: None,
        };
        let rel_err =
            resolve_toolchain_with_env(&rel_spec, &BTreeMap::new(), root, &mut batch_cache)
                .expect_err("relative toolchain binary must be rejected");
        assert!(matches!(rel_err, ComputeError::InvalidPlan(_)));

        // Step A uses bin_a on step.env["PATH"]; Step B uses bin_b on step.env["PATH"].
        let mut step_a = basic_step("run-tool", tool_name);
        step_a.toolchain.binaries = vec![tool_name.into()];
        step_a
            .env
            .insert("PATH".into(), format!("{}:{base_path}", bin_a.display()));

        let mut step_b = basic_step("run-tool", tool_name);
        step_b.toolchain.binaries = vec![tool_name.into()];
        step_b
            .env
            .insert("PATH".into(), format!("{}:{base_path}", bin_b.display()));

        let engine = ComputeEngine::open(root).unwrap();
        let r_a = engine
            .run_plan(
                &store,
                "tc-env-d",
                &ComputePlan {
                    steps: vec![step_a],
                },
            )
            .unwrap();
        let r_b = engine
            .run_plan(
                &store,
                "tc-env-d",
                &ComputePlan {
                    steps: vec![step_b],
                },
            )
            .unwrap();

        assert_eq!(r_a[0].exit_code, 0);
        assert_eq!(r_a[0].stdout.trim(), "tool-from-a");
        assert_eq!(r_b[0].exit_code, 0);
        assert_eq!(r_b[0].stdout.trim(), "tool-from-b");
        assert_ne!(r_a[0].recipe_digest, r_b[0].recipe_digest);
        assert_ne!(r_a[0].compute_key, r_b[0].compute_key);
        assert_eq!(r_b[0].status, StepStatus::Executed);
    }

    #[cfg(unix)]
    #[test]
    fn toolchain_rehashes_same_length_same_mtime_binary_across_batches() {
        use std::os::unix::fs::PermissionsExt;

        let (dir, store, head) = init_git_repo(&[("src/a.txt", "hello\n")]);
        let root = dir.path();
        create_delta(&store, root, "tc-mtime-d", &head, vec![]);

        let tools_dir = TempDir::new().unwrap();
        let tool_path = tools_dir.path().join("same-len-tool");
        let bytes_v1 = b"#!/bin/sh\necho V111\n";
        let bytes_v2 = b"#!/bin/sh\necho V222\n";
        assert_eq!(bytes_v1.len(), bytes_v2.len());

        fs::write(&tool_path, bytes_v1).unwrap();
        fs::set_permissions(&tool_path, fs::Permissions::from_mode(0o755)).unwrap();
        let orig_meta = fs::metadata(&tool_path).unwrap();
        let orig_mtime = orig_meta.modified().unwrap();
        let orig_len = orig_meta.len();

        let mut step = basic_step("run-tool", &tool_path.display().to_string());
        step.toolchain.binaries = vec![tool_path.display().to_string()];
        let plan = ComputePlan { steps: vec![step] };

        let engine = ComputeEngine::open(root).unwrap();
        let r1 = engine.run_plan(&store, "tc-mtime-d", &plan).unwrap();
        assert_eq!(r1[0].exit_code, 0);
        assert_eq!(r1[0].status, StepStatus::Executed);
        assert_eq!(r1[0].stdout.trim(), "V111");

        // Replace binary in place with identical byte length and identical mtime.
        fs::write(&tool_path, bytes_v2).unwrap();
        fs::set_permissions(&tool_path, fs::Permissions::from_mode(0o755)).unwrap();
        fs::OpenOptions::new()
            .write(true)
            .open(&tool_path)
            .unwrap()
            .set_modified(orig_mtime)
            .unwrap();
        let new_meta = fs::metadata(&tool_path).unwrap();
        assert_eq!(new_meta.len(), orig_len);
        assert_eq!(new_meta.modified().unwrap(), orig_mtime);

        // Next batch MUST rehash the binary instead of returning a stale cached hash.
        let r2 = engine.run_plan(&store, "tc-mtime-d", &plan).unwrap();
        assert_eq!(r2[0].exit_code, 0);
        assert_eq!(r2[0].status, StepStatus::Executed);
        assert_eq!(r2[0].stdout.trim(), "V222");
        assert_ne!(r1[0].recipe_digest, r2[0].recipe_digest);
        assert_ne!(r1[0].compute_key, r2[0].compute_key);
    }

    #[test]
    fn deleting_last_file_prunes_empty_ancestor_dir_matching_git() {
        let (dir, store, head) = init_git_repo(&[
            ("nested/sub/only.txt", "gone\n"),
            ("keep/stay.txt", "stay\n"),
        ]);
        let root = dir.path();

        create_delta(
            &store,
            root,
            "del-last-file",
            &head,
            vec![make_delete_op("nested/sub/only.txt")],
        );

        let step = basic_step(
            "check-pruned",
            "test ! -e nested/sub && test ! -e nested && test -d keep && echo pruned-ok",
        );
        let plan = ComputePlan { steps: vec![step] };

        let engine = ComputeEngine::open(root).unwrap();
        let res = engine.run_plan(&store, "del-last-file", &plan).unwrap();
        assert_eq!(res[0].exit_code, 0, "stderr: {}", res[0].stderr);
        assert_eq!(res[0].stdout.trim(), "pruned-ok");
    }

    #[test]
    fn repo_file_named_vepo_base_ready_is_preserved() {
        let (dir, store, head) = init_git_repo(&[
            (".vepo-base-ready", "real-repo-file-content\n"),
            ("src/a.txt", "ok\n"),
        ]);
        let root = dir.path();
        create_delta(&store, root, "ready-file-d", &head, vec![]);

        let step = basic_step("read-ready-file", "cat .vepo-base-ready");
        let plan = ComputePlan { steps: vec![step] };

        let engine = ComputeEngine::open(root).unwrap();
        let res = engine.run_plan(&store, "ready-file-d", &plan).unwrap();
        assert_eq!(res[0].exit_code, 0, "stderr: {}", res[0].stderr);
        assert_eq!(res[0].stdout.trim(), "real-repo-file-content");

        // Readiness marker must live outside base_dir as `<base_oid>.ready`.
        let sibling_marker = root
            .join(".vepo/compute/bases")
            .join(format!("{head}.ready"));
        assert!(sibling_marker.is_file());
        let cached_repo_file = root
            .join(".vepo/compute/bases")
            .join(&head)
            .join(".vepo-base-ready");
        assert_eq!(
            fs::read_to_string(cached_repo_file).unwrap(),
            "real-repo-file-content\n"
        );
    }
}

mod blind_review_store_tests {
    use super::*;
    use std::sync::Barrier;
    use std::time::Duration;

    #[test]
    fn artifact_restoration_replaces_output_root_and_does_not_resurrect_deleted_files() {
        let (dir, store, head) =
            init_git_repo(&[("dist/old.txt", "stale\n"), ("dist/keep.txt", "v1\n")]);
        let root = dir.path();
        create_delta(&store, root, "d-replace", &head, vec![]);

        let mut producer = basic_step(
            "producer",
            "rm -f dist/old.txt && echo fresh > dist/new.txt",
        );
        producer.outputs = vec!["dist".into()];

        let mut consumer = basic_step(
            "consumer",
            "test ! -e dist/old.txt && cat dist/keep.txt && cat dist/new.txt",
        );
        consumer.deps = vec!["producer".into()];

        let plan = ComputePlan {
            steps: vec![producer, consumer],
        };
        let engine = ComputeEngine::open(root).unwrap();
        let reports = engine.run_plan(&store, "d-replace", &plan).unwrap();
        assert_eq!(reports.len(), 2);
        assert_eq!(
            reports[0].exit_code, 0,
            "producer stderr: {}",
            reports[0].stderr
        );
        assert_eq!(
            reports[1].exit_code, 0,
            "consumer stderr: {}",
            reports[1].stderr
        );
        assert_eq!(reports[1].stdout.trim(), "v1\nfresh");

        // Also verify direct CAS restoration when the entire output root was deleted.
        let cas = engine.store().cas();
        let ws_src = TempDir::new().unwrap();
        let digest = cas
            .publish_outputs(ws_src.path(), &["dist".into()])
            .unwrap()
            .expect("empty output root still produces a manifest");

        let ws_dst = TempDir::new().unwrap();
        fs::create_dir_all(ws_dst.path().join("dist")).unwrap();
        fs::write(ws_dst.path().join("dist/old.txt"), "should-be-removed\n").unwrap();

        cas.materialize_artifact(&digest, ws_dst.path(), true)
            .unwrap();
        assert!(
            !ws_dst.path().join("dist/old.txt").exists(),
            "deleted output root must not resurrect tracked files"
        );
        assert!(!ws_dst.path().join("dist").exists());
    }

    #[test]
    fn artifact_preserves_empty_directories() {
        let (dir, store, head) = init_git_repo(&[("README.md", "hi\n")]);
        let root = dir.path();
        create_delta(&store, root, "d-empty-dir", &head, vec![]);

        let mut producer = basic_step("producer", "mkdir -p out/empty out/nested/empty2");
        producer.outputs = vec!["out".into()];

        let mut consumer = basic_step(
            "consumer",
            "test -d out/empty && test -d out/nested/empty2 && echo preserved",
        );
        consumer.deps = vec!["producer".into()];

        let plan = ComputePlan {
            steps: vec![producer, consumer],
        };
        let engine = ComputeEngine::open(root).unwrap();
        let reports = engine.run_plan(&store, "d-empty-dir", &plan).unwrap();
        assert_eq!(reports.len(), 2);
        assert_eq!(
            reports[0].exit_code, 0,
            "producer stderr: {}",
            reports[0].stderr
        );
        assert_eq!(
            reports[1].exit_code, 0,
            "consumer stderr: {}",
            reports[1].stderr
        );
        assert_eq!(reports[1].stdout.trim(), "preserved");

        let digest = reports[0]
            .artifact_digest
            .as_ref()
            .expect("artifact digest");
        let manifest = engine.store().cas().verify_artifact(digest).unwrap();
        assert!(
            manifest
                .entries
                .iter()
                .any(|e| e.kind == "dir" && e.rel_path == "out/empty"),
            "manifest should record explicit empty dir entry"
        );
        assert!(
            manifest
                .entries
                .iter()
                .any(|e| e.kind == "dir" && e.rel_path == "out/nested/empty2"),
            "manifest should record nested empty dir entry"
        );
    }

    #[cfg(unix)]
    #[test]
    fn tampered_manifest_link_target_is_rejected() {
        let compute_tmp = TempDir::new().unwrap();
        let cas = ArtifactCas::open(compute_tmp.path()).unwrap();

        let ws_src = TempDir::new().unwrap();
        fs::create_dir_all(ws_src.path().join("out")).unwrap();
        std::os::unix::fs::symlink("target.txt", ws_src.path().join("out/link")).unwrap();

        let digest = cas
            .publish_outputs(ws_src.path(), &["out/link".into()])
            .unwrap()
            .expect("symlink artifact digest");
        assert!(cas.verify_artifact(&digest).is_ok());

        // Tamper link_target in manifest.json.
        let manifest_path = cas.artifact_dir(&digest).join("manifest.json");
        let original = fs::read_to_string(&manifest_path).unwrap();
        let tampered = original.replace("\"target.txt\"", "\"/etc/passwd\"");
        assert_ne!(original, tampered);
        fs::write(&manifest_path, &tampered).unwrap();

        assert!(
            matches!(
                cas.verify_artifact(&digest),
                Err(ComputeError::ArtifactIntegrity(_))
            ),
            "tampered manifest link_target must fail verify_artifact"
        );

        let ws_dst = TempDir::new().unwrap();
        assert!(
            cas.materialize_artifact(&digest, ws_dst.path(), true)
                .is_err(),
            "tampered manifest link_target must fail materialize_artifact"
        );
        assert!(!ws_dst.path().join("out/link").exists());

        // Restore original manifest, then tamper the stored CAS symlink itself.
        fs::write(&manifest_path, &original).unwrap();
        let cas_link = cas.artifact_dir(&digest).join("files/out/link");
        fs::remove_file(&cas_link).unwrap();
        std::os::unix::fs::symlink("/etc/shadow", &cas_link).unwrap();

        assert!(
            matches!(
                cas.verify_artifact(&digest),
                Err(ComputeError::ArtifactIntegrity(_))
            ),
            "tampered CAS symlink target must fail verify_artifact"
        );
        assert!(cas
            .materialize_artifact(&digest, ws_dst.path(), true)
            .is_err());
        assert!(!ws_dst.path().join("out/link").exists());
    }

    #[test]
    fn prune_zero_does_not_invalidate_active_batch() {
        let (dir, store, head) = init_git_repo(&[("src/a.txt", "hello\n")]);
        let root = dir.path().to_path_buf();
        create_delta(&store, &root, "d-prune", &head, vec![]);

        let mut producer = basic_step("producer", "echo hi > out");
        producer.outputs = vec!["out".into()];

        let slow = basic_step("slow", "sleep 0.3");

        let mut consumer = basic_step("consumer", "cat out");
        consumer.deps = vec!["producer".into(), "slow".into()];

        let plan = ComputePlan {
            steps: vec![producer, slow, consumer],
        };
        let engine = ComputeEngine::open(&root).unwrap();

        // Spawn a concurrent pruner using a second ComputeStore while the batch is active.
        let prune_root = root.clone();
        let pruner = std::thread::spawn(move || {
            std::thread::sleep(Duration::from_millis(100));
            let store2 = ComputeStore::open(&prune_root).unwrap();
            store2.prune(0)
        });

        let batch = engine
            .run_batch(&store, &["d-prune".to_string()], &plan, 2)
            .expect("active batch must succeed despite concurrent prune(0)");
        let pruned = pruner
            .join()
            .unwrap()
            .expect("prune(0) must succeed after batch finishes");

        let reports = &batch.reports["d-prune"];
        assert_eq!(reports.len(), 3);
        for r in reports {
            assert_eq!(r.exit_code, 0, "step {} failed: {}", r.step_name, r.stderr);
        }
        let consumer_rep = reports.iter().find(|r| r.step_name == "consumer").unwrap();
        assert_eq!(consumer_rep.stdout.trim(), "hi");
        assert!(
            pruned > 0,
            "prune(0) should reclaim artifacts once batch releases lock"
        );
    }

    #[test]
    fn corrupt_cas_bundle_is_quarantined_and_healed_on_republish() {
        let (dir, store, head) = init_git_repo(&[("src/in.txt", "ok\n")]);
        let root = dir.path();
        create_delta(&store, root, "d-heal", &head, vec![]);

        let mut build = basic_step("build", "echo valid-payload > out.txt");
        build.outputs = vec!["out.txt".into()];
        let plan = ComputePlan { steps: vec![build] };

        let engine = ComputeEngine::open(root).unwrap();
        let first = engine.run_plan(&store, "d-heal", &plan).unwrap();
        assert_eq!(first[0].status, StepStatus::Executed);
        let digest = first[0].artifact_digest.clone().expect("artifact digest");

        let second = engine.run_plan(&store, "d-heal", &plan).unwrap();
        assert_eq!(second[0].status, StepStatus::CacheHit);

        // Corrupt the cached artifact payload on disk.
        let artifact_file = engine
            .store()
            .cas()
            .artifact_dir(&digest)
            .join("files/out.txt");
        fs::write(&artifact_file, "CORRUPTED\n").unwrap();
        assert!(engine.store().cas().verify_artifact(&digest).is_err());

        // Next run must miss, quarantine the corrupt bundle, re-execute, and heal CAS.
        let healed = engine.run_plan(&store, "d-heal", &plan).unwrap();
        assert_eq!(healed[0].status, StepStatus::Executed);
        assert_eq!(healed[0].artifact_digest.as_deref(), Some(digest.as_str()));
        assert!(engine.store().cas().verify_artifact(&digest).is_ok());
        assert_eq!(
            fs::read_to_string(&artifact_file).unwrap(),
            "valid-payload\n"
        );

        // Subsequent run must hit the healed cache.
        let after = engine.run_plan(&store, "d-heal", &plan).unwrap();
        assert_eq!(after[0].status, StepStatus::CacheHit);

        // Also test direct publish_outputs healing when target_dir is corrupt without lookup first.
        fs::write(&artifact_file, "CORRUPTED-AGAIN\n").unwrap();
        assert!(engine.store().cas().verify_artifact(&digest).is_err());
        let ws = TempDir::new().unwrap();
        fs::write(ws.path().join("out.txt"), "valid-payload\n").unwrap();
        let republished = engine
            .store()
            .cas()
            .publish_outputs(ws.path(), &["out.txt".into()])
            .unwrap()
            .expect("republished digest");
        assert_eq!(republished, digest);
        assert!(engine.store().cas().verify_artifact(&digest).is_ok());
        assert_eq!(
            fs::read_to_string(&artifact_file).unwrap(),
            "valid-payload\n"
        );
    }

    #[test]
    fn eight_barrier_threads_opening_fresh_store_never_hit_database_busy() {
        let dir = TempDir::new().unwrap();
        let root = Arc::new(dir.path().to_path_buf());
        let barrier = Arc::new(Barrier::new(8));

        let mut handles = Vec::with_capacity(8);
        for _ in 0..8 {
            let r = Arc::clone(&root);
            let b = Arc::clone(&barrier);
            handles.push(std::thread::spawn(move || {
                b.wait();
                let store = ComputeStore::open(&r)?;
                store.stats()
            }));
        }

        for h in handles {
            let stats = h
                .join()
                .expect("thread panicked")
                .expect("cold concurrent ComputeStore::open must never fail with DatabaseBusy");
            assert_eq!(stats.action_count, 0);
        }
    }

    #[cfg(unix)]
    #[test]
    fn dir_to_symlink_replacement_succeeds() {
        let (dir, store, head) = init_git_repo(&[
            ("foo/bar.txt", "inside-dir\n"),
            ("target.txt", "symlink-target\n"),
        ]);
        let root = dir.path();

        // Replace directory `foo` (containing `foo/bar.txt`) with a symlink `foo -> target.txt`.
        create_delta(
            &store,
            root,
            "d-dir-to-link",
            &head,
            vec![
                make_delete_op("foo/bar.txt"),
                DeltaOp {
                    path: "foo".into(),
                    tier: OpTier::Blob,
                    key: "file:*".into(),
                    op: OpKind::PutSymlink {
                        target: "target.txt".into(),
                    },
                },
            ],
        );

        let step = basic_step("check", "test -L foo && cat foo");
        let plan = ComputePlan { steps: vec![step] };
        let engine = ComputeEngine::open(root).unwrap();
        let reports = engine
            .run_plan(&store, "d-dir-to-link", &plan)
            .expect("dir-to-symlink replacement must succeed without symlink-ancestor error");
        assert_eq!(reports.len(), 1);
        assert_eq!(reports[0].exit_code, 0, "stderr={}", reports[0].stderr);
        assert_eq!(reports[0].stdout.trim(), "symlink-target");
    }

    #[test]
    fn overlapping_upstream_outputs_rejected_by_plan_validation() {
        // Identical upstream outputs across two deps of consumer -> rejected.
        let mut p1 = basic_step("p1", "echo 1");
        p1.outputs = vec!["dist/out.txt".into()];
        let mut p2 = basic_step("p2", "echo 2");
        p2.outputs = vec!["dist/out.txt".into()];
        let mut consumer = basic_step("consumer", "echo c");
        consumer.deps = vec!["p1".into(), "p2".into()];

        let plan_identical = ComputePlan {
            steps: vec![p1.clone(), p2, consumer.clone()],
        };
        assert!(matches!(
            plan_identical.validate(),
            Err(ComputeError::InvalidPlan(_))
        ));

        // Nested upstream outputs (`dist` vs `dist/sub/a.out`) -> rejected.
        let mut parent_out = basic_step("parent_out", "echo 1");
        parent_out.outputs = vec!["dist".into()];
        let mut nested_out = basic_step("nested_out", "echo 2");
        nested_out.outputs = vec!["dist/sub/a.out".into()];
        let mut consumer_nested = basic_step("consumer", "echo c");
        consumer_nested.deps = vec!["parent_out".into(), "nested_out".into()];

        let plan_nested = ComputePlan {
            steps: vec![parent_out.clone(), nested_out, consumer_nested],
        };
        assert!(matches!(
            plan_nested.validate(),
            Err(ComputeError::InvalidPlan(_))
        ));

        // Disjoint sibling outputs (`dist` vs `dist2`, and `dist/a` vs `dist/b`) -> accepted.
        let mut sib = basic_step("sib", "echo 2");
        sib.outputs = vec!["dist2".into()];
        let mut consumer_ok = basic_step("consumer", "echo c");
        consumer_ok.deps = vec!["parent_out".into(), "sib".into()];

        let plan_ok = ComputePlan {
            steps: vec![parent_out, sib, consumer_ok],
        };
        assert!(plan_ok.validate().is_ok());
    }

    #[test]
    fn host_env_is_cleared_and_cannot_poison_cache() {
        let (dir, store, head) = init_git_repo(&[("src/a.txt", "hello\n")]);
        let root = dir.path();
        create_delta(&store, root, "d-env-hermetic", &head, vec![]);

        let var_name = "VEPO_COMPUTE_TEST_AMBIENT_LEAK";
        std::env::set_var(var_name, "ALPHA");

        let step = basic_step(
            "check-env",
            &format!(
                "printf 'LEAK=%s;LC=%s;PY=%s;HAS_HOME=%s;HAS_TMP=%s\n' \"${{{var_name}:-UNSET}}\" \"$LC_ALL\" \"$PYTHONDONTWRITEBYTECODE\" \"$(test -d \"$HOME\" && echo yes || echo no)\" \"$(test -d \"$TMPDIR\" && echo yes || echo no)\""
            ),
        );
        let plan = ComputePlan { steps: vec![step] };
        let engine = ComputeEngine::open(root).unwrap();

        let r1 = engine.run_plan(&store, "d-env-hermetic", &plan).unwrap();
        assert_eq!(r1[0].exit_code, 0, "stderr={}", r1[0].stderr);
        assert_eq!(r1[0].status, StepStatus::Executed);
        assert_eq!(
            r1[0].stdout.trim(),
            "LEAK=UNSET;LC=C;PY=1;HAS_HOME=yes;HAS_TMP=yes"
        );

        // Mutate the ambient host env var to BETA; cache must still hit and child never saw host var.
        std::env::set_var(var_name, "BETA");
        let r2 = engine.run_plan(&store, "d-env-hermetic", &plan).unwrap();
        std::env::remove_var(var_name);

        assert_eq!(r2[0].exit_code, 0);
        assert_eq!(r2[0].status, StepStatus::CacheHit);
        assert_eq!(r2[0].compute_key, r1[0].compute_key);
        assert_eq!(r2[0].stdout, r1[0].stdout);
    }

    #[test]
    fn relative_toolchain_and_relative_path_rejected_in_validation() {
        for bad_bin in ["./scripts/tool.sh", "bin/tool", "../tool", ".", "..", ""] {
            let mut step = basic_step("s", "echo ok");
            step.toolchain.binaries = vec![bad_bin.into()];
            let plan = ComputePlan { steps: vec![step] };
            assert!(
                matches!(plan.validate(), Err(ComputeError::InvalidPlan(_))),
                "expected relative/empty toolchain binary {bad_bin:?} to be rejected"
            );
        }

        for bad_path in [
            "",
            "bin:/usr/bin",
            ".:/usr/bin",
            ":/usr/bin",
            "/usr/bin:",
            "/usr/bin::/bin",
        ] {
            let mut step = basic_step("s", "echo ok");
            step.env.insert("PATH".into(), bad_path.into());
            let plan = ComputePlan { steps: vec![step] };
            assert!(
                matches!(plan.validate(), Err(ComputeError::InvalidPlan(_))),
                "expected relative/empty PATH {bad_path:?} to be rejected"
            );
        }

        // Bare binary names, absolute binary paths, and absolute PATH entries are accepted.
        let mut ok_step = basic_step("s", "echo ok");
        ok_step.toolchain.binaries = vec!["sh".into(), "/bin/sh".into()];
        ok_step.env.insert("PATH".into(), "/usr/bin:/bin".into());
        let ok_plan = ComputePlan {
            steps: vec![ok_step],
        };
        assert!(ok_plan.validate().is_ok());
    }

    #[cfg(unix)]
    #[test]
    fn readonly_upstream_artifact_dir_prevents_unlink() {
        let (dir, store, head) = init_git_repo(&[("src/in.txt", "ok\n")]);
        let root = dir.path();
        create_delta(&store, root, "d-ro-dir", &head, vec![]);

        let mut producer = basic_step(
            "producer",
            "mkdir -p out/nested && echo immutable > out/nested/data.txt",
        );
        producer.outputs = vec!["out".into()];

        let mut consumer = basic_step(
            "consumer",
            "cat out/nested/data.txt && ! rm -f out/nested/data.txt 2>/dev/null && ! touch out/nested/new.txt 2>/dev/null",
        );
        consumer.deps = vec!["producer".into()];

        let plan = ComputePlan {
            steps: vec![producer, consumer],
        };
        let engine = ComputeEngine::open(root).unwrap();
        let reports = engine.run_plan(&store, "d-ro-dir", &plan).unwrap();
        assert_eq!(reports.len(), 2);
        assert_eq!(
            reports[0].exit_code, 0,
            "producer stderr={}",
            reports[0].stderr
        );
        assert_eq!(
            reports[1].exit_code, 0,
            "consumer must not be able to unlink/create inside readonly upstream artifact dir; stderr={}",
            reports[1].stderr
        );
        assert_eq!(reports[1].stdout.trim(), "immutable");
    }

    #[cfg(unix)]
    #[test]
    fn apply_readonly_chmod_never_follows_symlinks_outside_workspace() {
        use std::os::unix::fs::PermissionsExt;

        let victim_dir = TempDir::new().unwrap();
        let victim_file = victim_dir.path().join("victim.txt");
        fs::write(&victim_file, "host-data\n").unwrap();
        fs::set_permissions(&victim_file, fs::Permissions::from_mode(0o644)).unwrap();

        let (dir, store, head) = init_git_repo(&[("src/in.txt", "ok\n")]);
        let root = dir.path();
        create_delta(
            &store,
            root,
            "d-ro-symlink",
            &head,
            vec![DeltaOp {
                path: "ro_link".into(),
                tier: OpTier::Blob,
                key: "file:*".into(),
                op: OpKind::PutSymlink {
                    target: victim_dir.path().to_string_lossy().into_owned(),
                },
            }],
        );

        let mut step = basic_step("check", "echo ok");
        step.readonly_paths = vec!["ro_link".into()];
        let plan = ComputePlan { steps: vec![step] };

        let engine = ComputeEngine::open(root).unwrap();
        let reports = engine.run_plan(&store, "d-ro-symlink", &plan).unwrap();
        assert_eq!(reports.len(), 1);
        assert_eq!(reports[0].exit_code, 0, "stderr={}", reports[0].stderr);

        let mode = fs::metadata(&victim_file).unwrap().permissions().mode();
        assert_ne!(
            mode & 0o200,
            0,
            "external victim.txt write bit (0o200) must not be stripped via symlink; mode={mode:#o}"
        );
    }

    #[test]
    fn invalid_digest_in_cache_db_never_deletes_compute_root() {
        let tmp = TempDir::new().unwrap();
        let cstore = ComputeStore::open(tmp.path()).unwrap();
        let compute_root = cstore.compute_root().to_path_buf();

        // Publish one real artifact so total_bytes > 0 and prune_with_grace(0, 0) exercises LRU eviction.
        let src_ws = tmp.path().join("ws");
        fs::create_dir_all(src_ws.join("out")).unwrap();
        fs::write(src_ws.join("out/a.txt"), "hello world\n").unwrap();
        let real_digest = cstore
            .cas()
            .publish_outputs(&src_ws, &["out".into()])
            .unwrap()
            .expect("expected real artifact digest");

        let db_path = compute_root.join("cache.db");
        let conn = rusqlite::Connection::open(&db_path).unwrap();
        for (key, digest, ts) in [
            ("k-bad", "..", 1i64),
            ("k-bad-prune", "..", 2i64),
            ("k-real", real_digest.as_str(), 3i64),
        ] {
            conn.execute(
                "INSERT INTO actions (
                    compute_key, recipe_digest, input_digest, observed_json, artifact_digest,
                    exit_code, stdout, stderr, duration_ms, cpu_ms, producer_delta,
                    created_at, last_used_at, hit_count
                ) VALUES (?1, 'r', 'i', NULL, ?2, 0, '', '', 1, 0, 'd', ?3, ?3, 0)",
                rusqlite::params![key, digest, ts],
            )
            .unwrap();
        }
        drop(conn);

        assert!(!cstore.cas().has_artifact(".."));
        assert!(cstore.cas().verify_artifact("..").is_err());
        assert!(cstore.cas().quarantine_if_corrupt("..", None).is_ok());

        let lookup_res = cstore.lookup("k-bad").unwrap();
        assert!(
            lookup_res.is_none(),
            "lookup with invalid digest must return None"
        );
        assert!(
            compute_root.is_dir(),
            "compute_root must remain intact after lookup"
        );
        assert!(
            db_path.is_file(),
            "cache.db must remain intact after lookup"
        );

        cstore.prune_with_grace(0, 0).unwrap();
        assert!(
            compute_root.is_dir(),
            "compute_root must remain intact after prune_with_grace(0, 0)"
        );
        assert!(
            db_path.is_file(),
            "cache.db must remain intact after prune_with_grace(0, 0)"
        );
    }
}

#[test]
fn observer_error_stops_dependents_and_retry_reuses_completed_artifact() {
    let (dir, store, head) = init_git_repo(&[("value", "original\n")]);
    let root = dir.path();
    let id = create_delta(&store, root, "candidate", &head, vec![]);
    let batch = engine::PinnedBatch::resolve(&store, &["candidate".into()]).unwrap();
    let engine = ComputeEngine::open(root).unwrap();
    let mut build = basic_step("build", "mkdir dist && cp value dist/result");
    build.outputs.push("dist".into());
    let mut check = basic_step("check", "cat dist/result");
    check.deps.push("build".into());
    let plan = ComputePlan {
        steps: vec![build, check],
    };

    let err = engine
        .run_pinned_observed(&batch, &plan, 1, |label, report| {
            assert_eq!(label, "candidate");
            assert_eq!(report.delta_id, id);
            assert_eq!(report.step_name, "build");
            assert_eq!(report.status, StepStatus::Executed);
            assert!(report.artifact_digest.is_some());
            Err(std::io::Error::from(std::io::ErrorKind::BrokenPipe).into())
        })
        .unwrap_err();
    assert!(matches!(err, ComputeError::Io(e) if e.kind() == std::io::ErrorKind::BrokenPipe));

    // The sink failed after publication. Only the dependent should still
    // need execution, and both steps must be delivered to the new sink.
    let observed = std::sync::Mutex::new(Vec::new());
    let retry = engine
        .run_pinned_observed(&batch, &plan, 1, |_, report| {
            observed.lock().unwrap().push(report.clone());
            Ok(())
        })
        .unwrap();
    let reports = &retry.reports["candidate"];
    assert_eq!(&observed.into_inner().unwrap(), reports);
    assert_eq!(reports.len(), 2);
    assert_eq!(reports[0].status, StepStatus::CacheHit);
    assert_eq!(reports[1].status, StepStatus::Executed);
    assert_eq!(reports[1].stdout, "original\n");
    assert_eq!(retry.failed_count, 0);
}

#[test]
fn pinned_compute_keeps_original_delta_when_a_ref_moves() {
    let (dir, store, head) = init_git_repo(&[("value", "fail\n")]);
    let root = dir.path();
    let original = create_delta(&store, root, "moving", &head, vec![]);
    let batch = engine::PinnedBatch::resolve(&store, &["moving".into()]).unwrap();
    create_delta(
        &store,
        root,
        "passing",
        &head,
        vec![make_blob_op(&store, "value", b"pass\n", false)],
    );
    store
        .set_ref("moving", &store.resolve("passing").unwrap().id)
        .unwrap();

    let plan = ComputePlan {
        steps: vec![basic_step("check", "grep -q pass value")],
    };
    let engine = ComputeEngine::open(root).unwrap();
    let report = engine.run_pinned(&batch, &plan, 2).unwrap();
    let step = &report.reports["moving"][0];
    assert_eq!(step.delta_id, original);
    assert_ne!(step.exit_code, 0);
    assert_eq!(
        engine.run_plan(&store, "moving", &plan).unwrap()[0].exit_code,
        0
    );
}

#[test]
fn compute_git_cannot_discover_enclosing_repository() {
    let (dir, store, head) = init_git_repo(&[("value", "base\n")]);
    let root = dir.path();
    create_delta(&store, root, "candidate", &head, vec![]);
    let mut step = basic_step("check", "git --version && ! git rev-parse --show-toplevel");
    step.env
        .insert("GIT_CEILING_DIRECTORIES".into(), String::new());
    let plan = ComputePlan { steps: vec![step] };
    let report = ComputeEngine::open(root)
        .unwrap()
        .run_plan(&store, "candidate", &plan)
        .unwrap();
    assert_eq!(report[0].exit_code, 0, "{report:?}");
}

#[cfg(unix)]
#[test]
fn remove_dir_all_writable_never_follows_root_or_dangling_symlinks() {
    use std::os::unix::fs::{symlink, PermissionsExt};

    let tmp = TempDir::new().unwrap();
    let external_dir = tmp.path().join("external");
    fs::create_dir_all(&external_dir).unwrap();
    let external_file = external_dir.join("secret.txt");
    fs::write(&external_file, b"keep-me").unwrap();
    fs::set_permissions(&external_file, fs::Permissions::from_mode(0o444)).unwrap();
    fs::set_permissions(&external_dir, fs::Permissions::from_mode(0o555)).unwrap();

    let dir_link = tmp.path().join("link-to-external");
    symlink(&external_dir, &dir_link).unwrap();

    crate::compute::store::remove_dir_all_writable(&dir_link).unwrap();

    assert!(
        fs::symlink_metadata(&dir_link).is_err(),
        "root symlink must be removed"
    );
    assert!(
        external_dir.is_dir() && external_file.is_file(),
        "external target directory and file must remain untouched"
    );
    let file_mode = fs::symlink_metadata(&external_file)
        .unwrap()
        .permissions()
        .mode()
        & 0o777;
    assert_eq!(
        file_mode, 0o444,
        "external file permissions must remain 0o444"
    );

    let dangling_link = tmp.path().join("dangling-link");
    symlink(tmp.path().join("does-not-exist"), &dangling_link).unwrap();
    assert!(fs::symlink_metadata(&dangling_link).is_ok());

    crate::compute::store::remove_dir_all_writable(&dangling_link).unwrap();
    assert!(
        fs::symlink_metadata(&dangling_link).is_err(),
        "dangling symlink must be removed cleanly"
    );

    // Restore permissions so TempDir cleanup succeeds cleanly.
    fs::set_permissions(&external_dir, fs::Permissions::from_mode(0o755)).unwrap();
    fs::set_permissions(&external_file, fs::Permissions::from_mode(0o644)).unwrap();
}

#[test]
fn virtual_compute_input_rejects_shadowing_mutable_ref() {
    let (dir, store, head) = init_git_repo(&[("source", "original")]);
    let id = create_delta(&store, dir.path(), "saved", &head, vec![]);
    let labels = [id.clone()];
    engine::PinnedBatch::resolve(&store, &labels)
        .unwrap()
        .validate_virtual_ids()
        .unwrap();
    let other = create_delta(
        &store,
        dir.path(),
        &id,
        &head,
        vec![make_blob_op(&store, "source", b"changed", false)],
    );
    assert_eq!(store.resolve(&id).unwrap().id.0, other);
    let batch = engine::PinnedBatch::resolve(&store, &labels).unwrap();
    assert!(
        matches!(batch.validate_virtual_ids(), Err(ComputeError::InvalidPlan(e)) if e.contains("shadows"))
    );
}

#[cfg(target_os = "linux")]
#[test]
#[ignore = "requires Linux FUSE, bubblewrap and user namespaces"]
fn virtual_cancellation_reaps_running_step_and_releases_pins() {
    use std::sync::atomic::AtomicBool;
    use std::time::{Duration, Instant};

    let (dir, store, head) = init_git_repo(&[("left.txt", "left"), ("right.txt", "right")]);
    let id = create_delta(
        &store,
        dir.path(),
        "candidate",
        &head,
        vec![make_blob_op(&store, "prefix", b"parent-", false)],
    );
    let engine = ComputeEngine::open_virtual(dir.path()).unwrap();
    let plan = ComputePlan::from_json_str(&serde_json::json!({"steps":[
        {"name":"producer","inputs":"FullTree","command":["/bin/sh","-ec","touch started && exec sleep 15"],
         "outputs":["started"],"env":{"VEPO_FROZEN_HOST_ID":"a".repeat(64)}},
        {"name":"consumer","deps":["producer"],"inputs":"FullTree","command":["/bin/true"],
         "env":{"VEPO_FROZEN_HOST_ID":"a".repeat(64)}}
    ]}).to_string()).unwrap();
    let mounts = engine.store().compute_root().join("mounts");
    let flag = AtomicBool::new(false);
    std::thread::scope(|scope| {
        let signal = scope.spawn(|| {
            let deadline = Instant::now() + Duration::from_secs(10);
            while !fs::read_dir(&mounts)
                .into_iter()
                .flatten()
                .flatten()
                .any(|entry| entry.path().join("root/started").is_file())
            {
                assert!(Instant::now() < deadline, "producer never started");
                std::thread::sleep(Duration::from_millis(10));
            }
            let sent = Instant::now();
            flag.store(true, Ordering::Release);
            sent
        });
        let err = engine
            .run_plan_with_cancel(&store, &id, &plan, Some(&flag))
            .unwrap_err();
        assert!(err.to_string().contains("cancelled"), "{err}");
        assert!(
            signal.join().unwrap().elapsed() < Duration::from_secs(10),
            "cancellation waited for the producer to exit on its own"
        );
    });
    assert_eq!(engine.stats().unwrap().action_count, 0);
    assert!(fs::read_dir(&mounts).unwrap().next().is_none());
    engine.prune(0).unwrap();

    // After cancellation the same runner must mount each unpromoted sibling
    // from its in-memory Delta, including the parent's inherited CAS blob.
    let parent = store.resolve("candidate").unwrap();
    let rows = [("left", "right.txt"), ("right", "left.txt")].map(|(label, remove)| {
        let mut ops = parent.ops.clone();
        ops.push(make_delete_op(remove));
        let child = vepo_core::Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            ops,
            vec![],
            Provenance::new("test", label),
        );
        (label.to_owned(), child)
    });
    let group = store
        .store_variant_group("candidate", &parent.id, &rows)
        .unwrap();
    let batch =
        engine::PinnedBatch::resolve_group(&store, &group, &["right".into(), "left".into()])
            .unwrap();
    store.drop_variant_group(&group).unwrap();
    let read = ComputePlan {
        steps: vec![basic_step("read", "cat prefix *.txt")],
    };
    let result = engine.run_pinned(&batch, &read, 2).unwrap();
    assert_eq!(result.executed_count, 2);
    assert_ne!(
        result.reports["left"][0].input_digest,
        result.reports["right"][0].input_digest
    );
    for (label, child) in rows {
        let step = &result.reports[&label][0];
        assert_eq!(step.delta_id, child.id.0);
        assert_eq!(step.exit_code, 0, "{}", step.stderr);
        assert_eq!(step.stdout, format!("parent-{label}"));
        assert!(store.get_delta(&child.id).is_err());
    }
    assert!(fs::read_dir(mounts).unwrap().next().is_none());
}

#[test]
fn ready_child_does_not_wait_for_unrelated_failure_and_join_still_skips() {
    let (dir, store, head) = init_git_repo(&[("value", "original\n")]);
    let root = dir.path();
    create_delta(&store, root, "one", &head, vec![]);
    let batch = engine::PinnedBatch::resolve(&store, &["one".into()]).unwrap();
    let engine = ComputeEngine::open(root).unwrap();
    let mut producer = basic_step("producer", "mkdir dist && cp value dist/result");
    producer.outputs.push("dist".into());
    let independent = basic_step("independent", "exit 7");
    let mut child = basic_step("child", "cat dist/result");
    child.deps = vec!["producer".into(), "producer".into()];
    let mut join = basic_step("join", "exit 99");
    join.deps = vec!["child".into(), "independent".into()];
    let plan = ComputePlan {
        steps: vec![producer, independent, child, join],
    };

    // Hold the independent report until the ready child completes. A global
    // level barrier would deadlock here. The timeout only bounds regressions.
    let (tx, rx) = std::sync::mpsc::channel();
    let rx = std::sync::Mutex::new(rx);
    let result = engine
        .run_pinned_observed(&batch, &plan, 2, |_, report| {
            match report.step_name.as_str() {
                "independent" => rx
                    .lock()
                    .unwrap()
                    .recv_timeout(std::time::Duration::from_secs(10))
                    .unwrap(),
                "child" => {
                    assert_eq!(report.stdout, "original\n");
                    tx.send(()).unwrap();
                }
                _ => {}
            }
            Ok(())
        })
        .unwrap();
    let reports = &result.reports["one"];
    assert_eq!(
        reports
            .iter()
            .map(|r| r.step_name.as_str())
            .collect::<Vec<_>>(),
        ["producer", "independent", "child", "join"]
    );
    assert_eq!(reports[1].exit_code, 7);
    assert_eq!(reports[3].status, StepStatus::SkippedFailedDep);
    assert_eq!(result.failed_count, 2);
}

#[test]
fn coalesced_observer_error_stops_the_join_without_blocking_its_peer() {
    let (dir, store, head) = init_git_repo(&[("value", "original\n")]);
    let root = dir.path();
    let id = create_delta(&store, root, "candidate", &head, vec![]);
    let batch = engine::PinnedBatch::resolve(&store, &["candidate".into()]).unwrap();
    let engine = ComputeEngine::open(root).unwrap();

    // Two names share a recipe. Only a worker released by the duplicate
    // can run the third root and let the producer finish.
    let gate = TempDir::new().unwrap();
    let marker = gate.path().join("ready");
    let mut left = basic_step(
        "left",
        r#"
        i=0
        while [ ! -f "$READY" ]; do
            i=$((i + 1))
            [ "$i" -lt 500 ] || exit 99
            sleep 0.02
        done
        cat value
    "#,
    );
    left.env
        .insert("READY".into(), marker.display().to_string());
    let mut right = left.clone();
    right.name = "right".into();
    let mut join = basic_step("join", "echo joined");
    join.deps = vec!["left".into(), "right".into()];
    let plan = ComputePlan {
        steps: vec![left, right, basic_step("release", "true"), join],
    };

    // Both observers must be able to enter before either returns. Bound the
    // wait so serial delivery or a missed wakeup fails instead of hanging.
    let seen = std::sync::Mutex::new(BTreeMap::new());
    let entered = std::sync::Condvar::new();
    let err = engine
        .run_pinned_observed(&batch, &plan, 2, |label, step| {
            assert_eq!(label, "candidate");
            assert_eq!(step.delta_id, id);
            assert_eq!(step.exit_code, 0);
            if step.step_name == "release" {
                fs::write(&marker, b"ready")?;
                return Ok(());
            }
            assert!(matches!(step.step_name.as_str(), "left" | "right"));
            assert_eq!(step.stdout, "original\n");
            let mut reports = seen.lock().unwrap();
            assert!(reports
                .insert(step.step_name.clone(), step.status)
                .is_none());
            entered.notify_all();
            let (reports, _) = entered
                .wait_timeout_while(reports, std::time::Duration::from_secs(10), |rows| {
                    rows.len() < 2
                })
                .unwrap();
            assert_eq!(reports.len(), 2);
            if step.status == StepStatus::InflightCoalesced {
                return Err(std::io::Error::from(std::io::ErrorKind::BrokenPipe).into());
            }
            assert_eq!(step.status, StepStatus::Executed);
            Ok(())
        })
        .unwrap_err();
    assert!(matches!(err, ComputeError::Io(e) if e.kind() == std::io::ErrorKind::BrokenPipe));

    // Publication preceded delivery. The failed sink leaves only the join to run.
    let retry = engine.run_pinned(&batch, &plan, 2).unwrap();
    assert_eq!(retry.cache_hit_count, 3);
    assert_eq!(retry.executed_count, 1);
    assert_eq!(retry.reports["candidate"][3].stdout, "joined\n");
}

#[test]
fn ready_child_does_not_wait_for_a_peer_delta() {
    let (dir, store, head) = init_git_repo(&[("value", "original\n")]);
    let root = dir.path();
    for label in ["blocked", "free"] {
        create_delta(&store, root, label, &head, vec![]);
    }
    let batch = engine::PinnedBatch::resolve(&store, &["blocked".into(), "free".into()]).unwrap();
    let engine = ComputeEngine::open(root).unwrap();
    let mut child = basic_step("child", "echo done");
    child.deps.push("root".into());
    let plan = ComputePlan {
        steps: vec![basic_step("root", "cat value"), child],
    };
    let (tx, rx) = std::sync::mpsc::channel();
    let rx = std::sync::Mutex::new(rx);
    let report = engine
        .run_pinned_observed(&batch, &plan, 2, |label, step| {
            match (label, step.step_name.as_str()) {
                ("blocked", "root") => rx
                    .lock()
                    .unwrap()
                    .recv_timeout(std::time::Duration::from_secs(10))
                    .unwrap(),
                ("free", "child") => tx.send(()).unwrap(),
                _ => {}
            }
            Ok(())
        })
        .unwrap();
    assert_eq!(report.failed_count, 0);
    assert_eq!(report.executed_count, 2);
    assert_eq!(report.cache_hit_count + report.coalesced_count, 2);
    assert_eq!(report.reports["blocked"].len(), 2);
    assert_eq!(report.reports["free"].len(), 2);
}

#[test]
fn ready_worker_bound_handles_repeated_fan_in_and_wide_fan_out() {
    let mut plan = ComputePlan { steps: vec![] };
    let mut previous = Vec::new();
    for level in 0..100 {
        let mut next = Vec::new();
        for side in 0..2 {
            let mut step = basic_step(&format!("node-{level}-{side}"), "true");
            step.deps.clone_from(&previous);
            next.push(step.name.clone());
            plan.steps.push(step);
        }
        previous = next;
    }
    // Counting each fanout independently would start 200 workers for two lanes.
    assert_eq!(plan.graph(false).unwrap().worker_bound(), 2);
    for i in 0..32 {
        let mut step = basic_step(&format!("leaf-{i}"), "true");
        step.deps.clone_from(&previous);
        plan.steps.push(step);
    }
    assert_eq!(plan.graph(false).unwrap().worker_bound(), 32);
}

#[cfg(target_os = "macos")]
mod warm_program {
    use super::*;
    use std::os::unix::fs::{symlink, MetadataExt, PermissionsExt};

    fn chmod(path: &Path, mode: u32) {
        fs::set_permissions(path, fs::Permissions::from_mode(mode)).unwrap();
    }

    fn fixture(mode: u32) -> (TempDir, ComputeStore, String) {
        let tmp = TempDir::new().unwrap();
        let store = ComputeStore::open(tmp.path()).unwrap();
        let src = tmp.path().join("tool");
        fs::write(&src, b"original").unwrap();
        chmod(&src, mode);
        let digest = store
            .cas()
            .publish_outputs(tmp.path(), &["tool".into()])
            .unwrap()
            .unwrap();
        (tmp, store, digest)
    }

    #[test]
    fn concurrent_creation_reuses_one_private_inode_until_prune() {
        let (_tmp, store, digest) = fixture(0o755);
        let cas = store.cas();
        let dir = cas.artifact_dir(&digest);
        let barrier = std::sync::Barrier::new(8);
        let observed = std::thread::scope(|scope| {
            let handles: Vec<_> = (0..8)
                .map(|_| {
                    scope.spawn(|| {
                        barrier.wait();
                        let path = cas.warm_program(&digest, "tool", None).unwrap();
                        let meta = fs::symlink_metadata(&path).unwrap();
                        assert!(meta.is_file());
                        assert_eq!(meta.mode() & 0o7777, 0o555);
                        assert_eq!(meta.nlink(), 1);
                        assert_eq!(fs::read(&path).unwrap(), b"original");
                        (path, meta.ino())
                    })
                })
                .collect();
            handles
                .into_iter()
                .map(|h| h.join().unwrap())
                .collect::<Vec<_>>()
        });
        let path = cas.warm_program(&digest, "tool", None).unwrap();
        assert_eq!(path.parent(), Some(dir.canonicalize().unwrap().as_path()));
        let inode = fs::metadata(&path).unwrap().ino();
        assert_ne!(inode, fs::metadata(dir.join("files/tool")).unwrap().ino());
        for pair in observed {
            assert_eq!(pair, (path.clone(), inode));
        }
        cas.verify_artifact(&digest).unwrap();
        assert!(store.prune_with_grace(0, 0).unwrap() > 0);
        assert!(!dir.exists());
        assert!(cas.warm_program(&digest, "tool", None).is_err());
    }

    #[test]
    fn cancellation_interrupts_digest_lock_wait() {
        use std::sync::atomic::AtomicBool;
        use std::sync::mpsc::{channel, RecvTimeoutError};
        use std::time::Duration;

        let (_tmp, store, digest) = fixture(0o755);
        let cas = store.cas();
        let cancel = AtomicBool::new(false);
        let (started, ready) = channel();
        let (send, recv) = channel();
        std::thread::scope(|scope| {
            let held = fs::File::open(cas.artifacts_dir().join(format!(".lock-{digest}"))).unwrap();
            held.lock().unwrap();
            scope.spawn(|| {
                started.send(()).unwrap();
                let result = cas.warm_program(&digest, "tool", Some(&cancel));
                let _ = send.send(result);
            });
            ready.recv_timeout(Duration::from_secs(5)).unwrap();
            let early = recv.recv_timeout(Duration::from_millis(50));
            cancel.store(true, Ordering::Release);
            let result = recv.recv_timeout(Duration::from_secs(5));
            // Release before assertions and the scoped join, even if cancellation failed.
            drop(held);
            assert!(matches!(early, Err(RecvTimeoutError::Timeout)));
            let err = result
                .expect("waiter stayed blocked until unlock")
                .unwrap_err();
            assert!(
                matches!(err, ComputeError::Execution(ref msg) if msg == "compute cancelled"),
                "{err}"
            );
        });
        cas.warm_program(&digest, "tool", None).unwrap();
    }

    #[test]
    fn rejects_invalid_roots_and_non_executable_outputs() {
        let (_tmp, store, digest) = fixture(0o644);
        assert!(store.cas().warm_program(&digest, "tool", None).is_err());
        let (_tmp, store, digest) = fixture(0o755);
        let cas = store.cas();
        for name in ["", ".", "..", "other", "./tool", "dir/../tool", "/tool"] {
            assert!(cas.warm_program(&digest, name, None).is_err(), "{name:?}");
        }
        assert!(cas.warm_program("..", "tool", None).is_err());
        cas.warm_program(&digest, "tool", None).unwrap();
    }

    #[test]
    fn rejects_mutated_or_linked_mirror() {
        let (tmp, store, digest) = fixture(0o755);
        let warm = || store.cas().warm_program(&digest, "tool", None);
        let path = warm().unwrap();
        chmod(&path, 0o755);
        assert!(warm().is_err());
        chmod(&path, 0o555);
        let alias = tmp.path().join("alias");
        fs::hard_link(&path, &alias).unwrap();
        assert!(warm().is_err());
        fs::remove_file(&alias).unwrap();
        fs::rename(&path, &alias).unwrap();
        symlink(&alias, &path).unwrap();
        assert!(warm().is_err());
        fs::remove_file(&path).unwrap();
        fs::rename(&alias, &path).unwrap();
        chmod(&path, 0o755);
        fs::write(&path, b"modified").unwrap();
        chmod(&path, 0o555);
        assert!(warm().is_err());
        store.cas().verify_artifact(&digest).unwrap();
    }

    #[test]
    fn valid_mirror_does_not_mask_source_corruption() {
        let (tmp, store, digest) = fixture(0o755);
        let cas = store.cas();
        let warm = || cas.warm_program(&digest, "tool", None);
        let path = warm().unwrap();
        let files = cas.artifact_dir(&digest).join("files");
        let moved = tmp.path().join("moved");
        fs::rename(&files, &moved).unwrap();
        symlink(&moved, &files).unwrap();
        assert!(warm().is_err());
        fs::remove_file(&files).unwrap();
        fs::rename(&moved, &files).unwrap();
        let source = files.join("tool");
        chmod(&source, 0o644);
        assert!(warm().is_err());
        chmod(&source, 0o755);
        fs::write(&source, b"modified").unwrap();
        assert!(warm().is_err());
        assert_eq!(fs::read(&path).unwrap(), b"original");
    }
}

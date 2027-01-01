use super::{Leaf, DESCENDANT_TREE_BYTES};
use crate::{PinnedRepo, PinnedView};
use std::{fmt::Write, fs, path::Path, process::Command};
use vepo_core::{BaseRef, Provenance, VepoStore};

fn git(root: &Path, args: &[&str], input: &str) -> String {
    let input_path = root.join("fixture-input");
    fs::write(&input_path, input).unwrap();
    let result = Command::new("git")
        .args(args)
        .current_dir(root)
        .env_clear()
        .env("PATH", std::env::var_os("PATH").unwrap())
        .env("HOME", root)
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .env("GIT_AUTHOR_NAME", "Vepo Test")
        .env("GIT_AUTHOR_EMAIL", "test@vepo.dev")
        .env("GIT_COMMITTER_NAME", "Vepo Test")
        .env("GIT_COMMITTER_EMAIL", "test@vepo.dev")
        .stdin(fs::File::open(input_path).unwrap())
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "git {args:?}: {}",
        String::from_utf8_lossy(&result.stderr)
    );
    String::from_utf8(result.stdout).unwrap().trim().into()
}

fn report_cache(view: &PinnedView<'_>, lane: &str, phase: &str, expected: usize) {
    let retained = view.tree.cached_descendants();
    assert_eq!(retained, expected, "{lane}/{phase}");
    eprintln!(
        "buffer-history lane={lane} phase={phase} retained={retained} capacity={}",
        view.tree.descendants.bytes
    );
}

fn read_leaf(
    repo: &PinnedRepo<'_>,
    view: &mut PinnedView<'_>,
    path: &str,
    expected_objects: u64,
) -> Result<Leaf, crate::DirectError> {
    let before = repo.object_work();
    let leaf = view.leaf(path);
    let after = repo.object_work();
    assert_eq!(after.attempts - before.attempts, expected_objects, "{path}");
    assert_eq!(
        after.acquired - before.acquired,
        if leaf.is_ok() { expected_objects } else { 0 },
        "{path}"
    );
    leaf
}

#[test]
fn failed_loose_tree_reads_can_clear_capacity_left_by_an_oversized_tree() {
    let temp = tempfile::tempdir().unwrap();
    let holding = tempfile::tempdir().unwrap();
    let root = temp.path();
    git(root, &["init", "-qb", "main", "--object-format=sha1"], "");
    let early_bytes = "package early\n";
    let late_bytes = "package late\n";
    let heavy_bytes = "package heavy\n";
    let early_blob = git(root, &["hash-object", "-w", "--stdin"], early_bytes);
    let late_blob = git(root, &["hash-object", "-w", "--stdin"], late_bytes);
    let heavy_blob = git(root, &["hash-object", "-w", "--stdin"], heavy_bytes);
    let early = git(
        root,
        &["mktree"],
        &format!("100644 blob {early_blob}\tcode.go\n"),
    );
    let late = git(
        root,
        &["mktree"],
        &format!("100755 blob {late_blob}\tcode.go\n"),
    );
    let mut heavy_listing = format!("100644 blob {heavy_blob}\tcode.go\n");
    let padding = "x".repeat(166);
    for i in 0..23_000 {
        writeln!(heavy_listing, "100644 blob {heavy_blob}\tf{i:05}-{padding}").unwrap();
    }
    let heavy = git(root, &["mktree"], &heavy_listing);
    drop(heavy_listing);
    let root_id = git(
        root,
        &["mktree"],
        &format!(
            "040000 tree {early}\tearly\n040000 tree {heavy}\theavy\n040000 tree {late}\tlate\n"
        ),
    );
    let commit = git(root, &["commit-tree", &root_id, "-m", "buffer history"], "");
    git(root, &["update-ref", "HEAD", &commit], "");
    assert!(!root.join(".git/objects/info/alternates").exists());
    assert!(fs::read_dir(root.join(".git/objects/pack"))
        .unwrap()
        .next()
        .is_none());
    let git_size = |id: &str| {
        git(root, &["cat-file", "-s", id], "")
            .parse::<usize>()
            .unwrap()
    };
    let heavy_len = git_size(&heavy);
    let late_len = git_size(&late);
    assert!(heavy_len > DESCENDANT_TREE_BYTES);
    assert!(late_len < 128 && git_size(&early) < 128);
    let store = VepoStore::init(root).unwrap();
    let delta = store
        .create_root_delta(
            "tree-buffer-test",
            BaseRef {
                repo_root: root.display().to_string(),
                git_oid: commit,
            },
            vec![],
            Provenance::new("tree-buffer-test", "base"),
            false,
        )
        .unwrap();
    let early_leaf = Leaf::File(early_bytes.as_bytes().to_vec(), false);
    let heavy_leaf = Leaf::File(heavy_bytes.as_bytes().to_vec(), false);
    let late_leaf = Leaf::File(late_bytes.as_bytes().to_vec(), true);
    let loose = |id: &str| root.join(".git/objects").join(&id[..2]).join(&id[2..]);
    let late_tree = loose(&late);
    let late_blob = loose(&late_blob);
    let holding_tree = holding.path().join("late-tree");
    assert!(late_tree.is_file() && late_blob.is_file());

    // Measure the carried allocation on a separate handle so the probe cannot
    // change the normal view's next use of its freelist.
    {
        let repo = PinnedRepo::open(root).unwrap().share_objects();
        let mut view = repo.view(&delta, store.cas()).unwrap();
        assert_eq!(
            read_leaf(&repo, &mut view, "early/code.go", 2).unwrap(),
            early_leaf
        );
        assert_eq!(
            read_leaf(&repo, &mut view, "heavy/code.go", 2).unwrap(),
            heavy_leaf
        );
        let late_id = gix::ObjectId::from_hex(late.as_bytes()).unwrap();
        let decoded = repo.repo.find_tree(late_id).unwrap();
        assert_eq!(decoded.data.len(), late_len);
        assert!(decoded.data.capacity() > DESCENDANT_TREE_BYTES);
        eprintln!(
            "buffer-history diagnostic heavy_len={heavy_len} late_len={late_len} late_capacity={}",
            decoded.data.capacity()
        );
    }

    for (lane, visit_heavy, freelist, held_reads) in [
        ("pooled-zero", true, true, 0),
        ("pooled-one", true, true, 1),
        ("pooled-two", true, true, 2),
        ("no-freelist", true, false, 1),
        ("small-only", false, true, 1),
    ] {
        let mut repo = PinnedRepo::open(root).unwrap().share_objects();
        if !freelist {
            let _ = repo.repo.set_freelist(None);
        }
        let mut view = repo.view(&delta, store.cas()).unwrap();
        assert_eq!(
            read_leaf(&repo, &mut view, "early/code.go", 2).unwrap(),
            early_leaf
        );
        report_cache(&view, lane, "early", 1);
        if visit_heavy {
            assert_eq!(
                read_leaf(&repo, &mut view, "heavy/code.go", 2).unwrap(),
                heavy_leaf
            );
            report_cache(&view, lane, "heavy", 1);
        }
        let initially_retained = !visit_heavy || !freelist;
        assert_eq!(
            read_leaf(&repo, &mut view, "late/code.go", 2).unwrap(),
            late_leaf
        );
        report_cache(
            &view,
            lane,
            "late-before-hold",
            1 + usize::from(initially_retained),
        );

        fs::rename(&late_tree, &holding_tree).unwrap();
        assert!(!late_tree.exists() && holding_tree.is_file() && late_blob.is_file());
        for _ in 0..held_reads {
            let held = read_leaf(&repo, &mut view, "late/code.go", 1);
            if initially_retained {
                assert_eq!(held.unwrap(), late_leaf);
            } else {
                let error = held.unwrap_err().to_string();
                assert!(
                    error.contains(&format!("missing Git object {late}")),
                    "{error}"
                );
            }
        }
        eprintln!(
            "buffer-history lane={lane} held_reads={held_reads} successful={initially_retained}"
        );
        fs::rename(&holding_tree, &late_tree).unwrap();
        assert!(late_tree.is_file() && !holding_tree.exists() && late_blob.is_file());

        let first_restored_objects = if initially_retained { 1 } else { 2 };
        assert_eq!(
            read_leaf(&repo, &mut view, "late/code.go", first_restored_objects).unwrap(),
            late_leaf
        );
        let retained_after_restore = initially_retained || held_reads == 2;
        report_cache(
            &view,
            lane,
            "late-after-restore",
            1 + usize::from(retained_after_restore),
        );
        let second_restored_objects = if retained_after_restore { 1 } else { 2 };
        assert_eq!(
            read_leaf(&repo, &mut view, "late/code.go", second_restored_objects).unwrap(),
            late_leaf
        );
        assert_eq!(
            read_leaf(&repo, &mut view, "early/code.go", 1).unwrap(),
            early_leaf
        );
        eprintln!(
            "buffer-history lane={lane} restored_objects={first_restored_objects},{second_restored_objects}"
        );
    }
}

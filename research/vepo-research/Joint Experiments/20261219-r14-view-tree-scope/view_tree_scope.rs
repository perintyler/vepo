use super::*;
use vepo_direct::source::{Leaf, ObjectWork};

fn acquired_since(repo: &PinnedRepo<'_>, before: ObjectWork, expected: (u64, u64), label: &str) {
    let after = repo.object_work();
    let actual = (
        after.attempts - before.attempts,
        after.acquired - before.acquired,
    );
    assert_eq!(actual, expected, "{label}");
    eprintln!(
        "view-tree-scope stage={label} attempts={} acquired={}",
        actual.0, actual.1
    );
}

#[test]
fn a_checked_view_retains_a_descendant_tree_and_reacquires_each_leaf() {
    let temp = tempfile::tempdir().unwrap();
    let holding = tempfile::tempdir().unwrap();
    let root = temp.path();
    let a = "nested/a.go";
    let b = "nested/b.go";
    let source_a = b"package p\nvar _ = 07\n";
    let source_b = b"package p\nvar _ = 08\n";
    git(root, &["init", "-qb", "main"]);
    fs::create_dir(root.join("nested")).unwrap();
    fs::write(root.join(a), source_a).unwrap();
    fs::write(root.join(b), source_b).unwrap();
    git(root, &["add", "."]);
    git(root, &["update-index", "--chmod=+x", a]);
    git(root, &["commit", "-qm", "base"]);
    assert!(!root.join(".git/objects/info/alternates").exists());
    assert!(fs::read_dir(root.join(".git/objects/pack"))
        .unwrap()
        .next()
        .is_none());
    let tree_id = git(root, &["rev-parse", "HEAD:nested"]);
    let a_id = git(root, &["rev-parse", "HEAD:nested/a.go"]);
    let b_id = git(root, &["rev-parse", "HEAD:nested/b.go"]);
    assert_eq!(git(root, &["cat-file", "-t", &tree_id]), "tree");
    assert_eq!(git(root, &["cat-file", "-t", &a_id]), "blob");
    assert_eq!(git(root, &["cat-file", "-t", &b_id]), "blob");
    assert_ne!(a_id, b_id);
    let store = VepoStore::init(root).unwrap();
    let source = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let delta = store
        .create_root_delta(
            "view-cut",
            source,
            vec![],
            Provenance::new("view-cut", "base"),
            false,
        )
        .unwrap();
    let request = || Request {
        deltas: vec![delta.id.0.clone()],
        drafts: vec![],
        paths: vec![a.into(), b.into()],
    };
    let observe = || Session::default().run(root, request()).unwrap();
    let (mut baseline, initial_parses) = observe();
    assert_eq!(initial_parses, 2);
    assert_eq!(baseline.results.len(), 1);
    let baseline = baseline.results.pop().unwrap();
    let Outcome::ParseError(checked) = &baseline else {
        panic!("expected the second Go diagnostic");
    };
    assert_eq!(checked.delta_id, delta.id.as_str());
    assert!(checked.draft.is_none());
    assert_eq!(checked.files.len(), 2);
    assert_eq!(checked.files[0].path, a);
    assert_eq!(checked.files[1].path, b);
    assert!(checked.files[0].executable);
    assert!(!checked.files[1].executable);
    assert!(checked.files[0].issue.is_none());
    assert!(checked.files[1].issue.is_some());

    let loose = |id: &str| root.join(".git/objects").join(&id[..2]).join(&id[2..]);
    let tree_path = loose(&tree_id);
    let a_path = loose(&a_id);
    let b_path = loose(&b_id);
    let held_tree = holding.path().join("tree");
    let held_b = holding.path().join("second-leaf");
    assert!(tree_path.is_file() && a_path.is_file() && b_path.is_file());

    fs::rename(&b_path, &held_b).unwrap();
    assert!(tree_path.is_file() && a_path.is_file() && !b_path.exists());
    let repo = PinnedRepo::open(root).unwrap().share_objects();
    let before = repo.object_work();
    let mut warmed = repo.view(&delta, store.cas()).unwrap();
    acquired_since(&repo, before, (2, 2), "open-warmed-view");
    let before = repo.object_work();
    let first = warmed.leaf(a).unwrap();
    assert_eq!(first, Leaf::File(source_a.to_vec(), true));
    acquired_since(&repo, before, (2, 2), "first-leaf-with-tree");
    let before = repo.object_work();
    assert!(warmed.leaf(b).unwrap_err().to_string().contains(&b_id));
    acquired_since(&repo, before, (1, 0), "second-leaf-held");

    fs::rename(&tree_path, &held_tree).unwrap();
    assert!(!tree_path.exists() && !b_path.exists());
    fs::rename(&held_b, &b_path).unwrap();
    assert!(!tree_path.exists() && b_path.is_file());
    let before = repo.object_work();
    let second = warmed.leaf(b).unwrap();
    assert_eq!(second, Leaf::File(source_b.to_vec(), false));
    acquired_since(&repo, before, (1, 1), "warmed-tree-fresh-second-leaf");
    assert!(!tree_path.exists() && b_path.is_file());

    let before = repo.object_work();
    let mut fresh_same_repo = repo.view(&delta, store.cas()).unwrap();
    acquired_since(&repo, before, (2, 2), "open-fresh-view");
    let before = repo.object_work();
    assert!(fresh_same_repo
        .leaf(b)
        .unwrap_err()
        .to_string()
        .contains(&tree_id));
    acquired_since(&repo, before, (1, 0), "new-view-shared-batch-tree-held");
    let (fresh_report, parses) = observe();
    assert_eq!(parses, 0);
    assert_eq!(fresh_report.results.len(), 1);
    let Outcome::Unavailable {
        delta_id,
        draft,
        error,
    } = &fresh_report.results[0]
    else {
        panic!("a fresh ordinary request lost the original tree requirement");
    };
    assert_eq!(delta_id.as_deref(), Some(delta.id.as_str()));
    assert!(draft.is_none());
    assert!(error.contains(&tree_id), "{error}");

    fs::rename(&b_path, &held_b).unwrap();
    assert!(!tree_path.exists() && !b_path.exists());
    let before = repo.object_work();
    assert!(warmed.leaf(b).unwrap_err().to_string().contains(&b_id));
    acquired_since(
        &repo,
        before,
        (1, 0),
        "warmed-tree-previously-acquired-leaf-held",
    );

    let files = [(a, first), (b, second)]
        .into_iter()
        .map(|(path, leaf)| {
            let text = document(path, None, || Ok(leaf)).unwrap().freeze().unwrap();
            File::new(path.into(), LangKind::Go, text)
        })
        .collect();
    let replay = Input {
        delta_id: delta.id.0.clone(),
        draft: None,
        files,
    }
    .check(&syntax_issue);
    assert_eq!(
        serde_json::to_vec(&replay).unwrap(),
        serde_json::to_vec(&baseline).unwrap()
    );
    eprintln!("view-tree-scope stage=retained-parser-replay exact_baseline=true physical_tree_present=false physical_second_leaf_present=false");

    fs::rename(&held_tree, &tree_path).unwrap();
    fs::rename(&held_b, &b_path).unwrap();
    assert!(tree_path.is_file() && b_path.is_file());
    let (mut restored, parses) = observe();
    assert_eq!(parses, 2);
    assert_eq!(restored.results.len(), 1);
    let outcome = restored.results.pop().unwrap();
    assert_eq!(
        serde_json::to_vec(&outcome).unwrap(),
        serde_json::to_vec(&baseline).unwrap()
    );
    eprintln!("view-tree-scope stage=restored exact_baseline=true parses={parses}");
}

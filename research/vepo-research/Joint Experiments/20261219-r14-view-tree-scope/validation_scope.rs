
#[test]
fn namespace_validation_does_not_populate_the_descendant_walk_cache() {
    let temp = tempfile::tempdir().unwrap();
    let holding = tempfile::tempdir().unwrap();
    let root = temp.path();
    let edited = "nested/a.go";
    let sibling = "nested/b.go";
    let base_a = b"package p\nvar A = 1\n";
    let saved_b = b"package p\nvar B = 1\n";
    let overlay_a = b"package p\nvar A = 2\n";
    git(root, &["init", "-qb", "main"]);
    fs::create_dir(root.join("nested")).unwrap();
    fs::write(root.join(edited), base_a).unwrap();
    fs::write(root.join(sibling), saved_b).unwrap();
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "base"]);
    assert!(!root.join(".git/objects/info/alternates").exists());
    assert!(fs::read_dir(root.join(".git/objects/pack")).unwrap().next().is_none());
    let oid = git(root, &["rev-parse", "HEAD:nested"]);
    assert_eq!(git(root, &["cat-file", "-t", &oid]), "tree");
    let store = VepoStore::init(root).unwrap();
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let delta = store
        .create_root_delta(
            "namespace-cut",
            base,
            vec![DeltaOp {
                path: edited.into(),
                key: "file:*".into(),
                tier: OpTier::Blob,
                op: OpKind::PutBlob {
                    blob: store.put_blob(overlay_a).unwrap(),
                    executable: true,
                    base_hash: None,
                },
            }],
            Provenance::new("view-cut", "one nested overlay"),
            false,
        )
        .unwrap();
    let repo = PinnedRepo::open(root).unwrap().share_objects();
    let before = repo.object_work();
    let mut checked_only = repo.view(&delta, store.cas()).unwrap();
    acquired_since(&repo, before, (3, 3), "namespace-only-open");
    let before = repo.object_work();
    let mut walked = repo.view(&delta, store.cas()).unwrap();
    acquired_since(&repo, before, (3, 3), "namespace-before-path-walk-open");
    let before = repo.object_work();
    assert_eq!(walked.leaf(edited).unwrap(), Leaf::File(overlay_a.to_vec(), true));
    acquired_since(&repo, before, (2, 2), "path-walk-reads-tree-after-validation");

    let object = root.join(".git/objects").join(&oid[..2]).join(&oid[2..]);
    let held = holding.path().join("directory");
    assert!(object.is_file());
    fs::rename(&object, &held).unwrap();
    assert!(!object.exists());

    let before = repo.object_work();
    let missing_tree = checked_only.leaf(sibling).unwrap_err().to_string();
    assert!(missing_tree.contains(&format!("missing Git object {oid}")), "{missing_tree}");
    acquired_since(&repo, before, (1, 0), "namespace-only-first-leaf-tree-held");

    let before = repo.object_work();
    let from_warmed = walked.leaf(sibling).unwrap();
    assert_eq!(from_warmed, Leaf::File(saved_b.to_vec(), false));
    acquired_since(&repo, before, (1, 1), "walk-warmed-sibling-tree-held");

    let before = repo.object_work();
    let directory_error = repo.view(&delta, store.cas()).err().unwrap().to_string();
    assert!(directory_error.contains("cannot read Git tree at \"nested/\""), "{directory_error}");
    acquired_since(&repo, before, (3, 2), "new-view-namespace-tree-held");

    let request = || Request {
        deltas: vec![delta.id.0.clone()],
        drafts: vec![],
        paths: vec![sibling.into()],
    };
    let (mut ordinary, parses) = Session::default().run(root, request()).unwrap();
    assert_eq!(parses, 0);
    assert_eq!(ordinary.results.len(), 1);
    let Outcome::Unavailable { delta_id, draft, error } = ordinary.results.pop().unwrap() else {
        panic!("fresh ordinary syntax did not fail the held namespace");
    };
    assert_eq!(delta_id.as_deref(), Some(delta.id.as_str()));
    assert!(draft.is_none());
    assert!(error.contains(&directory_error), "{error}");
    eprintln!("view-tree-scope stage=namespace-errors-differ checked_view={missing_tree:?} fresh_view={directory_error:?} ordinary_parses={parses}");

    fs::rename(&held, &object).unwrap();
    let before = repo.object_work();
    assert_eq!(checked_only.leaf(sibling).unwrap(), from_warmed);
    acquired_since(&repo, before, (2, 2), "namespace-only-sibling-after-restoration");
    let before = repo.object_work();
    assert_eq!(checked_only.leaf(sibling).unwrap(), from_warmed);
    acquired_since(&repo, before, (1, 1), "namespace-only-view-now-warmed");
    let (mut restored, parses) = Session::default().run(root, request()).unwrap();
    assert_eq!(parses, 1);
    assert_eq!(restored.results.len(), 1);
    let Outcome::Clean(checked) = restored.results.pop().unwrap() else {
        panic!("expected the fresh sibling after restoration");
    };
    assert_eq!(checked.delta_id, delta.id.as_str());
    assert!(checked.draft.is_none());
    assert_eq!(checked.files.len(), 1);
    assert_eq!(checked.files[0].path, sibling);
    assert_eq!(checked.files[0].digest, HashId::from_bytes(saved_b).0);
    assert!(!checked.files[0].executable);
}

#[test]
fn retained_file_receipts_do_not_attest_to_joint_source_availability() {
    let tmp = tempfile::tempdir().unwrap();
    let checkout = tmp.path().join("repo");
    fs::create_dir(&checkout).unwrap();
    let root = checkout.as_path();
    let (store, _) = fixture(root);
    fs::write(root.join("src/next.rs"), "fn next() {}\n").unwrap();
    git(root, &["add", "--chmod=+x", "src/next.rs"]);
    git(root, &["commit", "-qm", "add executable source"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let delta = store
        .create_root_delta(
            "d",
            base.clone(),
            vec![],
            Provenance::new("test", "d"),
            false,
        )
        .unwrap();
    let paths = [
        ("src/lib.rs".to_owned(), LangKind::Rust),
        ("src/next.rs".to_owned(), LangKind::Rust),
    ];
    let acquire = |paths: &[(String, LangKind)], delta_id: &HashId| {
        let _guard = store.acquire_pub_lock().unwrap();
        let repo = PinnedRepo::open(root).unwrap();
        bind(&store, &repo, paths, &Target::Saved(delta_id.0.clone()))
    };
    let baseline = acquire(&paths, &delta.id).unwrap().check(&syntax_issue);
    let Outcome::Clean(report) = &baseline else {
        panic!("readable baseline did not parse: {baseline:?}");
    };
    assert_eq!(report.delta_id, delta.id.0);
    assert!(!report.files[0].executable);
    assert!(report.files[1].executable);

    let object = |path: &str| git(root, &["rev-parse", &format!("HEAD:{path}")]);
    let first = object(&paths[0].0);
    let second = object(&paths[1].0);
    assert_ne!(first, second);
    let loose = |id: &str| root.join(".git/objects").join(&id[..2]).join(&id[2..]);
    assert!(!root.join(".git/objects/info/alternates").exists());
    assert!(fs::read_dir(root.join(".git/objects/pack"))
        .unwrap()
        .next()
        .is_none());

    let missing = |paths: &[(String, LangKind)], object: &str| {
        let Err(error) = acquire(paths, &delta.id) else {
            panic!("fresh acquisition accepted missing Git object {object}");
        };
        assert!(error.to_string().contains(object), "{error}");
    };
    let hold_first = tmp.path().join("held-first");
    let hold_second = tmp.path().join("held-second");

    fs::rename(loose(&second), &hold_second).unwrap();
    missing(&paths, &second);
    let mut left = acquire(&paths[..1], &delta.id).unwrap();
    fs::rename(loose(&first), &hold_first).unwrap();
    assert!(!loose(&first).exists() && !loose(&second).exists());
    missing(&paths, &first);
    fs::rename(&hold_second, loose(&second)).unwrap();
    missing(&paths, &first);
    let right = acquire(&paths[1..], &delta.id).unwrap();
    fs::rename(loose(&second), &hold_second).unwrap();
    assert!(!loose(&first).exists() && !loose(&second).exists());
    missing(&paths[..1], &first);
    missing(&paths[1..], &second);

    assert_eq!(left.delta_id, delta.id.0);
    assert_eq!(right.delta_id, delta.id.0);
    assert!(left.draft.is_none() && right.draft.is_none());
    left.files.extend(right.files);
    let retained = left.check(&syntax_issue);
    assert_eq!(
        serde_json::to_value(&retained).unwrap(),
        serde_json::to_value(&baseline).unwrap()
    );

    fs::rename(hold_first, loose(&first)).unwrap();
    fs::rename(hold_second, loose(&second)).unwrap();
    fs::write(root.join("src/next.rs"), "fn replacement() {}\n").unwrap();
    git(root, &["add", "--chmod=-x", "src/next.rs"]);
    git(root, &["commit", "-qm", "alternate source"]);
    let alternate_base = BaseRef {
        repo_root: base.repo_root,
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let decoy = store
        .create_root_delta(
            "d",
            alternate_base,
            vec![],
            Provenance::new("test", "alternate revision"),
            true,
        )
        .unwrap();
    let Outcome::Clean(replaced) = acquire(&paths, &decoy.id).unwrap().check(&syntax_issue) else {
        panic!("alternate revision did not parse");
    };
    assert_ne!(replaced.delta_id, report.delta_id);
    assert_ne!(replaced.files[1].digest, report.files[1].digest);
    assert!(!replaced.files[1].executable);
    let restored = acquire(&paths, &delta.id).unwrap().check(&syntax_issue);
    assert_eq!(
        serde_json::to_value(restored).unwrap(),
        serde_json::to_value(baseline).unwrap()
    );
}

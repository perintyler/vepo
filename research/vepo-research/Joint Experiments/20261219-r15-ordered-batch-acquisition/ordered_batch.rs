use super::*;

#[test]
fn repeated_exact_targets_can_bind_differently_inside_one_ordered_batch() {
    let temp = tempfile::tempdir().unwrap();
    let holding = tempfile::tempdir().unwrap();
    let root = temp.path();
    let names = ["nested/a.go", "nested/b.go"];
    git(root, &["init", "-qb", "main"]);
    fs::create_dir(root.join("nested")).unwrap();
    fs::write(root.join(names[0]), "package p\nvar _ = 07\n").unwrap();
    fs::write(root.join(names[1]), "package p\nvar _ = 08\n").unwrap();
    git(root, &["add", "."]);
    git(root, &["update-index", "--chmod=+x", names[0]]);
    git(root, &["commit", "-qm", "base"]);
    assert!(!root.join(".git/objects/info/alternates").exists());
    assert!(fs::read_dir(root.join(".git/objects/pack"))
        .unwrap()
        .next()
        .is_none());
    let oid = git(root, &["rev-parse", "HEAD:nested"]);
    assert_eq!(git(root, &["cat-file", "-t", &oid]), "tree");
    let store = VepoStore::init(root).unwrap();
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let delta = store
        .create_root_delta(
            "ordered-cut",
            base,
            vec![],
            Provenance::new("ordered-cut", "base"),
            false,
        )
        .unwrap();
    let requests = |count: usize| Request {
        deltas: vec![delta.id.0.clone(); count],
        drafts: vec![],
        paths: names.iter().map(|name| (*name).to_string()).collect(),
    };
    let (mut baseline, baseline_parses) = Session::default().run(root, requests(1)).unwrap();
    assert_eq!(baseline_parses, 2);
    assert_eq!(baseline.results.len(), 1);
    let baseline = baseline.results.pop().unwrap();
    let Outcome::ParseError(checked) = &baseline else {
        panic!("expected exactly one file to have a syntax issue");
    };
    assert_eq!(checked.delta_id, delta.id.as_str());
    assert!(checked.draft.is_none());
    assert_eq!(checked.files.len(), 2);
    assert_eq!(checked.files[0].path, names[0]);
    assert_eq!(checked.files[1].path, names[1]);
    assert!(checked.files[0].executable);
    assert!(!checked.files[1].executable);
    assert!(checked.files[0].issue.is_none());
    assert!(checked.files[1].issue.is_some());

    let loose_tree = root.join(".git/objects").join(&oid[..2]).join(&oid[2..]);
    let held_tree = holding.path().join("directory");
    let repo = PinnedRepo::open(root).unwrap().share_objects();
    let paths = names.map(|name| (name.into(), LangKind::Go));
    let targets = (0..3).map(|occurrence| {
        if occurrence == 1 {
            fs::rename(&loose_tree, &held_tree).unwrap();
        } else if occurrence == 2 {
            assert!(!loose_tree.exists());
            fs::rename(&held_tree, &loose_tree).unwrap();
        }
        assert_eq!(loose_tree.is_file(), occurrence != 1);
        Target::Saved(delta.id.0.clone())
    });
    let inputs = {
        let _guard = store.acquire_pub_lock().unwrap();
        bind_targets(&store, &repo, &paths, targets)
    };
    assert_eq!(inputs.len(), 3);
    assert!(inputs[0].is_ok() && inputs[1].is_err() && inputs[2].is_ok());
    fs::rename(&loose_tree, &held_tree).unwrap();
    assert!(!loose_tree.exists());

    let parses = AtomicUsize::new(0);
    let rows = check_batch(inputs, None, |language, text| {
        parses.fetch_add(1, Relaxed);
        syntax_issue(language, text)
    })
    .unwrap();
    assert_eq!(parses.into_inner(), 2);
    assert_eq!(rows.len(), 3);
    let encode = |row: &Outcome| serde_json::to_vec(row).unwrap();
    assert_eq!(encode(&rows[0]), encode(&baseline));
    assert_eq!(encode(&rows[2]), encode(&baseline));
    let Outcome::Unavailable {
        delta_id,
        draft,
        error,
    } = &rows[1]
    else {
        panic!("expected middle occurrence to preserve its binding failure");
    };
    assert_eq!(delta_id.as_deref(), Some(delta.id.as_str()));
    assert!(draft.is_none());
    assert!(
        error.contains(&format!("missing Git object {oid}")),
        "{error}"
    );
    eprintln!("ordered-batch phase=scripted target_count=3 statuses=[parse-error,unavailable,parse-error] parses=2 physical_tree_present=false");

    let (held, held_parses) = Session::default().run(root, requests(3)).unwrap();
    assert_eq!(held_parses, 0);
    assert_eq!(held.results.len(), 3);
    for row in &held.results {
        assert_eq!(encode(row), encode(&rows[1]));
    }
    eprintln!("ordered-batch phase=fresh-held target_count=3 statuses=[unavailable,unavailable,unavailable] parses=0");

    fs::rename(&held_tree, &loose_tree).unwrap();
    assert!(loose_tree.is_file());
    let (restored, restored_parses) = Session::default().run(root, requests(3)).unwrap();
    assert_eq!(restored_parses, 2);
    assert_eq!(restored.results.len(), 3);
    for row in &restored.results {
        assert_eq!(encode(row), encode(&baseline));
    }
    eprintln!("ordered-batch phase=restored target_count=3 statuses=[parse-error,parse-error,parse-error] parses=2");
}

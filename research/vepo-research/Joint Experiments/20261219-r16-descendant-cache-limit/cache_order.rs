#[test]
fn descendant_tree_retention_depends_on_walk_order_at_the_count_limit() {
    const TREE_LIMIT: usize = 128;
    let temp = tempfile::tempdir().unwrap();
    let holding = tempfile::tempdir().unwrap();
    let root = temp.path();
    let mut files = Vec::new();
    git(root, &["init", "-qb", "main"]);
    for index in 0..=TREE_LIMIT {
        let directory = format!("d{index:03}");
        let path = format!("{directory}/code.go");
        let bytes = format!("package p\nvar _ = {index}\n").into_bytes();
        fs::create_dir(root.join(&directory)).unwrap();
        fs::write(root.join(&path), &bytes).unwrap();
        files.push((directory, path, bytes));
    }
    git(root, &["add", "."]);
    git(root, &["update-index", "--chmod=+x", &files[0].1]);
    git(root, &["commit", "-qm", "base"]);
    assert!(!root.join(".git/objects/info/alternates").exists());
    assert!(fs::read_dir(root.join(".git/objects/pack"))
        .unwrap()
        .next()
        .is_none());

    let listing = git(root, &["ls-tree", "HEAD"]);
    let tree_ids: std::collections::HashSet<_> = listing
        .lines()
        .map(|row| {
            let mut fields = row.split_whitespace();
            assert_eq!(fields.next(), Some("040000"));
            assert_eq!(fields.next(), Some("tree"));
            fields.next().unwrap()
        })
        .collect();
    assert_eq!(listing.lines().count(), files.len());
    assert_eq!(tree_ids.len(), files.len());
    let endpoints = [0, TREE_LIMIT];
    let mut held = Vec::new();
    let loose = |id: &str| root.join(".git/objects").join(&id[..2]).join(&id[2..]);
    for index in endpoints {
        let (directory, path, _) = &files[index];
        let id = git(root, &["rev-parse", &format!("HEAD:{directory}")]);
        let leaf_id = git(root, &["rev-parse", &format!("HEAD:{path}")]);
        let tree = loose(&id);
        let leaf = loose(&leaf_id);
        assert!(tree.is_file() && leaf.is_file());
        held.push((id, tree, holding.path().join(directory), leaf));
    }

    let store = VepoStore::init(root).unwrap();
    let delta = store
        .create_root_delta(
            "tree-limit",
            BaseRef {
                repo_root: root.display().to_string(),
                git_oid: git(root, &["rev-parse", "HEAD"]),
            },
            vec![],
            Provenance::new("tree-limit", "base"),
            false,
        )
        .unwrap();
    let repo = PinnedRepo::open(root).unwrap().share_objects();
    let before = repo.object_work();
    let mut forward = repo.view(&delta, store.cas()).unwrap();
    let mut reverse = repo.view(&delta, store.cas()).unwrap();
    acquired_since(&repo, before, (4, 4), "limit-open-two-views");
    let exact_leaf = |index: usize| Leaf::File(files[index].2.clone(), index == 0);
    let before = repo.object_work();
    for (index, (_, path, _)) in files.iter().enumerate() {
        assert_eq!(forward.leaf(path).unwrap(), exact_leaf(index));
    }
    acquired_since(&repo, before, (258, 258), "limit-walk-forward");
    let before = repo.object_work();
    for (index, (_, path, _)) in files.iter().enumerate().rev() {
        assert_eq!(reverse.leaf(path).unwrap(), exact_leaf(index));
    }
    acquired_since(&repo, before, (258, 258), "limit-walk-reverse");

    for (_, tree, hold, leaf) in &held {
        fs::rename(tree, hold).unwrap();
        assert!(!tree.exists() && hold.is_file() && leaf.is_file());
    }
    let mut fresh = repo.view(&delta, store.cas()).unwrap();
    for (view, retained, missing, label) in [
        (&mut forward, 0, TREE_LIMIT, "forward"),
        (&mut reverse, TREE_LIMIT, 0, "reverse"),
    ] {
        let before = repo.object_work();
        assert_eq!(view.leaf(&files[retained].1).unwrap(), exact_leaf(retained));
        acquired_since(&repo, before, (1, 1), &format!("limit-{label}-retained"));
        let before = repo.object_work();
        let error = view.leaf(&files[missing].1).unwrap_err().to_string();
        let expected_tree = &held[usize::from(missing != 0)].0;
        assert!(
            error.contains(&format!("missing Git object {expected_tree}")),
            "{error}"
        );
        acquired_since(&repo, before, (1, 0), &format!("limit-{label}-unretained"));
        let middle = TREE_LIMIT / 2;
        let before = repo.object_work();
        assert_eq!(view.leaf(&files[middle].1).unwrap(), exact_leaf(middle));
        acquired_since(&repo, before, (1, 1), &format!("limit-{label}-middle"));
    }
    let before = repo.object_work();
    for (index, (id, _, _, _)) in endpoints.into_iter().zip(&held) {
        let error = fresh.leaf(&files[index].1).unwrap_err().to_string();
        assert!(
            error.contains(&format!("missing Git object {id}")),
            "{error}"
        );
    }
    acquired_since(&repo, before, (2, 0), "limit-fresh-endpoints-held");
    let middle = TREE_LIMIT / 2;
    let before = repo.object_work();
    assert_eq!(fresh.leaf(&files[middle].1).unwrap(), exact_leaf(middle));
    acquired_since(&repo, before, (2, 2), "limit-fresh-middle");

    for (_, tree, hold, leaf) in &held {
        fs::rename(hold, tree).unwrap();
        assert!(tree.is_file() && !hold.exists() && leaf.is_file());
    }
    for (view, retained, restored, label) in [
        (&mut forward, 0, TREE_LIMIT, "forward"),
        (&mut reverse, TREE_LIMIT, 0, "reverse"),
    ] {
        let before = repo.object_work();
        for _ in 0..2 {
            assert_eq!(view.leaf(&files[restored].1).unwrap(), exact_leaf(restored));
        }
        acquired_since(
            &repo,
            before,
            (4, 4),
            &format!("limit-{label}-restored-uncached"),
        );
        let before = repo.object_work();
        assert_eq!(view.leaf(&files[retained].1).unwrap(), exact_leaf(retained));
        acquired_since(
            &repo,
            before,
            (1, 1),
            &format!("limit-{label}-still-retained"),
        );
    }
}

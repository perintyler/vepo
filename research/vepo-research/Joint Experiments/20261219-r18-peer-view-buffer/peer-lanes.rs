    let expected_root_len = git_size(&root_id);
    for (lane, same_repo, keep_peer) in [
        ("shared-live", true, true),
        ("shared-dropped", true, false),
        ("separate-live", false, true),
    ] {
        let repo = PinnedRepo::open(root).unwrap().share_objects();
        let separate = PinnedRepo::open(root).unwrap().share_objects();
        let mut view = repo.view(&delta, store.cas()).unwrap();
        assert_eq!(
            read_leaf(&repo, &mut view, "early/code.go", 2).unwrap(),
            early_leaf
        );
        assert_eq!(
            read_leaf(&repo, &mut view, "heavy/code.go", 2).unwrap(),
            heavy_leaf
        );
        assert_eq!(
            read_leaf(&repo, &mut view, "late/code.go", 2).unwrap(),
            late_leaf
        );
        report_cache(&view, lane, "before-peer", 1);

        let peer_repo = if same_repo { &repo } else { &separate };
        let before = peer_repo.object_work();
        let peer = peer_repo.view(&delta, store.cas()).unwrap();
        let after = peer_repo.object_work();
        assert_eq!(after.attempts - before.attempts, 2);
        assert_eq!(after.acquired - before.acquired, 2);
        assert_eq!(peer.tree.cached_descendants(), 0);
        let root_len = peer.tree.root.data.len();
        let root_capacity = peer.tree.root.data.capacity();
        assert_eq!(root_len, expected_root_len);
        assert_eq!(root_capacity > DESCENDANT_TREE_BYTES, same_repo);
        eprintln!(
            "peer-view lane={lane} root_len={root_len} root_capacity={root_capacity} peer_live={keep_peer}"
        );
        let mut peer = Some(peer);
        if !keep_peer {
            drop(peer.take());
        }

        fs::rename(&late_tree, &holding_tree).unwrap();
        assert!(!late_tree.exists() && holding_tree.is_file() && late_blob.is_file());
        let error = read_leaf(&repo, &mut view, "late/code.go", 1)
            .unwrap_err()
            .to_string();
        assert!(error.contains(&format!("missing Git object {late}")), "{error}");
        fs::rename(&holding_tree, &late_tree).unwrap();
        assert!(late_tree.is_file() && !holding_tree.exists() && late_blob.is_file());

        assert_eq!(
            read_leaf(&repo, &mut view, "late/code.go", 2).unwrap(),
            late_leaf
        );
        let admitted = same_repo && keep_peer;
        report_cache(
            &view,
            lane,
            "after-one-miss",
            1 + usize::from(admitted),
        );
        let second_read = if admitted { 1 } else { 2 };
        assert_eq!(
            read_leaf(&repo, &mut view, "late/code.go", second_read).unwrap(),
            late_leaf
        );
        assert_eq!(
            read_leaf(&repo, &mut view, "early/code.go", 1).unwrap(),
            early_leaf
        );
        if let Some(peer) = peer {
            assert_eq!(peer.tree.cached_descendants(), 0);
            assert_eq!(peer.tree.root.data.capacity(), root_capacity);
        }
        eprintln!("peer-view lane={lane} restored_objects=2,{second_read}");
    }

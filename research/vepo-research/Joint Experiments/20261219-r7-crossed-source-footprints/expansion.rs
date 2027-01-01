    let hold_equal = [(loose(&equal_git), "equal")];
    let hold_both = [(loose(&shared_git), "shared"), (cas, "overlay")];
    let missing_equal = ("missing Git object", equal_git.as_str());
    let missing_shared = ("missing Git object", shared_git.as_str());
    let missing_overlay = ("CAS error: blob not found", overlay_cas.as_str());
    let observe_outside_scope = |members: &[&str]| {
        let request = Request {
            deltas: vec![target.clone()],
            drafts: vec![],
            paths: members.iter().map(|p| (*p).into()).collect(),
        };
        let (report, _) = Session::default().run(root, request).unwrap();
        assert_eq!(report.results.len(), 1);
        let result = report.results.into_iter().next().unwrap();
        match &result {
            Outcome::Unavailable { delta_id, draft, .. } => {
                assert_eq!(delta_id.as_ref(), Some(&target));
                assert!(draft.is_none());
            }
            Outcome::Clean(checked) => {
                assert_eq!(checked.delta_id, target);
                assert!(checked.draft.is_none());
                assert_eq!(checked.files.len(), members.len());
                for (file, &member) in checked.files.iter().zip(members) {
                    let ordinal = paths.iter().position(|&p| p == member).unwrap();
                    assert_eq!(file.path, member);
                    assert_eq!(file.digest, HashId::from_bytes(expected_target[ordinal]).0);
                    assert_eq!(file.executable, ordinal == 2);
                }
            }
            Outcome::ParseError(checked) => panic!("unexpected syntax issue: {checked:?}"),
        }
        result
    };
    let require_missing = |outcome: Outcome, (provider, object): (&str, &str)| {
        let Outcome::Unavailable { error, .. } = outcome else {
            panic!("expected unavailable: {outcome:?}");
        };
        assert!(error.contains(provider) && error.contains(object), "{error}");
    };
    for (world, held, bundle_errors, singleton_errors, readable) in [
        (
            "equal-git-only",
            hold_equal.as_slice(),
            [missing_equal, missing_equal],
            [None, None, None, Some(missing_equal)],
            &["a.go", "b.go", "c.go"][..],
        ),
        (
            "shared-git-and-cas",
            hold_both.as_slice(),
            [missing_shared, missing_overlay],
            [Some(missing_shared), Some(missing_shared), Some(missing_overlay), None],
            &["equal.go"][..],
        ),
    ] {
        for (path, name) in held {
            fs::rename(path, holding.path().join(name)).unwrap();
            assert!(!path.exists());
        }
        for (members, missing) in [["a.go", "equal.go"], ["c.go", "equal.go"]]
            .iter()
            .zip(bundle_errors)
        {
            require_missing(observe_outside_scope(members), missing);
        }
        let third = observe_outside_scope(&["equal.go"]);
        let third_succeeded = matches!(third, Outcome::Clean(_));
        assert_eq!(third_succeeded, singleton_errors[3].is_none());
        let actual: Vec<_> = paths
            .iter()
            .zip(singleton_errors)
            .filter_map(|(&path, missing)| {
                let receipt = observe_outside_scope(&[path]);
                if let Some(missing) = missing {
                    require_missing(receipt, missing);
                    None
                } else {
                    assert!(matches!(receipt, Outcome::Clean(_)), "{receipt:?}");
                    Some(path)
                }
            })
            .collect();
        assert_eq!(actual, readable);
        eprintln!(
            "outside-footprints world={world} prefix=[unavailable,unavailable] third_success={third_succeeded} readable={actual:?}"
        );
        for (path, name) in held {
            fs::rename(holding.path().join(name), path).unwrap();
            assert!(path.exists());
        }
        assert!(matches!(observe_outside_scope(&paths), Outcome::Clean(_)));
    }

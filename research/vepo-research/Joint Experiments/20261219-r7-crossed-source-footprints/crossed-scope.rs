#[test]
fn native_git_and_owned_overlay_have_crossed_loss_footprints() {
    let repo = tempfile::tempdir().unwrap();
    let holding = tempfile::tempdir().unwrap();
    let root = repo.path();
    let shared = b"package p\nvar Shared = 10\n";
    let other = b"package p\nvar Other = 20\n";
    let overlay = b"package p\nvar Whole = 30\n";
    let paths = ["a.go", "b.go", "c.go", "equal.go"];
    git(root, &["init", "-qb", "main"]);
    for (path, bytes) in paths
        .into_iter()
        .zip([shared.as_slice(), shared, other, overlay])
    {
        fs::write(root.join(path), bytes).unwrap();
    }
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "base"]);
    let oid = git(root, &["rev-parse", "HEAD"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: oid,
    };
    let shared_git = git(root, &["rev-parse", "HEAD:a.go"]);
    assert_eq!(shared_git, git(root, &["rev-parse", "HEAD:b.go"]));
    let other_git = git(root, &["rev-parse", "HEAD:c.go"]);
    let equal_git = git(root, &["rev-parse", "HEAD:equal.go"]);
    assert_ne!(shared_git, other_git);
    assert_ne!(shared_git, equal_git);
    assert_ne!(other_git, equal_git);
    let store = VepoStore::init(root).unwrap();
    let overlay_cas = store.put_blob(overlay).unwrap();
    let ops = ["b.go", "c.go"]
        .into_iter()
        .map(|path| DeltaOp {
            path: path.into(),
            key: "file:*".into(),
            tier: OpTier::Blob,
            op: OpKind::PutBlob {
                blob: overlay_cas.clone(),
                executable: path == "c.go",
                base_hash: None,
            },
        })
        .collect();
    let create = |name: &str, ops| {
        store
            .create_root_delta(
                name,
                base.clone(),
                ops,
                Provenance::new("crossed", name),
                false,
            )
            .unwrap()
            .id
            .0
    };
    let target = create("overlay", ops);
    let control = create("no-overlay", vec![]);
    assert_ne!(target, control);
    let loose = |oid: &str| root.join(".git/objects").join(&oid[..2]).join(&oid[2..]);
    let cas = store
        .cas()
        .root()
        .join(&overlay_cas.as_str()[..2])
        .join(&overlay_cas.as_str()[2..]);
    let expected_target = [shared.as_slice(), overlay, overlay, overlay];
    let expected_control = [shared.as_slice(), shared, other, overlay];
    let mut warm = Session::default();
    let mut observe = |stage: &str,
                       loss: Option<(&str, &str)>,
                       target_lost: &[usize],
                       control_lost: &[usize]| {
        for (label, id, expected, lost) in [
            ("overlay", &target, &expected_target, target_lost),
            ("no-overlay", &control, &expected_control, control_lost),
        ] {
            let mut actual_loss = Vec::new();
            let mut singletons = std::array::from_fn(|_| None);
            for (ordinal, (path, bytes)) in paths.iter().zip(expected).enumerate() {
                let req = || Request {
                    deltas: vec![id.clone()],
                    drafts: vec![],
                    paths: vec![path.to_string()],
                };
                let ordinary = Session::default().run(root, req()).unwrap().0;
                let (carried, trace, work) = warm.run_go_receipts(root, req()).unwrap();
                assert_eq!(
                    serde_json::to_vec(&ordinary).unwrap(),
                    serde_json::to_vec(&carried).unwrap()
                );
                assert_eq!(carried.results.len(), 1);
                if lost.contains(&ordinal) {
                    let Outcome::Unavailable {
                        delta_id,
                        draft,
                        error,
                    } = &carried.results[0]
                    else {
                        panic!("{stage} {label} {path} expected unavailable: {carried:?}");
                    };
                    let (kind, missing) = loss.unwrap();
                    assert_eq!(delta_id.as_ref(), Some(id));
                    assert!(draft.is_none());
                    assert!(error.contains(missing), "{stage} {kind} {path}: {error}");
                    if kind == "CAS" {
                        assert!(error.contains("blob not found"), "{error}");
                    }
                    assert_eq!(work.carried, 0);
                    assert_eq!(trace.calls, 0);
                    actual_loss.push(*path);
                    eprintln!("provider-error stage={stage} target={id} ordinal={ordinal} path={path} kind={kind} error={error}");
                    continue;
                }
                let Outcome::Clean(checked) = &carried.results[0] else {
                    panic!("{stage} {label} {path} expected clean: {carried:?}");
                };
                assert_eq!(&checked.delta_id, id);
                assert!(checked.draft.is_none());
                assert_eq!(checked.files.len(), 1);
                let file = &checked.files[0];
                singletons[ordinal] = Some(serde_json::to_value(file).unwrap());
                assert_eq!(&file.path, path);
                assert_eq!(file.digest, HashId::from_bytes(bytes).0);
                assert_eq!(file.executable, label == "overlay" && ordinal == 2);
                assert_eq!(
                    work.carried,
                    usize::from(label == "overlay" && matches!(ordinal, 1 | 2))
                );
            }
            if label == "overlay" && matches!(stage, "baseline" | "shared-git" | "owned-cas") {
                compare_crossed_native_schedules(root, id, stage, &paths, &singletons);
            }
            eprintln!("provider-footprint stage={stage} target_kind={label} target={id} loss={actual_loss:?}");
        }
    };
    observe("baseline", None, &[], &[]);
    for (stage, file, kind, object, target_lost, control_lost) in [
        (
            "shared-git",
            loose(&shared_git),
            "Git",
            shared_git.as_str(),
            &[0, 1][..],
            &[0, 1][..],
        ),
        (
            "owned-cas",
            cas.clone(),
            "CAS",
            overlay_cas.as_str(),
            &[1, 2][..],
            &[][..],
        ),
        (
            "equal-git",
            loose(&equal_git),
            "Git",
            equal_git.as_str(),
            &[3][..],
            &[3][..],
        ),
    ] {
        let held = holding.path().join(stage);
        fs::rename(&file, &held).unwrap();
        assert!(!file.exists());
        observe(stage, Some((kind, object)), target_lost, control_lost);
        fs::rename(held, file).unwrap();
        observe("restored", None, &[], &[]);
    }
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
            Outcome::Unavailable {
                delta_id, draft, ..
            } => {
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
        assert!(
            error.contains(provider) && error.contains(object),
            "{error}"
        );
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
            [
                Some(missing_shared),
                Some(missing_shared),
                Some(missing_overlay),
                None,
            ],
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
}

fn compare_crossed_native_schedules(
    root: &Path,
    target: &str,
    stage: &str,
    paths: &[&str; 4],
    singletons: &[Option<serde_json::Value>; 4],
) {
    let expected: std::collections::BTreeMap<_, _> = singletons
        .iter()
        .enumerate()
        .filter_map(|(ordinal, file)| file.clone().map(|file| (ordinal, file)))
        .collect();
    for adaptive in [true, false] {
        let mut requested = Vec::new();
        let mut emitted = Vec::new();
        let mut observed = std::collections::BTreeMap::new();
        let mut session = Session::default();
        let mut query = |ordinals: &[usize]| {
            requested.push(ordinals.len());
            let request = Request {
                deltas: vec![target.into()],
                drafts: vec![],
                paths: ordinals.iter().map(|&i| paths[i].into()).collect(),
            };
            let (report, _) = session.run(root, request).unwrap();
            assert_eq!(report.results.len(), 1);
            match &report.results[0] {
                Outcome::Unavailable {
                    delta_id, draft, ..
                } => {
                    assert_eq!(delta_id.as_deref(), Some(target));
                    assert!(draft.is_none());
                    false
                }
                Outcome::Clean(checked) => {
                    assert_eq!(checked.delta_id, target);
                    assert!(checked.draft.is_none());
                    assert_eq!(checked.files.len(), ordinals.len());
                    for (&ordinal, file) in ordinals.iter().zip(&checked.files) {
                        assert_eq!(file.path, paths[ordinal]);
                        let value = serde_json::to_value(file).unwrap();
                        if let Some(previous) = observed.insert(ordinal, value.clone()) {
                            assert_eq!(previous, value);
                        }
                        emitted.push(ordinal);
                    }
                    true
                }
                Outcome::ParseError(checked) => panic!("unexpected syntax issue: {checked:?}"),
            }
        };
        let world = if adaptive {
            if !query(&[0, 3]) {
                assert!(query(&[2, 3]));
                "shared-git"
            } else if query(&[1, 2]) {
                "baseline"
            } else {
                "owned-cas"
            }
        } else {
            match [query(&[0, 3]), query(&[2, 3]), query(&[1])] {
                [true, true, true] => "baseline",
                [false, true, false] => "shared-git",
                [true, false, false] => "owned-cas",
                outcomes => panic!("unexpected outcome mask: {outcomes:?}"),
            }
        };
        assert_eq!(world, stage);
        assert_eq!(observed, expected);
        assert_eq!(requested, if adaptive { vec![2, 2] } else { vec![2, 2, 1] });
        let expected_emission: &[usize] = match (stage, adaptive) {
            ("baseline", true) => &[0, 3, 1, 2],
            ("baseline", false) => &[0, 3, 2, 3, 1],
            ("shared-git", _) => &[2, 3],
            ("owned-cas", _) => &[0, 3],
            _ => panic!("unexpected stage: {stage}"),
        };
        assert_eq!(emitted, expected_emission);
        eprintln!("provider-schedule stage={stage} adaptive={adaptive} requests={} paths={} emitted_ordinals={emitted:?}",
                  requested.len(), requested.iter().sum::<usize>());
    }
}

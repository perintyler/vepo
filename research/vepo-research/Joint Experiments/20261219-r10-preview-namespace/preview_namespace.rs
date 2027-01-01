use super::*;

#[test]
fn go_preview_inherits_fresh_namespace_and_leaf_failures() {
    let repo = tempfile::tempdir().unwrap();
    let hold = tempfile::tempdir().unwrap();
    let root = repo.path();
    let source = "package p\nvar _ = 02\n";
    git(root, &["init", "-qb", "main"]);
    fs::create_dir(root.join("nested")).unwrap();
    fs::write(
        root.join("nested/edit.go"),
        "package p\nvar Unrelated = 1\n",
    )
    .unwrap();
    fs::write(root.join("case.go"), source).unwrap();
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "base"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let subtree = git(root, &["rev-parse", "HEAD:nested"]);
    let root_blob = git(root, &["rev-parse", "HEAD:case.go"]);
    assert_eq!(git(root, &["cat-file", "-t", &subtree]), "tree");
    assert_eq!(git(root, &["cat-file", "-t", &root_blob]), "blob");
    let store = VepoStore::init(root).unwrap();
    let blob = store.put_blob(b"package p\nvar Unrelated = 2\n").unwrap();
    let original = store
        .create_root_delta(
            "preview-original",
            base.clone(),
            vec![DeltaOp {
                path: "nested/edit.go".into(),
                key: "file:*".into(),
                tier: OpTier::Blob,
                op: OpKind::PutBlob {
                    blob,
                    executable: false,
                    base_hash: None,
                },
            }],
            Provenance::new("preview-group", "original"),
            false,
        )
        .unwrap();
    let routed = VirtualView::rename_file(
        &store,
        &original,
        None,
        "nested/edit.go",
        "routed.go",
        "preview-group",
        "move unrelated overlay",
    )
    .unwrap();
    assert_eq!(routed.base.git_oid, base.git_oid);
    assert_ne!(routed.id, original.id);
    let views = [&original, &routed].map(|delta| VirtualView::for_delta(root, delta, store.cas()));
    assert_eq!(
        views[0].read_file("case.go").unwrap(),
        views[1].read_file("case.go").unwrap()
    );
    assert!(views[1].read_file("nested/edit.go").unwrap().is_none());
    let digit = source.find("02").unwrap() + 1;
    let proposals = vec![
        vec![(digit, digit + 1, "7".into())],
        vec![(digit, digit + 1, "8".into())],
        vec![(source.len(), source.len(), "\n".into())],
    ];
    let check = |id: &str, phase: &str, expected_error: Option<&str>| {
        let request = Request {
            deltas: vec![id.into()],
            drafts: vec![],
            paths: vec!["case.go".into()],
        };
        let (mut base, _) = Session::default().run(root, request).unwrap();
        assert_eq!(base.results.len(), 1);
        let (fast, work) = preview_go(root, id, "case.go", &proposals).unwrap();
        let (ordinary, ordinary_work) =
            go_trace::preview::preview(root, id, "case.go", &proposals, false).unwrap();
        let encode = |value: &Outcome| serde_json::to_vec(value).unwrap();
        assert_eq!(encode(&fast.base), encode(&base.results.pop().unwrap()));
        assert_eq!(
            serde_json::to_vec(&fast).unwrap(),
            serde_json::to_vec(&ordinary).unwrap()
        );
        assert_eq!(fast.proposals.len(), proposals.len());
        for (output, edits) in fast.proposals.iter().zip(&proposals) {
            assert_eq!(output.edits, edits);
        }
        if let Some(expected_error) = expected_error {
            let Outcome::Unavailable {
                delta_id,
                draft,
                error,
            } = fast.base
            else {
                panic!("missing outage {phase}");
            };
            assert_eq!(delta_id.as_deref(), Some(id));
            assert!(draft.is_none());
            assert!(error.contains(expected_error), "{error}");
            assert!(fast
                .proposals
                .iter()
                .all(|p| p.issue.as_ref().unwrap_err() == &error));
            for count in [&work, &ordinary_work] {
                assert_eq!(
                    (count.trace.calls, count.base_copy, count.checked_lists),
                    (0, 0, 0)
                );
                assert_eq!(
                    (count.materialized, count.fallback_calls, count.admitted),
                    (0, 0, 0)
                );
            }
            eprintln!("preview-source phase={phase} saved={id} proposals={} checked=0 parsed=0 error={error}",
                      fast.proposals.len());
        } else {
            let Outcome::Clean(checked) = fast.base else {
                panic!("expected clean base {phase}");
            };
            assert_eq!(checked.delta_id, id);
            assert!(checked.draft.is_none());
            assert_eq!(checked.files.len(), 1);
            assert_eq!(checked.files[0].path, "case.go");
            assert_eq!(
                checked.files[0].digest,
                HashId::from_bytes(source.as_bytes()).0
            );
            assert!(!checked.files[0].executable);
            let issues: Vec<_> = fast
                .proposals
                .iter()
                .map(|p| p.issue.as_ref().unwrap().is_some())
                .collect();
            assert_eq!(issues, [false, true, false]);
            assert_eq!(work.base_copy, source.len());
            assert_eq!(
                (work.trace.calls, work.checked_lists, work.invalid),
                (1, 3, 0)
            );
            assert_eq!(work.admitted + work.fallback_calls, 3);
            assert!(work.fallback_calls >= 1);
            assert_eq!(ordinary_work.fallback_calls, 3);
            eprintln!("preview-source phase={phase} saved={id} proposals={} checked={} base_parses={} fallback={} issues={issues:?}",
                      fast.proposals.len(), work.checked_lists, work.trace.calls, work.fallback_calls);
        }
    };
    let ids = [original.id.as_str(), routed.id.as_str()];
    for id in ids {
        check(id, "baseline", None);
    }
    let provider_path = |oid: &str| root.join(".git/objects").join(&oid[..2]).join(&oid[2..]);
    for (phase, object, error, routed_loss) in [
        (
            "unrelated-tree",
            &subtree,
            "cannot read Git tree at \"nested/\"".to_string(),
            false,
        ),
        (
            "case-blob",
            &root_blob,
            format!("missing Git object {root_blob}"),
            true,
        ),
    ] {
        let path = provider_path(object);
        let saved = hold.path().join(phase);
        assert!(path.is_file());
        fs::rename(&path, &saved).unwrap();
        assert!(!path.exists());
        check(ids[0], phase, Some(&error));
        check(ids[1], phase, routed_loss.then_some(error.as_str()));
        fs::rename(&saved, &path).unwrap();
        for id in ids {
            check(id, "restored", None);
        }
    }
}

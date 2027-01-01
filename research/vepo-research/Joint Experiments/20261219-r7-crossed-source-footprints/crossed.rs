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
                assert_eq!(&file.path, path);
                assert_eq!(file.digest, HashId::from_bytes(bytes).0);
                assert_eq!(file.executable, label == "overlay" && ordinal == 2);
                assert_eq!(
                    work.carried,
                    usize::from(label == "overlay" && matches!(ordinal, 1 | 2))
                );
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
            cas,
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
}

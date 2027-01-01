use super::*;
use vepo_core::store::drafts::{Change, Updates};

#[test]
fn go_draft_and_preview_expose_native_binding_stage_order() {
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
        vec![(source.len() + 1, source.len() + 1, "x".into())],
    ];
    let malformed = Document::flat(Buffer {
        data: source.as_bytes().to_vec(),
        executable: false,
    })
    .unwrap()
    .replace(&proposals[3])
    .err()
    .unwrap()
    .to_string();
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
                    (
                        count.trace.calls,
                        count.base_copy,
                        count.checked_lists,
                        count.invalid
                    ),
                    (0, 0, 0, 0)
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
            let issues: Vec<_> = fast.proposals[..3]
                .iter()
                .map(|p| p.issue.as_ref().unwrap().is_some())
                .collect();
            assert_eq!(issues, [false, true, false]);
            assert_eq!(fast.proposals[3].issue.as_ref().unwrap_err(), &malformed);
            assert_eq!(work.base_copy, source.len());
            assert_eq!(
                (work.trace.calls, work.checked_lists, work.invalid),
                (1, 4, 1)
            );
            assert_eq!(work.admitted + work.fallback_calls, 3);
            assert!(work.fallback_calls >= 1);
            assert_eq!(ordinary_work.fallback_calls, 3);
            assert_eq!(ordinary_work.invalid, 1);
            eprintln!("preview-source phase={phase} saved={id} proposals={} checked={} base_parses={} fallback={} issues={issues:?} malformed={malformed}",
                      fast.proposals.len(), work.checked_lists, work.trace.calls, work.fallback_calls);
        }
    };
    let ids = [original.id.as_str(), routed.id.as_str()];
    for id in ids {
        check(id, "baseline", None);
    }
    let draft_store = VepoStore::open_drafts(root).unwrap();
    let drafts = [&original, &routed].map(|delta| {
        let prefix = if delta.id == original.id {
            "original"
        } else {
            "routed"
        };
        let owned_name = format!("{prefix}-owned");
        let untouched_name = format!("{prefix}-untouched");
        let before = draft_store.start_draft(&owned_name, &delta.id).unwrap();
        let untouched = draft_store.start_draft(&untouched_name, &delta.id).unwrap();
        let owned = Document::flat(Buffer {
            data: Vec::new(),
            executable: true,
        })
        .unwrap()
        .edit(&[(0, 0, source.into())])
        .unwrap();
        let updates = Updates::from([("case.go".into(), owned)]);
        let after = draft_store
            .change_draft(&owned_name, &before.token, Change::Edit(&updates))
            .unwrap()
            .pop()
            .unwrap();
        assert_ne!(before.token, after.token);
        assert_eq!(after.base, delta.id);
        [
            Draft {
                name: after.name,
                token: after.token,
            },
            Draft {
                name: untouched.name,
                token: untouched.token,
            },
            Draft {
                name: before.name,
                token: before.token,
            },
        ]
    });
    let mut session = Session::default();
    let mut observe_board = |phase: &str, tree_held: bool, blob_held: bool| {
        for family in &drafts {
            let reader = draft_store.draft_reader(&family[0].name).unwrap();
            assert_eq!(reader.head.token, family[0].token);
            let buffer = reader
                .file("case.go")
                .unwrap()
                .unwrap()
                .materialize()
                .unwrap();
            assert_eq!(buffer.data, source.as_bytes());
            assert!(buffer.executable);
        }
        for reverse in [false, true] {
            let order = if reverse { [1, 0] } else { [0, 1] };
            let kinds = if reverse { [2, 1, 0] } else { [0, 1, 2] };
            let layout = order
                .map(|i| (i, None))
                .into_iter()
                .chain(
                    order
                        .into_iter()
                        .flat_map(|i| kinds.into_iter().map(move |kind| (i, Some(kind)))),
                )
                .collect::<Vec<_>>();
            let request = || Request {
                deltas: order.into_iter().map(|i| ids[i].into()).collect(),
                drafts: layout
                    .iter()
                    .filter_map(|&(i, kind)| kind.map(|j| drafts[i][j].clone()))
                    .collect(),
                paths: vec!["case.go".into()],
            };
            let (actual, warm_calls) = session.run(root, request()).unwrap();
            let (cold, cold_calls) = Session::default().run(root, request()).unwrap();
            assert_eq!(
                serde_json::to_vec(&actual).unwrap(),
                serde_json::to_vec(&cold).unwrap()
            );
            assert_eq!(cold_calls, 1);
            assert_eq!(warm_calls, usize::from(phase == "baseline" && !reverse));
            assert_eq!(actual.results.len(), layout.len());
            let mut labels = Vec::with_capacity(layout.len());
            for ((index, role), output) in layout.into_iter().zip(actual.results) {
                let id = ids[index];
                let draft = role.map(|j| &drafts[index][j]);
                let request = Request {
                    deltas: if draft.is_none() {
                        vec![id.into()]
                    } else {
                        vec![]
                    },
                    drafts: draft.cloned().into_iter().collect(),
                    paths: vec!["case.go".into()],
                };
                let (mut one, _) = Session::default().run(root, request).unwrap();
                assert_eq!(one.results.len(), 1);
                assert_eq!(
                    serde_json::to_vec(&output).unwrap(),
                    serde_json::to_vec(&one.results.pop().unwrap()).unwrap()
                );
                let defect = if role == Some(2) {
                    Some(("stale", "draft token is stale".into()))
                } else if tree_held && index == 0 {
                    Some(("tree", "cannot read Git tree at \"nested/\"".into()))
                } else if blob_held && role != Some(0) {
                    Some(("leaf", format!("missing Git object {root_blob}")))
                } else {
                    None
                };
                let mut label = match role {
                    None => "saved",
                    Some(0) => "owned",
                    Some(1) => "untouched",
                    _ => "old-token",
                };
                let (actual_id, actual_draft) = if let Some((defect, expected_text)) = defect {
                    let Outcome::Unavailable {
                        delta_id,
                        draft,
                        error,
                    } = &output
                    else {
                        panic!("expected {defect} error {phase} family={index} role={role:?}");
                    };
                    assert!(error.contains(&expected_text), "{error}");
                    assert_eq!(delta_id.as_deref(), draft.is_none().then_some(id));
                    labels.push(format!("{index}:{label}={defect}"));
                    (delta_id.as_deref(), draft.as_ref())
                } else {
                    let Outcome::Clean(checked) = &output else {
                        panic!("expected a clean named receipt: {output:?}");
                    };
                    assert_eq!(checked.delta_id, id);
                    assert_eq!(checked.files.len(), 1);
                    let file = &checked.files[0];
                    assert_eq!(file.path, "case.go");
                    assert_eq!(file.digest, HashId::from_bytes(source.as_bytes()).0);
                    assert_eq!(file.executable, role == Some(0));
                    label = if role == Some(0) { "owned+x" } else { label };
                    labels.push(format!("{index}:{label}=clean"));
                    (Some(checked.delta_id.as_str()), checked.draft.as_ref())
                };
                if draft.is_none() || matches!(&output, Outcome::Clean(_)) {
                    assert_eq!(actual_id, Some(id));
                } else {
                    assert!(actual_id.is_none());
                }
                assert_eq!(
                    serde_json::to_vec(&actual_draft).unwrap(),
                    serde_json::to_vec(&draft).unwrap()
                );
            }
            eprintln!("draft-stage phase={phase} reverse={reverse} cold_parses={cold_calls} warm_parses={warm_calls} rows={}", labels.join(","));
        }
    };
    observe_board("baseline", false, false);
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
        observe_board(phase, !routed_loss, routed_loss);
        fs::rename(&saved, &path).unwrap();
        for id in ids {
            check(id, "restored", None);
        }
        observe_board("restored", false, false);
    }
}

#[test]
fn draft_undo_and_reedit_keep_receipt_bytes_and_change_fresh_availability() {
    let repo = tempfile::tempdir().unwrap();
    let hold = tempfile::tempdir().unwrap();
    let root = repo.path();
    let source = b"package p\nvar Same = 1\n";
    git(root, &["init", "-qb", "main"]);
    fs::write(root.join("case.go"), source).unwrap();
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "base"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let oid = git(root, &["rev-parse", "HEAD:case.go"]);
    let missing = format!("missing Git object {oid}");
    let loose = root.join(".git/objects").join(&oid[..2]).join(&oid[2..]);
    let saved = hold.path().join("case-blob");
    let store = VepoStore::init(root).unwrap();
    let parent = store
        .create_root_delta(
            "draft-undo-base",
            base,
            vec![],
            Provenance::new("draft-undo", "base"),
            false,
        )
        .unwrap();
    let draft_store = VepoStore::open_drafts(root).unwrap();
    let first = draft_store.start_draft("same", &parent.id).unwrap();
    let pending = Document::flat(Buffer {
        data: Vec::new(),
        executable: false,
    })
    .unwrap()
    .edit(&[(0, 0, std::str::from_utf8(source).unwrap().into())])
    .unwrap();
    let updates = Updates::from([("case.go".into(), pending)]);
    let mut valid = Draft {
        name: first.name,
        token: first.token,
    };
    let mut older: Vec<Draft> = Vec::new();
    let mut session = Session::default();
    let mut file_receipt = None;
    let mut check = |generation: usize, phase: &str, owned: bool, now: &Draft, stale: &[Draft]| {
        let request = || Request {
            deltas: vec![],
            drafts: std::iter::once(now.clone())
                .chain(stale.iter().cloned())
                .collect(),
            paths: vec!["case.go".into()],
        };
        let (warm, parses) = session.run(root, request()).unwrap();
        let (cold, cold_parses) = Session::default().run(root, request()).unwrap();
        assert_eq!(
            serde_json::to_vec(&warm).unwrap(),
            serde_json::to_vec(&cold).unwrap()
        );
        let available = phase != "held-leaf" || owned;
        assert_eq!(parses, usize::from(generation == 0 && phase == "baseline"));
        assert_eq!(cold_parses, usize::from(available));
        assert_eq!(warm.results.len(), stale.len() + 1);
        let mut rows = warm.results.into_iter();
        let current = rows.next().unwrap();
        if available {
            let Outcome::Clean(checked) = current else {
                panic!("missing readable current draft")
            };
            assert_eq!(checked.delta_id, parent.id.as_str());
            let actual = checked.draft.unwrap();
            assert_eq!(actual.name, now.name);
            assert_eq!(actual.token, now.token);
            assert_eq!(checked.files.len(), 1);
            let file = &checked.files[0];
            assert_eq!(file.path, "case.go");
            assert_eq!(file.digest, HashId::from_bytes(source).0);
            assert!(!file.executable);
            let serialized = serde_json::to_value(file).unwrap();
            let reference = file_receipt.get_or_insert_with(|| serialized.clone());
            assert_eq!(&*reference, &serialized);
        } else {
            require_draft_lifecycle_error(current, now, &missing);
        }
        for (row, expected) in rows.zip(stale) {
            require_draft_lifecycle_error(row, expected, "draft token is stale");
        }
        eprintln!("draft-lifecycle generation={generation} phase={phase} owned={owned} available={available} stale={} warm_parses={parses} cold_parses={cold_parses}",
                  stale.len());
    };

    for (generation, owned) in [false, true, false, true].into_iter().enumerate() {
        if generation != 0 {
            let change = if owned {
                Change::Edit(&updates)
            } else {
                Change::Undo
            };
            let next = draft_store
                .change_draft(&valid.name, &valid.token, change)
                .unwrap()
                .pop()
                .unwrap();
            assert_eq!(next.base, parent.id);
            assert_eq!(next.revision, if owned { 1 } else { 0 });
            assert_ne!(valid.token, next.token);
            assert!(older.iter().all(|draft| draft.token != next.token));
            older.push(valid);
            valid = Draft {
                name: next.name,
                token: next.token,
            };
        }
        {
            let reader = draft_store.draft_reader(&valid.name).unwrap();
            assert_eq!(reader.head.token, valid.token);
            let doc = reader.file("case.go").unwrap();
            assert_eq!(doc.is_some(), owned);
            if let Some(doc) = doc {
                let file = doc.materialize().unwrap();
                assert_eq!(file.data.as_slice(), source);
                assert!(!file.executable);
            }
        }
        check(generation, "baseline", owned, &valid, &older);
        fs::rename(&loose, &saved).unwrap();
        assert!(!loose.exists());
        check(generation, "held-leaf", owned, &valid, &older);
        fs::rename(&saved, &loose).unwrap();
        assert!(loose.is_file());
        check(generation, "restored", owned, &valid, &older);
    }
}

fn require_draft_lifecycle_error(outcome: Outcome, expected: &Draft, why: &str) {
    let Outcome::Unavailable {
        delta_id,
        draft: Some(actual),
        error,
    } = outcome
    else {
        panic!("expected the named draft error: {outcome:?}");
    };
    assert!(delta_id.is_none());
    assert_eq!(actual.name, expected.name);
    assert_eq!(actual.token, expected.token);
    assert!(error.contains(why), "{error}");
}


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
    let parent = store.create_root_delta(
        "draft-undo-base", base, vec![], Provenance::new("draft-undo", "base"), false,
    ).unwrap();
    let draft_store = VepoStore::open_drafts(root).unwrap();
    let first = draft_store.start_draft("same", &parent.id).unwrap();
    let pending = Document::flat(Buffer { data: Vec::new(), executable: false })
        .unwrap().edit(&[(0, 0, std::str::from_utf8(source).unwrap().into())]).unwrap();
    let updates = Updates::from([("case.go".into(), pending)]);
    let mut valid = Draft { name: first.name, token: first.token };
    let mut older: Vec<Draft> = Vec::new();
    let mut session = Session::default();
    let mut file_receipt = None;
    let mut check = |generation: usize, phase: &str, owned: bool, now: &Draft, stale: &[Draft]| {
        let request = || Request {
            deltas: vec![],
            drafts: std::iter::once(now.clone()).chain(stale.iter().cloned()).collect(),
            paths: vec!["case.go".into()],
        };
        let (warm, parses) = session.run(root, request()).unwrap();
        let (cold, cold_parses) = Session::default().run(root, request()).unwrap();
        assert_eq!(serde_json::to_vec(&warm).unwrap(), serde_json::to_vec(&cold).unwrap());
        let available = phase != "held-leaf" || owned;
        assert_eq!(parses, usize::from(generation == 0 && phase == "baseline"));
        assert_eq!(cold_parses, usize::from(available));
        assert_eq!(warm.results.len(), stale.len() + 1);
        let mut rows = warm.results.into_iter();
        let current = rows.next().unwrap();
        if available {
            let Outcome::Clean(checked) = current else { panic!("missing readable current draft") };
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
            let change = if owned { Change::Edit(&updates) } else { Change::Undo };
            let next = draft_store.change_draft(&valid.name, &valid.token, change).unwrap().pop().unwrap();
            assert_eq!(next.base, parent.id);
            assert_eq!(next.revision, if owned { 1 } else { 0 });
            assert_ne!(valid.token, next.token);
            assert!(older.iter().all(|draft| draft.token != next.token));
            older.push(valid);
            valid = Draft { name: next.name, token: next.token };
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
    let Outcome::Unavailable { delta_id, draft: Some(actual), error } = outcome else {
        panic!("expected the named draft error: {outcome:?}");
    };
    assert!(delta_id.is_none());
    assert_eq!(actual.name, expected.name);
    assert_eq!(actual.token, expected.token);
    assert!(error.contains(why), "{error}");
}

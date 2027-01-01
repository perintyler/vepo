#[test]
fn trace_reuse_keeps_per_occurrence_mode_and_fresh_binding() {
    let temp = tempfile::tempdir().unwrap();
    let root = temp.path();
    let (store, _) = fixture(root);
    fs::write(root.join("guard.go"), "package p\nvar guard = 1\n").unwrap();
    git(root, &["add", "guard.go"]);
    git(root, &["commit", "-qm", "add independent syntax source"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let body = "package p\nvar _ = 02\nvar _ = 02\n";
    let ids = [
        put(&store, &base, "non-executable", body, false),
        put(&store, &base, "executable", body, true),
    ];
    let request = || Request {
        deltas: ids.to_vec(),
        drafts: Vec::new(),
        paths: vec!["case.go".into(), "guard.go".into()],
    };
    let (ordinary, _) = Session::default().run(root, request()).unwrap();
    let mut trace = Session::default();
    let (warm, _) = trace.run_go_trace(root, request()).unwrap();
    let expected = serde_json::to_value(ordinary).unwrap();
    assert_eq!(serde_json::to_value(&warm).unwrap(), expected);
    assert_eq!(warm.results.len(), ids.len());
    for ((row, id), mode) in warm.results.iter().zip(&ids).zip([false, true]) {
        let Outcome::Clean(checked) = row else {
            panic!("the readable fixture should bind and parse");
        };
        assert_eq!(&checked.delta_id, id);
        assert_eq!(checked.files[0].executable, mode);
    }

    let oid = git(root, &["rev-parse", "HEAD:guard.go"]);
    let loose = root.join(".git/objects").join(&oid[..2]).join(&oid[2..]);
    let held = root.join("held-guard-object");
    fs::rename(&loose, &held).unwrap();
    let (failed, work) = trace.run_go_trace(root, request()).unwrap();
    assert_eq!(work.calls, 0);
    for (row, id) in failed.results.iter().zip(&ids) {
        let Outcome::Unavailable {
            delta_id, error, ..
        } = row
        else {
            panic!("a warm result must not hide a fresh required read failure");
        };
        assert_eq!(delta_id.as_ref(), Some(id));
        assert!(error.contains(&oid), "{error}");
    }
    fs::rename(held, loose).unwrap();
    let (restored, _) = trace.run_go_trace(root, request()).unwrap();
    assert_eq!(serde_json::to_value(restored).unwrap(), expected);
}

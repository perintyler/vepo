#[test]
fn chunked_go_drafts_keep_exact_file_receipts() {
    use vepo_core::store::drafts::{Change, Updates};

    let temp = tempfile::tempdir().unwrap();
    let root = temp.path();
    let (store, base) = fixture(root);
    let drafts = VepoStore::open_drafts(root).unwrap();
    let prefix = "package p\n//";
    let padding = "g".repeat(32_767 - prefix.len());
    let tail = "z".repeat(32_768);
    let mut saved = Vec::new();
    let mut exact_drafts = Vec::new();
    let mut stale = None;

    for (name, ident, value, mode) in [
        ("clean-g", "G", "2", false),
        ("clean-h", "H", "7", true),
        ("broken-g", "G", ")", false),
        ("broken-h", "H", ")", true),
        ("octal-near-miss", "G", "08", false),
        ("octal-control", "G", "07", true),
    ] {
        let source = format!("{prefix}{padding}é{tail}\nvar {ident} = {value}\n");
        let id = put(&store, &base, name, &source, mode);
        let draft_name = format!("{name}-draft");
        let head = drafts
            .start_draft(&draft_name, &HashId(id.clone()))
            .unwrap();
        if stale.is_none() {
            stale = Some(Draft {
                name: draft_name.clone(),
                token: head.token.clone(),
            });
        }
        let pending = Document::flat(Buffer {
            data: source.as_bytes().to_vec(),
            executable: mode,
        })
        .unwrap()
        .edit(&[])
        .unwrap();
        let updates = Updates::from([("case.go".to_owned(), pending)]);
        let current = drafts
            .change_draft(&draft_name, &head.token, Change::Edit(&updates))
            .unwrap();
        {
            let reader = drafts.draft_reader(&draft_name).unwrap();
            let text = reader.file("case.go").unwrap().unwrap().freeze().unwrap();
            let boundary = source.find('é').unwrap();
            assert_eq!(text.chunk_at(0).len(), boundary);
            assert!(text.chunk_at(boundary).starts_with("é".as_bytes()));
            let mut offset = 0;
            loop {
                let chunk = text.chunk_at(offset);
                if chunk.is_empty() {
                    break;
                }
                assert_eq!(chunk, &source.as_bytes()[offset..offset + chunk.len()]);
                offset += chunk.len();
            }
            assert_eq!(offset, source.len());
            assert_eq!(text.executable, mode);
        }
        saved.push(id);
        exact_drafts.push(Draft {
            name: draft_name,
            token: current.token,
        });
    }

    let request = |deltas, drafts| Request {
        deltas,
        drafts,
        paths: vec!["case.go".into()],
    };
    let (flat, _) = Session::default()
        .run(root, request(saved, vec![]))
        .unwrap();
    let (exact, exact_calls) = Session::default()
        .run(root, request(vec![], exact_drafts.clone()))
        .unwrap();
    let mut quotient = Session::default();
    let (actual, work) = quotient
        .run_go_quotient(root, request(vec![], exact_drafts))
        .unwrap();
    assert_eq!(
        serde_json::to_value(&actual).unwrap(),
        serde_json::to_value(&exact).unwrap()
    );
    assert_eq!((exact_calls, work.calls, work.hits), (6, 4, 2));
    for (saved_row, draft_row) in flat.results.iter().zip(&exact.results) {
        let saved_row = serde_json::to_value(saved_row).unwrap();
        let draft_row = serde_json::to_value(draft_row).unwrap();
        assert!(draft_row["draft"].is_object());
        assert_eq!(draft_row["delta_id"], saved_row["delta_id"]);
        assert_eq!(draft_row["status"], saved_row["status"]);
        assert_eq!(draft_row["files"], saved_row["files"]);
    }
    let issue = |index: usize| match &actual.results[index] {
        Outcome::Clean(row) | Outcome::ParseError(row) => row.files[0].issue.clone(),
        other => panic!("unexpected draft outcome {other:?}"),
    };
    assert_eq!(issue(0), None);
    assert_eq!(issue(2), issue(3));
    assert!(issue(2).is_some());
    assert_ne!(issue(4), issue(5));
    let (denied, work) = quotient
        .run_go_quotient(root, request(vec![], vec![stale.unwrap()]))
        .unwrap();
    assert_eq!(work.calls, 0);
    assert!(
        matches!(denied.results.as_slice(), [Outcome::Unavailable { error, .. }]
        if error.contains("draft token is stale"))
    );
}

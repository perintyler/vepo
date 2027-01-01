use super::*;

fn menu(start: usize, end: usize, words: &[&str]) -> EditMenu {
    EditMenu {
        start,
        end,
        words: words.iter().map(|word| (*word).into()).collect(),
    }
}

fn concrete_word(source: &str, menus: &[EditMenu], indices: &[usize]) -> String {
    assert_eq!(menus.len(), indices.len());
    let mut out = String::new();
    let mut cursor = 0;
    for (edit, &index) in menus.iter().zip(indices) {
        out.push_str(&source[cursor..edit.start]);
        out.push_str(&edit.words[index]);
        cursor = edit.end;
    }
    out.push_str(&source[cursor..]);
    out
}

fn ordinary_issue(source: &str) -> Option<SyntaxIssue> {
    let input = Document::flat(Buffer {
        data: source.as_bytes().to_vec(),
        executable: false,
    })
    .unwrap()
    .freeze()
    .unwrap();
    syntax_issue(LangKind::Go, &input).unwrap()
}

#[test]
fn native_choice_coverage_needs_fresh_source_before_testing_menus() {
    let repo = tempfile::tempdir().unwrap();
    let holding = tempfile::tempdir().unwrap();
    let root = repo.path();
    let source = "package p\n// zz\nvar _ = 02\n";
    git(root, &["init", "-qb", "main"]);
    fs::create_dir(root.join("nested")).unwrap();
    fs::write(root.join("nested/edit.go"), "package p\nvar Old = 1\n").unwrap();
    fs::write(root.join("case.go"), source).unwrap();
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "base"]);
    let leaf = git(root, &["rev-parse", "HEAD:case.go"]);
    let nested = git(root, &["rev-parse", "HEAD:nested"]);
    assert_eq!(git(root, &["cat-file", "-t", &leaf]), "blob");
    assert_eq!(git(root, &["cat-file", "-t", &nested]), "tree");
    let store = VepoStore::init(root).unwrap();
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let overlay = store.put_blob(b"package p\nvar Old = 2\n").unwrap();
    let original = store
        .create_root_delta(
            "choice-original",
            base,
            vec![DeltaOp {
                path: "nested/edit.go".into(),
                key: "file:*".into(),
                tier: OpTier::Blob,
                op: OpKind::PutBlob {
                    blob: overlay,
                    executable: false,
                    base_hash: None,
                },
            }],
            Provenance::new("choice-scope", "original overlay"),
            false,
        )
        .unwrap();
    let moved = VirtualView::rename_file(
        &store,
        &original,
        None,
        "nested/edit.go",
        "moved.go",
        "choice-scope",
        "relocate overlay",
    )
    .unwrap();
    assert_ne!(original.id, moved.id);
    assert_eq!(original.base.git_oid, moved.base.git_oid);

    let comment = source.find("zz").unwrap();
    let digit = source.find("02").unwrap() + 1;
    let n = source.len();
    let cases = [
        (
            "duplicate-balanced",
            vec![
                menu(comment, comment + 1, &["", "z", "z"]),
                menu(comment + 2, comment + 2, &["", "z"]),
            ],
        ),
        ("octal", vec![menu(digit, digit + 1, &["2", "8", "8"])]),
        (
            "utf8-comment",
            vec![menu(comment, comment + 2, &["zz", "é"])],
        ),
        ("invalid-range", vec![menu(n + 1, n + 1, &["x"])]),
        ("empty-family", vec![menu(n, n, &[" ", "  "])]),
    ];
    assert!(ordinary_issue(source).is_none());
    let mut balanced = Vec::new();
    for left in 0..3 {
        for right in 0..2 {
            let word = concrete_word(source, &cases[0].1, &[left, right]);
            if word.len() == n {
                assert_eq!(word, source);
                assert!(ordinary_issue(&word).is_none());
                balanced.push([left, right]);
            }
        }
    }
    assert_eq!(balanced, [[0, 1], [1, 0], [2, 0]]);
    for i in 0..2 {
        assert_ne!(concrete_word(source, &cases[4].1, &[i]).len(), n);
    }
    let before = HashId::from_bytes(source.as_bytes()).0;
    let check = |index: usize, phase: &str, expected_error: Option<&str>| {
        let target = [&original, &moved][index].id.as_str();
        let (mut ordinary, _) = Session::default()
            .run(
                root,
                Request {
                    deltas: vec![target.into()],
                    drafts: vec![],
                    paths: vec!["case.go".into()],
                },
            )
            .unwrap();
        assert_eq!(ordinary.results.len(), 1);
        let ordinary = ordinary.results.pop().unwrap();
        for (label, menus) in &cases {
            let (report, work) = cover_go_choices(root, target, "case.go", menus).unwrap();
            assert_eq!(report.requested_delta, target);
            assert_eq!(report.path, "case.go");
            assert_eq!(
                serde_json::to_vec(report.menus).unwrap(),
                serde_json::to_vec(menus).unwrap()
            );
            assert_eq!(
                serde_json::to_vec(&report.base).unwrap(),
                serde_json::to_vec(&ordinary).unwrap()
            );
            if let Some(expected_error) = expected_error {
                let Outcome::Unavailable {
                    delta_id,
                    draft,
                    error,
                } = &report.base
                else {
                    panic!("{phase} {index} {label}: expected missing source");
                };
                assert_eq!(delta_id.as_deref(), Some(target));
                assert!(draft.is_none());
                assert!(error.contains(expected_error), "{error}");
                assert!(matches!(report.verdict, Coverage::Unavailable));
                assert_eq!(
                    [
                        work.trace.calls,
                        work.base_copy,
                        work.words,
                        work.validation_bytes,
                        work.segments,
                        work.queries,
                        work.probes,
                        work.replays,
                        work.replay_bytes
                    ],
                    [0; 9]
                );
                eprintln!("choice-scope phase={phase} target={index} case={label} verdict=unavailable words=0 parses=0 replays=0");
                continue;
            }
            let Outcome::Clean(checked) = &report.base else {
                panic!("healthy base should parse: {:?}", report.base);
            };
            assert_eq!(checked.delta_id, target);
            assert!(checked.draft.is_none());
            assert_eq!(checked.files.len(), 1);
            assert_eq!(checked.files[0].path, "case.go");
            assert_eq!(checked.files[0].digest, before);
            assert!(!checked.files[0].executable);
            assert_eq!((work.trace.calls, work.base_copy), (1, n));
            let observed = match (*label, report.verdict) {
                ("duplicate-balanced", Coverage::Covered) => {
                    assert_eq!(work.words, 5);
                    assert_eq!(work.replays, 0);
                    "covered"
                }
                (
                    "octal" | "utf8-comment",
                    Coverage::Miss {
                        indices,
                        offset,
                        issue,
                    },
                ) => {
                    assert_eq!(indices.len(), 1);
                    assert!((1..menus[0].words.len()).contains(&indices[0]));
                    assert_eq!((work.replays, work.replay_bytes), (1, n));
                    let candidate = concrete_word(source, menus, &indices);
                    assert_eq!(candidate.len(), n);
                    assert_ne!(candidate.as_bytes()[offset], source.as_bytes()[offset]);
                    let actual_issue = ordinary_issue(&candidate);
                    assert_eq!(
                        serde_json::to_vec(&issue.unwrap()).unwrap(),
                        serde_json::to_vec(&actual_issue).unwrap()
                    );
                    assert_eq!(actual_issue.is_some(), *label == "octal");
                    if *label == "octal" {
                        assert_eq!(offset, digit);
                        "miss-with-issue"
                    } else {
                        assert!((comment..(comment + 2)).contains(&offset));
                        "miss-clean"
                    }
                }
                ("invalid-range", Coverage::Invalid { error }) => {
                    assert!(error.contains("invalid byte range"), "{error}");
                    assert_eq!((work.words, work.replays), (0, 0));
                    "invalid"
                }
                ("empty-family", Coverage::Empty) => {
                    assert_eq!(work.words, 2);
                    assert_eq!((work.queries, work.replays), (0, 0));
                    "empty"
                }
                (_, actual) => panic!("{phase} {index} {label}: unexpected {actual:?}"),
            };
            eprintln!("choice-scope phase={phase} target={index} case={label} verdict={observed} words={} parses={} replays={}",
                      work.words, work.trace.calls, work.replays);
        }
    };

    for index in 0..2 {
        check(index, "baseline", None);
    }
    for (phase, object, error, both) in [
        (
            "tree-held",
            &nested,
            "cannot read Git tree at \"nested/\"".to_string(),
            false,
        ),
        (
            "leaf-held",
            &leaf,
            format!("missing Git object {leaf}"),
            true,
        ),
    ] {
        let path = root
            .join(".git/objects")
            .join(&object[..2])
            .join(&object[2..]);
        let held = holding.path().join(phase);
        fs::rename(&path, &held).unwrap();
        assert!(!path.exists());
        check(0, phase, Some(&error));
        check(1, phase, both.then_some(error.as_str()));
        fs::rename(held, path).unwrap();
        for index in 0..2 {
            check(index, "restored", None);
        }
    }
}

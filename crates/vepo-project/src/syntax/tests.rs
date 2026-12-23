use super::*;
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
use std::{fs, process::Command};
use vepo_core::store::drafts::{Buffer, Document};
use vepo_core::{BaseRef, DeltaOp, OpKind, OpTier, Provenance};
use vepo_direct::VirtualView;

fn git(root: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .args(args)
        .current_dir(root)
        .env_clear()
        .env("PATH", std::env::var_os("PATH").unwrap())
        .env("HOME", root)
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .env("GIT_AUTHOR_NAME", "Test")
        .env("GIT_AUTHOR_EMAIL", "v@example.invalid")
        .env("GIT_COMMITTER_NAME", "Test")
        .env("GIT_COMMITTER_EMAIL", "v@example.invalid")
        .output()
        .unwrap();
    assert!(out.status.success(), "{:?}", out.stderr);
    String::from_utf8(out.stdout).unwrap().trim().into()
}

fn fixture(root: &Path) -> (VepoStore, BaseRef) {
    git(root, &["init", "-qb", "main"]);
    fs::create_dir(root.join("src")).unwrap();
    fs::write(root.join("src/lib.rs"), "fn old() {}\n").unwrap();
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "base"]);
    let oid = git(root, &["rev-parse", "HEAD"]);
    (
        VepoStore::init(root).unwrap(),
        BaseRef {
            repo_root: root.display().to_string(),
            git_oid: oid,
        },
    )
}

#[test]
fn bound_files_survive_both_collectors_and_ref_replacement() {
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path();
    let (store, base) = fixture(root);
    let data = b"fn change() {}\n";
    let blob = store.put_blob(data).unwrap();
    let delta = store
        .create_root_delta(
            "d",
            base.clone(),
            vec![DeltaOp {
                path: "add.rs".into(),
                key: "file:*".into(),
                tier: OpTier::Blob,
                op: OpKind::PutBlob {
                    blob: blob.clone(),
                    executable: true,
                    base_hash: None,
                },
            }],
            Provenance::new("test", "d"),
            false,
        )
        .unwrap();
    let input = {
        let _guard = store.acquire_pub_lock().unwrap();
        let repo = PinnedRepo::open(root).unwrap();
        bind(
            &store,
            &repo,
            &[
                ("src/lib.rs".into(), LangKind::Rust),
                ("add.rs".into(), LangKind::Rust),
            ],
            &Target::Saved(delta.id.0.clone()),
        )
        .unwrap()
    };
    fs::write(root.join("src/lib.rs"), "invalid {").unwrap();
    store
        .create_root_delta("d", base, vec![], Provenance::new("test", "next"), true)
        .unwrap();
    store.gc_prune_unreferenced(false).unwrap();
    assert!(store.get_delta(&delta.id).is_err());
    assert!(store.cas().get(&blob).is_err());
    git(root, &["update-ref", "-d", "refs/heads/main"]);
    git(root, &["reflog", "expire", "--expire=now", "--all"]);
    git(root, &["prune", "--expire=now"]);
    assert!(gix::open(root)
        .unwrap()
        .find_commit(gix::ObjectId::from_hex(delta.base.git_oid.as_bytes()).unwrap())
        .is_err());
    let Outcome::Clean(out) = input.check(&syntax_issue) else {
        panic!("stale read")
    };
    assert_eq!(out.files[0].digest, HashId::from_bytes(b"fn old() {}\n").0);
    assert_eq!(out.files[1].digest, blob.0);
    assert!(out.files[1].executable);
}

#[test]
fn corrupted_git_blob_cannot_be_substituted_or_read_from_the_host() {
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path();
    let (store, base) = fixture(root);
    let delta = store
        .create_root_delta("d", base, vec![], Provenance::new("test", "d"), false)
        .unwrap();
    let mut session = Session::default();
    let mut check = || {
        session
            .run(
                root,
                Request {
                    deltas: vec![delta.id.0.clone()],
                    drafts: vec![],
                    paths: vec!["src/lib.rs".into()],
                },
            )
            .unwrap()
            .0
            .results
            .remove(0)
    };
    assert!(matches!(check(), Outcome::Clean(_)));
    let loose = |id: &str| root.join(".git/objects").join(&id[..2]).join(&id[2..]);
    let file = loose(&git(root, &["rev-parse", "HEAD:src/lib.rs"]));
    fs::write(root.join("other"), "fn new() {}\n").unwrap();
    let other = loose(&git(root, &["hash-object", "-w", "other"]));
    fs::remove_file(&file).unwrap();
    fs::copy(other, &file).unwrap();
    let Outcome::Unavailable { error, .. } = check() else {
        panic!("accepted bad object")
    };
    assert!(error.contains("integrity failure"), "{error}");
    fs::remove_file(file).unwrap();
    assert!(matches!(check(), Outcome::Unavailable { .. }));
}

fn frozen(src: &str, executable: bool) -> FrozenText {
    Document::flat(Buffer {
        data: src.as_bytes().to_vec(),
        executable,
    })
    .unwrap()
    .freeze()
    .unwrap()
}

fn file(path: &str, src: &str, executable: bool) -> Result<File, Lost> {
    Ok(File::new(
        path.into(),
        LangKind::from_path(path).unwrap(),
        frozen(src, executable),
    ))
}

#[test]
fn repeated_variants_parse_only_distinct_sources_per_request() {
    // Eight bound inputs, each with one unique and twelve shared sources.
    let batch = || {
        (0..8).map(|i| Input {
            delta_id: format!("{i:064x}"),
            draft: (i >= 4).then(|| Draft {
                name: format!("draft{i}"),
                token: format!("{:064x}", i + 8),
            }),
            files: (0..13)
                .map(|j| {
                    let src = match j {
                        0 => format!("fn variant_{i}() {{}}"),
                        1 => "fn broken() {".into(),
                        _ => format!("fn shared_{j}() {{}}"),
                    };
                    file(&format!("f{j}.rs"), &src, i % 2 == 0)
                })
                .collect(),
        })
    };
    let calls = AtomicUsize::new(0);
    let counted = |language, text: &FrozenText| {
        calls.fetch_add(1, Relaxed);
        syntax_issue(language, text)
    };
    let expected: Vec<_> = batch().map(|input| input.check(&counted)).collect();
    assert_eq!(calls.swap(0, Relaxed), 104);
    for _ in 0..2 {
        let results = check_batch(batch().map(Ok).collect(), None, counted).unwrap();
        assert_eq!(calls.swap(0, Relaxed), 20);
        assert_eq!(
            serde_json::to_vec(&results).unwrap(),
            serde_json::to_vec(&expected).unwrap()
        );
    }
}

#[test]
fn exact_match_compares_past_draft_block_boundaries() {
    use vepo_core::store::drafts::{Change, Updates};
    let tmp = tempfile::tempdir().unwrap();
    let (store, base) = fixture(tmp.path());
    let delta = store
        .create_root_delta("d", base, vec![], Provenance::new("test", "d"), false)
        .unwrap();
    let store = VepoStore::open_drafts(tmp.path()).unwrap();
    let head = store.start_draft("draft", &delta.id).unwrap();
    let prefix = format!("// {}\n", "λ".repeat(40_000));
    let src = format!("{prefix}fn old() {{}}\n");
    let pending = Document::flat(Buffer {
        data: b"fn old() {}\n".to_vec(),
        executable: false,
    })
    .unwrap()
    .edit(&[(0, 0, prefix)])
    .unwrap();
    let updates = Updates::from([("src/lib.rs".into(), pending)]);
    store
        .change_draft("draft", &head.token, Change::Edit(&updates))
        .unwrap();
    let reader = store.draft_reader("draft").unwrap();
    let split = reader
        .file("src/lib.rs")
        .unwrap()
        .unwrap()
        .freeze()
        .unwrap();
    assert!(split.chunk_at(0).len() < src.len());
    assert!(same_bytes(&frozen(&src, false), &split));
    assert!(!same_bytes(&split, &frozen(src.trim_end(), false)));
    assert!(!same_bytes(
        &split,
        &frozen(&src.replace("old", "new"), false)
    ));
}

#[test]
fn sharing_requires_matching_grammar_and_exact_bytes() {
    let src = "const n: number = 3;";
    let mut different = frozen("const n: = ;", false);
    different.digest = frozen(src, false).digest; // Simulate a digest collision.
    let input = Input {
        delta_id: "a".repeat(64),
        draft: None,
        files: vec![
            file("a.ts", src, false),
            file("b.ts", src, true),
            file("a.js", src, false),
            Ok(File::new("c.ts".into(), LangKind::TypeScript, different)),
        ],
    };
    let calls = AtomicUsize::new(0);
    let results = check_batch(vec![Ok(input)], None, |language, text| {
        calls.fetch_add(1, Relaxed);
        syntax_issue(language, text)
    })
    .unwrap();
    assert_eq!(calls.load(Relaxed), 3);
    let Outcome::ParseError(result) = &results[0] else {
        panic!("missing issues")
    };
    assert!(result.files[0].issue.is_none());
    assert!(result.files[1].issue.is_none());
    assert_eq!(result.files[1].path, "b.ts");
    assert!(result.files[1].executable);
    assert!(result.files[2].issue.is_some());
    assert!(result.files[3].issue.is_some());
}

#[test]
fn parser_failure_is_shared_by_bytes_and_local_to_its_paths() {
    let input = |path| {
        Ok(Input {
            delta_id: "a".repeat(64),
            draft: None,
            files: vec![
                file(path, "fn first() {}", false),
                file("later.rs", "fn later() {", false),
                Err(Lost {
                    path: "gone.rs".into(),
                    error: "missing file gone.rs".into(),
                }),
            ],
        })
    };
    let calls = AtomicUsize::new(0);
    let results = check_batch(vec![input("a.rs"), input("b.rs")], None, |lang, text| {
        calls.fetch_add(1, Relaxed);
        if text.chunk_at(0).starts_with(b"fn first") {
            Err("parser failed")
        } else {
            syntax_issue(lang, text)
        }
    })
    .unwrap();
    assert_eq!(calls.load(Relaxed), 2);
    for (result, path) in results.iter().zip(["a.rs", "b.rs"]) {
        assert_eq!(
            serde_json::to_value(result).unwrap(),
            serde_json::json!({
                "status": "unavailable",
                "delta_id": "a".repeat(64),
                "draft": null,
                "error": format!("{path}: parser failed; gone.rs: missing file gone.rs"),
                "files": [
                    {"path": path, "error": "parser failed"},
                    {"path": "later.rs", "language": "Rust", "executable": false,
                     "digest": blake3::hash(b"fn later() {").to_hex().as_str(),
                     "issue": {"line": 1, "byte_column": 1, "message": "unexpected syntax"}},
                    {"path": "gone.rs", "error": "missing file gone.rs"},
                ],
            })
        );
    }
}

// Issue #79: one withheld Git blob must cost one path, never its siblings.
#[test]
fn withheld_blob_costs_only_its_own_path_in_either_order() {
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path();
    let (store, base) = fixture(root);
    fs::write(root.join("src/bad.rs"), "fn bad() {\n").unwrap();
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "bad"]);
    let base = BaseRef {
        git_oid: git(root, &["rev-parse", "HEAD"]),
        ..base
    };
    let delta = store
        .create_root_delta("d", base, vec![], Provenance::new("test", "d"), false)
        .unwrap();
    let request = |paths: &[&str]| Request {
        deltas: vec![delta.id.0.clone(), "0".repeat(64)],
        drafts: vec![],
        paths: paths.iter().map(|p| p.to_string()).collect(),
    };
    let json = |report: Report| serde_json::to_value(report).unwrap();
    let forward = ["src/lib.rs", "src/bad.rs"];
    let reverse = ["src/bad.rs", "src/lib.rs"];
    let healthy = json(run(root, request(&forward)).unwrap());
    let row = &healthy["results"][0];
    assert_eq!(row["status"], "parse_error");
    assert!(row.get("error").is_none());
    assert!(row["files"][0]["issue"].is_null());
    let bad = row["files"][1].clone();
    assert_eq!(bad["issue"]["message"], "unexpected syntax", "{bad}");
    // An unknown Delta still concerns its entire input and names no file.
    let unknown = healthy["results"][1].as_object().unwrap();
    assert_eq!(unknown["status"], "unavailable");
    assert_eq!(unknown["delta_id"], "0".repeat(64));
    assert_eq!(unknown.len(), 4, "{unknown:?}");
    assert!(!unknown.contains_key("files"));

    let mut session = Session::default();
    let (warm, calls) = session.run(root, request(&forward)).unwrap();
    assert_eq!((json(warm), calls), (healthy.clone(), 2));
    let oid = git(root, &["rev-parse", "HEAD:src/lib.rs"]);
    let object = root.join(".git/objects").join(&oid[..2]).join(&oid[2..]);
    let held = root.join("held");
    fs::rename(&object, &held).unwrap();
    let mut lost = Vec::new();
    for paths in [forward, reverse] {
        let cold = json(run(root, request(&paths)).unwrap());
        // The surviving diagnostic is a cache hit. The loss never is.
        for _ in 0..2 {
            let (warm, calls) = session.run(root, request(&paths)).unwrap();
            assert_eq!((json(warm), calls), (cold.clone(), 0));
        }
        let row = cold["results"][0].as_object().unwrap();
        assert_eq!(row["status"], "unavailable");
        assert_eq!(row["delta_id"], delta.id.0);
        let error = row["error"].as_str().unwrap();
        assert!(error.starts_with("src/lib.rs: "), "{error}");
        assert!(!error.contains("src/bad.rs"), "{error}");
        let files = row["files"].as_array().unwrap();
        assert_eq!(files.len(), 2);
        let at = |path: &str| paths.iter().position(|p| *p == path).unwrap();
        assert_eq!(files[at("src/bad.rs")], bad);
        let gone = files[at("src/lib.rs")].as_object().unwrap();
        assert_eq!(gone["path"], "src/lib.rs");
        assert_eq!(
            error,
            format!("src/lib.rs: {}", gone["error"].as_str().unwrap())
        );
        assert_eq!(gone.len(), 2, "{gone:?}");
        assert_eq!(cold["results"][1], healthy["results"][1]);
        lost.push(gone.clone());
    }
    assert_eq!(lost[0], lost[1]);
    // A request for only the lost path names it too.
    let alone = json(run(root, request(&["src/lib.rs"])).unwrap());
    assert_eq!(alone["results"][0]["files"], serde_json::json!([lost[0]]));

    fs::rename(&held, &object).unwrap();
    assert_eq!(json(run(root, request(&forward)).unwrap()), healthy);
    let (warm, calls) = session.run(root, request(&forward)).unwrap();
    assert_eq!((json(warm), calls), (healthy, 0));
}

#[test]
fn syntax_windows_agree_with_whole_file_parsing_in_every_grammar() {
    use vepo_lift::ts_lift::has_valid_syntax;
    for (path, good, bad) in [
        ("a.ts", "const n: number = 1;", "const n: = ;"),
        ("a.tsx", "const item = <div/>;", "const item = <div;"),
        ("a.js", "const a = 1;", "const a = ;"),
        ("a.rs", "fn main() {}", "fn main() { let a = 1 }"),
        ("a.py", "x = 1\n", "x = )\n"),
        (
            "a.go",
            "package main\nfunc main() {}\n",
            "package main\nfunc (\n",
        ),
        ("a.rb", "x = 1\n", "x = )\n"),
        ("a.swift", "let n = 1\n", "let n = )\n"),
    ] {
        let lang = LangKind::from_path(path).unwrap();
        for (src, valid) in [(bad, false), (good, true)] {
            let doc = frozen(src, false);
            assert_eq!(
                has_valid_syntax(lang, src.as_bytes()),
                valid,
                "{path}: {src}"
            );
            assert_eq!(
                syntax_issue(lang, &doc).unwrap().is_none(),
                valid,
                "{path}: {src}"
            );
        }
    }
}

#[test]
fn session_reuses_only_complete_results_with_matching_bytes_and_language() {
    let mut session = Session::default();
    let calls = AtomicUsize::new(0);
    let mut check = |path: &str, text: FrozenText, fail: bool| {
        let input = Input {
            delta_id: "a".repeat(64),
            draft: None,
            files: vec![Ok(File::new(
                path.into(),
                LangKind::from_path(path).unwrap(),
                text,
            ))],
        };
        check_batch(vec![Ok(input)], Some(&mut session), |lang, text| {
            calls.fetch_add(1, Relaxed);
            if fail {
                Err("transient")
            } else {
                syntax_issue(lang, text)
            }
        })
        .unwrap()
        .remove(0)
    };
    let src = "const n: number = 3;";
    assert!(matches!(
        check("a.ts", frozen(src, false), true),
        Outcome::Unavailable { .. }
    ));
    assert!(matches!(
        check("a.ts", frozen(src, false), false),
        Outcome::Clean(_)
    ));
    let Outcome::Clean(result) = check("b.ts", frozen(src, true), true) else {
        panic!("expected a retained diagnostic");
    };
    assert_eq!(result.files[0].path, "b.ts");
    assert!(result.files[0].executable);
    assert_eq!(calls.load(Relaxed), 2);
    assert!(matches!(
        check("a.js", frozen(src, false), false),
        Outcome::ParseError(_)
    ));
    assert!(matches!(
        check("b.js", frozen(src, false), true),
        Outcome::ParseError(_)
    ));
    let mut changed = frozen("const n: = ;", false);
    changed.digest = frozen(src, false).digest;
    assert!(matches!(
        check("a.ts", changed, false),
        Outcome::ParseError(_)
    ));
    assert_eq!(calls.load(Relaxed), 4);
}

#[test]
fn session_evicts_oldest_and_does_not_grow_on_hits() {
    let mut session = Session::default();
    for _ in 0..2 {
        let input = Input {
            delta_id: "a".repeat(64),
            draft: None,
            files: (0..=MAX_ENTRIES)
                .map(|i| file("x.rs", &format!("{i:04}"), false))
                .collect(),
        };
        check_batch(vec![Ok(input)], Some(&mut session), |_, _| Ok(None)).unwrap();
        assert_eq!(session.entries.len(), MAX_ENTRIES);
        assert_eq!(session.bytes, 4 * MAX_ENTRIES);
    }
    assert_eq!(session.entries.front().unwrap().bytes.as_ref(), b"0002");
}

#[test]
fn each_input_requires_its_own_commit_even_with_identical_trees() {
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path();
    let (store, base) = fixture(root);
    let original = store
        .create_root_delta(
            "original",
            base.clone(),
            vec![],
            Provenance::new("test", "original"),
            false,
        )
        .unwrap();
    let text = b"fn overlaid() {}\n";
    let edited = VirtualView::edit_file(
        &store,
        root,
        &original,
        None,
        "src/lib.rs",
        Some(text),
        Some(true),
        "test",
        "edit",
    )
    .unwrap();
    git(
        root,
        &[
            "commit",
            "--allow-empty",
            "-qm",
            "same tree, different commit",
        ],
    );
    let other = store
        .create_root_delta(
            "other",
            BaseRef {
                git_oid: git(root, &["rev-parse", "HEAD"]),
                ..base.clone()
            },
            vec![],
            Provenance::new("test", "other"),
            false,
        )
        .unwrap();
    // The explicit repository still owns the store and namespace.
    fs::create_dir(root.join("elsewhere")).unwrap();
    git(root, &["config", "core.worktree", "../elsewhere"]);
    let mut session = Session::default();
    let request = || Request {
        deltas: vec![
            original.id.0.clone(),
            edited.id.0.clone(),
            other.id.0.clone(),
            edited.id.0.clone(),
        ],
        drafts: vec![],
        paths: vec!["src/lib.rs".into(), "src/lib.rs".into()],
    };

    let (report, calls) = session.run(root, request()).unwrap();
    assert_eq!(calls, 2);
    assert_eq!(report.results.len(), 4);
    for (row, overlaid) in report.results.iter().zip([false, true, false, true]) {
        let Outcome::Clean(row) = row else {
            panic!("expected clean result: {row:?}");
        };
        assert_eq!(row.files.len(), 2);
        let expected = if overlaid {
            text.as_slice()
        } else {
            b"fn old() {}\n"
        };
        for file in &row.files {
            assert_eq!(file.digest, HashId::from_bytes(expected).0);
            assert_eq!(file.executable, overlaid);
        }
    }

    let oid = base.git_oid;
    fs::remove_file(root.join(".git/objects").join(&oid[..2]).join(&oid[2..])).unwrap();
    let (report, calls) = session.run(root, request()).unwrap();
    assert_eq!(calls, 0);
    assert_eq!(report.results.len(), 4);
    for (row, available) in report.results.iter().zip([false, false, true, false]) {
        if available {
            assert!(matches!(row, Outcome::Clean(_)));
        } else {
            let Outcome::Unavailable { error, .. } = row else {
                panic!("expected missing pinned commit: {row:?}");
            };
            assert!(error.contains("missing Git object"), "{error}");
        }
    }
}

#[test]
fn sessions_allocate_workers_only_on_the_first_multi_input_miss() {
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path();
    let (store, base) = fixture(root);
    let delta = store
        .create_root_delta("d", base, vec![], Provenance::new("test", "d"), false)
        .unwrap();
    let request = |width| Request {
        deltas: vec![delta.id.0.clone(); width],
        drafts: vec![],
        paths: vec!["src/lib.rs".into()],
    };
    let mut session = Session::default();
    let (_, calls) = session.run(root, request(1)).unwrap();
    assert_eq!((calls, session.pools_created()), (1, 0));
    let (_, calls) = session.run(root, request(2)).unwrap();
    assert_eq!((calls, session.pools_created()), (0, 0));
    assert!(session.pool.is_none());
    let mut session = Session::default();
    for (width, created) in [(2, 1), (0, 0), (3, 0), (1, 0), (2, 0)] {
        let result = session.run(root, request(width));
        assert_eq!(session.pools_created(), created);
        if width == 0 {
            assert!(result.is_err());
            continue;
        }
        let (report, calls) = result.unwrap();
        assert_eq!(calls, 1);
        // Simulate complete eviction to exercise the workers again.
        session.entries.clear();
        session.bytes = 0;
        assert_eq!(report.results.len(), width);
        assert!(report
            .results
            .iter()
            .all(|r| matches!(r, Outcome::Clean(_))));
    }
}

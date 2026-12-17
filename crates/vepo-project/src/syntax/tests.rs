use super::*;
use std::{fs, process::Command};
use vepo_core::store::drafts::{Buffer, Document};
use vepo_core::{BaseRef, DeltaOp, OpKind, OpTier, Provenance};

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
        bind(
            root,
            &store,
            &gix::open(root).unwrap(),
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
    let Outcome::Clean(out) = input.check() else {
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
    let check = || {
        run(
            root,
            Request {
                deltas: vec![delta.id.0.clone()],
                drafts: vec![],
                paths: vec!["src/lib.rs".into()],
            },
        )
        .unwrap()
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
            let doc = Document::flat(Buffer {
                data: src.as_bytes().to_vec(),
                executable: false,
            })
            .unwrap()
            .freeze()
            .unwrap();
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

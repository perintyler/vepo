use super::*;
use rusqlite::{params, Connection};
use vepo_core::store::drafts::{Change, Updates};

#[test]
fn equal_receipts_keep_independent_git_and_packed_draft_failures() {
    let repo = tempfile::tempdir().unwrap();
    let hold = tempfile::tempdir().unwrap();
    let root = repo.path();
    let source = format!(
        "package p\n// {}\nvar Shared = 1\n",
        "sample ".repeat(12_000)
    );
    git(root, &["init", "-qb", "main"]);
    fs::write(root.join("case.go"), &source).unwrap();
    git(root, &["add", "."]);
    git(root, &["commit", "-qm", "base"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(root, &["rev-parse", "HEAD"]),
    };
    let blob = git(root, &["rev-parse", "HEAD:case.go"]);
    let loose = root.join(".git/objects").join(&blob[..2]).join(&blob[2..]);
    let held = hold.path().join("git-blob");
    let store = VepoStore::init(root).unwrap();
    let delta = store
        .create_root_delta(
            "packed-paired-base",
            base,
            vec![],
            Provenance::new("packed", "paired base"),
            false,
        )
        .unwrap();
    let draft_store = VepoStore::open_drafts(root).unwrap();
    let owned_start = draft_store.start_draft("owned", &delta.id).unwrap();
    let untouched = draft_store.start_draft("untouched", &delta.id).unwrap();
    let pending = Document::flat(Buffer {
        data: vec![],
        executable: false,
    })
    .unwrap()
    .edit(&[(0, 0, source.clone())])
    .unwrap();
    let edits = Updates::from([("case.go".into(), pending)]);
    let owned = draft_store
        .change_draft(&owned_start.name, &owned_start.token, Change::Edit(&edits))
        .unwrap()
        .pop()
        .unwrap();
    assert_eq!(owned.base, delta.id);
    {
        let reader = draft_store.draft_reader(&owned.name).unwrap();
        let raw = reader.file("case.go").unwrap().unwrap();
        assert_eq!(raw.size(), source.len());
        let full = raw.materialize().unwrap();
        assert!(raw.freeze().unwrap().chunk_at(0).len() < source.len());
        assert_eq!(full.data, source.as_bytes());
        assert!(!full.executable);
    }

    let connection = Connection::open(root.join(".vepo/vepo.db")).unwrap();
    let (revision, block_key, data): (i64, String, Vec<u8>) = connection
        .query_row(
            "SELECT revision, hash, data FROM draft_blocks WHERE name=?1 AND path=?2 ORDER BY hash LIMIT 1",
            params![&owned.name, "case.go"],
            |row| Ok((row.get(0)?, row.get(1)?, row.get(2)?)),
        ).unwrap();
    assert_eq!(revision, owned.revision);
    assert!(!data.is_empty());

    let requests = [untouched, owned].map(|head| Draft {
        name: head.name,
        token: head.token,
    });
    let expected_digest = HashId::from_bytes(source.as_bytes()).0;
    let missing_git = format!("missing Git object {blob}");
    let request = || Request {
        deltas: vec![delta.id.0.clone()],
        drafts: requests.to_vec(),
        paths: vec!["case.go".into()],
    };
    let mut warm = Session::default();
    let mut saved_receipt = None;
    let mut observe = |phase: &str, git_live: bool, draft_live: bool| {
        let (batch, warm_calls) = warm.run(root, request()).unwrap();
        let (cold, cold_calls) = Session::default().run(root, request()).unwrap();
        assert_eq!(
            serde_json::to_vec(&batch).unwrap(),
            serde_json::to_vec(&cold).unwrap()
        );
        assert_eq!(batch.results.len(), 3);
        assert_eq!(warm_calls, usize::from(phase == "baseline"));
        assert_eq!(cold_calls, usize::from(git_live || draft_live));
        for (index, (row, readable)) in batch
            .results
            .iter()
            .zip([git_live, git_live, draft_live])
            .enumerate()
        {
            let draft = index.checked_sub(1).map(|k| &requests[k]);
            let single_request = Request {
                deltas: if draft.is_none() {
                    vec![delta.id.0.clone()]
                } else {
                    vec![]
                },
                drafts: draft.cloned().into_iter().collect(),
                paths: vec!["case.go".into()],
            };
            let (mut single, _) = Session::default().run(root, single_request).unwrap();
            assert_eq!(single.results.len(), 1);
            assert_eq!(
                serde_json::to_value(row).unwrap(),
                serde_json::to_value(single.results.pop().unwrap()).unwrap()
            );
            if readable {
                let Outcome::Clean(result) = row else {
                    panic!("unexpected unavailable {phase}: {row:?}")
                };
                assert_eq!(result.delta_id, delta.id.as_str());
                assert_eq!(
                    serde_json::to_value(&result.draft).unwrap(),
                    serde_json::to_value(draft).unwrap()
                );
                assert_eq!(result.files.len(), 1);
                let file = &result.files[0];
                assert_eq!(file.path, "case.go");
                assert_eq!(file.digest, expected_digest);
                assert!(!file.executable);
                let actual = serde_json::to_value(file).unwrap();
                assert_eq!(
                    &*saved_receipt.get_or_insert_with(|| actual.clone()),
                    &actual
                );
            } else {
                let Outcome::Unavailable {
                    delta_id,
                    draft: ident,
                    error,
                } = row
                else {
                    panic!("unexpected success {phase}: {row:?}");
                };
                assert_eq!(
                    delta_id.as_deref(),
                    draft.is_none().then_some(delta.id.as_str())
                );
                assert_eq!(
                    serde_json::to_value(ident).unwrap(),
                    serde_json::to_value(draft).unwrap()
                );
                let expected = if index == 2 {
                    "Query returned no rows"
                } else {
                    &missing_git
                };
                assert!(error.contains(expected), "{error}");
                eprintln!("paired-source-error phase={phase} row={index} error={error}");
            }
        }
        eprintln!("paired-source phase={phase} saved={git_live} untouched={git_live} owned={draft_live} warm_parses={warm_calls} cold_parses={cold_calls}");
    };

    observe("baseline", true, true);
    fs::rename(&loose, &held).unwrap();
    observe("git-held", false, true);
    fs::rename(&held, &loose).unwrap();
    observe("git-restored", true, true);
    assert_eq!(
        connection
            .execute(
                "DELETE FROM draft_blocks WHERE name=?1 AND path=?2 AND revision=?3 AND hash=?4",
                params![&requests[1].name, "case.go", revision, &block_key],
            )
            .unwrap(),
        1
    );
    observe("draft-held", true, false);
    fs::rename(&loose, &held).unwrap();
    observe("both-held", false, false);
    fs::rename(&held, &loose).unwrap();
    observe("git-returned", true, false);
    assert_eq!(
        connection
            .execute(
                "INSERT INTO draft_blocks(name,path,revision,hash,data) VALUES(?1,?2,?3,?4,?5)",
                params![&requests[1].name, "case.go", revision, &block_key, &data],
            )
            .unwrap(),
        1
    );
    observe("restored", true, true);
}

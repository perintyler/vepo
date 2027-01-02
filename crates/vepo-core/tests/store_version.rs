use rusqlite::Connection;
use std::{fs, path::Path};
use tempfile::TempDir;
use vepo_core::{StoreError, VepoStore};

fn fixture(version: i64) -> TempDir {
    let repo = tempfile::tempdir().unwrap();
    let dir = repo.path().join(".vepo");
    fs::create_dir(&dir).unwrap();
    let conn = Connection::open(dir.join("vepo.db")).unwrap();
    conn.execute_batch("CREATE TABLE sentinel(value TEXT); INSERT INTO sentinel VALUES ('keep');")
        .unwrap();
    conn.pragma_update(None, "user_version", version).unwrap();
    repo
}

fn assert_store(repo: &Path, expected: i64) {
    let conn = Connection::open(repo.join(".vepo/vepo.db")).unwrap();
    let version: i64 = conn
        .query_row("PRAGMA user_version", [], |r| r.get(0))
        .unwrap();
    assert_eq!(version, expected);
    let value: String = conn
        .query_row("SELECT value FROM sentinel", [], |r| r.get(0))
        .unwrap();
    assert_eq!(value, "keep");
}

#[test]
fn unsupported_schema_is_refused_before_store_or_git_changes() {
    for version in [-1, 4] {
        let repo = fixture(version);
        let root = repo.path();
        let exclude = root.join(".git/info/exclude");
        fs::create_dir_all(exclude.parent().unwrap()).unwrap();
        fs::write(&exclude, "local-only\n").unwrap();
        let dir = root.join(".vepo");
        let db = dir.join("vepo.db");
        let original = fs::read(&db).unwrap();
        let rejected = |result: Result<VepoStore, StoreError>| {
            let Err(err) = result else {
                panic!("unsupported store opened")
            };
            assert!(matches!(err, StoreError::Refused(_)), "{err}");
            assert!(
                err.to_string().contains(&format!("version {version}")),
                "{err}"
            );
            assert_eq!(fs::read(&db).unwrap(), original);
            assert_store(root, version);
            assert!(!dir.join("objects").exists());
            assert_eq!(fs::read_to_string(&exclude).unwrap(), "local-only\n");
        };
        rejected(VepoStore::open_readonly(root));
        rejected(VepoStore::open_readonly(&dir));
        rejected(VepoStore::open(root));
        rejected(VepoStore::init(root));
    }
}

#[test]
fn supported_legacy_versions_migrate_only_on_writable_open() {
    for version in 0..=2 {
        for initialize in [false, true] {
            let repo = fixture(version);
            let root = repo.path();
            drop(VepoStore::open_readonly(root).unwrap());
            assert_store(root, version);
            let store = if initialize {
                VepoStore::init(root)
            } else {
                VepoStore::open(root)
            }
            .unwrap();
            assert!(store.list_refs().unwrap().is_empty());
            let id = store.put_blob(b"persisted").unwrap();
            drop(store);
            assert_store(root, 3);
            for store in [
                VepoStore::open(root),
                VepoStore::open_readonly(root),
                VepoStore::init(root),
            ] {
                assert_eq!(store.unwrap().get_blob(&id).unwrap(), b"persisted");
            }
        }
    }
}

#[test]
fn committed_version_in_oversized_wal_prevents_reader_checkpoint() {
    let repo = fixture(3);
    let root = repo.path();
    let db = root.join(".vepo/vepo.db");
    let conn = Connection::open(&db).unwrap();
    conn.execute_batch(
        "PRAGMA journal_mode=WAL;
         PRAGMA wal_autocheckpoint=0;
         CREATE TABLE padding(x BLOB);
         INSERT INTO padding VALUES(zeroblob(524288));
         PRAGMA user_version=4;",
    )
    .unwrap();
    let wal = db.with_file_name("vepo.db-wal");
    let before = fs::read(&wal).unwrap();
    assert!(before.len() > 524288);
    assert_eq!(&fs::read(&db).unwrap()[60..64], &3_i32.to_be_bytes());
    for result in [
        VepoStore::open_readonly(root),
        VepoStore::open(root),
        VepoStore::init(root),
    ] {
        assert!(matches!(result, Err(StoreError::Refused(_))));
        assert_eq!(fs::read(&wal).unwrap(), before);
    }
    assert_store(root, 4);
}

#[test]
fn failed_migration_rolls_back_earlier_tables_and_allows_retry() {
    let repo = fixture(2);
    let root = repo.path();
    let db = root.join(".vepo/vepo.db");
    // A malformed table blocks creation of the op_log index midway through migration.
    Connection::open(&db)
        .unwrap()
        .execute_batch("CREATE TABLE op_log(dummy TEXT)")
        .unwrap();
    assert!(VepoStore::open(root).is_err());
    assert_store(root, 2);
    let conn = Connection::open(&db).unwrap();
    let count: i64 = conn
        .query_row(
            "SELECT count(*) FROM sqlite_master WHERE name IN ('deltas','refs')",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(count, 0);
    conn.execute_batch("DROP TABLE op_log").unwrap();
    drop(conn);
    assert!(VepoStore::open(root)
        .unwrap()
        .list_refs()
        .unwrap()
        .is_empty());
    assert_store(root, 3);
}

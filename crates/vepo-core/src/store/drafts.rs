//! Private edits live in the same SQLite database as the pinned base Delta.
//! A generation stores only the files changed together in that transaction.
//! Revision numbers support undo; only random tokens authorize a mutation.
use super::*;
mod pieces;
pub use pieces::{Document, FrozenText, Pending, Updates};
use std::collections::BTreeMap;

#[derive(Clone, Debug, Serialize)]
pub struct DraftHead {
    pub name: String,
    pub token: String,
    pub base: DeltaId,
    pub revision: i64,
}

pub struct Buffer {
    pub data: Vec<u8>,
    pub executable: bool,
}

impl Buffer {
    fn digest(&self, path: &str) -> String {
        blake3::Hasher::new()
            .update(path.as_bytes())
            .update(&[0, self.executable as u8])
            .update(&self.data)
            .finalize()
            .to_hex()
            .to_string()
    }
}

pub type Buffers = BTreeMap<String, Buffer>;

pub enum Change<'a> {
    Edit(&'a Updates),
    Undo,
    Fork {
        child: &'a str,
        checkpoint: &'a DeltaId,
    },
    Publish {
        target: &'a str,
        checkpoint: &'a DeltaId,
    },
    Drop,
}

fn invalid(message: impl Into<String>) -> StoreError {
    std::io::Error::new(std::io::ErrorKind::InvalidInput, message.into()).into()
}

fn head(row: &rusqlite::Row<'_>) -> rusqlite::Result<DraftHead> {
    Ok(DraftHead {
        name: row.get(0)?,
        token: row.get(1)?,
        base: HashId(row.get(2)?),
        revision: row.get(3)?,
    })
}

fn find(db: &Connection, name: &str) -> Result<DraftHead, StoreError> {
    db.query_row(
        "SELECT name,token,base,revision FROM draft_heads WHERE name=?1",
        [name],
        head,
    )
    .optional()?
    .ok_or_else(|| StoreError::NotFound(format!("draft {name}")))
}

fn create(tx: &Transaction<'_>, name: &str, base: &DeltaId) -> Result<DraftHead, StoreError> {
    crate::validate_ref_name(name).map_err(invalid)?;
    if tx.execute("INSERT INTO draft_heads(name,token,base,revision) VALUES(?1,lower(hex(randomblob(32))),?2,0)
        ON CONFLICT(name) DO NOTHING", params![name, base.as_str()])? != 1 {
        return Err(invalid(format!("draft {name} already exists")));
    }
    find(tx, name)
}

pub struct DraftReader<'a> {
    tx: Transaction<'a>,
    pub head: DraftHead,
}

impl DraftReader<'_> {
    pub fn file<'a>(&'a self, path: &'a str) -> Result<Option<Document<'a>>, StoreError> {
        Document::load(&self.tx, &self.head, path)
    }
}

impl VepoStore {
    /// Use a dedicated connection so stronger sync settings don't change other clients.
    pub fn open_drafts(repo: &Path) -> Result<Self, StoreError> {
        let store = Self::open(repo)?;
        store.conn.execute_batch(
            "
            PRAGMA synchronous=FULL;
            CREATE TABLE IF NOT EXISTS draft_heads(
                name TEXT PRIMARY KEY, token TEXT UNIQUE NOT NULL,
                base TEXT NOT NULL REFERENCES deltas(id) ON DELETE RESTRICT,
                revision INTEGER NOT NULL CHECK(revision>=0)
            );
            CREATE TABLE IF NOT EXISTS draft_files(
                name TEXT NOT NULL REFERENCES draft_heads(name) ON DELETE CASCADE,
                path TEXT NOT NULL, revision INTEGER NOT NULL CHECK(revision>0),
                data BLOB NOT NULL, executable INTEGER NOT NULL CHECK(executable IN (0,1)), digest TEXT NOT NULL,
                PRIMARY KEY(name,path,revision)
            );
            CREATE TABLE IF NOT EXISTS draft_blocks(
                name TEXT NOT NULL, path TEXT NOT NULL, revision INTEGER NOT NULL,
                hash TEXT NOT NULL, data BLOB NOT NULL,
                PRIMARY KEY(name,path,hash),
                FOREIGN KEY(name,path,revision) REFERENCES draft_files(name,path,revision) ON DELETE CASCADE
            );
            CREATE INDEX IF NOT EXISTS draft_block_owner ON draft_blocks(name,path,revision);",
        )?;
        Ok(store)
    }

    pub fn list_drafts(&self) -> Result<Vec<DraftHead>, StoreError> {
        let mut stmt = self
            .conn
            .prepare("SELECT name,token,base,revision FROM draft_heads ORDER BY name")?;
        let rows = stmt.query_map([], head)?;
        Ok(rows.collect::<Result<Vec<_>, _>>()?)
    }

    pub fn start_draft(&self, name: &str, base: &DeltaId) -> Result<DraftHead, StoreError> {
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        let new = create(&tx, name, base)?;
        tx.commit()?;
        Ok(new)
    }

    /// Pin the head, manifests and lazy block reads to one SQLite snapshot.
    pub fn draft_reader(&self, name: &str) -> Result<DraftReader<'_>, StoreError> {
        let tx = self.conn.unchecked_transaction()?;
        let head = find(&tx, name)?;
        Ok(DraftReader { tx, head })
    }

    pub fn draft_snapshot(&self, name: &str) -> Result<(DraftHead, Buffers), StoreError> {
        let reader = self.draft_reader(name)?;
        let mut files = Buffers::new();
        {
            let mut all = reader
                .tx
                .prepare("SELECT DISTINCT path FROM draft_files WHERE name=?1")?;
            for path in all.query_map([name], |row| row.get::<_, String>(0))? {
                let path = path?;
                let file = reader
                    .file(&path)?
                    .ok_or_else(|| invalid("missing draft version"))?;
                let buf = file.materialize()?;
                files.insert(path, buf);
            }
        }
        Ok((reader.head, files))
    }

    /// An encoding may be prepared outside SQLite under the publication lock.
    /// Losing the token race leaves only an unreachable immutable Delta.
    pub fn change_draft(
        &self,
        name: &str,
        expected: &str,
        change: Change<'_>,
    ) -> Result<Vec<DraftHead>, StoreError> {
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        let current = find(&tx, name)?;
        if current.token != expected {
            return Err(invalid("STALE_READ: draft moved"));
        }
        let mut base = current.base.clone();
        let mut revision = current.revision;
        let mut result = Vec::new();
        match change {
            Change::Edit(files) => {
                if files.is_empty() {
                    return Err(invalid("no edits"));
                }
                revision += 1;
                for (path, file) in files {
                    if validate_rel_path(path)? != *path || crate::is_slot_marker_path(path) {
                        return Err(invalid("invalid draft path"));
                    }
                    file.insert(&tx, &current, path, revision)?;
                }
            }
            Change::Undo => {
                if revision == 0 {
                    return Err(invalid("no edits since the last checkpoint"));
                }
                tx.execute(
                    "DELETE FROM draft_files WHERE name=?1 AND revision=?2",
                    params![name, revision],
                )?;
                revision -= 1;
            }
            Change::Drop => {
                tx.execute("DELETE FROM draft_heads WHERE name=?1", [name])?;
                tx.commit()?;
                return Ok(result);
            }
            Change::Fork { child, checkpoint } => {
                result.push(create(&tx, child, checkpoint)?);
                base = checkpoint.clone();
                revision = 0;
            }
            Change::Publish { target, checkpoint } => {
                crate::validate_ref_name(target).map_err(invalid)?;
                let refs = self.list_refs()?;
                crate::check_ref_df_collision(target, refs.iter().map(|(name, _)| name.as_str()))
                    .map_err(invalid)?;
                Self::write_ref(&tx, target, checkpoint, RefCondition::Absent)?;
                base = checkpoint.clone();
                revision = 0;
            }
        }
        if revision == 0 {
            tx.execute("DELETE FROM draft_files WHERE name=?1", [name])?;
        }
        tx.execute("UPDATE draft_heads SET token=lower(hex(randomblob(32))),base=?2,revision=?3 WHERE name=?1",
            params![name,base.as_str(),revision])?;
        result.insert(0, find(&tx, name)?);
        tx.commit()?;
        Ok(result)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::{Arc, Barrier};

    fn fixture() -> (tempfile::TempDir, VepoStore, DraftHead) {
        let dir = tempfile::tempdir().unwrap();
        let init = VepoStore::init(dir.path()).unwrap();
        let base = init
            .create_root_delta(
                "original",
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: "fixture".into(),
                },
                vec![],
                Provenance::new("test", "base"),
                false,
            )
            .unwrap();
        let store = VepoStore::open_drafts(dir.path()).unwrap();
        let head = store.start_draft("task", &base.id).unwrap();
        (dir, store, head)
    }

    fn files(x: u8) -> Updates {
        ["a", "z"]
            .into_iter()
            .map(|name| {
                (
                    name.into(),
                    Pending::flat(Buffer {
                        data: vec![x],
                        executable: name == "z",
                    }),
                )
            })
            .collect()
    }

    #[test]
    fn draft_edits_transaction_faults_preserve_buffers_and_ref_history() {
        let (dir, store, head) = fixture();
        store
            .conn
            .execute_batch(
                "CREATE TRIGGER fail_file BEFORE INSERT ON draft_files WHEN NEW.path='z'
            BEGIN SELECT RAISE(ABORT,'fixture write failure'); END;",
            )
            .unwrap();
        assert!(store
            .change_draft("task", &head.token, Change::Edit(&files(1)))
            .is_err());
        let (prior, data) = store.draft_snapshot("task").unwrap();
        assert_eq!(prior.token, head.token);
        assert!(data.is_empty());
        store.conn.execute_batch("DROP TRIGGER fail_file").unwrap();
        let edited = store
            .change_draft("task", &prior.token, Change::Edit(&files(2)))
            .unwrap()
            .remove(0);
        store
            .conn
            .execute_batch(
                "CREATE TRIGGER fail_head BEFORE UPDATE ON draft_heads
            BEGIN SELECT RAISE(ABORT,'fixture head failure'); END;",
            )
            .unwrap();
        assert!(store
            .change_draft(
                "task",
                &edited.token,
                Change::Publish {
                    target: "new",
                    checkpoint: &head.base
                }
            )
            .is_err());
        drop(store);
        let reopened = VepoStore::open_drafts(dir.path()).unwrap();
        assert!(reopened.get_ref_id("new").unwrap().is_none());
        let log_count: i64 = reopened
            .conn
            .query_row(
                "SELECT COUNT(*) FROM op_log WHERE ref_name='new'",
                [],
                |r| r.get(0),
            )
            .unwrap();
        assert_eq!(log_count, 0);
        let (current, data) = reopened.draft_snapshot("task").unwrap();
        assert_eq!(current.token, edited.token);
        assert_eq!(data["a"].data, [2]);
        assert!(data["z"].executable);
        reopened
            .conn
            .execute_batch("UPDATE draft_files SET executable=0 WHERE path='z'")
            .unwrap();
        assert!(reopened.draft_snapshot("task").is_err());
    }

    #[test]
    fn draft_edits_one_writer_wins_and_recreation_invalidates_old_tokens() {
        let (dir, store, head) = fixture();
        let barrier = Arc::new(Barrier::new(2));
        let writers: Vec<_> = [1, 2]
            .into_iter()
            .map(|x| {
                let db = VepoStore::open_drafts(dir.path()).unwrap();
                let token = head.token.clone();
                let gate = barrier.clone();
                std::thread::spawn(move || {
                    gate.wait();
                    db.change_draft("task", &token, Change::Edit(&files(x)))
                        .map(|_| x)
                })
            })
            .collect();
        let wins: Vec<_> = writers
            .into_iter()
            .filter_map(|w| w.join().unwrap().ok())
            .collect();
        assert_eq!(wins.len(), 1);
        let (current, data) = store.draft_snapshot("task").unwrap();
        for file in data.values() {
            assert_eq!(file.data, wins);
        }
        store
            .change_draft("task", &current.token, Change::Drop)
            .unwrap();
        let recreated = store.start_draft("task", &head.base).unwrap();
        assert_ne!(recreated.token, head.token);
        assert!(store
            .change_draft("task", &head.token, Change::Drop)
            .is_err());
        assert!(store.draft_snapshot("task").unwrap().1.is_empty());
    }

    fn save(store: &VepoStore, head: &DraftHead, pending: Pending) -> DraftHead {
        let updates = Updates::from([("a".into(), pending)]);
        store
            .change_draft("task", &head.token, Change::Edit(&updates))
            .unwrap()
            .remove(0)
    }

    fn block_bytes(store: &VepoStore) -> usize {
        store
            .conn
            .query_row(
                "SELECT coalesce(sum(length(data)),0) FROM draft_blocks",
                [],
                |r| r.get(0),
            )
            .unwrap()
    }

    #[test]
    fn draft_edits_large_legacy_upgrade_block_ownership_and_undo() {
        let (dir, store, head) = fixture();
        let original = format!("{}🦀\r\n{}tail", " ".repeat(32767), "é\n".repeat(17000));
        let legacy = save(
            &store,
            &head,
            Pending::flat(Buffer {
                data: original.as_bytes().to_vec(),
                executable: true,
            }),
        );
        assert_eq!(block_bytes(&store), 0);
        let change = |db: &VepoStore, lo, hi, s: &str| {
            let reader = db.draft_reader("task").unwrap();
            let file = reader.file("a").unwrap().unwrap();
            file.edit(&[(lo, hi, s.into())]).unwrap()
        };
        let first = save(&store, &legacy, change(&store, 0, 1, "x"));
        let used = block_bytes(&store);
        assert_eq!(used, original.len());
        let second = save(&store, &first, change(&store, 32803, 32803, "+"));
        assert_eq!(block_bytes(&store), used + 1);
        drop(store);
        let store = VepoStore::open_drafts(dir.path()).unwrap();
        let mut expected = original.replacen(' ', "x", 1);
        expected.insert(32803, '+');
        let (_, files) = store.draft_snapshot("task").unwrap();
        assert!(files["a"].executable);
        assert_eq!(files["a"].data, expected.as_bytes());
        let stale = change(&store, 0, 1, "y");
        let current = store
            .change_draft("task", &second.token, Change::Undo)
            .unwrap()
            .remove(0);
        assert_eq!(block_bytes(&store), used);
        let updates = Updates::from([("a".into(), stale)]);
        assert!(store
            .change_draft("task", &current.token, Change::Edit(&updates))
            .is_err());
        store
            .change_draft("task", &current.token, Change::Undo)
            .unwrap();
        assert_eq!(block_bytes(&store), 0);
        assert_eq!(
            store.draft_snapshot("task").unwrap().1["a"].data,
            original.as_bytes()
        );
    }

    #[test]
    fn draft_edits_frozen_chunks_survive_undo_drop_and_recreation() {
        let (dir, store, head) = fixture();
        let text = format!("{}🦀{}", "a".repeat(32767), "é".repeat(18000));
        let doc = Document::flat(Buffer {
            data: text.as_bytes().to_vec(),
            executable: true,
        })
        .unwrap();
        let changed = save(
            &store,
            &head,
            doc.edit(&[(32767, 32767, "abc".into())]).unwrap(),
        );
        drop(store);
        let store = VepoStore::open_drafts(dir.path()).unwrap();
        let frozen = {
            let reader = store.draft_reader("task").unwrap();
            reader.file("a").unwrap().unwrap().freeze().unwrap()
        };
        let undone = store
            .change_draft("task", &changed.token, Change::Undo)
            .unwrap()
            .remove(0);
        store
            .change_draft("task", &undone.token, Change::Drop)
            .unwrap();
        store.start_draft("task", &head.base).unwrap();
        assert_eq!(block_bytes(&store), 0);
        drop(store);
        let mut expected = text;
        expected.insert_str(32767, "abc");
        assert!(frozen.executable);
        assert_eq!(frozen.digest, blake3::hash(expected.as_bytes()));
        for (offset, byte) in expected.as_bytes().iter().enumerate() {
            assert_eq!(frozen.chunk_at(offset).first(), Some(byte));
        }
        assert!(frozen.chunk_at(expected.len()).is_empty());
        assert!(frozen.chunk_at(usize::MAX).is_empty());
    }

    #[test]
    fn draft_edits_lazy_reads_and_integrity_at_checkpoint() {
        let (_dir, store, head) = fixture();
        let input = format!("first\n{}{}", "b".repeat(65530), "c".repeat(1024));
        let doc = Document::flat(Buffer {
            data: input.into_bytes(),
            executable: false,
        })
        .unwrap();
        let first = save(&store, &head, doc.edit(&[(0, 1, "F".into())]).unwrap());
        let id = HashId::from_bytes(&[b'c'; 1024]);
        assert_eq!(
            store
                .conn
                .execute(
                    "UPDATE draft_blocks SET data=x'78' WHERE hash=?1",
                    [id.as_str()]
                )
                .unwrap(),
            1
        );
        {
            let reader = store.draft_reader("task").unwrap();
            let doc = reader.file("a").unwrap().unwrap();
            let (lo, hi) = doc.line_span(1, 1).unwrap();
            assert_eq!(doc.range(lo, hi).unwrap(), b"First\n");
            assert!(doc.range(65536, 65537).is_err());
            assert!(doc.freeze().is_err());
        }
        assert!(store.draft_snapshot("task").is_err());
        assert_eq!(store.list_drafts().unwrap()[0].token, first.token);
        store
            .change_draft("task", &first.token, Change::Drop)
            .unwrap();
        assert_eq!(block_bytes(&store), 0);
    }

    #[test]
    fn draft_edits_missing_block_names_draft_path_and_hash() {
        let (_dir, store, head) = fixture();
        let input = format!("first\n{}{}", "b".repeat(65530), "c".repeat(1024));
        let doc = Document::flat(Buffer {
            data: input.into_bytes(),
            executable: false,
        })
        .unwrap();
        save(&store, &head, doc.edit(&[(0, 1, "F".into())]).unwrap());
        let id = HashId::from_bytes(&[b'c'; 1024]);
        assert_eq!(
            store
                .conn
                .execute("DELETE FROM draft_blocks WHERE hash=?1", [id.as_str()])
                .unwrap(),
            1
        );
        let reader = store.draft_reader("task").unwrap();
        let doc = reader.file("a").unwrap().unwrap();
        let (lo, hi) = doc.line_span(1, 1).unwrap();
        assert_eq!(doc.range(lo, hi).unwrap(), b"First\n");
        let expected = format!(
            "I/O error: missing draft block {} at a in draft task",
            id.as_str()
        );
        assert_eq!(doc.range(65536, 65537).unwrap_err().to_string(), expected);
        assert_eq!(doc.freeze().err().unwrap().to_string(), expected);
    }

    #[test]
    fn draft_edits_fragmented_unicode_matches_flat_oracle() {
        let (_dir, store, head) = fixture();
        let mut oracle = "abé\r\n".repeat(12000);
        let doc = Document::flat(Buffer {
            data: oracle.as_bytes().to_vec(),
            executable: true,
        })
        .unwrap();
        let mut current = save(
            &store,
            &head,
            doc.edit(&[(oracle.len(), oracle.len(), "end".into())])
                .unwrap(),
        );
        oracle.push_str("end");
        for i in 1..=160 {
            let at = i * 36 + 3 * ((i - 1) / 2);
            let pending = {
                let reader = store.draft_reader("task").unwrap();
                let file = reader.file("a").unwrap().unwrap();
                assert!(file.edit(&[(at + 3, at + 3, "".into())]).is_err());
                assert!(file
                    .edit(&[(at, at + 3, "".into()), (at + 3, at + 4, "".into())])
                    .is_err());
                let replacement = if i % 2 == 0 { "🌲\n" } else { "Ω" };
                oracle.replace_range(at + 2..at + 4, replacement);
                file.edit(&[(at + 2, at + 4, replacement.into())]).unwrap()
            };
            current = save(&store, &current, pending);
            if i % 20 == 0 {
                let reader = store.draft_reader("task").unwrap();
                let doc = reader.file("a").unwrap().unwrap();
                assert_eq!(doc.lines(), oracle.lines().count());
                assert_eq!(doc.materialize().unwrap().data, oracle.as_bytes());
                let (a, b) = doc.line_span(doc.lines(), doc.lines()).unwrap();
                assert_eq!(doc.range(a, b).unwrap(), b"end");
            }
        }
        let small = store
            .draft_reader("task")
            .unwrap()
            .file("a")
            .unwrap()
            .unwrap()
            .edit(&[(0, oracle.len(), "".into())])
            .unwrap();
        save(&store, &current, small);
        assert!(store.draft_snapshot("task").unwrap().1["a"].data.is_empty());
    }
}

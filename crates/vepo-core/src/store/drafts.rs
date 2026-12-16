//! Private edits live in the same SQLite database as the pinned base Delta.
//! A generation stores only the files changed together in that transaction.
//! Revision numbers support undo; only random tokens authorize a mutation.
use super::*;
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
    Edit(&'a Buffers),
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
            );",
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

    /// Read the pointer and selected file versions under one consistent snapshot.
    pub fn draft_snapshot(
        &self,
        name: &str,
        paths: Option<&[String]>,
    ) -> Result<(DraftHead, Buffers), StoreError> {
        let tx = self.conn.unchecked_transaction()?;
        let state = find(&tx, name)?;
        let mut files = Buffers::new();
        {
            let keys;
            let selected = if let Some(paths) = paths {
                paths
            } else {
                let mut all = tx.prepare("SELECT DISTINCT path FROM draft_files WHERE name=?1")?;
                keys = all
                    .query_map([name], |row| row.get::<_, String>(0))?
                    .collect::<Result<Vec<_>, _>>()?;
                &keys
            };
            let mut stmt = tx.prepare(
                "SELECT data,executable,digest FROM draft_files
                WHERE name=?1 AND path=?2 ORDER BY revision DESC LIMIT 1",
            )?;
            for path in selected {
                if files.contains_key(path) {
                    continue;
                }
                let mut rows = stmt.query(params![name, path])?;
                if let Some(row) = rows.next()? {
                    let file = Buffer {
                        data: row.get(0)?,
                        executable: row.get(1)?,
                    };
                    if file.digest(path) != row.get::<_, String>(2)? {
                        return Err(invalid(format!("draft integrity failure at {path}")));
                    }
                    files.insert(path.clone(), file);
                }
            }
        }
        tx.commit()?;
        Ok((state, files))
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
        let mut base = current.base;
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
                    tx.execute("INSERT INTO draft_files(name,path,revision,data,executable,digest) VALUES(?1,?2,?3,?4,?5,?6)",
                        params![name,path,revision,file.data,file.executable,file.digest(path)])?;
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

    fn files(x: u8) -> Buffers {
        ["a", "z"]
            .into_iter()
            .map(|name| {
                (
                    name.into(),
                    Buffer {
                        data: vec![x],
                        executable: name == "z",
                    },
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
        let (prior, data) = store.draft_snapshot("task", None).unwrap();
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
        let (current, data) = reopened.draft_snapshot("task", None).unwrap();
        assert_eq!(current.token, edited.token);
        assert_eq!(data["a"].data, [2]);
        assert!(data["z"].executable);
        reopened
            .conn
            .execute_batch("UPDATE draft_files SET executable=0 WHERE path='z'")
            .unwrap();
        assert!(reopened.draft_snapshot("task", None).is_err());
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
        let (current, data) = store.draft_snapshot("task", None).unwrap();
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
        assert!(store.draft_snapshot("task", None).unwrap().1.is_empty());
    }
}

use crate::algebra::compose_deltas_with_lca;
use crate::cas::{CasError, CasStore};
use crate::types::{
    validate_rel_path, BaseRef, BlobId, Delta, DeltaId, DeltaOp, HashId, PathError, Provenance,
};
use rusqlite::{params, Connection, OptionalExtension};
use serde::{Deserialize, Serialize};
use std::fs;
use std::path::{Path, PathBuf};
use thiserror::Error;

#[derive(Debug, Error)]
pub enum StoreError {
    #[error("SQLite error: {0}")]
    Sql(#[from] rusqlite::Error),
    #[error("CAS error: {0}")]
    Cas(#[from] CasError),
    #[error("JSON error: {0}")]
    Json(#[from] serde_json::Error),
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
    #[error("invalid path: {0}")]
    InvalidPath(#[from] PathError),
    #[error("delta or ref not found: {0}")]
    NotFound(String),
    #[error("vepo not initialized at {0} (run `vepo init`)")]
    NotInitialized(String),
    #[error("ref `{name}` changed concurrently (expected {expected}, found {actual})")]
    ConcurrentUpdate {
        name: String,
        expected: String,
        actual: String,
    },
    #[error("cannot compose deltas with different base commits ({left} vs {right})")]
    BaseMismatch { left: String, right: String },
}

const OPS_CHECKPOINT_INTERVAL: u8 = 32;

#[derive(Debug, Clone, Serialize, Deserialize)]
struct IncrementalOpsPatch {
    base: String,
    depth: u8,
    set: std::collections::BTreeMap<String, Vec<DeltaOp>>,
    del: Vec<String>,
}

/// A recorded ref transition in the append-only SQLite operation log (`vepo op log` / `vepo undo`).

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OpLogEntry {
    pub id: i64,
    pub timestamp: String,
    pub action: String,
    pub ref_name: String,
    pub old_delta_id: Option<String>,
    pub new_delta_id: Option<String>,
}

/// Persistent SQLite WAL + BLAKE3 CAS Delta Store living under `<repo>/.vepo/`.
pub struct VepoStore {
    root: PathBuf,
    conn: Connection,
    cas: CasStore,
}

impl VepoStore {
    /// Initialize a new `.vepo` store inside `repo_root`.
    pub fn init(repo_root: impl AsRef<Path>) -> Result<Self, StoreError> {
        let vepo_dir = repo_root.as_ref().join(".vepo");
        fs::create_dir_all(&vepo_dir)?;
        // Keep `.vepo/` invisible to `git status` without modifying the repo's `.gitignore`
        let git_exclude = repo_root.as_ref().join(".git").join("info").join("exclude");
        if git_exclude.parent().map(|p| p.is_dir()).unwrap_or(false) {
            let existing = fs::read_to_string(&git_exclude).unwrap_or_default();
            if !existing
                .lines()
                .any(|l| l.trim() == ".vepo/" || l.trim() == ".vepo")
            {
                use std::io::Write;
                if let Ok(mut f) = fs::OpenOptions::new()
                    .create(true)
                    .append(true)
                    .open(&git_exclude)
                {
                    let _ = writeln!(f, "\n.vepo/");
                }
            }
        }
        let cas = CasStore::open(vepo_dir.join("objects"))?;
        let db_path = vepo_dir.join("vepo.db");
        let conn = Connection::open(&db_path)?;
        conn.busy_timeout(std::time::Duration::from_secs(5))?;
        let uv: i64 = conn
            .query_row("PRAGMA user_version", [], |r| r.get(0))
            .unwrap_or(0);
        if uv < 2 {
            conn.pragma_update(None, "journal_mode", "WAL")?;
            Self::migrate(&conn)?;
            let _ = conn.pragma_update(None, "user_version", 2);
        }
        conn.pragma_update(None, "synchronous", "NORMAL")?;
        conn.pragma_update(None, "wal_autocheckpoint", 100)?;
        conn.pragma_update(None, "foreign_keys", "ON")?;
        Ok(Self {
            root: vepo_dir,
            conn,
            cas,
        })
    }

    /// Open an existing `.vepo` store inside `repo_root`.
    pub fn open(repo_root: impl AsRef<Path>) -> Result<Self, StoreError> {
        let vepo_dir = repo_root.as_ref().join(".vepo");
        let db_path = vepo_dir.join("vepo.db");
        if !db_path.exists() {
            return Err(StoreError::NotInitialized(
                repo_root.as_ref().display().to_string(),
            ));
        }
        let cas = CasStore::open(vepo_dir.join("objects"))?;
        let conn = Connection::open(&db_path)?;
        conn.busy_timeout(std::time::Duration::from_secs(5))?;
        let uv: i64 = conn
            .query_row("PRAGMA user_version", [], |r| r.get(0))
            .unwrap_or(0);
        if uv < 2 {
            conn.pragma_update(None, "journal_mode", "WAL")?;
            Self::migrate(&conn)?;
            let _ = conn.pragma_update(None, "user_version", 2);
        }
        conn.pragma_update(None, "synchronous", "NORMAL")?;
        conn.pragma_update(None, "wal_autocheckpoint", 100)?;
        conn.pragma_update(None, "foreign_keys", "ON")?;
        Ok(Self {
            root: vepo_dir,
            conn,
            cas,
        })
    }

    fn migrate(conn: &Connection) -> Result<(), rusqlite::Error> {
        conn.execute_batch(
            r#"
            CREATE TABLE IF NOT EXISTS deltas (
                id          TEXT PRIMARY KEY,
                base_json   TEXT NOT NULL,
                ops_json    TEXT NOT NULL,
                conflicts_json TEXT NOT NULL,
                prov_json   TEXT NOT NULL,
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS delta_parents (
                delta_id    TEXT NOT NULL,
                parent_id   TEXT NOT NULL,
                ord         INTEGER NOT NULL,
                PRIMARY KEY (delta_id, parent_id),
                FOREIGN KEY (delta_id) REFERENCES deltas(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS refs (
                name        TEXT PRIMARY KEY,
                delta_id    TEXT NOT NULL,
                updated_at  TEXT NOT NULL,
                FOREIGN KEY (delta_id) REFERENCES deltas(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS artifact_cache (
                cache_key   TEXT PRIMARY KEY,
                base_oid    TEXT NOT NULL,
                delta_id    TEXT NOT NULL,
                dir_path    TEXT NOT NULL,
                updated_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS op_log (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp    TEXT NOT NULL,
                action       TEXT NOT NULL,
                ref_name     TEXT NOT NULL,
                old_delta_id TEXT,
                new_delta_id TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_op_log_ref ON op_log(ref_name, id DESC);
            "#,
        )
    }

    pub fn vepo_dir(&self) -> &Path {
        &self.root
    }

    pub fn cas(&self) -> &CasStore {
        &self.cas
    }

    pub fn put_blob(&self, data: &[u8]) -> Result<BlobId, StoreError> {
        Ok(self.cas.put(data)?)
    }

    pub fn get_blob(&self, id: &BlobId) -> Result<Vec<u8>, StoreError> {
        Ok(self.cas.get(id)?)
    }

    /// Persist a Delta node into the DAG atomically inside a transaction (validating all paths).
    pub fn put_delta(&self, delta: &Delta) -> Result<DeltaId, StoreError> {
        for op in &delta.ops {
            validate_rel_path(&op.path)?;
            if let crate::types::OpKind::RenameFile { from } = &op.op {
                validate_rel_path(from)?;
            }
        }
        let base_json = serde_json::to_string(&delta.base)?;
        let full_ops_json = serde_json::to_string(&delta.ops)?;
        let ops_json = self
            .try_encode_incremental_ops(delta, &full_ops_json)
            .unwrap_or(full_ops_json);
        let conflicts_json = serde_json::to_string(&delta.conflicts)?;
        let prov_json = serde_json::to_string(&delta.provenance)?;
        let created_at = delta.provenance.created_at.to_rfc3339();

        self.conn.execute_batch("BEGIN IMMEDIATE")?;
        let res = (|| -> Result<(), StoreError> {
            self.conn.execute(
                "INSERT OR IGNORE INTO deltas (id, base_json, ops_json, conflicts_json, prov_json, created_at)
                 VALUES (?1, ?2, ?3, ?4, ?5, ?6)",
                params![
                    delta.id.as_str(),
                    base_json,
                    ops_json,
                    conflicts_json,
                    prov_json,
                    created_at
                ],
            )?;

            for (ord, parent) in delta.parents.iter().enumerate() {
                self.conn.execute(
                    "INSERT OR IGNORE INTO delta_parents (delta_id, parent_id, ord) VALUES (?1, ?2, ?3)",
                    params![delta.id.as_str(), parent.as_str(), ord as i64],
                )?;
            }
            Ok(())
        })();

        match res {
            Ok(()) => {
                self.conn.execute_batch("COMMIT")?;
                Ok(delta.id.clone())
            }
            Err(e) => {
                let _ = self.conn.execute_batch("ROLLBACK");
                Err(e)
            }
        }
    }

    /// Persist a Delta and atomically compare-and-swap `ref_name` in ONE SQLite transaction.
    pub fn put_delta_and_cas_ref(
        &self,
        delta: &Delta,
        ref_name: &str,
        expected_old: &DeltaId,
    ) -> Result<DeltaId, StoreError> {
        for op in &delta.ops {
            validate_rel_path(&op.path)?;
            if let crate::types::OpKind::RenameFile { from } = &op.op {
                validate_rel_path(from)?;
            }
        }
        let base_json = serde_json::to_string(&delta.base)?;
        let full_ops_json = serde_json::to_string(&delta.ops)?;
        let ops_json = self
            .try_encode_incremental_ops(delta, &full_ops_json)
            .unwrap_or(full_ops_json);
        let conflicts_json = serde_json::to_string(&delta.conflicts)?;
        let prov_json = serde_json::to_string(&delta.provenance)?;
        let created_at = delta.provenance.created_at.to_rfc3339();
        let now = chrono::Utc::now().to_rfc3339();

        self.conn.execute_batch("BEGIN IMMEDIATE")?;
        let res: Result<(), StoreError> = (|| {
            self.conn.execute(
                "INSERT OR IGNORE INTO deltas (id, base_json, ops_json, conflicts_json, prov_json, created_at)
                 VALUES (?1, ?2, ?3, ?4, ?5, ?6)",
                params![
                    delta.id.as_str(),
                    base_json,
                    ops_json,
                    conflicts_json,
                    prov_json,
                    created_at
                ],
            )?;
            for (ord, parent) in delta.parents.iter().enumerate() {
                self.conn.execute(
                    "INSERT OR IGNORE INTO delta_parents (delta_id, parent_id, ord) VALUES (?1, ?2, ?3)",
                    params![delta.id.as_str(), parent.as_str(), ord as i64],
                )?;
            }
            let updated = self.conn.execute(
                "UPDATE refs SET delta_id = ?1, updated_at = ?2 WHERE name = ?3 AND delta_id = ?4",
                params![delta.id.as_str(), now, ref_name, expected_old.as_str()],
            )?;
            if updated == 0 {
                let actual = self
                    .conn
                    .query_row(
                        "SELECT delta_id FROM refs WHERE name = ?1",
                        params![ref_name],
                        |r| r.get::<_, String>(0),
                    )
                    .unwrap_or_else(|_| "<missing>".into());
                return Err(StoreError::ConcurrentUpdate {
                    name: ref_name.to_string(),
                    expected: expected_old.0.clone(),
                    actual,
                });
            }
            let _ = self.conn.execute(
                "INSERT INTO op_log (op_type, ref_name, old_delta_id, new_delta_id, detail, created_at)
                 VALUES (?1, ?2, ?3, ?4, ?5, ?6)",
                params![
                    "cas_ref",
                    ref_name,
                    Some(expected_old.as_str()),
                    Some(delta.id.as_str()),
                    "cas_ref",
                    now
                ],
            );
            Ok(())
        })();
        match res {
            Ok(()) => {
                self.conn.execute_batch("COMMIT")?;
                Ok(delta.id.clone())
            }
            Err(e) => {
                let _ = self.conn.execute_batch("ROLLBACK");
                Err(e)
            }
        }
    }

    /// Compare-and-swap ref update: only advances `name` if it currently points to `expected_old`.
    pub fn cas_ref(
        &self,
        name: &str,
        expected_old: &DeltaId,
        new_id: &DeltaId,
    ) -> Result<(), StoreError> {
        let now = chrono::Utc::now().to_rfc3339();
        self.conn.execute_batch("BEGIN IMMEDIATE")?;
        let res: Result<(), StoreError> = (|| {
            let updated = self.conn.execute(
                "UPDATE refs SET delta_id = ?1, updated_at = ?2 WHERE name = ?3 AND delta_id = ?4",
                params![new_id.as_str(), now, name, expected_old.as_str()],
            )?;
            if updated == 0 {
                let actual = self
                    .conn
                    .query_row(
                        "SELECT delta_id FROM refs WHERE name = ?1",
                        params![name],
                        |r| r.get::<_, String>(0),
                    )
                    .optional()?
                    .unwrap_or_else(|| "<missing>".to_string());
                return Err(StoreError::ConcurrentUpdate {
                    name: name.to_string(),
                    expected: expected_old.short().to_string(),
                    actual: actual[..actual.len().min(12)].to_string(),
                });
            }
            self.conn.execute(
                "INSERT INTO op_log (timestamp, action, ref_name, old_delta_id, new_delta_id)
                 VALUES (?1, 'update', ?2, ?3, ?4)",
                params![now, name, expected_old.as_str(), new_id.as_str()],
            )?;
            Ok(())
        })();
        match res {
            Ok(()) => {
                self.conn.execute_batch("COMMIT")?;
                Ok(())
            }
            Err(e) => {
                let _ = self.conn.execute_batch("ROLLBACK");
                Err(e)
            }
        }
    }

    /// Create and optionally bind a named ref to a new Delta.
    pub fn create_delta(
        &self,
        name: Option<&str>,
        parents: Vec<DeltaId>,
        base: BaseRef,
        ops: Vec<DeltaOp>,
        provenance: Provenance,
    ) -> Result<Delta, StoreError> {
        let delta = Delta::new(parents, base, ops, Vec::new(), provenance);
        self.put_delta(&delta)?;
        if let Some(ref_name) = name {
            self.set_ref(ref_name, &delta.id)?;
        }
        Ok(delta)
    }

    /// O(1) fork: create a new named ref pointing to the exact same Delta (or a new child node).
    pub fn fork(&self, from_ref_or_id: &str, new_name: &str) -> Result<Delta, StoreError> {
        let existing = self.resolve(from_ref_or_id)?;
        self.set_ref(new_name, &existing.id)?;
        Ok(existing)
    }

    /// Bind or update a named ref (e.g. "agent-a", "compose-ab") to a DeltaId.
    pub fn set_ref(&self, name: &str, delta_id: &DeltaId) -> Result<(), StoreError> {
        let now = chrono::Utc::now().to_rfc3339();
        self.conn.execute_batch("BEGIN IMMEDIATE")?;
        let res: Result<(), StoreError> = (|| {
            let old_id: Option<String> = self
                .conn
                .query_row(
                    "SELECT delta_id FROM refs WHERE name = ?1",
                    params![name],
                    |r| r.get(0),
                )
                .optional()?;
            self.conn.execute(
                "INSERT INTO refs (name, delta_id, updated_at) VALUES (?1, ?2, ?3)
                 ON CONFLICT(name) DO UPDATE SET delta_id = excluded.delta_id, updated_at = excluded.updated_at",
                params![name, delta_id.as_str(), now],
            )?;
            let action = if old_id.is_some() { "set" } else { "create" };
            self.conn.execute(
                "INSERT INTO op_log (timestamp, action, ref_name, old_delta_id, new_delta_id)
                 VALUES (?1, ?2, ?3, ?4, ?5)",
                params![now, action, name, old_id, delta_id.as_str()],
            )?;
            Ok(())
        })();
        match res {
            Ok(()) => {
                self.conn.execute_batch("COMMIT")?;
                Ok(())
            }
            Err(e) => {
                let _ = self.conn.execute_batch("ROLLBACK");
                Err(e)
            }
        }
    }

    pub fn delete_ref(&self, name: &str) -> Result<bool, StoreError> {
        let now = chrono::Utc::now().to_rfc3339();
        self.conn.execute_batch("BEGIN IMMEDIATE")?;
        let res: Result<bool, StoreError> = (|| {
            let old_id: Option<String> = self
                .conn
                .query_row(
                    "SELECT delta_id FROM refs WHERE name = ?1",
                    params![name],
                    |r| r.get(0),
                )
                .optional()?;
            let rows = self
                .conn
                .execute("DELETE FROM refs WHERE name = ?1", params![name])?;
            if rows > 0 {
                self.conn.execute(
                    "INSERT INTO op_log (timestamp, action, ref_name, old_delta_id, new_delta_id)
                     VALUES (?1, 'delete', ?2, ?3, NULL)",
                    params![now, name, old_id],
                )?;
            }
            Ok(rows > 0)
        })();
        match res {
            Ok(deleted) => {
                self.conn.execute_batch("COMMIT")?;
                Ok(deleted)
            }
            Err(e) => {
                let _ = self.conn.execute_batch("ROLLBACK");
                Err(e)
            }
        }
    }

    /// List recent ref transitions from the append-only operation log (newest first).
    pub fn list_op_log(
        &self,
        limit: usize,
        ref_filter: Option<&str>,
    ) -> Result<Vec<OpLogEntry>, StoreError> {
        let mut out = Vec::new();
        if let Some(rname) = ref_filter {
            let mut stmt = self.conn.prepare(
                "SELECT id, timestamp, action, ref_name, old_delta_id, new_delta_id
                 FROM op_log WHERE ref_name = ?1 ORDER BY id DESC LIMIT ?2",
            )?;
            let rows = stmt.query_map(params![rname, limit as i64], |r| {
                Ok(OpLogEntry {
                    id: r.get(0)?,
                    timestamp: r.get(1)?,
                    action: r.get(2)?,
                    ref_name: r.get(3)?,
                    old_delta_id: r.get(4)?,
                    new_delta_id: r.get(5)?,
                })
            })?;
            for row in rows {
                out.push(row?);
            }
        } else {
            let mut stmt = self.conn.prepare(
                "SELECT id, timestamp, action, ref_name, old_delta_id, new_delta_id
                 FROM op_log ORDER BY id DESC LIMIT ?1",
            )?;
            let rows = stmt.query_map(params![limit as i64], |r| {
                Ok(OpLogEntry {
                    id: r.get(0)?,
                    timestamp: r.get(1)?,
                    action: r.get(2)?,
                    ref_name: r.get(3)?,
                    old_delta_id: r.get(4)?,
                    new_delta_id: r.get(5)?,
                })
            })?;
            for row in rows {
                out.push(row?);
            }
        }
        Ok(out)
    }

    /// Selectively undo a specific operation log entry (by ID, latest for `--ref`, or latest overall).
    /// Uses compare-and-swap against `entry.new_delta_id` unless `force` is true so concurrent work
    /// by another agent on the same ref is never silently overwritten.
    pub fn undo_op(
        &self,
        op_id: Option<i64>,
        ref_filter: Option<&str>,
        force: bool,
    ) -> Result<OpLogEntry, StoreError> {
        let entry: OpLogEntry = if let Some(id) = op_id {
            self.conn
                .query_row(
                    "SELECT id, timestamp, action, ref_name, old_delta_id, new_delta_id
                     FROM op_log WHERE id = ?1",
                    params![id],
                    |r| {
                        Ok(OpLogEntry {
                            id: r.get(0)?,
                            timestamp: r.get(1)?,
                            action: r.get(2)?,
                            ref_name: r.get(3)?,
                            old_delta_id: r.get(4)?,
                            new_delta_id: r.get(5)?,
                        })
                    },
                )
                .optional()?
                .ok_or_else(|| StoreError::NotFound(format!("op_log entry #{id}")))?
        } else {
            self.list_op_log(1, ref_filter)?
                .into_iter()
                .next()
                .ok_or_else(|| StoreError::NotFound("no operations to undo".into()))?
        };

        let now = chrono::Utc::now().to_rfc3339();
        self.conn.execute_batch("BEGIN IMMEDIATE")?;
        let res: Result<OpLogEntry, StoreError> = (|| {
            let current: Option<String> = self
                .conn
                .query_row(
                    "SELECT delta_id FROM refs WHERE name = ?1",
                    params![entry.ref_name],
                    |r| r.get(0),
                )
                .optional()?;
            if !force && current != entry.new_delta_id {
                return Err(StoreError::ConcurrentUpdate {
                    name: entry.ref_name.clone(),
                    expected: entry
                        .new_delta_id
                        .as_deref()
                        .map(|s| s[..s.len().min(12)].to_string())
                        .unwrap_or_else(|| "<deleted>".into()),
                    actual: current
                        .as_deref()
                        .map(|s| s[..s.len().min(12)].to_string())
                        .unwrap_or_else(|| "<deleted>".into()),
                });
            }
            match &entry.old_delta_id {
                Some(old_id) => {
                    self.conn.execute(
                        "INSERT INTO refs (name, delta_id, updated_at) VALUES (?1, ?2, ?3)
                         ON CONFLICT(name) DO UPDATE SET delta_id = excluded.delta_id, updated_at = excluded.updated_at",
                        params![entry.ref_name, old_id, now],
                    )?;
                }
                None => {
                    self.conn
                        .execute("DELETE FROM refs WHERE name = ?1", params![entry.ref_name])?;
                }
            }
            self.conn.execute(
                "INSERT INTO op_log (timestamp, action, ref_name, old_delta_id, new_delta_id)
                 VALUES (?1, 'undo', ?2, ?3, ?4)",
                params![now, entry.ref_name, current, entry.old_delta_id],
            )?;
            Ok(entry.clone())
        })();
        match res {
            Ok(e) => {
                self.conn.execute_batch("COMMIT")?;
                Ok(e)
            }
            Err(e) => {
                let _ = self.conn.execute_batch("ROLLBACK");
                Err(e)
            }
        }
    }

    /// List all named refs and their target DeltaIds.
    pub fn list_refs(&self) -> Result<Vec<(String, DeltaId)>, StoreError> {
        let mut stmt = self
            .conn
            .prepare("SELECT name, delta_id FROM refs ORDER BY name ASC")?;
        let rows = stmt.query_map([], |row| {
            Ok((row.get::<_, String>(0)?, HashId(row.get::<_, String>(1)?)))
        })?;
        let mut out = Vec::new();
        for r in rows {
            out.push(r?);
        }
        Ok(out)
    }

    /// Resolve a ref name, full DeltaId, or unique DeltaId prefix (escaping LIKE wildcards).
    pub fn resolve(&self, name_or_id: &str) -> Result<Delta, StoreError> {
        if name_or_id.is_empty() {
            return Err(StoreError::NotFound("<empty>".to_string()));
        }
        // 1. Exact ref name
        if let Some(delta_id) = self
            .conn
            .query_row(
                "SELECT delta_id FROM refs WHERE name = ?1",
                params![name_or_id],
                |row| row.get::<_, String>(0),
            )
            .optional()?
        {
            return self.get_delta(&HashId(delta_id));
        }

        // 2. Exact DeltaId or unique escaped hex prefix
        let escaped = name_or_id
            .replace('\\', "\\\\")
            .replace('%', "\\%")
            .replace('_', "\\_");
        let pattern = format!("{escaped}%");
        let mut stmt = self
            .conn
            .prepare("SELECT id FROM deltas WHERE id LIKE ?1 ESCAPE '\\' LIMIT 2")?;
        let mut ids: Vec<String> = stmt
            .query_map(params![pattern], |row| row.get(0))?
            .collect::<Result<Vec<_>, _>>()?;
        if ids.len() == 1 {
            return self.get_delta(&HashId(ids.remove(0)));
        }

        Err(StoreError::NotFound(name_or_id.to_string()))
    }

    pub fn get_delta(&self, id: &DeltaId) -> Result<Delta, StoreError> {
        let row: Option<(String, String, String, String)> = self
            .conn
            .query_row(
                "SELECT base_json, ops_json, conflicts_json, prov_json FROM deltas WHERE id = ?1",
                params![id.as_str()],
                |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?, r.get(3)?)),
            )
            .optional()?;

        let (base_json, ops_json, conflicts_json, prov_json) =
            row.ok_or_else(|| StoreError::NotFound(id.0.clone()))?;

        let mut pstmt = self
            .conn
            .prepare("SELECT parent_id FROM delta_parents WHERE delta_id = ?1 ORDER BY ord ASC")?;
        let parents: Vec<DeltaId> = pstmt
            .query_map(params![id.as_str()], |r| Ok(HashId(r.get(0)?)))?
            .collect::<Result<Vec<_>, _>>()?;

        let ops: Vec<DeltaOp> = self.decode_ops_json(&ops_json)?;
        for op in &ops {
            validate_rel_path(&op.path)?;
        }

        Ok(Delta {
            id: id.clone(),
            parents,
            base: serde_json::from_str(&base_json)?,
            ops,
            conflicts: serde_json::from_str(&conflicts_json)?,
            provenance: serde_json::from_str(&prov_json)?,
        })
    }

    fn group_ops_by_path(ops: &[DeltaOp]) -> std::collections::BTreeMap<String, Vec<DeltaOp>> {
        let mut m: std::collections::BTreeMap<String, Vec<DeltaOp>> =
            std::collections::BTreeMap::new();
        for op in ops {
            m.entry(op.path.clone()).or_default().push(op.clone());
        }
        m
    }

    fn try_encode_incremental_ops(&self, delta: &Delta, full_json: &str) -> Option<String> {
        if delta.parents.len() != 1 || delta.ops.len() < 4 {
            return None;
        }
        let parent_id = &delta.parents[0];
        let parent_raw: String = self
            .conn
            .query_row(
                "SELECT ops_json FROM deltas WHERE id = ?1",
                params![parent_id.as_str()],
                |r| r.get(0),
            )
            .optional()
            .ok()??;
        let parent_depth: u8 = if parent_raw.starts_with('{') {
            serde_json::from_str::<IncrementalOpsPatch>(&parent_raw)
                .ok()
                .map(|p| p.depth)
                .unwrap_or(OPS_CHECKPOINT_INTERVAL)
        } else {
            0
        };
        if parent_depth + 1 >= OPS_CHECKPOINT_INTERVAL {
            return None;
        }
        let parent_ops = self.decode_ops_json(&parent_raw).ok()?;
        let parent_by_path = Self::group_ops_by_path(&parent_ops);
        let child_by_path = Self::group_ops_by_path(&delta.ops);

        let mut set = std::collections::BTreeMap::new();
        let mut del = Vec::new();
        for (p, cops) in &child_by_path {
            if parent_by_path.get(p) != Some(cops) {
                set.insert(p.clone(), cops.clone());
            }
        }
        for p in parent_by_path.keys() {
            if !child_by_path.contains_key(p) {
                del.push(p.clone());
            }
        }
        let patch = IncrementalOpsPatch {
            base: parent_id.0.clone(),
            depth: parent_depth + 1,
            set,
            del,
        };
        let encoded = serde_json::to_string(&patch).ok()?;
        if encoded.len() < full_json.len() {
            Some(encoded)
        } else {
            None
        }
    }

    fn decode_ops_json(&self, ops_json: &str) -> Result<Vec<DeltaOp>, StoreError> {
        if !ops_json.starts_with('{') {
            return Ok(serde_json::from_str(ops_json)?);
        }
        let mut patches: Vec<IncrementalOpsPatch> = Vec::new();
        let mut cur_json = ops_json.to_string();
        let base_ops: Vec<DeltaOp> = loop {
            if !cur_json.starts_with('{') {
                break serde_json::from_str(&cur_json)?;
            }
            let patch: IncrementalOpsPatch = serde_json::from_str(&cur_json)?;
            let next_base = patch.base.clone();
            patches.push(patch);
            cur_json = self
                .conn
                .query_row(
                    "SELECT ops_json FROM deltas WHERE id = ?1",
                    params![next_base],
                    |r| r.get(0),
                )
                .optional()?
                .ok_or_else(|| StoreError::NotFound(next_base))?;
        };
        let mut by_path = Self::group_ops_by_path(&base_ops);
        for patch in patches.into_iter().rev() {
            for p in patch.del {
                by_path.remove(&p);
            }
            for (p, ops) in patch.set {
                by_path.insert(p, ops);
            }
        }
        Ok(by_path.into_values().flatten().collect())
    }

    /// Walk linear/first-parent ancestry of a Delta (most recent first).
    pub fn history(&self, ref_or_id: &str, limit: usize) -> Result<Vec<Delta>, StoreError> {
        let mut cur = self.resolve(ref_or_id)?;
        let mut out = vec![cur.clone()];
        while out.len() < limit {
            if let Some(pid) = cur.parents.first() {
                cur = self.get_delta(pid)?;
                out.push(cur.clone());
            } else {
                break;
            }
        }
        Ok(out)
    }

    /// Rewind a named ref `steps` back along its first-parent chain without deserializing
    /// intermediate Deltas (walks only parent IDs in SQLite, then loads the destination Delta).
    pub fn rewind(&self, ref_name: &str, steps: usize) -> Result<Delta, StoreError> {
        let mut cur_id = match self.get_ref_id(ref_name)? {
            Some(id) => id,
            None => self.resolve(ref_name)?.id,
        };
        let mut stmt = self.conn.prepare(
            "SELECT parent_id FROM delta_parents WHERE delta_id = ?1 AND ord = 0 LIMIT 1",
        )?;
        for _ in 0..steps {
            let next: Option<String> = stmt
                .query_row(params![cur_id.as_str()], |row| row.get(0))
                .optional()?;
            match next {
                Some(pid) => cur_id = HashId(pid),
                None => break,
            }
        }
        let target = self.get_delta(&cur_id)?;
        self.set_ref(ref_name, &target.id)?;
        Ok(target)
    }

    /// Unrecord (drop) a specific operation by `(path, key)` from a Delta, creating a new child Delta.
    pub fn unrecord_op(
        &self,
        ref_or_id: &str,
        path: &str,
        key: &str,
        update_ref: Option<&str>,
    ) -> Result<Delta, StoreError> {
        let current = self.resolve(ref_or_id)?;
        let remaining: Vec<DeltaOp> = current
            .ops
            .iter()
            .filter(|op| !(op.path == path && op.key == key))
            .cloned()
            .collect();
        let next = Delta::new(
            vec![current.id.clone()],
            current.base.clone(),
            remaining,
            current.conflicts.clone(),
            Provenance::new("vepo", format!("unrecord {path}::{key}")),
        );
        self.put_delta(&next)?;
        if let Some(r) = update_ref {
            self.set_ref(r, &next.id)?;
        }
        Ok(next)
    }

    /// Returns true if `ancestor` is an ancestor of (or equal to) `descendant` in the Delta DAG.
    pub fn is_ancestor(
        &self,
        ancestor: &DeltaId,
        descendant: &DeltaId,
    ) -> Result<bool, StoreError> {
        if ancestor == descendant {
            return Ok(true);
        }
        let mut visited: std::collections::HashSet<String> = std::collections::HashSet::new();
        let mut queue: std::collections::VecDeque<String> = std::collections::VecDeque::new();
        queue.push_back(descendant.0.clone());
        visited.insert(descendant.0.clone());
        let mut stmt = self
            .conn
            .prepare("SELECT parent_id FROM delta_parents WHERE delta_id = ?1")?;
        while let Some(cur) = queue.pop_front() {
            let parents: Vec<String> = stmt
                .query_map(params![cur], |r| r.get(0))?
                .collect::<Result<Vec<_>, _>>()?;
            for p in parents {
                if p == ancestor.0 {
                    return Ok(true);
                }
                if visited.insert(p.clone()) {
                    queue.push_back(p);
                }
            }
        }
        Ok(false)
    }

    /// Compose `N` Deltas (by ref or ID) into a new persistent Delta node, optionally naming it.
    pub fn compose(
        &self,
        refs_or_ids: &[&str],
        output_ref: Option<&str>,
        author: &str,
    ) -> Result<Delta, StoreError> {
        let mut resolved = Vec::with_capacity(refs_or_ids.len());
        for r in refs_or_ids {
            resolved.push(self.resolve(r)?);
        }
        if resolved.is_empty() {
            return Err(StoreError::NotFound("no deltas to compose".into()));
        }
        let expected_base = &resolved[0].base.git_oid;
        for other in &resolved[1..] {
            if &other.base.git_oid != expected_base {
                return Err(StoreError::BaseMismatch {
                    left: expected_base.clone(),
                    right: other.base.git_oid.clone(),
                });
            }
        }
        // Fast-forward stacked ancestry: drop any input that is already an ancestor of another input.
        let mut minimal: Vec<Delta> = Vec::with_capacity(resolved.len());
        for (i, d) in resolved.iter().enumerate() {
            let mut subsumed = false;
            for (j, other) in resolved.iter().enumerate() {
                if i == j {
                    continue;
                }
                if d.id == other.id {
                    if j < i {
                        subsumed = true;
                        break;
                    }
                } else if self.is_ancestor(&d.id, &other.id)? {
                    subsumed = true;
                    break;
                }
            }
            if !subsumed {
                minimal.push(d.clone());
            }
        }
        if minimal.len() == 1 {
            let winner = minimal.remove(0);
            if let Some(name) = output_ref {
                self.set_ref(name, &winner.id)?;
            }
            return Ok(winner);
        }
        let minimal_ids: Vec<DeltaId> = minimal.iter().map(|d| d.id.clone()).collect();
        let lca = match self.find_lca_id(&minimal_ids)? {
            Some(lca_id) => Some(self.get_delta(&lca_id)?),
            None => None,
        };
        let delta_refs: Vec<&Delta> = minimal.iter().collect();
        let composed = compose_deltas_with_lca(&delta_refs, lca.as_ref());
        let parents: Vec<DeltaId> = resolved.iter().map(|d| d.id.clone()).collect();
        let base = resolved[0].base.clone();
        let msg = format!("compose({})", refs_or_ids.join(" + "));
        let new_delta = Delta::new(
            parents,
            base,
            composed.ops,
            composed.conflicts,
            Provenance::new(author, msg),
        );
        self.put_delta(&new_delta)?;
        if let Some(name) = output_ref {
            self.set_ref(name, &new_delta.id)?;
        }
        Ok(new_delta)
    }

    /// Find the Lowest Common Ancestor (LCA) of `ids` in the SQLite `delta_parents` DAG
    /// without deserializing any intermediate Delta JSON payloads.
    pub fn find_lca_id(&self, ids: &[DeltaId]) -> Result<Option<DeltaId>, StoreError> {
        if ids.len() < 2 {
            return Ok(None);
        }
        // O(V + E) BFS per input with a visited set avoids exponential route enumeration
        // on repeated fork-and-join diamond DAGs.
        let mut stmt = self
            .conn
            .prepare("SELECT parent_id FROM delta_parents WHERE delta_id = ?1")?;
        let mut maps: Vec<std::collections::HashMap<String, usize>> = Vec::with_capacity(ids.len());
        for id in ids {
            let mut dist: std::collections::HashMap<String, usize> =
                std::collections::HashMap::new();
            let mut queue = std::collections::VecDeque::new();
            dist.insert(id.0.clone(), 0);
            queue.push_back((id.0.clone(), 0usize));
            while let Some((cur, d)) = queue.pop_front() {
                let rows = stmt.query_map(params![cur.as_str()], |r| r.get::<_, String>(0))?;
                for row in rows {
                    let parent = row?;
                    if let std::collections::hash_map::Entry::Vacant(e) = dist.entry(parent.clone())
                    {
                        e.insert(d + 1);
                        queue.push_back((parent, d + 1));
                    }
                }
            }
            maps.push(dist);
        }

        let mut best: Option<(usize, String)> = None;
        for (cand, d0) in &maps[0] {
            let mut total = *d0;
            let mut all_have = true;
            for m in &maps[1..] {
                if let Some(dk) = m.get(cand) {
                    total += *dk;
                } else {
                    all_have = false;
                    break;
                }
            }
            if all_have {
                let replace = match &best {
                    None => true,
                    Some((best_d, best_id)) => {
                        total < *best_d || (total == *best_d && cand < best_id)
                    }
                };
                if replace {
                    best = Some((total, cand.clone()));
                }
            }
        }
        Ok(best.map(|(_, id)| HashId(id)))
    }

    // Fast O(1) ref-ID lookup without loading or deserializing the Delta JSON payload.

    pub fn get_ref_id(&self, name: &str) -> Result<Option<DeltaId>, StoreError> {
        let id: Option<String> = self
            .conn
            .query_row(
                "SELECT delta_id FROM refs WHERE name = ?1",
                params![name],
                |row| row.get(0),
            )
            .optional()?;
        Ok(id.map(HashId))
    }
}

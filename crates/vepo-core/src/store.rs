mod ancestry;
pub use ancestry::{PairAncestry, PairBase};
pub mod drafts;
mod linked_worktree;
mod variant_group;
use crate::algebra::compose_deltas_with_lca;
use crate::cas::{CasError, CasStore};
use crate::types::{
    is_slot_marker_path, validate_rel_path, BaseRef, BlobId, Delta, DeltaId, DeltaOp, HashId,
    PathError, Provenance,
};
pub use linked_worktree::main_checkout_with_store;
use rusqlite::{params, Connection, OptionalExtension, Transaction, TransactionBehavior};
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
    /// No store in a linked Git worktree whose main checkout has one.
    #[error(
        "vepo not initialized at {worktree}: this is a linked Git worktree of {main}, and the vepo \
         store is in that checkout. To use that store, rerun as `vepo -C {main} <command>` \
         (commands then use that checkout's HEAD and files, not this worktree's). For a separate \
         store here that shares no Deltas with it, run `vepo init`"
    )]
    NotInitializedLinkedWorktree { worktree: String, main: String },
    #[error("REF_EXISTS: delta ref `{0}` already exists")]
    RefExists(String),
    #[error("ref `{name}` changed concurrently (expected {expected}, found {actual})")]
    ConcurrentUpdate {
        name: String,
        expected: String,
        actual: String,
    },
    #[error("cannot compose deltas with different base commits ({left} vs {right})")]
    BaseMismatch { left: String, right: String },
    /// A Delta ID prefix that names more than one Delta. `candidates` is a short printable list.
    #[error(
        "AMBIGUOUS_TARGET: Delta ID prefix `{prefix}` matches {count} Deltas ({candidates}); \
         use a longer prefix"
    )]
    AmbiguousPrefix {
        prefix: String,
        count: usize,
        candidates: String,
    },
    /// A ref-moving operation was given a Delta ID instead of a ref name.
    #[error(
        "IMMUTABLE_TARGET: `{given}` is a Delta ID ({id}), not a ref, so there is nothing to \
         {action}; name it first with `vepo fork {given} <ref>`"
    )]
    ImmutableTarget {
        given: String,
        id: String,
        action: &'static str,
    },
    /// A well-formed request the store refuses without changing anything.
    #[error("{0}")]
    Refused(String),
}

impl StoreError {
    /// The error for a directory with no store, naming the main checkout's store when `root` is a
    /// linked Git worktree of a checkout that has one.
    fn not_initialized(root: &Path) -> Self {
        match main_checkout_with_store(root) {
            Some(main) => Self::NotInitializedLinkedWorktree {
                worktree: root.display().to_string(),
                main: main.display().to_string(),
            },
            None => Self::NotInitialized(root.display().to_string()),
        }
    }
}

/// GC must not guess what an unreadable Delta row references.
fn gc_unreadable(id: &str, column: &str, error: serde_json::Error) -> StoreError {
    StoreError::Io(std::io::Error::new(
        std::io::ErrorKind::InvalidData,
        format!("gc stopped and deleted nothing: cannot read the {column} of Delta {id} ({error})"),
    ))
}

const OPS_CHECKPOINT_INTERVAL: u8 = 32;
// Declaration edits often store both old and new bodies. Compress these before
// a single edit pushes the Delta row onto SQLite overflow pages.
const JSON_COMPRESS_MIN_BYTES: usize = 1024;
const JSON_BULK_MAX_BYTES: usize = 8192;
const ZSTD_MAGIC: [u8; 4] = [0x28, 0xB5, 0x2F, 0xFD];

fn encode_json_col(json: String) -> rusqlite::types::Value {
    if json.len() >= JSON_COMPRESS_MIN_BYTES {
        let encoded = if json.len() <= JSON_BULK_MAX_BYTES {
            zstd::bulk::compress(json.as_bytes(), 3)
        } else {
            zstd::encode_all(json.as_bytes(), 3)
        };
        if let Ok(compressed) = encoded {
            if compressed.len() < json.len() {
                return rusqlite::types::Value::Blob(compressed);
            }
        }
    }
    rusqlite::types::Value::Text(json)
}

fn decode_json_col(val: rusqlite::types::ValueRef<'_>) -> Result<String, StoreError> {
    match val {
        rusqlite::types::ValueRef::Text(bytes) => std::str::from_utf8(bytes)
            .map(str::to_owned)
            .map_err(|e| StoreError::Io(std::io::Error::new(std::io::ErrorKind::InvalidData, e))),
        rusqlite::types::ValueRef::Blob(bytes) => {
            let raw = if bytes.starts_with(&ZSTD_MAGIC) {
                zstd::decode_all(bytes)?
            } else {
                bytes.to_vec()
            };
            String::from_utf8(raw).map_err(|e| {
                StoreError::Io(std::io::Error::new(std::io::ErrorKind::InvalidData, e))
            })
        }
        other => Err(StoreError::Sql(rusqlite::Error::InvalidColumnType(
            0,
            "json_col".to_string(),
            other.data_type(),
        ))),
    }
}

fn get_json_col(row: &rusqlite::Row<'_>, idx: usize) -> rusqlite::Result<String> {
    let val = row.get_ref(idx)?;
    let ty = val.data_type();
    decode_json_col(val)
        .map_err(|e| rusqlite::Error::FromSqlConversionFailure(idx, ty, Box::new(e)))
}

/// Scratch for a single inventory scan. Plain columns borrow the current
/// SQLite row. A new stream resets the context even after an incomplete frame.
#[derive(Default)]
struct SummaryColumn {
    context: Option<zstd::zstd_safe::DCtx<'static>>,
    bytes: Vec<u8>,
}

impl SummaryColumn {
    fn get<'a>(&'a mut self, row: &'a rusqlite::Row<'_>, idx: usize) -> rusqlite::Result<&'a str> {
        let value = row.get_ref(idx)?;
        let ty = value.data_type();
        self.decode(value)
            .map_err(|e| rusqlite::Error::FromSqlConversionFailure(idx, ty, Box::new(e)))
    }

    fn decode<'a>(
        &'a mut self,
        value: rusqlite::types::ValueRef<'a>,
    ) -> Result<&'a str, StoreError> {
        use rusqlite::types::ValueRef;
        use std::io::Read;

        let bytes = match value {
            ValueRef::Blob(bytes) if bytes.starts_with(&ZSTD_MAGIC) => {
                let context = self
                    .context
                    .get_or_insert_with(zstd::zstd_safe::DCtx::create);
                self.bytes.clear();
                // Use the stream decoder for both legacy unknown-size frames
                // and bulk frames. It also handles concatenated frames.
                zstd::stream::Decoder::with_context(bytes, context).read_to_end(&mut self.bytes)?;
                self.bytes.as_slice()
            }
            ValueRef::Text(bytes) | ValueRef::Blob(bytes) => bytes,
            other => {
                return Err(StoreError::Sql(rusqlite::Error::InvalidColumnType(
                    0,
                    "json_col".to_string(),
                    other.data_type(),
                )))
            }
        };
        std::str::from_utf8(bytes)
            .map_err(|e| StoreError::Io(std::io::Error::new(std::io::ErrorKind::InvalidData, e)))
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct IncrementalOpsPatch {
    base: String,
    depth: u8,
    set: std::collections::BTreeMap<String, Vec<DeltaOp>>,
    del: Vec<String>,
}

// A patch has one base. Repeating a base within a single traversal means a cycle,
// even when the stored depth claims a short chain. Other refs can share that base.
fn visit_patch_base(
    seen: &mut std::collections::HashSet<String>,
    base: &str,
) -> Result<(), StoreError> {
    if !seen.insert(base.to_owned()) {
        return Err(StoreError::Io(std::io::Error::new(
            std::io::ErrorKind::InvalidData,
            "cycle in incremental ops patch chain",
        )));
    }
    Ok(())
}

/// Stored operations reduced to the paths needed for inventory.
enum OpCounts {
    /// Keep duplicates and source order so direct reads report the same first
    /// invalid path. An ancestor's invalid paths may be masked by later edits.
    Full(Vec<PathOnly>),
    /// An `IncrementalOpsPatch`.
    Patch {
        base: String,
        set: Vec<(String, usize)>,
        del: Vec<String>,
    },
}

impl OpCounts {
    fn parse(ops_json: &str) -> Result<Self, serde_json::Error> {
        #[derive(Deserialize)]
        struct Patch {
            base: String,
            set: std::collections::BTreeMap<String, Vec<serde::de::IgnoredAny>>,
            del: Vec<String>,
        }
        if ops_json.starts_with('{') {
            let patch: Patch = serde_json::from_str(ops_json)?;
            return Ok(Self::Patch {
                base: patch.base,
                set: patch
                    .set
                    .into_iter()
                    .map(|(p, ops)| (p, ops.len()))
                    .collect(),
                del: patch.del,
            });
        }
        Ok(Self::Full(serde_json::from_str(ops_json)?))
    }
}

/// Optional, in-memory cache for a single inventory reader. A hit replaces
/// only decompression and parsing of one stored column. No source bytes, ref
/// bindings, complete summaries or traversal state survive a scan.
#[derive(Default)]
pub struct InventoryCache {
    cells: std::collections::HashMap<(bool, blake3::Hash), std::rc::Rc<OpCounts>>,
    charged: usize,
}

enum InventoryOps<'a> {
    Json(&'a str),
    Parsed(std::rc::Rc<OpCounts>),
}

impl InventoryOps<'_> {
    fn parse(self) -> Result<std::rc::Rc<OpCounts>, StoreError> {
        match self {
            Self::Json(s) => Ok(std::rc::Rc::new(OpCounts::parse(s)?)),
            Self::Parsed(counts) => Ok(counts),
        }
    }
}

impl InventoryCache {
    // Bound both the table and retained path allocations. Reserve a generous
    // allowance per container slot, including spare buckets and entry metadata.
    const MAX_CELLS: usize = 2048;
    const MAX_CHARGE: usize = 4 * 1024 * 1024;

    fn charge(counts: &OpCounts) -> usize {
        256 + match counts {
            OpCounts::Full(paths) => {
                64 * paths.capacity() + paths.iter().map(|op| op.path.capacity()).sum::<usize>()
            }
            OpCounts::Patch { base, set, del } => {
                base.capacity()
                    + 64 * (set.capacity() + del.capacity())
                    + set.iter().map(|(k, _)| k.capacity()).sum::<usize>()
                    + del.iter().map(String::capacity).sum::<usize>()
            }
        }
    }
}

impl SummaryColumn {
    fn ops<'a>(
        &'a mut self,
        row: &'a rusqlite::Row<'_>,
        idx: usize,
        cache: Option<&mut InventoryCache>,
    ) -> Result<InventoryOps<'a>, StoreError> {
        use rusqlite::types::ValueRef;
        if let Some(cache) = cache {
            let (blob, bytes) = match row.get_ref(idx)? {
                ValueRef::Blob(b) => (true, b),
                ValueRef::Text(b) => (false, b),
                _ => return Ok(InventoryOps::Json(self.get(row, idx)?)),
            };
            // Leave small cells on the ordinary borrowed path.
            if bytes.len() >= 512 {
                let key = (blob, blake3::hash(bytes));
                if let Some(counts) = cache.cells.get(&key) {
                    return Ok(InventoryOps::Parsed(counts.clone()));
                }
                if cache.cells.len() < InventoryCache::MAX_CELLS {
                    let counts = std::rc::Rc::new(OpCounts::parse(self.get(row, idx)?)?);
                    let charge = InventoryCache::charge(&counts);
                    if charge <= InventoryCache::MAX_CHARGE - cache.charged {
                        cache.charged += charge;
                        cache.cells.insert(key, counts.clone());
                    }
                    return Ok(InventoryOps::Parsed(counts));
                }
            }
        }
        Ok(InventoryOps::Json(self.get(row, idx)?))
    }
}

/// The `path` of a stored op or conflict; every other field is skipped unparsed.
#[derive(Deserialize)]
struct PathOnly {
    path: String,
}

/// What a listing shows of one Delta, without its op payloads.
#[derive(Debug, Clone)]
pub struct DeltaSummary {
    pub base: BaseRef,
    pub ops: usize,
    pub conflicts: usize,
}

/// One row of `VepoStore::list_ref_summaries`.
#[derive(Debug)]
pub struct RefSummary {
    pub name: String,
    pub id: DeltaId,
    pub summary: Result<DeltaSummary, StoreError>,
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

/// A coordinator owns the roots until all its workers have joined. The file
/// lock is independent of gc.lock so a child can itself run GC. After a crash
/// the kernel releases the lock and the next collection reaps the roots.
#[must_use]
pub struct ReadPins<'a> {
    store: &'a VepoStore,
    group: String,
    _owner: fs::File,
}

impl ReadPins<'_> {
    /// Keep a derived candidate available for the rest of this operation.
    pub fn put_candidate(&self, delta: &Delta) -> Result<(), StoreError> {
        let _publication = self.store.acquire_pub_lock()?;
        self.store.put_delta(delta)?;
        self.keep(delta)
    }

    /// Call under the publication lock, before exposing a new candidate to workers.
    pub fn keep(&self, delta: &Delta) -> Result<(), StoreError> {
        self.keep_id(&delta.id)
    }

    fn keep_id(&self, id: &DeltaId) -> Result<(), StoreError> {
        self.store.pin_gc_root(
            &format!("{}:{}", self.group, id.as_str()),
            id.as_str(),
            &self.group,
        )
    }
}

impl Drop for ReadPins<'_> {
    fn drop(&mut self) {
        // On failure leave both registration and marker for the next collection.
        if self
            .store
            .conn
            .execute(
                "DELETE FROM pinned_gc_roots WHERE reason = ?1 AND pin_id = reason || ':' || delta_id",
                [&self.group],
            )
            .is_ok()
        {
            let _ = fs::remove_file(self.store.root.join(&self.group));
        }
    }
}

/// RAII guard for the repo-wide advisory publication / GC lock (`<repo>/.vepo/gc.lock`).
///
/// Publication paths hold a shared lock (`LOCK_SH`); GC holds an exclusive lock (`LOCK_EX`),
/// preventing GC from sweeping newly staged CAS blobs or deltas before their ref is committed.
pub struct GcGuard {
    #[cfg(unix)]
    file: fs::File,
    is_exclusive: bool,
}

impl GcGuard {
    fn acquire(vepo_dir: &Path, exclusive: bool) -> Result<Self, StoreError> {
        #[cfg(unix)]
        {
            use std::os::unix::io::AsRawFd;

            let lock_path = vepo_dir.join("gc.lock");
            let file = fs::OpenOptions::new()
                .create(true)
                .read(true)
                .write(true)
                .truncate(false)
                .open(&lock_path)
                .or_else(|err| {
                    // A shared reader needs no write access to an existing lock.
                    use std::io::ErrorKind::{PermissionDenied, ReadOnlyFilesystem};
                    if !exclusive && matches!(err.kind(), PermissionDenied | ReadOnlyFilesystem) {
                        fs::File::open(&lock_path)
                    } else {
                        Err(err)
                    }
                })?;
            let op = if exclusive {
                libc::LOCK_EX
            } else {
                libc::LOCK_SH
            };
            loop {
                let rc = unsafe { libc::flock(file.as_raw_fd(), op) };
                if rc == 0 {
                    break;
                }
                let err = std::io::Error::last_os_error();
                if err.kind() == std::io::ErrorKind::Interrupted {
                    continue;
                }
                return Err(StoreError::Io(err));
            }
            Ok(Self {
                file,
                is_exclusive: exclusive,
            })
        }
        #[cfg(not(unix))]
        {
            let _ = vepo_dir;
            Ok(Self {
                is_exclusive: exclusive,
            })
        }
    }
}

#[cfg(unix)]
impl Drop for GcGuard {
    fn drop(&mut self) {
        use std::os::unix::io::AsRawFd;
        unsafe {
            libc::flock(self.file.as_raw_fd(), libc::LOCK_UN);
        }
    }
}

// Only the SQLite copy may omit defaults. The canonical serialization of
// Provenance is part of the Delta ID and the transfer format.
fn encode_stored_provenance(provenance: &Provenance) -> Result<String, serde_json::Error> {
    #[derive(Serialize)]
    struct Stored<'a> {
        author: &'a str,
        #[serde(skip_serializing_if = "Option::is_none")]
        session_id: Option<&'a str>,
        #[serde(skip_serializing_if = "Option::is_none")]
        turn: Option<u64>,
        message: &'a str,
        created_at: &'a chrono::DateTime<chrono::Utc>,
        #[serde(skip_serializing_if = "std::collections::BTreeMap::is_empty")]
        extra: &'a std::collections::BTreeMap<String, String>,
    }

    // Destructure exhaustively so adding a field requires a storage decision.
    let Provenance {
        author,
        session_id,
        turn,
        message,
        created_at,
        extra,
    } = provenance;
    serde_json::to_string(&Stored {
        author,
        session_id: session_id.as_deref(),
        turn: *turn,
        message,
        created_at,
        extra,
    })
}

struct EncodedDelta {
    base_json: String,
    ops_val: rusqlite::types::Value,
    conflicts_val: rusqlite::types::Value,
    prov_json: String,
    created_at: String,
}

/// Checked only inside the transaction that publishes the ref and its history.
#[derive(Clone, Copy)]
enum RefCondition<'a> {
    Absent,
    Matches(&'a DeltaId),
    Any,
}

/// Bound retained log space across short-lived writers. Leave room for
/// several commits between checkpoints even on a new store.
const WAL_RESTART_BYTES: u64 = 256 * 1024;
const STORE_SCHEMA_VERSION: i64 = 3;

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
        let db_path = vepo_dir.join("vepo.db");
        let mut conn = Connection::open_with_flags(
            &db_path,
            rusqlite::OpenFlags::SQLITE_OPEN_READ_WRITE
                | rusqlite::OpenFlags::SQLITE_OPEN_CREATE
                | rusqlite::OpenFlags::SQLITE_OPEN_NO_MUTEX,
        )?;
        Self::prepare_writer(&mut conn, &db_path)?;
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
        if !db_path.try_exists()? {
            return Err(StoreError::not_initialized(repo_root.as_ref()));
        }
        let mut conn = Connection::open_with_flags(
            &db_path,
            rusqlite::OpenFlags::SQLITE_OPEN_READ_WRITE | rusqlite::OpenFlags::SQLITE_OPEN_NO_MUTEX,
        )?;
        Self::prepare_writer(&mut conn, &db_path)?;
        let objects_dir = vepo_dir.join("objects");
        let cas = if objects_dir.is_dir() {
            CasStore::open_readonly(objects_dir)
        } else {
            CasStore::open(objects_dir)?
        };
        Ok(Self {
            root: vepo_dir,
            conn,
            cas,
        })
    }

    // Always ask SQLite, since a committed version change may still be in the WAL.
    // Version zero covers new databases and legacy stores without a version stamp.
    fn checked_schema_version(conn: &Connection) -> Result<i64, StoreError> {
        let version: i64 = conn.query_row("PRAGMA user_version", [], |r| r.get(0))?;
        if !(0..=STORE_SCHEMA_VERSION).contains(&version) {
            return Err(StoreError::Refused(format!(
                "unsupported store schema version {version} (supported versions: 0..={STORE_SCHEMA_VERSION})"
            )));
        }
        Ok(version)
    }

    fn prepare_writer(conn: &mut Connection, db_path: &Path) -> Result<(), StoreError> {
        Self::skip_checkpoint_on_close(conn);
        conn.execute_batch(
            "PRAGMA busy_timeout = 5000;
             PRAGMA synchronous = NORMAL;
             PRAGMA wal_autocheckpoint = 1000;
             PRAGMA foreign_keys = ON;",
        )?;
        if Self::checked_schema_version(conn)? < STORE_SCHEMA_VERSION {
            conn.pragma_update(None, "journal_mode", "WAL")?;
            // Another writer may have migrated while we waited. Check again
            // under the write lock and commit the schema and its stamp together.
            let tx = conn.transaction_with_behavior(TransactionBehavior::Immediate)?;
            if Self::checked_schema_version(&tx)? < STORE_SCHEMA_VERSION {
                Self::migrate(&tx)?;
                tx.pragma_update(None, "user_version", STORE_SCHEMA_VERSION)?;
            }
            tx.commit()?;
        }
        Self::restart_oversized_wal(conn, db_path);
        Ok(())
    }

    /// Read only the repository's own `.vepo/vepo.db`, like `open` does for writes.
    /// A tracked `vepo.db` at the root is ordinary project content.
    pub fn open_repo_readonly(repo_root: impl AsRef<Path>) -> Result<Self, StoreError> {
        let repo = repo_root.as_ref();
        Self::open_readonly_at(repo, repo.join(".vepo"))
    }

    /// Accept either a repository root or a store directory. For compatibility,
    /// a direct `vepo.db` takes precedence. Use `open_repo_readonly` for known repositories.
    pub fn open_readonly(vepo_dir_or_repo: impl AsRef<Path>) -> Result<Self, StoreError> {
        let root = vepo_dir_or_repo.as_ref();
        if root.join("vepo.db").try_exists()? {
            Self::open_readonly_at(root, root.to_path_buf())
        } else {
            Self::open_repo_readonly(root)
        }
    }

    fn open_readonly_at(root_ref: &Path, vepo_dir: PathBuf) -> Result<Self, StoreError> {
        let db_path = vepo_dir.join("vepo.db");
        if !db_path.try_exists()? {
            return Err(StoreError::not_initialized(root_ref));
        }
        Self::restart_oversized_wal_for_reader(&db_path);
        let conn = Connection::open_with_flags(
            &db_path,
            rusqlite::OpenFlags::SQLITE_OPEN_READ_ONLY | rusqlite::OpenFlags::SQLITE_OPEN_NO_MUTEX,
        )?;
        conn.busy_timeout(std::time::Duration::from_secs(5))?;
        Self::checked_schema_version(&conn)?;
        let cas = CasStore::open_readonly(vepo_dir.join("objects"));
        Ok(Self {
            root: vepo_dir,
            conn,
            cas,
        })
    }

    /// Every CLI invocation is a short-lived process. By default SQLite checkpoints and removes
    /// the WAL when the last connection closes, which costs four `fsync`s per command (WAL, the
    /// database and the directory) and dominates small operations on journaling filesystems.
    /// Keep the WAL across processes instead; `wal_autocheckpoint` still checkpoints it as it grows,
    /// and crash consistency is unchanged (`synchronous = NORMAL` in WAL mode).
    fn skip_checkpoint_on_close(conn: &Connection) {
        let _ = conn.set_db_config(
            rusqlite::config::DbConfig::SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE,
            true,
        );
    }

    /// Bound the WAL that `skip_checkpoint_on_close` leaves behind.
    ///
    /// The backfill position lives only in the `-shm` file, which SQLite rebuilds whenever a
    /// process is the first to open the database. A command that commits once therefore never
    /// sees its predecessor's checkpoint, and the passive auto-checkpoint, which runs after the
    /// commit, cannot rewind the log. Left alone the WAL grows by every commit, each open re-reads
    /// all of it to rebuild the index, and each commit past `wal_autocheckpoint` copies every page
    /// in it back into the database. So a writer that finds the log over the limit rewinds it
    /// before doing its own work.
    ///
    /// Best effort: with the busy timeout cleared a concurrent reader or writer makes SQLite give
    /// up at once, and the next writable open tries again.
    fn restart_oversized_wal(conn: &Connection, db_path: &Path) {
        if !Self::wal_is_oversized(db_path) {
            return;
        }
        let _ = conn.busy_timeout(std::time::Duration::ZERO);
        let _ = conn.query_row("PRAGMA wal_checkpoint(TRUNCATE)", [], |_| Ok(()));
        let _ = conn.busy_timeout(std::time::Duration::from_secs(5));
    }

    fn wal_is_oversized(db_path: &Path) -> bool {
        let mut wal = db_path.as_os_str().to_owned();
        wal.push("-wal");
        fs::metadata(&wal).is_ok_and(|m| m.len() > WAL_RESTART_BYTES)
    }

    /// `restart_oversized_wal` for `open_readonly`, whose own connection cannot checkpoint.
    ///
    /// Without it a store that only sees `vepo read` / `list` / `status` keeps an oversized log
    /// (left by an older binary, or by writers that a reader kept from rewinding) and every one of
    /// those commands re-reads it. The attempt goes through a separate writable connection that
    /// is closed before the read-only one opens. A checkpoint moves committed pages from the log
    /// into the database and changes nothing a reader can observe.
    ///
    /// Strictly best effort, and one `stat` when the log is within the limit. Where the store is
    /// not writable (a `vepo run` / `vepo check` sandbox, a read-only mount) SQLite either
    /// refuses the open or falls back to a read-only handle on which the checkpoint fails; with
    /// no busy timeout a concurrent reader or writer makes it give up at once. Every failure is
    /// ignored and the read proceeds as before. It never creates the database (the flags lack
    /// `CREATE`, and an oversized log implies the database exists) and never touches the schema.
    fn restart_oversized_wal_for_reader(db_path: &Path) {
        if !Self::wal_is_oversized(db_path) {
            return;
        }
        let Ok(conn) = Connection::open_with_flags(
            db_path,
            rusqlite::OpenFlags::SQLITE_OPEN_READ_WRITE | rusqlite::OpenFlags::SQLITE_OPEN_NO_MUTEX,
        ) else {
            return;
        };
        // Otherwise closing this connection, when it is the only one, would checkpoint again
        // and delete the log, with the `fsync`s `skip_checkpoint_on_close` exists to avoid.
        Self::skip_checkpoint_on_close(&conn);
        let _ = conn.busy_timeout(std::time::Duration::ZERO);
        // Never checkpoint an unrecognized store. The actual reader checks
        // its own connection and propagates errors even if this helper failed.
        if Self::checked_schema_version(&conn).is_err() {
            return;
        }
        let _ = conn.query_row("PRAGMA wal_checkpoint(TRUNCATE)", [], |_| Ok(()));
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

            -- Store these small records in their primary key trees. Existing
            -- rowid tables keep the same keys and need no rebuild.
            CREATE TABLE IF NOT EXISTS delta_parents (
                delta_id    TEXT NOT NULL,
                parent_id   TEXT NOT NULL,
                ord         INTEGER NOT NULL,
                PRIMARY KEY (delta_id, parent_id),
                FOREIGN KEY (delta_id) REFERENCES deltas(id) ON DELETE CASCADE
            ) WITHOUT ROWID;

            CREATE TABLE IF NOT EXISTS refs (
                name        TEXT PRIMARY KEY,
                delta_id    TEXT NOT NULL,
                updated_at  TEXT NOT NULL,
                FOREIGN KEY (delta_id) REFERENCES deltas(id) ON DELETE CASCADE
            ) WITHOUT ROWID;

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

            CREATE TABLE IF NOT EXISTS ref_redo_stack (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                ref_name     TEXT NOT NULL,
                delta_id     TEXT NOT NULL,
                created_at   TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_redo_ref ON ref_redo_stack(ref_name, id DESC);

            CREATE TABLE IF NOT EXISTS verdicts (
                verdict_id          TEXT PRIMARY KEY,
                candidate_delta_id  TEXT NOT NULL,
                pinned_tree_oid     TEXT NOT NULL,
                pinned_base_oid     TEXT NOT NULL,
                policy_digest       TEXT NOT NULL,
                deps_fingerprint    TEXT NOT NULL,
                env_fingerprint     TEXT NOT NULL,
                mode                TEXT NOT NULL,
                verdict             TEXT NOT NULL,
                record_json         TEXT NOT NULL,
                created_at          TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_verdicts_tree ON verdicts(pinned_tree_oid, policy_digest);
            CREATE INDEX IF NOT EXISTS idx_verdicts_cand ON verdicts(candidate_delta_id);

            CREATE TABLE IF NOT EXISTS assumptions (
                assumption_id       TEXT PRIMARY KEY,
                bound_delta_id      TEXT NOT NULL,
                kind                TEXT NOT NULL,
                provenance          TEXT NOT NULL,
                query               TEXT NOT NULL,
                scope               TEXT,
                record_json         TEXT NOT NULL,
                created_at          TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_assumptions_delta ON assumptions(bound_delta_id);

            CREATE TABLE IF NOT EXISTS assumption_acks (
                assumption_id       TEXT NOT NULL,
                candidate_delta_id  TEXT NOT NULL,
                acked_at            TEXT NOT NULL,
                PRIMARY KEY (assumption_id, candidate_delta_id)
            );

            CREATE TABLE IF NOT EXISTS workspaces (
                workspace_id        TEXT PRIMARY KEY,
                class               TEXT NOT NULL,
                state               TEXT NOT NULL,
                path                TEXT NOT NULL,
                bound_ref           TEXT,
                bound_delta_id      TEXT,
                owner_pid           INTEGER,
                deps_fingerprint    TEXT,
                info_json           TEXT NOT NULL,
                updated_at          TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_workspaces_state ON workspaces(state);

            CREATE TABLE IF NOT EXISTS pinned_gc_roots (
                pin_id              TEXT PRIMARY KEY,
                delta_id            TEXT NOT NULL,
                owner_pid           INTEGER NOT NULL,
                reason              TEXT NOT NULL,
                created_at          TEXT NOT NULL
            );
            "#,
        )
    }

    pub fn vepo_dir(&self) -> &Path {
        &self.root
    }

    pub fn cas(&self) -> &CasStore {
        &self.cas
    }

    /// Acquire the shared repo-wide publication lock (`LOCK_SH` on `<repo>/.vepo/gc.lock`).
    ///
    /// Multiple concurrent publishers may hold this lock simultaneously; GC blocks until all
    /// active publication guards are dropped.
    pub fn acquire_pub_lock(&self) -> Result<GcGuard, StoreError> {
        GcGuard::acquire(&self.root, false)
    }

    /// Acquire the exclusive repo-wide GC lock (`LOCK_EX` on `<repo>/.vepo/gc.lock`).
    ///
    /// Serializes garbage collection against all concurrent delta/blob publications.
    pub fn acquire_gc_lock(&self) -> Result<GcGuard, StoreError> {
        GcGuard::acquire(&self.root, true)
    }

    pub fn put_blob(&self, data: &[u8]) -> Result<BlobId, StoreError> {
        Ok(self.cas.put(data)?)
    }

    pub fn get_blob(&self, id: &BlobId) -> Result<Vec<u8>, StoreError> {
        Ok(self.cas.get(id)?)
    }

    pub fn put_delta(&self, delta: &Delta) -> Result<DeltaId, StoreError> {
        self.persist_delta(delta, None)
    }

    /// Store the Delta and claim a previously absent name, or roll back both.
    pub fn put_delta_and_create_ref(
        &self,
        delta: &Delta,
        name: &str,
    ) -> Result<DeltaId, StoreError> {
        self.persist_delta(delta, Some((name, RefCondition::Absent)))
    }

    pub fn put_delta_and_cas_ref(
        &self,
        delta: &Delta,
        ref_name: &str,
        expected_old: &DeltaId,
    ) -> Result<DeltaId, StoreError> {
        self.persist_delta(delta, Some((ref_name, RefCondition::Matches(expected_old))))
    }

    pub fn put_delta_and_set_ref(
        &self,
        delta: &Delta,
        ref_name: &str,
    ) -> Result<DeltaId, StoreError> {
        self.persist_delta(delta, Some((ref_name, RefCondition::Any)))
    }

    fn persist_delta(
        &self,
        delta: &Delta,
        binding: Option<(&str, RefCondition<'_>)>,
    ) -> Result<DeltaId, StoreError> {
        let _pub_guard = self.acquire_pub_lock()?;
        let encoded = self.encode_delta(delta)?;
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        Self::insert_delta(&tx, delta, encoded)?;
        if let Some((name, condition)) = binding {
            Self::write_ref(&tx, name, &delta.id, condition)?;
        }
        tx.commit()?;
        Ok(delta.id.clone())
    }

    // Keep serialization and compression outside the SQLite writer transaction.
    fn encode_delta(&self, delta: &Delta) -> Result<EncodedDelta, StoreError> {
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
        let ops_val = encode_json_col(ops_json);
        let conflicts_val = encode_json_col(conflicts_json);
        let prov_json = encode_stored_provenance(&delta.provenance)?;
        let created_at = delta.provenance.created_at.to_rfc3339();

        Ok(EncodedDelta {
            base_json,
            ops_val,
            conflicts_val,
            prov_json,
            created_at,
        })
    }

    /// True when the Delta and every parent edge were newly inserted.
    fn insert_delta(
        tx: &Transaction<'_>,
        delta: &Delta,
        encoded: EncodedDelta,
    ) -> Result<bool, StoreError> {
        let EncodedDelta {
            base_json,
            ops_val,
            conflicts_val,
            prov_json,
            created_at,
        } = encoded;
        let mut inserted = tx.execute(
            "INSERT OR IGNORE INTO deltas (id, base_json, ops_json, conflicts_json, prov_json, created_at)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6)",
            params![
                delta.id.as_str(),
                base_json,
                ops_val,
                conflicts_val,
                prov_json,
                created_at
            ],
        )? == 1;

        for (ord, parent) in delta.parents.iter().enumerate() {
            inserted &= tx.execute(
                "INSERT OR IGNORE INTO delta_parents (delta_id, parent_id, ord) VALUES (?1, ?2, ?3)",
                params![delta.id.as_str(), parent.as_str(), ord as i64],
            )? == 1;
        }
        Ok(inserted)
    }

    /// BEGIN IMMEDIATE serializes writers before the read. A failed condition
    /// or history insert rolls back the caller's Delta and parent rows too.
    fn write_ref(
        tx: &Transaction<'_>,
        name: &str,
        new_id: &DeltaId,
        condition: RefCondition<'_>,
    ) -> Result<(), StoreError> {
        let old: Option<String> = tx
            .query_row("SELECT delta_id FROM refs WHERE name = ?1", [name], |r| {
                r.get(0)
            })
            .optional()?;
        let action = match condition {
            RefCondition::Absent if old.is_some() => {
                return Err(StoreError::RefExists(name.into()))
            }
            RefCondition::Matches(expected) => {
                if old.as_deref() != Some(expected.as_str()) {
                    return Err(StoreError::ConcurrentUpdate {
                        name: name.into(),
                        expected: expected.0.clone(),
                        actual: old.unwrap_or_else(|| "<missing>".into()),
                    });
                }
                "update"
            }
            RefCondition::Any if old.is_some() => "set",
            _ => "create",
        };
        let now = chrono::Utc::now().to_rfc3339();
        let count = if old.is_some() {
            tx.execute(
                "UPDATE refs SET delta_id = ?2, updated_at = ?3 WHERE name = ?1",
                params![name, new_id.as_str(), now],
            )?
        } else {
            tx.execute(
                "INSERT INTO refs (name, delta_id, updated_at) VALUES (?1, ?2, ?3)",
                params![name, new_id.as_str(), now],
            )?
        };
        if count != 1 {
            return Err(rusqlite::Error::StatementChangedRows(count).into());
        }
        let count = tx.execute(
            "INSERT INTO op_log (timestamp, action, ref_name, old_delta_id, new_delta_id)
             VALUES (?1, ?2, ?3, ?4, ?5)",
            params![now, action, name, old, new_id.as_str()],
        )?;
        if count != 1 {
            return Err(rusqlite::Error::StatementChangedRows(count).into());
        }
        // A new write starts a new line of history: what was rewound or undone before it can
        // no longer be redone. `rewind`, `undo` and `redo` move refs through `move_ref_in_history`.
        if old.as_deref() != Some(new_id.as_str()) {
            tx.execute("DELETE FROM ref_redo_stack WHERE ref_name = ?1", [name])?;
        }
        Ok(())
    }

    /// Move an existing ref from `expected` to `new_id` for `rewind`/`redo`, recording `action`
    /// in the op log and leaving the redo stack to the caller.
    fn move_ref_in_history(
        tx: &Transaction<'_>,
        name: &str,
        expected: &DeltaId,
        new_id: &DeltaId,
        action: &str,
    ) -> Result<(), StoreError> {
        let now = chrono::Utc::now().to_rfc3339();
        let moved = tx.execute(
            "UPDATE refs SET delta_id = ?3, updated_at = ?4 WHERE name = ?1 AND delta_id = ?2",
            params![name, expected.as_str(), new_id.as_str(), now],
        )?;
        if moved != 1 {
            let actual: Option<String> = tx
                .query_row("SELECT delta_id FROM refs WHERE name = ?1", [name], |r| {
                    r.get(0)
                })
                .optional()?;
            return Err(StoreError::ConcurrentUpdate {
                name: name.into(),
                expected: expected.0.clone(),
                actual: actual.unwrap_or_else(|| "<missing>".into()),
            });
        }
        tx.execute(
            "INSERT INTO op_log (timestamp, action, ref_name, old_delta_id, new_delta_id)
             VALUES (?1, ?2, ?3, ?4, ?5)",
            params![now, action, name, expected.as_str(), new_id.as_str()],
        )?;
        Ok(())
    }

    /// The ID a ref-moving command acts on. A Delta ID or prefix is refused as
    /// `IMMUTABLE_TARGET` (naming `action`) instead of becoming a new ref of that name.
    pub fn require_ref(&self, name: &str, action: &'static str) -> Result<DeltaId, StoreError> {
        if let Some(id) = self.get_ref_id(name)? {
            return Ok(id);
        }
        let delta = self.resolve(name)?;
        Err(StoreError::ImmutableTarget {
            given: name.into(),
            id: delta.id.short().into(),
            action,
        })
    }

    fn bind_ref(
        &self,
        name: &str,
        id: &DeltaId,
        condition: RefCondition<'_>,
    ) -> Result<(), StoreError> {
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        Self::write_ref(&tx, name, id, condition)?;
        tx.commit()?;
        Ok(())
    }

    /// Serialize the final external publication against local ref changes.
    /// The callback must not request a second write transaction on this store.
    pub fn while_ref_matches<T>(
        &self,
        name: &str,
        id: &DeltaId,
        publish: impl FnOnce() -> T,
    ) -> Result<T, StoreError> {
        self.while_refs_match(&[(name, id)], publish)
    }

    /// Check every selected ref in one writer transaction and exclude ref
    /// changes until external publication returns. Run verification before
    /// entering this guard. The callback must not write to this store.
    pub fn while_refs_match<T>(
        &self,
        expected: &[(&str, &DeltaId)],
        publish: impl FnOnce() -> T,
    ) -> Result<T, StoreError> {
        if expected.is_empty() {
            return Err(StoreError::Refused(
                "publication requires at least one pinned ref".into(),
            ));
        }
        let _guard = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        for &(name, id) in expected {
            let current = self.get_ref_id(name)?;
            if current.as_ref() != Some(id) {
                return Err(StoreError::ConcurrentUpdate {
                    name: name.into(),
                    expected: id.0.clone(),
                    actual: current.map_or_else(|| "<missing>".into(), |v| v.0),
                });
            }
        }
        Ok(publish())
    }

    pub fn cas_ref(
        &self,
        name: &str,
        expected_old: &DeltaId,
        new_id: &DeltaId,
    ) -> Result<(), StoreError> {
        self.bind_ref(name, new_id, RefCondition::Matches(expected_old))
    }

    pub fn set_ref(&self, name: &str, delta_id: &DeltaId) -> Result<(), StoreError> {
        self.bind_ref(name, delta_id, RefCondition::Any)
    }

    /// Bind an existing immutable ID without ever replacing another writer.
    pub fn create_ref(&self, name: &str, delta_id: &DeltaId) -> Result<(), StoreError> {
        self.bind_ref(name, delta_id, RefCondition::Absent)
    }

    /// User-facing creation is exclusive unless the caller explicitly forces replacement.
    pub fn create_root_delta(
        &self,
        name: &str,
        base: BaseRef,
        ops: Vec<DeltaOp>,
        provenance: Provenance,
        force: bool,
    ) -> Result<Delta, StoreError> {
        let delta = Delta::new(vec![], base, ops, vec![], provenance);
        if force {
            self.put_delta_and_set_ref(&delta, name)?;
        } else {
            self.put_delta_and_create_ref(&delta, name)?;
        }
        Ok(delta)
    }

    /// Persist a Delta, unconditionally replacing the named ref if supplied.
    pub fn create_delta(
        &self,
        name: Option<&str>,
        parents: Vec<DeltaId>,
        base: BaseRef,
        ops: Vec<DeltaOp>,
        provenance: Provenance,
    ) -> Result<Delta, StoreError> {
        let _pub_guard = self.acquire_pub_lock()?;
        let delta = Delta::new(parents, base, ops, Vec::new(), provenance);
        if let Some(ref_name) = name {
            self.put_delta_and_set_ref(&delta, ref_name)?;
        } else {
            self.put_delta(&delta)?;
        }
        Ok(delta)
    }

    /// Legacy unconditional binding. Callers that require a new name use fork_with_force.
    pub fn fork(&self, from_ref_or_id: &str, new_name: &str) -> Result<Delta, StoreError> {
        self.fork_with_force(from_ref_or_id, new_name, true)
    }

    pub fn fork_with_force(
        &self,
        from_ref_or_id: &str,
        new_name: &str,
        force: bool,
    ) -> Result<Delta, StoreError> {
        let _pub_guard = self.acquire_pub_lock()?;
        let existing = self.resolve(from_ref_or_id)?;
        if force {
            self.set_ref(new_name, &existing.id)?;
        } else {
            self.create_ref(new_name, &existing.id)?;
        }
        Ok(existing)
    }

    /// Create all destinations at one resolved revision or leave every ref
    /// and its history unchanged. A full ID must identify that exact source
    /// even in a store with legacy hex-named refs.
    pub fn fork_many(
        &self,
        from: &str,
        names: &[String],
        expected: Option<&DeltaId>,
    ) -> Result<Delta, StoreError> {
        Self::validate_destinations(names.iter())?;
        let _publication = self.acquire_pub_lock()?;
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        let source = self.fork_source(from, expected)?;
        for name in names {
            Self::write_ref(&tx, name, &source.id, RefCondition::Absent)?;
        }
        tx.commit()?;
        Ok(source)
    }

    /// Publish independently prepared children as one guarded fork. The caller
    /// retains staged blobs until this transaction has made every child reachable.
    pub fn put_variants(
        &self,
        from: &str,
        expected: &DeltaId,
        variants: &[(String, Delta)],
    ) -> Result<(), StoreError> {
        Self::validate_destinations(variants.iter().map(|(name, _)| name))?;
        let _publication = self.acquire_pub_lock()?;
        let mut encoded = Vec::with_capacity(variants.len());
        for (_, child) in variants {
            if child.id
                != Delta::compute_id(
                    &child.parents,
                    &child.base,
                    &child.ops,
                    &child.conflicts,
                    &child.provenance,
                )
            {
                return Err(StoreError::Refused(
                    "variant content does not match its ID".into(),
                ));
            }
            encoded.push(self.encode_delta(child)?);
        }

        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        let source = self.fork_source(from, Some(expected))?;
        for ((name, child), row) in variants.iter().zip(encoded) {
            if child.parents.as_slice() != std::slice::from_ref(&source.id)
                || child.base != source.base
            {
                return Err(StoreError::Refused(format!(
                    "variant {name} must be a direct child of the source on the same base"
                )));
            }
            // OR IGNORE can mean a previously stored child or a skipped write.
            // In the latter case never publish an absent or incomplete revision.
            if !Self::insert_delta(&tx, child, row)? && self.get_delta(&child.id)? != *child {
                return Err(StoreError::Refused(format!(
                    "incomplete stored variant {name}"
                )));
            }
            Self::write_ref(&tx, name, &child.id, RefCondition::Absent)?;
        }
        tx.commit()?;
        Ok(())
    }

    fn validate_destinations<'a>(
        names: impl ExactSizeIterator<Item = &'a String>,
    ) -> Result<(), StoreError> {
        if names.len() == 0 {
            return Err(StoreError::Refused(
                "fork requires at least one destination".into(),
            ));
        }
        let mut seen = std::collections::HashSet::with_capacity(names.len());
        for name in names {
            crate::validate_ref_name(name)
                .map_err(|why| StoreError::Refused(format!("invalid delta name: {why}")))?;
            if !seen.insert(name) {
                return Err(StoreError::Refused(format!(
                    "duplicate fork destination: {name}"
                )));
            }
        }

        Ok(())
    }

    // Resolve after BEGIN IMMEDIATE so the source cannot move before publication.
    fn fork_source(&self, from: &str, expected: Option<&DeltaId>) -> Result<Delta, StoreError> {
        let source = self.resolve(from)?;
        if from.len() == crate::DELTA_ID_LEN
            && from.bytes().all(|b| b.is_ascii_hexdigit())
            && !source.id.as_str().eq_ignore_ascii_case(from)
        {
            return Err(StoreError::Refused(format!(
                "a Delta ref shadows immutable input ID {from}"
            )));
        }
        if let Some(id) = expected {
            if source.id != *id {
                return Err(StoreError::ConcurrentUpdate {
                    name: from.into(),
                    expected: id.0.clone(),
                    actual: source.id.0,
                });
            }
        }
        Ok(source)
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
                self.conn
                    .execute("DELETE FROM ref_redo_stack WHERE ref_name = ?1", [name])?;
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

    /// Conditionally delete `name` only if it currently points to `expected_id`.
    ///
    /// Executes inside a single `BEGIN IMMEDIATE` transaction so a concurrent ref advance
    /// cannot be lost between inspecting the ref and deleting it. Returns `Ok(true)` if
    /// deleted, or `Ok(false)` without modifying `refs` or `op_log` if the ref moved or
    /// was already absent.
    pub fn delete_ref_if_matches(
        &self,
        name: &str,
        expected_id: &DeltaId,
    ) -> Result<bool, StoreError> {
        let now = chrono::Utc::now().to_rfc3339();
        self.conn.execute_batch("BEGIN IMMEDIATE")?;
        let res: Result<bool, StoreError> = (|| {
            let current_id: Option<String> = self
                .conn
                .query_row(
                    "SELECT delta_id FROM refs WHERE name = ?1",
                    params![name],
                    |r| r.get(0),
                )
                .optional()?;
            if current_id.as_deref() != Some(expected_id.as_str()) {
                return Ok(false);
            }
            let rows = self.conn.execute(
                "DELETE FROM refs WHERE name = ?1 AND delta_id = ?2",
                params![name, expected_id.as_str()],
            )?;
            if rows > 0 {
                self.conn.execute(
                    "INSERT INTO op_log (timestamp, action, ref_name, old_delta_id, new_delta_id)
                     VALUES (?1, 'delete', ?2, ?3, NULL)",
                    params![now, name, expected_id.as_str()],
                )?;
                self.conn
                    .execute("DELETE FROM ref_redo_stack WHERE ref_name = ?1", [name])?;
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
            // `redo` returns the ref to where this undo found it. An undo that deletes the ref
            // leaves nothing to redo onto.
            match (&current, &entry.old_delta_id) {
                (Some(cur), Some(old)) if cur != old => {
                    self.conn.execute(
                        "INSERT INTO ref_redo_stack (ref_name, delta_id, created_at) VALUES (?1, ?2, ?3)",
                        params![entry.ref_name, cur, now],
                    )?;
                }
                (_, None) => {
                    self.conn.execute(
                        "DELETE FROM ref_redo_stack WHERE ref_name = ?1",
                        params![entry.ref_name],
                    )?;
                }
                _ => {}
            }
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

    /// Resolve exact names together without scanning unrelated refs or decoding
    /// Delta payloads. Missing names are omitted. This does not pin against GC.
    pub fn selected_ref_ids<'a>(
        &self,
        names: impl IntoIterator<Item = &'a str>,
    ) -> Result<std::collections::BTreeMap<&'a str, DeltaId>, StoreError> {
        let snapshot = self.conn.unchecked_transaction()?;
        let mut stmt = snapshot.prepare_cached("SELECT delta_id FROM refs WHERE name = ?1")?;
        let mut out = std::collections::BTreeMap::new();
        for name in names {
            if let Some(id) = stmt.query_row([name], |row| row.get(0)).optional()? {
                out.insert(name, HashId(id));
            }
        }
        drop(stmt);
        snapshot.commit()?;
        Ok(out)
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

    /// Every named ref with the counts a listing prints, in name order.
    ///
    /// One statement covers all refs. Only the `path` of each op and conflict is deserialised,
    /// so the cost per ref no longer includes rebuilding every op payload the way
    /// `get_delta` does. A Delta stored as an incremental patch still needs the rows of its
    /// chain (fewer than `OPS_CHECKPOINT_INTERVAL`), one primary-key lookup each because the
    /// link to the previous row is inside the possibly compressed payload. A row that several
    /// refs' chains pass through is read once.
    ///
    /// The counts equal `get_delta(id)?.ops.len()` and `.conflicts.len()`. A ref whose Delta
    /// cannot be summarised carries its own error, so callers can stop at it or skip it as they
    /// did with `get_delta`.
    pub fn list_ref_summaries(&self) -> Result<Vec<RefSummary>, StoreError> {
        self.list_ref_summaries_with_cache(None)
    }

    pub fn list_ref_summaries_with_cache(
        &self,
        mut cache: Option<&mut InventoryCache>,
    ) -> Result<Vec<RefSummary>, StoreError> {
        let mut stmt = self.conn.prepare(
            "SELECT r.name, r.delta_id, d.base_json, d.ops_json, d.conflicts_json
             FROM refs r LEFT JOIN deltas d ON d.id = r.delta_id
             ORDER BY r.name ASC",
        )?;
        let mut rows = stmt.query([])?;
        let mut chain_rows = std::collections::HashMap::<String, std::rc::Rc<OpCounts>>::new();
        let mut ops_col = SummaryColumn::default();
        let mut conflicts_col = SummaryColumn::default();
        let mut ancestor_col = SummaryColumn::default();
        // Keep only an index into the output for each successful Delta. A unique
        // revision needs no extra BaseRef copy, and aliases skip decompression.
        let mut first = std::collections::HashMap::<String, usize>::new();
        let mut out = Vec::<RefSummary>::new();
        while let Some(row) = rows.next()? {
            let name: String = row.get(0)?;
            let id = HashId(row.get::<_, String>(1)?);
            if let Some(summary) = first
                .get(id.as_str())
                .and_then(|&i| out[i].summary.as_ref().ok())
            {
                out.push(RefSummary {
                    name,
                    id,
                    summary: Ok(summary.clone()),
                });
                continue;
            }
            let summary = match row.get::<_, Option<String>>(2)? {
                None => Err(StoreError::NotFound(id.0.clone())),
                Some(base_json) => (|| {
                    // An earlier patch may have read this row in the same snapshot.
                    // Reuse its parsed operations, but validate them as a direct
                    // revision since the patch may have masked invalid paths.
                    let ops = match chain_rows.get(id.as_str()) {
                        Some(counts) => InventoryOps::Parsed(counts.clone()),
                        None => ops_col.ops(row, 3, cache.as_deref_mut())?,
                    };
                    let conflicts = conflicts_col.get(row, 4)?;
                    Ok(DeltaSummary {
                        base: serde_json::from_str(&base_json)?,
                        ops: self.count_ops(
                            &id,
                            ops,
                            &mut chain_rows,
                            &mut ancestor_col,
                            cache.as_deref_mut(),
                        )?,
                        conflicts: serde_json::from_str::<Vec<PathOnly>>(conflicts)?
                            .iter()
                            .filter(|c| !is_slot_marker_path(&c.path))
                            .count(),
                    })
                })(),
            };
            if summary.is_ok() {
                first.insert(id.0.clone(), out.len());
            }
            out.push(RefSummary { name, id, summary });
        }
        Ok(out)
    }

    /// `decode_ops_json(ops_json)` followed by `strip_slot_markers`, keeping only how many ops
    /// each path has. `chain_rows` holds the rows of the patch chains walked so far: lines of
    /// work forked from one another share most of theirs, so each row is read once per listing.
    fn count_ops(
        &self,
        id: &DeltaId,
        ops: InventoryOps<'_>,
        chain_rows: &mut std::collections::HashMap<String, std::rc::Rc<OpCounts>>,
        ancestor_col: &mut SummaryColumn,
        mut cache: Option<&mut InventoryCache>,
    ) -> Result<usize, StoreError> {
        // A direct full row never enters the chain cache. Validate in the
        // same order whether the path list was just decoded or already cached.
        let count_full = |paths: &[PathOnly]| -> Result<usize, StoreError> {
            let mut count = 0;
            for op in paths {
                validate_rel_path(&op.path)?;
                count += usize::from(!is_slot_marker_path(&op.path));
            }
            Ok(count)
        };
        if let InventoryOps::Json(ops_json) = &ops {
            if !ops_json.starts_with('{') {
                return count_full(&serde_json::from_str::<Vec<PathOnly>>(ops_json)?);
            }
        }
        if let InventoryOps::Parsed(counts) = &ops {
            if let OpCounts::Full(paths) = counts.as_ref() {
                return count_full(paths);
            }
        }
        let mut row = match chain_rows.get(id.as_str()) {
            Some(row) => row.clone(),
            None => {
                let row = ops.parse()?;
                chain_rows.insert(id.0.clone(), row.clone());
                row
            }
        };
        let mut patches = Vec::new();
        let mut seen = std::collections::HashSet::new();
        let end = loop {
            let base = match &*row {
                OpCounts::Full(end) => break end,
                OpCounts::Patch { base, .. } => base,
            };
            visit_patch_base(&mut seen, base)?;
            let next = match chain_rows.get(base) {
                Some(next) => next.clone(),
                None => {
                    let mut stmt = self
                        .conn
                        .prepare_cached("SELECT ops_json FROM deltas WHERE id = ?1")?;
                    let mut rows = stmt.query(params![base])?;
                    let stored = rows
                        .next()?
                        .ok_or_else(|| StoreError::NotFound(base.clone()))?;
                    let next = ancestor_col.ops(stored, 0, cache.as_deref_mut())?.parse()?;
                    chain_rows.insert(base.clone(), next.clone());
                    next
                }
            };
            patches.push(std::mem::replace(&mut row, next));
        };
        // Newest patch first: the first patch to name a path decides it, and within a patch a
        // path that is both set and deleted is set.
        let mut decided: std::collections::HashMap<&str, usize> = std::collections::HashMap::new();
        for patch in &patches {
            if let OpCounts::Patch { set, del, .. } = &**patch {
                for (path, n) in set {
                    decided.entry(path).or_insert(*n);
                }
                for path in del {
                    decided.entry(path).or_insert(0);
                }
            }
        }
        let undecided = end
            .iter()
            .filter(|op| !decided.contains_key(op.path.as_str()))
            .map(|op| (op.path.as_str(), 1));
        let mut count = 0;
        for (path, n) in decided.iter().map(|(p, n)| (*p, *n)).chain(undecided) {
            if n > 0 {
                validate_rel_path(path)?;
            }
            if !is_slot_marker_path(path) {
                count += n;
            }
        }
        Ok(count)
    }

    /// Single-query fast path to load a Delta by exact ref name (JOINs `refs` + `deltas`).
    pub fn resolve_ref_delta(&self, name: &str) -> Result<Option<Delta>, StoreError> {
        let row: Option<(String, String, String, String, String, Option<String>)> = self
            .conn
            .prepare_cached(
                "SELECT d.id, d.base_json, d.ops_json, d.conflicts_json, d.prov_json,
                        (SELECT group_concat(parent_id, ',' ORDER BY ord ASC)
                         FROM delta_parents WHERE delta_id = d.id)
                 FROM refs r
                 JOIN deltas d ON d.id = r.delta_id
                 WHERE r.name = ?1",
            )?
            .query_row(params![name], |r| {
                Ok((
                    r.get(0)?,
                    r.get(1)?,
                    get_json_col(r, 2)?,
                    get_json_col(r, 3)?,
                    r.get(4)?,
                    r.get(5)?,
                ))
            })
            .optional()?;
        let Some((id_str, base_json, ops_json, conflicts_json, prov_json, parents_csv)) = row
        else {
            return Ok(None);
        };
        self.hydrate_delta(
            HashId(id_str),
            &base_json,
            &ops_json,
            &conflicts_json,
            &prov_json,
            parents_csv.as_deref(),
        )
        .map(Some)
    }

    /// Resolve a ref name, a full Delta ID, or a unique Delta ID prefix of at least
    /// [`MIN_DELTA_ID_PREFIX_LEN`](crate::interface::MIN_DELTA_ID_PREFIX_LEN) hex digits.
    ///
    /// An exact ref name always wins. A prefix matching several Deltas is
    /// [`StoreError::AmbiguousPrefix`], never `NotFound`; anything else that names nothing is
    /// `NotFound`, which callers may take as leave to try a Git revision.
    pub fn resolve(&self, name_or_id: &str) -> Result<Delta, StoreError> {
        use crate::interface::{DELTA_ID_LEN, MIN_DELTA_ID_PREFIX_LEN};
        if name_or_id.is_empty() {
            return Err(StoreError::NotFound("<empty>".to_string()));
        }
        // 1. Exact ref name (single JOIN query)
        if let Some(delta) = self.resolve_ref_delta(name_or_id)? {
            return Ok(delta);
        }

        // 2. Exact Delta ID or unique prefix. IDs are lowercase hex, so every ID with this
        //    prefix sorts in [prefix, prefix + 'g').
        if name_or_id.len() > DELTA_ID_LEN || !name_or_id.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Err(StoreError::NotFound(name_or_id.to_string()));
        }
        let prefix = name_or_id.to_ascii_lowercase();
        let mut stmt = self.conn.prepare(
            "SELECT id FROM deltas WHERE id >= ?1 AND id < ?1 || 'g' ORDER BY id LIMIT 3",
        )?;
        let mut ids: Vec<String> = stmt
            .query_map(params![prefix], |row| row.get(0))?
            .collect::<Result<Vec<_>, _>>()?;
        if ids.is_empty() {
            return Err(StoreError::NotFound(name_or_id.to_string()));
        }
        if prefix.len() < MIN_DELTA_ID_PREFIX_LEN {
            return Err(StoreError::NotFound(format!(
                "{name_or_id} (a Delta ID prefix needs at least {MIN_DELTA_ID_PREFIX_LEN} hex digits)"
            )));
        }
        if ids.len() == 1 {
            return self.get_delta(&HashId(ids.remove(0)));
        }
        let count: i64 = self.conn.query_row(
            "SELECT count(*) FROM deltas WHERE id >= ?1 AND id < ?1 || 'g'",
            params![prefix],
            |row| row.get(0),
        )?;
        // Show enough of each candidate to tell them apart from the prefix that was typed.
        let shown = (prefix.len() + 4).clamp(12, DELTA_ID_LEN);
        let mut candidates = ids
            .iter()
            .map(|id| &id[..shown.min(id.len())])
            .collect::<Vec<_>>()
            .join(", ");
        if count as usize > ids.len() {
            candidates.push_str(", ...");
        }
        Err(StoreError::AmbiguousPrefix {
            prefix: name_or_id.to_string(),
            count: count as usize,
            candidates,
        })
    }

    pub fn get_delta(&self, id: &DeltaId) -> Result<Delta, StoreError> {
        let row: Option<(String, String, String, String, Option<String>)> = self
            .conn
            .prepare_cached(
                "SELECT base_json, ops_json, conflicts_json, prov_json,
                        (SELECT group_concat(parent_id, ',' ORDER BY ord ASC)
                         FROM delta_parents WHERE delta_id = deltas.id)
                 FROM deltas WHERE id = ?1",
            )?
            .query_row(params![id.as_str()], |r| {
                Ok((
                    r.get(0)?,
                    get_json_col(r, 1)?,
                    get_json_col(r, 2)?,
                    r.get(3)?,
                    r.get(4)?,
                ))
            })
            .optional()?;

        let (base_json, ops_json, conflicts_json, prov_json, parents_csv) =
            row.ok_or_else(|| StoreError::NotFound(id.0.clone()))?;

        self.hydrate_delta(
            id.clone(),
            &base_json,
            &ops_json,
            &conflicts_json,
            &prov_json,
            parents_csv.as_deref(),
        )
    }

    fn hydrate_delta(
        &self,
        id: DeltaId,
        base_json: &str,
        ops_json: &str,
        conflicts_json: &str,
        prov_json: &str,
        parents_csv: Option<&str>,
    ) -> Result<Delta, StoreError> {
        let parents: Vec<DeltaId> = match parents_csv {
            Some(csv) if !csv.is_empty() => csv
                .split(',')
                .filter(|s| !s.is_empty())
                .map(|s| HashId(s.to_string()))
                .collect(),
            _ => Vec::new(),
        };

        let ops: Vec<DeltaOp> = self.decode_ops_json(ops_json)?;
        for op in &ops {
            validate_rel_path(&op.path)?;
        }

        let mut delta = Delta {
            id,
            parents,
            base: serde_json::from_str(base_json)?,
            ops,
            conflicts: serde_json::from_str(conflicts_json)?,
            provenance: serde_json::from_str(prov_json)?,
        };
        // Read-side only: the stored row keeps any old marker op, readers never see it.
        delta.strip_slot_markers();
        Ok(delta)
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
                |r| get_json_col(r, 0),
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
        let depth = parent_depth.checked_add(1)?;
        if depth >= OPS_CHECKPOINT_INTERVAL {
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
            depth,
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
        let mut seen = std::collections::HashSet::new();
        let mut cur_json = ops_json.to_string();
        let base_ops: Vec<DeltaOp> = loop {
            if !cur_json.starts_with('{') {
                break serde_json::from_str(&cur_json)?;
            }
            let patch: IncrementalOpsPatch = serde_json::from_str(&cur_json)?;
            visit_patch_base(&mut seen, &patch.base)?;
            cur_json = self
                .conn
                .query_row(
                    "SELECT ops_json FROM deltas WHERE id = ?1",
                    params![patch.base],
                    |r| get_json_col(r, 0),
                )
                .optional()?
                .ok_or_else(|| StoreError::NotFound(patch.base.clone()))?;
            patches.push(patch);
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
    ///
    /// `ref_name` must be an existing ref: a Delta ID is `IMMUTABLE_TARGET`, not a new ref named
    /// after the ID. Asking for more steps than the ref has ancestors is refused without moving
    /// it. The move is atomic with the read of the ref, and the previous head is pushed onto the
    /// redo stack so [`redo_op`](Self::redo_op) can return to it.
    pub fn rewind(&self, ref_name: &str, steps: usize) -> Result<Delta, StoreError> {
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        let head = self.require_ref(ref_name, "rewind")?;
        let mut cur_id = head.clone();
        let mut walked = 0;
        {
            let mut stmt = tx.prepare(
                "SELECT parent_id FROM delta_parents WHERE delta_id = ?1 AND ord = 0 LIMIT 1",
            )?;
            while walked < steps {
                let next: Option<String> = stmt
                    .query_row(params![cur_id.as_str()], |row| row.get(0))
                    .optional()?;
                match next {
                    Some(pid) => cur_id = HashId(pid),
                    None => break,
                }
                walked += 1;
            }
        }
        if walked < steps {
            let earlier = match walked {
                0 => "it is already at its root".to_string(),
                1 => format!("only 1 earlier revision exists (root {})", cur_id.short()),
                n => format!("only {n} earlier revisions exist (root {})", cur_id.short()),
            };
            return Err(StoreError::Refused(format!(
                "cannot rewind `{ref_name}` by {steps}: {earlier}; nothing changed"
            )));
        }
        let target = self.get_delta(&cur_id)?;
        if target.id != head {
            Self::move_ref_in_history(&tx, ref_name, &head, &target.id, "rewind")?;
            tx.execute(
                "INSERT INTO ref_redo_stack (ref_name, delta_id, created_at) VALUES (?1, ?2, ?3)",
                params![ref_name, head.as_str(), chrono::Utc::now().to_rfc3339()],
            )?;
        }
        tx.commit()?;
        Ok(target)
    }

    /// Unrecord (drop) a specific operation by `(path, key)` from a Delta, creating a new child Delta.
    ///
    /// Refused, writing nothing, when the Delta has no such operation. When `update_ref` already
    /// points at the Delta being edited it moves only if it still does.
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
        if remaining.len() == current.ops.len() {
            return Err(StoreError::Refused(format!(
                "no operation `{path}::{key}` in `{ref_or_id}` ({}, {} ops); nothing changed",
                current.id.short(),
                current.ops.len()
            )));
        }
        let next = Delta::new(
            vec![current.id.clone()],
            current.base.clone(),
            remaining,
            current.conflicts.clone(),
            Provenance::new("vepo", format!("unrecord {path}::{key}")),
        );
        match update_ref {
            Some(r) if r == ref_or_id => {
                self.put_delta_and_cas_ref(&next, r, &current.id)?;
            }
            Some(r) if self.get_ref_id(r)?.as_ref() == Some(&current.id) => {
                self.put_delta_and_cas_ref(&next, r, &current.id)?;
            }
            Some(r) => {
                self.put_delta_and_set_ref(&next, r)?;
            }
            None => {
                self.put_delta(&next)?;
            }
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

    /// Persist the low-level algebra result. Callers publishing user edits
    /// should use vepo_direct::compose_resolved for projection and path checks.
    pub fn compose(
        &self,
        refs_or_ids: &[&str],
        output_ref: Option<&str>,
        author: &str,
    ) -> Result<Delta, StoreError> {
        let _publication = self.acquire_pub_lock()?;
        let inputs = self.pin_inputs(refs_or_ids)?;
        self.compose_pinned(&inputs, output_ref, author, refs_or_ids)
    }

    pub fn retain_input(&self, name: &str) -> Result<(Delta, ReadPins<'_>), StoreError> {
        let (mut inputs, pins) = self.retain_inputs(&[name])?;
        Ok((inputs.pop().expect("one input"), pins))
    }

    /// Resolve and retain in one publication window. Only the operation's own
    /// lock survives into command execution.
    pub fn retain_inputs(&self, names: &[&str]) -> Result<(Vec<Delta>, ReadPins<'_>), StoreError> {
        let _publication = self.acquire_pub_lock()?;
        let inputs = self.pin_inputs(names)?;
        let pins = self.retain_ids(inputs.iter().map(|d| &d.id))?;
        Ok((inputs, pins))
    }

    /// Register exact, already loaded roots under the caller's publication lock.
    fn retain_ids<'a>(
        &self,
        ids: impl ExactSizeIterator<Item = &'a DeltaId>,
    ) -> Result<ReadPins<'_>, StoreError> {
        let group = format!("gc-read-{}", crate::events::new_op_id());
        let owner = fs::File::create_new(self.root.join(&group))?;
        owner.lock()?;
        let pins = ReadPins {
            store: self,
            group,
            _owner: owner,
        };
        // Register the group in one WAL commit. Declare the transaction after
        // the owner so a failed registration rolls back before ReadPins::drop.
        let batch = (ids.len() > 1)
            .then(|| self.conn.unchecked_transaction())
            .transpose()?;
        for id in ids {
            pins.keep_id(id)?;
        }
        if let Some(tx) = batch {
            tx.commit()?;
        }
        Ok(pins)
    }

    /// Atomically classify the completed diagnostic against its original
    /// selection. History only, never a verification or a GC root. Store no
    /// command, output bytes, or draft capability in the bounded journal.
    pub fn record_diagnostic(
        &self,
        target: &str,
        expected: &DeltaId,
        draft_token: Option<&str>,
        metadata: &impl Serialize,
    ) -> Result<bool, StoreError> {
        let data = serde_json::to_string(metadata)?;
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        let current = if let Some(token) = draft_token {
            tx.query_row(
                "SELECT EXISTS(SELECT 1 FROM draft_heads WHERE name=?1 AND token=?2 AND base=?3)",
                params![target, token, expected.as_str()],
                |row| row.get::<_, bool>(0),
            )?
        } else {
            match self.resolve(target) {
                Ok(delta) => delta.id == *expected,
                Err(StoreError::NotFound(_)) => false,
                Err(e) => return Err(e),
            }
        };
        tx.execute_batch(
            "CREATE TABLE IF NOT EXISTS virtual_diagnostics(
            id INTEGER PRIMARY KEY, recorded_at TEXT DEFAULT CURRENT_TIMESTAMP,
            delta_id TEXT NOT NULL, current_at_exit INTEGER NOT NULL, metadata TEXT NOT NULL
        )",
        )?;
        tx.execute(
            "INSERT INTO virtual_diagnostics(delta_id,current_at_exit,metadata) VALUES(?1,?2,?3)",
            params![expected.as_str(), current, data],
        )?;
        tx.execute(
            "DELETE FROM virtual_diagnostics WHERE id <= last_insert_rowid()-256",
            [],
        )?;
        tx.commit()?;
        Ok(current)
    }

    /// Resolve all inputs in one SQLite snapshot, preserving order and multiplicity.
    /// This alone does not protect against GC. See [Self::retain_inputs].
    pub fn pin_inputs(&self, names: &[&str]) -> Result<Vec<Delta>, StoreError> {
        self.pin_input_iter(names.iter().copied())
    }

    fn pin_input_iter<'a>(
        &self,
        names: impl ExactSizeIterator<Item = &'a str>,
    ) -> Result<Vec<Delta>, StoreError> {
        // The shared publication lock excludes GC, but allows concurrent ref moves.
        let snapshot = self.conn.unchecked_transaction()?;
        let mut inputs: Vec<Delta> = Vec::with_capacity(names.len());
        let mut seen = std::collections::HashMap::<&str, usize>::new();
        for name in names {
            let input = match seen.get(name) {
                Some(&index) => inputs[index].clone(),
                None => {
                    seen.insert(name, inputs.len());
                    self.resolve(name)?
                }
            };
            inputs.push(input);
        }
        snapshot.commit()?;
        Ok(inputs)
    }

    /// Low-level algebra only, like [Self::compose]. Labels are used only
    /// for provenance. Never resolve an ID as a mutable ref.
    pub fn compose_pinned(
        &self,
        resolved: &[Delta],
        output_ref: Option<&str>,
        author: &str,
        labels: &[&str],
    ) -> Result<Delta, StoreError> {
        self.compose_checked(resolved, output_ref, author, labels, Ok)
    }

    /// Repair and validate the candidate before any ref or history update.
    /// A fast-forward reuses the input node unless the check replaces it.
    pub fn compose_checked<E: From<StoreError>>(
        &self,
        resolved: &[Delta],
        output_ref: Option<&str>,
        author: &str,
        labels: &[&str],
        check: impl FnOnce(Delta) -> Result<Delta, E>,
    ) -> Result<Delta, E> {
        self.compose_checked_with_base(resolved, output_ref, author, labels, |delta, _| {
            check(delta)
        })
    }

    /// As [Self::compose_checked], supplying a lazy comparison ID for repair
    /// over the original occurrences. It may differ from the planner's base.
    pub fn compose_checked_with_base<E: From<StoreError>>(
        &self,
        resolved: &[Delta],
        output_ref: Option<&str>,
        author: &str,
        labels: &[&str],
        check: impl FnOnce(Delta, &dyn Fn() -> Option<DeltaId>) -> Result<Delta, E>,
    ) -> Result<Delta, E> {
        if resolved.is_empty() {
            return Err(StoreError::NotFound("no deltas to compose".into()).into());
        }
        let expected_base = &resolved[0].base.git_oid;
        for other in &resolved[1..] {
            if &other.base.git_oid != expected_base {
                return Err(StoreError::BaseMismatch {
                    left: expected_base.clone(),
                    right: other.base.git_oid.clone(),
                }
                .into());
            }
        }
        let ancestry = self.ancestry(resolved.iter().map(|d| &d.id))?;
        let heads: Vec<_> = ancestry.maximal().map(|(i, _)| &resolved[i]).collect();
        let planned = if heads.len() > 1 {
            ancestry.planner_base()
        } else {
            None
        };
        let candidate = if heads.len() == 1 {
            heads[0].clone()
        } else {
            let lca = planned.as_ref().map(|id| self.get_delta(id)).transpose()?;
            let composed = compose_deltas_with_lca(&heads, lca.as_ref());
            Delta::new(
                resolved.iter().map(|d| d.id.clone()).collect(),
                resolved[0].base.clone(),
                composed.ops,
                composed.conflicts,
                Provenance::new(author, format!("compose({})", labels.join(" + "))),
            )
        };
        let delta = check(candidate, &|| ancestry.repair_base(planned.as_ref()))?;
        if resolved.iter().any(|d| d.id == delta.id) {
            if let Some(name) = output_ref {
                self.set_ref(name, &delta.id)?;
            }
        } else if let Some(name) = output_ref {
            self.put_delta_and_set_ref(&delta, name)?;
        } else {
            self.put_delta(&delta)?;
        }
        Ok(delta)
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

    /// Garbage-collect unreachable deltas and unreferenced CAS blobs.
    ///
    /// Acquires the exclusive repo-wide GC lock (`LOCK_EX`) across the entire mark, delete,
    /// CAS sweep, and WAL/VACUUM cycle. When `dry_run` is `true`, reports the count of
    /// unreachable deltas without deleting deltas, sweeping CAS blobs, or running `VACUUM`.
    ///
    /// Returns `(deltas_pruned, blobs_pruned, bytes_freed)`.
    pub fn gc_prune_unreferenced(&self, dry_run: bool) -> Result<(usize, usize, u64), StoreError> {
        let guard = self.acquire_gc_lock()?;
        self.gc_prune_unreferenced_locked(dry_run, &guard)
    }

    /// Garbage-collect unreachable deltas and unreferenced CAS blobs while the caller already
    /// holds an exclusive [`GcGuard`] obtained from [`Self::acquire_gc_lock`].
    ///
    /// Walks all `DeltaId`s reachable from `refs` (via `delta_parents` and incremental ops
    /// `base` chains), enumerates all deltas, and deletes unreachable `deltas`/`delta_parents`
    /// rows inside a single `BEGIN IMMEDIATE` transaction. Then sweeps any CAS blob not
    /// referenced by remaining deltas and compacts the SQLite WAL & database while still
    /// holding `_guard`.
    ///
    /// Returns `(deltas_pruned, blobs_pruned, bytes_freed)`.
    pub fn gc_prune_unreferenced_locked(
        &self,
        dry_run: bool,
        _guard: &GcGuard,
    ) -> Result<(usize, usize, u64), StoreError> {
        use std::collections::{HashSet, VecDeque};

        debug_assert!(
            _guard.is_exclusive,
            "gc_prune_unreferenced_locked requires an exclusive GcGuard from acquire_gc_lock"
        );

        self.conn.execute_batch("BEGIN IMMEDIATE")?;
        let mut stale_markers = Vec::new();
        let tx_res: Result<(usize, HashSet<HashId>), StoreError> = (|| {
            let mut reachable: HashSet<String> = HashSet::new();
            let mut queue: VecDeque<String> = VecDeque::new();

            {
                let mut push_root = |id: String| {
                    if !id.is_empty() && reachable.insert(id.clone()) {
                        queue.push_back(id);
                    }
                };
                // 1. Active refs
                let mut stmt = self.conn.prepare("SELECT delta_id FROM refs")?;
                for row in stmt.query_map([], |r| r.get::<_, String>(0))? {
                    push_root(row?);
                }
                let table_exists = |name: &str| -> Result<bool, StoreError> {
                    Ok(self.conn.query_row(
                        "SELECT EXISTS(SELECT 1 FROM sqlite_master WHERE type='table' AND name=?1)",
                        [name],
                        |row| row.get::<_, bool>(0),
                    )?)
                };
                // Draft bases and their ancestors survive ref deletion and process exit.
                if table_exists("draft_heads")? {
                    let mut stmt = self.conn.prepare("SELECT base FROM draft_heads")?;
                    for row in stmt.query_map([], |row| row.get::<_, String>(0))? {
                        push_root(row?);
                    }
                }
                // 2. Every workspace binding (§9 #6). An `idle_clean` workspace still shows its
                //    Delta (a detached User Primary Workspace may have no ref), and its unsaved
                //    work is captured against that Delta later, so it is kept in every state.
                if table_exists("workspaces")? {
                    let mut stmt = self.conn.prepare(
                        "SELECT bound_delta_id FROM workspaces WHERE bound_delta_id IS NOT NULL",
                    )?;
                    for row in stmt.query_map([], |r| r.get::<_, String>(0))? {
                        push_root(row?);
                    }
                }
                // A transition survives the daemon and a subsequent ref move.
                // Its journal is published under the shared GC lock. A corrupt
                // journal must stop deletion until the recovery roots are known.
                #[derive(serde::Deserialize)]
                struct TransitionRoots {
                    previous: String,
                    delta: String,
                }
                match std::fs::read_dir(self.vepo_dir().join("leases")) {
                    Ok(entries) => {
                        for entry in entries {
                            let entry = entry?;
                            let path = entry.path();
                            if path.extension().is_none_or(|ext| ext != "transition") {
                                continue;
                            }
                            let damaged = || {
                                std::io::Error::other(format!(
                                    "cannot verify Slot recovery roots in {}",
                                    path.display()
                                ))
                            };
                            if !entry.file_type()?.is_file() {
                                return Err(damaged().into());
                            }
                            let raw = match std::fs::read(&path) {
                                Ok(raw) => raw,
                                Err(e) if e.kind() == std::io::ErrorKind::NotFound => continue,
                                Err(e) => return Err(e.into()),
                            };
                            if raw.len() < 32
                                || raw[..32] != blake3::hash(&raw[32..]).as_bytes()[..]
                            {
                                return Err(damaged().into());
                            }
                            let roots: TransitionRoots = serde_json::from_slice(&raw[32..])?;
                            push_root(roots.previous);
                            push_root(roots.delta);
                        }
                    }
                    Err(e) if e.kind() == std::io::ErrorKind::NotFound => (),
                    Err(e) => return Err(e.into()),
                }
                // New readers cannot register while we hold the exclusive GC lock.
                // Reap only our own unlocked markers, never infer death from PID or age.
                let mut stale = HashSet::new();
                for entry in fs::read_dir(&self.root)? {
                    let entry = entry?;
                    let name = entry.file_name();
                    let Some(group) = name.to_str().filter(|name| {
                        name.strip_prefix("gc-read-").is_some_and(|id| {
                            id.len() == 16 && id.bytes().all(|b| b.is_ascii_hexdigit())
                        })
                    }) else {
                        continue;
                    };
                    if !entry.file_type()?.is_file() {
                        continue;
                    }
                    let marker = match fs::File::options()
                        .read(true)
                        .write(true)
                        .open(entry.path())
                    {
                        Ok(file) => file,
                        Err(e) if e.kind() == std::io::ErrorKind::NotFound => continue,
                        Err(e) => return Err(e.into()),
                    };
                    match marker.try_lock() {
                        Ok(()) => {
                            stale.insert(group.to_owned());
                            if !dry_run {
                                self.conn.execute(
                                    "DELETE FROM pinned_gc_roots WHERE reason = ?1 AND pin_id = reason || ':' || delta_id",
                                    [group],
                                )?;
                                stale_markers.push(entry.path());
                            }
                        }
                        Err(fs::TryLockError::WouldBlock) => (),
                        Err(fs::TryLockError::Error(e)) => return Err(e.into()),
                    }
                }
                let mut stmt = self
                    .conn
                    .prepare("SELECT delta_id, CASE WHEN pin_id = reason || ':' || delta_id THEN reason ELSE '' END FROM pinned_gc_roots")?;
                for row in
                    stmt.query_map([], |r| Ok((r.get::<_, String>(0)?, r.get::<_, String>(1)?)))?
                {
                    let (id, group) = row?;
                    if !stale.contains(&group) {
                        push_root(id);
                    }
                }
                // 4. Retained verdicts and their constituent candidates (fail closed on corruption)
                if table_exists("verdicts")? {
                    let mut stmt = self
                        .conn
                        .prepare("SELECT candidate_delta_id, record_json FROM verdicts")?;
                    for row in stmt
                        .query_map([], |r| Ok((r.get::<_, String>(0)?, r.get::<_, String>(1)?)))?
                    {
                        let (cand, json) = row?;
                        let v: crate::interface::VerdictRecord = serde_json::from_str(&json)
                            .map_err(|e| gc_unreadable(&cand, "verdict record", e))?;
                        push_root(cand);
                        for pid in v.pinned_delta_ids {
                            push_root(pid);
                        }
                    }
                }
                // 5. Retained inspectable assumptions
                if table_exists("assumptions")? {
                    let mut stmt = self
                        .conn
                        .prepare("SELECT bound_delta_id FROM assumptions")?;
                    for row in stmt.query_map([], |r| r.get::<_, String>(0))? {
                        push_root(row?);
                    }
                }
                // 6. Redo stack for active refs
                if table_exists("ref_redo_stack")? {
                    let mut stmt = self.conn.prepare(
                        "SELECT r.delta_id FROM ref_redo_stack r INNER JOIN refs f ON f.name = r.ref_name",
                    )?;
                    for row in stmt.query_map([], |r| r.get::<_, String>(0))? {
                        push_root(row?);
                    }
                }
            }

            {
                let mut parent_stmt = self
                    .conn
                    .prepare("SELECT parent_id FROM delta_parents WHERE delta_id = ?1")?;
                let mut ops_stmt = self
                    .conn
                    .prepare("SELECT ops_json FROM deltas WHERE id = ?1")?;

                while let Some(cur) = queue.pop_front() {
                    let parents: Vec<String> = parent_stmt
                        .query_map(params![cur.as_str()], |r| r.get(0))?
                        .collect::<Result<Vec<_>, _>>()?;
                    for p in parents {
                        if reachable.insert(p.clone()) {
                            queue.push_back(p);
                        }
                    }
                    if let Some(ops_json) = ops_stmt
                        .query_row(params![cur.as_str()], |r| get_json_col(r, 0))
                        .optional()?
                    {
                        if ops_json.starts_with('{') {
                            let patch: IncrementalOpsPatch = serde_json::from_str(&ops_json)
                                .map_err(|e| gc_unreadable(&cur, "ops", e))?;
                            if reachable.insert(patch.base.clone()) {
                                queue.push_back(patch.base);
                            }
                        }
                    }
                }
            }

            let all_ids: Vec<String> = {
                let mut stmt = self.conn.prepare("SELECT id FROM deltas")?;
                let rows = stmt.query_map([], |r| r.get::<_, String>(0))?;
                rows.collect::<Result<Vec<_>, _>>()?
            };
            let unreachable: Vec<String> = all_ids
                .into_iter()
                .filter(|id| !reachable.contains(id))
                .collect();
            let deltas_pruned = unreachable.len();

            if !dry_run && !unreachable.is_empty() {
                let mut del_parents = self
                    .conn
                    .prepare("DELETE FROM delta_parents WHERE delta_id = ?1")?;
                let mut del_delta = self.conn.prepare("DELETE FROM deltas WHERE id = ?1")?;
                for id in &unreachable {
                    del_parents.execute(params![id.as_str()])?;
                    del_delta.execute(params![id.as_str()])?;
                }
            }

            // Collect all BlobIds referenced by remaining deltas (ops_json + conflicts_json)
            // within the same transaction snapshot.
            let mut referenced_blobs: HashSet<HashId> = HashSet::new();
            if !dry_run {
                let mut stmt = self
                    .conn
                    .prepare("SELECT id, ops_json, conflicts_json FROM deltas")?;
                let rows = stmt.query_map([], |r| {
                    Ok((
                        r.get::<_, String>(0)?,
                        get_json_col(r, 1)?,
                        get_json_col(r, 2)?,
                    ))
                })?;
                // A row this binary cannot read (damaged, or written by a newer version) may
                // reference blobs. Stop before the sweep rather than delete what it needs.
                for row in rows {
                    let (id, ops_json, conflicts_json) = row?;
                    if ops_json.starts_with('{') {
                        let patch: IncrementalOpsPatch = serde_json::from_str(&ops_json)
                            .map_err(|e| gc_unreadable(&id, "ops", e))?;
                        for op in patch.set.values().flatten() {
                            if let crate::types::OpKind::PutBlob { blob, .. } = &op.op {
                                referenced_blobs.insert(blob.clone());
                            }
                        }
                    } else {
                        let ops: Vec<DeltaOp> = serde_json::from_str(&ops_json)
                            .map_err(|e| gc_unreadable(&id, "ops", e))?;
                        for op in ops {
                            if let crate::types::OpKind::PutBlob { blob, .. } = op.op {
                                referenced_blobs.insert(blob);
                            }
                        }
                    }
                    if conflicts_json.len() > 2 {
                        let conflicts: Vec<crate::types::Conflict> =
                            serde_json::from_str(&conflicts_json)
                                .map_err(|e| gc_unreadable(&id, "conflicts", e))?;
                        for c in conflicts {
                            for side in c.sides {
                                if let crate::types::OpKind::PutBlob { blob, .. } = side.op.op {
                                    referenced_blobs.insert(blob);
                                }
                            }
                        }
                    }
                }
            }

            Ok((deltas_pruned, referenced_blobs))
        })();

        let (deltas_pruned, referenced_blobs) = match tx_res {
            Ok(v) => {
                self.conn.execute_batch("COMMIT")?;
                for marker in stale_markers {
                    let _ = fs::remove_file(marker);
                }
                v
            }
            Err(e) => {
                let _ = self.conn.execute_batch("ROLLBACK");
                return Err(e);
            }
        };

        if dry_run {
            return Ok((deltas_pruned, 0, 0));
        }

        let (blobs_pruned, bytes_freed) = self.cas.sweep_unreferenced(&referenced_blobs)?;
        self.conn.execute_batch(
            "PRAGMA wal_checkpoint(TRUNCATE); VACUUM; PRAGMA wal_checkpoint(TRUNCATE);",
        )?;
        Ok((deltas_pruned, blobs_pruned, bytes_freed))
    }

    // -----------------------------------------------------------------------
    // v1.0 Verdicts, Assumptions, Workspaces, GC Pins & Redo Stack
    // -----------------------------------------------------------------------

    pub fn put_verdict(&self, v: &crate::interface::VerdictRecord) -> Result<(), StoreError> {
        let json = serde_json::to_string(v)?;
        self.conn.execute(
            "INSERT OR REPLACE INTO verdicts
             (verdict_id, candidate_delta_id, pinned_tree_oid, pinned_base_oid,
              policy_digest, deps_fingerprint, env_fingerprint, mode, verdict, record_json, created_at)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11)",
            params![
                v.verdict_id,
                v.candidate_delta_id,
                v.pinned_tree_oid,
                v.pinned_base_oid,
                v.policy_digest,
                v.deps_fingerprint,
                v.env_fingerprint,
                v.mode,
                v.verdict,
                json,
                v.created_at,
            ],
        )?;
        Ok(())
    }

    pub fn get_verdict(
        &self,
        verdict_id: &str,
    ) -> Result<Option<crate::interface::VerdictRecord>, StoreError> {
        let raw: Option<String> = self
            .conn
            .query_row(
                "SELECT record_json FROM verdicts WHERE verdict_id = ?1",
                params![verdict_id],
                |r| r.get(0),
            )
            .optional()?;
        match raw {
            Some(s) => Ok(Some(serde_json::from_str(&s)?)),
            None => Ok(None),
        }
    }

    pub fn list_verdicts_for_delta(
        &self,
        delta_id: &str,
    ) -> Result<Vec<crate::interface::VerdictRecord>, StoreError> {
        let mut stmt = self.conn.prepare(
            "SELECT record_json FROM verdicts WHERE candidate_delta_id = ?1 ORDER BY created_at DESC",
        )?;
        let mut out = Vec::new();
        for row in stmt.query_map(params![delta_id], |r| r.get::<_, String>(0))? {
            out.push(serde_json::from_str(&row?)?);
        }
        Ok(out)
    }

    /// Find the latest passing verdict matching all v1.0 reuse eligibility criteria (§2.2).
    #[allow(clippy::too_many_arguments)]
    pub fn find_valid_verdict(
        &self,
        pinned_tree_oid: &str,
        policy_digest: &str,
        deps_fingerprint: &str,
        env_fingerprint: &str,
        required_mode: &str,
        min_evidence: crate::interface::EvidenceLevel,
        required_base_oid: Option<&str>,
    ) -> Result<Option<crate::interface::VerdictRecord>, StoreError> {
        let mut stmt = self.conn.prepare(
            "SELECT record_json FROM verdicts
             WHERE pinned_tree_oid = ?1
               AND policy_digest = ?2
               AND deps_fingerprint = ?3
               AND env_fingerprint = ?4
               AND mode = ?5
             ORDER BY created_at DESC",
        )?;
        for row in stmt.query_map(
            params![
                pinned_tree_oid,
                policy_digest,
                deps_fingerprint,
                env_fingerprint,
                required_mode,
            ],
            |r| r.get::<_, String>(0),
        )? {
            let v: crate::interface::VerdictRecord = serde_json::from_str(&row?)?;
            let is_passing = (required_mode == "standard" && v.verdict == "passed")
                || (required_mode == "counterfactual" && v.verdict == "reproduced_and_fixed");
            if !is_passing || v.runner_mutated_inputs || !v.evidence_level.meets(min_evidence) {
                continue;
            }
            if let Some(base) = required_base_oid {
                if v.pinned_base_oid != base {
                    continue;
                }
            }
            return Ok(Some(v));
        }
        Ok(None)
    }

    pub fn put_assumption(&self, a: &crate::interface::AssumptionRecord) -> Result<(), StoreError> {
        let json = serde_json::to_string(a)?;
        self.conn.execute(
            "INSERT OR REPLACE INTO assumptions
             (assumption_id, bound_delta_id, kind, provenance, query, scope, record_json, created_at)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8)",
            params![
                a.assumption_id,
                a.bound_delta_id,
                format!("{:?}", a.kind),
                format!("{:?}", a.provenance),
                a.query,
                a.scope,
                json,
                a.created_at,
            ],
        )?;
        Ok(())
    }

    pub fn list_assumptions(
        &self,
        bound_delta_id: Option<&str>,
    ) -> Result<Vec<crate::interface::AssumptionRecord>, StoreError> {
        let mut out = Vec::new();
        if let Some(did) = bound_delta_id {
            let mut stmt = self.conn.prepare(
                "SELECT record_json FROM assumptions WHERE bound_delta_id = ?1 ORDER BY created_at DESC",
            )?;
            for row in stmt.query_map(params![did], |r| r.get::<_, String>(0))? {
                out.push(serde_json::from_str(&row?)?);
            }
        } else {
            let mut stmt = self
                .conn
                .prepare("SELECT record_json FROM assumptions ORDER BY created_at DESC")?;
            for row in stmt.query_map([], |r| r.get::<_, String>(0))? {
                out.push(serde_json::from_str(&row?)?);
            }
        }
        Ok(out)
    }

    pub fn drop_assumption(&self, assumption_id: &str) -> Result<bool, StoreError> {
        let n = self.conn.execute(
            "DELETE FROM assumptions WHERE assumption_id = ?1",
            params![assumption_id],
        )?;
        let _ = self.conn.execute(
            "DELETE FROM assumption_acks WHERE assumption_id = ?1",
            params![assumption_id],
        );
        Ok(n > 0)
    }

    pub fn ack_assumption(
        &self,
        assumption_id: &str,
        candidate_delta_id: &str,
    ) -> Result<(), StoreError> {
        let now = chrono::Utc::now().to_rfc3339();
        self.conn.execute(
            "INSERT OR REPLACE INTO assumption_acks (assumption_id, candidate_delta_id, acked_at)
             VALUES (?1, ?2, ?3)",
            params![assumption_id, candidate_delta_id, now],
        )?;
        Ok(())
    }

    pub fn is_assumption_acked(
        &self,
        assumption_id: &str,
        candidate_delta_id: &str,
    ) -> Result<bool, StoreError> {
        let found: Option<i64> = self
            .conn
            .query_row(
                "SELECT 1 FROM assumption_acks WHERE assumption_id = ?1 AND candidate_delta_id = ?2",
                params![assumption_id, candidate_delta_id],
                |r| r.get(0),
            )
            .optional()?;
        Ok(found.is_some())
    }

    pub fn upsert_workspace(&self, ws: &crate::interface::WorkspaceInfo) -> Result<(), StoreError> {
        let json = serde_json::to_string(ws)?;
        let now = chrono::Utc::now().to_rfc3339();
        self.conn.execute(
            "INSERT OR REPLACE INTO workspaces
             (workspace_id, class, state, path, bound_ref, bound_delta_id, owner_pid, deps_fingerprint, info_json, updated_at)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10)",
            params![
                ws.workspace_id,
                format!("{:?}", ws.class),
                ws.state.as_str(),
                ws.path,
                ws.bound_ref,
                ws.bound_delta_id,
                ws.owner_pid.map(|p| p as i64),
                ws.deps_fingerprint,
                json,
                now,
            ],
        )?;
        Ok(())
    }

    pub fn get_workspace(
        &self,
        workspace_id: &str,
    ) -> Result<Option<crate::interface::WorkspaceInfo>, StoreError> {
        let raw: Option<String> = self
            .conn
            .query_row(
                "SELECT info_json FROM workspaces WHERE workspace_id = ?1",
                params![workspace_id],
                |r| r.get(0),
            )
            .optional()?;
        match raw {
            Some(s) => Ok(Some(serde_json::from_str(&s)?)),
            None => Ok(None),
        }
    }

    pub fn list_workspaces(&self) -> Result<Vec<crate::interface::WorkspaceInfo>, StoreError> {
        let mut stmt = self
            .conn
            .prepare("SELECT info_json FROM workspaces ORDER BY updated_at DESC")?;
        let mut out = Vec::new();
        for row in stmt.query_map([], |r| r.get::<_, String>(0))? {
            out.push(serde_json::from_str(&row?)?);
        }
        Ok(out)
    }

    pub fn remove_workspace(&self, workspace_id: &str) -> Result<bool, StoreError> {
        let n = self.conn.execute(
            "DELETE FROM workspaces WHERE workspace_id = ?1",
            params![workspace_id],
        )?;
        Ok(n > 0)
    }

    pub fn pin_gc_root(
        &self,
        pin_id: &str,
        delta_id: &str,
        reason: &str,
    ) -> Result<(), StoreError> {
        // Only the group's own transaction may change its parent pin.
        if pin_id.starts_with("variant-group:") {
            return Err(StoreError::Refused("reserved variant group pin".into()));
        }
        let now = chrono::Utc::now().to_rfc3339();
        let pid = std::process::id() as i64;
        let mut insert = self.conn.prepare_cached(
            "INSERT OR REPLACE INTO pinned_gc_roots (pin_id, delta_id, owner_pid, reason, created_at)
             VALUES (?1, ?2, ?3, ?4, ?5)",
        )?;
        let changed = insert.execute(params![pin_id, delta_id, pid, reason, now])?;
        if changed != 1 {
            return Err(std::io::Error::other("GC root registration failed").into());
        }
        Ok(())
    }

    pub fn unpin_gc_root(&self, pin_id: &str) -> Result<(), StoreError> {
        // Only the group's own transaction may change its parent pin.
        if pin_id.starts_with("variant-group:") {
            return Err(StoreError::Refused("reserved variant group pin".into()));
        }
        self.conn.execute(
            "DELETE FROM pinned_gc_roots WHERE pin_id = ?1",
            params![pin_id],
        )?;
        Ok(())
    }

    pub fn push_redo(&self, ref_name: &str, delta_id: &DeltaId) -> Result<(), StoreError> {
        let now = chrono::Utc::now().to_rfc3339();
        self.conn.execute(
            "INSERT INTO ref_redo_stack (ref_name, delta_id, created_at) VALUES (?1, ?2, ?3)",
            params![ref_name, delta_id.as_str(), now],
        )?;
        Ok(())
    }

    pub fn clear_redo(&self, ref_name: &str) -> Result<(), StoreError> {
        self.conn.execute(
            "DELETE FROM ref_redo_stack WHERE ref_name = ?1",
            params![ref_name],
        )?;
        Ok(())
    }

    /// Pop the head that the latest `rewind` or `undo` moved `ref_name` away from and restore
    /// the ref to it, returning `(previous, restored)`; `None` when there is nothing to redo.
    ///
    /// The stack is emptied by any other write to the ref, so a redo never discards newer work.
    pub fn redo_op(&self, ref_name: &str) -> Result<Option<(DeltaId, DeltaId)>, StoreError> {
        let tx = Transaction::new_unchecked(&self.conn, TransactionBehavior::Immediate)?;
        let current = self.require_ref(ref_name, "redo")?;
        loop {
            let row: Option<(i64, String)> = tx
                .query_row(
                    "SELECT id, delta_id FROM ref_redo_stack WHERE ref_name = ?1 ORDER BY id DESC LIMIT 1",
                    params![ref_name],
                    |r| Ok((r.get(0)?, r.get(1)?)),
                )
                .optional()?;
            let Some((row_id, target_str)) = row else {
                tx.commit()?;
                return Ok(None);
            };
            let target = HashId(target_str);
            if target != current {
                let stored: Option<i64> = tx
                    .query_row(
                        "SELECT 1 FROM deltas WHERE id = ?1",
                        params![target.as_str()],
                        |r| r.get(0),
                    )
                    .optional()?;
                if stored.is_none() {
                    return Err(StoreError::Refused(format!(
                        "cannot redo `{ref_name}`: Delta {} is no longer in the store; nothing changed",
                        target.short()
                    )));
                }
                Self::move_ref_in_history(&tx, ref_name, &current, &target, "redo")?;
            }
            tx.execute("DELETE FROM ref_redo_stack WHERE id = ?1", params![row_id])?;
            if target != current {
                tx.commit()?;
                return Ok(Some((current, target)));
            }
        }
    }

    /// List recently dropped or unreferenced delta IDs still present in the store (before `gc`).
    pub fn list_dangling_deltas(&self, limit: usize) -> Result<Vec<(DeltaId, String)>, StoreError> {
        let mut stmt = self.conn.prepare(
            "SELECT id, created_at FROM deltas
             WHERE id NOT IN (SELECT delta_id FROM refs)
             ORDER BY created_at DESC LIMIT ?1",
        )?;
        let mut out = Vec::new();
        for row in stmt.query_map(params![limit as i64], |r| {
            Ok((HashId(r.get::<_, String>(0)?), r.get::<_, String>(1)?))
        })? {
            out.push(row?);
        }
        Ok(out)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::types::{Conflict, ConflictSide, OpKind, OpTier};
    use tempfile::TempDir;

    fn test_base(dir: &Path) -> BaseRef {
        BaseRef {
            repo_root: dir.display().to_string(),
            git_oid: "0123456789abcdef".to_string(),
        }
    }

    #[test]
    fn repository_readers_never_fall_back_to_direct_or_nested_stores() {
        let dir = TempDir::new().unwrap();
        // Use a real store as the repository directory so both decoys are
        // readable SQLite databases, even when the intended store is absent.
        let repo = VepoStore::init(dir.path()).unwrap().root;
        let store = repo.join(".vepo");
        let nested = VepoStore::init(&store).unwrap().root;
        assert_eq!(VepoStore::open_readonly(&repo).unwrap().root, repo);
        assert_eq!(VepoStore::open_readonly(&store).unwrap().root, nested);
        assert!(matches!(
            VepoStore::open_repo_readonly(&repo),
            Err(StoreError::NotInitialized(_))
        ));
        assert!(!store.join("vepo.db").exists());

        VepoStore::init(&repo).unwrap();
        assert_eq!(VepoStore::open_repo_readonly(&repo).unwrap().root, store);
        assert_eq!(VepoStore::open_readonly(&repo).unwrap().root, repo);
    }

    #[test]
    fn compact_provenance_is_storage_only_and_reads_legacy_rows() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let base = test_base(dir.path());
        let base_json = serde_json::to_string(&base).unwrap();

        for (session, turn, extra) in [
            ("null", "null", "{}"),
            (r#""""#, "null", "{}"),
            ("null", "0", "{}"),
            ("null", "null", r#"{"key":"value"}"#),
            (r#""session""#, "42", r#"{"a":"α","z":"\"quoted\""}"#),
        ] {
            // Keep these canonical bytes independent of the storage encoder.
            let wire = format!(
                r#"{{"author":"agent","session_id":{session},"turn":{turn},"message":"edit","created_at":"2026-01-02T03:04:05Z","extra":{extra}}}"#
            );
            let provenance: Provenance = serde_json::from_str(&wire).unwrap();
            assert_eq!(serde_json::to_string(&provenance).unwrap(), wire);
            let delta = store
                .create_delta(Some("current"), vec![], base.clone(), vec![], provenance)
                .unwrap();
            let canonical = format!("[[],{base_json},[],[],{wire}]");
            assert_eq!(delta.id, HashId::from_bytes(canonical.as_bytes()));

            let stored: String = store
                .conn
                .query_row(
                    "SELECT prov_json FROM deltas WHERE id = ?1",
                    [delta.id.as_str()],
                    |r| r.get(0),
                )
                .unwrap();
            let mut expected: serde_json::Value = serde_json::from_str(&wire).unwrap();
            expected
                .as_object_mut()
                .unwrap()
                .retain(|key, value| !(value.is_null() || key == "extra" && extra == "{}"));
            assert_eq!(
                serde_json::from_str::<serde_json::Value>(&stored).unwrap(),
                expected
            );
            assert_eq!(store.get_delta(&delta.id).unwrap(), delta);
            assert_eq!(store.resolve("current").unwrap(), delta);

            // The pre-compaction layout explicitly stored nulls and the empty map.
            store
                .conn
                .execute(
                    "UPDATE deltas SET prov_json = ?1 WHERE id = ?2",
                    params![wire, delta.id.as_str()],
                )
                .unwrap();
            assert_eq!(store.get_delta(&delta.id).unwrap(), delta);
            assert_eq!(store.resolve("current").unwrap(), delta);
        }
    }

    #[test]
    fn parent_order_and_refs_survive_reopening_both_store_layouts() {
        for legacy in [false, true] {
            let dir = TempDir::new().unwrap();
            if legacy {
                let root = dir.path().join(".vepo");
                fs::create_dir(&root).unwrap();
                Connection::open(root.join("vepo.db"))
                    .unwrap()
                    .execute_batch(
                        "CREATE TABLE delta_parents (
                             delta_id TEXT NOT NULL REFERENCES deltas(id) ON DELETE CASCADE,
                             parent_id TEXT NOT NULL, ord INTEGER NOT NULL,
                             PRIMARY KEY (delta_id, parent_id));
                         CREATE TABLE refs (
                             name TEXT PRIMARY KEY,
                             delta_id TEXT NOT NULL REFERENCES deltas(id) ON DELETE CASCADE,
                             updated_at TEXT NOT NULL);",
                    )
                    .unwrap();
            }
            let store = VepoStore::init(dir.path()).unwrap();
            let create = |name, parents| {
                store
                    .create_delta(
                        Some(name),
                        parents,
                        test_base(dir.path()),
                        vec![],
                        Provenance::new("t", name),
                    )
                    .unwrap()
                    .id
            };
            // Deliberately disagree with primary key order.
            let mut parents = vec![create("left", vec![]), create("right", vec![])];
            parents.sort_unstable_by(|a, b| b.cmp(a));
            let merged = create("merged", parents.clone());
            // Exercise idempotent schema creation with populated tables.
            VepoStore::migrate(&store.conn).unwrap();
            drop(store);

            let store = VepoStore::open(dir.path()).unwrap();
            let compact: i64 = store
                .conn
                .query_row(
                    "SELECT sum(wr) FROM pragma_table_list
                     WHERE schema = 'main' AND name IN ('delta_parents', 'refs')",
                    [],
                    |row| row.get(0),
                )
                .unwrap();
            assert_eq!(compact, if legacy { 0 } else { 2 });
            assert_eq!(store.get_delta(&merged).unwrap().parents, parents);
            assert_eq!(store.resolve("merged").unwrap().parents, parents);
            assert_eq!(store.rewind("merged", 1).unwrap().id, parents[0]);
        }
    }

    #[test]
    fn ref_creation_rolls_back_delta_parents_and_history_on_refusal() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let first = store
            .create_root_delta(
                "line",
                test_base(dir.path()),
                vec![],
                Provenance::new("t", "initial"),
                false,
            )
            .unwrap();
        let next = Delta::new(
            vec![first.id.clone()],
            first.base.clone(),
            vec![],
            vec![],
            Provenance::new("t", "loser"),
        );
        assert!(matches!(
            store.put_delta_and_create_ref(&next, "line"),
            Err(StoreError::RefExists(_))
        ));
        assert!(matches!(
            store.create_ref("line", &first.id),
            Err(StoreError::RefExists(_))
        ));
        assert!(matches!(
            store.put_delta_and_cas_ref(&next, "line", &next.id),
            Err(StoreError::ConcurrentUpdate { .. })
        ));
        let check = || {
            let reader = VepoStore::open_readonly(dir.path()).unwrap();
            assert_eq!(reader.resolve("line").unwrap().id, first.id);
            assert!(matches!(
                reader.get_delta(&next.id),
                Err(StoreError::NotFound(_))
            ));
            let parents: i64 = reader
                .conn
                .query_row(
                    "SELECT COUNT(*) FROM delta_parents WHERE delta_id=?1",
                    [next.id.as_str()],
                    |r| r.get(0),
                )
                .unwrap();
            assert_eq!(parents, 0);
            assert_eq!(reader.list_op_log(10, Some("line")).unwrap().len(), 1);
        };
        check();
        store.conn.execute_batch("CREATE TRIGGER refuse_history BEFORE INSERT ON op_log BEGIN SELECT RAISE(ABORT,'fixture refusal'); END;").unwrap();
        assert!(store.put_delta_and_set_ref(&next, "line").is_err());
        check();
        store
            .conn
            .execute_batch("DROP TRIGGER refuse_history")
            .unwrap();
        store
            .put_delta_and_cas_ref(&next, "line", &first.id)
            .unwrap();
        assert_eq!(store.resolve("line").unwrap().id, next.id);
    }

    /// Each `vepo edit` is its own process: open, commit once, close. The WAL must stay bounded
    /// across such a run rather than keep every commit ever made.
    #[test]
    fn wal_stays_bounded_across_single_commit_opens() {
        let dir = TempDir::new().unwrap();
        let mut tip = VepoStore::init(dir.path())
            .unwrap()
            .create_root_delta(
                "line",
                test_base(dir.path()),
                vec![],
                Provenance::new("t", "initial"),
                false,
            )
            .unwrap();
        let wal = dir.path().join(".vepo").join("vepo.db-wal");
        let mut largest = 0;
        let mut rewinds = 0;
        let mut previous = 0;
        for n in 0..400 {
            let store = VepoStore::open(dir.path()).unwrap();
            let next = Delta::new(
                vec![tip.id.clone()],
                tip.base.clone(),
                vec![],
                vec![],
                Provenance::new("t", format!("edit {n}")),
            );
            store.put_delta_and_cas_ref(&next, "line", &tip.id).unwrap();
            drop(store);
            tip = next;
            let len = fs::metadata(&wal).unwrap().len();
            largest = largest.max(len);
            rewinds += u32::from(len < previous);
            previous = len;
        }
        // One command may add its own commit on top of a log that was just under the limit.
        assert!(
            largest < 2 * WAL_RESTART_BYTES,
            "WAL reached {largest} bytes"
        );
        assert!(rewinds > 0, "the run never grew past the limit");
        let reader = VepoStore::open_readonly(dir.path()).unwrap();
        assert_eq!(reader.resolve("line").unwrap().id, tip.id);
        assert_eq!(reader.list_op_log(1000, Some("line")).unwrap().len(), 401);
    }

    /// Leave `line` committed and the WAL over `WAL_RESTART_BYTES`, as an older binary or a
    /// reader-blocked run of writers would. Returns the WAL path.
    fn store_with_oversized_wal(dir: &Path) -> (DeltaId, PathBuf) {
        let tip = VepoStore::init(dir)
            .unwrap()
            .create_root_delta(
                "line",
                test_base(dir),
                vec![],
                Provenance::new("t", "initial"),
                false,
            )
            .unwrap();
        let db = dir.join(".vepo").join("vepo.db");
        let conn = Connection::open(&db).unwrap();
        VepoStore::skip_checkpoint_on_close(&conn);
        conn.execute_batch(
            "PRAGMA wal_autocheckpoint = 0;
             CREATE TABLE pad (x BLOB);
             INSERT INTO pad VALUES (zeroblob(3 * 1024 * 1024));",
        )
        .unwrap();
        drop(conn);
        let wal = dir.join(".vepo").join("vepo.db-wal");
        assert!(fs::metadata(&wal).unwrap().len() > WAL_RESTART_BYTES);
        (tip.id, wal)
    }

    fn pad_bytes(store: &VepoStore) -> i64 {
        store
            .conn
            .query_row("SELECT sum(length(x)) FROM pad", [], |r| r.get(0))
            .unwrap()
    }

    #[test]
    fn readonly_open_rewinds_oversized_wal() {
        let dir = TempDir::new().unwrap();
        let (tip, wal) = store_with_oversized_wal(dir.path());
        let reader = VepoStore::open_readonly(dir.path()).unwrap();
        assert_eq!(fs::metadata(&wal).unwrap().len(), 0);
        assert_eq!(reader.resolve("line").unwrap().id, tip);
        assert_eq!(pad_bytes(&reader), 3 * 1024 * 1024);
        // The reader itself stays read-only.
        assert!(reader.conn.execute("DELETE FROM pad", []).is_err());
    }

    /// `vepo check` and `vepo run` execute commands where the store cannot be written.
    #[cfg(unix)]
    #[test]
    fn readonly_open_leaves_unwritable_store_untouched() {
        use std::os::unix::fs::PermissionsExt;
        if unsafe { libc::geteuid() } == 0 {
            return; // root ignores file modes
        }
        let dir = TempDir::new().unwrap();
        let (tip, wal) = store_with_oversized_wal(dir.path());
        let vepo_dir = dir.path().join(".vepo");
        let files = ["vepo.db", "vepo.db-wal", "vepo.db-shm"].map(|f| vepo_dir.join(f));
        let snapshot = || files.clone().map(|f| fs::read(f).unwrap());
        let before = snapshot();
        let set_mode = |file_mode, dir_mode| {
            for f in &files {
                fs::set_permissions(f, fs::Permissions::from_mode(file_mode)).unwrap();
            }
            fs::set_permissions(&vepo_dir, fs::Permissions::from_mode(dir_mode)).unwrap();
        };
        set_mode(0o444, 0o555);
        let opened = VepoStore::open_readonly(dir.path());
        let seen = opened.map(|r| (r.resolve("line").map(|d| d.id), pad_bytes(&r)));
        let entries = fs::read_dir(&vepo_dir).unwrap().count();
        set_mode(0o644, 0o755);
        let (resolved, pad) = seen.unwrap();
        assert_eq!(resolved.unwrap(), tip);
        assert_eq!(pad, 3 * 1024 * 1024);
        assert!(before == snapshot(), "an unwritable store was modified");
        assert!(fs::metadata(&wal).unwrap().len() > WAL_RESTART_BYTES);
        assert_eq!(entries, fs::read_dir(&vepo_dir).unwrap().count());
    }

    #[test]
    fn readonly_open_gives_up_on_wal_held_by_reader() {
        let dir = TempDir::new().unwrap();
        let (tip, wal) = store_with_oversized_wal(dir.path());
        let before = fs::metadata(&wal).unwrap().len();
        let holder = Connection::open_with_flags(
            dir.path().join(".vepo").join("vepo.db"),
            rusqlite::OpenFlags::SQLITE_OPEN_READ_ONLY,
        )
        .unwrap();
        holder.execute_batch("BEGIN").unwrap();
        let held: i64 = holder
            .query_row("SELECT count(*) FROM refs", [], |r| r.get(0))
            .unwrap();

        let reader = VepoStore::open_readonly(dir.path()).unwrap();
        assert_eq!(fs::metadata(&wal).unwrap().len(), before);
        assert_eq!(reader.resolve("line").unwrap().id, tip);
        assert_eq!(pad_bytes(&reader), 3 * 1024 * 1024);
        drop(reader);
        // The held snapshot is intact, and once it ends the next read-only open succeeds.
        assert_eq!(
            holder
                .query_row("SELECT count(*) FROM refs", [], |r| r.get::<_, i64>(0))
                .unwrap(),
            held
        );
        drop(holder);
        let reader = VepoStore::open_readonly(dir.path()).unwrap();
        assert_eq!(fs::metadata(&wal).unwrap().len(), 0);
        assert_eq!(reader.resolve("line").unwrap().id, tip);
    }

    /// Run `f` and return how many SQL statements `conn` started meanwhile.
    fn count_statements<T>(conn: &Connection, f: impl FnOnce() -> T) -> (T, usize) {
        use rusqlite::ffi;
        use std::ffi::{c_int, c_uint, c_void};
        unsafe extern "C" fn on_stmt(
            _: c_uint,
            count: *mut c_void,
            _: *mut c_void,
            _: *mut c_void,
        ) -> c_int {
            *count.cast::<usize>() += 1;
            0
        }
        let mut count = 0usize;
        unsafe {
            ffi::sqlite3_trace_v2(
                conn.handle(),
                ffi::SQLITE_TRACE_STMT as c_uint,
                Some(on_stmt),
                (&raw mut count).cast(),
            );
        }
        let out = f();
        unsafe {
            ffi::sqlite3_trace_v2(conn.handle(), 0, None, std::ptr::null_mut());
        }
        (out, count)
    }

    fn put_file_op(path: &str, blob: &BlobId) -> DeltaOp {
        DeltaOp {
            path: path.to_string(),
            tier: OpTier::Blob,
            key: "file:*".to_string(),
            op: OpKind::PutBlob {
                blob: blob.clone(),
                executable: false,
                base_hash: None,
            },
        }
    }

    fn stored_ops(store: &VepoStore, id: &DeltaId) -> rusqlite::types::Value {
        store
            .conn
            .query_row(
                "SELECT ops_json FROM deltas WHERE id = ?1",
                params![id.as_str()],
                |r| r.get(0),
            )
            .unwrap()
    }

    /// What `vepo list` printed per ref when it loaded every Delta in full.
    fn summaries_via_get_delta(store: &VepoStore) -> Vec<(String, DeltaId, usize, usize, String)> {
        store
            .list_refs()
            .unwrap()
            .into_iter()
            .map(|(name, id)| {
                let d = store.get_delta(&id).unwrap();
                (name, id, d.ops.len(), d.conflicts.len(), d.base.git_oid)
            })
            .collect()
    }

    fn summaries(store: &VepoStore) -> Vec<(String, DeltaId, usize, usize, String)> {
        store
            .list_ref_summaries()
            .unwrap()
            .into_iter()
            .map(|r| {
                let d = r.summary.unwrap();
                (r.name, r.id, d.ops, d.conflicts, d.base.git_oid)
            })
            .collect()
    }

    #[test]
    fn over_budget_direct_full_rows_do_not_accumulate_in_patch_chains() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        // Leave too little space for even one decoded entry.
        let mut cache = InventoryCache {
            charged: InventoryCache::MAX_CHARGE - 1,
            ..InventoryCache::default()
        };
        let mut chain_rows = std::collections::HashMap::new();
        let mut column = SummaryColumn::default();
        let mut ancestor = SummaryColumn::default();
        let mut stmt = store.conn.prepare("SELECT ?1").unwrap();
        for i in 0..8 {
            let json = serde_json::json!([
                {"path":format!("file{i}"), "content":"x".repeat(512)},
                {"path":format!("file{i}")},
                {"path":".vepo-slot-dirty"}
            ])
            .to_string();
            let id = HashId::from_bytes(json.as_bytes());
            let mut rows = stmt.query(params![json]).unwrap();
            let ops = column
                .ops(rows.next().unwrap().unwrap(), 0, Some(&mut cache))
                .unwrap();
            assert!(matches!(&ops, InventoryOps::Parsed(_)));
            let count = store
                .count_ops(&id, ops, &mut chain_rows, &mut ancestor, Some(&mut cache))
                .unwrap();
            assert_eq!(count, 2);
            assert!(cache.cells.is_empty());
            assert!(chain_rows.is_empty());
        }
    }

    #[test]
    fn inventory_cache_follows_changed_cells_including_unreferenced_ancestors() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let base = test_base(dir.path());
        let ancestor = store
            .create_delta(
                None,
                vec![],
                base.clone(),
                vec![],
                Provenance::new("t", "ancestor"),
            )
            .unwrap();
        let head = store
            .create_delta(
                Some("head"),
                vec![ancestor.id.clone()],
                base,
                vec![],
                Provenance::new("t", "head"),
            )
            .unwrap();
        let replace = |id: &DeltaId, json: &str| {
            store
                .conn
                .execute(
                    "UPDATE deltas SET ops_json = ?1 WHERE id = ?2",
                    params![format!("{json}{}", " ".repeat(512)), id.as_str()],
                )
                .unwrap();
        };
        let patch = |id: &DeltaId| {
            serde_json::json!({"base":id.as_str(),"depth":1,"set":{},"del":[]}).to_string()
        };
        let count = |cache: &mut InventoryCache| {
            let mut rows = store.list_ref_summaries_with_cache(Some(cache)).unwrap();
            assert_eq!(rows.len(), 1);
            rows.pop().unwrap().summary.map(|s| s.ops)
        };
        let mut cache = InventoryCache::default();
        replace(&head.id, &patch(&ancestor.id));
        replace(
            &ancestor.id,
            r#"[{"path":"a"},{"path":".vepo-slot-dirty"}]"#,
        );
        assert_eq!(count(&mut cache).unwrap(), 1);
        assert_eq!(cache.cells.len(), 2);
        assert_eq!(count(&mut cache).unwrap(), 1);
        // Same bytes with a different SQLite type use a distinct cache entry.
        store
            .conn
            .execute(
                "UPDATE deltas SET ops_json = CAST(ops_json AS BLOB) WHERE id = ?1",
                params![ancestor.id.as_str()],
            )
            .unwrap();
        assert_eq!(count(&mut cache).unwrap(), 1);
        assert_eq!(cache.cells.len(), 3);
        replace(&ancestor.id, r#"[{"path":"a"},{"path":"a"}]"#);
        assert_eq!(count(&mut cache).unwrap(), 2);
        replace(&ancestor.id, "[");
        assert!(count(&mut cache).is_err());
        replace(&ancestor.id, &patch(&head.id));
        for _ in 0..2 {
            assert!(count(&mut cache).unwrap_err().to_string().contains("cycle"));
        }
        replace(&head.id, r#"[{"path":"../invalid"}]"#);
        for _ in 0..2 {
            assert!(matches!(count(&mut cache), Err(StoreError::InvalidPath(_))));
        }
        replace(&head.id, "[]");
        assert_eq!(count(&mut cache).unwrap(), 0);
        replace(&head.id, "[");
        assert!(count(&mut cache).is_err());
    }

    #[test]
    fn inventory_revalidates_direct_rows_already_seen_as_patch_ancestors() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let base = test_base(dir.path());
        let blob = store.put_blob(b"data").unwrap();
        let op = |path: &str| put_file_op(path, &blob);
        let create = |name: &str, parents| {
            store
                .create_delta(
                    Some(name),
                    parents,
                    base.clone(),
                    vec![],
                    Provenance::new("t", name),
                )
                .unwrap()
                .id
        };
        // Both leaves sort before the shared patch and its full base.
        let full = create("z-full", vec![]);
        let shared = create("y-shared", vec![full.clone()]);
        let a = create("a", vec![shared.clone()]);
        let b = create("b", vec![shared.clone()]);
        let replace = |id: &DeltaId, value: serde_json::Value| {
            store
                .conn
                .execute(
                    "UPDATE deltas SET ops_json = ?1 WHERE id = ?2",
                    params![format!("{value}{}", " ".repeat(512)), id.as_str()],
                )
                .unwrap();
        };
        let write_full = |path: &str| replace(&full, serde_json::json!([op("x"), op(path)]));
        let mask = |path: &str| {
            replace(
                &shared,
                serde_json::json!({
                    "base":full,"depth":1,"set":{"y":[op("y")]},"del":[path]
                }),
            )
        };
        write_full("../bad");
        mask("../bad");
        replace(
            &a,
            serde_json::json!({"base":shared,"depth":2,"set":{},"del":["x"]}),
        );
        replace(
            &b,
            serde_json::json!({"base":shared,"depth":2,"set":{"b":[op("b")]},"del":[]}),
        );

        let mut cache = InventoryCache::default();
        let mut check = |counts: [Option<usize>; 4]| {
            let expected = [&a, &b, &shared, &full].map(|id| {
                store
                    .get_delta(id)
                    .map(|d| (d.base, d.ops.len(), d.conflicts.len()))
                    .map_err(|e| e.to_string())
            });
            assert_eq!(
                expected.each_ref().map(|r| r.as_ref().ok().map(|v| v.1)),
                counts
            );
            for rows in [
                store.list_ref_summaries().unwrap(),
                store
                    .list_ref_summaries_with_cache(Some(&mut cache))
                    .unwrap(),
                store
                    .list_ref_summaries_with_cache(Some(&mut cache))
                    .unwrap(),
            ] {
                assert_eq!(rows.len(), 4);
                for (i, row) in rows.into_iter().enumerate() {
                    assert_eq!(row.name, ["a", "b", "y-shared", "z-full"][i]);
                    assert_eq!(&row.id, [&a, &b, &shared, &full][i]);
                    let result = row
                        .summary
                        .map(|s| (s.base, s.ops, s.conflicts))
                        .map_err(|e| e.to_string());
                    assert_eq!(result, expected[i], "{}", row.name);
                }
            }
        };
        // A masked invalid path is still invalid in the directly listed row.
        check([Some(1), Some(3), Some(2), None]);
        // Same-length cell rewrites under stable IDs must invalidate warm data.
        mask("unused");
        check([None, None, None, None]);
        write_full("usable");
        check([Some(2), Some(4), Some(3), Some(2)]);
        mask("usable");
        check([Some(1), Some(3), Some(2), Some(2)]);

        // The direct row reports the first invalid operation in stored order.
        // Both bad paths are hidden by the shared patch. Only a deletes both x ops.
        replace(
            &shared,
            serde_json::json!({
                "base":full,"depth":1,"set":{"y":[op("y")]},"del":["../z","../a"]
            }),
        );
        for (first, second) in [("../z", "../a"), ("../a", "../z")] {
            replace(
                &full,
                serde_json::json!([op("x"), op(first), op("x"), op(second)]),
            );
            check([Some(1), Some(4), Some(3), None]);
        }
        replace(&full, serde_json::json!([op("x"), op("x")]));
        check([Some(1), Some(4), Some(3), Some(2)]);
    }

    #[test]
    fn direct_ancestor_refs_recount_paths_and_keep_errors_for_aliases() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let create = |name: &str, parents: Vec<DeltaId>| {
            store
                .create_delta(
                    Some(name),
                    parents,
                    test_base(dir.path()),
                    vec![],
                    Provenance::new("t", name),
                )
                .unwrap()
                .id
        };
        // Visit the tip first so both the full row and the middle patch
        // have already been decoded when their own refs are listed.
        let full = create("c-full", vec![]);
        let middle = create("b-middle", vec![full.clone()]);
        let tip = create("a-tip", vec![middle.clone()]);
        store.create_ref("d-alias", &full).unwrap();
        let replace = |id: &DeltaId, json: &str| {
            let encoded = zstd::bulk::compress(json.as_bytes(), 1).unwrap();
            store
                .conn
                .execute(
                    "UPDATE deltas SET ops_json = ?1 WHERE id = ?2",
                    params![encoded, id.as_str()],
                )
                .unwrap();
        };
        replace(
            &full,
            r#"[{"path":"x"},{"path":"x"},{"path":".vepo-slot-dirty"}]"#,
        );
        replace(
            &middle,
            &serde_json::json!({
                "base": full.as_str(), "set":{"y":[{}]}, "del":["../first","../second"]
            })
            .to_string(),
        );
        replace(
            &tip,
            &serde_json::json!({
                "base": middle.as_str(), "set":{}, "del":["x"]
            })
            .to_string(),
        );
        let list = || {
            store
                .list_ref_summaries()
                .unwrap()
                .into_iter()
                .map(|row| row.summary.map(|s| s.ops))
                .collect::<Vec<_>>()
        };
        assert_eq!(
            list().into_iter().collect::<Result<Vec<_>, _>>().unwrap(),
            [1, 3, 2, 2]
        );

        // Both invalid paths are hidden in the descendants. The direct
        // refs must still report the first invalid path, in stored order.
        replace(
            &full,
            r#"[{"path":"x"},{"path":"../first"},{"path":"../second"}]"#,
        );
        let rows = list();
        assert_eq!(rows[0].as_ref().unwrap(), &1);
        assert_eq!(rows[1].as_ref().unwrap(), &2);
        let expected = StoreError::InvalidPath(validate_rel_path("../first").unwrap_err());
        for row in &rows[2..] {
            assert_eq!(row.as_ref().unwrap_err().to_string(), expected.to_string());
        }
    }

    #[test]
    fn patch_cycles_are_reported_per_ref_and_on_full_reads() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let create = |name: &str, parents: Vec<DeltaId>| {
            store
                .create_delta(
                    Some(name),
                    parents,
                    test_base(dir.path()),
                    vec![],
                    Provenance::new("test", name),
                )
                .unwrap()
                .id
        };
        let good = create("good", vec![]);
        let a = create("a", vec![good.clone()]);
        let b = create("b", vec![a.clone()]);
        let c = create("c", vec![b.clone()]);
        for (id, base, depth) in [(&a, &b, 1), (&b, &a, 1), (&c, &c, u8::MAX)] {
            let patch = serde_json::json!({
                "base": base.as_str(), "depth": depth, "set": {}, "del": []
            });
            store
                .conn
                .execute(
                    "UPDATE deltas SET ops_json = ?1 WHERE id = ?2",
                    params![patch.to_string(), id.as_str()],
                )
                .unwrap();
        }
        // A child of the self-referential row falls back to a full checkpoint.
        // Its parent's invalid depth must not overflow before we can fall back.
        let blob = store.put_blob(b"data").unwrap();
        let child = Delta::new(
            vec![c],
            test_base(dir.path()),
            (0..4)
                .map(|i| put_file_op(&format!("f{i}"), &blob))
                .collect(),
            vec![],
            Provenance::new("test", "checkpoint"),
        );
        let full = serde_json::to_string(&child.ops).unwrap();
        assert!(store.try_encode_incremental_ops(&child, &full).is_none());

        let rows = store.list_ref_summaries().unwrap();
        assert_eq!(rows.len(), 4);
        for row in rows {
            if row.id == good {
                assert_eq!(row.summary.unwrap().ops, 0);
                assert!(store.get_delta(&good).unwrap().ops.is_empty());
            } else {
                for err in [
                    row.summary.unwrap_err(),
                    store.get_delta(&row.id).unwrap_err(),
                ] {
                    assert!(err.to_string().contains("cycle in incremental ops"));
                }
            }
        }
    }

    #[test]
    fn ref_summaries_match_full_deltas_in_one_statement() {
        use rusqlite::types::Value;
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let blob = store.put_blob(b"content").unwrap();
        let base = test_base(dir.path());
        let op = |path: &str| put_file_op(path, &blob);
        let create = |name: &str, parents: Vec<DeltaId>, ops, conflicts| {
            let d = Delta::new(
                parents,
                base.clone(),
                ops,
                conflicts,
                Provenance::new("t", name),
            );
            store.put_delta_and_create_ref(&d, name).unwrap();
            d
        };

        create("empty", vec![], vec![], vec![]);
        create("few", vec![], vec![op("a.txt"), op("b.txt")], vec![]);
        // Compressed on disk.
        let wide: Vec<DeltaOp> = (0..300)
            .map(|i| op(&format!("src/generated/m{i:04}.rs")))
            .collect();
        let wide = create("wide", vec![], wide, vec![]);
        assert!(matches!(stored_ops(&store, &wide.id), Value::Blob(_)));
        // Slot marker paths are stored but never shown.
        create(
            "marked",
            vec![],
            vec![
                op("a.txt"),
                op(".vepo-slot-dirty"),
                op(".vepo-slot-exchange/x"),
            ],
            vec![Conflict::new(
                ".vepo-slot-dirty",
                "file:*",
                "marker",
                vec![],
            )],
        );
        let side = |path: &str| ConflictSide {
            delta_id: wide.id.clone(),
            op: op(path),
        };
        create(
            "conflicted",
            vec![],
            vec![op("a.txt")],
            vec![
                Conflict::new(
                    "a.txt",
                    "file:*",
                    "both changed",
                    vec![side("a.txt"), side("a.txt")],
                ),
                Conflict::new("b.txt", "decl:f#body", "both changed", vec![side("b.txt")]),
            ],
        );
        store.create_ref("alias", &wide.id).unwrap();
        let statements_without_chains = count_statements(&store.conn, || summaries(&store)).1;
        assert_eq!(statements_without_chains, 1);

        // A line of edits is stored as patches against the previous Delta: paths are replaced,
        // removed and added along the way.
        let mut ops: Vec<DeltaOp> = (0..40).map(|i| op(&format!("line/f{i:02}.txt"))).collect();
        let mut tip = create("line", vec![], ops.clone(), vec![]);
        let mut links = 0;
        for step in 0..5 {
            ops.remove(0);
            ops.push(op(&format!("line/new{step}.txt")));
            ops.push(op(&format!("line/new{step}.txt")));
            if step == 3 {
                ops.push(op(".vepo-slot-cookie"));
            }
            let next = Delta::new(
                vec![tip.id.clone()],
                base.clone(),
                ops.clone(),
                vec![],
                Provenance::new("t", format!("step {step}")),
            );
            store.put_delta_and_cas_ref(&next, "line", &tip.id).unwrap();
            assert!(
                matches!(stored_ops(&store, &next.id), Value::Text(t) if t.starts_with('{')),
                "step {step} was not stored as a patch"
            );
            tip = next;
            links += 1;
        }
        store.fork("line", "line-fork").unwrap();

        let (listed, statements) = count_statements(&store.conn, || summaries(&store));
        assert_eq!(listed, summaries_via_get_delta(&store));
        let counts: Vec<(&str, usize, usize)> = listed
            .iter()
            .map(|(n, _, o, c, _)| (n.as_str(), *o, *c))
            .collect();
        assert_eq!(
            counts,
            [
                ("alias", 300, 0),
                ("conflicted", 1, 2),
                ("empty", 0, 0),
                ("few", 2, 0),
                ("line", 45, 0),
                ("line-fork", 45, 0),
                ("marked", 1, 0),
                ("wide", 300, 0),
            ]
        );
        // One statement for every ref, plus one lookup per row of the patch chain that the two
        // patched refs share.
        assert_eq!(statements, 1 + links);

        // More plain refs add no statements.
        for n in 0..50 {
            create(&format!("more-{n}"), vec![], vec![op("a.txt")], vec![]);
        }
        let (listed, statements) = count_statements(&store.conn, || summaries(&store));
        assert_eq!(listed, summaries_via_get_delta(&store));
        assert_eq!(listed.len(), 58);
        assert_eq!(statements, 1 + links);
    }

    #[test]
    fn summary_column_streams_complete_frames_and_recovers_after_errors() {
        use rusqlite::types::ValueRef::{Blob, Text};

        let mut column = SummaryColumn::default();
        let text = format!("{}é", "x".repeat(300_000));
        // Split a UTF-8 codepoint between legacy and bulk frames. The
        // concatenated column must be validated as a whole.
        let (left, right) = text.as_bytes().split_at(text.len() - 1);
        let mut frames = zstd::encode_all(left, 3).unwrap();
        assert_eq!(
            zstd::zstd_safe::get_frame_content_size(&frames).unwrap(),
            None
        );
        frames.extend(zstd::bulk::compress(right, 3).unwrap());
        assert_eq!(column.decode(Blob(&frames)).unwrap(), text);

        let invalid = zstd::encode_all(&b"\xff"[..], 3).unwrap();
        let good = zstd::bulk::compress(b"[]", 3).unwrap();
        let mut trailing = good.clone();
        trailing.extend_from_slice(b"garbage");
        for value in [
            Blob(&frames[..frames.len() - 1]),
            Blob(&trailing),
            Blob(&invalid),
            Blob(&ZSTD_MAGIC),
            Blob(b"\xff"),
            Text(b"\xff"),
        ] {
            assert!(decode_json_col(value).is_err());
            assert!(column.decode(value).is_err());
            assert_eq!(column.decode(Blob(&good)).unwrap(), "[]");
        }
        for value in [Text(b"[]"), Blob(b"[]"), Blob(&frames)] {
            assert_eq!(
                column.decode(value).unwrap(),
                decode_json_col(value).unwrap()
            );
        }
    }

    /// The listing reads op paths only: a payload that `get_delta` cannot decode does not stop
    /// it, and a ref whose Delta row is unusable reports its own error.
    #[test]
    fn ref_summaries_skip_op_payloads() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let blob = store.put_blob(b"content").unwrap();
        for name in ["a", "b", "c"] {
            store
                .create_delta(
                    Some(name),
                    vec![],
                    test_base(dir.path()),
                    vec![put_file_op(&format!("{name}.txt"), &blob)],
                    Provenance::new("t", name),
                )
                .unwrap();
        }
        let set_ops = |name: &str, ops_json: &str| {
            store
                .conn
                .execute(
                    "UPDATE deltas SET ops_json = ?2
                     WHERE id = (SELECT delta_id FROM refs WHERE name = ?1)",
                    params![name, ops_json],
                )
                .unwrap();
        };
        set_ops(
            "a",
            r#"[{"path":"x.txt","op":{"NoSuchOp":1}},{"path":"y.txt","tier":[],"key":7}]"#,
        );
        store.fork("b", "d").unwrap();
        set_ops("b", "not json");
        assert!(store
            .get_delta(&store.get_ref_id("a").unwrap().unwrap())
            .is_err());

        let listed = store.list_ref_summaries().unwrap();
        let names: Vec<&str> = listed.iter().map(|r| r.name.as_str()).collect();
        assert_eq!(names, ["a", "b", "c", "d"]);
        assert_eq!(listed[0].summary.as_ref().unwrap().ops, 2);
        assert!(listed[1].summary.is_err());
        assert_eq!(listed[2].summary.as_ref().unwrap().ops, 1);
        assert!(listed[3].summary.is_err());
    }

    #[test]
    fn put_delta_and_cas_ref_logs_to_op_log_and_open_readonly_works() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let d1 = store
            .create_delta(
                Some("agent-a"),
                vec![],
                test_base(dir.path()),
                vec![],
                Provenance::new("agent-a", "init"),
            )
            .unwrap();
        let d2 = Delta::new(
            vec![d1.id.clone()],
            test_base(dir.path()),
            vec![],
            vec![],
            Provenance::new("agent-a", "edit"),
        );
        store.put_delta_and_cas_ref(&d2, "agent-a", &d1.id).unwrap();

        let logs = store.list_op_log(10, Some("agent-a")).unwrap();
        assert_eq!(logs.len(), 2);
        assert_eq!(logs[0].action, "update");
        assert_eq!(logs[0].old_delta_id.as_deref(), Some(d1.id.as_str()));
        assert_eq!(logs[0].new_delta_id.as_deref(), Some(d2.id.as_str()));

        // open_readonly works with both repo_root and .vepo dir directly
        let ro_repo = VepoStore::open_readonly(dir.path()).unwrap();
        assert_eq!(ro_repo.get_ref_id("agent-a").unwrap(), Some(d2.id.clone()));
        let ro_vepo = VepoStore::open_readonly(dir.path().join(".vepo")).unwrap();
        assert_eq!(ro_vepo.get_ref_id("agent-a").unwrap(), Some(d2.id));
    }

    /// A Delta bound to a workspace is a gc root in every state, including `idle_clean`: a
    /// detached User Primary Workspace may be the only thing that names it, and the workspace's
    /// unsaved work is later captured against it.
    #[test]
    fn gc_keeps_delta_bound_to_idle_clean_workspace() {
        use crate::interface::{
            DiskAccounting, WorkerTier, WorkspaceClass, WorkspaceInfo, WorkspaceState,
        };
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let blob = store.put_blob(b"bound workspace content").unwrap();
        let bound = store
            .create_delta(
                Some("tmp"),
                vec![],
                test_base(dir.path()),
                vec![DeltaOp {
                    path: "f.txt".to_string(),
                    tier: OpTier::Blob,
                    key: "file:*".to_string(),
                    op: OpKind::PutBlob {
                        blob: blob.clone(),
                        executable: false,
                        base_hash: None,
                    },
                }],
                Provenance::new("a", "bound"),
            )
            .unwrap();
        assert!(store.delete_ref("tmp").unwrap());
        store
            .upsert_workspace(&WorkspaceInfo {
                workspace_id: "user-primary".into(),
                class: WorkspaceClass::UserPrimary,
                state: WorkspaceState::IdleClean,
                path: dir.path().join("ws").display().to_string(),
                bound_ref: None,
                bound_delta_id: Some(bound.id.0.clone()),
                owner_pid: None,
                deps_fingerprint: None,
                readiness: WorkerTier::Live,
                last_used_at: String::new(),
                idle_sec: 0,
                pending_writes: false,
                reuse_eligible: false,
                rss_mb: 0,
                disk: DiskAccounting {
                    logical_mb: 0.0,
                    physical_mb: 0.0,
                    shared_mb: 0.0,
                    unknown: true,
                },
            })
            .unwrap();
        let (pruned, _, _) = store.gc_prune_unreferenced(false).unwrap();
        assert_eq!(pruned, 0);
        assert!(store.get_delta(&bound.id).is_ok());
        assert!(store.cas().contains(&blob));
    }

    #[test]
    fn diagnostic_receipts_cannot_follow_a_reassigned_name_or_draft() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let selected = store
            .create_delta(
                Some("selected"),
                vec![],
                test_base(dir.path()),
                vec![],
                Provenance::new("t", "before"),
            )
            .unwrap();
        let other = store
            .create_delta(
                None,
                vec![],
                test_base(dir.path()),
                vec![],
                Provenance::new("t", "after"),
            )
            .unwrap();
        let drafts = VepoStore::open_drafts(dir.path()).unwrap();
        let head = drafts.start_draft("draft", &selected.id).unwrap();
        let record = |name, token| {
            store
                .record_diagnostic(name, &selected.id, token, &"metadata")
                .unwrap()
        };
        assert!(record("selected", None));
        assert!(record("draft", Some(&head.token)));
        assert!(!record("draft", Some("obsolete")));
        store.set_ref("selected", &other.id).unwrap();
        assert!(!record("selected", None));
        store.delete_ref("selected").unwrap();
        assert!(!record("selected", None));
        let counts: (u32, u32) = store
            .conn
            .query_row(
                "SELECT count(*),sum(current_at_exit) FROM virtual_diagnostics",
                [],
                |r| Ok((r.get(0)?, r.get(1)?)),
            )
            .unwrap();
        assert_eq!(counts, (5, 2));
    }

    #[test]
    fn while_refs_match_excludes_writers_until_publication_returns() {
        let dir = TempDir::new().unwrap();
        let publisher = VepoStore::init(dir.path()).unwrap();
        let writer = VepoStore::open(dir.path()).unwrap();
        writer.conn.busy_timeout(std::time::Duration::ZERO).unwrap();
        let chain = linear_history(&publisher, dir.path(), 3);
        let earlier = &chain[0].id;
        let replacement = &chain[1].id;
        let tip = &chain[2].id;
        writer.create_ref("other", earlier).unwrap();
        let expected = [("line", tip), ("other", earlier)];

        // A second connection attempts both moves from inside the callback.
        // Zero busy timeout makes exclusion deterministic without sleeps.
        let outcome = publisher
            .while_refs_match(&expected, || {
                for (name, pin) in expected {
                    let err = writer.cas_ref(name, pin, replacement).unwrap_err();
                    assert!(
                        matches!(err, StoreError::Sql(ref e)
                    if e.sqlite_error_code() == Some(rusqlite::ErrorCode::DatabaseBusy)),
                        "{err}"
                    );
                }
                "published"
            })
            .unwrap();
        assert_eq!(outcome, "published");
        for (name, pin) in expected {
            writer.cas_ref(name, pin, replacement).unwrap();
        }
    }

    #[test]
    fn while_refs_match_refuses_empty_moved_and_removed_inputs_before_publication() {
        let dir = TempDir::new().unwrap();
        let publisher = VepoStore::init(dir.path()).unwrap();
        let writer = VepoStore::open(dir.path()).unwrap();
        let chain = linear_history(&publisher, dir.path(), 2);
        let old = &chain[0].id;
        let tip = &chain[1].id;
        writer.create_ref("other", old).unwrap();
        let expected = [("line", tip), ("other", old)];
        let publish = || panic!("published stale or unguarded inputs");
        assert!(matches!(
            publisher.while_refs_match(&[], publish),
            Err(StoreError::Refused(_))
        ));
        writer.cas_ref("other", old, tip).unwrap();
        assert!(matches!(
            publisher.while_refs_match(&expected, publish),
            Err(StoreError::ConcurrentUpdate { name, expected, actual })
                if name == "other" && expected == old.as_str() && actual == tip.as_str()
        ));
        writer.delete_ref("other").unwrap();
        assert!(matches!(
            publisher.while_refs_match(&expected, publish),
            Err(StoreError::ConcurrentUpdate { name, actual, .. })
                if name == "other" && actual == "<missing>"
        ));
    }

    #[test]
    fn selected_ref_ids_reads_exact_names_at_one_snapshot() {
        let dir = TempDir::new().unwrap();
        let writer = VepoStore::init(dir.path()).unwrap();
        let reader = VepoStore::open_readonly(dir.path()).unwrap();
        let create = |name| {
            writer
                .create_delta(
                    Some(name),
                    vec![],
                    test_base(dir.path()),
                    vec![],
                    Provenance::new("t", name),
                )
                .unwrap()
                .id
        };
        let left = create("left");
        let right = create("right");
        let newer = create("other");
        let names = ["left", "right", "missing", left.as_str()]
            .into_iter()
            .inspect(|name| {
                if *name == "right" {
                    writer.set_ref("left", &newer).unwrap();
                    writer.set_ref("right", &newer).unwrap();
                }
            });
        let snapshot = reader.selected_ref_ids(names).unwrap();
        assert_eq!(snapshot.len(), 2);
        assert_eq!(snapshot["left"], left);
        assert_eq!(snapshot["right"], right);
        assert_eq!(reader.selected_ref_ids(["right"]).unwrap()["right"], newer);
    }

    #[test]
    fn pin_inputs_reads_one_snapshot_while_refs_move() {
        let dir = TempDir::new().unwrap();
        let reader = VepoStore::init(dir.path()).unwrap();
        let writer = VepoStore::open(dir.path()).unwrap();
        let create = |name| {
            writer
                .create_delta(
                    Some(name),
                    vec![],
                    test_base(dir.path()),
                    vec![],
                    Provenance::new("t", name),
                )
                .unwrap()
                .id
        };
        let a = create("left");
        let b = create("right");
        let c = create("replacement");

        // The original verification selected (A, B). During the refresh the
        // only real states are (A, C), (C, C), (C, B). Publish both moves
        // after the first lookup without relying on thread scheduling.
        writer.set_ref("right", &c).unwrap();
        let names = ["left", "right"].into_iter().inspect(|name| {
            if *name == "right" {
                writer.set_ref("left", &c).unwrap();
                writer.set_ref("right", &b).unwrap();
            }
        });
        let snapshot = reader.pin_input_iter(names).unwrap();
        assert_eq!(snapshot[0].id, a);
        assert_eq!(snapshot[1].id, c);

        let fresh = reader.pin_inputs(&["left", "right"]).unwrap();
        assert_eq!(fresh[0].id, c);
        assert_eq!(fresh[1].id, b);
    }

    #[test]
    fn variant_read_pin_keeps_exact_parent_and_blob_after_group_drop() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let collector = VepoStore::open(dir.path()).unwrap();
        let blob = store.put_blob(b"inherited").unwrap();
        let op = DeltaOp {
            path: "payload".into(),
            tier: OpTier::Blob,
            key: "file:*".into(),
            op: OpKind::PutBlob {
                blob: blob.clone(),
                executable: false,
                base_hash: None,
            },
        };
        let parent = store
            .create_delta(
                Some("source"),
                vec![],
                test_base(dir.path()),
                vec![op],
                Provenance::new("test", "parent"),
            )
            .unwrap();
        let child = Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            parent.ops.clone(),
            vec![],
            Provenance::new("test", "child"),
        );
        let group = {
            let _guard = store.acquire_pub_lock().unwrap();
            store
                .store_variant_group("source", &parent.id, &[("choice".into(), child.clone())])
                .unwrap()
        };
        // Resolving the immutable parent ID as a name would pin the wrong row.
        let decoy = store
            .create_delta(
                Some(parent.id.as_str()),
                vec![],
                parent.base.clone(),
                vec![],
                Provenance::new("test", "decoy"),
            )
            .unwrap();
        assert_eq!(store.resolve(parent.id.as_str()).unwrap(), decoy);
        let (selected, pins) = store
            .retain_variant_inputs(&group, &["choice".into()])
            .unwrap();
        assert_eq!(selected.as_slice(), std::slice::from_ref(&child));
        collector.drop_variant_group(&group).unwrap();
        assert!(collector.delete_ref("source").unwrap());
        assert!(collector.delete_ref(parent.id.as_str()).unwrap());
        collector.gc_prune_unreferenced(false).unwrap();
        assert!(matches!(
            store.get_delta(&decoy.id),
            Err(StoreError::NotFound(_))
        ));
        assert!(matches!(
            store.get_delta(&child.id),
            Err(StoreError::NotFound(_))
        ));
        assert_eq!(store.get_delta(&parent.id).unwrap(), parent);
        assert_eq!(store.get_blob(&blob).unwrap(), b"inherited");

        drop(pins);
        collector.gc_prune_unreferenced(false).unwrap();
        assert!(matches!(
            store.get_delta(&parent.id),
            Err(StoreError::NotFound(_))
        ));
        assert!(!store.cas().contains(&blob));
    }

    #[test]
    fn read_pins_survive_ref_loss_without_blocking_another_collector() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let collector = VepoStore::open(dir.path()).unwrap();
        let blob = store.put_blob(b"original").unwrap();
        let op = DeltaOp {
            path: "selected".into(),
            tier: OpTier::Blob,
            key: "file:*".into(),
            op: OpKind::PutBlob {
                blob: blob.clone(),
                executable: true,
                base_hash: None,
            },
        };
        let delta = store
            .create_delta(
                Some("job"),
                vec![],
                test_base(dir.path()),
                vec![op],
                Provenance::new("t", "input"),
            )
            .unwrap();
        let (inputs, pins) = store.retain_inputs(&["job", "job"]).unwrap();
        assert_eq!(inputs.len(), 2);
        let candidate = store
            .create_delta(
                None,
                vec![],
                test_base(dir.path()),
                vec![],
                Provenance::new("t", "candidate"),
            )
            .unwrap();
        pins.keep(&candidate).unwrap();
        collector.delete_ref("job").unwrap();
        let orphan = collector.put_blob(b"unrelated").unwrap();
        collector.gc_prune_unreferenced(false).unwrap();
        assert!(store.get_blob(&orphan).is_err());
        assert_eq!(store.get_delta(&delta.id).unwrap().id, delta.id);
        assert_eq!(store.get_blob(&blob).unwrap(), b"original");
        assert!(store.get_delta(&candidate.id).is_ok());
        drop(pins);
        collector.gc_prune_unreferenced(false).unwrap();
        assert!(store.get_delta(&delta.id).is_err());
        assert!(store.get_delta(&candidate.id).is_err());
        assert!(store.get_blob(&blob).is_err());
    }

    #[test]
    fn read_pins_reaped_after_owner_exit() {
        const CHILD: &str = "VEPO_TEST_PIN_CHILD";
        if let Some(path) = std::env::var_os(CHILD) {
            let store = VepoStore::open(PathBuf::from(path)).unwrap();
            let _held = store.retain_inputs(&["job"]).unwrap();
            // Exit without running destructors.
            std::process::exit(42);
        }
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let d = store
            .create_delta(
                Some("job"),
                vec![],
                test_base(dir.path()),
                vec![],
                Provenance::new("t", "input"),
            )
            .unwrap();
        let status = std::process::Command::new(std::env::current_exe().unwrap())
            .args(["--exact", "store::tests::read_pins_reaped_after_owner_exit"])
            .env(CHILD, dir.path())
            .status()
            .unwrap();
        assert_eq!(status.code(), Some(42));
        store.delete_ref("job").unwrap();
        let count = || {
            store
                .conn
                .query_row("SELECT COUNT(*) FROM pinned_gc_roots", [], |row| {
                    row.get::<_, i64>(0)
                })
                .unwrap()
        };
        assert_eq!(store.gc_prune_unreferenced(true).unwrap().0, 1);
        assert_eq!(count(), 1);
        assert!(store.get_delta(&d.id).is_ok());
        assert_eq!(store.gc_prune_unreferenced(false).unwrap().0, 1);
        assert_eq!(count(), 0);
    }

    #[test]
    fn read_pins_reject_silently_ignored_registration() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        store
            .create_delta(
                Some("job"),
                vec![],
                test_base(dir.path()),
                vec![],
                Provenance::new("t", "input"),
            )
            .unwrap();
        store.conn.execute_batch("CREATE TRIGGER refuse_pin BEFORE INSERT ON pinned_gc_roots BEGIN SELECT RAISE(IGNORE); END;").unwrap();
        assert!(store.retain_input("job").is_err());
    }

    #[test]
    fn read_pins_roll_back_the_whole_group_on_late_failure() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        for name in ["first", "second"] {
            store
                .create_delta(
                    Some(name),
                    vec![],
                    test_base(dir.path()),
                    vec![],
                    Provenance::new("t", name),
                )
                .unwrap();
        }
        // An audit row survives a compensating DELETE but not a rollback.
        store
            .conn
            .execute_batch(
                "CREATE TABLE registrations (id TEXT);
                 CREATE TRIGGER note_pin AFTER INSERT ON pinned_gc_roots
                 BEGIN INSERT INTO registrations VALUES (NEW.delta_id); END;
                 CREATE TRIGGER refuse_second BEFORE INSERT ON pinned_gc_roots
                 WHEN EXISTS (SELECT 1 FROM registrations)
                 BEGIN SELECT RAISE(IGNORE); END;",
            )
            .unwrap();
        assert!(store.retain_inputs(&["first", "second"]).is_err());
        let counts = || -> (i64, i64) {
            store
                .conn
                .query_row(
                    "SELECT (SELECT COUNT(*) FROM registrations),
                        (SELECT COUNT(*) FROM pinned_gc_roots)",
                    [],
                    |row| Ok((row.get(0)?, row.get(1)?)),
                )
                .unwrap()
        };
        assert_eq!(counts(), (0, 0));
        assert!(!fs::read_dir(&store.root).unwrap().any(|entry| entry
            .unwrap()
            .file_name()
            .to_string_lossy()
            .starts_with("gc-read-")));

        store
            .conn
            .execute_batch("DROP TRIGGER refuse_second")
            .unwrap();
        let (_, pins) = store.retain_inputs(&["first", "second"]).unwrap();
        assert_eq!(counts(), (2, 2));
        drop(pins);
        assert_eq!(counts(), (2, 0));
    }

    #[test]
    fn read_pins_unreadable_stops_sweep() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let blob = store.put_blob(b"must survive").unwrap();
        store
            .conn
            .execute_batch("DROP TABLE pinned_gc_roots")
            .unwrap();
        assert!(store.gc_prune_unreferenced(false).is_err());
        assert!(store.get_blob(&blob).is_ok());
    }

    #[test]
    fn gc_keeps_blobs_when_a_reachable_delta_cannot_be_read() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let blob = store.put_blob(b"only copy of this file").unwrap();
        let delta = store
            .create_delta(
                Some("kept"),
                vec![],
                test_base(dir.path()),
                vec![DeltaOp {
                    path: "a.txt".to_string(),
                    tier: OpTier::Blob,
                    key: "file:*".to_string(),
                    op: OpKind::PutBlob {
                        blob: blob.clone(),
                        executable: false,
                        base_hash: None,
                    },
                }],
                Provenance::new("test", "keep"),
            )
            .unwrap();
        // As if a newer binary had recorded an operation kind this one does not know.
        let ops: String = store
            .conn
            .query_row(
                "SELECT ops_json FROM deltas WHERE id = ?1",
                params![delta.id.as_str()],
                |r| get_json_col(r, 0),
            )
            .unwrap();
        assert!(ops.contains("put_blob") || ops.contains("PutBlob"), "{ops}");
        let unknown = ops
            .replacen("put_blob", "future_op", 1)
            .replacen("PutBlob", "FutureOp", 1);
        store
            .conn
            .execute(
                "UPDATE deltas SET ops_json = ?1 WHERE id = ?2",
                params![unknown, delta.id.as_str()],
            )
            .unwrap();

        let err = store.gc_prune_unreferenced(false).unwrap_err().to_string();
        assert!(
            err.contains(delta.id.as_str()) && err.contains("deleted nothing"),
            "{err}"
        );
        assert!(
            store.cas().contains(&blob),
            "gc swept a blob it could not rule out"
        );
    }

    #[test]
    fn gc_prune_unreferenced_prunes_orphan_deltas_and_blobs() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();

        let keep_blob = store.put_blob(b"keep this blob content").unwrap();
        let orphan_blob = store
            .put_blob(b"orphan blob that should be swept by gc")
            .unwrap();

        let keep_op = DeltaOp {
            path: "keep.txt".to_string(),
            tier: OpTier::Blob,
            key: "file:*".to_string(),
            op: OpKind::PutBlob {
                blob: keep_blob.clone(),
                executable: false,
                base_hash: None,
            },
        };
        let orphan_op = DeltaOp {
            path: "orphan.txt".to_string(),
            tier: OpTier::Blob,
            key: "file:*".to_string(),
            op: OpKind::PutBlob {
                blob: orphan_blob.clone(),
                executable: false,
                base_hash: None,
            },
        };

        // Create a reachable parent + child chain on ref "main-agent"
        let parent = store
            .create_delta(
                None,
                vec![],
                test_base(dir.path()),
                vec![keep_op],
                Provenance::new("a", "parent"),
            )
            .unwrap();
        let _child = store
            .create_delta(
                Some("main-agent"),
                vec![parent.id.clone()],
                test_base(dir.path()),
                vec![],
                Provenance::new("a", "child"),
            )
            .unwrap();

        // Create an unreachable delta referencing orphan_blob
        let orphan = store
            .create_delta(
                Some("temp-ref"),
                vec![],
                test_base(dir.path()),
                vec![orphan_op],
                Provenance::new("b", "orphan"),
            )
            .unwrap();
        assert!(store.delete_ref("temp-ref").unwrap());

        // Dry-run reports unreachable deltas without mutating SQLite or CAS.
        let (dry_deltas, dry_blobs, dry_bytes) = store.gc_prune_unreferenced(true).unwrap();
        assert_eq!(dry_deltas, 1);
        assert_eq!(dry_blobs, 0);
        assert_eq!(dry_bytes, 0);
        assert!(store.get_delta(&orphan.id).is_ok());
        assert!(store.cas().contains(&orphan_blob));

        let (deltas_pruned, blobs_pruned, bytes_freed) =
            store.gc_prune_unreferenced(false).unwrap();
        assert_eq!(deltas_pruned, 1);
        assert_eq!(blobs_pruned, 1);
        assert!(bytes_freed > 0);

        // Reachable parent & blob survive; orphan delta & blob are gone
        assert!(store.get_delta(&parent.id).is_ok());
        assert!(store.cas().contains(&keep_blob));
        assert!(store.get_delta(&orphan.id).is_err());
        assert!(!store.cas().contains(&orphan_blob));
    }

    #[test]
    fn data_01_gc_serializes_with_concurrent_publication() {
        use std::sync::atomic::{AtomicBool, Ordering};
        use std::sync::{Arc, Barrier};
        use std::time::Duration;

        let dir = TempDir::new().unwrap();
        let store1 = VepoStore::init(dir.path()).unwrap();

        // Seed an active ref "agent-a" and a pre-existing orphan delta + blob.
        let d0 = store1
            .create_delta(
                Some("agent-a"),
                vec![],
                test_base(dir.path()),
                vec![],
                Provenance::new("agent-a", "init"),
            )
            .unwrap();

        let orphan_blob = store1
            .put_blob(b"pre-existing orphan blob payload for gc")
            .unwrap();
        let orphan = store1
            .create_delta(
                Some("temp-orphan"),
                vec![],
                test_base(dir.path()),
                vec![DeltaOp {
                    path: "orphan.txt".to_string(),
                    tier: OpTier::Blob,
                    key: "file:*".to_string(),
                    op: OpKind::PutBlob {
                        blob: orphan_blob.clone(),
                        executable: false,
                        base_hash: None,
                    },
                }],
                Provenance::new("orphan", "orphan"),
            )
            .unwrap();
        assert!(store1.delete_ref("temp-orphan").unwrap());

        let barrier = Arc::new(Barrier::new(2));
        let gc_done = Arc::new(AtomicBool::new(false));
        let repo_path = dir.path().to_path_buf();
        let b2 = Arc::clone(&barrier);
        let gc_done_2 = Arc::clone(&gc_done);

        let gc_thread = std::thread::spawn(move || {
            let store2 = VepoStore::open(&repo_path).unwrap();
            b2.wait();
            let res = store2.gc_prune_unreferenced(false).unwrap();
            gc_done_2.store(true, Ordering::SeqCst);
            res
        });

        // Thread 1 holds the shared publication lock and stages a new CAS blob before
        // any delta or ref references it.
        let pub_guard = store1.acquire_pub_lock().unwrap();
        let new_payload = b"concurrently published payload that must survive gc";
        let new_blob = store1.put_blob(new_payload).unwrap();

        // Release Thread 2 to start GC while Thread 1 still holds pub_guard.
        barrier.wait();
        std::thread::sleep(Duration::from_millis(80));
        #[cfg(unix)]
        assert!(
            !gc_done.load(Ordering::SeqCst),
            "GC must wait while publication holds LOCK_SH"
        );

        // Commit the new child delta referencing new_blob and advance "agent-a",
        // then release pub_guard so GC can proceed.
        let d1 = Delta::new(
            vec![d0.id.clone()],
            test_base(dir.path()),
            vec![DeltaOp {
                path: "new.txt".to_string(),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::PutBlob {
                    blob: new_blob.clone(),
                    executable: false,
                    base_hash: None,
                },
            }],
            vec![],
            Provenance::new("agent-a", "publish"),
        );
        store1
            .put_delta_and_cas_ref(&d1, "agent-a", &d0.id)
            .unwrap();
        drop(pub_guard);

        let (deltas_pruned, blobs_pruned, bytes_freed) = gc_thread.join().unwrap();
        assert_eq!(deltas_pruned, 1);
        assert_eq!(blobs_pruned, 1);
        assert!(bytes_freed > 0);

        // New ref, delta, and CAS blob survive intact; pre-existing orphan is reclaimed.
        assert_eq!(store1.get_ref_id("agent-a").unwrap(), Some(d1.id.clone()));
        assert!(store1.get_delta(&d1.id).is_ok());
        assert_eq!(store1.get_blob(&new_blob).unwrap(), new_payload);
        assert!(store1.get_delta(&orphan.id).is_err());
        assert!(!store1.cas().contains(&orphan_blob));
    }

    #[test]
    fn data_05_delete_ref_if_matches_preserves_advanced_ref() {
        let dir = TempDir::new().unwrap();
        let store1 = VepoStore::init(dir.path()).unwrap();
        let store2 = VepoStore::open(dir.path()).unwrap();

        let a = store1
            .create_delta(
                Some("agent-x"),
                vec![],
                test_base(dir.path()),
                vec![],
                Provenance::new("agent-x", "empty-a"),
            )
            .unwrap();

        // Advance ref A -> B on connection 2.
        let b = Delta::new(
            vec![a.id.clone()],
            test_base(dir.path()),
            vec![],
            vec![],
            Provenance::new("agent-x", "advance-b"),
        );
        store2.put_delta_and_cas_ref(&b, "agent-x", &a.id).unwrap();

        let logs_before = store1.list_op_log(50, Some("agent-x")).unwrap();

        // Connection 1 attempts conditional delete with stale expected_id A -> must return false.
        let deleted_stale = store1.delete_ref_if_matches("agent-x", &a.id).unwrap();
        assert!(!deleted_stale);
        assert_eq!(store1.get_ref_id("agent-x").unwrap(), Some(b.id.clone()));

        // No deletion entry logged in op_log.
        let logs_after_stale = store1.list_op_log(50, Some("agent-x")).unwrap();
        assert_eq!(logs_after_stale.len(), logs_before.len());
        assert!(logs_after_stale.iter().all(|e| e.action != "delete"));

        // Conditional delete with current expected_id B -> succeeds and logs deletion.
        let deleted_cur = store1.delete_ref_if_matches("agent-x", &b.id).unwrap();
        assert!(deleted_cur);
        assert_eq!(store1.get_ref_id("agent-x").unwrap(), None);

        let logs_after_del = store1.list_op_log(50, Some("agent-x")).unwrap();
        assert_eq!(logs_after_del.len(), logs_before.len() + 1);
        assert_eq!(logs_after_del[0].action, "delete");
        assert_eq!(
            logs_after_del[0].old_delta_id.as_deref(),
            Some(b.id.as_str())
        );
        assert_eq!(logs_after_del[0].new_delta_id, None);
    }

    #[test]
    fn medium_declaration_ops_use_zstd_and_survive_gc() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let keep = store.put_blob(b"fixture").unwrap();
        let orphan = store.put_blob(b"unused").unwrap();
        let body = "    value += 1;\n".repeat(128);
        let base = format!("export function total(value: number) {{\n{body}    return value;\n}}");
        let ops = vec![
            DeltaOp {
                path: "src/math.ts".into(),
                tier: OpTier::Structural,
                key: "decl:total#body".into(),
                op: OpKind::ReplaceDecl {
                    symbol: "total".into(),
                    base_hash: HashId::from_bytes(base.as_bytes()).0,
                    text: base.replace("return value;", "return value + 1;"),
                    base_text: Some(base),
                },
            },
            DeltaOp {
                path: "fixture.bin".into(),
                tier: OpTier::Blob,
                key: "file:*".into(),
                op: OpKind::PutBlob {
                    blob: keep.clone(),
                    executable: false,
                    base_hash: None,
                },
            },
        ];
        let raw = serde_json::to_vec(&ops).unwrap();
        assert!((1024..8192).contains(&raw.len()));
        let delta = store
            .create_delta(
                Some("medium"),
                vec![],
                test_base(dir.path()),
                ops,
                Provenance::new("test", "edit total"),
            )
            .unwrap();

        let frame: Vec<u8> = store
            .conn
            .query_row(
                "SELECT ops_json FROM deltas WHERE id = ?1",
                [delta.id.as_str()],
                |row| row.get(0),
            )
            .unwrap();
        assert!(frame.starts_with(&ZSTD_MAGIC));
        assert!(frame.len() < raw.len() / 2);
        assert_eq!(zstd::decode_all(frame.as_slice()).unwrap(), raw);
        let refs = store.list_ref_summaries().unwrap();
        assert_eq!(refs.len(), 1);
        assert_eq!(refs[0].summary.as_ref().unwrap().ops, 2);

        let (deltas, blobs, _) = store.gc_prune_unreferenced(false).unwrap();
        assert_eq!((deltas, blobs), (0, 1));
        assert!(store.cas().contains(&keep));
        assert!(!store.cas().contains(&orphan));
        let loaded = store.resolve("medium").unwrap();
        assert_eq!(loaded.id, delta.id);
        assert_eq!(loaded.ops, delta.ops);
    }

    #[test]
    fn large_ops_json_is_zstd_compressed_and_gc_safe() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();

        let keep_blob = store
            .put_blob(b"referenced by compressed ops_json delta")
            .unwrap();
        let orphan_blob = store
            .put_blob(b"unreferenced orphan blob for gc verification")
            .unwrap();

        let ops: Vec<DeltaOp> = (0..300)
            .map(|i| DeltaOp {
                path: format!("packages/service/src/generated/module_{i:04}.rs"),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::PutBlob {
                    blob: keep_blob.clone(),
                    executable: false,
                    base_hash: None,
                },
            })
            .collect();
        let raw_json = serde_json::to_string(&ops).unwrap();
        assert!(
            raw_json.len() > 32 * 1024,
            "expected > 32 KiB raw ops_json, got {} bytes",
            raw_json.len()
        );

        let delta = store
            .create_delta(
                Some("big-delta"),
                vec![],
                test_base(dir.path()),
                ops,
                Provenance::new("agent-zstd", "large delta"),
            )
            .unwrap();

        // 1. Stored SQLite cell is a zstd-compressed BLOB with >= 5x compression.
        let stored_val: rusqlite::types::Value = store
            .conn
            .query_row(
                "SELECT ops_json FROM deltas WHERE id = ?1",
                params![delta.id.as_str()],
                |r| r.get(0),
            )
            .unwrap();
        match stored_val {
            rusqlite::types::Value::Blob(bytes) => {
                assert!(
                    bytes.starts_with(&ZSTD_MAGIC),
                    "expected zstd magic header in compressed ops_json BLOB"
                );
                assert!(
                    raw_json.len() >= bytes.len() * 5,
                    "expected >= 5x compression: raw={} bytes, compressed={} bytes",
                    raw_json.len(),
                    bytes.len()
                );
            }
            other => panic!("expected ops_json to be stored as compressed BLOB, got {other:?}"),
        }

        // 2. get_delta (and resolve via ref) round-trips the exact Delta losslessly.
        let loaded = store.get_delta(&delta.id).unwrap();
        assert_eq!(loaded.id, delta.id);
        assert_eq!(loaded.parents, delta.parents);
        assert_eq!(loaded.base.repo_root, delta.base.repo_root);
        assert_eq!(loaded.base.git_oid, delta.base.git_oid);
        assert_eq!(loaded.ops, delta.ops);
        assert_eq!(loaded.conflicts.len(), delta.conflicts.len());
        assert_eq!(loaded.provenance.author, delta.provenance.author);
        assert_eq!(loaded.provenance.message, delta.provenance.message);

        let resolved = store.resolve("big-delta").unwrap();
        assert_eq!(resolved.id, delta.id);
        assert_eq!(resolved.ops, delta.ops);

        // 3. GC discovers blob references inside compressed ops_json rows and never sweeps them.
        let (deltas_pruned, blobs_pruned, bytes_freed) =
            store.gc_prune_unreferenced(false).unwrap();
        assert_eq!(deltas_pruned, 0);
        assert_eq!(blobs_pruned, 1);
        assert!(bytes_freed > 0);
        assert!(
            store.cas().contains(&keep_blob),
            "GC must preserve blobs referenced inside compressed ops_json"
        );
        assert!(!store.cas().contains(&orphan_blob));
        assert_eq!(store.get_delta(&delta.id).unwrap().ops, delta.ops);
    }

    /// A ref `line` with `len` revisions, oldest first; revision `i` has `i` ops.
    fn linear_history(store: &VepoStore, dir: &Path, len: usize) -> Vec<Delta> {
        let blob = store.put_blob(b"x").unwrap();
        let root = store
            .create_root_delta(
                "line",
                test_base(dir),
                vec![],
                Provenance::new("t", "root"),
                false,
            )
            .unwrap();
        let mut chain = vec![root];
        for i in 1..len {
            let tip = chain.last().unwrap();
            let mut ops = tip.ops.clone();
            ops.push(put_file_op(&format!("f{i}.txt"), &blob));
            let next = store
                .create_delta(
                    Some("line"),
                    vec![tip.id.clone()],
                    tip.base.clone(),
                    ops,
                    Provenance::new("t", format!("edit {i}")),
                )
                .unwrap();
            chain.push(next);
        }
        chain
    }

    fn redo_depth(store: &VepoStore, name: &str) -> i64 {
        store
            .conn
            .query_row(
                "SELECT count(*) FROM ref_redo_stack WHERE ref_name = ?1",
                [name],
                |r| r.get(0),
            )
            .unwrap()
    }

    #[test]
    fn fork_many_checks_the_source_and_all_destinations_before_publication() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 2);
        let (old, tip) = (&chain[0].id, &chain[1].id);
        let names = ["alpha".into(), "beta".into()];
        assert!(matches!(
            store.fork_many("line", &names, Some(old)),
            Err(StoreError::ConcurrentUpdate { expected, actual, .. })
                if expected == old.0 && actual == tip.0
        ));
        assert!(store.fork_many("line", &[], None).is_err());
        for bad in ["alpha", "bad..name", tip.as_str()] {
            assert!(store
                .fork_many("line", &["alpha".into(), bad.into()], None)
                .is_err());
        }
        assert!(matches!(
            store.fork_many("line", &["alpha".into(), "line".into()], None),
            Err(StoreError::RefExists(name)) if name == "line"
        ));
        assert_eq!(
            store.list_refs().unwrap(),
            vec![("line".into(), tip.clone())]
        );
        assert!(store.list_op_log(10, Some("alpha")).unwrap().is_empty());

        // Legacy exact names normally take precedence, even over a full ID.
        store.set_ref(old.as_str(), tip).unwrap();
        assert_eq!(store.resolve(old.as_str()).unwrap().id, *tip);
        assert!(matches!(
            store.fork_many(old.as_str(), &names, Some(tip)),
            Err(StoreError::Refused(_))
        ));
        let result = store
            .fork_many(&tip.0.to_ascii_uppercase(), &names, None)
            .unwrap();
        assert_eq!(result.id, *tip);
        for name in &names {
            assert_eq!(store.resolve(name).unwrap().id, *tip);
            let entries = store.list_op_log(10, Some(name)).unwrap();
            assert_eq!(entries.len(), 1);
            assert_eq!(entries[0].action, "create");
            assert_eq!(entries[0].old_delta_id, None);
            assert_eq!(entries[0].new_delta_id.as_deref(), Some(tip.as_str()));
        }
    }

    #[test]
    fn variants_require_a_guarded_source_and_direct_children() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 2);
        let (old, tip) = (&chain[0], &chain[1]);
        let child = |parents, base| {
            Delta::new(
                parents,
                base,
                tip.ops.clone(),
                vec![],
                Provenance::new("test", "child"),
            )
        };
        let valid = child(vec![tip.id.clone()], tip.base.clone());
        let first = ("first".to_string(), valid.clone());
        let publish = |from: &str, expected: &DeltaId, name: &str, delta: Delta| {
            store.put_variants(from, expected, &[first.clone(), (name.into(), delta)])
        };
        assert!(store.put_variants("line", &tip.id, &[]).is_err());
        assert!(matches!(
            publish("line", &old.id, "last", valid.clone()),
            Err(StoreError::ConcurrentUpdate { .. })
        ));
        store.set_ref(old.id.as_str(), &tip.id).unwrap();
        assert!(matches!(
            publish(old.id.as_str(), &tip.id, "last", valid.clone()),
            Err(StoreError::Refused(_))
        ));
        for name in ["first", "bad..name", "line", tip.id.as_str()] {
            assert!(publish("line", &tip.id, name, valid.clone()).is_err());
        }
        let mut wrong_base = tip.base.clone();
        wrong_base.repo_root.push_str("/other");
        let mut wrong_id = valid.clone();
        wrong_id.id = old.id.clone();
        for bad in [
            child(vec![old.id.clone()], tip.base.clone()),
            child(vec![tip.id.clone(), old.id.clone()], tip.base.clone()),
            child(vec![tip.id.clone()], wrong_base),
            wrong_id,
        ] {
            assert!(publish("line", &tip.id, "last", bad).is_err());
        }
        assert_eq!(store.resolve("line").unwrap(), *tip);
        assert!(store.get_ref_id("first").unwrap().is_none());
        assert!(store.list_op_log(10, Some("first")).unwrap().is_empty());
        assert!(matches!(
            store.get_delta(&valid.id),
            Err(StoreError::NotFound(_))
        ));
    }

    #[test]
    fn variants_roll_back_children_parents_refs_and_history_together() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 2);
        let tip = &chain[1];
        let blob = store.put_blob(b"variant").unwrap();
        let variants = ["first", "last"].map(|name| {
            let mut ops = tip.ops.clone();
            ops.push(put_file_op(name, &blob));
            (
                name.to_string(),
                Delta::new(
                    vec![tip.id.clone()],
                    tip.base.clone(),
                    ops,
                    vec![],
                    Provenance::new("test", name),
                ),
            )
        });
        store.push_redo("first", &chain[0].id).unwrap();
        // Disable FK enforcement so a skipped Delta insert must be detected
        // even on a connection where its parent edge can be written.
        store
            .conn
            .execute_batch("PRAGMA foreign_keys = OFF")
            .unwrap();
        let last = variants[1].1.id.as_str();
        for (table, predicate) in [
            ("deltas", format!("NEW.id = '{last}'")),
            ("delta_parents", format!("NEW.delta_id = '{last}'")),
            ("op_log", "NEW.ref_name = 'last'".to_owned()),
        ] {
            store
                .conn
                .execute_batch(&format!(
                    "CREATE TRIGGER refuse_last BEFORE INSERT ON {table}
                 WHEN {predicate} BEGIN SELECT RAISE(IGNORE); END;"
                ))
                .unwrap();
            assert!(store.put_variants("line", &tip.id, &variants).is_err());
            for (name, child) in &variants {
                assert!(matches!(
                    store.get_delta(&child.id),
                    Err(StoreError::NotFound(_))
                ));
                assert_eq!(
                    store
                        .conn
                        .query_row(
                            "SELECT count(*) FROM delta_parents WHERE delta_id = ?1",
                            [child.id.as_str()],
                            |r| r.get::<_, i64>(0)
                        )
                        .unwrap(),
                    0
                );
                assert!(store.get_ref_id(name).unwrap().is_none());
                assert!(store.list_op_log(10, Some(name)).unwrap().is_empty());
            }
            assert_eq!(redo_depth(&store, "first"), 1);
            store
                .conn
                .execute_batch("DROP TRIGGER refuse_last")
                .unwrap();
        }
        // A child already persisted without a name is a legitimate no-op
        // for both INSERTs. The batch can still publish its new name.
        store.put_delta(&variants[1].1).unwrap();
        store.put_variants("line", &tip.id, &variants).unwrap();
        assert_eq!(redo_depth(&store, "first"), 0);
        for (name, child) in &variants {
            assert_eq!(store.resolve(name).unwrap(), *child);
            let log = store.list_op_log(10, Some(name)).unwrap();
            assert_eq!(log.len(), 1);
            assert_eq!(log[0].action, "create");
            assert_eq!(log[0].new_delta_id.as_deref(), Some(child.id.as_str()));
        }
        assert_eq!(store.resolve("line").unwrap(), *tip);
    }

    #[test]
    fn fork_many_rolls_back_refs_history_and_redo_on_late_log_failure() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 2);
        let names = ["first".into(), "last".into()];
        store.push_redo("first", &chain[0].id).unwrap();
        store
            .conn
            .execute_batch(
                "CREATE TRIGGER refuse_last BEFORE INSERT ON op_log
                 WHEN NEW.ref_name = 'last' BEGIN SELECT RAISE(IGNORE); END;",
            )
            .unwrap();
        let tip = &chain[1].id;
        assert!(store.fork_many("line", &names, Some(tip)).is_err());
        for name in &names {
            assert!(store.get_ref_id(name).unwrap().is_none());
            assert!(store.list_op_log(10, Some(name)).unwrap().is_empty());
        }
        assert_eq!(redo_depth(&store, "first"), 1);
        store
            .conn
            .execute_batch("DROP TRIGGER refuse_last")
            .unwrap();
        assert_eq!(store.fork_many("line", &names, Some(tip)).unwrap().id, *tip);
        assert_eq!(redo_depth(&store, "first"), 0);
    }

    #[test]
    fn rewind_refuses_a_delta_id_instead_of_creating_a_ref_named_after_it() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 3);
        let tip = &chain[2].id;
        for given in [tip.as_str(), tip.short(), &tip.as_str()[..10]] {
            let text = store.rewind(given, 1).unwrap_err().to_string();
            assert!(text.starts_with("IMMUTABLE_TARGET"), "{text}");
            assert!(text.contains(&format!("vepo fork {given} <ref>")), "{text}");
        }
        assert!(matches!(
            store.rewind("no-such-ref", 1),
            Err(StoreError::NotFound(_))
        ));
        let refs = store.list_refs().unwrap();
        assert_eq!(refs, vec![("line".to_string(), tip.clone())]);
    }

    #[test]
    fn rewind_past_the_root_is_refused_and_moves_nothing() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 3);
        let log_len = store.list_op_log(50, None).unwrap().len();

        let err = store.rewind("line", 3).unwrap_err().to_string();
        assert!(err.contains("cannot rewind `line` by 3"), "{err}");
        assert!(err.contains("only 2 earlier revisions exist"), "{err}");
        assert!(err.contains(chain[0].id.short()), "{err}");
        assert_eq!(store.get_ref_id("line").unwrap().unwrap(), chain[2].id);
        assert_eq!(store.list_op_log(50, None).unwrap().len(), log_len);
        assert_eq!(redo_depth(&store, "line"), 0);

        // Exactly to the root is allowed; one more from there says so.
        assert_eq!(store.rewind("line", 2).unwrap().id, chain[0].id);
        let err = store.rewind("line", 1).unwrap_err().to_string();
        assert!(err.contains("already at its root"), "{err}");
        // Zero steps is a no-op, not a history entry.
        let log_len = store.list_op_log(50, None).unwrap().len();
        assert_eq!(store.rewind("line", 0).unwrap().id, chain[0].id);
        assert_eq!(store.list_op_log(50, None).unwrap().len(), log_len);
    }

    #[test]
    fn unrecord_without_a_matching_op_fails_and_writes_nothing() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 3);
        let count = |table: &str| -> i64 {
            store
                .conn
                .query_row(&format!("SELECT count(*) FROM {table}"), [], |r| r.get(0))
                .unwrap()
        };
        let before = (count("deltas"), count("op_log"));

        for (path, key) in [("nope.txt", "file:*"), ("f1.txt", "decl:nope")] {
            let err = store
                .unrecord_op("line", path, key, Some("line"))
                .unwrap_err();
            let text = err.to_string();
            assert!(
                text.contains(&format!("no operation `{path}::{key}` in `line`")),
                "{text}"
            );
            assert!(text.contains("nothing changed"), "{text}");
        }
        assert_eq!((count("deltas"), count("op_log")), before);
        assert_eq!(store.get_ref_id("line").unwrap().unwrap(), chain[2].id);

        // A real match still works and moves the ref.
        let next = store
            .unrecord_op("line", "f1.txt", "file:*", Some("line"))
            .unwrap();
        assert_eq!(next.ops.len(), 1);
        assert_eq!(store.get_ref_id("line").unwrap().unwrap(), next.id);
    }

    #[test]
    fn resolve_reports_ambiguous_prefixes_and_requires_eight_hex_digits() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 2);
        let tip = chain[1].id.as_str();

        // Full ID, the printed 12-digit form and the 8-digit minimum all resolve, in any case.
        for given in [tip, &tip[..12], &tip[..8]] {
            assert_eq!(store.resolve(given).unwrap().id, chain[1].id, "{given}");
            let upper = given.to_ascii_uppercase();
            assert_eq!(store.resolve(&upper).unwrap().id, chain[1].id, "{upper}");
        }
        // Shorter prefixes are not targets, even when exactly one Delta matches.
        for given in [&tip[..1], &tip[..4], &tip[..7]] {
            let err = store.resolve(given).unwrap_err();
            assert!(matches!(err, StoreError::NotFound(_)), "{given}: {err}");
            assert!(err.to_string().contains("at least 8 hex digits"), "{err}");
        }
        // Names that are not hex stay plain `NotFound`, so callers can still try Git.
        for given in ["HEAD", "main", "zz", "d_12345678", "abc%", "a_c"] {
            let err = store.resolve(given).unwrap_err();
            assert!(matches!(err, StoreError::NotFound(_)), "{given}: {err}");
            assert_eq!(err.to_string(), format!("delta or ref not found: {given}"));
        }

        // Four more Deltas sharing the tip's first 10 hex digits.
        for n in 0..4 {
            let twin = format!("{}{}", &tip[..10], format!("{n:x}").repeat(54));
            store
                .conn
                .execute(
                    "INSERT INTO deltas (id, base_json, ops_json, conflicts_json, prov_json, created_at)
                     SELECT ?1, base_json, ops_json, conflicts_json, prov_json, created_at
                     FROM deltas WHERE id = ?2",
                    params![twin, tip],
                )
                .unwrap();
        }
        let given = &tip[..10];
        let text = store.resolve(given).unwrap_err().to_string();
        assert!(text.starts_with("AMBIGUOUS_TARGET"), "{text}");
        assert!(!text.contains("not found"), "{text}");
        assert!(text.contains("matches 5 Deltas"), "{text}");
        // The typed prefix once, then three candidates and a marker that there are more.
        assert_eq!(text.matches(given).count(), 4, "{text}");
        assert!(text.contains(", ...)"), "{text}");
        assert!(text.contains("use a longer prefix"), "{text}");
        // A longer prefix or the full ID still picks one, and a ref of that name wins outright.
        assert_eq!(store.resolve(tip).unwrap().id, chain[1].id);
        store.set_ref(given, &chain[0].id).unwrap();
        assert_eq!(store.resolve(given).unwrap().id, chain[0].id);
    }

    #[test]
    fn redo_restores_what_rewind_and_undo_moved_away_from() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 4);
        let head = |s: &VepoStore| s.get_ref_id("line").unwrap().unwrap();

        assert_eq!(store.redo_op("line").unwrap(), None);

        // One redo per rewind, most recent first, however many steps each rewind took.
        store.rewind("line", 2).unwrap();
        store.rewind("line", 1).unwrap();
        assert_eq!(head(&store), chain[0].id);
        assert_eq!(
            store.redo_op("line").unwrap(),
            Some((chain[0].id.clone(), chain[1].id.clone()))
        );
        assert_eq!(
            store.redo_op("line").unwrap(),
            Some((chain[1].id.clone(), chain[3].id.clone()))
        );
        assert_eq!(head(&store), chain[3].id);
        assert_eq!(store.redo_op("line").unwrap(), None);
        let actions: Vec<String> = store
            .list_op_log(4, Some("line"))
            .unwrap()
            .into_iter()
            .map(|e| e.action)
            .collect();
        assert_eq!(actions, ["redo", "redo", "rewind", "rewind"]);

        // `undo` of the latest op is redoable too.
        store.undo_op(None, Some("line"), false).unwrap();
        assert_eq!(head(&store), chain[1].id);
        assert_eq!(
            store.redo_op("line").unwrap(),
            Some((chain[1].id.clone(), chain[3].id.clone()))
        );

        // Redo targets are GC roots while they are on the stack.
        store.rewind("line", 3).unwrap();
        store.gc_prune_unreferenced(false).unwrap();
        assert!(store.get_delta(&chain[3].id).is_ok());

        // A redo on an ID is refused like any other ref move.
        let err = store.redo_op(chain[3].id.short()).unwrap_err().to_string();
        assert!(err.starts_with("IMMUTABLE_TARGET"), "{err}");
    }

    #[test]
    fn a_new_write_or_a_delete_clears_the_redo_stack() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let chain = linear_history(&store, dir.path(), 3);

        // New work on the rewound ref: the rewound-away head is no longer redoable.
        store.rewind("line", 1).unwrap();
        assert_eq!(redo_depth(&store, "line"), 1);
        let fresh = store
            .create_delta(
                Some("line"),
                vec![chain[1].id.clone()],
                chain[1].base.clone(),
                vec![],
                Provenance::new("t", "new work"),
            )
            .unwrap();
        assert_eq!(redo_depth(&store, "line"), 0);
        assert_eq!(store.redo_op("line").unwrap(), None);
        assert_eq!(store.get_ref_id("line").unwrap().unwrap(), fresh.id);

        // Rebinding a ref to the ID it already has is not new work.
        store.rewind("line", 1).unwrap();
        store.set_ref("line", &chain[1].id).unwrap();
        assert_eq!(redo_depth(&store, "line"), 1);

        // Deleting the ref drops its stack, so a later ref of that name starts clean.
        assert!(store.delete_ref("line").unwrap());
        assert_eq!(redo_depth(&store, "line"), 0);
        store.set_ref("line", &chain[0].id).unwrap();
        assert_eq!(store.redo_op("line").unwrap(), None);
        store.rewind("other", 1).unwrap_err();
    }

    #[test]
    fn gc_fails_closed_on_corrupt_verdict_record_json() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let base = BaseRef {
            repo_root: dir.path().display().to_string(),
            git_oid: "0123456789abcdef0123456789abcdef01234567".into(),
        };
        let pinned = store
            .create_delta(
                None,
                vec![],
                base.clone(),
                vec![],
                Provenance::new("t", "pinned"),
            )
            .unwrap();
        let cand = store
            .create_delta(
                None,
                vec![],
                base,
                vec![],
                Provenance::new("t", "candidate"),
            )
            .unwrap();
        store
            .conn
            .execute(
                "INSERT INTO verdicts (verdict_id, candidate_delta_id, pinned_tree_oid, pinned_base_oid, policy_digest, deps_fingerprint, env_fingerprint, mode, verdict, record_json, created_at) \
                 VALUES (?1, ?2, 't', 'b', 'p', 'd', 'e', 'standard', 'passed', '{not-valid-json', '2027-01-01T00:00:00Z')",
                params!["v_corrupt", cand.id.0.as_str()],
            )
            .unwrap();

        let err = store.gc_prune_unreferenced(false).unwrap_err();
        assert!(
            err.to_string().contains("verdict record"),
            "expected fail-closed verdict error, got: {err}"
        );
        assert!(
            store.get_delta(&pinned.id).is_ok(),
            "GC must abort before deleting deltas when verdict roots cannot be read"
        );
        assert!(store.get_delta(&cand.id).is_ok());
    }
}

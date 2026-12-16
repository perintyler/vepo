use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fmt;
use std::path::{Component, Path};
use thiserror::Error;

#[derive(Debug, Error, Clone, PartialEq, Eq)]
pub enum PathError {
    #[error("path cannot be empty")]
    Empty,
    #[error("path must be relative, got absolute path: {0}")]
    Absolute(String),
    #[error("path contains disallowed traversal or special component: {0}")]
    Traversal(String),
    #[error("path targets reserved metadata directory (.git or .vepo): {0}")]
    Reserved(String),
    #[error("path contains invalid characters: {0}")]
    InvalidChars(String),
}

/// Exact root-level bookkeeping files vepo writes into a Slot directory.
/// They are never user content; any other `.vepo-slot-*` path (e.g. a user-tracked
/// `.vepo-slot-notes`) is treated as ordinary repository content.
pub const SLOT_MARKER_FILES: &[&str] = &[
    ".vepo-skeleton-ready",
    ".vepo-slot-dirty",
    ".vepo-slot-applied",
    ".vepo-slot-dep-key",
    ".vepo-slot-cookie",
    ".vepo-slot-exchange",
    ".vepo-slot-meta",
    ".vepo-slot-btrfs",
    ".vepo-slot-intent-added",
    ".vepo-slot-quarantined",
];

/// True for the exact root-level bookkeeping files vepo itself writes into a Slot root
/// (see [`SLOT_MARKER_FILES`]). They are never user content: a Delta op on one of these
/// paths is an old capture accident, not an edit.
pub fn is_slot_marker_path(path: &str) -> bool {
    SLOT_MARKER_FILES.contains(&path) || path.starts_with(".vepo-slot-exchange/")
}

/// Strictly validate and normalize a repo-relative POSIX path.
/// Rejects absolute paths, `..`, `.`, backslashes, null bytes, and `.git`/`.vepo` segments.
pub fn validate_rel_path(raw: &str) -> Result<String, PathError> {
    if raw.is_empty() {
        return Err(PathError::Empty);
    }
    if raw.contains('\0') || raw.contains('\\') {
        return Err(PathError::InvalidChars(raw.to_string()));
    }
    if raw.starts_with('/') {
        return Err(PathError::Absolute(raw.to_string()));
    }
    let p = Path::new(raw);
    let mut parts = Vec::new();
    for comp in p.components() {
        match comp {
            Component::Normal(os) => {
                let s = os.to_string_lossy();
                if s == ".git" || s == ".vepo" {
                    return Err(PathError::Reserved(raw.to_string()));
                }
                parts.push(s.into_owned());
            }
            Component::CurDir | Component::ParentDir => {
                return Err(PathError::Traversal(raw.to_string()));
            }
            Component::RootDir | Component::Prefix(_) => {
                return Err(PathError::Absolute(raw.to_string()));
            }
        }
    }
    if parts.is_empty() {
        return Err(PathError::Empty);
    }
    Ok(parts.join("/"))
}

/// BLAKE3 content hash (hex-encoded, 64 chars).
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
pub struct HashId(pub String);

impl HashId {
    pub fn from_bytes(data: &[u8]) -> Self {
        let hash = if data.len() >= 256 * 1024 {
            let mut hasher = blake3::Hasher::new();
            hasher.update_rayon(data);
            hasher.finalize()
        } else {
            blake3::hash(data)
        };
        Self(hash.to_hex().to_string())
    }

    pub fn short(&self) -> &str {
        &self.0[..self.0.len().min(12)]
    }

    pub fn as_str(&self) -> &str {
        &self.0
    }
}

impl fmt::Display for HashId {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.0)
    }
}

pub type BlobId = HashId;
pub type DeltaId = HashId;

/// Immutable reference to the base repository state.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct BaseRef {
    pub repo_root: String,
    pub git_oid: String,
}

/// Operation fidelity tier.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
pub enum OpTier {
    /// Tier 1: Commutative structural CST / key-path operation.
    Structural = 1,
    /// Tier 2: Content-addressed anchored hunk operation.
    Anchored = 2,
    /// Tier 3: Raw content-addressed blob or filesystem operation.
    Blob = 3,
}

/// Specific semantic or filesystem mutation.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case")]
pub enum OpKind {
    // --- Tier 1: Commutative Structural Ops ---
    /// Add an import (or specific imported symbol from a module).
    AddImport {
        module: String,
        symbol: Option<String>,
        text: String,
        /// Optional preceding base import key (or `Some("")` for before-first-import; `None` for unanchored).
        #[serde(default, skip_serializing_if = "Option::is_none")]
        after_import: Option<String>,
    },
    /// Remove an import (or specific imported symbol from a module).
    RemoveImport {
        module: String,
        symbol: Option<String>,
        base_hash: Option<String>,
    },
    /// Add a new top-level declaration (function, class, struct, interface, etc.).
    AddDecl {
        symbol: String,
        text: String,
        /// Optional preceding sibling symbol so new declarations stay where authored instead of jumping to EOF.
        #[serde(default, skip_serializing_if = "Option::is_none")]
        after_symbol: Option<String>,
    },
    /// Remove a top-level declaration by symbol name.
    RemoveDecl {
        symbol: String,
        base_hash: String,
    },
    /// Replace a top-level declaration's body (anchored by symbol, not line number).
    ReplaceDecl {
        symbol: String,
        base_hash: String,
        text: String,
        /// Optional base declaration text enabling commutative/associative N-way line diff3 fallback.
        #[serde(default, skip_serializing_if = "Option::is_none")]
        base_text: Option<String>,
    },
    /// Replace or set the leading docstring / JSDoc attached to a symbol.
    ReplaceDoc {
        symbol: String,
        base_hash: Option<String>,
        text: String,
    },
    /// Set a key in a structured config file (JSON/TOML/YAML) by RFC 6901 JSON Pointer.
    SetKey {
        key_path: String,
        value_json: String,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        base_value_json: Option<String>,
        /// Optional preceding sibling key name (or `Some("")` for before-first-key) to preserve exact JSON key order.
        #[serde(default, skip_serializing_if = "Option::is_none")]
        after_key: Option<String>,
    },
    /// Delete a key in a structured config file by RFC 6901 JSON Pointer.
    DeleteKey {
        key_path: String,
        #[serde(default, skip_serializing_if = "Option::is_none")]
        base_value_json: Option<String>,
    },

    // --- Tier 2: Content-Addressed Anchored Hunk ---
    ReplaceAnchor {
        anchor_before: String,
        target: String,
        anchor_after: String,
        replacement: String,
    },

    // --- Tier 3: Content-Addressed Blob / FS Ops ---
    PutBlob {
        blob: BlobId,
        executable: bool,
        /// Hash of the base file bytes this PutBlob replaced (None for brand-new files).
        /// Checked during projection/rebase so upstream changes are never silently overwritten.
        #[serde(default, skip_serializing_if = "Option::is_none")]
        base_hash: Option<String>,
    },
    PutSymlink {
        target: String,
    },
    DeleteFile,
    RenameFile {
        from: String,
    },
}

/// A single addressable operation inside a Delta.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct DeltaOp {
    /// Repo-relative POSIX path (e.g. "sdk/src/bounds/merge-bounds.ts").
    pub path: String,
    /// Fidelity tier (1, 2, or 3).
    pub tier: OpTier,
    /// Semantic commutativity key within `path` (e.g. "import:./a.js:foo", "decl:mergeBounds#body", "file:*").
    pub key: String,
    /// The operation payload.
    pub op: OpKind,
}

impl DeltaOp {
    pub fn op_hash(&self) -> HashId {
        let bytes = serde_json::to_vec(self).expect("DeltaOp serialization is infallible");
        HashId::from_bytes(&bytes)
    }
}

/// Attribution and provenance for a Delta.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Provenance {
    pub author: String,
    pub session_id: Option<String>,
    pub turn: Option<u64>,
    pub message: String,
    pub created_at: DateTime<Utc>,
    #[serde(default)]
    pub extra: BTreeMap<String, String>,
}

impl Provenance {
    pub fn new(author: impl Into<String>, message: impl Into<String>) -> Self {
        Self {
            author: author.into(),
            session_id: None,
            turn: None,
            message: message.into(),
            created_at: Utc::now(),
            extra: BTreeMap::new(),
        }
    }
}

/// First-class conflict side (one Delta's competing operation).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ConflictSide {
    pub delta_id: DeltaId,
    pub op: DeltaOp,
}

/// First-class structured conflict stored as data (never injected as `<<<<<<<` into disk).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Conflict {
    pub id: HashId,
    pub path: String,
    pub key: String,
    pub reason: String,
    pub sides: Vec<ConflictSide>,
}

impl Conflict {
    pub fn new(
        path: impl Into<String>,
        key: impl Into<String>,
        reason: impl Into<String>,
        mut sides: Vec<ConflictSide>,
    ) -> Self {
        let path = path.into();
        let key = key.into();
        let reason = reason.into();
        sides.sort_by(|a, b| {
            let ka = (
                a.delta_id.0.as_str(),
                a.op.key.as_str(),
                serde_json::to_string(&a.op).unwrap_or_default(),
            );
            let kb = (
                b.delta_id.0.as_str(),
                b.op.key.as_str(),
                serde_json::to_string(&b.op).unwrap_or_default(),
            );
            ka.cmp(&kb)
        });
        let seed = serde_json::to_vec(&(&path, &key, &sides)).unwrap_or_default();
        Self {
            id: HashId::from_bytes(&seed),
            path,
            key,
            reason,
            sides,
        }
    }
}

/// An immutable, content-addressed Delta node in the DAG.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Delta {
    pub id: DeltaId,
    pub parents: Vec<DeltaId>,
    pub base: BaseRef,
    pub ops: Vec<DeltaOp>,
    #[serde(default)]
    pub conflicts: Vec<Conflict>,
    pub provenance: Provenance,
}

impl Delta {
    pub fn compute_id(
        parents: &[DeltaId],
        base: &BaseRef,
        ops: &[DeltaOp],
        conflicts: &[Conflict],
        provenance: &Provenance,
    ) -> DeltaId {
        let payload = serde_json::to_vec(&(parents, base, ops, conflicts, provenance))
            .expect("Delta payload serialization is infallible");
        HashId::from_bytes(&payload)
    }

    pub fn new(
        parents: Vec<DeltaId>,
        base: BaseRef,
        ops: Vec<DeltaOp>,
        conflicts: Vec<Conflict>,
        provenance: Provenance,
    ) -> Self {
        let mut delta = Self {
            id: HashId(String::new()),
            parents,
            base,
            ops,
            conflicts,
            provenance,
        };
        // A Slot marker op that reached capture or composition never becomes part of a new
        // Delta, so it cannot propagate into later revisions, merges or commits.
        delta.strip_slot_markers();
        delta.id = Self::compute_id(
            &delta.parents,
            &delta.base,
            &delta.ops,
            &delta.conflicts,
            &delta.provenance,
        );
        delta
    }

    /// Drop ops and conflicts on vepo's own Slot marker paths (see [`is_slot_marker_path`]).
    ///
    /// Deltas captured before the lease watcher ignored every marker can hold such an op in
    /// the store. The store applies this when it loads a Delta, so mount, sync, the unsaved
    /// write guard and export never treat a marker as user content; the stored row (and the
    /// Delta's id) stay as they were.
    pub fn strip_slot_markers(&mut self) {
        self.ops.retain(|op| !is_slot_marker_path(&op.path));
        self.conflicts.retain(|c| !is_slot_marker_path(&c.path));
    }

    pub fn has_conflicts(&self) -> bool {
        !self.conflicts.is_empty()
    }
}

/// Result of algebraically composing multiple Deltas.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ComposeResult {
    pub ops: Vec<DeltaOp>,
    pub conflicts: Vec<Conflict>,
}

impl ComposeResult {
    pub fn is_clean(&self) -> bool {
        self.conflicts.is_empty()
    }
}

/// A materialized file ready to be read or projected to POSIX.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MaterializedFile {
    pub path: String,
    pub content: Option<Vec<u8>>, // None => deleted
    pub executable: bool,
}

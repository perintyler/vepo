use crate::types::{BlobId, HashId};
use std::fs;
use std::io;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use thiserror::Error;

static CAS_TMP_SEQ: AtomicU64 = AtomicU64::new(0);

#[derive(Debug, Error)]
pub enum CasError {
    #[error("I/O error in CAS: {0}")]
    Io(#[from] io::Error),
    #[error("blob not found: {0}")]
    NotFound(String),
    #[error("blob integrity mismatch for {expected} (got {actual})")]
    Corrupt { expected: String, actual: String },
}

/// Content-addressed blob store backed by BLAKE3 hashes and zstd compression.
/// Uses 2-char hex fanout directories and atomic temp-file renames.
#[derive(Debug, Clone)]
pub struct CasStore {
    root: PathBuf,
}

impl CasStore {
    pub fn open(root: impl AsRef<Path>) -> Result<Self, CasError> {
        let root = root.as_ref().to_path_buf();
        fs::create_dir_all(&root)?;
        Ok(Self { root })
    }

    fn blob_path(&self, id: &BlobId) -> PathBuf {
        let hex = id.as_str();
        let (prefix, rest) = hex.split_at(hex.len().min(2));
        self.root.join(prefix).join(rest)
    }

    /// Store raw bytes in CAS, returning its BLAKE3 `BlobId`.
    /// Deduplicates automatically if already present.
    pub fn put(&self, data: &[u8]) -> Result<BlobId, CasError> {
        let id = HashId::from_bytes(data);
        let path = self.blob_path(&id);
        if path.exists() {
            return Ok(id);
        }
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent)?;
        }
        let compressed = zstd::encode_all(data, 3)?;
        let seq = CAS_TMP_SEQ.fetch_add(1, Ordering::Relaxed);
        let tmp_path = path.with_extension(format!("tmp.{}.{seq}", std::process::id()));
        let mut f = fs::File::create(&tmp_path)?;
        f.write_all(&compressed)?;
        f.sync_all()?;
        drop(f);
        if let Err(e) = fs::rename(&tmp_path, &path) {
            let _ = fs::remove_file(&tmp_path);
            if !path.exists() {
                return Err(e.into());
            }
        }
        Ok(id)
    }

    /// Retrieve and decompress raw bytes for a `BlobId`.
    pub fn get(&self, id: &BlobId) -> Result<Vec<u8>, CasError> {
        let path = self.blob_path(id);
        if !path.exists() {
            return Err(CasError::NotFound(id.0.clone()));
        }
        let compressed = fs::read(&path)?;
        let raw = zstd::decode_all(compressed.as_slice())?;
        let actual = HashId::from_bytes(&raw);
        if actual != *id {
            return Err(CasError::Corrupt {
                expected: id.0.clone(),
                actual: actual.0,
            });
        }
        Ok(raw)
    }

    pub fn contains(&self, id: &BlobId) -> bool {
        self.blob_path(id).exists()
    }
}

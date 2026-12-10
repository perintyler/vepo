use crate::types::{BlobId, HashId};
use std::fs;
use std::io;
use std::path::{Path, PathBuf};
use thiserror::Error;

#[derive(Debug, Error)]
pub enum CasError {
    #[error("I/O error in CAS: {0}")]
    Io(#[from] io::Error),
    #[error("blob not found: {0}")]
    NotFound(String),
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
        // Atomic write via temp file in same directory + rename
        let tmp_path = path.with_extension(format!("tmp.{}", std::process::id()));
        fs::write(&tmp_path, &compressed)?;
        fs::rename(&tmp_path, &path)?;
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
        Ok(raw)
    }

    pub fn contains(&self, id: &BlobId) -> bool {
        self.blob_path(id).exists()
    }
}

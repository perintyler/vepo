//! SQLite WAL multi-variant action cache + content-addressed artifact CAS.

use super::spec::normalize_output_path;
use super::ComputeError;
use crate::vfs_engine::{MAX_ARTIFACT_BYTES, MAX_ARTIFACT_ENTRIES};
use rusqlite::{params, Connection, OptionalExtension};
use serde::{Deserialize, Serialize};
use std::collections::{HashMap, HashSet};
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};
use tempfile::TempDir;
use vepo_core::validate_rel_path;
use walkdir::WalkDir;

const ARTIFACT_DOMAIN: &[u8] = b"vepo.compute.artifact.v3";
const LEGACY_ARTIFACT_DOMAIN: &[u8] = b"vepo.compute.artifact.v2";
const DEFAULT_UNREFERENCED_GRACE_SECS: u64 = 60;
const SQLITE_INIT_TIMEOUT: Duration = Duration::from_secs(5);
const SQLITE_INIT_BACKOFF: Duration = Duration::from_millis(10);

static CORRUPT_NONCE: AtomicU64 = AtomicU64::new(1);

/// Shared cross-process lock guard held for the duration of an active compute batch
/// so concurrent `prune` calls wait for active computations before deleting artifacts.
pub struct StoreActivityGuard {
    _file: File,
    verified: Mutex<HashMap<String, Arc<Mutex<bool>>>>,
}

impl StoreActivityGuard {
    // A published digest cannot be evicted for the life of this batch.
    // Keep only successful integrity checks, never bytes or action results.
    // Different digests verify in parallel. A repair can retry a failed check.
    fn verify_once(&self, digest: &str, verify: impl FnOnce() -> bool) -> bool {
        let state = self
            .verified
            .lock()
            .unwrap_or_else(|e| e.into_inner())
            .entry(digest.to_owned())
            .or_default()
            .clone();
        let mut valid = state.lock().unwrap_or_else(|e| e.into_inner());
        if !*valid {
            *valid = verify();
        }
        *valid
    }
}

/// One cached action execution record stored in `.vepo/compute/cache.db`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ActionRecord {
    pub compute_key: String,
    pub recipe_digest: String,
    pub input_digest: String,
    pub observed_json: Option<String>,
    pub artifact_digest: Option<String>,
    pub exit_code: i32,
    pub stdout: String,
    pub stderr: String,
    pub duration_ms: u64,
    pub cpu_ms: u64,
    pub producer_delta: String,
    pub created_at: u64,
    pub last_used_at: u64,
    pub hit_count: u64,
}

/// Summary statistics for the compute action cache and artifact CAS.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub struct CacheStats {
    pub action_count: u64,
    pub total_hits: u64,
    pub artifact_count: u64,
    pub artifact_bytes: u64,
    pub db_bytes: u64,
}

/// One file, symlink, or directory entry inside a content-addressed artifact bundle.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ArtifactEntry {
    pub rel_path: String,
    /// `"file"`, `"symlink"`, or `"dir"`
    pub kind: String,
    pub executable: bool,
    pub blake3: String,
    pub size: u64,
    pub link_target: Option<String>,
}

/// Integrity manifest written atomically to `.vepo/compute/artifacts/<digest>/manifest.json`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ArtifactManifest {
    pub digest: String,
    #[serde(default)]
    pub output_roots: Vec<String>,
    pub entries: Vec<ArtifactEntry>,
}

/// Reject any relative path whose intermediate ancestor directories under `root`
/// contain a symlink (preventing symlink-traversal escapes on read or write).
pub(crate) fn ensure_no_symlink_ancestors(root: &Path, rel: &str) -> Result<(), ComputeError> {
    let parts: Vec<&str> = rel.split('/').filter(|s| !s.is_empty()).collect();
    if parts.len() <= 1 {
        return Ok(());
    }
    let mut cur = root.to_path_buf();
    for comp in &parts[..parts.len() - 1] {
        cur.push(comp);
        match fs::symlink_metadata(&cur) {
            Ok(meta) => {
                if meta.file_type().is_symlink() {
                    return Err(ComputeError::Execution(format!(
                        "symlink ancestor escape rejected at {rel:?} (ancestor {})",
                        cur.display()
                    )));
                }
            }
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => break,
            Err(e) => return Err(ComputeError::Io(e)),
        }
    }
    Ok(())
}

/// Content-addressed artifact store under `.vepo/compute/artifacts/`.
#[derive(Debug, Clone)]
pub struct ArtifactCas {
    artifacts_dir: PathBuf,
    tmp_dir: PathBuf,
}

impl ArtifactCas {
    pub fn open(compute_root: &Path) -> Result<Self, ComputeError> {
        let artifacts_dir = compute_root.join("artifacts");
        let tmp_dir = artifacts_dir.join(".tmp");
        fs::create_dir_all(&tmp_dir)?;
        Ok(Self {
            artifacts_dir,
            tmp_dir,
        })
    }

    pub fn artifacts_dir(&self) -> &Path {
        &self.artifacts_dir
    }

    pub fn artifact_dir(&self, digest: &str) -> PathBuf {
        self.artifacts_dir.join(digest)
    }

    pub fn has_artifact(&self, digest: &str) -> bool {
        is_valid_digest(digest) && self.artifact_dir(digest).join("manifest.json").is_file()
    }

    // ArtifactCas can also publish outside a ComputeEngine batch. Serialize only
    // reclamation against staging, without recursively taking the batch lock.
    fn staging_lock(&self) -> std::io::Result<File> {
        OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(self.artifacts_dir.join(".staging.lock"))
    }

    fn new_stage(&self, cancel: Option<&AtomicBool>) -> Result<(File, TempDir), ComputeError> {
        let lock = self.staging_lock()?;
        if let Some(flag) = cancel {
            super::lock_interruptibly(flag, || lock.try_lock_shared())?;
        } else {
            lock.lock_shared()?;
        }
        self.check_staging_dir()?;
        let stage = tempfile::Builder::new()
            .prefix("stage-")
            .tempdir_in(&self.tmp_dir)?;
        Ok((lock, stage))
    }

    fn check_staging_dir(&self) -> Result<(), ComputeError> {
        if !fs::symlink_metadata(&self.tmp_dir)?.is_dir() {
            return Err(ComputeError::ArtifactIntegrity(
                "expected a real CAS staging directory".into(),
            ));
        }
        Ok(())
    }

    // A process killed before rename leaves no action record or published
    // digest. Its file lock is released by the OS, even on SIGKILL.
    fn reclaim_abandoned_stages(&self) -> Result<u64, ComputeError> {
        let lock = self.staging_lock()?;
        lock.lock()?;
        self.check_staging_dir()?;
        let mut bytes = 0;
        for entry in fs::read_dir(&self.tmp_dir)? {
            let entry = entry?;
            if entry.file_type()?.is_dir()
                && entry.file_name().to_string_lossy().starts_with("stage-")
            {
                bytes += dir_size_bytes(&entry.path());
                fs::remove_dir_all(entry.path())?;
            }
        }
        Ok(bytes)
    }

    fn acquire_digest_lock(
        &self,
        digest: &str,
        cancel: Option<&AtomicBool>,
    ) -> Result<File, ComputeError> {
        if !is_valid_digest(digest) {
            return Err(ComputeError::ArtifactIntegrity(format!(
                "invalid artifact digest {digest:?}"
            )));
        }
        fs::create_dir_all(&self.artifacts_dir)?;
        let lock_path = self.artifacts_dir.join(format!(".lock-{digest}"));
        let file = OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(&lock_path)?;
        if let Some(flag) = cancel {
            super::lock_interruptibly(flag, || file.try_lock())?;
        } else {
            file.lock()?;
        }
        Ok(file)
    }

    fn quarantine_corrupt_artifact_unlocked(&self, digest: &str) -> Result<(), ComputeError> {
        if !is_valid_digest(digest) {
            return Ok(());
        }
        let target_dir = self.artifact_dir(digest);
        if fs::symlink_metadata(&target_dir).is_err() {
            return Ok(());
        }
        let nonce = CORRUPT_NONCE.fetch_add(1, Ordering::Relaxed);
        let quarantine = self
            .artifacts_dir
            .join(format!(".corrupt-{digest}-{}-{nonce}", std::process::id()));
        let _ = make_writable(&target_dir);
        match fs::rename(&target_dir, &quarantine) {
            Ok(()) => {
                let _ = remove_dir_all_writable(&quarantine);
            }
            Err(_) => {
                let _ = remove_dir_all_writable(&target_dir);
            }
        }
        Ok(())
    }

    pub(crate) fn quarantine_if_corrupt(
        &self,
        digest: &str,
        cancel: Option<&AtomicBool>,
    ) -> Result<(), ComputeError> {
        if !is_valid_digest(digest) {
            return Ok(());
        }
        let _lock = self.acquire_digest_lock(digest, cancel)?;
        super::check_cancelled(cancel)?;
        if fs::symlink_metadata(self.artifact_dir(digest)).is_ok()
            && self.verify_artifact(digest).is_err()
        {
            self.quarantine_corrupt_artifact_unlocked(digest)?;
        }
        Ok(())
    }

    /// Capture declared output paths from `workspace_root` into an immutable CAS directory
    /// via atomic staging tempdir -> manifest + `sync_all` -> rename.
    pub fn publish_outputs(
        &self,
        workspace_root: &Path,
        output_paths: &[String],
    ) -> Result<Option<String>, ComputeError> {
        self.capture_outputs(workspace_root, output_paths, false, None)
    }

    /// Stream a quiescent virtual mount directly into the ordinary CAS stage.
    /// The caller keeps the mount alive after the producer and its descendants
    /// exit. Unlike native restoration, a virtual reference requires every
    /// declared root to exist and contain only mountable entries.
    #[cfg(any(target_os = "linux", test))]
    pub(crate) fn publish_virtual_outputs(
        &self,
        mount_root: &Path,
        output_paths: &[String],
        cancel: Option<&AtomicBool>,
    ) -> Result<Option<String>, ComputeError> {
        self.capture_outputs(mount_root, output_paths, true, cancel)
    }

    fn capture_outputs(
        &self,
        workspace_root: &Path,
        output_paths: &[String],
        virtual_mount: bool,
        cancel: Option<&AtomicBool>,
    ) -> Result<Option<String>, ComputeError> {
        if output_paths.is_empty() {
            return Ok(None);
        }

        if virtual_mount && output_paths.len() > MAX_ARTIFACT_ENTRIES {
            return Err(ComputeError::ArtifactIntegrity(
                "too many artifact entries".into(),
            ));
        }
        // Normalize and validate all declared output roots in sorted order.
        let mut output_roots: Vec<String> = Vec::with_capacity(output_paths.len());
        for raw in output_paths {
            super::check_cancelled(cancel)?;
            let norm = normalize_output_path(raw)?;
            validate_rel_path(&norm)?;
            ensure_no_symlink_ancestors(workspace_root, &norm)?;
            output_roots.push(norm);
        }
        output_roots.sort();
        output_roots.dedup();

        // Collect all directories, files, and symlinks under each declared output root.
        // Reject oversized virtual trees before acquiring a stage or reading
        // file bodies. Virtual roots are disjoint and symlinks are forbidden.
        let mut remaining = MAX_ARTIFACT_BYTES as u64;
        let mut rel_paths: Vec<String> = Vec::new();
        for norm in &output_roots {
            if virtual_mount {
                for (end, _) in norm.match_indices('/') {
                    let parent = &norm[..end];
                    if output_roots
                        .binary_search_by(|p| p.as_str().cmp(parent))
                        .is_ok()
                    {
                        return Err(ComputeError::InvalidPlan(format!(
                            "overlapping virtual outputs: {parent:?} and {norm:?}"
                        )));
                    }
                }
            }
            let full = workspace_root.join(norm);
            match fs::symlink_metadata(&full) {
                Err(e) if !virtual_mount && e.kind() == std::io::ErrorKind::NotFound => continue,
                Err(e) => {
                    return Err(ComputeError::Execution(format!(
                        "cannot seal output {norm:?}: {e}"
                    )))
                }
                Ok(_) => {}
            }
            for entry in WalkDir::new(&full)
                .follow_links(false)
                .follow_root_links(false)
            {
                let entry = entry.map_err(|e| ComputeError::Io(std::io::Error::other(e)))?;
                super::check_cancelled(cancel)?;
                let ft = entry.file_type();
                if virtual_mount {
                    if rel_paths.len() >= MAX_ARTIFACT_ENTRIES {
                        return Err(ComputeError::ArtifactIntegrity(
                            "too many artifact entries".into(),
                        ));
                    }
                    if ft.is_file() {
                        charge_payload(&mut remaining, fs::symlink_metadata(entry.path())?.len())?;
                    }
                }
                if !ft.is_dir() && !ft.is_file() {
                    if virtual_mount {
                        return Err(ComputeError::Execution(format!(
                            "virtual outputs require regular files or directories: {}",
                            entry.path().display()
                        )));
                    }
                    if !ft.is_symlink() {
                        continue;
                    }
                }
                let rel = entry
                    .path()
                    .strip_prefix(workspace_root)
                    .map_err(|e| ComputeError::Execution(e.to_string()))?;
                let rel_str = rel.to_string_lossy().replace('\\', "/");
                if virtual_mount && rel.to_str() != Some(rel_str.as_str()) {
                    return Err(ComputeError::Execution(format!(
                        "noncanonical virtual output path: {rel:?}"
                    )));
                }
                validate_rel_path(&rel_str)?;
                ensure_no_symlink_ancestors(workspace_root, &rel_str)?;
                rel_paths.push(rel_str);
            }
        }

        rel_paths.sort();
        rel_paths.dedup();

        // Stage into a tempdir inside `.vepo/compute/artifacts/.tmp/` (same filesystem for atomic rename).
        super::check_cancelled(cancel)?;
        let (_staging_lock, stage) = self.new_stage(cancel)?;
        let stage_files = stage.path().join("files");
        fs::create_dir_all(&stage_files)?;

        let mut entries: Vec<ArtifactEntry> = Vec::with_capacity(rel_paths.len());
        // Independently bound actual bytes before writing each chunk, even
        // if the filesystem reported a shorter file during traversal.
        let mut pending = Vec::new();
        let mut copy_budget = virtual_mount.then_some(MAX_ARTIFACT_BYTES as u64);
        for rel in &rel_paths {
            super::check_cancelled(cancel)?;
            ensure_no_symlink_ancestors(workspace_root, rel)?;
            let src = workspace_root.join(rel);
            let dst = stage_files.join(rel);
            let meta = fs::symlink_metadata(&src)?;
            if meta.file_type().is_dir() {
                fs::create_dir_all(&dst)?;
                entries.push(ArtifactEntry {
                    rel_path: rel.clone(),
                    kind: "dir".into(),
                    executable: false,
                    blake3: String::new(),
                    size: 0,
                    link_target: None,
                });
            } else if meta.file_type().is_symlink() {
                if let Some(parent) = dst.parent() {
                    fs::create_dir_all(parent)?;
                }
                let target = fs::read_link(&src)?;
                let target_str = target.to_string_lossy().to_string();
                let hash = blake3::hash(target_str.as_bytes()).to_hex().to_string();
                create_symlink(&target, &dst)?;
                entries.push(ArtifactEntry {
                    rel_path: rel.clone(),
                    kind: "symlink".into(),
                    executable: false,
                    blake3: hash,
                    size: target_str.len() as u64,
                    link_target: Some(target_str),
                });
            } else {
                if let Some(parent) = dst.parent() {
                    fs::create_dir_all(parent)?;
                }
                let executable = is_executable_meta(&meta);
                let (hash, size, file) =
                    copy_and_hash_file(&src, &dst, executable, copy_budget.as_mut(), cancel)?;
                pending.push(file);
                if pending.len() == SYNC_BATCH {
                    sync_staged_files(&mut pending)?;
                }
                entries.push(ArtifactEntry {
                    rel_path: rel.clone(),
                    kind: "file".into(),
                    executable,
                    blake3: hash,
                    size,
                    link_target: None,
                });
            }
        }

        sync_staged_files(&mut pending)?;
        if virtual_mount {
            // Reject entries a downstream virtual mount would refuse before
            // a digest can escape into either the CAS or the action cache.
            crate::vfs_engine::validate_compute_artifact(&entries)
                .map_err(|e| ComputeError::ArtifactIntegrity(e.to_string()))?;
        }
        let digest = compute_manifest_digest(&output_roots, &entries);
        let manifest = ArtifactManifest {
            digest: digest.clone(),
            output_roots,
            entries,
        };

        let _digest_lock = self.acquire_digest_lock(&digest, cancel)?;
        let target_dir = self.artifact_dir(&digest);
        if fs::symlink_metadata(&target_dir).is_ok() {
            if self.verify_artifact(&digest).is_ok() {
                return Ok(Some(digest));
            }
            self.quarantine_corrupt_artifact_unlocked(&digest)?;
        }

        let manifest_path = stage.path().join("manifest.json");
        let manifest_bytes = serde_json::to_vec_pretty(&manifest)?;
        {
            let mut f = File::create(&manifest_path)?;
            f.write_all(&manifest_bytes)?;
            f.sync_all()?;
        }

        super::check_cancelled(cancel)?;
        let stage_path = stage.keep();
        match fs::rename(&stage_path, &target_dir) {
            Ok(()) => Ok(Some(digest)),
            Err(e) => {
                let _ = remove_dir_all_writable(&stage_path);
                if self.verify_artifact(&digest).is_ok() {
                    Ok(Some(digest))
                } else {
                    Err(ComputeError::Io(e))
                }
            }
        }
    }

    // A lazy mount exposes file lengths before reading their bodies. Only v3
    // authenticates those lengths. Legacy records require full verification.
    pub(crate) fn read_manifest(
        &self,
        digest: &str,
        allow_legacy: bool,
    ) -> Result<ArtifactManifest, ComputeError> {
        if !is_valid_digest(digest) {
            return Err(ComputeError::ArtifactIntegrity(format!(
                "invalid artifact digest {digest:?}"
            )));
        }
        let dir = self.artifact_dir(digest);
        let manifest_path = dir.join("manifest.json");
        let raw = fs::read(&manifest_path).map_err(|e| {
            ComputeError::ArtifactIntegrity(format!("missing artifact manifest for {digest}: {e}"))
        })?;
        let manifest: ArtifactManifest = serde_json::from_slice(&raw)?;
        let expected_digest = compute_manifest_digest(&manifest.output_roots, &manifest.entries);
        if manifest.digest != digest
            || (expected_digest != digest
                && !(allow_legacy
                    && manifest_digest(
                        LEGACY_ARTIFACT_DOMAIN,
                        &manifest.output_roots,
                        &manifest.entries,
                    ) == digest))
        {
            return Err(ComputeError::ArtifactIntegrity(format!(
                "artifact manifest digest mismatch: expected {digest}, got {expected_digest}"
            )));
        }

        for root in &manifest.output_roots {
            validate_rel_path(root).map_err(|e| {
                ComputeError::ArtifactIntegrity(format!(
                    "invalid artifact output root {root:?} in {digest}: {e}"
                ))
            })?;
        }

        Ok(manifest)
    }

    /// Verify manifest integrity, path safety, and every file/symlink/dir in the CAS bundle.
    pub fn verify_artifact(&self, digest: &str) -> Result<ArtifactManifest, ComputeError> {
        let manifest = self.read_manifest(digest, true)?;
        let files_root = self.artifact_dir(digest).join("files");
        for entry in &manifest.entries {
            validate_rel_path(&entry.rel_path).map_err(|e| {
                ComputeError::ArtifactIntegrity(format!(
                    "invalid artifact entry path {:?} in {digest}: {e}",
                    entry.rel_path
                ))
            })?;
            ensure_no_symlink_ancestors(&files_root, &entry.rel_path)?;

            let path = files_root.join(&entry.rel_path);
            let meta = fs::symlink_metadata(&path).map_err(|e| {
                ComputeError::ArtifactIntegrity(format!(
                    "missing artifact file {} in {digest}: {e}",
                    entry.rel_path
                ))
            })?;
            match entry.kind.as_str() {
                "dir" => {
                    if !meta.file_type().is_dir() {
                        return Err(ComputeError::ArtifactIntegrity(format!(
                            "expected directory for {} in {digest}",
                            entry.rel_path
                        )));
                    }
                }
                "symlink" => {
                    if !meta.file_type().is_symlink() {
                        return Err(ComputeError::ArtifactIntegrity(format!(
                            "expected symlink for {} in {digest}",
                            entry.rel_path
                        )));
                    }
                    let target = fs::read_link(&path)?;
                    let target_str = target.to_string_lossy();
                    if entry.link_target.as_deref() != Some(target_str.as_ref()) {
                        return Err(ComputeError::ArtifactIntegrity(format!(
                            "symlink target mismatch for {} in {digest}",
                            entry.rel_path
                        )));
                    }
                    let actual = blake3::hash(target_str.as_bytes()).to_hex().to_string();
                    if actual != entry.blake3 {
                        return Err(ComputeError::ArtifactIntegrity(format!(
                            "symlink hash mismatch for {} in {digest}",
                            entry.rel_path
                        )));
                    }
                }
                "file" => {
                    if !meta.file_type().is_file() || meta.len() != entry.size {
                        return Err(ComputeError::ArtifactIntegrity(format!(
                            "expected regular file for {} in {digest}",
                            entry.rel_path
                        )));
                    }
                    let actual = hash_file(&path)?;
                    if actual != entry.blake3 {
                        return Err(ComputeError::ArtifactIntegrity(format!(
                            "file hash mismatch for {} in {digest}",
                            entry.rel_path
                        )));
                    }
                }
                other => {
                    return Err(ComputeError::ArtifactIntegrity(format!(
                        "unknown artifact entry kind {other:?} for {} in {digest}",
                        entry.rel_path
                    )));
                }
            }
        }

        Ok(manifest)
    }

    /// Keep an executable at one stable inode for repeated macOS launches. The
    /// ordinary artifact remains authoritative. Never execute or chmod its inode.
    /// The caller holds the batch activity guard through execution.
    #[cfg(target_os = "macos")]
    pub(super) fn warm_program(
        &self,
        digest: &str,
        name: &str,
        cancel: Option<&AtomicBool>,
    ) -> Result<PathBuf, ComputeError> {
        use std::io::Seek;
        use std::os::unix::fs::{MetadataExt, OpenOptionsExt, PermissionsExt};

        super::check_cancelled(cancel)?;
        let invalid = |reason: &str| {
            ComputeError::ArtifactIntegrity(format!("warm program {name:?}: {reason}"))
        };
        if !is_valid_digest(digest)
            || name.contains('/')
            || validate_rel_path(name).as_deref() != Ok(name)
        {
            return Err(invalid("invalid digest or program basename"));
        }
        // Check the store-owned path components before canonicalization. The
        // repository itself may be reached through a macOS alias such as /var.
        for ancestor in self.artifacts_dir.ancestors().take(3) {
            if !ancestor.as_os_str().is_empty() && !fs::symlink_metadata(ancestor)?.is_dir() {
                return Err(invalid("expected real artifact store directories"));
            }
        }
        let bundle = self.artifact_dir(digest);
        let filename = format!("warm-v1-{}", blake3::hash(name.as_bytes()));
        // Like capture_outputs, take the staging lease before the digest lock.
        // This unlocked probe only avoids allocating a stage on a warm hit.
        // Recheck the bundle and executable under the lock before using either.
        let staging = if fs::symlink_metadata(&bundle)?.is_dir()
            && fs::symlink_metadata(bundle.join(&filename))
                .is_err_and(|e| e.kind() == std::io::ErrorKind::NotFound)
        {
            Some(self.new_stage(cancel)?)
        } else {
            None
        };
        let _lock = self.acquire_digest_lock(digest, cancel)?;
        super::check_cancelled(cancel)?;
        if !fs::symlink_metadata(&bundle)?.is_dir()
            || !fs::symlink_metadata(bundle.join("files"))?.is_dir()
        {
            return Err(invalid("expected real artifact directories"));
        }
        let manifest_meta = fs::symlink_metadata(bundle.join("manifest.json"))?;
        if !manifest_meta.is_file() || manifest_meta.nlink() != 1 {
            return Err(invalid("expected a regular single-link manifest"));
        }
        let manifest = self.read_manifest(digest, false)?;
        let entry = manifest
            .entries
            .iter()
            .find(|e| e.rel_path == name)
            .filter(|e| e.kind == "file" && e.executable && e.link_target.is_none())
            .filter(|_| manifest.output_roots.iter().any(|root| root == name))
            .ok_or_else(|| invalid("expected a declared executable file output"))?;

        let bundle = fs::canonicalize(&bundle)?;
        let verify = |path: &Path, mode: u32| -> Result<File, ComputeError> {
            if !fs::symlink_metadata(path)?.is_file() {
                return Err(invalid("expected a regular file"));
            }
            let mut file = OpenOptions::new()
                .read(true)
                .custom_flags(libc::O_NOFOLLOW_ANY | libc::O_NONBLOCK)
                .open(path)?;
            let meta = file.metadata()?;
            if !meta.is_file()
                || meta.nlink() != 1
                || meta.mode() & 0o7777 != mode
                || meta.len() != entry.size
            {
                return Err(invalid("wrong executable type, link count, mode or size"));
            }
            let mut hash = blake3::Hasher::new();
            hash.update_reader(&mut file)?;
            super::check_cancelled(cancel)?;
            if hash.finalize().to_hex().as_str() != entry.blake3 {
                return Err(invalid("executable content mismatch"));
            }
            Ok(file)
        };
        let mut source = verify(&bundle.join("files").join(name), 0o755)?;
        let warm = bundle.join(filename);
        let checked = match fs::symlink_metadata(&warm) {
            Ok(_) => verify(&warm, 0o555)?,
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
                let (_, dir) = staging
                    .as_ref()
                    .ok_or_else(|| invalid("executable disappeared during verification"))?;
                let mut stage = tempfile::NamedTempFile::new_in(fs::canonicalize(dir.path())?)?;
                source.rewind()?;
                std::io::copy(&mut source, &mut stage)?;
                stage
                    .as_file()
                    .set_permissions(fs::Permissions::from_mode(0o555))?;
                let checked = verify(stage.path(), 0o555)?;
                super::check_cancelled(cancel)?;
                stage.persist_noclobber(&warm).map_err(|e| e.error)?;
                checked
            }
            Err(e) => return Err(e.into()),
        };
        let path = fs::symlink_metadata(&warm)?;
        let file = checked.metadata()?;
        if path.dev() != file.dev() || path.ino() != file.ino() || path.nlink() != 1 {
            return Err(invalid("executable replaced during verification"));
        }
        super::check_cancelled(cancel)?;
        Ok(warm)
    }

    /// Verify and materialize a cached artifact into `dest_workspace` using APFS `clonefile`
    /// with `fs::copy` fallback (NEVER hardlink, so job mutations/chmod cannot corrupt CAS).
    pub fn materialize_artifact(
        &self,
        digest: &str,
        dest_workspace: &Path,
        make_readonly: bool,
    ) -> Result<Vec<String>, ComputeError> {
        if !is_valid_digest(digest) {
            return Err(ComputeError::ArtifactIntegrity(format!(
                "invalid artifact digest {digest:?}"
            )));
        }
        let manifest = self.verify_artifact(digest)?;
        let files_root = self.artifact_dir(digest).join("files");

        // First remove any existing file/symlink/directory at each declared output root so
        // deleted files under an output root are never resurrected from the base tree.
        for root in &manifest.output_roots {
            validate_rel_path(root)?;
            ensure_no_symlink_ancestors(dest_workspace, root)?;
            let dst = dest_workspace.join(root);
            if let Ok(meta) = fs::symlink_metadata(&dst) {
                let _ = make_writable(&dst);
                if meta.file_type().is_dir() {
                    remove_dir_all_writable(&dst)?;
                } else {
                    fs::remove_file(&dst)?;
                }
            }
        }

        let mut materialized = Vec::with_capacity(manifest.entries.len());
        let mut restored_dirs: Vec<String> = Vec::new();

        // Recreate all declared directories (including empty directories).
        for entry in manifest.entries.iter().filter(|e| e.kind == "dir") {
            ensure_no_symlink_ancestors(dest_workspace, &entry.rel_path)?;
            let dst = dest_workspace.join(&entry.rel_path);
            if let Ok(meta) = fs::symlink_metadata(&dst) {
                if !meta.file_type().is_dir() {
                    let _ = make_writable(&dst);
                    fs::remove_file(&dst)?;
                }
            }
            fs::create_dir_all(&dst)?;
            restored_dirs.push(entry.rel_path.clone());
            materialized.push(entry.rel_path.clone());
        }

        // Restore all files and symlinks.
        for entry in manifest.entries.iter().filter(|e| e.kind != "dir") {
            ensure_no_symlink_ancestors(dest_workspace, &entry.rel_path)?;
            let src = files_root.join(&entry.rel_path);
            let dst = dest_workspace.join(&entry.rel_path);
            if let Some(parent) = dst.parent() {
                fs::create_dir_all(parent)?;
            }
            if let Ok(meta) = fs::symlink_metadata(&dst) {
                let _ = make_writable(&dst);
                if meta.file_type().is_dir() {
                    remove_dir_all_writable(&dst)?;
                } else {
                    fs::remove_file(&dst)?;
                }
            }
            if entry.kind == "symlink" {
                let target = fs::read_link(&src)?;
                let target_str = target.to_string_lossy();
                if entry.link_target.as_deref() != Some(target_str.as_ref()) {
                    return Err(ComputeError::ArtifactIntegrity(format!(
                        "symlink target mismatch during materialization for {} in {digest}",
                        entry.rel_path
                    )));
                }
                create_symlink(&target, &dst)?;
            } else {
                clone_or_copy_file(&src, &dst)?;
                #[cfg(unix)]
                {
                    use std::os::unix::fs::PermissionsExt;
                    let base_mode = if entry.executable { 0o755 } else { 0o644 };
                    let mode = if make_readonly {
                        base_mode & !0o222
                    } else {
                        base_mode
                    };
                    fs::set_permissions(&dst, fs::Permissions::from_mode(mode))?;
                }
            }
            materialized.push(entry.rel_path.clone());
        }

        // When materializing read-only upstream artifacts, strip write bits from restored
        // directories deepest-first (children before parents) so downstream steps cannot
        // unlink or replace files inside read-only upstream artifact directories.
        #[cfg(unix)]
        if make_readonly {
            use std::os::unix::fs::PermissionsExt;
            restored_dirs.sort_by(|a, b| {
                let depth_a = a.bytes().filter(|&c| c == b'/').count();
                let depth_b = b.bytes().filter(|&c| c == b'/').count();
                depth_b.cmp(&depth_a).then_with(|| b.cmp(a))
            });
            restored_dirs.dedup();
            for rel in &restored_dirs {
                let dst = dest_workspace.join(rel);
                if let Ok(meta) = fs::symlink_metadata(&dst) {
                    if meta.file_type().is_dir() {
                        let mode = meta.permissions().mode() & !0o222;
                        fs::set_permissions(&dst, fs::Permissions::from_mode(mode))?;
                    }
                }
            }
        }
        #[cfg(not(unix))]
        {
            let _ = (&mut restored_dirs, make_readonly);
        }

        Ok(materialized)
    }
}

/// SQLite WAL action cache + Artifact CAS coordinator under `.vepo/compute/`.
pub struct ComputeStore {
    compute_root: PathBuf,
    db_path: PathBuf,
    conn: Mutex<Connection>,
    cas: ArtifactCas,
}

impl ComputeStore {
    pub fn open(repo_root: &Path) -> Result<Self, ComputeError> {
        let compute_root = repo_root.join(".vepo").join("compute");
        fs::create_dir_all(&compute_root)?;
        let cas = ArtifactCas::open(&compute_root)?;
        let db_path = compute_root.join("cache.db");

        // Serialize cold SQLite WAL + schema initialization across threads and processes.
        let init_lock_path = compute_root.join("cache.init.lock");
        let init_lock = OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(&init_lock_path)?;
        init_lock.lock()?;

        let deadline = Instant::now() + SQLITE_INIT_TIMEOUT;
        let conn = loop {
            let attempt = (|| -> Result<Connection, rusqlite::Error> {
                let conn = Connection::open(&db_path)?;
                // Set busy_timeout BEFORE journal_mode=WAL to prevent SQLITE_BUSY on concurrent access.
                conn.execute_batch(
                    "
                    PRAGMA busy_timeout = 5000;
                    PRAGMA journal_mode = WAL;
                    PRAGMA synchronous = NORMAL;
                    CREATE TABLE IF NOT EXISTS actions (
                        compute_key TEXT PRIMARY KEY,
                        recipe_digest TEXT NOT NULL,
                        input_digest TEXT NOT NULL,
                        observed_json TEXT,
                        artifact_digest TEXT,
                        exit_code INTEGER NOT NULL,
                        stdout TEXT NOT NULL,
                        stderr TEXT NOT NULL,
                        duration_ms INTEGER NOT NULL,
                        cpu_ms INTEGER NOT NULL DEFAULT 0,
                        producer_delta TEXT NOT NULL,
                        created_at INTEGER NOT NULL,
                        last_used_at INTEGER NOT NULL,
                        hit_count INTEGER NOT NULL DEFAULT 0
                    );
                    CREATE INDEX IF NOT EXISTS idx_actions_recipe
                        ON actions(recipe_digest, last_used_at DESC);
                    CREATE INDEX IF NOT EXISTS idx_actions_last_used
                        ON actions(last_used_at ASC);
                    ",
                )?;
                Ok(conn)
            })();
            match attempt {
                Ok(conn) => break conn,
                Err(e) if is_sqlite_busy(&e) && Instant::now() < deadline => {
                    std::thread::sleep(SQLITE_INIT_BACKOFF);
                }
                Err(e) => return Err(ComputeError::Sql(e)),
            }
        };
        drop(init_lock);

        Ok(Self {
            compute_root,
            db_path,
            conn: Mutex::new(conn),
            cas,
        })
    }

    pub fn compute_root(&self) -> &Path {
        &self.compute_root
    }

    pub fn cas(&self) -> &ArtifactCas {
        &self.cas
    }

    /// Acquire a shared cross-process activity lock held by active compute batches so
    /// concurrent `prune` calls wait until active batches finish before evicting artifacts.
    pub fn acquire_activity_guard(&self) -> Result<StoreActivityGuard, ComputeError> {
        self.activity_guard(None)
    }

    pub(super) fn activity_guard(
        &self,
        flag: Option<&std::sync::atomic::AtomicBool>,
    ) -> Result<StoreActivityGuard, ComputeError> {
        let lock_path = self.compute_root.join("prune.lock");
        let file = OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(&lock_path)?;
        if let Some(flag) = flag {
            super::lock_interruptibly(flag, || file.try_lock_shared())?;
        } else {
            file.lock_shared()?;
        }
        Ok(StoreActivityGuard {
            _file: file,
            verified: Mutex::default(),
        })
    }

    /// Look up a cached action by `compute_key`, updating `hit_count` and `last_used_at` on hit.
    ///
    /// If the row references an artifact that is missing or corrupt in CAS, the stale row is
    /// evicted, any corrupt bundle is quarantined, and `Ok(None)` is returned so callers heal.
    pub fn lookup(&self, compute_key: &str) -> Result<Option<ActionRecord>, ComputeError> {
        self.lookup_pinned(compute_key, None, None)
    }

    pub(super) fn lookup_pinned(
        &self,
        compute_key: &str,
        batch: Option<&StoreActivityGuard>,
        cancel: Option<&AtomicBool>,
    ) -> Result<Option<ActionRecord>, ComputeError> {
        let mut rec = {
            let conn = self.conn.lock().unwrap_or_else(|e| e.into_inner());
            let record: Option<ActionRecord> = conn
                .query_row(
                    "SELECT compute_key, recipe_digest, input_digest, observed_json, artifact_digest,
                            exit_code, stdout, stderr, duration_ms, cpu_ms, producer_delta,
                            created_at, last_used_at, hit_count
                     FROM actions WHERE compute_key = ?1",
                    params![compute_key],
                    row_to_action_record,
                )
                .optional()?;

            let Some(rec) = record else {
                return Ok(None);
            };

            if rec.exit_code != 0 {
                let _ = conn.execute(
                    "DELETE FROM actions WHERE compute_key = ?1",
                    params![compute_key],
                );
                return Ok(None);
            }
            rec
        };

        // Release SQLite mutex before CAS verification and quarantine I/O.
        if let Some(ref digest) = rec.artifact_digest {
            let verify = || self.cas.verify_artifact(digest).is_ok();
            let valid = match batch {
                Some(pin) => pin.verify_once(digest, verify),
                None => verify(),
            };
            if !valid {
                let _ = self.cas.quarantine_if_corrupt(digest, cancel);
                super::check_cancelled(cancel)?;
                let conn = self.conn.lock().unwrap_or_else(|e| e.into_inner());
                let _ = conn.execute(
                    "DELETE FROM actions WHERE compute_key = ?1 AND artifact_digest = ?2",
                    params![compute_key, digest],
                );
                return Ok(None);
            }
        }

        let now = unix_now_secs();
        {
            let conn = self.conn.lock().unwrap_or_else(|e| e.into_inner());
            conn.execute(
                "UPDATE actions SET hit_count = hit_count + 1, last_used_at = ?1 WHERE compute_key = ?2",
                params![now as i64, compute_key],
            )?;
        }
        rec.hit_count = rec.hit_count.saturating_add(1);
        rec.last_used_at = now;
        Ok(Some(rec))
    }

    /// Fetch recent cached action records sharing the same `recipe_digest`
    /// (for multi-variant inspection and observed-input trace matching).
    pub fn lookup_by_recipe(
        &self,
        recipe_digest: &str,
        limit: usize,
    ) -> Result<Vec<ActionRecord>, ComputeError> {
        let conn = self.conn.lock().unwrap_or_else(|e| e.into_inner());
        let mut stmt = conn.prepare(
            "SELECT compute_key, recipe_digest, input_digest, observed_json, artifact_digest,
                    exit_code, stdout, stderr, duration_ms, cpu_ms, producer_delta,
                    created_at, last_used_at, hit_count
             FROM actions
             WHERE recipe_digest = ?1 AND exit_code = 0
             ORDER BY last_used_at DESC
             LIMIT ?2",
        )?;
        let rows = stmt.query_map(params![recipe_digest, limit as i64], row_to_action_record)?;
        let mut out = Vec::new();
        for row in rows {
            out.push(row?);
        }
        Ok(out)
    }

    /// Insert a successful action record into the SQLite WAL cache.
    ///
    /// **Soundness invariant**: failed executions (`exit_code != 0`) are NEVER cached.
    pub fn insert(&self, record: &ActionRecord) -> Result<(), ComputeError> {
        if record.exit_code != 0 {
            return Ok(());
        }
        let conn = self.conn.lock().unwrap_or_else(|e| e.into_inner());
        conn.execute(
            "INSERT OR REPLACE INTO actions (
                compute_key, recipe_digest, input_digest, observed_json, artifact_digest,
                exit_code, stdout, stderr, duration_ms, cpu_ms, producer_delta,
                created_at, last_used_at, hit_count
            ) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11, ?12, ?13, ?14)",
            params![
                record.compute_key,
                record.recipe_digest,
                record.input_digest,
                record.observed_json,
                record.artifact_digest,
                record.exit_code,
                record.stdout,
                record.stderr,
                record.duration_ms as i64,
                record.cpu_ms as i64,
                record.producer_delta,
                record.created_at as i64,
                record.last_used_at as i64,
                record.hit_count as i64,
            ],
        )?;
        Ok(())
    }

    /// Return aggregate statistics for the action cache and artifact CAS.
    pub fn stats(&self) -> Result<CacheStats, ComputeError> {
        let (action_count, total_hits): (i64, i64) = {
            let conn = self.conn.lock().unwrap_or_else(|e| e.into_inner());
            conn.query_row(
                "SELECT COUNT(*), COALESCE(SUM(hit_count), 0) FROM actions",
                [],
                |row| Ok((row.get(0)?, row.get(1)?)),
            )?
        };

        let mut artifact_count = 0u64;
        let mut artifact_bytes = 0u64;
        if let Ok(rd) = fs::read_dir(self.cas.artifacts_dir()) {
            for entry in rd.flatten() {
                let name = entry.file_name();
                if name.to_string_lossy().starts_with('.') {
                    continue;
                }
                if entry.file_type().is_ok_and(|ft| ft.is_dir()) {
                    artifact_count += 1;
                    artifact_bytes += dir_size_bytes(&entry.path());
                }
            }
        }

        let db_bytes = fs::metadata(&self.db_path).map(|m| m.len()).unwrap_or(0);

        Ok(CacheStats {
            action_count: action_count.max(0) as u64,
            total_hits: total_hits.max(0) as u64,
            artifact_count,
            artifact_bytes,
            db_bytes,
        })
    }

    /// Prune unreferenced artifact blobs (older than the 60s grace window to avoid TOCTOU
    /// with in-flight publishers), then LRU-evict oldest action rows and their newly-unreferenced
    /// artifact blobs until total artifact size <= `max_bytes`.
    pub fn prune(&self, max_bytes: u64) -> Result<u64, ComputeError> {
        self.prune_with_grace(max_bytes, DEFAULT_UNREFERENCED_GRACE_SECS)
    }

    /// Same as `prune`, with an explicit grace window (in seconds) for unreferenced artifact dirs.
    pub fn prune_with_grace(
        &self,
        max_bytes: u64,
        unreferenced_grace_secs: u64,
    ) -> Result<u64, ComputeError> {
        // Acquire exclusive prune lock BEFORE the SQLite mutex so lock ordering matches
        // active compute batches (`prune.lock` -> `self.conn`) and active batches finish first.
        let lock_path = self.compute_root.join("prune.lock");
        let _prune_lock = OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(&lock_path)?;
        _prune_lock.lock()?;
        let mut reclaimed = self.cas.reclaim_abandoned_stages()?;

        let conn = self.conn.lock().unwrap_or_else(|e| e.into_inner());

        let mut referenced: HashSet<String> = HashSet::new();
        {
            let mut stmt = conn.prepare(
                "SELECT DISTINCT artifact_digest FROM actions WHERE artifact_digest IS NOT NULL",
            )?;
            let rows = stmt.query_map([], |row| row.get::<_, String>(0))?;
            for r in rows {
                referenced.insert(r?);
            }
        }

        let now = SystemTime::now();
        let mut artifact_sizes: Vec<(String, u64)> = Vec::new();
        let mut total_bytes = 0u64;

        if let Ok(rd) = fs::read_dir(self.cas.artifacts_dir()) {
            for entry in rd.flatten() {
                let name = entry.file_name().to_string_lossy().to_string();
                if name.starts_with('.') {
                    continue;
                }
                let Ok(ft) = entry.file_type() else {
                    continue;
                };
                let path = entry.path();
                if ft.is_symlink() {
                    if !referenced.contains(&name) {
                        let age_secs = fs::symlink_metadata(&path)
                            .and_then(|m| m.modified())
                            .ok()
                            .and_then(|mt| now.duration_since(mt).ok())
                            .map(|d| d.as_secs())
                            .unwrap_or(0);
                        if age_secs >= unreferenced_grace_secs {
                            let _ = fs::remove_file(&path);
                        }
                    }
                    continue;
                }
                if !ft.is_dir() {
                    continue;
                }
                let sz = dir_size_bytes(&path);
                if !referenced.contains(&name) {
                    let age_secs = fs::symlink_metadata(&path)
                        .and_then(|m| m.modified())
                        .ok()
                        .and_then(|mt| now.duration_since(mt).ok())
                        .map(|d| d.as_secs())
                        .unwrap_or(0);
                    if age_secs >= unreferenced_grace_secs && remove_dir_all_writable(&path).is_ok()
                    {
                        reclaimed += sz;
                    }
                } else {
                    total_bytes += sz;
                    artifact_sizes.push((name, sz));
                }
            }
        }

        if total_bytes <= max_bytes {
            return Ok(reclaimed);
        }

        let lru_rows: Vec<(String, Option<String>)> = {
            let mut stmt = conn.prepare(
                "SELECT compute_key, artifact_digest FROM actions
                 ORDER BY last_used_at ASC, created_at ASC",
            )?;
            let rows = stmt.query_map([], |row| Ok((row.get(0)?, row.get(1)?)))?;
            let mut out = Vec::new();
            for r in rows {
                out.push(r?);
            }
            out
        };

        let size_map: std::collections::HashMap<String, u64> = artifact_sizes.into_iter().collect();

        for (key, maybe_digest) in lru_rows {
            if total_bytes <= max_bytes {
                break;
            }
            conn.execute("DELETE FROM actions WHERE compute_key = ?1", params![key])?;
            if let Some(digest) = maybe_digest {
                let still_ref: i64 = conn.query_row(
                    "SELECT COUNT(*) FROM actions WHERE artifact_digest = ?1",
                    params![digest],
                    |row| row.get(0),
                )?;
                if still_ref == 0 && is_valid_digest(&digest) {
                    let dir = self.cas.artifact_dir(&digest);
                    if let Ok(meta) = fs::symlink_metadata(&dir) {
                        if meta.file_type().is_symlink() {
                            let _ = fs::remove_file(&dir);
                        } else if meta.file_type().is_dir() {
                            let sz = size_map
                                .get(&digest)
                                .copied()
                                .unwrap_or_else(|| dir_size_bytes(&dir));
                            if remove_dir_all_writable(&dir).is_ok() {
                                reclaimed += sz;
                                total_bytes = total_bytes.saturating_sub(sz);
                            }
                        }
                    }
                }
            }
        }

        Ok(reclaimed)
    }
}

#[test]
fn prune_reclaims_only_abandoned_stages() {
    use std::io::BufRead;
    use std::process::{Command, Stdio};

    const CHILD_ROOT: &str = "VEPO_TEST_STAGE_CHILD_ROOT";
    if let Some(root) = std::env::var_os(CHILD_ROOT) {
        // Exercise a standalone publisher without a batch's activity guard.
        let store = ComputeStore::open(Path::new(&root)).unwrap();
        let (_lease, stage) = store.cas().new_stage(None).unwrap();
        fs::write(stage.path().join("partial"), b"abc").unwrap();
        writeln!(std::io::stdout(), "stage-ready").unwrap();
        std::io::stdout().flush().unwrap();
        // EOF also releases the child if the parent panics before killing it.
        let _ = std::io::stdin().read_exact(&mut [0u8]);
        return;
    }

    let repo = TempDir::new().unwrap();
    let store = ComputeStore::open(repo.path()).unwrap();
    let unrelated = TempDir::new_in(&store.cas().tmp_dir).unwrap();
    let mut child = Command::new(std::env::current_exe().unwrap())
        .args([
            "--exact",
            "--nocapture",
            "compute::store::prune_reclaims_only_abandoned_stages",
        ])
        .env(CHILD_ROOT, repo.path())
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let output = std::io::BufReader::new(child.stdout.take().unwrap());
    assert!(output
        .lines()
        .any(|line| line.unwrap().contains("stage-ready")));
    assert!(matches!(
        store.cas().staging_lock().unwrap().try_lock(),
        Err(std::fs::TryLockError::WouldBlock)
    ));
    assert_eq!(store.stats().unwrap().artifact_count, 0);
    child.kill().unwrap();
    assert!(!child.wait().unwrap().success());
    assert_eq!(store.prune(0).unwrap(), 3);
    assert!(unrelated.path().exists());
    assert_eq!(store.prune(0).unwrap(), 0);
}

pub(crate) fn is_valid_digest(digest: &str) -> bool {
    digest.len() == 64
        && digest
            .bytes()
            .all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
}

fn is_sqlite_busy(err: &rusqlite::Error) -> bool {
    matches!(
        err,
        rusqlite::Error::SqliteFailure(
            rusqlite::ffi::Error {
                code: rusqlite::ErrorCode::DatabaseBusy | rusqlite::ErrorCode::DatabaseLocked,
                ..
            },
            _,
        )
    )
}

fn row_to_action_record(row: &rusqlite::Row<'_>) -> rusqlite::Result<ActionRecord> {
    Ok(ActionRecord {
        compute_key: row.get(0)?,
        recipe_digest: row.get(1)?,
        input_digest: row.get(2)?,
        observed_json: row.get(3)?,
        artifact_digest: row.get(4)?,
        exit_code: row.get(5)?,
        stdout: row.get(6)?,
        stderr: row.get(7)?,
        duration_ms: row.get::<_, i64>(8)?.max(0) as u64,
        cpu_ms: row.get::<_, i64>(9)?.max(0) as u64,
        producer_delta: row.get(10)?,
        created_at: row.get::<_, i64>(11)?.max(0) as u64,
        last_used_at: row.get::<_, i64>(12)?.max(0) as u64,
        hit_count: row.get::<_, i64>(13)?.max(0) as u64,
    })
}

pub(crate) fn unix_now_secs() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0)
}

fn compute_manifest_digest(output_roots: &[String], entries: &[ArtifactEntry]) -> String {
    manifest_digest(ARTIFACT_DOMAIN, output_roots, entries)
}

fn manifest_digest(domain: &[u8], output_roots: &[String], entries: &[ArtifactEntry]) -> String {
    let mut h = blake3::Hasher::new();
    h.update(&(domain.len() as u64).to_le_bytes());
    h.update(domain);
    h.update(&(output_roots.len() as u64).to_le_bytes());
    for root in output_roots {
        h.update(&(root.len() as u64).to_le_bytes());
        h.update(root.as_bytes());
    }
    h.update(&(entries.len() as u64).to_le_bytes());
    for e in entries {
        h.update(&(e.rel_path.len() as u64).to_le_bytes());
        h.update(e.rel_path.as_bytes());
        h.update(&(e.kind.len() as u64).to_le_bytes());
        h.update(e.kind.as_bytes());
        h.update(&[u8::from(e.executable)]);
        if domain != LEGACY_ARTIFACT_DOMAIN {
            h.update(&e.size.to_le_bytes());
        }
        h.update(&(e.blake3.len() as u64).to_le_bytes());
        h.update(e.blake3.as_bytes());
        match &e.link_target {
            Some(target) => {
                h.update(&[1]);
                h.update(&(target.len() as u64).to_le_bytes());
                h.update(target.as_bytes());
            }
            None => {
                h.update(&[0]);
            }
        }
    }
    h.finalize().to_hex().to_string()
}

fn hash_file(path: &Path) -> Result<String, ComputeError> {
    let mut f = File::open(path)?;
    let mut h = blake3::Hasher::new();
    let mut buf = [0u8; 64 * 1024];
    loop {
        let n = f.read(&mut buf)?;
        if n == 0 {
            break;
        }
        h.update(&buf[..n]);
    }
    Ok(h.finalize().to_hex().to_string())
}

fn charge_payload(remaining: &mut u64, bytes: u64) -> Result<(), ComputeError> {
    *remaining = remaining
        .checked_sub(bytes)
        .ok_or_else(|| ComputeError::ArtifactIntegrity("artifact exceeds 128 MiB".into()))?;
    Ok(())
}

// macOS full flushes dominate staging many small outputs. Bound open files
// per publisher and share a dedicated pool across concurrent publications.
// Other platforms retain serial flushes. Never publish before the last sync.
const SYNC_BATCH: usize = if cfg!(target_os = "macos") { 8 } else { 1 };

fn sync_staged_files(files: &mut Vec<File>) -> std::io::Result<()> {
    use rayon::prelude::*;
    use std::sync::OnceLock;
    static POOL: OnceLock<Option<rayon::ThreadPool>> = OnceLock::new();
    if files.len() > 1 {
        let pool = POOL.get_or_init(|| {
            rayon::ThreadPoolBuilder::new()
                .num_threads(SYNC_BATCH)
                .build()
                .ok()
        });
        if let Some(pool) = pool {
            pool.install(|| files.par_iter().try_for_each(File::sync_all))?;
            files.clear();
            return Ok(());
        }
    }
    files.drain(..).try_for_each(|file| file.sync_all())
}

fn copy_and_hash_file(
    src: &Path,
    dst: &Path,
    executable: bool,
    mut remaining: Option<&mut u64>,
    cancel: Option<&AtomicBool>,
) -> Result<(String, u64, File), ComputeError> {
    let mut r = File::open(src)?;
    let mut w = File::create(dst)?;
    let mut h = blake3::Hasher::new();
    let mut buf = [0u8; 64 * 1024];
    let mut total = 0u64;
    loop {
        let n = r.read(&mut buf)?;
        if n == 0 {
            break;
        }
        super::check_cancelled(cancel)?;
        if let Some(bytes) = remaining.as_deref_mut() {
            charge_payload(bytes, n as u64)?;
        }
        h.update(&buf[..n]);
        w.write_all(&buf[..n])?;
        total += n as u64;
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let mode = if executable { 0o755 } else { 0o644 };
        fs::set_permissions(dst, fs::Permissions::from_mode(mode))?;
    }
    Ok((h.finalize().to_hex().to_string(), total, w))
}

fn is_executable_meta(meta: &fs::Metadata) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        meta.permissions().mode() & 0o111 != 0
    }
    #[cfg(not(unix))]
    {
        let _ = meta;
        false
    }
}

pub(crate) fn create_symlink(target: &Path, link_path: &Path) -> std::io::Result<()> {
    #[cfg(unix)]
    {
        std::os::unix::fs::symlink(target, link_path)
    }
    #[cfg(not(unix))]
    {
        let _ = (target, link_path);
        Err(std::io::Error::new(
            std::io::ErrorKind::Unsupported,
            "symlinks unsupported on this platform",
        ))
    }
}

#[cfg(target_os = "macos")]
pub(crate) fn apfs_clonefile(src: &Path, dst: &Path) -> std::io::Result<()> {
    use std::ffi::CString;
    use std::os::unix::ffi::OsStrExt;
    extern "C" {
        fn clonefile(src: *const libc::c_char, dst: *const libc::c_char, flags: u32)
            -> libc::c_int;
    }
    let c_src = CString::new(src.as_os_str().as_bytes())
        .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidInput, e))?;
    let c_dst = CString::new(dst.as_os_str().as_bytes())
        .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidInput, e))?;
    let rc = unsafe { clonefile(c_src.as_ptr(), c_dst.as_ptr(), 0) };
    if rc == 0 {
        Ok(())
    } else {
        Err(std::io::Error::last_os_error())
    }
}

#[cfg(not(target_os = "macos"))]
pub(crate) fn apfs_clonefile(src: &Path, dst: &Path) -> std::io::Result<()> {
    Err(std::io::Error::new(
        std::io::ErrorKind::Unsupported,
        format!(
            "clonefile unavailable for {} -> {}",
            src.display(),
            dst.display()
        ),
    ))
}

/// Materialize an immutable CAS file via APFS CoW `clonefile`, falling back directly
/// to `fs::copy` (never `hard_link`, so job writes or chmod cannot mutate CAS blobs).
fn clone_or_copy_file(src: &Path, dst: &Path) -> std::io::Result<()> {
    if apfs_clonefile(src, dst).is_ok() {
        return Ok(());
    }
    fs::copy(src, dst)?;
    Ok(())
}

fn dir_size_bytes(dir: &Path) -> u64 {
    WalkDir::new(dir)
        .follow_links(false)
        .follow_root_links(false)
        .into_iter()
        .flatten()
        .filter_map(|e| e.metadata().ok())
        .filter(|m| m.is_file())
        .map(|m| m.len())
        .sum()
}

pub(crate) fn make_writable(path: &Path) -> std::io::Result<()> {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        if let Ok(meta) = fs::symlink_metadata(path) {
            if !meta.file_type().is_symlink() {
                let mode = meta.permissions().mode();
                let desired = if meta.is_dir() {
                    mode | 0o700
                } else {
                    mode | 0o600
                };
                if desired != mode {
                    let _ = fs::set_permissions(path, fs::Permissions::from_mode(desired));
                }
            }
        }
    }
    Ok(())
}

pub(crate) fn remove_dir_all_writable(dir: &Path) -> std::io::Result<()> {
    match fs::symlink_metadata(dir) {
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(()),
        Err(e) => return Err(e),
        Ok(meta) if meta.file_type().is_symlink() => return fs::remove_file(dir),
        Ok(meta) if !meta.file_type().is_dir() => {
            #[cfg(not(unix))]
            let _ = make_writable(dir);
            return fs::remove_file(dir);
        }
        Ok(_) => {}
    }
    for entry in WalkDir::new(dir)
        .follow_links(false)
        .follow_root_links(false)
        .into_iter()
        .flatten()
    {
        // Unix unlink checks the parent directory. Changing leaf modes
        // would also change any hard links outside this temporary tree.
        #[cfg(unix)]
        if !entry.file_type().is_dir() {
            continue;
        }
        if !entry.file_type().is_symlink() {
            let _ = make_writable(entry.path());
        }
    }
    fs::remove_dir_all(dir)
}

#[cfg(all(test, unix))]
mod virtual_sealing {
    use super::*;
    use std::os::unix::fs::{symlink, PermissionsExt};

    #[test]
    fn staging_propagates_sync_failure() {
        use std::os::fd::OwnedFd;
        use std::os::unix::net::UnixStream;
        let (stream, _peer) = UnixStream::pair().unwrap();
        let mut files = vec![
            tempfile::tempfile().unwrap(),
            File::from(OwnedFd::from(stream)),
        ];
        assert!(sync_staged_files(&mut files).is_err());
    }

    #[test]
    fn staging_includes_partial_final_batch() {
        let store = TempDir::new().unwrap();
        let cas = ArtifactCas::open(store.path()).unwrap();
        let workspace = TempDir::new().unwrap();
        let out = workspace.path().join("dist");
        fs::create_dir(&out).unwrap();
        for i in 0..17 {
            fs::write(out.join(format!("{i:02}")), [i]).unwrap();
        }
        let last = out.join("16");
        fs::set_permissions(&last, fs::Permissions::from_mode(0o755)).unwrap();
        let publish = || {
            cas.publish_outputs(workspace.path(), &["dist".into()])
                .unwrap()
                .unwrap()
        };
        let digest = publish();
        assert_eq!(digest, publish());
        let manifest = cas.verify_artifact(&digest).unwrap();
        assert!(manifest
            .entries
            .iter()
            .any(|e| e.rel_path == "dist/16" && e.executable));
        fs::write(last, b"updated").unwrap();
        let changed = publish();
        assert_ne!(digest, changed);
        cas.verify_artifact(&changed).unwrap();
        cas.verify_artifact(&digest).unwrap();
    }

    #[test]
    fn cleanup_keeps_external_link_modes_when_removing_readonly_trees() {
        let tmp = TempDir::new().unwrap();
        let outside = tmp.path().join("tool");
        fs::write(&outside, b"keep").unwrap();
        fs::set_permissions(&outside, fs::Permissions::from_mode(0o555)).unwrap();
        let tree = tmp.path().join("tree");
        let nested = tree.join("nested");
        fs::create_dir_all(&nested).unwrap();
        fs::hard_link(&outside, nested.join("tool")).unwrap();
        symlink(&outside, nested.join("link")).unwrap();
        for dir in [&nested, &tree] {
            fs::set_permissions(dir, fs::Permissions::from_mode(0o555)).unwrap();
        }
        remove_dir_all_writable(&tree).unwrap();
        assert!(!tree.exists());
        let leaf = tmp.path().join("leaf");
        fs::hard_link(&outside, &leaf).unwrap();
        remove_dir_all_writable(&leaf).unwrap();
        assert!(!leaf.exists());
        assert_eq!(fs::read(&outside).unwrap(), b"keep");
        assert_eq!(
            fs::metadata(&outside).unwrap().permissions().mode() & 0o777,
            0o555
        );
    }

    #[test]
    fn virtual_cancellation_releases_sealing_and_repair_waiters() {
        let storage = TempDir::new().unwrap();
        let cas = ArtifactCas::open(storage.path()).unwrap();
        let mount = TempDir::new().unwrap();
        fs::write(mount.path().join("output"), "payload").unwrap();
        let outputs = ["output".to_string()];
        let digest = cas
            .publish_virtual_outputs(mount.path(), &outputs, None)
            .unwrap()
            .unwrap();
        for operation in ["stage", "publish", "repair"] {
            let held = if operation == "stage" {
                let lock = cas.staging_lock().unwrap();
                lock.lock().unwrap();
                lock
            } else {
                cas.acquire_digest_lock(&digest, None).unwrap()
            };
            let flag = AtomicBool::new(false);
            let (send, recv) = std::sync::mpsc::channel();
            std::thread::scope(|scope| {
                scope.spawn(|| {
                    let result = if operation == "repair" {
                        cas.quarantine_if_corrupt(&digest, Some(&flag))
                    } else {
                        cas.publish_virtual_outputs(mount.path(), &outputs, Some(&flag))
                            .map(|_| ())
                    };
                    send.send(result).unwrap();
                });
                // The lock owner remains live until the waiter has returned.
                // Always release on timeout so a regression cannot hang the suite.
                assert!(recv.recv_timeout(Duration::from_millis(50)).is_err());
                flag.store(true, Ordering::Release);
                let result = recv.recv_timeout(Duration::from_secs(5));
                drop(held);
                let err = result.unwrap().unwrap_err();
                assert!(err.to_string().contains("cancelled"));
            });
            assert!(fs::read_dir(&cas.tmp_dir).unwrap().next().is_none());
            cas.verify_artifact(&digest).unwrap();
        }
    }

    #[test]
    fn virtual_limits_are_checked_before_staging() {
        let store = TempDir::new().unwrap();
        let cas = ArtifactCas::open(store.path()).unwrap();
        let mount = TempDir::new().unwrap();
        let root = mount.path();
        let large = File::create(root.join("large")).unwrap();
        large.set_len(MAX_ARTIFACT_BYTES as u64).unwrap();
        fs::write(root.join("extra"), [1]).unwrap();
        let outputs = ["large".into(), "extra".into()];
        let err = cas
            .publish_virtual_outputs(root, &outputs, None)
            .unwrap_err();
        assert!(matches!(err, ComputeError::ArtifactIntegrity(msg) if msg.contains("128 MiB")));
        let roots = vec!["file".to_string(); MAX_ARTIFACT_ENTRIES + 1];
        let err = cas.publish_virtual_outputs(root, &roots, None).unwrap_err();
        assert!(matches!(err, ComputeError::ArtifactIntegrity(msg) if msg.contains("entries")));
        // new_stage creates this lock even if the stage is later discarded.
        assert!(!cas.artifacts_dir().join(".staging.lock").exists());
    }

    #[test]
    fn virtual_stream_budget_is_shared_and_charged_before_writing() {
        let tmp = TempDir::new().unwrap();
        let src = tmp.path().join("src");
        let dst = tmp.path().join("dst");
        let mut remaining = 65_537;
        fs::write(&src, [1]).unwrap();
        copy_and_hash_file(&src, &dst, false, Some(&mut remaining), None).unwrap();
        fs::write(&src, vec![0; 65_537]).unwrap();
        let err = copy_and_hash_file(&src, &dst, false, Some(&mut remaining), None).unwrap_err();
        assert!(matches!(err, ComputeError::ArtifactIntegrity(_)));
        assert_eq!(fs::metadata(dst).unwrap().len(), 65_536);
        assert_eq!(remaining, 0);
    }

    #[test]
    fn partial_or_unmountable_output_is_never_published() {
        let store = TempDir::new().unwrap();
        let cas = ArtifactCas::open(store.path()).unwrap();
        let mount = TempDir::new().unwrap();
        let root = mount.path();
        let outputs = ["dist/".into(), "bin".into()];
        fs::create_dir_all(root.join("dist/empty")).unwrap();
        fs::write(root.join("dist/index"), vec![42; 131_073]).unwrap();
        assert!(cas.publish_virtual_outputs(root, &outputs, None).is_err());
        symlink("dist/index", root.join("bin")).unwrap();
        assert!(cas.publish_virtual_outputs(root, &outputs, None).is_err());
        fs::remove_file(root.join("bin")).unwrap();
        fs::write(root.join("bin"), "tool").unwrap();
        symlink("../../outside", root.join("dist/link")).unwrap();
        assert!(cas.publish_virtual_outputs(root, &outputs, None).is_err());
        fs::remove_file(root.join("dist/link")).unwrap();
        assert!(cas
            .publish_virtual_outputs(root, &["dist".into(), "dist/index".into()], None)
            .is_err());
        fs::create_dir(root.join("dist/node_modules")).unwrap();
        assert!(matches!(
            cas.publish_virtual_outputs(root, &outputs, None),
            Err(ComputeError::ArtifactIntegrity(_))
        ));
        assert!(fs::read_dir(cas.artifacts_dir()).unwrap().all(|e| {
            let path = e.unwrap().path();
            !path.join("manifest.json").exists()
        }));

        fs::remove_dir(root.join("dist/node_modules")).unwrap();
        fs::set_permissions(root.join("bin"), fs::Permissions::from_mode(0o755)).unwrap();
        let id = cas
            .publish_virtual_outputs(root, &outputs, None)
            .unwrap()
            .unwrap();
        assert_eq!(
            cas.publish_outputs(root, &outputs).unwrap(),
            Some(id.clone())
        );
        drop(mount);
        let manifest = cas.verify_artifact(&id).unwrap();
        assert_eq!(manifest.output_roots, ["bin", "dist"]);
        assert_eq!(manifest.entries.len(), 4);
        assert!(manifest.entries[0].executable);
        assert_eq!(manifest.entries[2].rel_path, "dist/empty");
        assert_eq!(manifest.entries[3].size, 131_073);
    }
}

#[test]
fn pinned_verification_shares_success_until_batch_release() {
    let root = tempfile::tempdir().unwrap();
    let store = ComputeStore::open(root.path()).unwrap();
    let count = AtomicU64::new(0);
    let verify = || {
        count.fetch_add(1, Ordering::Relaxed);
        true
    };
    {
        let pin = store.acquire_activity_guard().unwrap();
        assert!(!pin.verify_once("a", || false));
        std::thread::scope(|scope| {
            for _ in 0..8 {
                scope.spawn(|| assert!(pin.verify_once("a", verify)));
            }
        });
        assert!(pin.verify_once("b", verify));
        assert_eq!(count.load(Ordering::Relaxed), 2);
    }
    let next = store.acquire_activity_guard().unwrap();
    assert!(next.verify_once("a", verify));
    assert_eq!(count.load(Ordering::Relaxed), 3);
}

use crate::split_plane::SplitPlaneClassifier;
use crate::{RawWrite, RawWriteSet};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs;
use std::io::{Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};
use thiserror::Error;
use vepo_core::validate_rel_path;
use vepo_direct::VirtualView;

/// Matches Apple FSKit's `FSItem.Identifier.parentOfRoot.rawValue`.
pub const PARENT_OF_ROOT_INO: u64 = 1;
/// Matches Apple FSKit's `FSItem.Identifier.rootDirectory.rawValue`.
pub const ROOT_INO: u64 = 2;

#[derive(Debug, Error)]
pub enum VfsError {
    #[error("entry not found")]
    NotFound,
    #[error("entry already exists")]
    AlreadyExists,
    #[error("not a directory")]
    NotADirectory,
    #[error("is a directory")]
    IsADirectory,
    #[error("directory not empty")]
    NotEmpty,
    #[error("permission denied")]
    PermissionDenied,
    #[error("invalid argument: {0}")]
    InvalidArgument(String),
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
}

impl VfsError {
    /// POSIX errno value suitable for FSKit `NSError(domain: NSPOSIXErrorDomain, code:)`.
    pub fn errno(&self) -> i32 {
        match self {
            Self::NotFound => libc::ENOENT,
            Self::AlreadyExists => libc::EEXIST,
            Self::NotADirectory => libc::ENOTDIR,
            Self::IsADirectory => libc::EISDIR,
            Self::NotEmpty => libc::ENOTEMPTY,
            Self::PermissionDenied => libc::EACCES,
            Self::InvalidArgument(_) => libc::EINVAL,
            Self::Io(e) => e.raw_os_error().unwrap_or(libc::EIO),
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum VfsItemKind {
    File,
    Directory,
    Symlink,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct VfsAttr {
    pub ino: u64,
    pub parent_ino: u64,
    pub kind: VfsItemKind,
    pub size: u64,
    pub mode: u32,
    pub nlink: u32,
    pub uid: u32,
    pub gid: u32,
    pub atime_sec: i64,
    pub atime_nsec: u32,
    pub mtime_sec: i64,
    pub mtime_nsec: u32,
    pub ctime_sec: i64,
    pub ctime_nsec: u32,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct VfsDirEntry {
    pub name: String,
    pub ino: u64,
    pub kind: VfsItemKind,
    pub next_cookie: u64,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize, Default)]
pub struct SetAttrReq {
    pub size: Option<u64>,
    pub mode: Option<u32>,
    pub mtime_sec: Option<i64>,
    pub mtime_nsec: Option<u32>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct VfsStatFs {
    pub volume_name: String,
    pub block_size: u32,
    pub total_blocks: u64,
    pub free_blocks: u64,
    pub avail_blocks: u64,
    pub total_files: u64,
    pub free_files: u64,
    pub generation: u64,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct SwitchDeltaReport {
    pub generation: u64,
    pub delta_id: String,
    pub applied_files: usize,
    pub deleted_files: usize,
    pub preserved_upper_entries: usize,
}

#[derive(Debug, Clone)]
enum DeltaEntry {
    File { bytes: Vec<u8>, executable: bool },
    Symlink { target: String },
}

#[derive(Debug, Clone)]
enum UpperEntry {
    File {
        bytes: Vec<u8>,
        mode: u32,
        mtime_sec: i64,
        mtime_nsec: u32,
    },
    Dir {
        mode: u32,
        mtime_sec: i64,
        mtime_nsec: u32,
    },
    Symlink {
        target: String,
        mtime_sec: i64,
        mtime_nsec: u32,
    },
    Whiteout,
}

fn now_timespec() -> (i64, u32) {
    let dur = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default();
    (dur.as_secs() as i64, dur.subsec_nanos())
}

fn current_uid_gid() -> (u32, u32) {
    #[cfg(unix)]
    unsafe {
        (libc::geteuid(), libc::getegid())
    }
    #[cfg(not(unix))]
    {
        (0, 0)
    }
}

/// Pure-Rust three-tier copy-on-write Virtual Filesystem engine backing macOS 15.4+ FSKit
/// (and reusable by Linux FUSE or in-process tests).
///
/// Layers (highest to lowest priority):
/// 1. `upper`: in-memory CoW writes, creations, renames, and whiteouts (never mutates host repo).
/// 2. `delta`: touched files/symlinks/deletions from the active `vepo` `VirtualView`.
/// 3. `repo_root`: zero-copy read-only passthrough to host repo (including `node_modules`, `.venv`, etc.).
pub struct VfsEngine {
    git: Option<crate::git_lower::GitLower>,
    repo_root: PathBuf,
    volume_name: String,
    delta_id: String,
    generation: u64,
    readonly: bool,
    readonly_paths: Vec<String>,
    uid: u32,
    gid: u32,
    mount_time: (i64, u32),
    next_ino: u64,
    path_to_ino: HashMap<String, u64>,
    ino_to_path: HashMap<u64, String>,
    delta_files: BTreeMap<String, DeltaEntry>,
    delta_dirs: BTreeSet<String>,
    delta_deleted: BTreeSet<String>,
    upper: BTreeMap<String, UpperEntry>,
}

impl VfsEngine {
    pub fn new(
        repo_root: impl AsRef<Path>,
        volume_name: impl Into<String>,
        delta_id: impl Into<String>,
        view: &VirtualView<'_>,
        virtual_env_file: Option<&str>,
        readonly: bool,
        readonly_paths: Vec<String>,
    ) -> Result<Self, VfsError> {
        let repo_root = fs::canonicalize(repo_root.as_ref())
            .unwrap_or_else(|_| repo_root.as_ref().to_path_buf());
        let (uid, gid) = current_uid_gid();
        let mount_time = now_timespec();

        let mut path_to_ino = HashMap::new();
        let mut ino_to_path = HashMap::new();
        path_to_ino.insert(String::new(), ROOT_INO);
        ino_to_path.insert(ROOT_INO, String::new());

        let mut engine = Self {
            git: None,
            repo_root,
            volume_name: volume_name.into(),
            delta_id: delta_id.into(),
            generation: 1,
            readonly,
            readonly_paths: readonly_paths
                .into_iter()
                .map(|p| p.trim_matches('/').to_string())
                .filter(|p| !p.is_empty())
                .collect(),
            uid,
            gid,
            mount_time,
            next_ino: ROOT_INO + 1,
            path_to_ino,
            ino_to_path,
            delta_files: BTreeMap::new(),
            delta_dirs: BTreeSet::new(),
            delta_deleted: BTreeSet::new(),
            upper: BTreeMap::new(),
        };
        engine.load_delta_layer(view, virtual_env_file)?;
        Ok(engine)
    }

    /// A persistent leased mount must outlive host edits and branch switches.
    pub(crate) fn pin_git(&mut self, base: &str) -> Result<(), VfsError> {
        let mut git = crate::git_lower::GitLower::open(&self.repo_root, base)?;
        if std::env::var("VEPO_SLOT_PREFETCH").as_deref() == Ok("1") {
            let start = std::time::Instant::now();
            let entry = std::env::var("VEPO_SLOT_ENTRY")
                .ok()
                .and_then(|p| validate_rel_path(&p).ok());
            let roots = self.delta_files.keys().cloned().chain(entry);
            git.prefetched = crate::slot_prefetch::collect(
                roots,
                |rel| match self.delta_files.get(rel) {
                    Some(DeltaEntry::File { bytes, .. }) => Some(bytes.as_slice()),
                    _ => None,
                },
                |rel, budget| {
                    if self.delta_deleted.contains(rel) || self.delta_files.contains_key(rel) {
                        return None;
                    }
                    let (kind, _, size) = git.stat(rel).ok()?;
                    if kind != VfsItemKind::File || size > budget as u64 {
                        return None;
                    }
                    git.blob(rel).ok()
                },
            );
            crate::trace_slot_phase("prefetch", start);
        }
        self.delta_files.insert(
            ".git".into(),
            DeltaEntry::File {
                bytes: git.gitfile(),
                executable: false,
            },
        );
        self.readonly_paths.push(".git".into());
        self.git = Some(git);
        Ok(())
    }

    fn load_delta_layer(
        &mut self,
        view: &VirtualView<'_>,
        virtual_env_file: Option<&str>,
    ) -> Result<(), VfsError> {
        self.delta_files.clear();
        self.delta_dirs.clear();
        self.delta_deleted.clear();

        for raw_rel in view.touched_paths() {
            let rel = validate_rel_path(&raw_rel)
                .map_err(|e| VfsError::InvalidArgument(e.to_string()))?;
            if let Some(target) = view.symlink_target(&rel) {
                self.record_delta_ancestors(&rel);
                self.delta_files.insert(rel, DeltaEntry::Symlink { target });
            } else {
                match view.read_file(&rel) {
                    Ok(Some((bytes, executable))) => {
                        self.record_delta_ancestors(&rel);
                        self.delta_files
                            .insert(rel, DeltaEntry::File { bytes, executable });
                    }
                    Ok(None) => {
                        self.delta_deleted.insert(rel);
                    }
                    Err(e) => {
                        return Err(VfsError::InvalidArgument(format!(
                            "failed to project delta path `{rel}`: {e}"
                        )));
                    }
                }
            }
        }

        if let Some(env_content) = virtual_env_file {
            self.delta_deleted.remove(".env");
            self.delta_files.insert(
                ".env".to_string(),
                DeltaEntry::File {
                    bytes: env_content.as_bytes().to_vec(),
                    executable: false,
                },
            );
        }

        Ok(())
    }

    fn record_delta_ancestors(&mut self, rel: &str) {
        let mut cur = rel;
        while let Some((parent, _)) = cur.rsplit_once('/') {
            if parent.is_empty() {
                break;
            }
            if !self.delta_dirs.insert(parent.to_string()) {
                break;
            }
            cur = parent;
        }
    }

    pub fn generation(&self) -> u64 {
        self.generation
    }

    pub fn delta_id(&self) -> &str {
        &self.delta_id
    }

    pub fn repo_root(&self) -> &Path {
        &self.repo_root
    }

    /// Instantly re-point the lower Delta layer to a different Delta without unmounting.
    /// When `discard_upper` is true, uncaptured in-memory writes are cleared.
    pub fn switch_delta(
        &mut self,
        delta_id: impl Into<String>,
        view: &VirtualView<'_>,
        virtual_env_file: Option<&str>,
        discard_upper: bool,
    ) -> Result<SwitchDeltaReport, VfsError> {
        if self.git.is_some() {
            return Err(VfsError::PermissionDenied);
        }
        // Track previously delta-touched paths so we can rotate their inodes on switch
        // (prevents stale kernel UBC page cache hits while keeping `node_modules` inodes warm).
        let mut stale_paths: BTreeSet<String> = self.delta_files.keys().cloned().collect();
        stale_paths.extend(self.delta_deleted.iter().cloned());
        if discard_upper {
            stale_paths.extend(self.upper.keys().cloned());
        }

        self.load_delta_layer(view, virtual_env_file)?;
        if discard_upper {
            self.upper.clear();
        }
        stale_paths.extend(self.delta_files.keys().cloned());
        stale_paths.extend(self.delta_deleted.iter().cloned());
        for rel in &stale_paths {
            if !rel.is_empty() {
                if let Some(old_ino) = self.path_to_ino.remove(rel) {
                    self.ino_to_path.remove(&old_ino);
                }
            }
        }

        self.delta_id = delta_id.into();
        self.generation = self.generation.saturating_add(1);
        let (now_sec, now_nsec) = now_timespec();
        // Guarantee strictly advancing mtime/ctime so macOS kernel VFS/UBC invalidates cached pages.
        self.mount_time = if now_sec > self.mount_time.0 {
            (now_sec, now_nsec)
        } else {
            (self.mount_time.0 + 1, now_nsec)
        };
        Ok(SwitchDeltaReport {
            generation: self.generation,
            delta_id: self.delta_id.clone(),
            applied_files: self.delta_files.len(),
            deleted_files: self.delta_deleted.len(),
            preserved_upper_entries: self.upper.len(),
        })
    }

    fn is_hidden_host_name(rel: &str) -> bool {
        rel == ".vepo" || rel.starts_with(".vepo/")
    }

    fn is_macos_volume_metadata(rel: &str) -> bool {
        let base = rel.rsplit('/').next().unwrap_or(rel);
        rel == ".fseventsd"
            || rel.starts_with(".fseventsd/")
            || rel == ".Spotlight-V100"
            || rel.starts_with(".Spotlight-V100/")
            || rel == ".Trashes"
            || rel.starts_with(".Trashes/")
            || rel == ".TemporaryItems"
            || rel.starts_with(".TemporaryItems/")
            || base == ".DS_Store"
            || base.starts_with("._")
    }

    fn check_writable(&self, rel: &str) -> Result<(), VfsError> {
        if self.readonly {
            return Err(VfsError::PermissionDenied);
        }
        for ro in &self.readonly_paths {
            if rel == ro || rel.starts_with(&format!("{ro}/")) {
                return Err(VfsError::PermissionDenied);
            }
        }
        Ok(())
    }

    fn validate_child_name(name: &str) -> Result<(), VfsError> {
        if name.is_empty()
            || name == "."
            || name == ".."
            || name.contains('/')
            || name.contains('\0')
        {
            return Err(VfsError::InvalidArgument(format!(
                "invalid filename `{name}`"
            )));
        }
        Ok(())
    }

    fn join_rel(parent_rel: &str, name: &str) -> String {
        if parent_rel.is_empty() {
            name.to_string()
        } else {
            format!("{parent_rel}/{name}")
        }
    }

    fn parent_rel(rel: &str) -> &str {
        match rel.rsplit_once('/') {
            Some((p, _)) => p,
            None => "",
        }
    }

    fn intern_path(&mut self, rel: &str) -> u64 {
        if let Some(&ino) = self.path_to_ino.get(rel) {
            return ino;
        }
        let ino = self.next_ino;
        self.next_ino += 1;
        self.path_to_ino.insert(rel.to_string(), ino);
        self.ino_to_path.insert(ino, rel.to_string());
        ino
    }

    fn path_for_ino(&self, ino: u64) -> Result<String, VfsError> {
        self.ino_to_path
            .get(&ino)
            .cloned()
            .ok_or(VfsError::NotFound)
    }

    fn is_whiteouted(&self, rel: &str) -> bool {
        if rel.is_empty() {
            return false;
        }
        if matches!(self.upper.get(rel), Some(UpperEntry::Whiteout)) {
            return true;
        }
        // Check if any ancestor is whiteouted (and not recreated as an upper entry at `rel`).
        let mut cur = rel;
        while let Some((parent, _)) = cur.rsplit_once('/') {
            if parent.is_empty() {
                break;
            }
            if matches!(self.upper.get(parent), Some(UpperEntry::Whiteout)) {
                return true;
            }
            cur = parent;
        }
        false
    }

    fn has_upper_ancestor_dir(&self, rel: &str) -> bool {
        let prefix = if rel.is_empty() {
            String::new()
        } else {
            format!("{rel}/")
        };
        for (k, v) in self.upper.range(prefix.clone()..) {
            if !k.starts_with(&prefix) {
                break;
            }
            if !matches!(v, UpperEntry::Whiteout) {
                return true;
            }
        }
        false
    }

    fn host_path(&self, rel: &str) -> PathBuf {
        if rel.is_empty() {
            self.repo_root.clone()
        } else {
            self.repo_root.join(rel)
        }
    }

    fn attr_for_path(&mut self, rel: &str) -> Result<VfsAttr, VfsError> {
        if Self::is_hidden_host_name(rel) {
            return Err(VfsError::NotFound);
        }
        let ino = self.intern_path(rel);
        let parent_ino = if rel.is_empty() {
            PARENT_OF_ROOT_INO
        } else {
            let p = Self::parent_rel(rel).to_string();
            self.intern_path(&p)
        };

        if rel.is_empty() {
            return Ok(VfsAttr {
                ino: ROOT_INO,
                parent_ino: PARENT_OF_ROOT_INO,
                kind: VfsItemKind::Directory,
                size: 0,
                mode: 0o755,
                nlink: 2,
                uid: self.uid,
                gid: self.gid,
                atime_sec: self.mount_time.0,
                atime_nsec: self.mount_time.1,
                mtime_sec: self.mount_time.0,
                mtime_nsec: self.mount_time.1,
                ctime_sec: self.mount_time.0,
                ctime_nsec: self.mount_time.1,
            });
        }

        // 1. Check upper layer first
        if let Some(entry) = self.upper.get(rel) {
            return match entry {
                UpperEntry::Whiteout => Err(VfsError::NotFound),
                UpperEntry::File {
                    bytes,
                    mode,
                    mtime_sec,
                    mtime_nsec,
                } => Ok(VfsAttr {
                    ino,
                    parent_ino,
                    kind: VfsItemKind::File,
                    size: bytes.len() as u64,
                    mode: *mode & 0o7777,
                    nlink: 1,
                    uid: self.uid,
                    gid: self.gid,
                    atime_sec: *mtime_sec,
                    atime_nsec: *mtime_nsec,
                    mtime_sec: *mtime_sec,
                    mtime_nsec: *mtime_nsec,
                    ctime_sec: *mtime_sec,
                    ctime_nsec: *mtime_nsec,
                }),
                UpperEntry::Dir {
                    mode,
                    mtime_sec,
                    mtime_nsec,
                } => Ok(VfsAttr {
                    ino,
                    parent_ino,
                    kind: VfsItemKind::Directory,
                    size: 0,
                    mode: *mode & 0o7777,
                    nlink: 2,
                    uid: self.uid,
                    gid: self.gid,
                    atime_sec: *mtime_sec,
                    atime_nsec: *mtime_nsec,
                    mtime_sec: *mtime_sec,
                    mtime_nsec: *mtime_nsec,
                    ctime_sec: *mtime_sec,
                    ctime_nsec: *mtime_nsec,
                }),
                UpperEntry::Symlink {
                    target,
                    mtime_sec,
                    mtime_nsec,
                } => Ok(VfsAttr {
                    ino,
                    parent_ino,
                    kind: VfsItemKind::Symlink,
                    size: target.len() as u64,
                    mode: 0o777,
                    nlink: 1,
                    uid: self.uid,
                    gid: self.gid,
                    atime_sec: *mtime_sec,
                    atime_nsec: *mtime_nsec,
                    mtime_sec: *mtime_sec,
                    mtime_nsec: *mtime_nsec,
                    ctime_sec: *mtime_sec,
                    ctime_nsec: *mtime_nsec,
                }),
            };
        }

        if self.is_whiteouted(rel) {
            return Err(VfsError::NotFound);
        }

        // 2. Check delta layer
        if let Some(entry) = self.delta_files.get(rel) {
            return match entry {
                DeltaEntry::File { bytes, executable } => Ok(VfsAttr {
                    ino,
                    parent_ino,
                    kind: VfsItemKind::File,
                    size: bytes.len() as u64,
                    mode: if *executable { 0o755 } else { 0o644 },
                    nlink: 1,
                    uid: self.uid,
                    gid: self.gid,
                    atime_sec: self.mount_time.0,
                    atime_nsec: self.mount_time.1,
                    mtime_sec: self.mount_time.0,
                    mtime_nsec: self.mount_time.1,
                    ctime_sec: self.mount_time.0,
                    ctime_nsec: self.mount_time.1,
                }),
                DeltaEntry::Symlink { target } => Ok(VfsAttr {
                    ino,
                    parent_ino,
                    kind: VfsItemKind::Symlink,
                    size: target.len() as u64,
                    mode: 0o777,
                    nlink: 1,
                    uid: self.uid,
                    gid: self.gid,
                    atime_sec: self.mount_time.0,
                    atime_nsec: self.mount_time.1,
                    mtime_sec: self.mount_time.0,
                    mtime_nsec: self.mount_time.1,
                    ctime_sec: self.mount_time.0,
                    ctime_nsec: self.mount_time.1,
                }),
            };
        }

        if self.delta_deleted.contains(rel) {
            return Err(VfsError::NotFound);
        }

        if self.delta_dirs.contains(rel) || self.has_upper_ancestor_dir(rel) {
            return Ok(VfsAttr {
                ino,
                parent_ino,
                kind: VfsItemKind::Directory,
                size: 0,
                mode: 0o755,
                nlink: 2,
                uid: self.uid,
                gid: self.gid,
                atime_sec: self.mount_time.0,
                atime_nsec: self.mount_time.1,
                mtime_sec: self.mount_time.0,
                mtime_nsec: self.mount_time.1,
                ctime_sec: self.mount_time.0,
                ctime_nsec: self.mount_time.1,
            });
        }

        if let Some(git) = &mut self.git {
            let (kind, mode, size) = git.stat(rel)?;
            let (sec, nsec) = self.mount_time;
            return Ok(VfsAttr {
                ino,
                parent_ino,
                kind,
                size,
                mode,
                uid: self.uid,
                gid: self.gid,
                nlink: if kind == VfsItemKind::Directory { 2 } else { 1 },
                atime_sec: sec,
                atime_nsec: nsec,
                mtime_sec: sec,
                mtime_nsec: nsec,
                ctime_sec: sec,
                ctime_nsec: nsec,
            });
        }

        // 3. Fall through to host repo (zero-copy read-only passthrough)
        let host = self.host_path(rel);
        let meta = fs::symlink_metadata(&host).map_err(|e| {
            if e.kind() == std::io::ErrorKind::NotFound {
                VfsError::NotFound
            } else {
                VfsError::Io(e)
            }
        })?;
        let ft = meta.file_type();
        let kind = if ft.is_symlink() {
            VfsItemKind::Symlink
        } else if ft.is_dir() {
            VfsItemKind::Directory
        } else {
            VfsItemKind::File
        };

        #[cfg(unix)]
        let (
            mode,
            nlink,
            uid,
            gid,
            atime_sec,
            atime_nsec,
            mtime_sec,
            mtime_nsec,
            ctime_sec,
            ctime_nsec,
        ) = {
            use std::os::unix::fs::MetadataExt;
            (
                meta.mode() & 0o7777,
                meta.nlink().min(u32::MAX as u64) as u32,
                meta.uid(),
                meta.gid(),
                meta.atime(),
                meta.atime_nsec().max(0) as u32,
                meta.mtime(),
                meta.mtime_nsec().max(0) as u32,
                meta.ctime(),
                meta.ctime_nsec().max(0) as u32,
            )
        };
        #[cfg(not(unix))]
        let (
            mode,
            nlink,
            uid,
            gid,
            atime_sec,
            atime_nsec,
            mtime_sec,
            mtime_nsec,
            ctime_sec,
            ctime_nsec,
        ) = (
            if kind == VfsItemKind::Directory {
                0o755
            } else {
                0o644
            },
            1u32,
            self.uid,
            self.gid,
            self.mount_time.0,
            self.mount_time.1,
            self.mount_time.0,
            self.mount_time.1,
            self.mount_time.0,
            self.mount_time.1,
        );

        Ok(VfsAttr {
            ino,
            parent_ino,
            kind,
            size: meta.len(),
            mode,
            nlink,
            uid,
            gid,
            atime_sec,
            atime_nsec,
            mtime_sec,
            mtime_nsec,
            ctime_sec,
            ctime_nsec,
        })
    }

    pub fn getattr(&mut self, ino: u64) -> Result<VfsAttr, VfsError> {
        let rel = self.path_for_ino(ino)?;
        self.attr_for_path(&rel)
    }

    pub fn lookup(&mut self, parent_ino: u64, name: &str) -> Result<VfsAttr, VfsError> {
        Self::validate_child_name(name)?;
        let parent_rel = self.path_for_ino(parent_ino)?;
        let parent_attr = self.attr_for_path(&parent_rel)?;
        if parent_attr.kind != VfsItemKind::Directory {
            return Err(VfsError::NotADirectory);
        }
        let child_rel = Self::join_rel(&parent_rel, name);
        self.attr_for_path(&child_rel)
    }

    fn collect_dir_children(
        &mut self,
        dir_rel: &str,
    ) -> Result<Vec<(String, u64, VfsItemKind)>, VfsError> {
        let dir_attr = self.attr_for_path(dir_rel)?;
        if dir_attr.kind != VfsItemKind::Directory {
            return Err(VfsError::NotADirectory);
        }

        let mut names: BTreeSet<String> = BTreeSet::new();

        // 1. Host repo directory entries (only if dir is not whiteouted)
        if let Some(git) = &mut self.git {
            names.extend(git.children(dir_rel)?);
        } else if !self.is_whiteouted(dir_rel) {
            let host = self.host_path(dir_rel);
            if let Ok(rd) = fs::read_dir(&host) {
                for entry in rd.flatten() {
                    if let Some(name) = entry.file_name().to_str() {
                        let child_rel = Self::join_rel(dir_rel, name);
                        if !Self::is_hidden_host_name(&child_rel) {
                            names.insert(name.to_string());
                        }
                    }
                }
            }
        }

        // 2. Delta files & dirs direct children
        let prefix = if dir_rel.is_empty() {
            String::new()
        } else {
            format!("{dir_rel}/")
        };
        for k in self.delta_files.keys() {
            if let Some(rest) = k.strip_prefix(&prefix) {
                if let Some(first) = rest.split('/').next() {
                    if !first.is_empty() {
                        names.insert(first.to_string());
                    }
                }
            }
        }
        for k in &self.delta_dirs {
            if let Some(rest) = k.strip_prefix(&prefix) {
                if let Some(first) = rest.split('/').next() {
                    if !first.is_empty() {
                        names.insert(first.to_string());
                    }
                }
            }
        }

        // 3. Upper layer direct children
        for (k, v) in &self.upper {
            if let Some(rest) = k.strip_prefix(&prefix) {
                if let Some(first) = rest.split('/').next() {
                    if !first.is_empty() {
                        if !rest.contains('/') && matches!(v, UpperEntry::Whiteout) {
                            names.remove(first);
                        } else if !matches!(v, UpperEntry::Whiteout) {
                            names.insert(first.to_string());
                        }
                    }
                }
            }
        }

        let mut out = Vec::with_capacity(names.len());
        for name in names {
            let child_rel = Self::join_rel(dir_rel, &name);
            match self.attr_for_path(&child_rel) {
                Ok(attr) => out.push((name, attr.ino, attr.kind)),
                Err(VfsError::NotFound) => {}
                Err(e) if self.git.is_some() => return Err(e),
                Err(_) => {}
            }
        }
        Ok(out)
    }

    pub fn readdir(
        &mut self,
        dir_ino: u64,
        cookie: u64,
        max_entries: usize,
    ) -> Result<(Vec<VfsDirEntry>, bool), VfsError> {
        let dir_rel = self.path_for_ino(dir_ino)?;
        let all = self.collect_dir_children(&dir_rel)?;
        let start = cookie as usize;
        if start >= all.len() {
            return Ok((Vec::new(), true));
        }
        let limit = if max_entries == 0 {
            all.len()
        } else {
            max_entries
        };
        let end = (start + limit).min(all.len());
        let eof = end >= all.len();
        let entries = all[start..end]
            .iter()
            .enumerate()
            .map(|(idx, (name, ino, kind))| VfsDirEntry {
                name: name.clone(),
                ino: *ino,
                kind: *kind,
                next_cookie: (start + idx + 1) as u64,
            })
            .collect();
        Ok((entries, eof))
    }

    pub fn read(&mut self, ino: u64, offset: u64, len: usize) -> Result<Vec<u8>, VfsError> {
        let rel = self.path_for_ino(ino)?;
        let attr = self.attr_for_path(&rel)?;
        if attr.kind != VfsItemKind::File {
            return Err(VfsError::IsADirectory);
        }

        if let Some(UpperEntry::File { bytes, .. }) = self.upper.get(&rel) {
            return Ok(slice_bytes(bytes, offset, len));
        }
        if rel == ".git" {
            if let Some(git) = &mut self.git {
                git.ensure_index()?;
            }
        }
        if let Some(DeltaEntry::File { bytes, .. }) = self.delta_files.get(&rel) {
            return Ok(slice_bytes(bytes, offset, len));
        }

        if let Some(git) = &mut self.git {
            if let Some(bytes) = git.prefetched.get(&rel) {
                return Ok(slice_bytes(bytes, offset, len));
            }
            return Ok(slice_bytes(&git.blob(&rel)?, offset, len));
        }
        // Direct range read from host file (zero full-file copy for large files)
        let host = self.host_path(&rel);
        let mut f = fs::File::open(&host)?;
        f.seek(SeekFrom::Start(offset))?;
        let mut buf = vec![0u8; len];
        let mut total = 0usize;
        while total < len {
            let n = f.read(&mut buf[total..])?;
            if n == 0 {
                break;
            }
            total += n;
        }
        buf.truncate(total);
        Ok(buf)
    }

    fn ensure_upper_file(&mut self, rel: &str) -> Result<(), VfsError> {
        if matches!(self.upper.get(rel), Some(UpperEntry::File { .. })) {
            return Ok(());
        }
        let attr = self.attr_for_path(rel)?;
        if attr.kind != VfsItemKind::File {
            return Err(VfsError::IsADirectory);
        }
        let bytes = if let Some(DeltaEntry::File { bytes, .. }) = self.delta_files.get(rel) {
            bytes.clone()
        } else if let Some(git) = &mut self.git {
            git.blob(rel)?
        } else {
            fs::read(self.host_path(rel))?
        };
        let (sec, nsec) = now_timespec();
        self.upper.insert(
            rel.to_string(),
            UpperEntry::File {
                bytes,
                mode: attr.mode,
                mtime_sec: sec,
                mtime_nsec: nsec,
            },
        );
        Ok(())
    }

    pub fn write(&mut self, ino: u64, offset: u64, data: &[u8]) -> Result<u64, VfsError> {
        let rel = self.path_for_ino(ino)?;
        self.check_writable(&rel)?;
        self.ensure_upper_file(&rel)?;
        let (sec, nsec) = now_timespec();
        if let Some(UpperEntry::File {
            bytes,
            mtime_sec,
            mtime_nsec,
            ..
        }) = self.upper.get_mut(&rel)
        {
            let start = offset as usize;
            let end = start.saturating_add(data.len());
            if end > bytes.len() {
                bytes.resize(end, 0);
            }
            bytes[start..end].copy_from_slice(data);
            *mtime_sec = sec;
            *mtime_nsec = nsec;
            Ok(data.len() as u64)
        } else {
            Err(VfsError::NotFound)
        }
    }

    pub fn create_file(
        &mut self,
        parent_ino: u64,
        name: &str,
        mode: u32,
    ) -> Result<VfsAttr, VfsError> {
        Self::validate_child_name(name)?;
        let parent_rel = self.path_for_ino(parent_ino)?;
        let parent_attr = self.attr_for_path(&parent_rel)?;
        if parent_attr.kind != VfsItemKind::Directory {
            return Err(VfsError::NotADirectory);
        }
        let child_rel = Self::join_rel(&parent_rel, name);
        self.check_writable(&child_rel)?;
        if self.attr_for_path(&child_rel).is_ok() {
            return Err(VfsError::AlreadyExists);
        }
        let (sec, nsec) = now_timespec();
        self.upper.insert(
            child_rel.clone(),
            UpperEntry::File {
                bytes: Vec::new(),
                mode: if mode == 0 { 0o644 } else { mode & 0o7777 },
                mtime_sec: sec,
                mtime_nsec: nsec,
            },
        );
        self.attr_for_path(&child_rel)
    }

    pub fn mkdir(&mut self, parent_ino: u64, name: &str, mode: u32) -> Result<VfsAttr, VfsError> {
        Self::validate_child_name(name)?;
        let parent_rel = self.path_for_ino(parent_ino)?;
        let parent_attr = self.attr_for_path(&parent_rel)?;
        if parent_attr.kind != VfsItemKind::Directory {
            return Err(VfsError::NotADirectory);
        }
        let child_rel = Self::join_rel(&parent_rel, name);
        self.check_writable(&child_rel)?;
        if self.attr_for_path(&child_rel).is_ok() {
            return Err(VfsError::AlreadyExists);
        }
        let (sec, nsec) = now_timespec();
        self.upper.insert(
            child_rel.clone(),
            UpperEntry::Dir {
                mode: if mode == 0 { 0o755 } else { mode & 0o7777 },
                mtime_sec: sec,
                mtime_nsec: nsec,
            },
        );
        self.attr_for_path(&child_rel)
    }

    pub fn symlink(
        &mut self,
        parent_ino: u64,
        name: &str,
        target: &str,
    ) -> Result<VfsAttr, VfsError> {
        Self::validate_child_name(name)?;
        let parent_rel = self.path_for_ino(parent_ino)?;
        let parent_attr = self.attr_for_path(&parent_rel)?;
        if parent_attr.kind != VfsItemKind::Directory {
            return Err(VfsError::NotADirectory);
        }
        let child_rel = Self::join_rel(&parent_rel, name);
        self.check_writable(&child_rel)?;
        if self.attr_for_path(&child_rel).is_ok() {
            return Err(VfsError::AlreadyExists);
        }
        let (sec, nsec) = now_timespec();
        self.upper.insert(
            child_rel.clone(),
            UpperEntry::Symlink {
                target: target.to_string(),
                mtime_sec: sec,
                mtime_nsec: nsec,
            },
        );
        self.attr_for_path(&child_rel)
    }

    pub fn readlink(&mut self, ino: u64) -> Result<String, VfsError> {
        let rel = self.path_for_ino(ino)?;
        let attr = self.attr_for_path(&rel)?;
        if attr.kind != VfsItemKind::Symlink {
            return Err(VfsError::InvalidArgument("not a symlink".to_string()));
        }
        if let Some(UpperEntry::Symlink { target, .. }) = self.upper.get(&rel) {
            return Ok(target.clone());
        }
        if let Some(DeltaEntry::Symlink { target }) = self.delta_files.get(&rel) {
            return Ok(target.clone());
        }
        if let Some(git) = &mut self.git {
            return String::from_utf8(git.blob(&rel)?)
                .map_err(|e| VfsError::Io(std::io::Error::other(e)));
        }
        let target = fs::read_link(self.host_path(&rel))?;
        Ok(target.to_string_lossy().to_string())
    }

    fn needs_whiteout(&self, rel: &str) -> bool {
        // A lease can have checkpointed an upper-only file. Its later
        // deletion must remain visible to the next checkpoint.
        if self.git.is_some() {
            return true;
        }
        if self.delta_files.contains_key(rel) || self.delta_dirs.contains(rel) {
            return true;
        }
        if self.delta_deleted.contains(rel) {
            return false;
        }
        fs::symlink_metadata(self.host_path(rel)).is_ok()
    }

    pub fn remove(&mut self, parent_ino: u64, name: &str) -> Result<(), VfsError> {
        Self::validate_child_name(name)?;
        let parent_rel = self.path_for_ino(parent_ino)?;
        let child_rel = Self::join_rel(&parent_rel, name);
        self.check_writable(&child_rel)?;
        let attr = self.attr_for_path(&child_rel)?;
        if attr.kind == VfsItemKind::Directory {
            let children = self.collect_dir_children(&child_rel)?;
            if !children.is_empty() {
                return Err(VfsError::NotEmpty);
            }
        }
        if self.needs_whiteout(&child_rel) {
            self.upper.insert(child_rel, UpperEntry::Whiteout);
        } else {
            self.upper.remove(&child_rel);
        }
        Ok(())
    }

    pub fn rename(
        &mut self,
        old_parent_ino: u64,
        old_name: &str,
        new_parent_ino: u64,
        new_name: &str,
    ) -> Result<(), VfsError> {
        Self::validate_child_name(old_name)?;
        Self::validate_child_name(new_name)?;
        let old_parent = self.path_for_ino(old_parent_ino)?;
        let new_parent = self.path_for_ino(new_parent_ino)?;
        let old_rel = Self::join_rel(&old_parent, old_name);
        let new_rel = Self::join_rel(&new_parent, new_name);
        if old_rel == new_rel {
            return Ok(());
        }
        self.check_writable(&old_rel)?;
        self.check_writable(&new_rel)?;

        let old_attr = self.attr_for_path(&old_rel)?;
        let new_parent_attr = self.attr_for_path(&new_parent)?;
        if new_parent_attr.kind != VfsItemKind::Directory {
            return Err(VfsError::NotADirectory);
        }

        let (sec, nsec) = now_timespec();
        match old_attr.kind {
            VfsItemKind::File => {
                let bytes = self.read(old_attr.ino, 0, old_attr.size as usize)?;
                self.upper.insert(
                    new_rel.clone(),
                    UpperEntry::File {
                        bytes,
                        mode: old_attr.mode,
                        mtime_sec: sec,
                        mtime_nsec: nsec,
                    },
                );
                if self.needs_whiteout(&old_rel) {
                    self.upper.insert(old_rel.clone(), UpperEntry::Whiteout);
                } else {
                    self.upper.remove(&old_rel);
                }
            }
            VfsItemKind::Symlink => {
                let target = self.readlink(old_attr.ino)?;
                self.upper.insert(
                    new_rel.clone(),
                    UpperEntry::Symlink {
                        target,
                        mtime_sec: sec,
                        mtime_nsec: nsec,
                    },
                );
                if self.needs_whiteout(&old_rel) {
                    self.upper.insert(old_rel.clone(), UpperEntry::Whiteout);
                } else {
                    self.upper.remove(&old_rel);
                }
            }
            VfsItemKind::Directory => {
                // Collect subtree recursively, copy to new_rel, whiteout old_rel.
                let mut stack = vec![old_rel.clone()];
                let mut copied: Vec<(String, UpperEntry)> = Vec::new();
                while let Some(dir) = stack.pop() {
                    let suffix = dir.strip_prefix(&old_rel).unwrap_or("");
                    let dst_dir = if suffix.is_empty() {
                        new_rel.clone()
                    } else {
                        format!("{new_rel}{suffix}")
                    };
                    copied.push((
                        dst_dir,
                        UpperEntry::Dir {
                            mode: 0o755,
                            mtime_sec: sec,
                            mtime_nsec: nsec,
                        },
                    ));
                    for (child_name, child_ino, child_kind) in self.collect_dir_children(&dir)? {
                        let child_old = Self::join_rel(&dir, &child_name);
                        let child_suffix = child_old.strip_prefix(&old_rel).unwrap_or("");
                        let child_new = format!("{new_rel}{child_suffix}");
                        match child_kind {
                            VfsItemKind::Directory => stack.push(child_old),
                            VfsItemKind::File => {
                                let a = self.attr_for_path(&child_old)?;
                                let bytes = self.read(child_ino, 0, a.size as usize)?;
                                copied.push((
                                    child_new,
                                    UpperEntry::File {
                                        bytes,
                                        mode: a.mode,
                                        mtime_sec: sec,
                                        mtime_nsec: nsec,
                                    },
                                ));
                            }
                            VfsItemKind::Symlink => {
                                let target = self.readlink(child_ino)?;
                                copied.push((
                                    child_new,
                                    UpperEntry::Symlink {
                                        target,
                                        mtime_sec: sec,
                                        mtime_nsec: nsec,
                                    },
                                ));
                            }
                        }
                    }
                }
                // Remove old upper entries under old_rel
                let prefix = format!("{old_rel}/");
                let old_upper_keys: Vec<String> = self
                    .upper
                    .keys()
                    .filter(|k| *k == &old_rel || k.starts_with(&prefix))
                    .cloned()
                    .collect();
                for k in old_upper_keys {
                    if self.git.is_some() {
                        self.upper.insert(k, UpperEntry::Whiteout);
                    } else {
                        self.upper.remove(&k);
                    }
                }
                // A moved directory deletes each of its old leaves. A
                // directory-only whiteout would miss those at checkpoint.
                if self.git.is_some() {
                    for (dst, entry) in &copied {
                        if !matches!(entry, UpperEntry::Dir { .. }) {
                            let old = format!("{old_rel}{}", &dst[new_rel.len()..]);
                            self.upper.insert(old, UpperEntry::Whiteout);
                        }
                    }
                }
                if self.needs_whiteout(&old_rel) {
                    self.upper.insert(old_rel.clone(), UpperEntry::Whiteout);
                }
                for (k, v) in copied {
                    self.upper.insert(k, v);
                }
            }
        }

        // Keep inode stable across rename for open file handles
        if let Some(ino) = self.path_to_ino.remove(&old_rel) {
            self.path_to_ino.insert(new_rel.clone(), ino);
            self.ino_to_path.insert(ino, new_rel);
        }
        Ok(())
    }

    pub fn setattr(&mut self, ino: u64, req: &SetAttrReq) -> Result<VfsAttr, VfsError> {
        let rel = self.path_for_ino(ino)?;
        self.check_writable(&rel)?;
        let attr = self.attr_for_path(&rel)?;

        match attr.kind {
            VfsItemKind::File => {
                self.ensure_upper_file(&rel)?;
                if let Some(UpperEntry::File {
                    bytes,
                    mode,
                    mtime_sec,
                    mtime_nsec,
                }) = self.upper.get_mut(&rel)
                {
                    if let Some(sz) = req.size {
                        bytes.resize(sz as usize, 0);
                    }
                    if let Some(m) = req.mode {
                        *mode = m & 0o7777;
                    }
                    if let Some(s) = req.mtime_sec {
                        *mtime_sec = s;
                        *mtime_nsec = req.mtime_nsec.unwrap_or(0);
                    }
                }
            }
            VfsItemKind::Directory => {
                let (sec, nsec) = now_timespec();
                let entry = self.upper.entry(rel.clone()).or_insert(UpperEntry::Dir {
                    mode: attr.mode,
                    mtime_sec: sec,
                    mtime_nsec: nsec,
                });
                if let UpperEntry::Dir {
                    mode,
                    mtime_sec,
                    mtime_nsec,
                } = entry
                {
                    if let Some(m) = req.mode {
                        *mode = m & 0o7777;
                    }
                    if let Some(s) = req.mtime_sec {
                        *mtime_sec = s;
                        *mtime_nsec = req.mtime_nsec.unwrap_or(0);
                    }
                }
            }
            VfsItemKind::Symlink => {}
        }

        self.attr_for_path(&rel)
    }

    pub fn statfs(&self) -> VfsStatFs {
        VfsStatFs {
            volume_name: self.volume_name.clone(),
            block_size: 4096,
            total_blocks: 16 * 1024 * 1024, // 64 GiB virtual capacity
            free_blocks: 8 * 1024 * 1024,
            avail_blocks: 8 * 1024 * 1024,
            total_files: 1_000_000,
            free_files: 999_000u64.saturating_sub(self.path_to_ino.len() as u64),
            generation: self.generation,
        }
    }

    /// O(dirty files) write capture — zero full-tree scanning!
    pub(crate) fn changed_paths(&self) -> Vec<String> {
        self.upper
            .keys()
            .filter(|p| !Self::is_macos_volume_metadata(p))
            .cloned()
            .collect()
    }

    pub fn capture_writes(&self) -> RawWriteSet {
        let classifier = SplitPlaneClassifier::for_repo(&self.repo_root);
        let mut writes = Vec::new();
        let mut ignored_artifacts = Vec::new();

        for (rel, entry) in &self.upper {
            if Self::is_hidden_host_name(rel) || rel == ".git" || rel.starts_with(".git/") {
                continue;
            }
            if Self::is_macos_volume_metadata(rel) {
                ignored_artifacts.push(rel.clone());
                continue;
            }
            let is_dir = matches!(entry, UpperEntry::Dir { .. });
            if classifier.is_artifact(rel, is_dir) && !classifier.is_cacheable_build_artifact(rel) {
                ignored_artifacts.push(rel.clone());
                continue;
            }
            match entry {
                UpperEntry::File { bytes, mode, .. } => {
                    writes.push(RawWrite {
                        path: rel.clone(),
                        content: Some(bytes.clone()),
                        executable: (mode & 0o111) != 0,
                        symlink_target: None,
                    });
                }
                UpperEntry::Symlink { target, .. } => {
                    writes.push(RawWrite {
                        path: rel.clone(),
                        content: Some(Vec::new()),
                        executable: false,
                        symlink_target: Some(target.clone()),
                    });
                }
                UpperEntry::Whiteout => {
                    writes.push(RawWrite {
                        path: rel.clone(),
                        content: None,
                        executable: false,
                        symlink_target: None,
                    });
                }
                UpperEntry::Dir { .. } => {}
            }
        }

        RawWriteSet {
            writes,
            ignored_artifacts,
        }
    }
}

fn slice_bytes(bytes: &[u8], offset: u64, len: usize) -> Vec<u8> {
    let start = offset as usize;
    if start >= bytes.len() {
        return Vec::new();
    }
    let end = start.saturating_add(len).min(bytes.len());
    bytes[start..end].to_vec()
}

#[cfg(test)]
mod tests {
    use super::*;
    use vepo_core::CasStore;
    use vepo_lift::lift_file;

    fn setup_repo() -> (tempfile::TempDir, CasStore) {
        let dir = tempfile::tempdir().unwrap();
        fs::create_dir_all(dir.path().join("src")).unwrap();
        fs::write(dir.path().join("src/main.rs"), "fn main() {}\n").unwrap();
        fs::create_dir_all(dir.path().join("node_modules/pkg")).unwrap();
        fs::write(
            dir.path().join("node_modules/pkg/index.js"),
            "module.exports = 42;\n",
        )
        .unwrap();
        let cas = CasStore::open(dir.path().join(".vepo/objects")).unwrap();
        (dir, cas)
    }

    #[test]
    fn lookup_readdir_read_and_cow_write_isolation() {
        let (dir, cas) = setup_repo();
        let ops = lift_file(
            "src/delta_only.rs",
            None,
            Some(b"pub fn hello() -> i32 { 7 }\n"),
            false,
            &cas,
        )
        .unwrap();
        let view = VirtualView::new(dir.path(), &ops, &cas);
        let mut engine = VfsEngine::new(
            dir.path(),
            "vepo-test",
            "delta-1",
            &view,
            None,
            false,
            vec!["tests".to_string()],
        )
        .unwrap();

        // Root readdir hides `.vepo` and exposes `src` and `node_modules`
        let (root_entries, eof) = engine.readdir(ROOT_INO, 0, 100).unwrap();
        assert!(eof);
        let root_names: Vec<&str> = root_entries.iter().map(|e| e.name.as_str()).collect();
        assert!(root_names.contains(&"src"));
        assert!(root_names.contains(&"node_modules"));
        assert!(!root_names.contains(&".vepo"));

        // Lookup delta-only file & read it
        let src_attr = engine.lookup(ROOT_INO, "src").unwrap();
        let delta_attr = engine.lookup(src_attr.ino, "delta_only.rs").unwrap();
        let content = engine.read(delta_attr.ino, 0, 1024).unwrap();
        assert_eq!(content, b"pub fn hello() -> i32 { 7 }\n");

        // CoW write to host file does NOT mutate host repo
        let main_attr = engine.lookup(src_attr.ino, "main.rs").unwrap();
        engine
            .write(main_attr.ino, 0, b"fn main() { 1 }\n")
            .unwrap();
        assert_eq!(
            fs::read_to_string(dir.path().join("src/main.rs")).unwrap(),
            "fn main() {}\n"
        );
        let updated = engine.read(main_attr.ino, 0, 1024).unwrap();
        assert_eq!(updated, b"fn main() { 1 }\n");

        // Create, rename, and delete
        let created = engine.create_file(src_attr.ino, "tmp.rs", 0o644).unwrap();
        engine.write(created.ino, 0, b"// hi\n").unwrap();
        engine
            .rename(src_attr.ino, "tmp.rs", src_attr.ino, "renamed.rs")
            .unwrap();
        assert!(engine.lookup(src_attr.ino, "tmp.rs").is_err());
        let ren = engine.lookup(src_attr.ino, "renamed.rs").unwrap();
        assert_eq!(engine.read(ren.ino, 0, 64).unwrap(), b"// hi\n");

        // Delete host file -> whiteout
        engine.remove(src_attr.ino, "main.rs").unwrap();
        assert!(matches!(
            engine.lookup(src_attr.ino, "main.rs"),
            Err(VfsError::NotFound)
        ));
        assert!(dir.path().join("src/main.rs").exists());

        // Capture writes returns renamed.rs and whiteout for main.rs
        let captured = engine.capture_writes();
        assert!(captured
            .writes
            .iter()
            .any(|w| w.path == "src/renamed.rs" && w.content.as_deref() == Some(b"// hi\n")));
        assert!(captured
            .writes
            .iter()
            .any(|w| w.path == "src/main.rs" && w.content.is_none()));
    }

    #[test]
    fn instant_in_place_delta_switch() {
        let (dir, cas) = setup_repo();
        let ops1 = lift_file("src/version.txt", None, Some(b"v1\n"), false, &cas).unwrap();
        let ops2 = lift_file("src/version.txt", None, Some(b"v2-longer\n"), false, &cas).unwrap();
        let view1 = VirtualView::new(dir.path(), &ops1, &cas);
        let mut engine =
            VfsEngine::new(dir.path(), "vepo-test", "d1", &view1, None, false, vec![]).unwrap();

        let src = engine.lookup(ROOT_INO, "src").unwrap();
        let f = engine.lookup(src.ino, "version.txt").unwrap();
        assert_eq!(engine.read(f.ino, 0, 64).unwrap(), b"v1\n");

        let view2 = VirtualView::new(dir.path(), &ops2, &cas);
        let report = engine.switch_delta("d2", &view2, None, true).unwrap();
        assert_eq!(report.generation, 2);
        assert_eq!(report.delta_id, "d2");
        let f2 = engine.lookup(src.ino, "version.txt").unwrap();
        assert_ne!(f2.ino, f.ino);
        assert_eq!(engine.read(f2.ino, 0, 64).unwrap(), b"v2-longer\n");
    }

    #[test]
    fn capture_writes_ignores_macos_volume_metadata() {
        let (dir, cas) = setup_repo();
        let view = VirtualView::new(dir.path(), &[], &cas);
        let mut engine =
            VfsEngine::new(dir.path(), "vepo-test", "d1", &view, None, false, vec![]).unwrap();

        // Real user file
        let real = engine.create_file(ROOT_INO, "keep.txt", 0o644).unwrap();
        engine.write(real.ino, 0, b"user data\n").unwrap();

        // macOS volume metadata & AppleDouble files that FSKit mounts receive from Finder/fseventsd
        for name in [".DS_Store", "._keep.txt"] {
            let meta = engine.create_file(ROOT_INO, name, 0o644).unwrap();
            engine.write(meta.ino, 0, b"apple metadata").unwrap();
        }
        for dname in [
            ".fseventsd",
            ".Spotlight-V100",
            ".Trashes",
            ".TemporaryItems",
        ] {
            let d = engine.mkdir(ROOT_INO, dname, 0o755).unwrap();
            let f = engine.create_file(d.ino, "meta.dat", 0o644).unwrap();
            engine.write(f.ino, 0, b"system noise").unwrap();
        }

        let writes = engine.capture_writes();
        let paths: Vec<&str> = writes.writes.iter().map(|w| w.path.as_str()).collect();
        assert_eq!(
            paths,
            vec!["keep.txt"],
            "macOS volume metadata must never leak into captured writes: {paths:?}"
        );
    }
}

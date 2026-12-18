mod artifact;
pub(crate) mod image;
use crate::{MountOpts, ProjectError, RawWrite, RawWriteSet};
pub(crate) use artifact::Artifact;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs;
use std::io::{Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::sync::Arc;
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

/// The installation already validated its namespace. Move these indexes into
/// the private attempt instead of rebuilding both from every package path.
#[derive(Default)]
pub(crate) struct PackageLayer {
    pub files: BTreeMap<String, DeltaEntry>,
    pub dirs: BTreeSet<String>,
}

#[derive(Debug, Clone)]
pub(crate) enum DeltaEntry {
    Packed {
        file: Arc<image::ImageFile>,
        executable: bool,
    },
    File {
        bytes: Arc<Vec<u8>>,
        executable: bool,
    },
    Symlink {
        target: String,
    },
}

#[derive(Debug, Clone)]
enum UpperEntry {
    File {
        bytes: Arc<Vec<u8>>,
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
/// 3. A pinned Git tree for every execution. Only standalone, unpinned
///    engines created with `new` read files from the host.
pub struct VfsEngine {
    git: Option<crate::git_lower::GitLower>,
    repo_root: PathBuf,
    volume_name: String,
    delta_id: String,
    generation: u64,
    readonly: bool,
    readonly_paths: Vec<String>,
    artifact: artifact::Role,
    uid: u32,
    gid: u32,
    mount_time: (i64, u32),
    input_times: BTreeMap<String, std::time::Duration>,
    next_ino: u64,
    path_to_ino: HashMap<String, u64>,
    ino_to_path: HashMap<u64, String>,
    delta_files: BTreeMap<String, DeltaEntry>,
    delta_dirs: BTreeSet<String>,
    delta_deleted: BTreeSet<String>,
    upper: BTreeMap<String, UpperEntry>,
    // No open/close counts in the FSKit protocol. Keep displaced objects alive
    // for this mount, outside the visible namespace and the capture set.
    detached: HashMap<u64, (VfsAttr, Arc<Vec<u8>>)>,
    // Git leaves verified during lookup, before a mutation can mask them.
    git_leaves: BTreeSet<String>,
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
            artifact: artifact::Role::None,
            readonly_paths: readonly_paths
                .into_iter()
                .map(|p| p.trim_matches('/').to_string())
                .filter(|p| !p.is_empty())
                .collect(),
            uid,
            gid,
            mount_time,
            input_times: BTreeMap::new(),
            next_ino: ROOT_INO + 1,
            path_to_ino,
            ino_to_path,
            delta_files: BTreeMap::new(),
            delta_dirs: BTreeSet::new(),
            delta_deleted: BTreeSet::new(),
            upper: BTreeMap::new(),
            detached: HashMap::new(),
            git_leaves: BTreeSet::new(),
        };
        engine.load_delta_layer(view, virtual_env_file)?;
        Ok(engine)
    }

    /// Single entry point for execution adapters. Source identity and access
    /// policy are fixed before either kernel can issue its first lookup.
    pub(crate) fn for_execution(
        root: &Path,
        volume: &str,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<Self, VfsError> {
        let (mut engine, mut git, base) = Self::from_revision(root, volume, view, opts)?;
        let gitfile = git.attach_gitfile(root, base)?;
        engine.delta_files.insert(
            ".git".into(),
            DeltaEntry::File {
                bytes: Arc::new(gitfile),
                executable: false,
            },
        );
        engine.git = Some(git);
        Ok(engine)
    }

    fn from_revision<'a>(
        root: &Path,
        volume: &str,
        view: &'a VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<(Self, crate::git_lower::GitLower, &'a str), VfsError> {
        if root != view.repo_root()
            && fs::canonicalize(root)? != fs::canonicalize(view.repo_root())?
        {
            return Err(VfsError::InvalidArgument(
                "virtual source belongs to a different repository".into(),
            ));
        }
        let base = view
            .base_oid()
            .filter(|s| crate::mac_skeleton::is_full_git_oid(s))
            .ok_or_else(|| {
                VfsError::InvalidArgument("virtual execution requires a saved Git commit".into())
            })?;
        let identity = match view.delta_id() {
            Some(id) => id.as_str().to_owned(),
            None if view.touched_paths().is_empty() => format!("git:{base}"),
            None => {
                return Err(VfsError::InvalidArgument(
                    "virtual execution requires an identified Delta for edited source".into(),
                ))
            }
        };
        let mut engine = Self::new(
            root,
            volume,
            identity,
            view,
            opts.virtual_env_file.as_deref(),
            opts.readonly_slot || !opts.capture_writes,
            opts.readonly_paths.clone(),
        )?;
        let git = crate::git_lower::GitLower::open(&engine.repo_root, base)?;
        engine.readonly_paths.push(".git".into());
        Ok((engine, git, base))
    }

    /// A diagnostic owns a fresh disposable upper layer. Only this engine
    /// receives the frozen files. No capture or ownership transfer follows.
    pub(crate) fn for_attempt(
        view: &VirtualView<'_>,
        opts: &MountOpts,
        draft: vepo_core::store::drafts::Buffers,
        packages: PackageLayer,
        input_times: BTreeMap<String, std::time::Duration>,
    ) -> Result<Self, VfsError> {
        let (mut engine, git, _) = Self::from_revision(view.repo_root(), "vepo", view, opts)?;
        engine.git = Some(git);
        engine.readonly = false;
        engine.input_times = input_times;
        for (path, buf) in draft {
            if validate_rel_path(&path).map_err(|_| VfsError::PermissionDenied)? != path {
                return Err(VfsError::PermissionDenied);
            }
            Self::record_delta_ancestors(&mut engine.delta_dirs, &path);
            engine.delta_deleted.remove(&path);
            engine.delta_files.insert(
                path,
                DeltaEntry::File {
                    bytes: Arc::new(buf.data),
                    executable: buf.executable,
                },
            );
        }
        engine.install_packages(packages)?;
        Ok(engine)
    }

    fn install_packages(&mut self, mut packages: PackageLayer) -> Result<(), VfsError> {
        if packages.files.is_empty() {
            return Ok(());
        }
        // Reject conflicting leaves and tombstones before merging. A deleted
        // source leaf would otherwise mask a package directory during lookup.
        if self
            .delta_files
            .keys()
            .chain(&self.delta_deleted)
            .any(|p| packages.files.contains_key(p) || packages.dirs.contains(p))
            || self
                .delta_dirs
                .iter()
                .any(|p| packages.files.contains_key(p))
        {
            return Err(VfsError::AlreadyExists);
        }
        // Insert only the smaller overlay.
        if packages.files.len() > self.delta_files.len() {
            std::mem::swap(&mut self.delta_files, &mut packages.files);
            std::mem::swap(&mut self.delta_dirs, &mut packages.dirs);
        }
        self.delta_dirs.extend(packages.dirs);
        self.delta_files.extend(packages.files);
        Ok(())
    }

    pub(crate) fn readonly(&self) -> bool {
        self.readonly
    }

    pub(crate) fn pinned(&self) -> bool {
        self.git.is_some()
    }

    /// Copy the observation under the engine lock. Any later Git query may
    /// read .gitignore through this same mount and must run outside the lock.
    pub(crate) fn observe<T>(
        engine: &std::sync::Mutex<Self>,
        read: impl FnOnce(&Self) -> T,
    ) -> Result<T, ProjectError> {
        let guard = engine
            .lock()
            .map_err(|_| ProjectError::Backend("virtual filesystem state unavailable".into()))?;
        Ok(read(&guard))
    }

    fn load_delta_layer(
        &mut self,
        view: &VirtualView<'_>,
        virtual_env_file: Option<&str>,
    ) -> Result<(), VfsError> {
        // Build off to the side. A failed leaf must leave the old generation intact.
        let mut files = BTreeMap::new();
        let mut dirs = BTreeSet::new();
        let mut deleted = BTreeSet::new();

        for raw_rel in view.touched_paths() {
            let rel = validate_rel_path(&raw_rel)
                .map_err(|e| VfsError::InvalidArgument(e.to_string()))?;
            use vepo_direct::source::Leaf;
            let entry = match view.leaf(&rel).map_err(|e| {
                VfsError::InvalidArgument(format!("failed to project delta path `{rel}`: {e}"))
            })? {
                Leaf::Link(raw) => DeltaEntry::Symlink {
                    target: String::from_utf8(raw).map_err(|_| {
                        VfsError::InvalidArgument(format!("non-UTF-8 link at {rel}"))
                    })?,
                },
                Leaf::File(bytes, executable) => DeltaEntry::File {
                    bytes: Arc::new(bytes),
                    executable,
                },
                Leaf::Absent => {
                    deleted.insert(rel);
                    continue;
                }
            };
            Self::record_delta_ancestors(&mut dirs, &rel);
            files.insert(rel, entry);
        }

        if let Some(env_content) = virtual_env_file {
            deleted.remove(".env");
            files.insert(
                ".env".to_string(),
                DeltaEntry::File {
                    bytes: Arc::new(env_content.as_bytes().to_vec()),
                    executable: false,
                },
            );
        }

        self.delta_files = files;
        self.delta_dirs = dirs;
        self.delta_deleted = deleted;
        Ok(())
    }

    fn record_delta_ancestors(dirs: &mut BTreeSet<String>, rel: &str) {
        let mut cur = rel;
        while let Some((parent, _)) = cur.rsplit_once('/') {
            if parent.is_empty() {
                break;
            }
            if !dirs.insert(parent.to_string()) {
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
        if self.pinned() {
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
            self.detached.clear();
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
        if self.readonly || self.artifact.protects(rel) {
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

    fn existing(&mut self, path: &str) -> Result<Option<VfsAttr>, VfsError> {
        match self.attr_for_path(path) {
            Ok(a) => Ok(Some(a)),
            Err(VfsError::NotFound) => Ok(None),
            Err(e) => Err(e),
        }
    }

    fn attr_for_path(&mut self, rel: &str) -> Result<VfsAttr, VfsError> {
        // Record failed lookups too. Directory enumeration visits each
        // existing child here. The SDK and installed packages are always
        // keyed in full, so avoid retaining their many individual paths.
        if let artifact::Role::Producer(_, observed) = &mut self.artifact {
            if !rel.is_empty() && !rel.starts_with("sdk/") && !rel.starts_with("node_modules/") {
                observed.insert(rel.to_owned());
            }
        }
        let mut attr = self.layer_attr(rel)?;
        // Deny writable opens (including shared mmap) at the kernel boundary.
        // Ancestors must stay writable so consumers can create sibling outputs.
        if matches!(&self.artifact, artifact::Role::Consumer(root) if Path::new(rel).starts_with(root))
        {
            attr.mode &= !0o222;
        }
        // pnpm revalidates linked packages newer than the install. A new
        // mount does not change a verified input. Upper writes own their time.
        if !self.upper.contains_key(rel) {
            if let Some(t) = self.input_times.get(rel) {
                attr.mtime_sec = t.as_secs() as i64;
                attr.mtime_nsec = t.subsec_nanos();
            }
        }
        Ok(attr)
    }

    fn layer_attr(&mut self, rel: &str) -> Result<VfsAttr, VfsError> {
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
            let (kind, size, mode) = match entry {
                DeltaEntry::File { bytes, executable } => (
                    VfsItemKind::File,
                    bytes.len(),
                    if *executable { 0o755 } else { 0o644 },
                ),
                DeltaEntry::Packed { file, executable } => (
                    VfsItemKind::File,
                    file.len,
                    if *executable { 0o755 } else { 0o644 },
                ),
                DeltaEntry::Symlink { target } => (VfsItemKind::Symlink, target.len(), 0o777),
            };
            return Ok(VfsAttr {
                ino,
                parent_ino,
                kind,
                size: size as u64,
                mode,
                nlink: 1,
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
            if kind != VfsItemKind::Directory {
                self.git_leaves.insert(rel.to_owned());
            }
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
        if let Some((attr, _)) = self.detached.get(&ino) {
            return Ok(attr.clone());
        }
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
        if let artifact::Role::Producer(_, roots) = &mut self.artifact {
            if dir_rel.is_empty() {
                roots.insert(String::new());
            }
        }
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
        for (k, _) in self
            .delta_files
            .range(prefix.clone()..)
            .take_while(|(key, _)| key.starts_with(&prefix))
        {
            if let Some(rest) = k.strip_prefix(&prefix) {
                if let Some(first) = rest.split('/').next() {
                    if !first.is_empty() {
                        names.insert(first.to_string());
                    }
                }
            }
        }
        for k in self
            .delta_dirs
            .range(prefix.clone()..)
            .take_while(|key| key.starts_with(&prefix))
        {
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
        if let Some((attr, bytes)) = self.detached.get(&ino) {
            if attr.kind != VfsItemKind::File {
                return Err(VfsError::IsADirectory);
            }
            return Ok(slice_bytes(bytes, offset, len));
        }
        let rel = self.path_for_ino(ino)?;
        let attr = self.attr_for_path(&rel)?;
        if attr.kind != VfsItemKind::File {
            return Err(VfsError::IsADirectory);
        }

        if self.git.is_some()
            || self.upper.contains_key(&rel)
            || self.delta_files.contains_key(&rel)
        {
            return Ok(slice_bytes(&self.file_body(&rel)?, offset, len));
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

    // Rebinding a name, detaching an inode, and changing metadata all
    // preserve the same contents. Only a byte mutation needs a private copy.
    fn file_body(&mut self, rel: &str) -> Result<Arc<Vec<u8>>, VfsError> {
        if let Some(UpperEntry::File { bytes, .. }) = self.upper.get(rel) {
            return Ok(Arc::clone(bytes));
        }
        if rel == ".git" {
            if let Some(git) = &mut self.git {
                git.ensure_index()?;
            }
        }
        match self.delta_files.get(rel) {
            Some(DeltaEntry::File { bytes, .. }) => return Ok(Arc::clone(bytes)),
            Some(DeltaEntry::Packed { file, .. }) => return Ok(file.bytes()?),
            _ => {}
        }
        if let Some(git) = &mut self.git {
            return git.blob(rel).map(Arc::new);
        }
        Ok(Arc::new(fs::read(self.host_path(rel))?))
    }

    fn ensure_upper_file(&mut self, rel: &str) -> Result<(), VfsError> {
        if matches!(self.upper.get(rel), Some(UpperEntry::File { .. })) {
            return Ok(());
        }
        let attr = self.attr_for_path(rel)?;
        if attr.kind != VfsItemKind::File {
            return Err(VfsError::IsADirectory);
        }
        let bytes = self.file_body(rel)?;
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
        if let Some((attr, bytes)) = self.detached.get_mut(&ino) {
            if attr.kind != VfsItemKind::File {
                return Err(VfsError::IsADirectory);
            }
            write_range(Arc::make_mut(bytes), offset, data)?;
            attr.size = bytes.len() as u64;
            (attr.mtime_sec, attr.mtime_nsec) = now_timespec();
            return Ok(data.len() as u64);
        }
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
            write_range(Arc::make_mut(bytes), offset, data)?;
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
        if self.existing(&child_rel)?.is_some() {
            return Err(VfsError::AlreadyExists);
        }
        let (sec, nsec) = now_timespec();
        self.upper.insert(
            child_rel.clone(),
            UpperEntry::File {
                bytes: Arc::default(),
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
        if self.existing(&child_rel)?.is_some() {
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
        if self.existing(&child_rel)?.is_some() {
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
        if let Some((attr, bytes)) = self.detached.get(&ino) {
            if attr.kind != VfsItemKind::Symlink {
                return Err(VfsError::InvalidArgument("not a symlink".into()));
            }
            return String::from_utf8(bytes.to_vec())
                .map_err(|e| VfsError::Io(std::io::Error::other(e)));
        }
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

    fn unbind(&mut self, path: &str) {
        if let Some(ino) = self.path_to_ino.remove(path) {
            self.ino_to_path.remove(&ino);
        }
    }

    // A descriptor for a replaced name still addresses the displaced inode.
    // Complete every fallible read before changing the namespace.
    fn detach(&mut self, path: &str, mut attr: VfsAttr) -> Result<(), VfsError> {
        let data = match attr.kind {
            VfsItemKind::File => self.file_body(path)?,
            VfsItemKind::Symlink => Arc::new(self.readlink(attr.ino)?.into_bytes()),
            VfsItemKind::Directory => Arc::default(),
        };
        attr.nlink = 0;
        self.unbind(path);
        self.detached.insert(attr.ino, (attr, data));
        Ok(())
    }

    fn hide(&mut self, path: String) {
        if self.needs_whiteout(&path) {
            self.upper.insert(path, UpperEntry::Whiteout);
        } else {
            self.upper.remove(&path);
        }
    }

    fn require_empty(&mut self, path: &str, attr: &VfsAttr) -> Result<(), VfsError> {
        if attr.kind == VfsItemKind::Directory && !self.collect_dir_children(path)?.is_empty() {
            return Err(VfsError::NotEmpty);
        }
        Ok(())
    }

    pub fn remove(&mut self, parent_ino: u64, name: &str) -> Result<(), VfsError> {
        Self::validate_child_name(name)?;
        let attr = self.lookup(parent_ino, name)?;
        let path = self.path_for_ino(attr.ino)?;
        self.check_writable(&path)?;
        self.require_empty(&path, &attr)?;
        self.detach(&path, attr)?;
        self.hide(path);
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
        let source = self.lookup(old_parent_ino, old_name)?;
        let old = self.path_for_ino(source.ino)?;
        let parent = self.path_for_ino(new_parent_ino)?;
        if self.attr_for_path(&parent)?.kind != VfsItemKind::Directory {
            return Err(VfsError::NotADirectory);
        }
        let new = Self::join_rel(&parent, new_name);
        if old == new {
            return Ok(());
        }
        if parent == old || parent.starts_with(&format!("{old}/")) {
            return Err(VfsError::InvalidArgument(
                "moving directory inside itself".into(),
            ));
        }
        let replaced = self.existing(&new)?;
        if let Some(ref target) = replaced {
            match (source.kind, target.kind) {
                (VfsItemKind::Directory, VfsItemKind::Directory) => {
                    self.require_empty(&new, target)?
                }
                (VfsItemKind::Directory, _) => return Err(VfsError::NotADirectory),
                (_, VfsItemKind::Directory) => return Err(VfsError::IsADirectory),
                _ => {}
            }
        }

        // Prepare the entire move first. Resolve both the old and new
        // protections for every child, including already-open descendants.
        let mut pending = vec![(old.clone(), source)];
        let mut moved = Vec::new();
        while let Some((from, a)) = pending.pop() {
            let to = format!("{new}{}", &from[old.len()..]);
            self.check_writable(&from)?;
            self.check_writable(&to)?;
            let (mtime_sec, mtime_nsec) = (a.mtime_sec, a.mtime_nsec);
            let entry = match a.kind {
                VfsItemKind::Directory => {
                    for (name, id, _) in self.collect_dir_children(&from)? {
                        pending.push((Self::join_rel(&from, &name), self.getattr(id)?));
                    }
                    UpperEntry::Dir {
                        mode: a.mode,
                        mtime_sec,
                        mtime_nsec,
                    }
                }
                VfsItemKind::File => UpperEntry::File {
                    bytes: self.file_body(&from)?,
                    mode: a.mode,
                    mtime_sec,
                    mtime_nsec,
                },
                VfsItemKind::Symlink => UpperEntry::Symlink {
                    target: self.readlink(a.ino)?,
                    mtime_sec,
                    mtime_nsec,
                },
            };
            moved.push((from, to, a.ino, entry));
        }
        if let Some(target) = replaced {
            self.detach(&new, target)?;
        }
        for (from, to, ino, entry) in moved {
            self.unbind(&to);
            self.path_to_ino.remove(&from);
            self.hide(from);
            self.path_to_ino.insert(to.clone(), ino);
            self.ino_to_path.insert(ino, to.clone());
            self.upper.insert(to, entry);
        }
        Ok(())
    }

    pub fn setattr(&mut self, ino: u64, req: &SetAttrReq) -> Result<VfsAttr, VfsError> {
        if let Some((attr, bytes)) = self.detached.get_mut(&ino) {
            if attr.kind == VfsItemKind::File {
                if let Some(sz) = req.size {
                    resize_file(Arc::make_mut(bytes), sz)?;
                    attr.size = sz;
                }
                if let Some(mode) = req.mode {
                    attr.mode = mode & 0o7777;
                }
                if let Some(sec) = req.mtime_sec {
                    attr.mtime_sec = sec;
                    attr.mtime_nsec = req.mtime_nsec.unwrap_or(0);
                }
            }
            return Ok(attr.clone());
        }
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
                        resize_file(Arc::make_mut(bytes), sz)?;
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

    fn tracked(&self, path: &str) -> bool {
        self.delta_files.contains_key(path) || self.git_leaves.contains(path)
    }

    fn internal(path: &str) -> bool {
        Self::is_hidden_host_name(path)
            || path == ".git"
            || path.starts_with(".git/")
            || vepo_core::is_slot_marker_path(path)
    }

    fn visible_change(&self, path: &str) -> bool {
        !Self::internal(path) && (self.tracked(path) || !Self::is_macos_volume_metadata(path))
    }

    /// Only metadata is excluded here. The lease classifies source and
    /// artifacts against its current saved revision at each checkpoint.
    pub(crate) fn changed_paths(&self) -> Vec<String> {
        self.upper
            .keys()
            .filter(|p| self.visible_change(p))
            .cloned()
            .collect()
    }

    pub fn capture_writes(&self) -> RawWriteSet {
        let mut writes = Vec::new();
        let mut ignored_artifacts = Vec::new();

        for (rel, entry) in &self.upper {
            if !self.visible_change(rel) {
                if !Self::internal(rel) {
                    ignored_artifacts.push(rel.clone());
                }
                continue;
            }
            match entry {
                UpperEntry::File { bytes, mode, .. } => {
                    writes.push(RawWrite {
                        path: rel.clone(),
                        content: Some(bytes.to_vec()),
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

    /// Snapshot both bytes and source ownership in one critical section.
    pub(crate) fn snapshot(&self) -> (RawWriteSet, BTreeSet<String>) {
        let raw = self.capture_writes();
        let untracked = raw
            .writes
            .iter()
            .filter(|w| !self.tracked(&w.path) && !self.delta_deleted.contains(&w.path))
            .map(|w| w.path.clone())
            .collect();
        (raw, untracked)
    }
}

/// Current in-mount rules apply to new files only. Host safety and artifact
/// policy are applied once, during publication, along with other projectors.
#[cfg(unix)]
pub(crate) fn filter_ignored(
    mount: &Path,
    (mut raw, untracked): (RawWriteSet, BTreeSet<String>),
) -> Result<RawWriteSet, ProjectError> {
    let ignored = crate::local_files::slot_ignored_paths(mount, &untracked)?;
    raw.writes.retain(|w| !ignored.contains(&w.path));
    raw.ignored_artifacts.extend(ignored);
    Ok(raw)
}

fn resize_file(bytes: &mut Vec<u8>, size: u64) -> Result<(), VfsError> {
    let too_large = || VfsError::Io(std::io::Error::from_raw_os_error(libc::EFBIG));
    let size = usize::try_from(size).map_err(|_| too_large())?;
    bytes
        .try_reserve(size.saturating_sub(bytes.len()))
        .map_err(|_| too_large())?;
    bytes.resize(size, 0);
    Ok(())
}

fn write_range(bytes: &mut Vec<u8>, offset: u64, data: &[u8]) -> Result<(), VfsError> {
    if data.is_empty() {
        return Ok(());
    }
    let end = offset
        .checked_add(data.len() as u64)
        .ok_or_else(|| VfsError::Io(std::io::Error::from_raw_os_error(libc::EFBIG)))?;
    if end > bytes.len() as u64 {
        resize_file(bytes, end)?;
    }
    bytes[offset as usize..end as usize].copy_from_slice(data);
    Ok(())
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
    fn package_indexes_preserve_source_and_refuse_collisions_in_either_order() {
        let (dir, cas) = setup_repo();
        let ops = lift_file("app/main", None, Some(b"source"), false, &cas).unwrap();
        let view = VirtualView::new(dir.path(), &ops, &cas);
        let engine =
            || VfsEngine::new(dir.path(), "test", "d", &view, None, false, vec![]).unwrap();
        let file = || DeltaEntry::File {
            bytes: Arc::new(b"package".to_vec()),
            executable: false,
        };
        for extra in [false, true] {
            let mut packages = PackageLayer::default();
            packages.dirs.insert("deps".into());
            if extra {
                packages.files.insert("deps/b".into(), file());
            }
            let mut valid = engine();
            packages.files.insert("deps/a".into(), file());
            valid.install_packages(packages).unwrap();
            for (parent, leaf, expected) in [("app", "main", "source"), ("deps", "a", "package")] {
                let dir = valid.lookup(ROOT_INO, parent).unwrap();
                let child = valid.lookup(dir.ino, leaf).unwrap();
                assert_eq!(valid.read(child.ino, 0, 20).unwrap(), expected.as_bytes());
            }

            let deps = valid.lookup(ROOT_INO, "deps").unwrap();
            valid.remove(deps.ino, "a").unwrap();
            assert!(matches!(
                valid.lookup(deps.ino, "a"),
                Err(VfsError::NotFound)
            ));

            let mut collision = PackageLayer::default();
            collision.files.insert("app/main".into(), file());
            if extra {
                collision.files.insert("b".into(), file());
            }
            assert!(matches!(
                engine().install_packages(collision),
                Err(VfsError::AlreadyExists)
            ));
        }
        for path in ["deps", "deps/a"] {
            let mut deleted = engine();
            deleted.delta_deleted.insert(path.into());
            let mut packages = PackageLayer::default();
            packages.dirs.insert("deps".into());
            packages.files.insert("deps/a".into(), file());
            assert!(matches!(
                deleted.install_packages(packages),
                Err(VfsError::AlreadyExists)
            ));
        }
        for path in ["app", "app/main/child"] {
            let mut collision = PackageLayer::default();
            collision.files.insert(path.into(), file());
            VfsEngine::record_delta_ancestors(&mut collision.dirs, path);
            assert!(matches!(
                engine().install_packages(collision),
                Err(VfsError::AlreadyExists)
            ));
        }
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

#[cfg(test)]
mod identity;

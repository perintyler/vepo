mod artifact;
pub(crate) mod image;
use crate::{MountOpts, ProjectError, RawWrite, RawWriteSet};
pub(crate) use artifact::{
    validate_compute_artifact, Artifact, MAX_ENTRIES as MAX_ARTIFACT_ENTRIES,
    MAX_PAYLOAD as MAX_ARTIFACT_BYTES,
};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs;
use std::io::{Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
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

// A tool volume has no lower filesystem. In particular, failed lookups
// must not pass through to the server's current directory.
enum Lower {
    Empty,
    Host,
    Git(Box<crate::git_lower::GitLower>),
}

/// One immutable directory index per authenticated installation. No inode
/// numbers, writable data or artifact overlays cross action boundaries.
#[derive(Default)]
pub(crate) struct PackageLayer {
    files: BTreeMap<String, DeltaEntry>,
    children: std::sync::OnceLock<BTreeMap<String, Vec<String>>>,
    input_times: BTreeMap<String, std::time::Duration>,
}

impl PackageLayer {
    pub(crate) fn new(
        files: BTreeMap<String, DeltaEntry>,
        input_times: BTreeMap<String, std::time::Duration>,
    ) -> Self {
        Self {
            files,
            children: Default::default(),
            input_times,
        }
    }

    // Authentication precedes action lookup. Batches made entirely of
    // cache hits never mount a workspace or need a directory index.
    fn children(&self) -> &BTreeMap<String, Vec<String>> {
        self.children.get_or_init(|| {
            let mut children = BTreeMap::<String, Vec<String>>::new();
            for path in self.files.keys() {
                let mut rel = path.as_str();
                loop {
                    let (parent, name) = rel.rsplit_once('/').unwrap_or(("", rel));
                    let siblings = children.entry(parent.to_owned()).or_default();
                    siblings.push(name.to_owned());
                    // Only the first child needs to link this directory to its parent.
                    if parent.is_empty() || siblings.len() != 1 {
                        break;
                    }
                    rel = parent;
                }
            }
            children
        })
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
    lower: Lower,
    // For compute actions this is the exact tree hashed by the scheduler.
    source: Option<Arc<crate::compute::MerkleNode>>,
    source_failed: Arc<AtomicBool>,
    packages: Arc<PackageLayer>,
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
        let mut engine = Self::empty(repo_root, volume_name, delta_id, readonly, readonly_paths);
        engine.lower = Lower::Host;
        engine.load_delta_layer(view, virtual_env_file)?;
        Ok(engine)
    }

    fn empty(
        repo_root: PathBuf,
        volume_name: impl Into<String>,
        delta_id: impl Into<String>,
        readonly: bool,
        readonly_paths: Vec<String>,
    ) -> Self {
        let (uid, gid) = current_uid_gid();
        let mount_time = now_timespec();

        let mut path_to_ino = HashMap::new();
        let mut ino_to_path = HashMap::new();
        path_to_ino.insert(String::new(), ROOT_INO);
        ino_to_path.insert(ROOT_INO, String::new());

        Self {
            lower: Lower::Empty,
            source: None,
            source_failed: Arc::default(),
            packages: Arc::default(),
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
            next_ino: ROOT_INO + 1,
            path_to_ino,
            ino_to_path,
            delta_files: BTreeMap::new(),
            delta_dirs: BTreeSet::new(),
            delta_deleted: BTreeSet::new(),
            upper: BTreeMap::new(),
            detached: HashMap::new(),
            git_leaves: BTreeSet::new(),
        }
    }

    /// Share the authenticated executable bytes without a source checkout.
    #[cfg(any(target_os = "linux", test))]
    pub(crate) fn for_tools(node: Arc<Vec<u8>>, pnpm: Arc<Vec<u8>>) -> Self {
        let mut engine = Self::empty(PathBuf::new(), "vepo-tools", "", true, Vec::new());
        for (name, bytes) in [("node", node), ("pnpm", pnpm)] {
            engine.delta_files.insert(
                name.into(),
                DeltaEntry::File {
                    bytes,
                    executable: true,
                },
            );
        }
        engine
    }

    /// Single entry point for execution adapters. Source identity and access
    /// policy are fixed before either kernel can issue its first lookup.
    pub(crate) fn for_execution(
        root: &Path,
        volume: &str,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<Self, VfsError> {
        let (mut engine, mut git, base) = Self::from_revision(root, volume, view, opts, None)?;
        let gitfile = git.attach_gitfile(root, base)?;
        engine.delta_files.insert(
            ".git".into(),
            DeltaEntry::File {
                bytes: Arc::new(gitfile),
                executable: false,
            },
        );
        engine.lower = Lower::Git(Box::new(git));
        Ok(engine)
    }

    fn from_revision<'a>(
        root: &Path,
        volume: &str,
        view: &'a VirtualView<'_>,
        opts: &MountOpts,
        source: Option<Arc<crate::compute::MerkleNode>>,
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
        let mut engine = Self::empty(
            fs::canonicalize(root)?,
            volume,
            identity,
            opts.readonly_slot || !opts.capture_writes,
            opts.readonly_paths.clone(),
        );
        engine.source = source;
        engine.load_delta_layer(view, opts.virtual_env_file.as_deref())?;
        let git = crate::git_lower::GitLower::open(&engine.repo_root, base)?;
        engine.readonly_paths.push(".git".into());
        Ok((engine, git, base))
    }

    /// A tool can ignore I/O errors or interpret ENOENT as a missing optional
    /// input. Neither is a valid result when the keyed tree contains the path.
    #[cfg(any(target_os = "linux", test))]
    pub(crate) fn source_guard(&self) -> Arc<AtomicBool> {
        self.source_failed.clone()
    }

    /// Open a private writable layer over exactly the selected Git and Delta
    /// leaves. No synthetic .git file, environment file, draft or host reads.
    #[cfg(any(target_os = "linux", test))]
    pub(crate) fn for_compute(
        view: &VirtualView<'_>,
        opts: &MountOpts,
        source: Arc<crate::compute::MerkleNode>,
        packages: Arc<PackageLayer>,
    ) -> Result<Self, VfsError> {
        if opts.virtual_env_file.is_some() {
            return Err(VfsError::InvalidArgument(
                "compute cannot synthesize unkeyed .env files".into(),
            ));
        }
        let (mut engine, git, _) =
            Self::from_revision(view.repo_root(), "vepo", view, opts, Some(source))?;
        engine.lower = Lower::Git(Box::new(git));
        engine.readonly = false;
        engine.mount_time = (0, 0);
        engine.install_packages(packages)?;
        Ok(engine)
    }

    /// A diagnostic owns a fresh disposable upper layer. Only this engine
    /// receives the frozen files. No capture or ownership transfer follows.
    pub(crate) fn for_attempt(
        view: &VirtualView<'_>,
        opts: &MountOpts,
        draft: vepo_core::store::drafts::Buffers,
        packages: BTreeMap<String, DeltaEntry>,
        input_times: BTreeMap<String, std::time::Duration>,
    ) -> Result<Self, VfsError> {
        let (mut engine, git, _) = Self::from_revision(view.repo_root(), "vepo", view, opts, None)?;
        engine.lower = Lower::Git(Box::new(git));
        engine.readonly = false;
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
        engine.install_packages(Arc::new(PackageLayer::new(packages, input_times)))?;
        Ok(engine)
    }

    fn install_packages(&mut self, packages: Arc<PackageLayer>) -> Result<(), VfsError> {
        // Recheck collisions for each view, even when the installation is shared.
        if packages.files.keys().any(|path| {
            self.delta_files.contains_key(path)
                || self.source.as_ref().is_some_and(|tree| tree.contains(path))
        }) {
            return Err(VfsError::AlreadyExists);
        }
        if let Some(tree) = &self.source {
            if packages.children().keys().any(|path| tree.is_file(path)) {
                return Err(VfsError::AlreadyExists);
            }
        }
        self.packages = packages;
        Ok(())
    }

    fn input_file(&self, path: &str) -> Option<&DeltaEntry> {
        self.delta_files
            .get(path)
            .or_else(|| self.packages.files.get(path))
    }

    fn input_dir(&self, path: &str) -> bool {
        self.delta_dirs.contains(path) || self.packages.children().contains_key(path)
    }

    pub(crate) fn readonly(&self) -> bool {
        self.readonly
    }

    pub(crate) fn pinned(&self) -> bool {
        !matches!(self.lower, Lower::Host)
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
            if self
                .source
                .as_ref()
                .is_some_and(|tree| !tree.contains(&rel))
            {
                continue;
            }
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
                    // The compute tree already excludes deletions. A deleted
                    // leaf can now be an ancestor of selected new files.
                    if self.source.is_none() {
                        deleted.insert(rel);
                    }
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

    // Protect missing children too. Creating a new workspace node_modules
    // directory could shadow a dependency from the frozen root installation.
    fn frozen_package_path(&self, rel: &str) -> bool {
        self.source.is_some()
            && !self.packages.files.is_empty()
            && rel.split('/').any(|part| part == "node_modules")
    }

    fn check_writable(&self, rel: &str) -> Result<(), VfsError> {
        if self.readonly
            || self.artifact.protects(rel)
            || self.frozen_package_path(rel)
            || self.source.as_ref().is_some_and(|tree| {
                tree.contains(rel) || self.input_file(rel).is_some() || self.input_dir(rel)
            })
        {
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

    fn host_path(&self, rel: &str) -> Result<PathBuf, VfsError> {
        if self.pinned() {
            return Err(VfsError::NotFound);
        }
        Ok(self.repo_root.join(rel))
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
        // existing child here. Always-keyed and ignored prefixes are skipped
        // so we avoid retaining their many individual paths.
        self.artifact.observe(rel);
        let mut attr = self.layer_attr(rel)?;
        // Deny writable opens (including shared mmap) at the kernel boundary.
        // Ancestors must stay writable so consumers can create sibling outputs.
        if matches!(self.lower, Lower::Empty)
            || self.artifact.is_readonly_artifact(rel)
            || (attr.kind == VfsItemKind::Directory && self.frozen_package_path(rel))
            || (attr.kind == VfsItemKind::File
                && ((self.source.is_some() && !self.upper.contains_key(rel))
                    || (cfg!(target_os = "linux")
                        && self.pinned()
                        && self.check_writable(rel).is_err())))
        {
            attr.mode &= !0o222;
        }
        // pnpm revalidates linked packages newer than the install. A new
        // mount does not change a verified input. Upper writes own their time.
        if !self.upper.contains_key(rel) {
            if let Some(t) = self.packages.input_times.get(rel) {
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
        if let Some(entry) = self.input_file(rel) {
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

        if self.input_dir(rel) || self.has_upper_ancestor_dir(rel) {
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

        if let Lower::Git(git) = &mut self.lower {
            if self.source.as_ref().is_some_and(|tree| !tree.contains(rel)) {
                return Err(VfsError::NotFound);
            }
            let (kind, mode, size) = git.stat(rel).inspect_err(|_| {
                self.source_failed.store(true, Ordering::Release);
            })?;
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
        let host = self.host_path(rel)?;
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
        if dir_rel.is_empty() {
            self.artifact.observe_root_dir();
        }
        let dir_attr = self.attr_for_path(dir_rel)?;
        if dir_attr.kind != VfsItemKind::Directory {
            return Err(VfsError::NotADirectory);
        }

        let mut names: BTreeSet<String> = BTreeSet::new();

        // 1. Host repo directory entries (only if dir is not whiteouted)
        if let Some(tree) = &self.source {
            names.extend(tree.children(dir_rel).cloned());
        } else if let Lower::Git(git) = &mut self.lower {
            names.extend(git.children(dir_rel)?);
        } else if !self.pinned() && !self.is_whiteouted(dir_rel) {
            let host = self.host_path(dir_rel)?;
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

        if let Some(children) = self.packages.children().get(dir_rel) {
            names.extend(children.iter().cloned());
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
                Err(e) if self.pinned() => return Err(e),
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
        let end = start.saturating_add(limit).min(all.len());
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

        if self.pinned() || self.upper.contains_key(&rel) || self.input_file(&rel).is_some() {
            return Ok(slice_bytes(&self.file_body(&rel)?, offset, len));
        }
        // Direct range read from host file (zero full-file copy for large files)
        let host = self.host_path(&rel)?;
        let mut f = fs::File::open(&host)?;
        // The length comes from the client; never allocate more than the file can supply.
        let available = f.metadata()?.len().saturating_sub(offset);
        let len = len.min(usize::try_from(available).unwrap_or(usize::MAX));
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
            if let Lower::Git(git) = &mut self.lower {
                git.ensure_index()?;
            }
        }
        match self.input_file(rel) {
            Some(DeltaEntry::File { bytes, .. }) => return Ok(Arc::clone(bytes)),
            Some(DeltaEntry::Packed { file, .. }) => return Ok(file.bytes()?),
            _ => {}
        }
        if let Lower::Git(git) = &mut self.lower {
            return git
                .blob(rel)
                .inspect_err(|_| {
                    self.source_failed.store(true, Ordering::Release);
                })
                .map(Arc::new);
        }
        Ok(Arc::new(fs::read(self.host_path(rel)?)?))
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
        if let Some(DeltaEntry::Symlink { target }) = self.input_file(&rel) {
            return Ok(target.clone());
        }
        if let Lower::Git(git) = &mut self.lower {
            return git
                .blob(&rel)
                .and_then(|bytes| {
                    String::from_utf8(bytes).map_err(|e| VfsError::Io(std::io::Error::other(e)))
                })
                .inspect_err(|_| {
                    self.source_failed.store(true, Ordering::Release);
                });
        }
        let target = fs::read_link(self.host_path(&rel)?)?;
        Ok(target.to_string_lossy().to_string())
    }

    fn needs_whiteout(&self, rel: &str) -> bool {
        // A lease can have checkpointed an upper-only file. Its later
        // deletion must remain visible to the next checkpoint.
        if self.pinned() {
            return true;
        }
        if self.input_file(rel).is_some() || self.input_dir(rel) {
            return true;
        }
        if self.delta_deleted.contains(rel) {
            return false;
        }
        self.host_path(rel)
            .is_ok_and(|path| fs::symlink_metadata(path).is_ok())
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
        self.input_file(path).is_some() || self.git_leaves.contains(path)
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

    #[test]
    fn shared_package_listings_keep_outputs_local_to_each_engine() {
        fn names(engine: &mut VfsEngine, ino: u64) -> Vec<String> {
            let (entries, eof) = engine.readdir(ino, 0, 0).unwrap();
            assert!(eof);
            entries.into_iter().map(|entry| entry.name).collect()
        }

        let files = ["pkg/index.js", "pkg/lib.js", "other/main.js"]
            .into_iter()
            .map(|path| {
                (
                    format!("client/node_modules/{path}"),
                    DeltaEntry::File {
                        bytes: Arc::new(path.as_bytes().to_vec()),
                        executable: false,
                    },
                )
            })
            .collect();
        let packages = Arc::new(PackageLayer::new(files, BTreeMap::new()));
        let mount = || {
            let mut engine = VfsEngine::empty(PathBuf::new(), "test", "saved", false, vec![]);
            engine.source = Some(crate::compute::MerkleNode::empty());
            engine.install_packages(Arc::clone(&packages)).unwrap();
            assert_eq!(names(&mut engine, ROOT_INO), ["client"]);
            let client = engine.lookup(ROOT_INO, "client").unwrap().ino;
            (engine, client)
        };
        assert!(packages.children.get().is_none());
        let (mut first, a) = mount();
        assert!(packages.children.get().is_some());
        let (mut second, b) = mount();
        first.mkdir(a, "dist", 0o755).unwrap();
        assert_eq!(names(&mut first, a), ["dist", "node_modules"]);
        assert_eq!(names(&mut second, b), ["node_modules"]);
        assert!(matches!(second.lookup(b, "dist"), Err(VfsError::NotFound)));

        for (engine, client) in [(&mut first, a), (&mut second, b)] {
            let modules = engine.lookup(client, "node_modules").unwrap().ino;
            assert_eq!(names(engine, modules), ["other", "pkg"]);
            let pkg = engine.lookup(modules, "pkg").unwrap().ino;
            assert_eq!(names(engine, pkg), ["index.js", "lib.js"]);
        }
    }

    #[test]
    fn tool_volume_shares_only_pinned_executables() {
        let node = Arc::new(b"node bytes".to_vec());
        let pnpm = Arc::new(b"pnpm bytes".to_vec());
        let mut engine = VfsEngine::for_tools(node.clone(), pnpm.clone());
        assert!(engine.pinned() && engine.readonly());
        let (entries, eof) = engine.readdir(ROOT_INO, 0, 0).unwrap();
        assert!(eof);
        assert_eq!(
            entries.iter().map(|e| e.name.as_str()).collect::<Vec<_>>(),
            ["node", "pnpm"]
        );
        assert!(matches!(
            engine.lookup(ROOT_INO, "Cargo.toml"),
            Err(VfsError::NotFound)
        ));
        for (name, bytes) in [("node", node), ("pnpm", pnpm)] {
            let attr = engine.lookup(ROOT_INO, name).unwrap();
            assert_eq!(attr.mode, 0o555);
            assert_eq!(attr.size, bytes.len() as u64);
            assert!(Arc::ptr_eq(&engine.file_body(name).unwrap(), &bytes));
            assert_eq!(engine.read(attr.ino, 1, 3).unwrap(), bytes[1..4]);
            assert!(matches!(
                engine.write(attr.ino, 0, b"X"),
                Err(VfsError::PermissionDenied)
            ));
            assert!(matches!(
                engine.remove(ROOT_INO, name),
                Err(VfsError::PermissionDenied)
            ));
        }
        assert!(matches!(
            engine.create_file(ROOT_INO, "extra", 0o755),
            Err(VfsError::PermissionDenied)
        ));
    }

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
    fn client_supplied_lengths_never_overflow_or_overallocate() {
        let (dir, cas) = setup_repo();
        let view = VirtualView::new(dir.path(), &[], &cas);
        let mut engine = VfsEngine::new(
            dir.path(),
            "vepo-test",
            "delta-1",
            &view,
            None,
            false,
            vec![],
        )
        .unwrap();

        let (all, _) = engine.readdir(ROOT_INO, 0, 0).unwrap();
        assert!(all.len() >= 2);
        let (rest, eof) = engine.readdir(ROOT_INO, 1, usize::MAX).unwrap();
        assert!(eof);
        assert_eq!(rest.len(), all.len() - 1);

        // A host-backed file: the read is bounded by the file, not by the requested length.
        let src = engine.lookup(ROOT_INO, "src").unwrap();
        let main = engine.lookup(src.ino, "main.rs").unwrap();
        assert_eq!(
            engine.read(main.ino, 3, usize::MAX).unwrap(),
            b"main() {}\n"
        );
        assert!(engine
            .read(main.ino, 1 << 40, usize::MAX)
            .unwrap()
            .is_empty());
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

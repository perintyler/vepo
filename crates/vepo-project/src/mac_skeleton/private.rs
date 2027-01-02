//! Install Git and Delta inputs into vacant roots. Jobs own a temporary
//! directory. A live owner retains the numbered lock through release.
use super::*;
use crate::reconcile::native::{inputs_changed_chunk, working, Base, Leaf};
use crate::RunOutcome;
use vepo_core::{Delta, VepoStore};

type Result<T> = std::result::Result<T, ProjectError>;

#[derive(Clone, Copy, PartialEq, Eq)]
enum Use {
    Diagnostic,
    Build,
    Lease,
}

struct Job<'a> {
    native: &'a MacWarmSkeletonProjector,
    delta: &'a Delta,
    store: &'a VepoStore,
    root: &'a Path,
    purpose: Use,
    // One mount per private job. Keep only the entries installed outside
    // Git + Delta so comparisons can distinguish code from local inputs.
    auxiliary: std::sync::OnceLock<BTreeMap<String, Entry>>,
}

/// A diagnostic has no artifact input or output. Ordinary capture-off builds
/// can still hand generated files to the next build of the named Delta.
pub enum PrivateUse<'a> {
    Diagnostic,
    Build(Option<&'a str>),
}

pub fn run_private_checkout(
    store: &VepoStore,
    repo: &Path,
    delta: &Delta,
    purpose: PrivateUse<'_>,
    program: &str,
    args: &[String],
    opts: &MountOpts,
) -> Result<RunOutcome> {
    if delta.has_conflicts() || !is_full_git_oid(&delta.base.git_oid) {
        return Err(ProjectError::Backend(
            "private execution requires a resolved Git candidate".into(),
        ));
    }
    // Leave room for child Unix sockets inside the owner's temporary directory.
    let prefix = match purpose {
        PrivateUse::Diagnostic => "vj-",
        PrivateUse::Build(_) => "vepo-job-",
    };
    let root = tempfile::Builder::new().prefix(prefix).tempdir()?;
    let job = Job {
        native: &MacWarmSkeletonProjector::new(repo, &delta.base.git_oid),
        delta,
        store,
        root: root.path(),
        auxiliary: Default::default(),
        purpose: match purpose {
            PrivateUse::Diagnostic => Use::Diagnostic,
            PrivateUse::Build(_) => Use::Build,
        },
    };
    let mut opts = opts.clone();
    let name = match purpose {
        PrivateUse::Diagnostic => {
            // Keep private diagnostics self-contained even after an owner crash.
            opts.manifest_path
                .get_or_insert_with(|| job.root.join("manifest.json"));
            opts.keep_artifacts = false;
            opts.artifact_overlay_dir = None;
            None
        }
        PrivateUse::Build(name) => name,
    };
    let mut env = BTreeMap::new();
    if job.purpose == Use::Diagnostic {
        // Scratch files must not outlive this check or enter its source tree.
        let scratch = job.root.join("t");
        fs::create_dir(&scratch)?;
        for key in ["TMPDIR", "TMP", "TEMP"] {
            env.insert(key.into(), scratch.display().to_string());
        }
        for key in [
            "CARGO_TARGET_DIR",
            "GOCACHE",
            "CCACHE_DIR",
            "GRADLE_USER_HOME",
        ] {
            env.insert(key.into(), job.root.join(key).display().to_string());
        }
        env.insert("PYTHONDONTWRITEBYTECODE".into(), "1".into());
        env.insert("PYTHONPYCACHEPREFIX".into(), String::new());
    }
    let outcome = crate::run_in_virtual_checkout(
        &job, store, repo, delta, name, program, args, &env, &opts, false,
    );
    let path = job.root.display().to_string();
    if let Err(e) = root.close() {
        return Err(ProjectError::Backend(format!(
            "private checkout cleanup failed at {path}: {e}"
        )));
    }
    outcome
}

fn git(root: &Path, args: &[&str]) -> Result<Vec<u8>> {
    let out = crate::slot_head::git_command()
        .current_dir(root)
        .env("GIT_NO_REPLACE_OBJECTS", "1")
        .env("GIT_LITERAL_PATHSPECS", "1")
        .args(args)
        .output()?;
    if !out.status.success() {
        return Err(ProjectError::Backend(format!(
            "private Git {}: {}",
            args[0],
            String::from_utf8_lossy(&out.stderr)
        )));
    }
    Ok(out.stdout)
}

// Create ancestors one component at a time. A link or file in the way
// cannot redirect writes through it, including a case-folded alias.
pub(crate) fn destination(root: &Path, rel: &str) -> Result<PathBuf> {
    let path = validate_rel_path(rel)?;
    if path != rel || vepo_core::is_slot_marker_path(&path) {
        return Err(ProjectError::Backend(format!(
            "invalid private path {rel:?}"
        )));
    }
    let mut dir = root.to_owned();
    for part in Path::new(rel).parent().unwrap().components() {
        dir.push(part);
        match fs::create_dir(&dir) {
            Ok(()) => (),
            Err(e)
                if e.kind() == std::io::ErrorKind::AlreadyExists
                    && dir.symlink_metadata()?.is_dir() => {}
            Err(e) => return Err(e.into()),
        }
    }
    Ok(root.join(rel))
}

const BASE_CACHE_VERSION: u32 = 1;

#[derive(serde::Serialize, serde::Deserialize)]
struct BaseCacheManifest {
    version: u32,
    oid: String,
    objects_dir: String,
    submodules: Vec<String>,
    entries: BTreeMap<String, Entry>,
}

fn base_cache_root(repo_hash: &str) -> PathBuf {
    #[cfg(test)]
    if let Some(home) = TEST_BASE_CACHE_HOME.with(|home| home.borrow().clone()) {
        return home.join(repo_hash);
    }
    crate::cache_prune::vepo_cache_home()
        .join("private-bases")
        .join(repo_hash)
}

#[cfg(test)]
thread_local! {
    /// Stands in for `~/.cache/vepo/private-bases` on the current test thread.
    static TEST_BASE_CACHE_HOME: std::cell::RefCell<Option<PathBuf>> =
        const { std::cell::RefCell::new(None) };
}

const ALLOWED_GIT_DIRS: &[&str] = &[
    "info",
    "objects",
    "objects/info",
    "refs",
    "refs/heads",
    "refs/tags",
];

const ALLOWED_GIT_FILES: &[&str] = &["HEAD", "index", "info/exclude", "objects/info/alternates"];

struct BaseCacheLock(File);

impl BaseCacheLock {
    fn acquire(path: &Path) -> std::io::Result<Self> {
        let file = OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(path)?;
        #[cfg(unix)]
        {
            use std::os::unix::io::AsRawFd;
            loop {
                let rc = unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX) };
                if rc == 0 {
                    break;
                }
                let err = std::io::Error::last_os_error();
                if err.kind() == std::io::ErrorKind::Interrupted {
                    continue;
                }
                return Err(err);
            }
        }
        Ok(Self(file))
    }
}

impl Drop for BaseCacheLock {
    fn drop(&mut self) {
        #[cfg(unix)]
        {
            use std::os::unix::io::AsRawFd;
            unsafe {
                libc::flock(self.0.as_raw_fd(), libc::LOCK_UN);
            }
        }
    }
}

fn try_load_base_manifest(
    cache_dir: &Path,
    oid: &str,
    objects_dir: &str,
) -> Option<BaseCacheManifest> {
    if !fs::symlink_metadata(cache_dir)
        .ok()
        .is_some_and(|m| m.file_type().is_dir())
    {
        return None;
    }
    let tree_dir = cache_dir.join("tree");
    if !fs::symlink_metadata(&tree_dir)
        .ok()
        .is_some_and(|m| m.file_type().is_dir())
    {
        return None;
    }
    let git_dir = tree_dir.join(".git");
    if !fs::symlink_metadata(&git_dir)
        .ok()
        .is_some_and(|m| m.file_type().is_dir())
    {
        return None;
    }
    let manifest_path = cache_dir.join("manifest.json");
    if !fs::symlink_metadata(&manifest_path)
        .ok()
        .is_some_and(|m| m.file_type().is_file())
    {
        return None;
    }
    let raw = fs::read(&manifest_path).ok()?;
    let manifest: BaseCacheManifest = serde_json::from_slice(&raw).ok()?;
    if manifest.version != BASE_CACHE_VERSION
        || manifest.oid != oid
        || manifest.objects_dir != objects_dir
    {
        return None;
    }
    if manifest.entries.keys().any(|k| {
        vepo_core::validate_rel_path(k).as_deref() != Ok(k.as_str())
            || vepo_core::is_slot_marker_path(k)
    }) {
        return None;
    }
    if manifest.submodules.iter().any(|s| {
        vepo_core::validate_rel_path(s).as_deref() != Ok(s.as_str())
            || vepo_core::is_slot_marker_path(s)
    }) {
        return None;
    }
    for entry in WalkDir::new(&git_dir).follow_root_links(false) {
        let entry = entry.ok()?;
        let ft = entry.file_type();
        if ft.is_symlink() {
            return None;
        }
        let rel = entry.path().strip_prefix(&git_dir).ok()?;
        if rel.as_os_str().is_empty() {
            if !ft.is_dir() {
                return None;
            }
            continue;
        }
        let rel_str = rel.to_str()?;
        if ft.is_dir() {
            if !ALLOWED_GIT_DIRS.contains(&rel_str) {
                return None;
            }
        } else if ft.is_file() {
            if !ALLOWED_GIT_FILES.contains(&rel_str) {
                return None;
            }
        } else {
            return None;
        }
    }
    if !fs::symlink_metadata(git_dir.join("index"))
        .ok()
        .is_some_and(|m| m.file_type().is_file())
    {
        return None;
    }
    let head = fs::read_to_string(git_dir.join("HEAD")).ok()?;
    if head != format!("{oid}\n") {
        return None;
    }
    let alternates = fs::read_to_string(git_dir.join("objects/info/alternates")).ok()?;
    if alternates != format!("{objects_dir}\n") {
        return None;
    }
    Some(manifest)
}

#[cfg(target_os = "macos")]
fn clonefile_nofollow(src: &Path, dst: &Path) -> std::io::Result<()> {
    use std::ffi::CString;
    use std::os::unix::ffi::OsStrExt;
    const CLONE_NOFOLLOW: u32 = 0x0001;
    extern "C" {
        fn clonefile(src: *const libc::c_char, dst: *const libc::c_char, flags: u32)
            -> libc::c_int;
    }
    let c_src = CString::new(src.as_os_str().as_bytes())
        .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidInput, e))?;
    let c_dst = CString::new(dst.as_os_str().as_bytes())
        .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidInput, e))?;
    let rc = unsafe { clonefile(c_src.as_ptr(), c_dst.as_ptr(), CLONE_NOFOLLOW) };
    if rc == 0 {
        Ok(())
    } else {
        Err(std::io::Error::last_os_error())
    }
}

#[cfg(not(target_os = "macos"))]
fn clonefile_nofollow(_src: &Path, _dst: &Path) -> std::io::Result<()> {
    Err(std::io::Error::new(
        std::io::ErrorKind::Unsupported,
        "APFS clonefile is macOS only",
    ))
}

fn remove_path_any(path: &Path) -> std::io::Result<()> {
    match fs::symlink_metadata(path) {
        Ok(meta) if meta.is_dir() => remove_dir_all_one_fs(path),
        Ok(_) => fs::remove_file(path),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(()),
        Err(e) => Err(e),
    }
}

fn cleanup_root_except_markers(root: &Path) {
    if let Ok(rd) = fs::read_dir(root) {
        for entry in rd.flatten() {
            let name = entry.file_name();
            if name.to_str().is_some_and(vepo_core::is_slot_marker_path) {
                continue;
            }
            let _ = remove_path_any(&entry.path());
        }
    }
}

/// Authenticate every tree edge once per directory. The pinned tree defines
/// the paths and modes independently of the cache and detached index.
struct GitInventory {
    files: BTreeMap<String, (gix::objs::tree::EntryMode, gix::ObjectId)>,
    submodules: Vec<String>,
}

fn inventory(
    repo: &gix::Repository,
    oid: &str,
    progress: &crate::StartupProgress,
) -> Result<GitInventory> {
    use vepo_direct::source;

    let mut tree = source::open_tree(repo, oid)?;
    let mut prefix = String::new();
    let mut pending = Vec::new();
    let mut submodules = Vec::new();
    let mut files = BTreeMap::new();
    loop {
        let mut names = std::collections::HashSet::new();
        for entry in gix::objs::TreeRefIter::from_bytes(&tree.data) {
            let entry = entry.map_err(|e| ProjectError::Backend(e.to_string()))?;
            let name = std::str::from_utf8(entry.filename)
                .map_err(|_| ProjectError::Backend("non-UTF-8 Git name".into()))?;
            if name.is_empty()
                || matches!(name, "." | "..")
                || name.contains(['/', '\\', '\0'])
                || name.eq_ignore_ascii_case(".git")
                || name.eq_ignore_ascii_case(".vepo")
                || (prefix.is_empty() && vepo_core::is_slot_marker_path(&name.to_ascii_lowercase()))
                || !names.insert(name)
            {
                return Err(ProjectError::Backend(format!("invalid Git name {name:?}")));
            }
            progress.tick("read-tree", files.len() as u64, 0);
            let path = format!("{prefix}{name}");
            let mode = entry.mode;
            if mode.is_tree() {
                pending.push((format!("{path}/"), entry.oid.to_owned()));
                continue;
            }
            if validate_rel_path(&path)? != path || vepo_core::is_slot_marker_path(&path) {
                return Err(ProjectError::Backend(format!(
                    "invalid private path {path:?}"
                )));
            }
            if mode.is_commit() {
                submodules.push(path);
            } else if mode.is_link() || mode.is_blob() {
                files.insert(path, (mode, entry.oid.to_owned()));
            } else {
                return Err(ProjectError::Backend(format!(
                    "unsupported Git mode at {path}"
                )));
            }
        }
        let Some((dir, id)) = pending.pop() else {
            break;
        };
        prefix = dir;
        tree = source::tree(repo, id)?;
    }
    Ok(GitInventory { files, submodules })
}

fn verified_leaf(
    repo: &gix::Repository,
    path: &str,
    mode: gix::objs::tree::EntryMode,
    oid: gix::ObjectId,
) -> Result<Leaf> {
    let mut blob = vepo_direct::source::object(repo, oid)?
        .try_into_blob()
        .map_err(|_| ProjectError::Backend(format!("expected Git blob at {path}")))?;
    if mode.is_link() {
        if blob.data.is_empty() || blob.data.contains(&0) {
            return Err(ProjectError::Backend(format!("invalid symlink at {path}")));
        }
        Ok(Leaf::Link(blob.take_data()))
    } else {
        Ok(Leaf::File(blob.take_data(), mode.is_executable()))
    }
}

impl GitInventory {
    const BATCH: usize = 16;

    // Keep CoW for trees too small to amortize a parallel batch, or too
    // large to rewrite cheaply. Stream each authenticated blob directly to
    // its private destination so only active workers keep content in memory.
    fn direct(&self, repo: &gix::Repository, progress: &crate::StartupProgress) -> bool {
        const MAX_BYTES: u64 = 64 * 1024 * 1024;
        if self.files.len() < 2 * Self::BATCH {
            return false;
        }
        let mut remaining = MAX_BYTES;
        for (i, (_, oid)) in self.files.values().enumerate() {
            progress.tick("size-tree", i as u64, self.files.len() as u64);
            let Ok(header) = repo.find_header(*oid) else {
                return false;
            };
            let Some(rest) = remaining.checked_sub(header.size()) else {
                return false;
            };
            remaining = rest;
        }
        true
    }

    fn matches_base(&self, repo: &gix::Repository, manifest: &BaseCacheManifest) -> Result<bool> {
        if self.files.len() != manifest.entries.len()
            || self.submodules.len() != manifest.submodules.len()
            || self.submodules.iter().collect::<BTreeSet<_>>()
                != manifest.submodules.iter().collect::<BTreeSet<_>>()
        {
            return Ok(false);
        }
        for (path, &(mode, oid)) in &self.files {
            if manifest.entries.get(path) != Some(&verified_leaf(repo, path, mode, oid)?.entry()) {
                return Ok(false);
            }
        }
        Ok(true)
    }
}

/// Enumerate the pinned Git tree independently of the cached index or manifest.
fn list_base(root: &Path, oid: &str) -> Result<(Vec<String>, Vec<String>)> {
    let listed = git(root, &["ls-tree", "-r", "-z", oid])?;

    let mut submodules = Vec::new();
    let mut paths = Vec::new();
    for raw in listed.split(|b| *b == 0).filter(|s| !s.is_empty()) {
        let row = std::str::from_utf8(raw)
            .map_err(|_| ProjectError::Backend("non-UTF-8 Git path".into()))?;
        let (metadata, name) = row
            .split_once('\t')
            .ok_or_else(|| ProjectError::Backend("invalid Git tree record".into()))?;
        if metadata.starts_with("160000 ") {
            submodules.push(name.to_owned());
            continue;
        }
        paths.push(name.to_owned());
    }

    Ok((paths, submodules))
}

impl Job<'_> {
    fn configure_lease_git_author(&self, root: &Path) -> Result<()> {
        if self.purpose != Use::Lease {
            return Ok(());
        }
        // Keep local authorship without importing host worktree paths,
        // filters, hooks or index settings into the private repository.
        for key in ["user.name", "user.email"] {
            let value = crate::slot_head::git_command()
                .current_dir(&self.native.repo_root)
                .args(["config", "--local", "--get", key])
                .output()?;
            if value.status.success() {
                let text = std::str::from_utf8(&value.stdout)
                    .map_err(|_| ProjectError::Backend(format!("non-UTF-8 Git {key}")))?;
                git(
                    root,
                    &["config", "--local", key, text.trim_end_matches('\n')],
                )?;
            } else if value.status.code() != Some(1) {
                return Err(ProjectError::Backend(format!("cannot read Git {key}")));
            }
        }
        Ok(())
    }

    fn record_intent_added(&self, root: &Path, added: BTreeSet<String>) -> Result<()> {
        for batch in added
            .iter()
            .map(String::as_str)
            .collect::<Vec<_>>()
            .chunks(128)
        {
            let mut args = vec!["add", "--intent-to-add", "--force", "--"];
            args.extend_from_slice(batch);
            git(root, &args)?;
        }
        if !added.is_empty() && self.purpose == Use::Lease {
            fs::write(
                root.join(".vepo-slot-intent-added"),
                added.into_iter().collect::<Vec<_>>().join("\n"),
            )?;
        }
        Ok(())
    }

    fn load_or_build_base_cache(
        &self,
        repo: &gix::Repository,
        base: &Base<'_>,
        oid: &str,
    ) -> Result<Option<(PathBuf, BaseCacheManifest)>> {
        let objects_dir = repo
            .common_dir()
            .join("objects")
            .canonicalize()?
            .display()
            .to_string();
        let repo_cache = base_cache_root(&self.native.repo_hash);
        let cache_dir = repo_cache.join(oid);
        if let Some(manifest) = try_load_base_manifest(&cache_dir, oid, &objects_dir) {
            return Ok(Some((cache_dir, manifest)));
        }

        fs::create_dir_all(&repo_cache)?;
        let _lock = BaseCacheLock::acquire(&repo_cache.join(format!(".lock-{oid}")))?;
        if let Some(manifest) = try_load_base_manifest(&cache_dir, oid, &objects_dir) {
            return Ok(Some((cache_dir, manifest)));
        }
        let staging = tempfile::Builder::new()
            .prefix(&format!(".tmp-{oid}-"))
            .tempdir_in(&repo_cache)?;
        let tree = staging.path().join("tree");
        fs::create_dir(&tree)?;
        crate::git_lower::init_detached_git(
            &tree.join(".git"),
            &repo.common_dir().join("objects"),
            oid,
        )?;
        git(&tree, &["read-tree", "HEAD"])?;
        let (paths, submodules) = list_base(&tree, oid)?;
        let mut entries = BTreeMap::new();
        for path in paths {
            let leaf = base.project(&path, &[])?;
            if !matches!(leaf, Leaf::Absent) {
                crate::reconcile::native::create(&leaf, &destination(&tree, &path)?, false)?;
            }
            entries.insert(path, leaf.entry());
        }

        let manifest = BaseCacheManifest {
            version: BASE_CACHE_VERSION,
            oid: oid.to_owned(),
            objects_dir: objects_dir.clone(),
            submodules,
            entries,
        };
        let manifest_bytes = serde_json::to_vec(&manifest)
            .map_err(|e| ProjectError::Backend(format!("base cache manifest serialize: {e}")))?;
        fs::write(staging.path().join("manifest.json"), manifest_bytes)?;

        let staging_path = staging.keep();
        match fs::rename(&staging_path, &cache_dir) {
            Ok(()) => Ok(Some((cache_dir, manifest))),
            Err(_) => {
                if let Some(existing) = try_load_base_manifest(&cache_dir, oid, &objects_dir) {
                    let _ = remove_dir_all_one_fs(&staging_path);
                    return Ok(Some((cache_dir, existing)));
                }
                if fs::symlink_metadata(&cache_dir).is_ok() {
                    let nonce = std::time::SystemTime::now()
                        .duration_since(std::time::UNIX_EPOCH)
                        .map(|d| d.as_nanos())
                        .unwrap_or(0);
                    let stale_dir =
                        repo_cache.join(format!(".stale-{}-{nonce}", std::process::id()));
                    if fs::rename(&cache_dir, &stale_dir).is_ok() {
                        let _ = remove_path_any(&stale_dir);
                    }
                    if fs::rename(&staging_path, &cache_dir).is_ok() {
                        return Ok(Some((cache_dir, manifest)));
                    }
                }
                let _ = remove_dir_all_one_fs(&staging_path);
                if let Some(existing) = try_load_base_manifest(&cache_dir, oid, &objects_dir) {
                    Ok(Some((cache_dir, existing)))
                } else {
                    Ok(None)
                }
            }
        }
    }

    fn project_parallel(
        &self,
        root: &Path,
        repo: &gix::Repository,
        base: &Base<'_>,
        opts: &MountOpts,
    ) -> Result<Option<BTreeMap<String, Entry>>> {
        // Parallel creation needs an empty root. The btrfs lease path
        // already has a tree and index, and copy gates require ordered ticks.
        if copy_gate().is_some() || self.seed_tree(root)?.is_some() {
            return Ok(None);
        }
        let oid = &self.delta.base.git_oid;
        let progress = crate::StartupProgress::new(opts.startup_progress_path.clone());
        let inventory = inventory(repo, oid, &progress)?;
        // On macOS a fresh write can put every file in the same second
        // as the index. Git then rehashes them on every read-only status.
        // Preserve the verified APFS base mtimes for long-lived leases
        // without backdating files or advancing the index clock.
        let prefer_clone = cfg!(target_os = "macos") && self.purpose == Use::Lease;
        let cache = if !prefer_clone && inventory.direct(repo, &progress) {
            None
        } else if !cfg!(target_os = "macos") {
            return Ok(None);
        } else {
            let Some((cache_dir, manifest)) = self
                .load_or_build_base_cache(repo, base, oid)
                .ok()
                .flatten()
            else {
                return Ok(None);
            };
            if !inventory.matches_base(repo, &manifest)? {
                return Ok(None);
            }
            Some((cache_dir.join("tree"), manifest.entries))
        };

        // Never import cached Git metadata, including an otherwise valid
        // index for a different tree. Establish the job's own index first.
        crate::git_lower::init_detached_git(
            &root.join(".git"),
            &repo.common_dir().join("objects"),
            oid,
        )?;
        git(root, &["read-tree", "HEAD"])?;

        for name in &inventory.submodules {
            if self.purpose == Use::Diagnostic
                || self
                    .delta
                    .ops
                    .iter()
                    .any(|op| Path::new(&op.path).starts_with(name))
            {
                return Err(ProjectError::Backend(format!(
                    "PRIVATE_EXECUTION_UNAVAILABLE: unresolved submodule {name}"
                )));
            }
        }

        progress.phase("project-source");

        let mut delta_ops: BTreeMap<String, Vec<vepo_core::DeltaOp>> = BTreeMap::new();
        for op in &self.delta.ops {
            delta_ops
                .entry(op.path.clone())
                .or_default()
                .push(op.clone());
        }

        let mut surviving = Vec::with_capacity(inventory.files.len());
        let mut parent_dirs: BTreeSet<&Path> = BTreeSet::new();
        for path in inventory.files.keys() {
            if delta_ops.contains_key(path) {
                continue;
            }
            if let Some(parent) = Path::new(path).parent() {
                if !parent.as_os_str().is_empty() {
                    parent_dirs.insert(parent);
                }
            }
            surviving.push(path.as_str());
        }

        for dir in parent_dirs {
            if fs::create_dir_all(root.join(dir)).is_err() {
                cleanup_root_except_markers(root);
                return Ok(None);
            }
        }
        for name in &inventory.submodules {
            fs::create_dir(destination(root, name)?)?;
        }

        // The lease watchdog observes actual progress even during long
        // projections. Do not synchronize workers for one-shot jobs.
        let total = (surviving.len() + delta_ops.len()) as u64;
        let completed = std::sync::atomic::AtomicU64::new(0);
        let tick = || {
            if opts.startup_progress_path.is_some() {
                let done = completed.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1;
                progress.tick("project-source", done, total);
            }
        };
        let mut expected = if let Some((cache_tree, entries)) = cache {
            let freshen = self.purpose == Use::Build;
            let clone_res: std::io::Result<()> = surviving.par_iter().try_for_each(|rel| {
                let dst = root.join(rel);
                clonefile_nofollow(&cache_tree.join(rel), &dst)?;
                // The manifest identifies the expected Git entry, but its source
                // file can change independently. Validate our private copy before
                // setup or dependency provisioning can read it.
                if !working(root, rel).is_ok_and(|entry| entries[*rel] == entry) {
                    return Err(std::io::Error::new(
                        std::io::ErrorKind::InvalidData,
                        "private clone differs from the pinned Git entry",
                    ));
                }
                // clonefile preserves the base cache's old mtime. After a Delta
                // build, Cargo could otherwise reuse that Delta's binary for
                // unchanged base files restored into the same warm target.
                if freshen && dst.symlink_metadata()?.is_file() {
                    fs::File::open(&dst)?.set_modified(std::time::SystemTime::now())?;
                }
                tick();
                Ok(())
            });
            if clone_res.is_err() {
                cleanup_root_except_markers(root);
                return Ok(None);
            }

            entries
        } else {
            let sync = repo.clone().into_sync();
            // The job owns a vacant tree. Parent directories were created
            // before any symlinks, and leaf creation never overwrites.
            inventory
                .files
                .into_iter()
                .collect::<Vec<_>>()
                .into_par_iter()
                .with_min_len(GitInventory::BATCH)
                .map_init(
                    || sync.to_thread_local(),
                    |local, (path, (mode, id))| -> Result<_> {
                        let leaf = verified_leaf(local, &path, mode, id)?;
                        let entry = leaf.entry();
                        if !delta_ops.contains_key(&path) {
                            crate::reconcile::native::create(&leaf, &root.join(&path), false)?;
                            tick();
                        }
                        Ok((path, entry))
                    },
                )
                .collect::<Result<BTreeMap<_, _>>>()?
        };

        self.configure_lease_git_author(root)?;

        let mut added = BTreeSet::new();
        for (path, ops) in delta_ops {
            let was_in_base = expected.contains_key(&path);
            let leaf = base.project(&path, &ops)?;
            if !matches!(leaf, Leaf::Absent) {
                crate::reconcile::native::create(&leaf, &destination(root, &path)?, false)?;
                if !was_in_base {
                    added.insert(path.clone());
                }
            }
            expected.insert(path, leaf.entry());
            tick();
        }
        self.record_intent_added(root, added)?;
        Ok(Some(expected))
    }

    fn project(&self, root: &Path, opts: &MountOpts) -> Result<BTreeMap<String, Entry>> {
        let oid = &self.delta.base.git_oid;
        let repo = gix::open_opts(&self.native.repo_root, gix::open::Options::isolated())
            .map_err(|e| ProjectError::Backend(e.to_string()))?;
        let base = Base::open(&repo, oid, self.store.cas())?;
        if let Some(expected) = self.project_parallel(root, &repo, &base, opts)? {
            return Ok(expected);
        }
        self.project_uncached(root, &repo, &base, opts)
    }

    fn project_uncached(
        &self,
        root: &Path,
        repo: &gix::Repository,
        base: &Base<'_>,
        opts: &MountOpts,
    ) -> Result<BTreeMap<String, Entry>> {
        let oid = &self.delta.base.git_oid;
        // A lease root snapshotted from a btrfs seed already holds the base tree and a
        // settled index for it. It still gets the Slot's own Git directory, and every path
        // is still listed, compared with the base and verified by the caller.
        let seed_tree = self.seed_tree(root)?;
        crate::git_lower::init_detached_git(
            &root.join(".git"),
            &repo.common_dir().join("objects"),
            oid,
        )?;
        self.configure_lease_git_author(root)?;
        match &seed_tree {
            Some(tree_oid) => self.adopt_seed_index(root, tree_oid)?,
            None => {
                git(root, &["read-tree", "HEAD"])?;
            }
        }
        let seeded = seed_tree.is_some();
        // Enumerate the commit, independent of index stat or sparse-checkout state.
        let listed = git(root, &["ls-tree", "-r", "-z", oid])?;
        let mut paths = BTreeMap::<String, Vec<_>>::new();
        for raw in listed.split(|b| *b == 0).filter(|s| !s.is_empty()) {
            let row = std::str::from_utf8(raw)
                .map_err(|_| ProjectError::Backend("non-UTF-8 Git path".into()))?;
            let (metadata, name) = row
                .split_once('\t')
                .ok_or_else(|| ProjectError::Backend("invalid Git tree record".into()))?;
            // Like an uninitialized Git checkout, a build retains the gitlink
            // in its index with an empty directory. Never copy a host submodule.
            if metadata.starts_with("160000 ") {
                if self.purpose == Use::Diagnostic
                    || self
                        .delta
                        .ops
                        .iter()
                        .any(|op| Path::new(&op.path).starts_with(name))
                {
                    return Err(ProjectError::Backend(format!(
                        "PRIVATE_EXECUTION_UNAVAILABLE: unresolved submodule {name}"
                    )));
                }
                let dir = destination(root, name)?;
                // Git already made this empty directory when it checked out the seed.
                if !(seeded && dir.symlink_metadata().is_ok_and(|m| m.is_dir())) {
                    fs::create_dir(dir)?;
                }
                continue;
            }
            paths.insert(name.to_owned(), Vec::new());
        }
        let mut added = BTreeSet::new();
        for op in &self.delta.ops {
            if !paths.contains_key(&op.path) {
                added.insert(op.path.clone());
            }
            paths.entry(op.path.clone()).or_default().push(op.clone());
        }
        if seeded {
            // Clear every base path the Delta rewrites before creating anything, so a
            // file can become a directory (or the reverse) as it can in an empty root.
            for (path, ops) in &paths {
                if ops.is_empty() || added.contains(path) {
                    continue;
                }
                let dst = destination(root, path)?;
                match fs::remove_file(&dst) {
                    Ok(()) => (),
                    Err(e) if e.kind() == std::io::ErrorKind::NotFound => (),
                    Err(e) => return Err(e.into()),
                }
                prune_empty_parents(root, &dst);
            }
        }
        let mut expected = BTreeMap::new();
        let progress = crate::StartupProgress::new(opts.startup_progress_path.clone());
        let gate = copy_gate();
        let total = paths.len() as u64;
        progress.phase("project-source");
        for (i, (path, ops)) in paths.into_iter().enumerate() {
            if let Some(gate) = &gate {
                wait_for_copy(gate, i as u64 + 1);
            }
            progress.tick("project-source", i as u64, total);
            let leaf = base.project(&path, &ops)?;
            if seeded && ops.is_empty() {
                // Unchanged base path: the snapshot holds it. The caller verifies it.
            } else if !matches!(leaf, Leaf::Absent) {
                crate::reconcile::native::create(&leaf, &destination(root, &path)?, false)?;
            } else {
                added.remove(&path);
            }
            expected.insert(path, leaf.entry());
        }
        self.record_intent_added(root, added)?;
        Ok(expected)
    }

    /// The tree OID of the btrfs seed that `mount_fresh_lease` snapshotted into this vacant
    /// lease root, if it did. Only such a snapshot holds the seed's index file.
    fn seed_tree(&self, root: &Path) -> Result<Option<String>> {
        use crate::btrfs_snapshot::{SEED_INDEX_FILE, SEED_READY_MARKER};
        if self.purpose != Use::Lease
            || !root
                .join(SEED_INDEX_FILE)
                .symlink_metadata()
                .is_ok_and(|m| m.is_file())
        {
            return Ok(None);
        }
        let tree_oid = fs::read_to_string(root.join(SEED_READY_MARKER))?;
        Ok(Some(tree_oid.trim().to_owned()))
    }

    /// Move the seed's prebuilt index into the Slot's new Git directory and mark the Slot
    /// as a btrfs subvolume.
    fn adopt_seed_index(&self, root: &Path, tree_oid: &str) -> Result<()> {
        use crate::btrfs_snapshot::{SEED_INDEX_FILE, SEED_READY_MARKER, SLOT_BTRFS_MARKER};
        // The index was refreshed in the seed subvolume. A snapshot keeps each file's size
        // and mtime but is a different device, which a Git built with `USE_STDEV` would
        // otherwise read as every file having changed.
        git(root, &["config", "--local", "core.checkStat", "minimal"])?;
        fs::rename(root.join(SEED_INDEX_FILE), root.join(".git/index"))?;
        fs::remove_file(root.join(SEED_READY_MARKER))?;
        fs::write(root.join(SLOT_BTRFS_MARKER), format!("{tree_oid}\n"))?;
        Ok(())
    }

    fn prepare(
        &self,
        root: &Path,
        view: &VirtualView<'_>,
        opts: &MountOpts,
        index: usize,
        expected: &mut BTreeMap<String, Entry>,
    ) -> Result<()> {
        let source = |rel: &str| {
            expected.contains_key(rel)
                || Path::new(rel)
                    .ancestors()
                    .skip(1)
                    .any(|p| expected.contains_key(p.to_str().unwrap()))
                || expected
                    .range(format!("{rel}/")..)
                    .next()
                    .is_some_and(|(p, _)| p.starts_with(&format!("{rel}/")))
        };
        let mut extras = BTreeMap::new();
        let touched = view.touched_paths().into_iter().collect();
        let sync = if self.purpose == Use::Diagnostic && opts.sync_files.is_empty() {
            Vec::new()
        } else {
            self.native.sync_paths(&opts.sync_files, &touched)
        };
        let mut overrides = BTreeSet::new();
        for path in sync {
            // Explicit live Slot overlays belong to the owner. They never
            // override a Delta edit or deletion, or a diagnostic input.
            if self.purpose == Use::Lease
                && !opts.sync_files.is_empty()
                && !touched.contains(&path)
                && matches!(expected.get(&path), Some(Entry::File { .. }))
                && self.native.repo_root.join(&path).is_file()
            {
                overrides.insert(path.clone());
                extras.insert(path.clone(), self.native.repo_root.join(path));
                continue;
            }
            if !source(&path) && self.native.repo_root.join(&path).is_file() {
                extras.insert(path.clone(), self.native.repo_root.join(path));
            }
        }
        if let Some(art) = &opts.artifact_overlay_dir {
            for entry in WalkDir::new(art) {
                let entry = entry.map_err(std::io::Error::from)?;
                if !entry.file_type().is_file() {
                    continue;
                }
                let Some(path) = entry.path().strip_prefix(art).unwrap().to_str() else {
                    continue;
                };
                if !source(path) {
                    extras
                        .entry(path.to_owned())
                        .or_insert_with(|| entry.into_path());
                }
            }
        }
        let rendered = opts.virtual_env_file.clone().or_else(|| {
            vepo_core::VepoConfig::render_env_map(
                &opts.env_templates,
                index,
                opts.delta_name.as_deref().unwrap_or("delta"),
            )
        });
        let env_free = !source(".env");
        crate::python_venv::isolate_slot_venvs_filtered(&self.native.repo_root, root, source)?;
        let mut auxiliary = BTreeMap::new();
        for (path, from) in extras {
            let dst = destination(root, &path)?;
            let bytes = fs::read(from)?;
            if overrides.contains(&path) {
                fs::remove_file(&dst)?;
            }
            let leaf = Leaf::File(bytes, false);
            crate::reconcile::native::create(&leaf, &dst, false)?;
            auxiliary.insert(path, leaf.entry());
        }
        if let Some(rendered) = rendered.filter(|_| env_free) {
            let path = root.join(".env");
            let merged = if auxiliary.contains_key(".env") {
                merge_env_content(&fs::read_to_string(&path)?, &rendered)
            } else {
                rendered
            };
            fs::write(path, &merged)?;
            auxiliary.insert(
                ".env".into(),
                Leaf::File(merged.into_bytes(), false).entry(),
            );
        }
        if self.purpose == Use::Diagnostic {
            let _ = self.auxiliary.set(auxiliary.clone());
        }
        if self.purpose == Use::Lease
            && matches!(
                root.join(crate::btrfs_snapshot::SLOT_BTRFS_MARKER).symlink_metadata(),
                Err(e) if e.kind() == std::io::ErrorKind::NotFound
            )
        {
            // Fresh read-tree indexes have no stats. Live capture deliberately
            // disables Git's optional locks, so it cannot amortize a refresh.
            // Before running dependency scripts or exposing the lease, hash
            // projected bytes against the private index, never host stats.
            // Leave pre-refreshed btrfs seeds and live indexes alone.
            let mut excluded = touched;
            excluded.extend(auxiliary.keys().cloned());
            excluded.insert(".env".into());
            excluded.extend(
                expected
                    .keys()
                    .filter(|p| crate::local_files::unwatched_output(p))
                    .cloned(),
            );
            crate::index_stat_sync::sync_slot_index_stats(root, None, &excluded);
        }
        expected.extend(auxiliary);
        let mut deps = opts.clone();
        // Even a diagnostic child can write packages. Never use a host-linked
        // pnpm projection as a substitute for an owned dependency directory.
        deps.writable_deps = true;
        deps.install_diverged_deps = opts.install_diverged_deps || !opts.writable_deps;
        let target = match self.purpose {
            Use::Build => crate::cargo_target::cargo_target_slot_dir(&self.native.repo_root, index),
            Use::Diagnostic => self.root.join("CARGO_TARGET_DIR"),
            Use::Lease => {
                fs::create_dir(root.join(".git/vepo-cache"))?;
                root.join(".git/vepo-cache/cargo")
            }
        };
        let lifetime = match self.purpose {
            Use::Build | Use::Diagnostic => ModuleLifetime::Disposable,
            Use::Lease => ModuleLifetime::Reusable,
        };
        let scan = match self.purpose {
            Use::Diagnostic => WorkspaceScan::FreshDiagnostic(expected),
            Use::Build | Use::Lease => WorkspaceScan::Discover,
        };
        with_dep_progress(deps.startup_progress_path.as_deref(), || {
            self.native
                .prepare_modules(root, view, &deps, scan, Some(&target), lifetime)
        })?;
        Ok(())
    }
}

impl MacWarmSkeletonProjector {
    /// Preserve the numbered lock and journal layout. Never adopt an existing
    /// directory, even if its previous daemon reported a successful close.
    pub fn mount_fresh_lease(
        &self,
        store: &VepoStore,
        delta: &Delta,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout> {
        if delta.has_conflicts() || !is_full_git_oid(&delta.base.git_oid) {
            return Err(ProjectError::Backend(
                "Slot needs a resolved Git candidate".into(),
            ));
        }
        Self::check_external_deps(view)?;
        self.prepare_pool()?;
        for index in 0..64 {
            let root = self.pool_root.join(format!("slot-{index}"));
            let lock = Arc::new(
                OpenOptions::new()
                    .create(true)
                    .read(true)
                    .write(true)
                    .truncate(false)
                    .open(root.with_extension("lock"))?,
            );
            if !try_flock_exclusive(&lock) || root.try_exists()? || !slot_available(&root) {
                continue;
            }
            // Opt-in btrfs fast path: start from a snapshot of the read-only seed for this
            // base tree instead of an empty directory. Source-only projects only.
            let seeded = crate::btrfs_snapshot::is_enabled()
                && crate::btrfs_snapshot::is_source_only_eligible(&self.repo_root, view, opts)
                && crate::btrfs_snapshot::snapshot_seed_for_lease(
                    &self.repo_root,
                    &self.pool_root,
                    &root,
                    &delta.base.git_oid,
                );
            if !seeded {
                fs::create_dir(&root)?;
            }
            let job = Job {
                native: self,
                store,
                delta,
                root: &root,
                auxiliary: Default::default(),
                purpose: Use::Lease,
            };
            let result = (|| {
                fs::write(root.join(".vepo-slot-dirty"), b"lease")?;
                let checkout = job.install(
                    root.clone(),
                    index,
                    lock.clone(),
                    view,
                    opts,
                    Instant::now(),
                )?;
                fs::write(root.join(".vepo-skeleton-ready"), &delta.base.git_oid)?;
                Ok(checkout)
            })();
            if result.is_err() {
                // No client has been given this path yet.
                if seeded {
                    crate::btrfs_snapshot::remove_subvolume(&root)?;
                } else {
                    remove_dir_all_one_fs(&root)?;
                }
            }
            return result;
        }
        Err(ProjectError::Backend(
            "no vacant Slot in pool. Inspect held directories before freeing space".into(),
        ))
    }
}

impl Job<'_> {
    fn install(
        &self,
        root: PathBuf,
        index: usize,
        lock: Arc<File>,
        view: &VirtualView<'_>,
        opts: &MountOpts,
        start: Instant,
    ) -> Result<MountedCheckout> {
        // A warm seed can contain another Delta's dep-info. Take the
        // snapshot before writing this job's sources, never afterwards.
        if self.purpose == Use::Build {
            self.native.seed_cargo_target_dir(index);
        }
        let mut expected = self.project(&root, opts)?;
        self.prepare(&root, view, opts, index, &mut expected)?;
        if self.purpose == Use::Lease {
            pool::verify(&root, &expected)?;
            expected.clear();
        }
        Ok(MountedCheckout {
            mount_path: root,
            canonical_path: self.native.repo_root.clone(),
            applied_paths: view.touched_paths(),
            deleted_paths: Vec::new(),
            pre_snapshot: expected,
            upper_dir: None,
            work_dir: None,
            cold_ms: 0,
            mount_ms: start.elapsed().as_millis(),
            warmth: vepo_core::events::RunWarmth::Cold,
            slot_index: index,
            readonly_slot: false,
            slot_lock: Some(lock),
            captured_changed_paths: Default::default(),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
            no_sandbox: opts.no_sandbox,
            direct_seatbelt: opts.direct_seatbelt,
        })
    }
}

impl Projector for Job<'_> {
    fn run_context(&self) -> vepo_core::events::RunContext {
        use vepo_core::events::RunContext;
        match self.purpose {
            Use::Build => RunContext::PrivateBuild,
            Use::Diagnostic => RunContext::PrivateDiagnostic,
            Use::Lease => RunContext::Projected,
        }
    }

    fn execution_site(&self) -> crate::execution::ExecutionSite {
        crate::execution::ExecutionSite::NativeDirectory
    }

    fn mount(&self, view: &VirtualView<'_>, opts: &MountOpts) -> Result<MountedCheckout> {
        let start = Instant::now();
        MacWarmSkeletonProjector::check_external_deps(view)?;
        let (index, _, lock) = self.native.acquire_slot(&Default::default())?;
        let root = self.root.join("tree");
        fs::create_dir(&root)?;
        self.install(root, index, lock, view, opts, start)
    }

    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        env: &BTreeMap<String, String>,
        readonly: &[String],
    ) -> Result<ExecReport> {
        // After setup, services and hooks, in the actual native command directory.
        let mut actual = MacWarmSkeletonProjector::snapshot_source_tree(&checkout.mount_path)?;
        for (path, expected) in &checkout.pre_snapshot {
            let found = match actual.remove(path) {
                Some(entry) => entry,
                None => working(&checkout.mount_path, path)?,
            };
            if found != *expected {
                return Err(ProjectError::Backend(format!(
                    "SOURCE_MISMATCH after setup: {path}"
                )));
            }
        }
        if self.purpose == Use::Diagnostic {
            if let Some(path) = actual.keys().next() {
                return Err(ProjectError::Backend(format!(
                    "SOURCE_MISMATCH unexpected file after setup: {path}"
                )));
            }
        }
        self.native.exec(checkout, program, args, env, readonly)
    }

    fn use_host_port_overrides(&self) -> bool {
        // Diagnostics must discover configuration in the projected tree. A
        // host COMPOSE_FILE would redirect the check to a different revision.
        // Slot identity, port offset and explicit service bindings still apply.
        self.purpose != Use::Diagnostic
    }

    fn auxiliary_files(&self) -> Option<&BTreeMap<String, Entry>> {
        self.auxiliary.get()
    }

    fn inputs_changed(&self, checkout: &MountedCheckout) -> Result<Option<bool>> {
        if self.purpose != Use::Diagnostic {
            return Ok(None);
        }
        let changed = std::sync::atomic::AtomicBool::new(false);
        let entries: Vec<(&String, &Entry)> = checkout.pre_snapshot.iter().collect();
        let batch = (entries.len() / rayon::current_num_threads() / 4).clamp(1, 32);
        entries.par_chunks(batch).try_for_each(|chunk| {
            if changed.load(std::sync::atomic::Ordering::Relaxed) {
                return Ok(());
            }
            if inputs_changed_chunk(&checkout.mount_path, chunk)? {
                changed.store(true, std::sync::atomic::Ordering::Relaxed);
            }
            Ok::<(), ProjectError>(())
        })?;
        Ok(Some(changed.load(std::sync::atomic::Ordering::Relaxed)))
    }

    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet> {
        self.native.capture_writes(checkout)
    }

    fn unmount(&self, checkout: MountedCheckout) -> Result<()> {
        drop(checkout.slot_lock);
        #[cfg(target_os = "macos")]
        if self.purpose == Use::Diagnostic {
            unlink_dense_inputs(self.root, &checkout.pre_snapshot);
        }
        // The owning TempDir is closed by run_private_checkout on every path.
        Ok(())
    }
}

// Overlap APFS unlinks in directories with many sibling inputs. This is
// optional work. TempDir::close still removes every remaining entry and
// reports cleanup failures, including any that prevented this first pass.
#[cfg(target_os = "macos")]
fn unlink_dense_inputs(root: &Path, inputs: &BTreeMap<String, Entry>) {
    use std::ffi::{CString, OsStr};
    use std::os::fd::AsRawFd;
    use std::os::unix::fs::{MetadataExt, OpenOptionsExt};

    const MIN_FILES: usize = 256;
    if inputs.len() < MIN_FILES {
        return;
    }
    let Ok(owner) = OpenOptions::new()
        .read(true)
        .custom_flags(libc::O_DIRECTORY | libc::O_NOFOLLOW)
        .open(root)
    else {
        return;
    };
    let Ok(meta) = owner.metadata() else { return };
    let open_parent = |path: &str| -> Option<File> {
        let mut dir = owner.try_clone().ok()?;
        for part in std::iter::once("tree").chain(path.split_terminator('/')) {
            dir = File::from(crate::open_dir_nofollow(dir.as_raw_fd(), OsStr::new(part))?);
            if dir.metadata().ok()?.dev() != meta.dev() {
                return None;
            }
        }
        Some(dir)
    };
    let paths: Vec<_> = inputs
        .iter()
        .filter_map(|(path, entry)| {
            (!matches!(entry, Entry::Absent) && !path.starts_with('/')).then_some(path)
        })
        .map(|path| path.rsplit_once('/').unwrap_or(("", path.as_str())))
        .collect();
    for group in paths.chunk_by(|a, b| a.0 == b.0) {
        if group.len() < MIN_FILES {
            continue;
        }
        // The job could have replaced even tree itself. Resolve every
        // component relative to a pinned directory without following links.
        let Some(dir) = open_parent(group[0].0) else {
            continue;
        };
        group.par_chunks(group.len().div_ceil(4)).for_each(|chunk| {
            for &(_, name) in chunk {
                let Ok(leaf) = CString::new(name) else {
                    continue;
                };
                // SAFETY: dir lives through the joined tasks. The final
                // component is NUL-terminated and unlinkat never follows it.
                unsafe {
                    libc::unlinkat(dir.as_raw_fd(), leaf.as_ptr(), 0);
                }
            }
        });
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::os::unix::fs::{symlink, PermissionsExt};

    #[cfg(target_os = "macos")]
    #[test]
    fn dense_cleanup_never_follows_replaced_directories_or_leaves() {
        let job = tempfile::tempdir().unwrap();
        let outside = tempfile::tempdir().unwrap();
        let sentinel = outside.path().join("0");
        fs::write(&sentinel, b"keep").unwrap();
        let tree = job.path().join("tree");
        fs::create_dir_all(tree.join("files")).unwrap();
        symlink(outside.path(), tree.join("link")).unwrap();
        symlink(&sentinel, tree.join("files/0")).unwrap();
        fs::write(tree.join("files/1"), b"temporary").unwrap();
        let mut inputs = BTreeMap::new();
        for i in 0..256 {
            for parent in ["files", "link"] {
                inputs.insert(
                    format!("{parent}/{i}"),
                    Entry::File {
                        content: blake3::hash(b"temporary"),
                        executable: false,
                    },
                );
            }
        }
        unlink_dense_inputs(job.path(), &inputs);
        assert!(tree.join("files/0").symlink_metadata().is_err());
        assert!(!tree.join("files/1").exists());
        // The optimization only removes known inputs. Teardown also owns
        // arbitrary extra files, and a job may have replaced the entire tree.
        let generated = tree.join("files/generated");
        fs::write(&generated, b"output").unwrap();
        unlink_dense_inputs(job.path(), &inputs);
        assert_eq!(fs::read(&generated).unwrap(), b"output");
        fs::rename(&tree, job.path().join("old-tree")).unwrap();
        fs::create_dir(outside.path().join("files")).unwrap();
        let external = outside.path().join("files/1");
        fs::write(&external, b"outside").unwrap();
        symlink(outside.path(), &tree).unwrap();
        unlink_dense_inputs(job.path(), &inputs);
        job.close().unwrap();
        assert_eq!(fs::read(external).unwrap(), b"outside");
        assert_eq!(fs::read(sentinel).unwrap(), b"keep");
    }

    /// A private base cache for one test. The machine-wide `~/.cache/vepo/private-bases` is
    /// shared with real runs, and every Seatbelt profile vepo builds denies writes to it, so
    /// a test that populated it could not run inside a sandboxed command such as `vepo check`.
    struct TestBaseCache(tempfile::TempDir);

    impl TestBaseCache {
        fn new() -> Self {
            let dir = tempfile::Builder::new()
                .prefix("vepo-test-private-bases-")
                .tempdir()
                .unwrap();
            TEST_BASE_CACHE_HOME.with(|home| *home.borrow_mut() = Some(dir.path().to_path_buf()));
            Self(dir)
        }
    }

    impl Drop for TestBaseCache {
        fn drop(&mut self) {
            TEST_BASE_CACHE_HOME.with(|home| *home.borrow_mut() = None);
            let _ = remove_dir_all_one_fs(self.0.path());
        }
    }

    #[test]
    fn fresh_diagnostic_skips_only_a_known_package_free_tree() {
        let host = Path::new("host");
        let tree = Path::new("job");
        let roots = |scan: WorkspaceScan<'_>| scan.refresh_roots(host, tree).collect::<Vec<_>>();
        let mut entries =
            BTreeMap::from([("app/main.ts".to_owned(), Leaf::File(vec![], false).entry())]);
        assert_eq!(roots(WorkspaceScan::FreshDiagnostic(&entries)), [host]);
        assert_eq!(roots(WorkspaceScan::Discover), [host, tree]);
        for (path, entry) in [
            (
                "app/node_modules/pkg/file",
                Leaf::File(vec![], false).entry(),
            ),
            (
                "app/node_modules",
                Leaf::Link(b"elsewhere".to_vec()).entry(),
            ),
            ("nested/app/node_modules/removed", Entry::Absent),
        ] {
            entries.insert(path.into(), entry);
            assert_eq!(
                roots(WorkspaceScan::FreshDiagnostic(&entries)),
                [host, tree]
            );
            entries.remove(path);
        }
    }

    #[test]
    fn disposable_jobs_own_packages_without_reuse_manifests() {
        let _cache = TestBaseCache::new();
        let repo = tempfile::tempdir().unwrap();
        let repo = repo.path();
        git(repo, &["init", "-b", "main"]).unwrap();
        fs::write(repo.join("package.json"), "{}").unwrap();
        git(repo, &["add", "-f", "package.json"]).unwrap();
        git(
            repo,
            &[
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.com",
                "commit",
                "-m",
                "base",
            ],
        )
        .unwrap();
        let head = String::from_utf8(git(repo, &["rev-parse", "HEAD"]).unwrap()).unwrap();
        let store = VepoStore::init(repo).unwrap();
        let delta = Delta::new(
            vec![],
            vepo_core::BaseRef {
                git_oid: head.trim().into(),
                repo_root: repo.display().to_string(),
            },
            vec![],
            vec![],
            vepo_core::Provenance::new("test", "disposable packages"),
        );
        let native = MacWarmSkeletonProjector::new(repo, head.trim());
        let view = VirtualView::new(repo, &delta.ops, store.cas());
        let opts = MountOpts::default();
        let prepare = |purpose, tree: &Path| {
            let job = Job {
                native: &native,
                delta: &delta,
                store: &store,
                root: tree,
                purpose,
                auxiliary: Default::default(),
            };
            let mut expected = job.project(tree, &opts)?;
            job.prepare(tree, &view, &opts, 0, &mut expected)
        };

        let installs = ["node_modules", "app/node_modules"];
        for rel in installs {
            let src = repo.join(rel);
            fs::create_dir_all(src.join("pkg")).unwrap();
            fs::write(src.join("pkg/index.js"), "host").unwrap();
            symlink(src.join("pkg"), src.join("alias")).unwrap();
        }
        for purpose in [Use::Diagnostic, Use::Build, Use::Lease] {
            let tree = tempfile::tempdir().unwrap();
            prepare(purpose, tree.path()).unwrap();
            for rel in installs {
                let dst = tree.path().join(rel);
                assert_eq!(
                    dst.join(WRITABLE_MANIFEST).try_exists().unwrap(),
                    purpose == Use::Lease
                );
                let file = dst.join("alias/index.js");
                assert_eq!(
                    fs::canonicalize(&file).unwrap(),
                    fs::canonicalize(dst.join("pkg/index.js")).unwrap()
                );
                fs::write(file, "private").unwrap();
                assert_eq!(
                    fs::read_to_string(repo.join(rel).join("pkg/index.js")).unwrap(),
                    "host"
                );
            }
        }

        // Group write permission does not grant the owner write access.
        // A direct absolute link still needs to be replaced in the copy.
        let locked = repo.join("node_modules/locked");
        fs::create_dir(&locked).unwrap();
        symlink(repo.join("node_modules/pkg/index.js"), locked.join("alias")).unwrap();
        fs::set_permissions(&locked, fs::Permissions::from_mode(0o575)).unwrap();
        let tree = tempfile::tempdir().unwrap();
        let result = prepare(Use::Diagnostic, tree.path());
        fs::set_permissions(&locked, fs::Permissions::from_mode(0o755)).unwrap();
        result.unwrap();
        let modules = tree.path().join("node_modules");
        assert_eq!(
            fs::canonicalize(modules.join("locked/alias")).unwrap(),
            fs::canonicalize(modules.join("pkg/index.js")).unwrap()
        );

        // Bind at a short path to respect Unix socket path limits.
        let _socket = std::os::unix::net::UnixListener::bind(repo.join("s")).unwrap();
        let deep = repo.join("node_modules/@scope/lib/nested");
        fs::create_dir_all(&deep).unwrap();
        fs::rename(repo.join("s"), deep.join("socket")).unwrap();
        for purpose in [Use::Diagnostic, Use::Build] {
            let tree = tempfile::tempdir().unwrap();
            let error = prepare(purpose, tree.path()).unwrap_err();
            assert!(
                error.to_string().contains("unsupported package entry"),
                "{error}"
            );
        }
    }

    #[test]
    fn fresh_lease_hydrates_only_verified_untouched_entries() {
        // Isolate Git settings without mutating process-wide state while
        // other tests run. Check both hydration and conservative fallback.
        const CHILD: &str = "VEPO_TEST_LEASE_HYDRATION";
        let Ok(mode) = std::env::var(CHILD) else {
            for (mode, config) in [
                ("raw", ""),
                ("autocrlf", "[core]\n    autocrlf = input\n"),
                ("attributes", "[core]\n    attributesFile = /dev/null\n"),
            ] {
                let home = tempfile::tempdir().unwrap();
                let global = home.path().join("gitconfig");
                fs::write(&global, config).unwrap();
                let status = std::process::Command::new(std::env::current_exe().unwrap())
                    .arg("fresh_lease_hydrates_only_verified_untouched_entries")
                    .env(CHILD, mode)
                    .env_remove("VEPO_TEST_COPY_GATE")
                    .env("GIT_CONFIG_NOSYSTEM", "1")
                    .env("GIT_ATTR_NOSYSTEM", "1")
                    .env("GIT_CONFIG_GLOBAL", global)
                    .env("XDG_CONFIG_HOME", home.path())
                    .env_remove("GIT_CONFIG")
                    .env_remove("GIT_CONFIG_COUNT")
                    .env_remove("GIT_CONFIG_PARAMETERS")
                    .status()
                    .unwrap();
                assert!(status.success(), "lease hydration with {mode}");
            }
            return;
        };
        let _base_cache = TestBaseCache::new();
        let tmp = tempfile::TempDir::new().unwrap();
        let repo = tmp.path().join("repo");
        let tree = tmp.path().join("tree");
        fs::create_dir_all(repo.join("target")).unwrap();
        fs::create_dir(&tree).unwrap();
        for path in ["keep.txt", "edit.txt", "overlay.txt", "target/tracked.txt"] {
            fs::write(repo.join(path), b"base").unwrap();
        }
        // Large enough for direct projection in a one-shot job. A macOS
        // lease should still clone the verified base and retain its mtimes.
        for i in 0..2 * GitInventory::BATCH {
            fs::write(repo.join(format!("sibling-{i}")), b"sibling").unwrap();
        }
        git(&repo, &["init", "-b", "main"]).unwrap();
        git(&repo, &["add", "-f", "."]).unwrap();
        git(
            &repo,
            &[
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.com",
                "commit",
                "-m",
                "base",
            ],
        )
        .unwrap();
        let head = String::from_utf8(git(&repo, &["rev-parse", "HEAD"]).unwrap()).unwrap();
        let head = head.trim();
        let store = VepoStore::init(&repo).unwrap();
        let blob = store.cas().put(b"edit").unwrap();
        let delta = Delta::new(
            vec![],
            vepo_core::BaseRef {
                git_oid: head.into(),
                repo_root: repo.display().to_string(),
            },
            ["edit.txt", "added.txt"]
                .into_iter()
                .map(|path| vepo_core::DeltaOp {
                    path: path.into(),
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".into(),
                    op: vepo_core::OpKind::PutBlob {
                        blob: blob.clone(),
                        executable: false,
                        base_hash: None,
                    },
                })
                .collect(),
            vec![],
            vepo_core::Provenance::new("test", "lease stats"),
        );
        let native = MacWarmSkeletonProjector::new(&repo, head);
        let job = Job {
            native: &native,
            delta: &delta,
            store: &store,
            root: tmp.path(),
            purpose: Use::Lease,
            auxiliary: Default::default(),
        };
        // Even a byte-identical local overlay must remain excluded.
        let opts = MountOpts {
            sync_files: vec!["overlay.txt".into()],
            ..Default::default()
        };
        #[cfg(target_os = "macos")]
        {
            // Populate the cache, then corrupt only its index. The manifest
            // and cached worktree remain valid, so this is still a cache hit.
            let cold = tmp.path().join("cold");
            fs::create_dir(&cold).unwrap();
            job.project(&cold, &opts).unwrap();
            let cached = base_cache_root(&native.repo_hash)
                .join(head)
                .join("tree/keep.txt");
            let stamp = std::time::SystemTime::now() - std::time::Duration::from_secs(120);
            fs::File::open(&cached)
                .unwrap()
                .set_modified(stamp)
                .unwrap();
            let cached_index = base_cache_root(&native.repo_hash)
                .join(head)
                .join("tree/.git/index");
            fs::OpenOptions::new()
                .write(true)
                .open(cached_index)
                .unwrap()
                .set_len(1)
                .unwrap();
        }
        let mut expected = job.project(&tree, &opts).unwrap();
        #[cfg(target_os = "macos")]
        assert_eq!(
            tree.join("keep.txt")
                .metadata()
                .unwrap()
                .modified()
                .unwrap(),
            base_cache_root(&native.repo_hash)
                .join(head)
                .join("tree/keep.txt")
                .metadata()
                .unwrap()
                .modified()
                .unwrap()
        );
        let view = VirtualView::new(&repo, &delta.ops, store.cas());
        job.prepare(&tree, &view, &opts, 0, &mut expected).unwrap();

        let index_path = tree.join(".git/index");
        let index = gix::index::File::at(
            &index_path,
            gix::hash::Kind::Sha1,
            false,
            Default::default(),
        )
        .unwrap();
        let entry = |path: &str| {
            index
                .entries()
                .iter()
                .find(|e| e.path(&index) == path.as_bytes())
                .unwrap()
        };
        assert_eq!(
            entry("keep.txt").stat.size,
            if mode == "raw" { 4 } else { 0 }
        );
        for path in ["edit.txt", "overlay.txt", "target/tracked.txt"] {
            assert_eq!(entry(path).stat.size, 0, "{path}");
        }
        assert!(entry("added.txt")
            .flags
            .contains(gix::index::entry::Flags::INTENT_TO_ADD));
        let before = fs::read(&index_path).unwrap();
        let status = || {
            git(
                &tree,
                &[
                    "--no-optional-locks",
                    "status",
                    "--porcelain",
                    "--",
                    "keep.txt",
                    "edit.txt",
                    "added.txt",
                ],
            )
            .unwrap()
        };
        for _ in 0..2 {
            assert_eq!(status(), b" A added.txt\n M edit.txt\n");
        }
        fs::write(tree.join("keep.txt"), b"next").unwrap();
        assert_eq!(status(), b" A added.txt\n M edit.txt\n M keep.txt\n");
        assert_eq!(fs::read(index_path).unwrap(), before);
    }

    #[test]
    fn private_cow_base_cache_preserves_modes_symlinks_deletes_and_isolation() {
        assert_private_projection(0);
    }

    #[test]
    fn direct_projection_preserves_modes_symlinks_deletes_and_isolation() {
        assert_private_projection(4 * GitInventory::BATCH);
    }

    fn assert_private_projection(extra: usize) {
        let _base_cache = TestBaseCache::new();
        let tmp = tempfile::TempDir::new().unwrap();
        let repo = tmp.path().join("repo");
        fs::create_dir_all(repo.join("dir")).unwrap();
        for i in 0..extra {
            fs::write(repo.join(format!("source-{i}")), i.to_string()).unwrap();
        }
        fs::write(repo.join("keep.txt"), b"base-keep\n").unwrap();
        fs::write(repo.join("edit.txt"), b"base-edit\n").unwrap();
        fs::write(repo.join("delete.txt"), b"base-delete\n").unwrap();
        fs::write(repo.join("dir/nested.txt"), b"base-nested\n").unwrap();
        fs::write(repo.join("run.sh"), b"#!/bin/sh\necho ok\n").unwrap();
        fs::set_permissions(repo.join("run.sh"), fs::Permissions::from_mode(0o755)).unwrap();
        symlink("nonexistent-target", repo.join("dangling.lnk")).unwrap();

        let run_git = |args: &[&str]| {
            let out = crate::slot_head::git_command()
                .current_dir(&repo)
                .env("GIT_AUTHOR_NAME", "Test")
                .env("GIT_AUTHOR_EMAIL", "test@example.com")
                .env("GIT_COMMITTER_NAME", "Test")
                .env("GIT_COMMITTER_EMAIL", "test@example.com")
                .args(args)
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "git {:?} failed: {}",
                args,
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).trim().to_string()
        };
        run_git(&["init", "-b", "main"]);
        run_git(&["add", "."]);
        run_git(&["commit", "-m", "init"]);
        let head = run_git(&["rev-parse", "HEAD"]);

        let store = VepoStore::init(&repo).unwrap();
        let edited_blob = store.cas().put(b"delta-edit\n").unwrap();
        let added_blob = store.cas().put(b"delta-added\n").unwrap();
        let replaced_dir_blob = store.cas().put(b"dir-now-file\n").unwrap();

        let put_op = |path: &str, blob: vepo_core::BlobId, executable: bool| vepo_core::DeltaOp {
            path: path.to_string(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".to_string(),
            op: vepo_core::OpKind::PutBlob {
                blob,
                executable,
                base_hash: None,
            },
        };
        let del_op = |path: &str| vepo_core::DeltaOp {
            path: path.to_string(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".to_string(),
            op: vepo_core::OpKind::DeleteFile,
        };
        let delta = Delta::new(
            vec![],
            vepo_core::BaseRef {
                git_oid: head.clone(),
                repo_root: repo.display().to_string(),
            },
            vec![
                put_op("edit.txt", edited_blob, false),
                del_op("delete.txt"),
                del_op("dir/nested.txt"),
                put_op("dir", replaced_dir_blob, false),
                put_op("new/added.txt", added_blob, true),
            ],
            vec![],
            vepo_core::Provenance::new("test", "private cow cache"),
        );

        let native = MacWarmSkeletonProjector::new(&repo, &head);
        let opts = MountOpts::default();

        // Both projections must use the pinned source even after the owner edits it.
        for i in 0..extra {
            fs::write(repo.join(format!("source-{i}")), "unsaved").unwrap();
        }
        for round in 0..2 {
            let job_dir = tempfile::Builder::new()
                .prefix("vepo-test-job-")
                .tempdir()
                .unwrap();
            let tree = job_dir.path().join("tree");
            fs::create_dir(&tree).unwrap();
            let job = Job {
                native: &native,
                delta: &delta,
                store: &store,
                root: job_dir.path(),
                purpose: Use::Build,
                auxiliary: Default::default(),
            };
            let expected = if extra == 0 {
                job.project(&tree, &opts).unwrap()
            } else {
                let git_repo = gix::open_opts(&repo, gix::open::Options::isolated()).unwrap();
                let base = Base::open(&git_repo, &head, store.cas()).unwrap();
                job.project_parallel(&tree, &git_repo, &base, &opts)
                    .unwrap()
                    .expect("direct projection")
            };
            if extra != 0 {
                assert!(!base_cache_root(&native.repo_hash).join(&head).exists());
            }
            for i in 0..extra {
                let path = format!("source-{i}");
                let bytes = i.to_string().into_bytes();
                assert_eq!(fs::read(tree.join(&path)).unwrap(), bytes);
                assert_eq!(expected[&path], Leaf::File(bytes, false).entry());
            }
            assert_eq!(fs::read(tree.join("keep.txt")).unwrap(), b"base-keep\n");
            assert_eq!(fs::read(tree.join("edit.txt")).unwrap(), b"delta-edit\n");
            assert!(!tree.join("delete.txt").exists());
            assert_eq!(fs::read(tree.join("dir")).unwrap(), b"dir-now-file\n");
            assert_eq!(
                fs::read(tree.join("new/added.txt")).unwrap(),
                b"delta-added\n"
            );
            assert_ne!(
                fs::symlink_metadata(tree.join("run.sh"))
                    .unwrap()
                    .permissions()
                    .mode()
                    & 0o111,
                0,
                "round {round}: run.sh must stay executable"
            );
            assert_ne!(
                fs::symlink_metadata(tree.join("new/added.txt"))
                    .unwrap()
                    .permissions()
                    .mode()
                    & 0o111,
                0,
                "round {round}: new/added.txt must be executable"
            );
            assert_eq!(
                fs::read_link(tree.join("dangling.lnk")).unwrap(),
                PathBuf::from("nonexistent-target"),
                "round {round}: dangling symlink must be preserved without following"
            );
            assert_eq!(expected.get("delete.txt"), Some(&Entry::Absent));
            assert_eq!(expected.get("dir/nested.txt"), Some(&Entry::Absent));

            // Mutating a cloned file in round 0 must NEVER affect the cache or round 1.
            fs::write(tree.join("keep.txt"), b"mutated-in-job\n").unwrap();
        }

        // Clean up our test repo cache entry.
        let _ = remove_dir_all_one_fs(&base_cache_root(&native.repo_hash));
    }

    #[cfg(target_os = "macos")]
    fn assert_private_base_matches_commit(tamper: impl FnOnce(&Path, &mut BaseCacheManifest)) {
        let _base_cache = TestBaseCache::new();
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path();
        git(repo, &["init", "-b", "main"]).unwrap();
        fs::write(repo.join("source.txt"), b"original").unwrap();
        fs::write(repo.join("other.txt"), b"unchanged").unwrap();
        git(repo, &["add", "-f", "source.txt", "other.txt"]).unwrap();
        git(
            repo,
            &[
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.com",
                "commit",
                "-m",
                "base",
            ],
        )
        .unwrap();
        let head = String::from_utf8(git(repo, &["rev-parse", "HEAD"]).unwrap()).unwrap();
        let head = head.trim();
        let store = VepoStore::init(repo).unwrap();
        let delta = Delta::new(
            vec![],
            vepo_core::BaseRef {
                git_oid: head.to_owned(),
                repo_root: repo.display().to_string(),
            },
            vec![],
            vec![],
            vepo_core::Provenance::new("test", "source integrity"),
        );
        let native = MacWarmSkeletonProjector::new(repo, head);
        let project = || {
            let tree = tempfile::tempdir().unwrap();
            let job = Job {
                native: &native,
                delta: &delta,
                store: &store,
                root: tree.path(),
                purpose: Use::Diagnostic,
                auxiliary: Default::default(),
            };
            let entries = job.project(tree.path(), &MountOpts::default()).unwrap();
            for path in ["source.txt", "other.txt"] {
                let committed = git(repo, &["show", &format!("{head}:{path}")]).unwrap();
                assert_eq!(
                    fs::read(tree.path().join(path)).unwrap(),
                    committed,
                    "{path}"
                );
                assert_eq!(
                    entries.get(path),
                    Some(&Leaf::File(committed, false).entry())
                );
            }
        };
        project();
        // The workspace and the cache are both mutable. Only the pinned Git
        // tree is authoritative, even when cached bytes agree with the manifest.
        fs::write(repo.join("source.txt"), b"uncommitted").unwrap();
        let cache = base_cache_root(&native.repo_hash).join(head);
        let path = cache.join("manifest.json");
        let mut manifest: BaseCacheManifest =
            serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
        tamper(&cache.join("tree"), &mut manifest);
        fs::write(path, serde_json::to_vec(&manifest).unwrap()).unwrap();
        project();
    }

    #[cfg(target_os = "macos")]
    #[test]
    fn private_cow_base_cache_restores_omitted_source() {
        assert_private_base_matches_commit(|_, manifest| {
            assert!(manifest.entries.remove("source.txt").is_some());
        });
    }

    #[cfg(target_os = "macos")]
    #[test]
    fn private_cow_base_cache_restores_source_before_setup() {
        assert_private_base_matches_commit(|tree, _| {
            fs::write(tree.join("source.txt"), b"outdated").unwrap();
        });
    }

    #[cfg(target_os = "macos")]
    #[test]
    fn private_cow_base_cache_restores_consistently_altered_source() {
        assert_private_base_matches_commit(|tree, manifest| {
            fs::write(tree.join("source.txt"), b"modified").unwrap();
            *manifest.entries.get_mut("source.txt").unwrap() = working(tree, "source.txt").unwrap();
        });
    }

    #[test]
    fn private_cow_base_cache_heals_stale_or_corrupt_cache_dir() {
        let _base_cache = TestBaseCache::new();
        let tmp = tempfile::TempDir::new().unwrap();
        let repo = tmp.path().join("repo");
        fs::create_dir_all(&repo).unwrap();
        fs::write(repo.join("hello.txt"), b"hello-world\n").unwrap();

        let run_git = |args: &[&str]| {
            let out = crate::slot_head::git_command()
                .current_dir(&repo)
                .env("GIT_AUTHOR_NAME", "Test")
                .env("GIT_AUTHOR_EMAIL", "test@example.com")
                .env("GIT_COMMITTER_NAME", "Test")
                .env("GIT_COMMITTER_EMAIL", "test@example.com")
                .args(args)
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "git {:?} failed: {}",
                args,
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).trim().to_string()
        };
        run_git(&["init", "-b", "main"]);
        run_git(&["add", "."]);
        run_git(&["commit", "-m", "init"]);
        let head = run_git(&["rev-parse", "HEAD"]);

        let store = VepoStore::init(&repo).unwrap();
        let delta = Delta::new(
            vec![],
            vepo_core::BaseRef {
                git_oid: head.clone(),
                repo_root: repo.display().to_string(),
            },
            vec![],
            vec![],
            vepo_core::Provenance::new("test", "heal stale cache"),
        );

        let native = MacWarmSkeletonProjector::new(&repo, &head);
        let cache_dir = base_cache_root(&native.repo_hash).join(&head);
        fs::create_dir_all(cache_dir.join("tree")).unwrap();
        fs::write(cache_dir.join("manifest.json"), b"{corrupt-json").unwrap();
        fs::write(cache_dir.join("tree/bogus.txt"), b"stale\n").unwrap();

        let job_dir = tempfile::Builder::new()
            .prefix("vepo-test-heal-")
            .tempdir()
            .unwrap();
        let tree = job_dir.path().join("tree");
        fs::create_dir(&tree).unwrap();
        let job = Job {
            native: &native,
            delta: &delta,
            store: &store,
            root: job_dir.path(),
            purpose: Use::Build,
            auxiliary: Default::default(),
        };
        let expected = job.project(&tree, &MountOpts::default()).unwrap();

        assert_eq!(fs::read(tree.join("hello.txt")).unwrap(), b"hello-world\n");
        assert!(!tree.join("bogus.txt").exists());
        assert!(expected.contains_key("hello.txt"));

        #[cfg(target_os = "macos")]
        {
            let objects_dir = repo
                .join(".git/objects")
                .canonicalize()
                .unwrap()
                .display()
                .to_string();
            let healed = try_load_base_manifest(&cache_dir, &head, &objects_dir)
                .expect("stale cache_dir must self-heal into a valid manifest");
            assert_eq!(healed.oid, head);
            assert!(!cache_dir.join("tree/bogus.txt").exists());
        }

        let _ = remove_dir_all_one_fs(&base_cache_root(&native.repo_hash));
    }

    #[test]
    fn private_cow_base_cache_rejects_and_heals_corrupted_git_head() {
        let _base_cache = TestBaseCache::new();
        let tmp = tempfile::TempDir::new().unwrap();
        let repo = tmp.path().join("repo");
        fs::create_dir_all(&repo).unwrap();
        fs::write(repo.join("hello.txt"), b"hello-world\n").unwrap();

        let run_git = |args: &[&str]| {
            let out = crate::slot_head::git_command()
                .current_dir(&repo)
                .env("GIT_AUTHOR_NAME", "Test")
                .env("GIT_AUTHOR_EMAIL", "test@example.com")
                .env("GIT_COMMITTER_NAME", "Test")
                .env("GIT_COMMITTER_EMAIL", "test@example.com")
                .args(args)
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "git {:?} failed: {}",
                args,
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).trim().to_string()
        };
        run_git(&["init", "-b", "main"]);
        run_git(&["add", "."]);
        run_git(&["commit", "-m", "init"]);
        let head = run_git(&["rev-parse", "HEAD"]);

        let store = VepoStore::init(&repo).unwrap();
        let delta = Delta::new(
            vec![],
            vepo_core::BaseRef {
                git_oid: head.clone(),
                repo_root: repo.display().to_string(),
            },
            vec![],
            vec![],
            vepo_core::Provenance::new("test", "heal corrupt git HEAD"),
        );

        let native = MacWarmSkeletonProjector::new(&repo, &head);
        #[cfg(target_os = "macos")]
        let cache_dir = base_cache_root(&native.repo_hash).join(&head);
        let objects_dir = repo
            .join(".git/objects")
            .canonicalize()
            .unwrap()
            .display()
            .to_string();

        // Populate a valid base cache first.
        let job_dir1 = tempfile::Builder::new()
            .prefix("vepo-test-head1-")
            .tempdir()
            .unwrap();
        let tree1 = job_dir1.path().join("tree");
        fs::create_dir(&tree1).unwrap();
        let job1 = Job {
            native: &native,
            delta: &delta,
            store: &store,
            root: job_dir1.path(),
            purpose: Use::Build,
            auxiliary: Default::default(),
        };
        job1.project(&tree1, &MountOpts::default()).unwrap();

        #[cfg(target_os = "macos")]
        {
            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_some(),
                "fresh base cache must validate"
            );

            // Corrupt cached .git/HEAD and verify try_load_base_manifest rejects it.
            fs::write(
                cache_dir.join("tree/.git/HEAD"),
                b"ref: refs/heads/corrupt\n",
            )
            .unwrap();
            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_none(),
                "corrupted .git/HEAD must be rejected"
            );

            // Also verify corrupted alternates is rejected.
            fs::write(cache_dir.join("tree/.git/HEAD"), format!("{head}\n")).unwrap();
            fs::write(
                cache_dir.join("tree/.git/objects/info/alternates"),
                b"/nonexistent/objects\n",
            )
            .unwrap();
            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_none(),
                "corrupted .git/objects/info/alternates must be rejected"
            );

            // Leave .git/HEAD corrupted for the next projection to self-heal.
            fs::write(
                cache_dir.join("tree/.git/HEAD"),
                b"0000000000000000000000000000000000000000\n",
            )
            .unwrap();
        }

        let job_dir2 = tempfile::Builder::new()
            .prefix("vepo-test-head2-")
            .tempdir()
            .unwrap();
        let tree2 = job_dir2.path().join("tree");
        fs::create_dir(&tree2).unwrap();
        let job2 = Job {
            native: &native,
            delta: &delta,
            store: &store,
            root: job_dir2.path(),
            purpose: Use::Build,
            auxiliary: Default::default(),
        };
        job2.project(&tree2, &MountOpts::default()).unwrap();

        assert_eq!(
            fs::read_to_string(tree2.join(".git/HEAD")).unwrap(),
            format!("{head}\n")
        );
        assert_eq!(
            fs::read_to_string(tree2.join(".git/objects/info/alternates")).unwrap(),
            format!("{objects_dir}\n")
        );
        let resolved = String::from_utf8(git(&tree2, &["rev-parse", "HEAD"]).unwrap()).unwrap();
        assert_eq!(resolved.trim(), head);

        #[cfg(target_os = "macos")]
        {
            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_some(),
                "corrupted base cache must be healed after projection"
            );
            assert_eq!(
                fs::read_to_string(cache_dir.join("tree/.git/HEAD")).unwrap(),
                format!("{head}\n")
            );
        }

        let _ = remove_dir_all_one_fs(&base_cache_root(&native.repo_hash));
    }

    #[test]
    fn private_base_cache_blocks_seatbelt_writes_git_config_injection_and_manifest_traversal() {
        let _base_cache = TestBaseCache::new();
        let tmp = tempfile::TempDir::new().unwrap();
        let repo = tmp.path().join("repo");
        fs::create_dir_all(&repo).unwrap();
        fs::write(repo.join("hello.txt"), b"hello-world\n").unwrap();

        let run_git = |args: &[&str]| {
            let out = crate::slot_head::git_command()
                .current_dir(&repo)
                .env("GIT_AUTHOR_NAME", "Test")
                .env("GIT_AUTHOR_EMAIL", "test@example.com")
                .env("GIT_COMMITTER_NAME", "Test")
                .env("GIT_COMMITTER_EMAIL", "test@example.com")
                .args(args)
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "git {:?} failed: {}",
                args,
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).trim().to_string()
        };
        run_git(&["init", "-b", "main"]);
        run_git(&["add", "."]);
        run_git(&["commit", "-m", "init"]);
        let head = run_git(&["rev-parse", "HEAD"]);

        let store = VepoStore::init(&repo).unwrap();
        let delta = Delta::new(
            vec![],
            vepo_core::BaseRef {
                git_oid: head.clone(),
                repo_root: repo.display().to_string(),
            },
            vec![],
            vec![],
            vepo_core::Provenance::new("test", "private base cache hardening"),
        );

        let native = MacWarmSkeletonProjector::new(&repo, &head);
        // 1. Seatbelt profile MUST deny file-write* to private-bases.
        let job_dir1 = tempfile::Builder::new()
            .prefix("vepo-test-sec1-")
            .tempdir()
            .unwrap();
        let tree1 = job_dir1.path().join("tree");
        fs::create_dir(&tree1).unwrap();
        let profile = crate::build_macos_seatbelt_profile(&repo, &tree1, &[], false).unwrap();
        let expected_deny = format!(
            "(deny file-write* (subpath \"{}\"))",
            crate::escape_sbpl_path(&crate::cache_prune::vepo_cache_home().join("private-bases"))
        );
        assert!(
            profile.contains(&expected_deny),
            "Seatbelt profile must deny writes to private-bases ({expected_deny}), got:\n{profile}"
        );

        // Populate a valid base cache first.
        let job1 = Job {
            native: &native,
            delta: &delta,
            store: &store,
            root: job_dir1.path(),
            purpose: Use::Build,
            auxiliary: Default::default(),
        };
        job1.project(&tree1, &MountOpts::default()).unwrap();

        #[cfg(target_os = "macos")]
        {
            let cache_dir = base_cache_root(&native.repo_hash).join(&head);
            let objects_dir = repo
                .join(".git/objects")
                .canonicalize()
                .unwrap()
                .display()
                .to_string();

            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_some(),
                "fresh base cache must validate"
            );

            // 2. Planting tree/.git/config MUST be rejected by try_load_base_manifest
            // and healed on next projection without cloning config.
            fs::write(
                cache_dir.join("tree/.git/config"),
                b"[core]\n\tfsmonitor = /bin/echo pwned\n",
            )
            .unwrap();
            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_none(),
                "planted .git/config must be rejected"
            );
            let job_dir2 = tempfile::Builder::new()
                .prefix("vepo-test-sec2-")
                .tempdir()
                .unwrap();
            let tree2 = job_dir2.path().join("tree");
            fs::create_dir(&tree2).unwrap();
            let job2 = Job {
                native: &native,
                delta: &delta,
                store: &store,
                root: job_dir2.path(),
                purpose: Use::Build,
                auxiliary: Default::default(),
            };
            job2.project(&tree2, &MountOpts::default()).unwrap();
            assert!(
                !tree2.join(".git/config").exists(),
                "planted .git/config must never be cloned into job tree"
            );
            assert!(
                !cache_dir.join("tree/.git/config").exists(),
                "planted .git/config must be healed out of cache_dir"
            );
            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_some(),
                "cache_dir must be valid after healing planted .git/config"
            );

            // 3. Inserting "../escaped.txt" in manifest.json MUST be rejected and never write
            // outside job_dir/tree.
            let mut manifest = try_load_base_manifest(&cache_dir, &head, &objects_dir).unwrap();
            let sample_entry = *manifest.entries.values().next().unwrap();
            manifest
                .entries
                .insert("../escaped.txt".to_string(), sample_entry);
            fs::write(cache_dir.join("escaped.txt"), b"escaped-payload\n").unwrap();
            fs::write(
                cache_dir.join("manifest.json"),
                serde_json::to_vec(&manifest).unwrap(),
            )
            .unwrap();
            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_none(),
                "manifest with path traversal key must be rejected"
            );

            let job_dir3 = tempfile::Builder::new()
                .prefix("vepo-test-sec3-")
                .tempdir()
                .unwrap();
            let tree3 = job_dir3.path().join("tree");
            fs::create_dir(&tree3).unwrap();
            let job3 = Job {
                native: &native,
                delta: &delta,
                store: &store,
                root: job_dir3.path(),
                purpose: Use::Build,
                auxiliary: Default::default(),
            };
            job3.project(&tree3, &MountOpts::default()).unwrap();
            assert!(
                !job_dir3.path().join("escaped.txt").exists(),
                "manifest traversal must never write outside job_dir/tree"
            );
            assert!(
                try_load_base_manifest(&cache_dir, &head, &objects_dir).is_some(),
                "tampered manifest must be healed after projection"
            );
        }

        let _ = remove_dir_all_one_fs(&base_cache_root(&native.repo_hash));
    }
}

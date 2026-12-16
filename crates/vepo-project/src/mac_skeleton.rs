use crate::{
    ExecReport, MountOpts, MountedCheckout, ProjectError, Projector, RawWrite, RawWriteSet,
    SplitPlaneClassifier,
};
use rayon::prelude::*;
use std::collections::{BTreeMap, BTreeSet};
use std::fs::{self, File, OpenOptions};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::Arc;
use std::time::Instant;
use vepo_core::validate_rel_path;
use vepo_direct::VirtualView;
use walkdir::WalkDir;

#[cfg(target_os = "macos")]
fn apfs_clonefile(src: &Path, dst: &Path) -> std::io::Result<()> {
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

/// Linux: try a copy-on-write reflink (`FICLONE`, supported by btrfs, XFS with reflink=1, bcachefs
/// and overlay-backed copies of those), then fall back to a regular copy (ext4, tmpfs, ...).
#[cfg(target_os = "linux")]
fn apfs_clonefile(src: &Path, dst: &Path) -> std::io::Result<()> {
    use std::os::unix::io::AsRawFd;
    const FICLONE: libc::c_ulong = 0x4004_9409;
    let meta = fs::symlink_metadata(src)?;
    if meta.file_type().is_file() {
        let src_f = File::open(src)?;
        let dst_f = fs::OpenOptions::new()
            .write(true)
            .create(true)
            .truncate(true)
            .open(dst)?;
        let rc = unsafe { libc::ioctl(dst_f.as_raw_fd(), FICLONE as _, src_f.as_raw_fd()) };
        if rc == 0 {
            fs::set_permissions(dst, meta.permissions())?;
            return Ok(());
        }
        drop(dst_f);
        let _ = fs::remove_file(dst);
    }
    fs::copy(src, dst)?;
    Ok(())
}

/// Clone `src` to `dst` keeping the source modification time, as APFS `clonefile(2)` does.
///
/// Used only when building a Slot from the host tree: the copy then looks exactly as old as the
/// host file (so build tools see consistent mtimes) and the Slot index stat entries recorded for
/// it are not "racy" (newer than the index) on Git builds that compare whole seconds. Other
/// callers (restores, overlays, sync files) keep `apfs_clonefile`'s fresh mtime so build tools
/// never see a rewritten file as older than its outputs.
#[cfg(target_os = "linux")]
fn clone_file_preserving_mtime(src: &Path, dst: &Path) -> std::io::Result<()> {
    let src_mtime = fs::symlink_metadata(src)?.modified().ok();
    apfs_clonefile(src, dst)?;
    if let Some(mtime) = src_mtime {
        let _ = fs::OpenOptions::new()
            .write(true)
            .open(dst)
            .and_then(|f| f.set_modified(mtime));
    }
    Ok(())
}

#[cfg(not(target_os = "linux"))]
fn clone_file_preserving_mtime(src: &Path, dst: &Path) -> std::io::Result<()> {
    apfs_clonefile(src, dst)
}

#[cfg(not(any(target_os = "macos", target_os = "linux")))]
fn apfs_clonefile(src: &Path, dst: &Path) -> std::io::Result<()> {
    fs::copy(src, dst)?;
    Ok(())
}

#[cfg(unix)]
fn try_flock_exclusive(file: &File) -> bool {
    use std::os::unix::io::AsRawFd;
    unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) == 0 }
}

#[cfg(not(unix))]
fn try_flock_exclusive(_file: &File) -> bool {
    true
}

#[cfg(target_os = "macos")]
fn try_flock_shared(file: &File) -> bool {
    use std::os::unix::io::AsRawFd;
    unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_SH | libc::LOCK_NB) == 0 }
}

/// Native macOS Virtual Checkout Projector with a **`flock`-leased Warm Skeleton Pool**:
/// - Pool lives under `<repo>/.vepo/skeletons/<base_oid>/slot-{0,1,2,...}`
/// - Concurrent runs lease disjoint slots via `flock(LOCK_EX | LOCK_NB)`
/// - Crash-dirty guard (`.vepo-slot-dirty`) forces clean rebuild if a prior run crashed
/// - ALWAYS snapshots and reverts all command writes on unmount (even under `--no-capture` / `vepo verify`)
/// - Strictly validates all paths before touching the filesystem
/// - Enforces kernel-level host write safety via macOS Seatbelt (`sandbox-exec`)
pub struct MacWarmSkeletonProjector {
    repo_root: PathBuf,
    base_oid: String,
    repo_hash: String,
    pool_root: PathBuf,
}

/// The overlay policy belongs to the installed Slot. Retain it across a
/// daemon crash even if the host configuration changes before recovery.
#[derive(Clone, Debug, Default, serde::Serialize, serde::Deserialize)]
pub struct SlotOverlays {
    defaults: Vec<String>,
    patterns: Vec<String>,
}

impl SlotOverlays {
    pub fn matches(&self, path: &str) -> bool {
        self.defaults.iter().any(|p| p == path)
            || self
                .patterns
                .iter()
                .any(|p| glob_match(p.trim().trim_start_matches("./"), path))
    }
}

impl MacWarmSkeletonProjector {
    pub fn new(repo_root: impl AsRef<Path>, base_oid: &str) -> Self {
        let repo_root = fs::canonicalize(repo_root.as_ref())
            .unwrap_or_else(|_| repo_root.as_ref().to_path_buf());
        // Store materialized skeletons OUT-OF-TREE in a single repo-wide pool
        // (`~/.vepo/<repo>/slot-N`, falling back to `~/.vepo/<repo>-<hash4>/slot-N` on name
        // collision) so advancing HEAD rolls slots forward incrementally instead of rebuilding
        // all files per commit!
        let mut h: u64 = 0xcbf29ce484222325;
        for b in repo_root.to_string_lossy().as_bytes() {
            h ^= *b as u64;
            h = h.wrapping_mul(0x100000001b3);
        }
        let repo_hash = format!("{h:016x}");
        let pool_root = if let Some(dir) = std::env::var_os("VEPO_SKELETON_DIR") {
            Self::resolve_pool_root_in(&PathBuf::from(dir), &repo_root, &repo_hash)
        } else if let Some(home) = std::env::var_os("HOME") {
            let home = PathBuf::from(home);
            Self::resolve_pool_root_for_home(&home, &repo_root, &repo_hash)
        } else {
            let fallback = std::env::temp_dir().join(Self::default_temp_skeleton_dir_name());
            Self::resolve_pool_root_in(&fallback, &repo_root, &repo_hash)
        };
        Self {
            repo_root,
            base_oid: base_oid.to_string(),
            repo_hash,
            pool_root,
        }
    }

    fn default_temp_skeleton_dir_name() -> &'static str {
        #[cfg(target_os = "macos")]
        {
            "vepo-skeletons.noindex"
        }
        #[cfg(not(target_os = "macos"))]
        {
            "vepo-skeletons"
        }
    }

    fn resolve_pool_root_for_home(home: &Path, repo_root: &Path, repo_hash: &str) -> PathBuf {
        #[cfg(target_os = "macos")]
        {
            // On macOS, place Slot pools under `~/.vepo/slots.noindex` so Spotlight skips
            // indexing newly projected worktrees without requiring sudo. If a legacy
            // `~/.vepo/<repo>` pool already has an active lease (flock held), keep using
            // that legacy pool so nothing in use moves under a running lease.
            let legacy_base = home.join(".vepo");
            let legacy_pool = Self::resolve_pool_root_in(&legacy_base, repo_root, repo_hash);
            if legacy_pool.is_dir() && crate::is_skeleton_pool_busy(&legacy_pool) {
                let marker_matches = fs::read_to_string(legacy_pool.join(".vepo-repo-root"))
                    .ok()
                    .map(|raw| {
                        let t = raw.trim();
                        !t.is_empty()
                            && fs::canonicalize(t).unwrap_or_else(|_| PathBuf::from(t)) == repo_root
                    })
                    .unwrap_or(false);
                if marker_matches {
                    return legacy_pool;
                }
            }
            let noindex_base = legacy_base.join("slots.noindex");
            Self::resolve_pool_root_in(&noindex_base, repo_root, repo_hash)
        }
        #[cfg(not(target_os = "macos"))]
        {
            let base = home.join(".vepo");
            Self::resolve_pool_root_in(&base, repo_root, repo_hash)
        }
    }

    fn resolve_pool_root_in(cache_base: &Path, repo_root: &Path, repo_hash: &str) -> PathBuf {
        let repo_slug: String = repo_root
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or("repo")
            .chars()
            .map(|c| {
                if c.is_ascii_alphanumeric() || c == '-' || c == '_' {
                    c
                } else {
                    '-'
                }
            })
            .collect();
        let repo_slug = repo_slug.trim_matches('-');
        if repo_slug.is_empty() {
            return cache_base.join(repo_hash);
        }
        let primary = cache_base.join(repo_slug);
        let marker = primary.join(".vepo-repo-root");
        let collides = if let Ok(raw) = fs::read_to_string(&marker) {
            let trimmed = raw.trim();
            if trimmed.is_empty() {
                false
            } else {
                let existing = fs::canonicalize(trimmed).unwrap_or_else(|_| PathBuf::from(trimmed));
                existing != repo_root
            }
        } else {
            false
        };
        if collides {
            cache_base.join(format!("{repo_slug}-{}", &repo_hash[..4]))
        } else {
            primary
        }
    }

    pub(crate) fn repo_root(&self) -> &Path {
        &self.repo_root
    }

    pub fn pool_path(&self) -> &Path {
        &self.pool_root
    }

    /// Take back the original, still-dirty lease after an interrupted native
    /// transition. Never warm, clean, reseed or allocate a substitute Slot.
    #[cfg(unix)]
    pub fn reopen_transition(
        &self,
        intent: &crate::reconcile::native::Intent,
        opts: &MountOpts,
        applied_paths: Vec<String>,
    ) -> Result<MountedCheckout, ProjectError> {
        let index = intent.slot_index;
        // The primary pool name can become free while this process is
        // down. The previous lease may live in a collision-suffixed pool
        // or a Mac legacy pool. Reopen its exact path and validate the
        // owning repository as well as the device/inode recorded in intent.
        let pool = intent
            .slot
            .parent()
            .ok_or_else(|| ProjectError::Backend("invalid recovery pool".into()))?;
        let mut allowed = pool.parent() == self.pool_root.parent();
        if cfg!(target_os = "macos") && std::env::var_os("VEPO_SKELETON_DIR").is_none() {
            if let Some(home) = std::env::var_os("HOME") {
                let legacy = PathBuf::from(home).join(".vepo");
                allowed |= pool.parent() == Some(&legacy)
                    || pool.parent() == Some(&legacy.join("slots.noindex"));
            }
        }
        let path = pool.join(format!("slot-{index}"));
        if !allowed
            || index >= 64
            || intent.slot != path
            || intent.base != self.base_oid
            || !pool.symlink_metadata()?.is_dir()
            || fs::canonicalize(fs::read_to_string(pool.join(".vepo-repo-root"))?.trim())?
                != self.repo_root
        {
            return Err(ProjectError::Backend(format!(
                "pending transition belongs to a different Slot at {}",
                intent.slot.display()
            )));
        }
        let lock = OpenOptions::new()
            .read(true)
            .write(true)
            .open(pool.join(format!("slot-{index}.lock")))?;
        // The lease socket can close before process teardown releases flock.
        // Never substitute another Slot, or continue without its exclusive lock.
        let until = std::time::Instant::now() + std::time::Duration::from_millis(500);
        while !try_flock_exclusive(&lock) {
            let err = std::io::Error::last_os_error();
            if err.kind() != std::io::ErrorKind::WouldBlock || std::time::Instant::now() >= until {
                return Err(ProjectError::Backend(format!(
                    "cannot lock recovering Slot {}: {err}",
                    path.display()
                )));
            }
            std::thread::sleep(std::time::Duration::from_millis(5));
        }
        if !path.join(".vepo-slot-dirty").symlink_metadata()?.is_file()
            || path.join(".vepo-slot-quarantined").try_exists()?
        {
            return Err(ProjectError::Backend(format!(
                "cannot recover Slot {}",
                path.display()
            )));
        }
        Ok(MountedCheckout {
            mount_path: path,
            canonical_path: self.repo_root.clone(),
            applied_paths,
            deleted_paths: Vec::new(),
            pre_snapshot: BTreeMap::new(),
            upper_dir: None,
            work_dir: None,
            cold_ms: 0,
            mount_ms: 0,
            warmth: vepo_core::events::RunWarmth::Unknown,
            slot_index: index,
            readonly_slot: false,
            slot_lock: Some(Arc::new(lock)),
            captured_changed_paths: Default::default(),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
            no_sandbox: opts.no_sandbox,
            direct_seatbelt: opts.direct_seatbelt,
        })
    }

    fn sync_paths(
        &self,
        patterns: &[String],
        delta_touched: &std::collections::HashSet<String>,
    ) -> Vec<String> {
        if !patterns.is_empty() {
            resolve_sync_file_paths(&self.repo_root, patterns)
        } else {
            let use_git = self.base_oid.len() == 40;
            discover_default_sync_files(&self.repo_root)
                .into_iter()
                .filter(|rel| {
                    if delta_touched.contains(rel) {
                        return false;
                    }
                    if use_git
                        && vepo_direct::read_file_from_git_oid(&self.repo_root, &self.base_oid, rel)
                            .ok()
                            .flatten()
                            .is_some()
                    {
                        return false;
                    }
                    true
                })
                .collect()
        }
    }

    /// Keep the same ownership set for mount, incoming sync and checkpoint.
    pub fn protected_sync_paths(&self, patterns: &[String], touched: &[String]) -> SlotOverlays {
        SlotOverlays {
            defaults: if patterns.is_empty() {
                self.sync_paths(patterns, &touched.iter().cloned().collect())
            } else {
                Vec::new()
            },
            patterns: patterns.to_vec(),
        }
    }

    // Hash the same inputs, in the same order, on every projection path.
    // Lockfiles are opaque bytes (notably Bun's binary bun.lockb).
    fn dep_key(mut read: impl FnMut(&str) -> Option<Vec<u8>>) -> Option<String> {
        let mut hash = blake3::Hasher::new();
        let mut any = false;
        for path in [
            "pnpm-lock.yaml",
            "package-lock.json",
            "npm-shrinkwrap.json",
            "yarn.lock",
            "bun.lock",
            "bun.lockb",
            "package.json",
            "pnpm-workspace.yaml",
            ".yarnrc.yml",
            "bunfig.toml",
        ] {
            if let Some(bytes) = read(path) {
                any = true;
                let data = if path == "pnpm-lock.yaml" {
                    pnpm_main_lock_document(&bytes)
                } else {
                    &bytes
                };
                hash.update(path.as_bytes());
                hash.update(&(data.len() as u64).to_le_bytes());
                hash.update(data);
            }
        }
        any.then(|| hash.finalize().to_hex().to_string()[..24].to_string())
    }

    pub fn compute_dep_env_key_from_view(view: &VirtualView<'_>) -> Option<String> {
        Self::dep_key(|path| view.read_file(path).ok().flatten().map(|(bytes, _)| bytes))
    }

    pub fn compute_dep_inputs_key_from_host_files(repo_root: &Path) -> Option<String> {
        Self::dep_key(|path| fs::read(repo_root.join(path)).ok())
    }

    pub fn compute_dep_env_key_from_host(repo_root: &Path) -> Option<String> {
        let installed = repo_root.join("node_modules/.pnpm/lock.yaml");
        let pnpm = repo_root.join("pnpm-lock.yaml").is_file();
        if pnpm && repo_root.join("node_modules").is_dir() && !installed.is_file() {
            return None;
        }
        Self::dep_key(|path| {
            if pnpm && path == "pnpm-lock.yaml" && installed.is_file() {
                fs::read(&installed).ok()
            } else {
                fs::read(repo_root.join(path)).ok()
            }
        })
    }

    fn has_missing_workspace_node_modules(slot_dir: &Path) -> bool {
        let ws_path = slot_dir.join("pnpm-workspace.yaml");
        let Ok(raw_yaml) = fs::read_to_string(&ws_path) else {
            return false;
        };
        let (includes, excludes) = parse_pnpm_workspace_patterns(&raw_yaml);
        if includes.is_empty() {
            return false;
        }
        const SKIP: &[&str] = &[
            ".git",
            ".vepo",
            "node_modules",
            "target",
            "dist",
            ".build",
            ".next",
            ".turbo",
            "venv",
            ".venv",
            ".pnpm-store",
            ".worktrees",
        ];
        let mut it = WalkDir::new(slot_dir).max_depth(6).into_iter();
        while let Some(Ok(entry)) = it.next() {
            let p = entry.path();
            if p == slot_dir || !entry.file_type().is_dir() {
                continue;
            }
            let name = entry.file_name().to_string_lossy();
            if SKIP.contains(&name.as_ref()) {
                it.skip_current_dir();
                continue;
            }
            let Ok(rel) = p.strip_prefix(slot_dir) else {
                continue;
            };
            let rel_posix = rel.to_string_lossy().replace('\\', "/");
            if includes.iter().any(|pat| glob_match(pat, &rel_posix))
                && !excludes.iter().any(|pat| glob_match(pat, &rel_posix))
                && p.join("package.json").is_file()
                && !p.join("node_modules").exists()
                && Self::pkg_declares_deps(&p.join("package.json"))
            {
                return true;
            }
        }
        false
    }

    fn pkg_declares_deps(pkg_json: &Path) -> bool {
        let Ok(raw) = fs::read_to_string(pkg_json) else {
            return false;
        };
        let Ok(val) = serde_json::from_str::<serde_json::Value>(&raw) else {
            return false;
        };
        let has_obj = |k: &str| {
            val.get(k)
                .and_then(|v| v.as_object())
                .map(|o| !o.is_empty())
                .unwrap_or(false)
        };
        has_obj("dependencies") || has_obj("devDependencies")
    }

    fn dep_cache_dir(&self, dep_key: &str) -> PathBuf {
        let repo_hash = &self.repo_hash;
        let base = crate::cache_prune::dep_envs_base();
        base.join(repo_hash).join(dep_key)
    }

    /// Check dependency environments which a JS lockfile hash cannot describe.
    /// Compare actual input bytes so a different Git base is covered too.
    pub fn check_external_deps(view: &VirtualView<'_>) -> Result<(), ProjectError> {
        let root = view.repo_root();
        let changed = |path: &str| -> Result<bool, ProjectError> {
            let disk = match fs::read(root.join(path)) {
                Ok(bytes) => Some(bytes),
                Err(e) if e.kind() == std::io::ErrorKind::NotFound => None,
                Err(e) => return Err(e.into()),
            };
            Ok(view.read_file(path)?.map(|v| v.0) != disk)
        };
        if root.join(".venv").is_dir()
            || root.join("venv").is_dir()
            || std::env::var_os("VIRTUAL_ENV").is_some()
        {
            for path in [
                "uv.lock",
                "poetry.lock",
                "pyproject.toml",
                "requirements.txt",
            ] {
                if changed(path)? {
                    return Err(ProjectError::Backend(format!(
                        "{path} differs from the host. Vepo cannot reuse its Python environment safely. Use a separate Git worktree and install the Delta dependencies there."
                    )));
                }
            }
        }
        let touched = view.touched_paths();
        for path in ["Gemfile.lock", "Gemfile", "Cargo.lock", "Cargo.toml"] {
            if (root.join(path).is_file() || touched.iter().any(|p| p == path)) && changed(path)? {
                let advice = if path.starts_with("Cargo") {
                    "use cargo --locked with a private target directory"
                } else {
                    "use bundle exec with a private bundle"
                };
                eprintln!("[vepo deps] {path} differs from the host. Vepo does not provision this dependency environment. For reproducible tests, {advice}.");
                break;
            }
        }
        for path in touched {
            if (path.ends_with("/package.json")
                || path.ends_with(".patch")
                || path.ends_with(".pnp.cjs"))
                && changed(&path)?
            {
                eprintln!("[vepo deps] Workspace, patch or PnP inputs changed. Root lockfile isolation alone cannot verify the installed packages. Check the workspace install before trusting test results.");
                break;
            }
        }
        Ok(())
    }

    /// Returns `true` if `self.base_oid` tracks at least one path at or beneath `rel`.
    fn has_tracked_under(&self, rel: &Path) -> bool {
        if self.base_oid.len() != 40 {
            return false;
        }
        let rel_posix = rel.to_string_lossy().replace('\\', "/");
        if let Some(tracked) =
            vepo_direct::has_tracked_entry_in_git_oid(&self.repo_root, &self.base_oid, &rel_posix)
        {
            return tracked;
        }
        crate::slot_head::git_command()
            .arg("-C")
            .arg(&self.repo_root)
            .args(["ls-tree", "--name-only", &self.base_oid, "--", &rel_posix])
            .output()
            .ok()
            .filter(|o| o.status.success())
            .is_none_or(|o| !o.stdout.is_empty())
    }

    /// Single-pass depth-3 directory scan of `root` using `fs::read_dir` + `d_type`
    /// to collect both `dist/` directories and nested `node_modules/` directories
    /// without stat'ing regular files or walking the host tree twice per mount.
    fn scan_host_depth3_dirs(root: &Path) -> (Vec<PathBuf>, BTreeSet<PathBuf>) {
        fn visit(
            dir: &Path,
            rel_prefix: &Path,
            depth: usize,
            dists: &mut Vec<PathBuf>,
            nested_nm: &mut BTreeSet<PathBuf>,
        ) {
            if depth > 3 {
                return;
            }
            let Ok(rd) = fs::read_dir(dir) else {
                return;
            };
            for entry in rd.flatten() {
                let Ok(ft) = entry.file_type() else {
                    continue;
                };
                if !ft.is_dir() && !ft.is_symlink() {
                    continue;
                }
                let name = entry.file_name();
                let name_str = name.to_string_lossy();
                if name_str == "node_modules" {
                    let rel = rel_prefix.join(&name);
                    if rel != Path::new("node_modules") {
                        nested_nm.insert(rel);
                    }
                    continue;
                }
                if !ft.is_dir() {
                    continue;
                }
                if matches!(
                    name_str.as_ref(),
                    ".git"
                        | ".vepo"
                        | ".worktrees"
                        | ".pnpm-store"
                        | ".venv"
                        | "venv"
                        | "target"
                        | ".build"
                        | ".next"
                        | ".turbo"
                        | "DerivedData"
                ) {
                    continue;
                }
                let rel = rel_prefix.join(&name);
                if name_str == "dist" {
                    dists.push(rel);
                    continue;
                }
                if depth < 3 {
                    visit(&entry.path(), &rel, depth + 1, dists, nested_nm);
                }
            }
        }
        let mut dists = Vec::new();
        let mut nested_nm = BTreeSet::new();
        visit(root, Path::new(""), 1, &mut dists, &mut nested_nm);
        (dists, nested_nm)
    }

    // Guarantee `slot_dir/node_modules` matches the Delta's declared dependency identity (`dep_env_key`).
    pub fn sync_slot_deps(
        &self,
        slot_dir: &Path,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<(), ProjectError> {
        // Cover discovery, removal and copying as well as the package manager.
        // Dropping the sender wakes the reporter on every return path.
        with_dep_progress(opts.startup_progress_path.as_deref(), || {
            self.prepare_modules(slot_dir, view, opts, None)
        })
    }

    fn sync_slot_deps_with_host_scan(
        &self,
        slot_dir: &Path,
        view: &VirtualView<'_>,
        opts: &MountOpts,
        host_nested_nm: Option<&BTreeSet<PathBuf>>,
    ) -> Result<(), ProjectError> {
        with_dep_progress(opts.startup_progress_path.as_deref(), || {
            self.prepare_modules(slot_dir, view, opts, host_nested_nm)
        })
    }

    fn prepare_modules(
        &self,
        slot_dir: &Path,
        view: &VirtualView<'_>,
        opts: &MountOpts,
        pre_scanned_host_nm: Option<&BTreeSet<PathBuf>>,
    ) -> Result<(), ProjectError> {
        let host_nm = self.repo_root.join("node_modules");
        let slot_nm = slot_dir.join("node_modules");
        let dep_marker = slot_dir.join(".vepo-slot-dep-key");
        let prev_key = fs::read_to_string(&dep_marker)
            .ok()
            .map(|s| s.trim().to_owned());
        let was_writable = prev_key.as_deref() == Some("writable");
        let key = Self::compute_dep_env_key_from_view(view);
        let host_inputs = Self::compute_dep_inputs_key_from_host_files(&self.repo_root);
        let changed = key != host_inputs;
        let installing = changed && (!opts.writable_deps || opts.install_diverged_deps);
        let touched = view.touched_paths();
        let owned = |rel: &Path| {
            !touched.iter().any(|p| Path::new(p).starts_with(rel)) && !self.has_tracked_under(rel)
        };

        // Discover at the same depth as the cold projection. Scan both sides
        // so a package removed from the host cannot survive in a reused Slot.
        let mut workspaces = BTreeSet::new();
        let (includes, excludes) = workspace_patterns(slot_dir);
        let workspace_project = !includes.is_empty();
        let refresh_nested =
            opts.writable_deps || was_writable || (installing && workspace_project);
        // On an ordinary read-only reuse, keep the shallow warm repair for
        // dependencies installed since this Slot was first materialized.
        if !refresh_nested {
            if let Some(scanned) = pre_scanned_host_nm {
                workspaces.extend(scanned.iter().cloned());
            } else {
                let (_, scanned) = Self::scan_host_depth3_dirs(&self.repo_root);
                workspaces.extend(scanned);
            }
        } else {
            for root in [self.repo_root.as_path(), slot_dir] {
                let mut it = WalkDir::new(root).min_depth(1).into_iter();
                while let Some(entry) = it.next() {
                    // A build on the host may delete files while we walk.
                    let entry = match entry {
                        Ok(entry) => entry,
                        Err(e)
                            if e.io_error()
                                .is_some_and(|e| e.kind() == std::io::ErrorKind::NotFound) =>
                        {
                            continue
                        }
                        Err(e) => return Err(std::io::Error::from(e).into()),
                    };
                    let name = entry.file_name();
                    let rel = entry.path().strip_prefix(root).expect("walked below root");
                    if name == "node_modules" {
                        if entry.file_type().is_dir() {
                            it.skip_current_dir();
                        }
                        if rel != Path::new("node_modules") {
                            workspaces.insert(rel.to_owned());
                        }
                    } else if entry.file_type().is_dir()
                        && matches!(
                            name.to_str(),
                            Some(
                                ".git"
                                    | ".vepo"
                                    | ".worktrees"
                                    | ".pnpm-store"
                                    | ".venv"
                                    | "venv"
                                    | "target"
                                    | ".build"
                                    | ".next"
                                    | ".turbo"
                                    | "DerivedData"
                            )
                        )
                    {
                        it.skip_current_dir();
                    }
                }
            }
        }
        let has_nested = !workspaces.is_empty();
        for rel in workspaces {
            let src = self.repo_root.join(&rel);
            let dst = slot_dir.join(&rel);
            if !owned(&rel)
                || rel
                    .ancestors()
                    .skip(1)
                    .any(|p| slot_dir.join(p).is_symlink() || self.repo_root.join(p).is_symlink())
            {
                continue;
            }
            let parent = rel
                .parent()
                .unwrap_or(Path::new(""))
                .to_string_lossy()
                .replace('\\', "/");
            let member = includes.iter().any(|pat| glob_match(pat, &parent))
                && !excludes.iter().any(|pat| glob_match(pat, &parent));
            if installing && member {
                // setup_cmd must prepare the entire workspace from the Delta.
                remove_dir_all_par(&dst)?;
            } else if opts.writable_deps && src.is_dir() {
                replace_writable_modules(&self.repo_root, slot_dir, &src, &dst)?;
            } else if (was_writable && !opts.keep_artifacts) || opts.writable_deps || !dst.exists()
            {
                remove_dir_all_par(&dst)?;
                if src.is_dir() {
                    self.project_node_modules(&src, &dst)?;
                }
            }
        }

        if (slot_nm.exists() || host_nm.exists() || key.is_some())
            && !owned(Path::new("node_modules"))
        {
            return Ok(());
        }
        let Some(delta_key) = key else {
            if !opts.writable_deps && host_inputs.is_some() && slot_nm.is_dir() {
                return Err(ProjectError::Backend(
                    "Delta removed dependency inputs but host packages remain in the Slot".into(),
                ));
            }
            if !host_nm.exists() && !slot_nm.exists() && !has_nested {
                return Ok(());
            }
            if opts.writable_deps {
                if host_nm.is_dir() {
                    replace_writable_modules(&self.repo_root, slot_dir, &host_nm, &slot_nm)?;
                } else if was_writable {
                    remove_dir_all_par(&slot_nm)?;
                }
                fs::write(&dep_marker, "writable")?;
            } else if (was_writable && !opts.keep_artifacts)
                || (!slot_nm.exists() && host_nm.is_dir())
            {
                remove_dir_all_par(&slot_nm)?;
                if host_nm.is_dir() {
                    self.project_node_modules(&host_nm, &slot_nm)?;
                }
                if was_writable {
                    fs::remove_file(&dep_marker)?;
                }
            }
            return Ok(());
        };
        let host_key = Self::compute_dep_env_key_from_host(&self.repo_root);
        // A cache entry contains only the root installation. It cannot restore
        // packages or relative links installed in individual workspaces.
        let need_workspace_install = workspace_project && installing;
        // Preserve a prior writable `node_modules/.pnpm` directory across `--keep-artifacts` runs
        // when `--writable-deps` is not explicitly re-specified.
        let slot_pnpm_is_real_dir = slot_nm
            .join(".pnpm")
            .symlink_metadata()
            .map(|m| m.file_type().is_dir())
            .unwrap_or(false);
        if opts.keep_artifacts
            && Self::compute_dep_inputs_key_from_host_files(&self.repo_root).as_ref()
                == Some(&delta_key)
            && !opts.writable_deps
            && prev_key.as_deref() == Some("writable")
            && slot_pnpm_is_real_dir
        {
            warn_if_warm_deps_stale(&self.repo_root, slot_dir);
            return Ok(());
        }

        // Check whether a pnpm workspace has a newly-merged package whose `node_modules` is missing
        // on the host (e.g. host hasn't re-run `pnpm install` since origin/master advanced).
        let missing_ws_nm = Self::has_missing_workspace_node_modules(slot_dir);

        // Fast path: Delta deps match host AND host itself has no `node_modules` installed
        // (e.g., freshly-cloned JS/TS repo) — never run an unsolicited `pnpm install`.
        if host_key.as_deref() == Some(delta_key.as_str())
            && !host_nm.is_dir()
            && !opts.writable_deps
            && opts.setup_cmd.is_none()
        {
            if slot_nm.symlink_metadata().is_ok() && prev_key.as_ref() != Some(&delta_key) {
                fs::remove_dir_all(&slot_nm)?;
            }
            let _ = fs::write(&dep_marker, &delta_key);
            return Ok(());
        }

        // A writable lease can edit package files in place. A private .pnpm
        // directory with links to the host packages still forwards those writes.
        // Seed from the matching host even if a previous Slot used the same key.
        if !need_workspace_install
            && host_key.as_deref() == Some(delta_key.as_str())
            && host_nm.is_dir()
            && !missing_ws_nm
        {
            if opts.writable_deps {
                replace_writable_modules(&self.repo_root, slot_dir, &host_nm, &slot_nm)?;
                fs::write(&dep_marker, "writable")?;
            } else {
                if !slot_nm.is_dir() || prev_key.as_deref() != Some(delta_key.as_str()) {
                    remove_dir_all_par(&slot_nm)?;
                    self.project_node_modules(&host_nm, &slot_nm)?;
                }
                let _ = fs::write(&dep_marker, &delta_key);
                warn_if_warm_deps_stale(&self.repo_root, slot_dir);
            }
            return Ok(());
        }

        // Diverged deps path (lockfile/manifest changed relative to host, or host has no node_modules).
        // When `--writable-deps` is requested, skip the automatic `--frozen-lockfile` pre-step so the
        // user's command (`pnpm install --lockfile-only`, `pnpm add`, etc.) can update deps directly.
        // Lease Slots (`install_diverged_deps`) instead install unless a cached install for exactly
        // these dependency inputs exists: seeding the host's packages would be the wrong versions.
        let diverged_cache_ready =
            !need_workspace_install && self.dep_cache_dir(&delta_key).join("node_modules").is_dir();
        let delta_changed_dep_inputs = changed;
        if opts.writable_deps
            && (!opts.install_diverged_deps || diverged_cache_ready || !delta_changed_dep_inputs)
        {
            let cache_dir = self.dep_cache_dir(&delta_key);
            crate::cache_prune::touch_last_used(&cache_dir);
            let cache_nm = cache_dir.join("node_modules");
            let seed_src = if cache_nm.is_dir() {
                Some(&cache_nm)
            } else if host_nm.is_dir() {
                Some(&host_nm)
            } else {
                None
            };
            if let Some(src) = seed_src {
                replace_writable_modules(&self.repo_root, slot_dir, src, &slot_nm)?;
            } else if prev_key.is_some() {
                remove_dir_all_par(&slot_nm)?;
            }
            fs::write(&dep_marker, "writable")?;
            return Ok(());
        }

        if !need_workspace_install
            && !missing_ws_nm
            && prev_key.as_deref() == Some(delta_key.as_str())
            && slot_nm.is_dir()
        {
            warn_if_warm_deps_stale(&self.repo_root, slot_dir);
            return Ok(());
        }

        let cache_dir = self.dep_cache_dir(&delta_key);
        let cache_nm = cache_dir.join("node_modules");
        if !need_workspace_install && !missing_ws_nm && cache_nm.is_dir() {
            if slot_nm.exists() || slot_nm.symlink_metadata().is_ok() {
                let _ = fs::remove_dir_all(&slot_nm);
                let _ = fs::remove_file(&slot_nm);
            }
            clone_or_copy_dir(&cache_nm, &slot_nm)?;
            crate::cache_prune::touch_last_used(&cache_dir);
            let _ = fs::write(&dep_marker, &delta_key);
            warn_if_warm_deps_stale(&self.repo_root, slot_dir);
            return Ok(());
        }

        // Determine install command: explicit `setup_cmd` from vepo.toml, or auto-detect from lockfile.
        let install_cmd: Option<String> = opts
            .setup_cmd
            .clone()
            .or_else(|| auto_install_cmd(slot_dir));
        let Some(cmd_str) = install_cmd else {
            if delta_changed_dep_inputs && (slot_nm.is_dir() || need_workspace_install) {
                return Err(ProjectError::Backend("Dependency inputs changed without a supported lockfile. Configure setup_cmd or use --writable-deps for a manual installation.".into()));
            }
            return Ok(());
        };

        // A changed lockfile must not inherit packages dropped by the new tree.
        if slot_nm.exists() || slot_nm.symlink_metadata().is_ok() {
            let _ = fs::remove_dir_all(&slot_nm);
            let _ = fs::remove_file(&slot_nm);
        }
        if !delta_changed_dep_inputs && host_nm.is_dir() {
            clone_or_copy_dir(&host_nm, &slot_nm)?;
        }

        eprintln!(
            "[vepo deps] dependencies differ from host — running private setup (`{cmd_str}`)..."
        );
        let mut install = Command::new("sh");
        install
            .args(["-c", &cmd_str])
            .current_dir(slot_dir)
            .env("pnpm_config_verify_deps_before_run", "false");
        for (key, value) in PRIVATE_INSTALL_ENV {
            install.env(key, value);
        }
        let out = install.output()?;
        if !out.status.success() {
            let _ = fs::remove_file(&dep_marker);
            let stderr = String::from_utf8_lossy(&out.stderr);
            let stdout = String::from_utf8_lossy(&out.stdout);
            return Err(ProjectError::Backend(format!(
                "private dependency setup (`{cmd_str}`) failed with exit {:?}: {}{}",
                out.status.code(),
                stderr.trim(),
                if stderr.trim().is_empty() {
                    stdout.trim()
                } else {
                    ""
                }
            )));
        }

        // Whatever the package manager or its configuration, a file shared
        // with a store, the host or another Slot must not stay linked here.
        #[cfg(unix)]
        {
            let copied = break_shared_module_links(slot_dir)?;
            if copied > 0 {
                eprintln!("[vepo deps] copied {copied} hard-linked package files so edits stay in this Slot");
            }
        }

        if need_workspace_install {
            fs::write(&dep_marker, "writable")?;
        } else if slot_nm.is_dir() {
            if let Some(parent) = cache_nm.parent() {
                let _ = fs::create_dir_all(parent);
            }
            // Publish only complete copies. Threads and processes preparing
            // the same key use distinct staging paths on the same filesystem.
            if let Ok(stage) = tempfile::tempdir_in(&cache_dir) {
                let staged = stage.path().join("node_modules");
                if clone_or_copy_dir(&slot_nm, &staged).is_ok() {
                    let _ = fs::rename(&staged, &cache_nm);
                }
            }
            crate::cache_prune::touch_last_used(&cache_dir);
            fs::write(
                &dep_marker,
                if opts.writable_deps {
                    "writable"
                } else {
                    &delta_key
                },
            )?;
        }
        Ok(())
    }

    // Best-effort bounded disk hygiene run ONLY on cold skeleton builds (0 ms on warm runs):
    // 1) Enforces an LRU cap of 3 base_oid pools per repo (never deleting active or busy pools).
    // 2) Sweeps orphaned sibling repo caches whose `.vepo-repo-root` no longer exists on disk.
    fn auto_prune_stale_pools(&self) {
        let repo_skel_dir = &self.pool_root;
        let explicit_cap = std::env::var("VEPO_MAX_CACHE_GB").ok();
        let reclaim_dir = |p: &Path| -> std::io::Result<()> {
            if p.join(crate::btrfs_snapshot::SLOT_BTRFS_MARKER).is_file() {
                return crate::btrfs_snapshot::remove_subvolume(p);
            }
            if explicit_cap.is_none() && spawn_rm_rf_one_fs(p) {
                // Reclaim asynchronously via detached one-fs `rm -rf` so a huge orphaned skeleton
                // cache never blocks `mount()` / `vepo slot create` on the critical path.
                return Ok(());
            }
            remove_dir_all_one_fs(p)
        };
        // 1. Remove legacy per-commit `<base12>` subdirs inside `<repo_hash>/`
        // (repo-wide slots now live directly at `slot-0`, `slot-1`, ...).
        if let Ok(entries) = fs::read_dir(repo_skel_dir) {
            for entry in entries.flatten() {
                let p = entry.path();
                if !p.is_dir() {
                    continue;
                }
                let name = entry.file_name().to_string_lossy().to_string();
                // Allow-list: only legacy `<base12>` dirs vepo itself created. Any other
                // directory (e.g. an agent's recovery folder) is left alone.
                if crate::cache_prune::is_legacy_base_dir_name(&name)
                    && !crate::is_skeleton_pool_busy(&p)
                {
                    if let Some(_guard) = crate::cache_prune::hold_legacy_pool(&p) {
                        let _ = remove_dir_all_one_fs(&p);
                    }
                }
            }
        }
        // 2. Sweep orphaned sibling repo caches whose source directory was deleted (e.g. `wt.sh rm` or TempDir)
        if let Some(cache_base) = repo_skel_dir.parent() {
            if let Ok(entries) = fs::read_dir(cache_base) {
                for entry in entries.flatten() {
                    if !entry.file_type().map(|ft| ft.is_dir()).unwrap_or(false) {
                        continue;
                    }
                    let p = entry.path();
                    if p == *repo_skel_dir {
                        continue;
                    }
                    if crate::cache_prune::orphaned_pool_repo_root(&p).is_some() {
                        let any_busy = crate::is_skeleton_pool_busy(&p)
                            || fs::read_dir(&p)
                                .ok()
                                .map(|rd| {
                                    rd.flatten().any(|sub| {
                                        sub.file_type().map(|ft| ft.is_dir()).unwrap_or(false)
                                            && crate::is_skeleton_pool_busy(&sub.path())
                                    })
                                })
                                .unwrap_or(false);
                        if !any_busy {
                            // Remove only what vepo created; unknown children keep the dir.
                            let _ =
                                crate::cache_prune::remove_orphaned_pool_contents(&p, &reclaim_dir);
                        }
                    }
                }
            }
            // 3. Global size-based LRU cap across `~/.cache/vepo/skeletons/` (`VEPO_MAX_CACHE_GB`, default 10 GiB).
            // Throttled to once per 10 minutes (unless `VEPO_MAX_CACHE_GB` is explicitly set) so concurrent
            // cold mounts never stampede recursive directory walks.
            let max_gb: u64 = explicit_cap
                .as_deref()
                .and_then(|v| v.parse().ok())
                .unwrap_or(10);
            let sweep_stamp = cache_base.join(".last-size-sweep");
            let should_sweep = max_gb > 0
                && (explicit_cap.is_some()
                    || sweep_stamp
                        .metadata()
                        .and_then(|m| m.modified())
                        .ok()
                        .and_then(|t| t.elapsed().ok())
                        .map(|d| d.as_secs() >= 600)
                        .unwrap_or(true));
            if should_sweep {
                use std::sync::atomic::{AtomicBool, Ordering};
                static SWEEP_RUNNING: AtomicBool = AtomicBool::new(false);
                if SWEEP_RUNNING
                    .compare_exchange(false, true, Ordering::AcqRel, Ordering::Relaxed)
                    .is_ok()
                {
                    let _ = fs::write(&sweep_stamp, b"1");
                    let cache_base_owned = cache_base.to_path_buf();
                    let pool_root_owned = self.pool_root.clone();
                    let run_sweep = move || {
                        let max_bytes = max_gb.saturating_mul(1024 * 1024 * 1024);
                        let mut pools: Vec<(std::time::SystemTime, u64, PathBuf)> = Vec::new();
                        let mut total_bytes: u64 = 0;
                        if let Ok(repo_dirs) = fs::read_dir(&cache_base_owned) {
                            for repo_entry in repo_dirs.flatten() {
                                let rp = repo_entry.path();
                                if !rp.is_dir() || !rp.join(".vepo-repo-root").is_file() {
                                    continue;
                                }
                                if let Ok(oid_dirs) = fs::read_dir(&rp) {
                                    for oid_entry in oid_dirs.flatten() {
                                        let op = oid_entry.path();
                                        // Shared metadata belongs to all Slots in this pool.
                                        // Never evict it as an independent cache entry.
                                        if oid_entry.file_name() == ".git-slots"
                                            || !op.is_dir()
                                            || !crate::cache_prune::is_vepo_owned_pool_child(
                                                &oid_entry.file_name().to_string_lossy(),
                                            )
                                        {
                                            continue;
                                        }
                                        let mtime = oid_entry
                                            .metadata()
                                            .and_then(|m| m.modified())
                                            .unwrap_or(std::time::SystemTime::UNIX_EPOCH);
                                        let sz = Self::dir_size_bytes(&op);
                                        total_bytes = total_bytes.saturating_add(sz);
                                        pools.push((mtime, sz, op));
                                    }
                                }
                            }
                        }
                        // `cargo-target/` and `dep-envs/` are pruned separately by
                        // `cache_prune` (age + size policy, skipping live leases).
                        if total_bytes > max_bytes {
                            pools.sort_by_key(|p| p.0);
                            for (_, sz, pool_path) in pools {
                                if total_bytes <= max_bytes {
                                    break;
                                }
                                if pool_path == pool_root_owned
                                    || crate::is_skeleton_pool_busy(&pool_path)
                                {
                                    continue;
                                }
                                let _slot_guard = if let (Some(parent), Some(name)) =
                                    (pool_path.parent(), pool_path.file_name())
                                {
                                    let n = name.to_string_lossy();
                                    if n.starts_with("slot-") {
                                        let lp = parent.join(format!("{n}.lock"));
                                        match OpenOptions::new()
                                            .create(true)
                                            .read(true)
                                            .write(true)
                                            .truncate(false)
                                            .open(&lp)
                                        {
                                            Ok(f) if try_flock_exclusive(&f) => Some(f),
                                            _ => continue,
                                        }
                                    } else {
                                        None
                                    }
                                } else {
                                    None
                                };
                                if _slot_guard.is_some() && !slot_available(&pool_path) {
                                    continue;
                                }
                                let _legacy_guard = if _slot_guard.is_none() {
                                    let Some(guard) =
                                        crate::cache_prune::hold_legacy_pool(&pool_path)
                                    else {
                                        continue;
                                    };
                                    Some(guard)
                                } else {
                                    None
                                };
                                let removed = if pool_path
                                    .join(crate::btrfs_snapshot::SLOT_BTRFS_MARKER)
                                    .is_file()
                                {
                                    crate::btrfs_snapshot::remove_subvolume(&pool_path).is_ok()
                                } else {
                                    remove_dir_all_one_fs(&pool_path).is_ok()
                                };
                                if removed {
                                    total_bytes = total_bytes.saturating_sub(sz);
                                }
                            }
                        }
                        SWEEP_RUNNING.store(false, Ordering::Release);
                    };
                    if explicit_cap.is_some() {
                        run_sweep();
                    } else {
                        std::thread::spawn(run_sweep);
                    }
                }
            }
        }
    }

    fn dir_size_bytes(dir: &Path) -> u64 {
        let mut total = 0u64;
        let mut stack = vec![dir.to_path_buf()];
        while let Some(cur) = stack.pop() {
            let Ok(rd) = fs::read_dir(&cur) else {
                continue;
            };
            for entry in rd.flatten() {
                let Ok(meta) = entry.path().symlink_metadata() else {
                    continue;
                };
                if meta.file_type().is_symlink() {
                    continue;
                }
                if meta.is_dir() {
                    stack.push(entry.path());
                } else {
                    total = total.saturating_add(meta.len());
                }
            }
        }
        total
    }

    pub(crate) fn acquire_slot(
        &self,
        delta_touched: &std::collections::HashSet<String>,
    ) -> Result<(usize, PathBuf, Arc<File>), ProjectError> {
        fs::create_dir_all(&self.pool_root)?;
        let root_marker = self.pool_root.join(".vepo-repo-root");
        let needs_marker = fs::read(&root_marker)
            .map(|raw| raw.iter().all(|b| b.is_ascii_whitespace()))
            .unwrap_or(true);
        if needs_marker {
            #[cfg(unix)]
            let marker_bytes = {
                use std::os::unix::ffi::OsStrExt;
                self.repo_root.as_os_str().as_bytes()
            };
            #[cfg(not(unix))]
            let marker_owned = self.repo_root.to_string_lossy().into_owned();
            #[cfg(not(unix))]
            let marker_bytes = marker_owned.as_bytes();
            let _ = fs::write(&root_marker, marker_bytes);
        }
        // Pass 1 (base + intent-to-add affinity): prefer an unlocked warm slot at `self.base_oid`
        // whose `.vepo-slot-intent-added` set is a subset of `delta_touched` (avoiding redundant
        // `git update-index --force-remove` + `git add --intent-to-add` spawns across deltas).
        let mut compatible_clean: Option<(usize, PathBuf, Arc<File>)> = None;
        let mut incompatible_warm: Option<(usize, PathBuf, Arc<File>)> = None;
        for idx in 0..64 {
            let slot_dir = self.pool_root.join(format!("slot-{idx}"));
            let marker = slot_dir.join(".vepo-skeleton-ready");
            let dirty = slot_dir.join(".vepo-slot-dirty");
            if dirty.exists() {
                continue;
            }
            let matches_base = fs::read_to_string(&marker)
                .map(|s| s.trim() == self.base_oid)
                .unwrap_or(false);
            if !matches_base {
                continue;
            }
            let lock_path = self.pool_root.join(format!("slot-{idx}.lock"));
            let file = OpenOptions::new()
                .create(true)
                .read(true)
                .write(true)
                .truncate(false)
                .open(&lock_path)?;
            if !try_flock_exclusive(&file)
                || dirty.try_exists()?
                || slot_dir.join(".vepo-slot-quarantined").try_exists()?
            {
                continue;
            }
            if !slot_available(&slot_dir) {
                continue;
            }
            let intent_marker = slot_dir.join(".vepo-slot-intent-added");
            let slot_intents: Vec<String> = fs::read_to_string(&intent_marker)
                .ok()
                .map(|s| {
                    s.lines()
                        .map(str::trim)
                        .filter(|l| !l.is_empty())
                        .map(str::to_string)
                        .collect()
                })
                .unwrap_or_default();
            let intent_compatible = slot_intents.iter().all(|p| delta_touched.contains(p));
            if intent_compatible {
                if !slot_intents.is_empty() || delta_touched.is_empty() {
                    return Ok((idx, slot_dir, Arc::new(file)));
                }
                if compatible_clean.is_none() {
                    compatible_clean = Some((idx, slot_dir, Arc::new(file)));
                }
            } else if incompatible_warm.is_none() {
                incompatible_warm = Some((idx, slot_dir, Arc::new(file)));
            }
        }
        if let Some(best) = compatible_clean.or(incompatible_warm) {
            return Ok(best);
        }
        // Pass 2: take the first unlocked CLEAN slot (to roll forward incrementally or cold-build).
        // Spec §9 #1: NEVER wipe or reuse a slot marked dirty or quarantined from a crash/failed capture.
        for idx in 0..64 {
            let slot_dir = self.pool_root.join(format!("slot-{idx}"));
            if slot_dir.join(".vepo-slot-dirty").exists()
                || slot_dir.join(".vepo-slot-quarantined").exists()
            {
                continue;
            }
            let lock_path = self.pool_root.join(format!("slot-{idx}.lock"));
            let file = OpenOptions::new()
                .create(true)
                .read(true)
                .write(true)
                .truncate(false)
                .open(&lock_path)?;
            if try_flock_exclusive(&file) {
                if !slot_available(&slot_dir) {
                    continue;
                }
                return Ok((idx, slot_dir, Arc::new(file)));
            }
        }
        Err(ProjectError::Backend(
            "all 64 Warm Skeleton slots are currently busy".into(),
        ))
    }

    /// Incrementally roll a clean warm slot from `prev_base` to `self.base_oid` via single-pass
    /// in-process `gix` tree diff (zero `git diff` subprocesses, zero `lookup_entry_by_path`).
    /// Returns `Ok(None)` to fall back to a full rebuild, or `Ok(Some(pending_index_child))`
    /// where `pending_index_child` is an optional in-flight `PendingIndexChild` handle
    /// that the caller MUST wait on before executing commands in the slot.
    fn roll_forward_slot(
        &self,
        slot_dir: &Path,
        prev_base: &str,
    ) -> Result<Option<Option<PendingIndexChild>>, ProjectError> {
        let diff_start = Instant::now();
        let Some(raw_diff) =
            vepo_direct::diff_git_trees(&self.repo_root, prev_base, &self.base_oid)
        else {
            return Ok(None);
        };
        crate::trace_slot_phase("tree_diff", diff_start);
        // On macOS, when >250 files changed and the host repo's HEAD already matches `self.base_oid`,
        // falling back to `ensure_slot_warm`'s O(1) APFS subtree `clonefile` from `repo_root`
        // (~160-200ms) is 2-3x faster than writing hundreds/thousands of individual files (~385-550ms).
        #[cfg(target_os = "macos")]
        if raw_diff.len() > 250
            && current_git_head_oid(&self.repo_root).as_deref() == Some(self.base_oid.as_str())
        {
            return Ok(None);
        }
        // Fall back to full cold rebuild only if the diff is massive (> 25,000 files).
        if raw_diff.len() > 25_000 {
            return Ok(None);
        }
        let mut changed: Vec<String> = Vec::with_capacity(raw_diff.len());
        let mut entries: Vec<Option<vepo_direct::GitTreeEntry>> =
            Vec::with_capacity(raw_diff.len());
        for (rel, entry) in raw_diff {
            if matches!(entry, Some(vepo_direct::GitTreeEntry::Submodule)) {
                return Ok(None);
            }
            let Ok(clean) = validate_rel_path(&rel) else {
                return Ok(None);
            };
            changed.push(clean);
            entries.push(entry);
        }

        // Crash guard: mark slot dirty before mutating any file on disk.
        let dirty = slot_dir.join(".vepo-slot-dirty");
        fs::write(&dirty, b"rolling-forward")?;

        // Overlap `.git/index` refresh with working-tree file writes:
        // - For small diffs (`<= 32` paths), feed exact `(mode, blob_oid, path)` entries to
        //   `git update-index --index-info` (~5-14ms instead of ~23-30ms for full `git read-tree`).
        // - For larger diffs, spawn `git read-tree <base_oid>` concurrently so its latency hides
        //   behind parallel working-tree writes.
        let slot_git = crate::slot_git_dir(slot_dir).unwrap_or_else(|| slot_dir.join(".git"));
        let mut used_update_index = false;
        let mut prev_index = None;
        let read_tree_child = if slot_git.is_dir() {
            let head_matches_host =
                current_git_head_oid(&self.repo_root).as_deref() == Some(self.base_oid.as_str());
            let git_dirs = resolve_git_dirs(&self.repo_root);
            let head_content = if head_matches_host {
                git_dirs
                    .as_ref()
                    .and_then(|(hgd, _)| fs::read_to_string(hgd.join("HEAD")).ok())
                    .unwrap_or_else(|| format!("{}\n", self.base_oid))
            } else {
                format!("{}\n", self.base_oid)
            };
            if let Some((_, common_git)) = git_dirs.as_ref() {
                freeze_slot_git_head(&slot_git, common_git, &head_content, &self.base_oid);
            } else {
                let _ = fs::write(slot_git.join("HEAD"), &head_content);
            }
            if !changed.is_empty() && slot_git.join("index").is_file() {
                let can_use_index_info = changed.len() <= 32
                    && changed.iter().all(|p| {
                        !p.contains('"')
                            && !p.contains('\t')
                            && !p.contains('\n')
                            && !p.contains('\r')
                    });
                if can_use_index_info {
                    use std::io::Write;
                    let mut buf = String::with_capacity(changed.len() * 80);
                    for (rel, entry) in changed.iter().zip(entries.iter()) {
                        match entry {
                            Some(vepo_direct::GitTreeEntry::File { bytes, executable }) => {
                                let mode = if *executable { "100755" } else { "100644" };
                                let oid = git_blob_sha1_hex(bytes);
                                buf.push_str(mode);
                                buf.push(' ');
                                buf.push_str(&oid);
                                buf.push('\t');
                                buf.push_str(rel);
                                buf.push('\n');
                            }
                            Some(vepo_direct::GitTreeEntry::Symlink { target }) => {
                                let oid = git_blob_sha1_hex(target.as_bytes());
                                buf.push_str("120000 ");
                                buf.push_str(&oid);
                                buf.push('\t');
                                buf.push_str(rel);
                                buf.push('\n');
                            }
                            None => {
                                buf.push_str("0 0000000000000000000000000000000000000000\t");
                                buf.push_str(rel);
                                buf.push('\n');
                            }
                            Some(vepo_direct::GitTreeEntry::Submodule) => unreachable!(),
                        }
                    }
                    let mut child = crate::slot_head::git_command()
                        .arg("-C")
                        .arg(slot_dir)
                        .args(["update-index", "--index-info"])
                        .stdin(std::process::Stdio::piped())
                        .stdout(std::process::Stdio::null())
                        .stderr(std::process::Stdio::null())
                        .spawn()
                        .ok();
                    if let Some(ref mut ch) = child {
                        if let Some(mut stdin) = ch.stdin.take() {
                            let _ = stdin.write_all(buf.as_bytes());
                        }
                        used_update_index = true;
                    }
                    child
                } else {
                    prev_index = link_prev_slot_index(&slot_git);
                    crate::slot_head::git_command()
                        .arg("-C")
                        .arg(slot_dir)
                        .args(["read-tree", read_tree_target(&self.base_oid)])
                        .stdout(std::process::Stdio::null())
                        .stderr(std::process::Stdio::null())
                        .spawn()
                        .ok()
                }
            } else {
                None
            }
        } else {
            None
        };

        if slot_git.is_dir() && !changed.is_empty() && read_tree_child.is_none() {
            return Err(ProjectError::Backend(
                "could not start Slot index update".into(),
            ));
        }

        // Pass A: Deletions first (handles file <-> directory swaps cleanly) + prune empty parent dirs.
        for (rel, entry) in changed.iter().zip(entries.iter()) {
            if entry.is_none() {
                let dst = slot_dir.join(rel);
                if let Ok(meta) = fs::symlink_metadata(&dst) {
                    if meta.file_type().is_dir() {
                        let _ = fs::remove_dir_all(&dst);
                    } else {
                        let _ = fs::remove_file(&dst);
                    }
                }
                prune_empty_parents(slot_dir, &dst);
            }
        }

        // Pass B: Additions & modifications.
        // Group & create unique parent dirs up front so parallel writers never contend on `create_dir_all`.
        let mut parent_dirs: BTreeSet<PathBuf> = BTreeSet::new();
        for (rel, entry) in changed.iter().zip(entries.iter()) {
            if entry.is_some() {
                if let Some(p) = slot_dir.join(rel).parent() {
                    parent_dirs.insert(p.to_path_buf());
                }
            }
        }
        for p in &parent_dirs {
            fs::create_dir_all(p)?;
        }
        let bulk = changed.len() >= 64;
        if bulk {
            changed.par_iter().zip(entries.par_iter()).try_for_each(
                |(rel, entry)| -> std::io::Result<()> {
                    let Some(e) = entry else {
                        return Ok(());
                    };
                    let dst = slot_dir.join(rel);
                    match e {
                        vepo_direct::GitTreeEntry::File { bytes, executable } => {
                            if fs::write(&dst, bytes).is_err() {
                                if let Ok(meta) = fs::symlink_metadata(&dst) {
                                    if meta.file_type().is_dir() {
                                        let _ = fs::remove_dir_all(&dst);
                                    } else {
                                        let _ = fs::remove_file(&dst);
                                    }
                                }
                                fs::write(&dst, bytes)?;
                            }
                            #[cfg(unix)]
                            if *executable {
                                use std::os::unix::fs::PermissionsExt;
                                let _ =
                                    fs::set_permissions(&dst, fs::Permissions::from_mode(0o755));
                            }
                        }
                        vepo_direct::GitTreeEntry::Symlink { target } => {
                            if let Ok(meta) = fs::symlink_metadata(&dst) {
                                if meta.file_type().is_dir() {
                                    let _ = fs::remove_dir_all(&dst);
                                } else {
                                    let _ = fs::remove_file(&dst);
                                }
                            }
                            #[cfg(unix)]
                            std::os::unix::fs::symlink(target, &dst)?;
                            #[cfg(not(unix))]
                            fs::write(&dst, target.as_bytes())?;
                        }
                        vepo_direct::GitTreeEntry::Submodule => unreachable!(),
                    }
                    Ok(())
                },
            )?;
        } else {
            for (rel, entry) in changed.iter().zip(entries.iter()) {
                let Some(e) = entry else {
                    continue;
                };
                let dst = slot_dir.join(rel);
                match e {
                    vepo_direct::GitTreeEntry::File { bytes, executable } => {
                        if let Ok(meta) = fs::symlink_metadata(&dst) {
                            if meta.file_type().is_dir() {
                                let _ = fs::remove_dir_all(&dst);
                            } else if meta.file_type().is_symlink() {
                                let _ = fs::remove_file(&dst);
                            }
                        }
                        fs::write(&dst, bytes)?;
                        #[cfg(unix)]
                        {
                            use std::os::unix::fs::PermissionsExt;
                            let cur_exec = fs::metadata(&dst)
                                .map(|m| m.permissions().mode() & 0o111 != 0)
                                .unwrap_or(false);
                            if cur_exec != *executable {
                                let mode = if *executable { 0o755 } else { 0o644 };
                                let _ = fs::set_permissions(&dst, fs::Permissions::from_mode(mode));
                            }
                        }
                    }
                    vepo_direct::GitTreeEntry::Symlink { target } => {
                        if let Ok(meta) = fs::symlink_metadata(&dst) {
                            if meta.file_type().is_dir() {
                                let _ = fs::remove_dir_all(&dst);
                            } else {
                                let _ = fs::remove_file(&dst);
                            }
                        }
                        #[cfg(unix)]
                        std::os::unix::fs::symlink(target, &dst)?;
                        #[cfg(not(unix))]
                        fs::write(&dst, target.as_bytes())?;
                    }
                    vepo_direct::GitTreeEntry::Submodule => unreachable!(),
                }
            }
        }

        // Reconcile `.vepo-slot-applied`: remove any path updated by roll-forward.
        let applied_file = slot_dir.join(".vepo-slot-applied");
        if applied_file.is_file() {
            let changed_set: std::collections::HashSet<&str> =
                changed.iter().map(String::as_str).collect();
            if let Ok(raw) = fs::read_to_string(&applied_file) {
                let kept: Vec<&str> = raw
                    .lines()
                    .map(str::trim)
                    .filter(|l| !l.is_empty() && !changed_set.contains(*l))
                    .collect();
                if kept.is_empty() {
                    let _ = fs::remove_file(&applied_file);
                } else {
                    let _ = fs::write(&applied_file, kept.join("\n"));
                }
            }
        }

        // Invalidate `*.tsbuildinfo` and JS dependency keys when manifests/TS sources changed.
        let ts_changed = changed.iter().any(|p| {
            p.ends_with(".ts")
                || p.ends_with(".tsx")
                || p.ends_with(".mts")
                || p.ends_with(".cts")
                || p.ends_with("package.json")
                || p.contains("tsconfig")
        });
        if ts_changed && slot_dir.join("tsconfig.json").exists() {
            for e in WalkDir::new(slot_dir).max_depth(4).into_iter().flatten() {
                if e.file_type().is_file()
                    && e.file_name().to_string_lossy().ends_with(".tsbuildinfo")
                {
                    let _ = fs::remove_file(e.path());
                }
            }
        }
        let root_dep_changed = changed.iter().any(|p| {
            matches!(
                p.as_str(),
                "pnpm-lock.yaml"
                    | "package-lock.json"
                    | "yarn.lock"
                    | "package.json"
                    | "pnpm-workspace.yaml"
            )
        });
        // Writable is an ownership marker, independent of the dependency key.
        // The next assignment needs it to evict edits below nested installs.
        let marker = slot_dir.join(".vepo-slot-dep-key");
        let was_writable = fs::read_to_string(&marker).is_ok_and(|s| s.trim() == "writable");
        if root_dep_changed && !was_writable {
            let _ = fs::remove_file(&marker);
        }
        for p in &changed {
            if let Some(pkg_dir) = p.strip_suffix("/package.json") {
                if !was_writable {
                    let _ = fs::remove_file(&marker);
                }
                let ws_nm_rel = PathBuf::from(pkg_dir).join("node_modules");
                if !self.has_tracked_under(&ws_nm_rel) {
                    let ws_nm = slot_dir.join(&ws_nm_rel);
                    if ws_nm.exists() || ws_nm.symlink_metadata().is_ok() {
                        let _ = fs::remove_dir_all(&ws_nm);
                    }
                }
            }
        }

        fs::write(
            slot_dir.join(".vepo-skeleton-ready"),
            self.base_oid.as_bytes(),
        )?;
        // Note: if `read_tree_child` is still running, keep `.vepo-slot-dirty` until `mount()`
        // finishes waiting on it (or clears it on `unmount()`), so a crash mid-index-update
        // triggers a clean rebuild next time.
        if read_tree_child.is_none() {
            let _ = fs::remove_file(&dirty);
        }
        Ok(Some(read_tree_child.map(|child| PendingIndexChild {
            child,
            used_update_index,
            prev_index,
        })))
    }

    /// Ensure `slot_dir` is a clean Warm Skeleton at `self.base_oid`.
    /// Returns `(is_cold_rebuild, elapsed_ms, pending_index_child, index_stat_sync)`:
    /// - Warm hit (exact base match): `(false, 0, None, None)`
    /// - Incremental roll-forward: `(false, ~5-15ms, pending_index_child, None)`
    /// - Full cold rebuild: `(true, cold_ms, None, Some(plan))`
    ///
    /// `index_stat_sync` (and, for a roll-forward, `pending_index_child`) says how `mount()` may
    /// refresh the Slot index stat cache once all of its own writes are done.
    fn ensure_slot_warm(
        &self,
        slot_dir: &Path,
        progress: &crate::StartupProgress,
        allow_btrfs_snapshot: bool,
    ) -> Result<
        (
            bool,
            u128,
            Option<PendingIndexChild>,
            Option<IndexStatSyncPlan>,
        ),
        ProjectError,
    > {
        let marker = slot_dir.join(".vepo-skeleton-ready");
        let dirty = slot_dir.join(".vepo-slot-dirty");
        // A tool in the previous session may have moved Git HEAD (checkout, pull, reset). The
        // files and index then belong to another commit, so the Slot is not warm at this base:
        // rebuild it rather than reuse it.
        // Compare with the previous marker so a legitimate base change can
        // still use roll_forward_slot.
        let previous = fs::read_to_string(&marker).unwrap_or_default();
        let head_moved =
            is_full_git_oid(previous.trim()) && !slot_at_base(slot_dir, previous.trim());
        if head_moved {
            let _ = fs::remove_file(&marker);
        }
        if !dirty.exists() && !head_moved {
            if let Ok(prev_raw) = fs::read_to_string(&marker) {
                let prev = prev_raw.trim();
                if prev == self.base_oid {
                    let slot_git =
                        crate::slot_git_dir(slot_dir).unwrap_or_else(|| slot_dir.join(".git"));
                    if slot_git
                        .join("info")
                        .symlink_metadata()
                        .map(|m| m.file_type().is_symlink())
                        .unwrap_or(false)
                    {
                        if let Some((_, common_git)) = resolve_git_dirs(&self.repo_root) {
                            ensure_slot_git_info_excludes(&slot_git, &common_git);
                        }
                    }
                    let _ = crate::python_venv::ensure_slot_venvs_isolated_filtered(
                        &self.repo_root,
                        slot_dir,
                        |name| self.has_tracked_under(Path::new(name)),
                    );
                    // An index written by an older vepo build may carry stat data that was
                    // never verified: re-verify it once (unverifiable entries are re-hashed by
                    // Git) before trusting it again.
                    let legacy_index = slot_git.join("index").is_file()
                        && !slot_git
                            .join(crate::index_stat_sync::STAT_TRUST_MARKER)
                            .is_file();
                    let plan = legacy_index.then(IndexStatSyncPlan::default);
                    return Ok((false, 0, None, plan));
                }
                if is_full_git_oid(prev) && is_full_git_oid(&self.base_oid) {
                    let t_rf = Instant::now();
                    if let Some(pending) = self.roll_forward_slot(slot_dir, prev)? {
                        let _ = crate::python_venv::ensure_slot_venvs_isolated_filtered(
                            &self.repo_root,
                            slot_dir,
                            |name| self.has_tracked_under(Path::new(name)),
                        );
                        return Ok((false, t_rf.elapsed().as_millis(), pending, None));
                    }
                }
            }
        }

        let t0 = Instant::now();
        // Opt-in Linux btrfs snapshot fast path: when a read-only tree seed exists on btrfs
        // for `self.base_oid`'s tree OID, snapshot it in ~5 ms instead of cloning every file.
        if allow_btrfs_snapshot
            && crate::btrfs_snapshot::try_snapshot_seed(
                &self.repo_root,
                &self.pool_root,
                slot_dir,
                &self.base_oid,
            )?
        {
            // The seed index was built and refreshed by Git itself: its stat data is trusted.
            let btrfs_git = crate::slot_git_dir(slot_dir).unwrap_or_else(|| slot_dir.join(".git"));
            let _ = fs::write(
                btrfs_git.join(crate::index_stat_sync::STAT_TRUST_MARKER),
                b"1\n",
            );
            return Ok((true, t0.elapsed().as_millis(), None, None));
        }
        // Fast sibling slot cloning on macOS: if another idle slot (e.g. `slot-0`) is already warm
        // at the exact same `base_oid`, APFS `clonefile(2)` it into `slot_dir` in <15ms instead of
        // walking and cloning the entire host repository (~150ms).
        #[cfg(target_os = "macos")]
        {
            for idx in 0..8 {
                let sibling = self.pool_root.join(format!("slot-{idx}"));
                if sibling == slot_dir || !sibling.is_dir() {
                    continue;
                }
                let sib_lock_path = self.pool_root.join(format!("slot-{idx}.lock"));
                let Ok(sib_lock) = OpenOptions::new()
                    .create(true)
                    .read(true)
                    .write(true)
                    .truncate(false)
                    .open(&sib_lock_path)
                else {
                    continue;
                };
                if !try_flock_shared(&sib_lock) {
                    continue;
                }
                let sib_clean = slot_available(&sibling)
                    && slot_at_base(&sibling, &self.base_oid)
                    && fs::read_to_string(sibling.join(".vepo-skeleton-ready"))
                        .map(|s| s.trim() == self.base_oid)
                        .unwrap_or(false);
                if sib_clean {
                    if slot_dir.exists() {
                        let _ = remove_dir_all_one_fs(slot_dir);
                    }
                    if apfs_clonefile(&sibling, slot_dir).is_ok() {
                        let _ = fs::remove_file(slot_dir.join(".vepo-slot-cookie"));
                        let _ = fs::remove_file(slot_dir.join(".vepo-slot-meta"));
                        let sibling_git =
                            crate::slot_git_dir(&sibling).unwrap_or_else(|| sibling.join(".git"));
                        let slot_git = if sibling.join(".git").is_file() && sibling_git.is_dir() {
                            // Clone the sibling's private gitdir into our own `.git-slots/<slot>`
                            // and repoint `slot_dir/.git` so both Slots have independent gitdirs.
                            let dst_git = private_slot_git_dir(slot_dir);
                            if dst_git.exists() {
                                let _ = remove_dir_all_one_fs(&dst_git);
                            }
                            if let Some(parent) = dst_git.parent() {
                                let _ = fs::create_dir_all(parent);
                            }
                            if apfs_clonefile(&sibling_git, &dst_git).is_ok() {
                                let _ = fs::write(
                                    slot_dir.join(".git"),
                                    format!("gitdir: {}\n", dst_git.display()),
                                );
                                dst_git
                            } else if let Some((_, common_git)) = resolve_git_dirs(&self.repo_root)
                            {
                                init_isolated_slot_git(slot_dir, &common_git)
                                    .unwrap_or_else(|_| slot_dir.join(".git"))
                            } else {
                                slot_dir.join(".git")
                            }
                        } else {
                            crate::slot_git_dir(slot_dir).unwrap_or_else(|| slot_dir.join(".git"))
                        };
                        if let Some((_, common_git)) = resolve_git_dirs(&self.repo_root) {
                            ensure_slot_git_info_excludes(&slot_git, &common_git);
                        }
                        let _ = crate::python_venv::retarget_or_isolate_slot_venvs_filtered(
                            &self.repo_root,
                            &sibling,
                            slot_dir,
                            |name| self.has_tracked_under(Path::new(name)),
                        );
                        // The sibling's index vouches only for sibling files whose stat data
                        // is unchanged since Git (or a verified sync) recorded it; anything a
                        // previous user left behind fails that check and is re-verified.
                        let source = crate::index_stat_sync::StatSource::load_trusted_slot(
                            &sibling_git,
                            &sibling_git.join("index"),
                            &sibling,
                        );
                        drop(sib_lock);
                        let plan = IndexStatSyncPlan {
                            source,
                            exclude: Default::default(),
                        };
                        return Ok((false, t0.elapsed().as_millis(), None, Some(plan)));
                    }
                }
                drop(sib_lock);
            }
        }

        self.auto_prune_stale_pools();

        // O(1) rename old `slot_dir` to a sibling `.trash-*` path and reclaim it asynchronously
        // via a detached `rm -rf` (falling back to `remove_dir_all_par` if spawn fails) so rebuilding
        // a 3,000-file slot never blocks on APFS synchronous unlink latency (~200ms).
        let mut sync_trash_dir: Option<PathBuf> = None;
        if slot_dir.exists() {
            let nanos = std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .map(|d| d.as_nanos())
                .unwrap_or(0);
            let candidate = self
                .pool_root
                .join(format!(".trash-{}-{}", std::process::id(), nanos));
            if fs::rename(slot_dir, &candidate).is_ok() {
                if !spawn_rm_rf_one_fs(&candidate) {
                    sync_trash_dir = Some(candidate);
                }
            } else {
                remove_dir_all_par(slot_dir)?;
            }
        }
        fs::create_dir_all(slot_dir)?;

        let plan = std::thread::scope(|s| -> Result<Option<IndexStatSyncPlan>, ProjectError> {
            let _h_trash = sync_trash_dir
                .as_ref()
                .map(|td| s.spawn(move || remove_dir_all_par(td)));

            // Load the host index BEFORE any file is cloned: its stat data was recorded before
            // this build started, so a host file whose stat still matches it after the clone was
            // not modified in between and the clone holds that entry's blob.
            let h_stat_source = s.spawn(|| {
                resolve_git_dirs(&self.repo_root).and_then(|(host_git_dir, _)| {
                    crate::index_stat_sync::StatSource::load(
                        &host_git_dir.join("index"),
                        &self.repo_root,
                    )
                })
            });

            let h_ls_tree = if self.base_oid.len() == 40 {
                Some(s.spawn(|| {
                    crate::slot_head::git_command()
                        .arg("-C")
                        .arg(&self.repo_root)
                        .args(["ls-tree", "-r", "-z", "--name-only", &self.base_oid])
                        .output()
                        .ok()
                        .filter(|o| o.status.success())
                        .map(|o| {
                            o.stdout
                                .split(|&b| b == 0)
                                .filter(|s| !s.is_empty())
                                .map(|s| String::from_utf8_lossy(s).to_string())
                                .collect::<std::collections::HashSet<String>>()
                        })
                }))
            } else {
                None
            };
            fn parse_ancestors(stdout: &[u8]) -> std::collections::HashSet<PathBuf> {
                let mut anc = std::collections::HashSet::new();
                for raw in stdout.split(|&b| b == 0) {
                    if raw.is_empty() {
                        continue;
                    }
                    let s = String::from_utf8_lossy(raw);
                    let p = Path::new(s.trim_end_matches('/'));
                    anc.insert(p.to_path_buf());
                    let mut cur = p.parent();
                    while let Some(parent) = cur {
                        if parent.as_os_str().is_empty() {
                            break;
                        }
                        anc.insert(parent.to_path_buf());
                        cur = parent.parent();
                    }
                }
                anc
            }
            let h_ls_files = if cfg!(target_os = "macos") && self.base_oid.len() == 40 {
                Some(s.spawn(|| {
                    crate::slot_head::git_command()
                        .arg("-C")
                        .arg(&self.repo_root)
                        .args([
                            "ls-files",
                            "--others",
                            "--exclude-standard",
                            "--directory",
                            "-z",
                        ])
                        .output()
                        .ok()
                        .filter(|o| o.status.success())
                        .map(|o| parse_ancestors(&o.stdout))
                }))
            } else {
                None
            };
            let h_ls_ignored = if cfg!(target_os = "macos") && self.base_oid.len() == 40 {
                Some(s.spawn(|| {
                    crate::slot_head::git_command()
                        .arg("-C")
                        .arg(&self.repo_root)
                        .args([
                            "ls-files",
                            "--others",
                            "--ignored",
                            "--exclude-standard",
                            "--directory",
                            "-z",
                        ])
                        .output()
                        .ok()
                        .filter(|o| o.status.success())
                        .map(|o| parse_ancestors(&o.stdout))
                }))
            } else {
                None
            };
            let mut h_diff = if self.base_oid.len() == 40 {
                Some(s.spawn(|| {
                    crate::slot_head::git_command()
                        .arg("-C")
                        .arg(&self.repo_root)
                        .args(["diff", "-z", "--name-only", "--no-renames", &self.base_oid])
                        .output()
                        .ok()
                        .filter(|o| o.status.success())
                        .map(|o| o.stdout)
                }))
            } else {
                None
            };

            let tracked_at_base = h_ls_tree.and_then(|h| h.join().ok().flatten());
            let tracked_dirs: Option<std::collections::HashSet<PathBuf>> =
                tracked_at_base.as_ref().map(|tracked| {
                    let mut dirs = std::collections::HashSet::new();
                    for rel_str in tracked {
                        let mut cur = Path::new(rel_str).parent();
                        while let Some(parent) = cur {
                            if parent.as_os_str().is_empty() {
                                break;
                            }
                            if !dirs.insert(parent.to_path_buf()) {
                                break;
                            }
                            cur = parent.parent();
                        }
                    }
                    dirs
                });
            let dirty_ancestors = if tracked_at_base.is_some() {
                h_ls_files
                    .and_then(|h| h.join().ok().flatten())
                    .map(|mut anc| {
                        if let Some(ign) = h_ls_ignored.and_then(|h| h.join().ok().flatten()) {
                            anc.extend(ign);
                        }
                        // Never APFS-clone top-level runtime cache/log dirs wholesale even if they
                        // contain a tracked `.keep` file (e.g. Rails `tmp/.keep`, `log/.keep`).
                        anc.insert(PathBuf::from("tmp"));
                        anc.insert(PathBuf::from("log"));
                        anc
                    })
            } else {
                None
            };

            let mut files_to_clone: Vec<PathBuf> = Vec::new();
            let mut subtrees_to_clone: Vec<PathBuf> = Vec::new();
            let mut nm_dirs: Vec<PathBuf> = Vec::new();
            let mut dirs_to_create: BTreeSet<PathBuf> = BTreeSet::new();

            let skip_dirs = [
                ".git",
                ".vepo",
                ".pnpm-store",
                "venv",
                ".venv",
                ".worktrees",
                "worktrees",
                ".playwright-mcp",
                ".ruby-lsp",
                ".idea",
                ".build",
                ".wrangler",
                "DerivedData",
                ".terraform",
                ".astro",
                ".next",
                ".nuxt",
                ".turbo",
            ];

            let classifier = SplitPlaneClassifier::for_repo(&self.repo_root);

            progress.phase("scan");
            let mut scanned: u64 = 0;
            let mut it = WalkDir::new(&self.repo_root).into_iter();
            while let Some(entry_res) = it.next() {
                let entry = match entry_res {
                    Ok(e) => e,
                    Err(_) => continue,
                };
                scanned += 1;
                if scanned & 255 == 0 {
                    progress.tick("scan", scanned, 0);
                }
                let path = entry.path();
                if path == self.repo_root {
                    continue;
                }
                let name = entry.file_name().to_string_lossy();
                if entry.file_type().is_dir() {
                    if skip_dirs.contains(&name.as_ref()) {
                        let is_tracked_venv = (name == "venv" || name == ".venv")
                            && path.strip_prefix(&self.repo_root).ok().is_some_and(|rel| {
                                tracked_dirs
                                    .as_ref()
                                    .is_some_and(|tdirs| tdirs.contains(rel))
                            });
                        if !is_tracked_venv {
                            it.skip_current_dir();
                            continue;
                        }
                    }
                    if name == "node_modules" {
                        if let Ok(rel) = path.strip_prefix(&self.repo_root) {
                            let has_tracked = tracked_dirs
                                .as_ref()
                                .is_some_and(|tdirs| tdirs.contains(rel));
                            if !has_tracked {
                                nm_dirs.push(rel.to_path_buf());
                                it.skip_current_dir();
                                continue;
                            }
                        } else {
                            it.skip_current_dir();
                            continue;
                        }
                    }
                    if let Ok(rel) = path.strip_prefix(&self.repo_root) {
                        if let Some(ref tdirs) = tracked_dirs {
                            let rel_posix = rel.to_string_lossy().replace('\\', "/");
                            let keep_generated_dir =
                                name == "dist" || rel_posix == "app/javascript/routes";
                            if !tdirs.contains(rel) && !keep_generated_dir {
                                if !name.starts_with('.') && name != "tmp" && name != "log" {
                                    dirs_to_create.insert(rel.to_path_buf());
                                }
                                it.skip_current_dir();
                                continue;
                            }
                        }
                        if let Some(ref dirty) = dirty_ancestors {
                            if !dirty.contains(rel) {
                                if let Some(parent) = rel.parent() {
                                    if !parent.as_os_str().is_empty() {
                                        dirs_to_create.insert(parent.to_path_buf());
                                    }
                                }
                                subtrees_to_clone.push(rel.to_path_buf());
                                it.skip_current_dir();
                                continue;
                            }
                        }
                        dirs_to_create.insert(rel.to_path_buf());
                    }
                } else if let Ok(rel) = path.strip_prefix(&self.repo_root) {
                    // Never copy a linked worktree `.git` pointer file or stale host `*.tsbuildinfo`.
                    if name == ".git" || name.ends_with(".tsbuildinfo") {
                        continue;
                    }
                    if let Some(ref tracked) = tracked_at_base {
                        let rel_posix = rel.to_string_lossy().replace('\\', "/");
                        if !tracked.contains(&rel_posix)
                            && !classifier.is_cacheable_build_artifact(&rel_posix)
                        {
                            continue;
                        }
                    }
                    if let Some(p) = rel.parent() {
                        if !p.as_os_str().is_empty() {
                            dirs_to_create.insert(p.to_path_buf());
                        }
                    }
                    files_to_clone.push(rel.to_path_buf());
                }
            }

            progress.phase("mkdir");
            let total_dirs = dirs_to_create.len() as u64;
            for (idx, d) in dirs_to_create.iter().enumerate() {
                fs::create_dir_all(slot_dir.join(d))?;
                if (idx + 1) & 255 == 0 {
                    progress.tick("mkdir", (idx + 1) as u64, total_dirs);
                }
            }
            if !subtrees_to_clone.is_empty() {
                progress.phase("clone-subtrees");
                let total_subtrees = subtrees_to_clone.len() as u64;
                let done_subtrees = std::sync::atomic::AtomicU64::new(0);
                subtrees_to_clone.par_iter().for_each(|rel| {
                    let _ = apfs_clonefile(&self.repo_root.join(rel), &slot_dir.join(rel));
                    let done = done_subtrees.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1;
                    progress.tick("clone-subtrees", done, total_subtrees);
                });
            }

            // Test hook: a file holding how many files the copy may start so far, so tests
            // drive copy progress explicitly instead of through wall-clock delays. While it is
            // set, the host `git diff` is awaited before copying and `<gate>.copy-waiting` is
            // written, so a test can change host files after the diff but before the copy.
            let test_copy_gate = (std::env::var("VEPO_TEST_HOOKS").as_deref() == Ok("1"))
                .then(|| std::env::var_os("VEPO_TEST_COPY_GATE"))
                .flatten()
                .filter(|v| !v.is_empty())
                .map(PathBuf::from)
                .or_else(test_copy_gate_override);
            let mut early_diff: Option<Option<Vec<u8>>> = None;
            if let Some(gate) = &test_copy_gate {
                early_diff = Some(h_diff.take().and_then(|h| h.join().ok().flatten()));
                let mut waiting = gate.clone().into_os_string();
                waiting.push(".copy-waiting");
                let _ = fs::write(PathBuf::from(waiting), b"1");
            }

            if !files_to_clone.is_empty() {
                progress.phase("copy-files");
                let total_files = files_to_clone.len() as u64;
                let done_files = std::sync::atomic::AtomicU64::new(0);
                let gate_claimed = std::sync::atomic::AtomicU64::new(0);
                files_to_clone
                    .par_iter()
                    .try_for_each(|rel| -> std::io::Result<()> {
                        if let Some(gate) = &test_copy_gate {
                            let ticket =
                                gate_claimed.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1;
                            while fs::read_to_string(gate)
                                .ok()
                                .and_then(|v| v.trim().parse::<u64>().ok())
                                .unwrap_or(0)
                                < ticket
                            {
                                std::thread::sleep(std::time::Duration::from_millis(5));
                            }
                        }
                        let src = self.repo_root.join(rel);
                        let dst = slot_dir.join(rel);
                        let meta = fs::symlink_metadata(&src)?;
                        let res = if meta.file_type().is_symlink() {
                            let target = fs::read_link(&src)?;
                            #[cfg(unix)]
                            std::os::unix::fs::symlink(target, &dst)?;
                            Ok(())
                        } else {
                            clone_file_preserving_mtime(&src, &dst)
                        };
                        let done =
                            done_files.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1;
                        progress.tick("copy-files", done, total_files);
                        res
                    })?;
            }

            if !nm_dirs.is_empty() {
                progress.phase("node-modules");
                let total_nm = nm_dirs.len() as u64;
                for (idx, nm_rel) in nm_dirs.iter().enumerate() {
                    self.project_node_modules(
                        &self.repo_root.join(nm_rel),
                        &slot_dir.join(nm_rel),
                    )?;
                    progress.tick("node-modules", (idx + 1) as u64, total_nm);
                }
            }

            let _ = crate::python_venv::isolate_slot_venvs_filtered(
                &self.repo_root,
                slot_dir,
                |name| self.has_tracked_under(Path::new(name)),
            );

            // Create an isolated worktree-style `.git` file (`gitdir: <pool>/.git-slots/<slot>`)
            // backed by `objects/info/alternates` and a private `[include]` config (zero symlinks
            // into the host repo's `.git/`) so Git, Claude Code, and editors treat the Slot as a
            // real isolated worktree whose config/refs/objects never mutate the host repository.
            progress.phase("git-index");
            if let Some((host_git_dir, common_git)) = resolve_git_dirs(&self.repo_root) {
                if let Ok(slot_git) = init_isolated_slot_git(slot_dir, &common_git) {
                    let host_head_matches = current_git_head_oid(&self.repo_root).as_deref()
                        == Some(self.base_oid.as_str());
                    let head_content = if host_head_matches {
                        fs::read_to_string(host_git_dir.join("HEAD"))
                            .unwrap_or_else(|_| format!("{}\n", self.base_oid))
                    } else if self.base_oid.len() == 40 {
                        format!("{}\n", self.base_oid)
                    } else {
                        fs::read_to_string(host_git_dir.join("HEAD"))
                            .unwrap_or_else(|_| "ref: refs/heads/main\n".into())
                    };
                    freeze_slot_git_head(&slot_git, &common_git, &head_content, &self.base_oid);
                }
            }

            // Hydrate any tracked paths that differ between the host working tree and `self.base_oid`
            // (covers BOTH non-HEAD bases like `--base origin/master` AND dirty uncommitted host edits!),
            // reusing the `git diff` output that already ran concurrently above.
            let mut hydrated: std::collections::HashSet<String> = Default::default();
            let diff_out = match early_diff {
                Some(d) => d,
                None => h_diff.and_then(|h| h.join().ok().flatten()),
            };
            if let Some(diff_stdout) = diff_out {
                if !diff_stdout.is_empty() {
                    self.hydrate_non_head_base_from_diff(slot_dir, &diff_stdout, progress)?;
                    hydrated.extend(
                        diff_stdout
                            .split(|&b| b == 0)
                            .filter(|r| !r.is_empty())
                            .map(|r| String::from_utf8_lossy(r).into_owned()),
                    );
                }
            }
            // Always build a cold index from the base. Even an empty diff against
            // the working files can hide staged-only bytes in the host index.
            // The host still supplies verified stat hints for matching blobs.
            let slot_git = crate::slot_git_dir(slot_dir).unwrap_or_else(|| slot_dir.join(".git"));
            let mut index_ok = true;
            if slot_git.is_dir() {
                index_ok = crate::slot_head::git_command()
                    .arg("--git-dir")
                    .arg(&slot_git)
                    .arg("--work-tree")
                    .arg(slot_dir)
                    .args(["read-tree", read_tree_target(&self.base_oid)])
                    .output()
                    .is_ok_and(|o| o.status.success());
            }
            if !index_ok && is_full_git_oid(&self.base_oid) {
                return Err(ProjectError::Backend(
                    "failed to initialize Slot index from base".into(),
                ));
            }
            // `mount()` refreshes the index stat cache after its own writes (cloned files have
            // new inodes/ctimes and `read-tree` zeroes stat data, so otherwise the first `git
            // status` re-hashes every tracked file). Hydrated paths were written from base blobs,
            // not cloned from the host, so the host index may not vouch for them; the content
            // check still can. If `read-tree` failed, the index is not at `self.base_oid`:
            // leave it alone.
            let source = h_stat_source
                .join()
                .ok()
                .flatten()
                .map(|src| src.without_paths(hydrated));
            Ok(index_ok.then_some(IndexStatSyncPlan {
                source,
                exclude: Default::default(),
            }))
        })?;

        fs::write(&marker, self.base_oid.as_bytes())?;
        Ok((true, t0.elapsed().as_millis(), None, plan))
    }

    fn hydrate_non_head_base_from_diff(
        &self,
        slot_dir: &Path,
        diff_stdout: &[u8],
        progress: &crate::StartupProgress,
    ) -> Result<(), ProjectError> {
        let entries: Vec<&[u8]> = diff_stdout
            .split(|&b| b == 0)
            .filter(|r| !r.is_empty())
            .collect();
        let total = entries.len() as u64;
        if total > 0 {
            progress.phase("hydrate-base");
        }
        for (idx, raw) in entries.into_iter().enumerate() {
            let rel = String::from_utf8_lossy(raw);
            let rel = rel.as_ref();
            let Ok(clean_rel) = validate_rel_path(rel) else {
                continue;
            };
            let dst = slot_dir.join(&clean_rel);
            let _ = fs::remove_file(&dst);
            #[cfg(unix)]
            if let Some(target) =
                vepo_direct::git_link_bytes(&self.repo_root, &self.base_oid, &clean_rel)?
            {
                use std::os::unix::ffi::OsStrExt;
                if let Some(p) = dst.parent() {
                    fs::create_dir_all(p)?;
                }
                std::os::unix::fs::symlink(std::ffi::OsStr::from_bytes(&target), &dst)?;
                progress.tick("hydrate-base", (idx + 1) as u64, total);
                continue;
            }
            if let Ok(Some((bytes, exec))) =
                vepo_direct::read_file_from_git_oid(&self.repo_root, &self.base_oid, &clean_rel)
            {
                if let Some(p) = dst.parent() {
                    let _ = fs::create_dir_all(p);
                }
                fs::write(&dst, &bytes)?;
                #[cfg(unix)]
                if exec {
                    use std::os::unix::fs::PermissionsExt;
                    let _ = fs::set_permissions(&dst, fs::Permissions::from_mode(0o755));
                }
            }
            progress.tick("hydrate-base", (idx + 1) as u64, total);
        }
        Ok(())
    }

    fn project_node_modules(&self, src_nm: &Path, dst_nm: &Path) -> std::io::Result<()> {
        fs::create_dir_all(dst_nm)?;
        let ephemeral = [".vite", ".vite-temp", ".cache"];

        for entry in fs::read_dir(src_nm)? {
            let entry = entry?;
            let name = entry.file_name();
            let name_str = name.to_string_lossy();
            let src_e = entry.path();
            let dst_e = dst_nm.join(&name);

            if ephemeral.contains(&name_str.as_ref()) {
                fs::create_dir_all(&dst_e)?;
                continue;
            }
            if name_str == ".pnpm" {
                #[cfg(unix)]
                std::os::unix::fs::symlink(&src_e, &dst_e)?;
                continue;
            }
            let ft = entry.file_type()?;
            // Materialize `.bin` locally (cloning shims/symlinks) so `pnpm` never hits Seatbelt
            // EPERM trying to rewrite shims through a symlink pointing back into `<repo_root>`.
            if (name_str == ".bin" || name_str.starts_with('@')) && ft.is_dir() {
                self.project_node_modules(&src_e, &dst_e)?;
                continue;
            }
            if ft.is_symlink() {
                let target = fs::read_link(&src_e)?;
                let target_str = target.to_string_lossy();
                #[cfg(unix)]
                if target_str.contains(".pnpm/") {
                    let resolved = fs::canonicalize(&src_e).unwrap_or(src_e);
                    std::os::unix::fs::symlink(resolved, &dst_e)?;
                } else {
                    std::os::unix::fs::symlink(target, &dst_e)?;
                }
            } else if ft.is_file() {
                apfs_clonefile(&src_e, &dst_e)?;
            } else {
                #[cfg(unix)]
                std::os::unix::fs::symlink(&src_e, &dst_e)?;
            }
        }
        Ok(())
    }

    /// Seed `cargo-target/<repo_hash8>/slot-N` from the warmest existing Cargo target dir (primary
    /// `repo_root/target` or a sibling slot) when it is empty/missing. See `crate::cargo_target`.
    fn seed_cargo_target_dir(&self, slot_index: usize) {
        if self.repo_root.join("Cargo.toml").is_file() {
            let _ = crate::cargo_target::prepare_slot_cargo_target_dir(&self.repo_root, slot_index);
        }
    }

    fn snapshot_source_tree(slot_dir: &Path) -> BTreeMap<String, (u64, i128)> {
        type SnapChunks = std::sync::Mutex<Vec<Vec<(String, (u64, i128))>>>;
        fn walk_dir_par(dir: &Path, rel_prefix: &str, depth: usize, out: &SnapChunks) {
            const SKIP: &[&str] = &[
                ".git",
                ".vepo",
                "node_modules",
                "target",
                ".pnpm-store",
                "venv",
                ".venv",
            ];
            const MARKERS: &[&str] = vepo_core::SLOT_MARKER_FILES;
            let Ok(rd) = fs::read_dir(dir) else {
                return;
            };
            let mut local = Vec::new();
            let mut subdirs: Vec<(PathBuf, String)> = Vec::new();
            for entry in rd.flatten() {
                let name = entry.file_name();
                let ns = name.to_string_lossy();
                if depth == 0 && MARKERS.contains(&ns.as_ref()) {
                    continue;
                }
                let Ok(ft) = entry.file_type() else {
                    continue;
                };
                if ft.is_dir() {
                    if !SKIP.contains(&ns.as_ref()) {
                        let sub_rel = if rel_prefix.is_empty() {
                            ns.into_owned()
                        } else {
                            let mut s = String::with_capacity(rel_prefix.len() + 1 + ns.len());
                            s.push_str(rel_prefix);
                            s.push('/');
                            s.push_str(&ns);
                            s
                        };
                        subdirs.push((entry.path(), sub_rel));
                    }
                    continue;
                }
                if ft.is_file() {
                    if let Ok(meta) = entry.metadata() {
                        let mtime = meta
                            .modified()
                            .ok()
                            .and_then(|t| t.duration_since(std::time::UNIX_EPOCH).ok())
                            .map(|d| d.as_nanos() as i128)
                            .unwrap_or(0);
                        #[cfg(unix)]
                        let exec_bit: i128 = {
                            use std::os::unix::fs::PermissionsExt;
                            if meta.permissions().mode() & 0o111 != 0 {
                                1
                            } else {
                                0
                            }
                        };
                        #[cfg(not(unix))]
                        let exec_bit: i128 = 0;
                        let rel = if rel_prefix.is_empty() {
                            ns.into_owned()
                        } else {
                            let mut s = String::with_capacity(rel_prefix.len() + 1 + ns.len());
                            s.push_str(rel_prefix);
                            s.push('/');
                            s.push_str(&ns);
                            s
                        };
                        local.push((rel, (meta.len(), (mtime << 2) | (exec_bit << 1))));
                    }
                } else if ft.is_symlink() {
                    let p = entry.path();
                    if let Ok(target) = fs::read_link(&p) {
                        let h = blake3::hash(target.to_string_lossy().as_bytes());
                        let b = h.as_bytes();
                        let sig = i128::from_le_bytes([
                            b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], b[9], b[10],
                            b[11], b[12], b[13], b[14], 0,
                        ]);
                        let rel = if rel_prefix.is_empty() {
                            ns.into_owned()
                        } else {
                            let mut s = String::with_capacity(rel_prefix.len() + 1 + ns.len());
                            s.push_str(rel_prefix);
                            s.push('/');
                            s.push_str(&ns);
                            s
                        };
                        local.push((rel, (u64::MAX, (sig << 2) | 1)));
                    }
                }
            }
            if !local.is_empty() {
                if let Ok(mut g) = out.lock() {
                    g.push(local);
                }
            }
            if subdirs.len() > 1 && depth < 4 {
                subdirs.par_iter().for_each(|(sub, sub_rel)| {
                    walk_dir_par(sub, sub_rel, depth + 1, out);
                });
            } else {
                for (sub, sub_rel) in &subdirs {
                    walk_dir_par(sub, sub_rel, depth + 1, out);
                }
            }
        }

        let collected = std::sync::Mutex::new(Vec::new());
        walk_dir_par(slot_dir, "", 0, &collected);
        let mut snap = BTreeMap::new();
        if let Ok(chunks) = collected.into_inner() {
            for chunk in chunks {
                for (k, v) in chunk {
                    snap.insert(k, v);
                }
            }
        }
        snap
    }

    /// Return the subset of `paths` that are tracked in the current base (`self.base_oid`).
    /// Used to guard `force_remove_index_entries` and `.vepo-slot-intent-added` so a stale
    /// intent-to-add entry that outlived a base change never removes a real tracked index entry.
    fn base_tracked_paths(&self, paths: &[String]) -> BTreeSet<String> {
        let mut tracked = BTreeSet::new();
        if paths.is_empty() {
            return tracked;
        }
        if self.base_oid.len() == 40 {
            if let Some(entries) =
                vepo_direct::read_entries_from_git_oid(&self.repo_root, &self.base_oid, paths)
            {
                for (path, entry) in paths.iter().zip(entries) {
                    if entry.is_some() {
                        tracked.insert(path.clone());
                    }
                }
                return tracked;
            }
        }
        for path in paths {
            if vepo_direct::read_base_file(&self.repo_root, Some(&self.base_oid), path)
                .ok()
                .flatten()
                .is_some()
            {
                tracked.insert(path.clone());
            }
        }
        tracked
    }
}

impl Projector for MacWarmSkeletonProjector {
    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError> {
        Self::check_external_deps(view)?;
        let delta_touched: std::collections::HashSet<String> =
            view.touched_paths().into_iter().collect();
        let progress = crate::StartupProgress::new(opts.startup_progress_path.clone());
        let t_acq = Instant::now();
        let (slot_index, slot_dir, slot_lock) = self.acquire_slot(&delta_touched)?;
        crate::trace_slot_phase("mount_acquire_slot", t_acq);
        let seed_start = Instant::now();
        let allow_btrfs_snapshot = crate::btrfs_snapshot::is_enabled()
            && crate::btrfs_snapshot::is_source_only_eligible(&self.repo_root, view, opts);
        let (is_cold_rebuild, cold_ms, mut pending_index_child, mut index_stat_plan) =
            self.ensure_slot_warm(&slot_dir, &progress, allow_btrfs_snapshot)?;
        crate::trace_slot_phase("skeleton", seed_start);
        let t0 = Instant::now();

        // Single-pass depth-3 scan of host repo for both `dist/` and nested `node_modules/`.
        // If the host built workspace `dist/` directories AFTER this skeleton was warmed,
        // APFS-clone any missing `dist/` dir into the slot, and pass discovered nested
        // `node_modules/` to `sync_slot_deps_with_host_scan` so we never walk the host twice.
        let t_dist = Instant::now();
        let host_nested_nm = if !is_cold_rebuild {
            let (host_dists, nested_nm) = Self::scan_host_depth3_dirs(&self.repo_root);
            for rel in host_dists {
                let dst_dist = slot_dir.join(&rel);
                if !dst_dist.exists() {
                    if let Some(parent) = dst_dist.parent() {
                        let _ = fs::create_dir_all(parent);
                    }
                    let _ = apfs_clonefile(&self.repo_root.join(&rel), &dst_dist);
                }
            }
            Some(nested_nm)
        } else {
            None
        };

        crate::trace_slot_phase("mount_host_dist_walk", t_dist);

        // CoW-seed `CARGO_TARGET_DIR` for Rust repos if `cargo-target/<repo_hash8>/slot-N` is empty/missing.
        let t_cargo = Instant::now();
        self.seed_cargo_target_dir(slot_index);
        crate::trace_slot_phase("mount_cargo_target_seed", t_cargo);

        // Refresh declared `sync_files` (supporting globs like `**/.env`, `config/credentials/*.key`),
        // or run an O(1) fast check for untracked local secret/config files when `sync_files` is empty.
        let t_sync_files = Instant::now();
        let sync_paths = self.sync_paths(&opts.sync_files, &delta_touched);
        for clean in &sync_paths {
            let src = self.repo_root.join(clean);
            let dst = slot_dir.join(clean);
            if src.is_file() {
                let unchanged = dst.is_file() && fs::read(&src).ok() == fs::read(&dst).ok();
                if !unchanged {
                    let _ = fs::remove_file(&dst);
                    if let Some(parent) = dst.parent() {
                        let _ = fs::create_dir_all(parent);
                    }
                    let _ = apfs_clonefile(&src, &dst);
                }
            }
        }

        crate::trace_slot_phase("mount_sync_files", t_sync_files);

        // Mark slot dirty BEFORE mutating so a crash mid-run triggers a clean rebuild next time.
        let t_overlay = Instant::now();
        fs::write(slot_dir.join(".vepo-slot-dirty"), b"dirty")?;

        // Load any previously projected paths left in this slot for incremental swap.
        let applied_marker = slot_dir.join(".vepo-slot-applied");
        let prev_applied: BTreeSet<String> = fs::read_to_string(&applied_marker)
            .ok()
            .map(|s| {
                s.lines()
                    .map(str::trim)
                    .filter(|l| !l.is_empty())
                    .map(str::to_string)
                    .collect()
            })
            .unwrap_or_default();

        // An ignored installation may still contain links to the host.
        // Detach it before writing Delta files or retiring the previous
        // overlay. The post-overlay refresh respects Delta-owned paths.
        let mut detached = BTreeSet::new();
        for raw in delta_touched.iter().chain(prev_applied.iter()) {
            if !raw.contains("node_modules") {
                continue;
            }
            let clean = validate_rel_path(raw)?;
            let rel = Path::new(&clean);
            let Some(modules) = rel
                .ancestors()
                .filter(|p| p.file_name().is_some_and(|n| n == "node_modules"))
                .last()
            else {
                continue;
            };
            if modules
                .ancestors()
                .skip(1)
                .any(|p| slot_dir.join(p).is_symlink())
            {
                return Err(ProjectError::Backend(format!(
                    "Cannot overlay dependencies through a linked parent: {clean}"
                )));
            }
            if detached.insert(modules.to_owned()) && !self.has_tracked_under(modules) {
                let src = self.repo_root.join(modules);
                let dst = slot_dir.join(modules);
                if src.is_dir() {
                    replace_writable_modules(&self.repo_root, &slot_dir, &src, &dst)?;
                } else {
                    remove_dir_all_par(&dst)?;
                }
                fs::write(slot_dir.join(".vepo-slot-dep-key"), "writable")?;
            }
        }
        let mut applied_paths = Vec::new();
        let mut new_applied_set: BTreeSet<String> = BTreeSet::new();

        // 1. Overlay any cached per-Delta build artifacts (e.g. `dist/`) via zero-copy clonefile!
        if let Some(art_dir) = &opts.artifact_overlay_dir {
            if art_dir.is_dir() {
                for entry in WalkDir::new(art_dir).into_iter().flatten() {
                    if !entry.file_type().is_file() {
                        continue;
                    }
                    let Ok(rel_p) = entry.path().strip_prefix(art_dir) else {
                        continue;
                    };
                    let rel_str = rel_p.to_string_lossy().replace('\\', "/");
                    let Ok(clean_rel) = validate_rel_path(&rel_str) else {
                        continue;
                    };
                    check_module_parents(&slot_dir, &clean_rel)?;
                    let dst = slot_dir.join(&clean_rel);
                    if dst.exists() || dst.symlink_metadata().is_ok() {
                        let _ = fs::remove_file(&dst);
                    }
                    if let Some(parent) = dst.parent() {
                        let _ = fs::create_dir_all(parent);
                    }
                    let _ = apfs_clonefile(entry.path(), &dst);
                    new_applied_set.insert(clean_rel.clone());
                    applied_paths.push(clean_rel);
                }
            }
        }

        // 2. Project Delta source files incrementally: skip rewriting files whose bytes
        // already match the slot so `cargo`, `tsc`, and `vite` preserve mtimes for true warm builds!
        let mut newly_added_paths: Vec<String> = Vec::new();
        let use_git_base_for_new = self.base_oid.len() == 40;
        for raw_rel in view.touched_paths() {
            // Defense-in-depth: never allow a path outside slot_dir!
            let rel = validate_rel_path(&raw_rel)?;
            check_module_parents(&slot_dir, &rel)?;
            let dst = slot_dir.join(&rel);
            let mut exists_in_delta = false;
            if let Some(sym_target) = view.projected_link(&rel)? {
                exists_in_delta = true;
                let unchanged = fs::read_link(&dst)
                    .map(|cur| cur.as_os_str() == sym_target.as_os_str())
                    .unwrap_or(false);
                if !unchanged {
                    if dst.exists() || dst.symlink_metadata().is_ok() {
                        let _ = fs::remove_file(&dst);
                    }
                    if let Some(parent) = dst.parent() {
                        fs::create_dir_all(parent)?;
                    }
                    #[cfg(unix)]
                    std::os::unix::fs::symlink(&sym_target, &dst)?;
                    #[cfg(not(unix))]
                    fs::write(&dst, sym_target.as_os_str().as_encoded_bytes())?;
                }
            } else if let Some((bytes, executable)) = view.read_file(&rel)? {
                exists_in_delta = true;
                let bytes_unchanged = dst.symlink_metadata().is_ok_and(|m| m.is_file())
                    && fs::read(&dst)
                        .map(|existing| existing == bytes)
                        .unwrap_or(false);
                if !bytes_unchanged {
                    let prev_mtime = fs::metadata(&dst).ok().and_then(|m| m.modified().ok());
                    if dst.exists() || dst.symlink_metadata().is_ok() {
                        let _ = fs::remove_file(&dst);
                    }
                    if let Some(parent) = dst.parent() {
                        fs::create_dir_all(parent)?;
                    }
                    fs::write(&dst, &bytes)?;
                    // Spec §3.3 & §9 #3: guarantee strictly monotonic mtime on changed/rewound files
                    // so incremental compilers (cargo/tsc/make) always recompile affected targets.
                    if let Some(prev) = prev_mtime {
                        if let Ok(cur) = fs::metadata(&dst).and_then(|m| m.modified()) {
                            if cur <= prev {
                                if let Ok(f) = OpenOptions::new().write(true).open(&dst) {
                                    let _ =
                                        f.set_modified(prev + std::time::Duration::from_millis(1));
                                }
                            }
                        }
                    }
                }
                #[cfg(unix)]
                {
                    use std::os::unix::fs::PermissionsExt;
                    let cur_exec = fs::metadata(&dst)
                        .map(|m| m.permissions().mode() & 0o111 != 0)
                        .unwrap_or(false);
                    if cur_exec != executable {
                        let mode = if executable { 0o755 } else { 0o644 };
                        let _ = fs::set_permissions(&dst, fs::Permissions::from_mode(mode));
                    }
                }
            } else if dst.exists() || dst.symlink_metadata().is_ok() {
                let _ = fs::remove_file(&dst);
                prune_empty_parents(&slot_dir, &dst);
            }
            if exists_in_delta && use_git_base_for_new {
                let in_base =
                    vepo_direct::read_file_from_git_oid(&self.repo_root, &self.base_oid, &rel)
                        .ok()
                        .flatten()
                        .is_some();
                if !in_base {
                    newly_added_paths.push(rel.clone());
                }
            }
            new_applied_set.insert(rel.clone());
            applied_paths.push(rel);
        }

        let rendered_env = opts.virtual_env_file.clone().or_else(|| {
            vepo_core::VepoConfig::render_env_map(
                &opts.env_templates,
                slot_index,
                opts.delta_name.as_deref().unwrap_or("delta"),
            )
        });
        if let Some(env_content) = &rendered_env {
            let env_path = slot_dir.join(".env");
            let existing = if env_path.is_file() {
                fs::read_to_string(&env_path).ok()
            } else {
                None
            };
            let merged = match existing.as_deref() {
                Some(prev) => merge_env_content(prev, env_content),
                None => env_content.clone(),
            };
            let unchanged = existing.as_deref() == Some(merged.as_str());
            if !unchanged {
                let _ = fs::remove_file(&env_path);
                fs::write(&env_path, &merged)?;
            }
            new_applied_set.insert(".env".to_string());
            applied_paths.push(".env".to_string());
        }

        // 3. Restore any paths from the PREVIOUS delta in this slot that are no longer touched.
        let stale_prev: Vec<String> = prev_applied.difference(&new_applied_set).cloned().collect();
        if !stale_prev.is_empty() {
            // Invalidate `*.tsbuildinfo` across delta swaps so `tsc --build` never skips emitting `dist/`.
            if slot_dir.join("tsconfig.json").exists() {
                for entry in WalkDir::new(&slot_dir).max_depth(4).into_iter().flatten() {
                    if entry.file_type().is_file()
                        && entry
                            .file_name()
                            .to_string_lossy()
                            .ends_with(".tsbuildinfo")
                    {
                        let _ = fs::remove_file(entry.path());
                    }
                }
            }
            let use_git_base = self.base_oid.len() == 40;
            let clean_stale: Vec<String> = stale_prev
                .iter()
                .filter_map(|rel| validate_rel_path(rel).ok())
                .collect();
            let base_entries: Option<Vec<Option<vepo_direct::GitTreeEntry>>> =
                if use_git_base && !clean_stale.is_empty() {
                    vepo_direct::read_entries_from_git_oid(
                        &self.repo_root,
                        &self.base_oid,
                        &clean_stale,
                    )
                } else {
                    None
                };
            for (idx, clean_rel) in clean_stale.iter().enumerate() {
                check_module_parents(&slot_dir, clean_rel)?;
                let dst = slot_dir.join(clean_rel);
                if fs::symlink_metadata(&dst).is_ok_and(|m| m.is_dir()) {
                    let _ = fs::remove_dir_all(&dst);
                } else {
                    let _ = fs::remove_file(&dst);
                }
                if use_git_base {
                    match base_entries
                        .as_ref()
                        .and_then(|v| v.get(idx))
                        .and_then(|o| o.as_ref())
                    {
                        Some(vepo_direct::GitTreeEntry::File { bytes, executable }) => {
                            if let Some(p) = dst.parent() {
                                let _ = fs::create_dir_all(p);
                            }
                            let _ = fs::write(&dst, bytes);
                            #[cfg(unix)]
                            if *executable {
                                use std::os::unix::fs::PermissionsExt;
                                let _ =
                                    fs::set_permissions(&dst, fs::Permissions::from_mode(0o755));
                            }
                        }
                        #[cfg(unix)]
                        Some(vepo_direct::GitTreeEntry::Symlink { target }) => {
                            if let Some(p) = dst.parent() {
                                let _ = fs::create_dir_all(p);
                            }
                            let _ = std::os::unix::fs::symlink(target, &dst);
                        }
                        _ => {}
                    }
                } else {
                    let src = self.repo_root.join(clean_rel);
                    if let Ok(meta) = fs::symlink_metadata(&src) {
                        if let Some(p) = dst.parent() {
                            let _ = fs::create_dir_all(p);
                        }
                        #[cfg(unix)]
                        if meta.file_type().is_symlink() {
                            if let Ok(target) = fs::read_link(&src) {
                                let _ = std::os::unix::fs::symlink(target, &dst);
                            }
                            continue;
                        }
                        if meta.is_file() {
                            let _ = apfs_clonefile(&src, &dst);
                        }
                    }
                }
                // A path the previous Delta added (absent from the base) is now gone: drop the
                // directories it alone needed so the next line of work does not inherit them.
                if fs::symlink_metadata(&dst).is_err() {
                    prune_empty_parents(&slot_dir, &dst);
                }
            }
        }

        crate::trace_slot_phase("mount_delta_overlay", t_overlay);

        // Ensure `slot_dir/node_modules` matches the Delta's declared dependency identity (`dep_env_key`).
        progress.phase("deps");
        let t_deps = Instant::now();
        self.sync_slot_deps_with_host_scan(&slot_dir, view, opts, host_nested_nm.as_ref())?;
        crate::trace_slot_phase("mount_sync_deps", t_deps);

        // Allow ephemeral writes inside the slot even under `--no-capture` / `vepo verify`
        // (needed by `pnpm` `_tmp_*`, `tsc` `.tsbuildinfo`, `cargo` `.cargo-lock`), while still
        // skipping lifting and reverting all slot writes cleanly on unmount.
        let readonly_slot = opts.readonly_slot;
        let t_pre_snap = Instant::now();
        let pre_snapshot = if readonly_slot || opts.skip_pre_snapshot {
            BTreeMap::new()
        } else {
            Self::snapshot_source_tree(&slot_dir)
        };
        crate::trace_slot_phase("mount_pre_snapshot", t_pre_snap);

        // Wait for any in-flight `git update-index` / `git read-tree` from `roll_forward_slot`
        // BEFORE returning the checkout to `exec()`, so `slot_dir/.git/index` is guaranteed
        // consistent while its latency stayed overlapped with `mount()` + `snapshot_source_tree`.
        if let Some(pending) = pending_index_child.as_mut() {
            let wait_start = Instant::now();
            let ok = pending.child.wait().map(|s| s.success()).unwrap_or(false);
            crate::trace_slot_phase("index_wait", wait_start);
            // Only a `read-tree` that succeeded leaves an index at `self.base_oid` whose stat
            // data (all zero) is worth refreshing.
            let read_tree_ok = if !ok && pending.used_update_index {
                crate::slot_head::git_command()
                    .arg("-C")
                    .arg(&slot_dir)
                    .args(["read-tree", read_tree_target(&self.base_oid)])
                    .stdout(std::process::Stdio::null())
                    .stderr(std::process::Stdio::null())
                    .status()
                    .is_ok_and(|s| s.success())
            } else {
                ok && !pending.used_update_index
            };
            if !ok && !read_tree_ok {
                if let Some(prev) = &pending.prev_index {
                    let _ = fs::remove_file(prev);
                }
                return Err(ProjectError::Backend(
                    "failed to update Slot index to new base".into(),
                ));
            }
            if read_tree_ok {
                // The pre-`read-tree` index vouches for Slot files left untouched since Git (or
                // a verified sync) recorded their stat data.
                let source = pending
                    .prev_index
                    .as_ref()
                    .and_then(|prev| crate::index_stat_sync::StatSource::load(prev, &slot_dir));
                index_stat_plan = Some(IndexStatSyncPlan {
                    source,
                    exclude: Default::default(),
                });
            }
            if let Some(prev) = &pending.prev_index {
                let _ = fs::remove_file(prev);
            }
        }
        // Refresh the index stat cache only for entries whose Slot file provably holds the
        // entry's blob. Every path this mount wrote from something other than the base blob
        // (Delta files, artifact overlays, sync files, the rendered `.env`, restored paths) is
        // excluded outright; everything else is verified per entry.
        #[cfg(test)]
        if TEST_PAUSE_BEFORE_INDEX_SYNC.with(|p| p.get()) {
            // Let every file written so far become non-racy, so Git's own racy-timestamp check
            // cannot hide a wrongly recorded entry from the test.
            std::thread::sleep(std::time::Duration::from_millis(1100));
        }
        if let Some(mut plan) = index_stat_plan.take() {
            let t_stat = Instant::now();
            plan.exclude.extend(delta_touched.iter().cloned());
            plan.exclude.extend(applied_paths.iter().cloned());
            plan.exclude.extend(sync_paths.iter().cloned());
            plan.exclude.extend(stale_prev.iter().cloned());
            plan.exclude.insert(".env".to_string());
            crate::index_stat_sync::sync_slot_index_stats(
                &slot_dir,
                plan.source.as_ref(),
                &plan.exclude,
            );
            crate::trace_slot_phase("mount_index_stat_sync", t_stat);
        }

        // Register newly added Delta files as intent-to-add in `slot_dir/.git/index` so tools like
        // `git ls-files` see them (zero `git` spawns when no new files were added or left behind).
        let t_intent = Instant::now();
        let intent_marker = slot_dir.join(".vepo-slot-intent-added");
        let prev_intent: BTreeSet<String> = fs::read_to_string(&intent_marker)
            .ok()
            .map(|s| {
                s.lines()
                    .map(str::trim)
                    .filter(|l| !l.is_empty())
                    .map(str::to_string)
                    .collect()
            })
            .unwrap_or_default();
        let new_intent_set: BTreeSet<String> = newly_added_paths.iter().cloned().collect();
        let raw_stale_intent: Vec<String> =
            prev_intent.difference(&new_intent_set).cloned().collect();
        let base_tracked_stale = self.base_tracked_paths(&raw_stale_intent);
        let stale_intent: Vec<String> = raw_stale_intent
            .into_iter()
            .filter(|p| !base_tracked_stale.contains(p))
            .collect();
        let added_intent: Vec<String> = new_intent_set.difference(&prev_intent).cloned().collect();
        if (!stale_intent.is_empty() || !added_intent.is_empty())
            && crate::slot_git_dir(&slot_dir).is_some_and(|g| g.join("index").is_file())
        {
            let failed_removals = force_remove_index_entries(&slot_dir, &stale_intent);
            if !added_intent.is_empty() {
                if let (Some(slot_git), Some((_, common_git))) = (
                    crate::slot_git_dir(&slot_dir),
                    resolve_git_dirs(&self.repo_root),
                ) {
                    ensure_slot_git_info_excludes(&slot_git, &common_git);
                }
                for chunk in added_intent.chunks(256) {
                    let _ = crate::slot_head::git_command()
                        .arg("-C")
                        .arg(&slot_dir)
                        .args(["add", "--intent-to-add", "--"])
                        .args(chunk)
                        .stdout(std::process::Stdio::null())
                        .stderr(std::process::Stdio::null())
                        .status();
                }
            }
            // Keep any stale entry Git failed to remove in the marker, so the next mount
            // retries it instead of leaving it in the index for good (a stray ` D`).
            let mut keep: Vec<String> = newly_added_paths.clone();
            keep.extend(failed_removals);
            if !keep.is_empty() {
                let _ = fs::write(&intent_marker, keep.join("\n"));
            } else {
                let _ = fs::remove_file(&intent_marker);
            }
        } else if !base_tracked_stale.is_empty() {
            // Base-tracked entries were dropped from the stale set without touching the index;
            // rewrite or remove the marker so they never persist.
            if !newly_added_paths.is_empty() {
                let _ = fs::write(&intent_marker, newly_added_paths.join("\n"));
            } else {
                let _ = fs::remove_file(&intent_marker);
            }
        } else if intent_marker.exists() && newly_added_paths.is_empty() {
            let _ = fs::remove_file(&intent_marker);
        }
        crate::trace_slot_phase("mount_intent_to_add", t_intent);

        Ok(MountedCheckout {
            mount_path: slot_dir,
            canonical_path: self.repo_root.clone(),
            applied_paths,
            deleted_paths: Vec::new(),
            pre_snapshot,
            upper_dir: None,
            work_dir: None,
            cold_ms,
            mount_ms: t0.elapsed().as_millis(),
            warmth: if is_cold_rebuild {
                vepo_core::events::RunWarmth::Cold
            } else {
                vepo_core::events::RunWarmth::Warm
            },
            slot_index,
            readonly_slot,
            slot_lock: Some(slot_lock),
            captured_changed_paths: std::sync::Arc::new(std::sync::Mutex::new(None)),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
            no_sandbox: opts.no_sandbox,
            direct_seatbelt: opts.direct_seatbelt,
        })
    }

    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        extra_env: &BTreeMap<String, String>,
        readonly_paths: &[String],
    ) -> Result<ExecReport, ProjectError> {
        let t0 = Instant::now();

        #[cfg(target_os = "macos")]
        let (output, exec_us) = if checkout.no_sandbox {
            let _ = readonly_paths;
            let mut cmd = Command::new(program);
            cmd.args(args).current_dir(&checkout.mount_path);
            for (k, v) in extra_env {
                cmd.env(k, v);
            }
            let t_exec = Instant::now();
            let out = crate::run_command_exec(&mut cmd, checkout.stream_output, checkout.pty)?;
            (out, t_exec.elapsed().as_micros() as u64)
        } else if checkout.direct_seatbelt {
            let profile = crate::build_macos_seatbelt_profile(
                &self.repo_root,
                &checkout.mount_path,
                readonly_paths,
                checkout.net_isolate,
            )?;
            let mut cmd = Command::new(program);
            cmd.args(args).current_dir(&checkout.mount_path);
            for (k, v) in extra_env {
                cmd.env(k, v);
            }
            crate::apply_macos_seatbelt_pre_exec(&mut cmd, profile)?;
            let t_exec = Instant::now();
            match crate::run_command_exec(&mut cmd, checkout.stream_output, checkout.pty) {
                Ok(out) => (out, t_exec.elapsed().as_micros() as u64),
                Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
                    return Ok(ExecReport {
                        exit_code: 127,
                        stdout: String::new(),
                        stderr: format!("vepo: command not found: {program}\n"),
                        duration_ms: t0.elapsed().as_millis(),
                        duration_us: t_exec.elapsed().as_micros() as u64,
                    });
                }
                Err(e) if e.kind() == std::io::ErrorKind::PermissionDenied => {
                    return Ok(ExecReport {
                        exit_code: 126,
                        stdout: String::new(),
                        stderr: format!("vepo: command not found: {program}\n"),
                        duration_ms: t0.elapsed().as_millis(),
                        duration_us: t_exec.elapsed().as_micros() as u64,
                    });
                }
                Err(e) => return Err(e.into()),
            }
        } else {
            let profile = crate::build_macos_seatbelt_profile(
                &self.repo_root,
                &checkout.mount_path,
                readonly_paths,
                checkout.net_isolate,
            )?;
            let mut cmd = Command::new("sandbox-exec");
            cmd.arg("-p")
                .arg(&profile)
                .arg(program)
                .args(args)
                .current_dir(&checkout.mount_path);
            for (k, v) in extra_env {
                cmd.env(k, v);
            }
            let t_exec = Instant::now();
            let out = crate::run_command_exec(&mut cmd, checkout.stream_output, checkout.pty)?;
            let elapsed_us = t_exec.elapsed().as_micros() as u64;
            let se_err = String::from_utf8_lossy(&out.stderr);
            if out.status.code() == Some(71)
                && se_err.contains("sandbox-exec: execvp(")
                && (se_err.contains("No such file or directory")
                    || se_err.contains("Permission denied"))
            {
                let code = if se_err.contains("Permission denied") {
                    126
                } else {
                    127
                };
                return Ok(ExecReport {
                    exit_code: code,
                    stdout: String::from_utf8_lossy(&out.stdout).to_string(),
                    stderr: format!("vepo: command not found: {program}\n"),
                    duration_ms: t0.elapsed().as_millis(),
                    duration_us: elapsed_us,
                });
            }
            if out.status.code() == Some(71)
                && (se_err.contains("sandbox_apply: Operation not permitted")
                    || String::from_utf8_lossy(&out.stdout)
                        .contains("sandbox_apply: Operation not permitted"))
            {
                eprintln!(
                    "[vepo sandbox] WARNING: outer kernel sandbox blocked nested sandbox-exec; running inside slot without inner Seatbelt"
                );
                let mut fb = Command::new(program);
                fb.args(args).current_dir(&checkout.mount_path);
                for (k, v) in extra_env {
                    fb.env(k, v);
                }
                let t_fb = Instant::now();
                let fb_out =
                    crate::run_command_exec(&mut fb, checkout.stream_output, checkout.pty)?;
                (fb_out, t_fb.elapsed().as_micros() as u64)
            } else {
                (out, elapsed_us)
            }
        };

        #[cfg(not(target_os = "macos"))]
        let (output, exec_us) = {
            #[cfg(target_os = "linux")]
            let mut cmd = crate::linux_overlay::directory_command(program, args, readonly_paths)?;
            #[cfg(not(target_os = "linux"))]
            let mut cmd = {
                if !readonly_paths.is_empty() {
                    return Err(ProjectError::Backend(
                        "readonly paths unsupported on this platform".into(),
                    ));
                }
                let mut cmd = Command::new(program);
                cmd.args(args);
                cmd
            };
            cmd.current_dir(&checkout.mount_path);
            for (k, v) in extra_env {
                cmd.env(k, v);
            }
            let t_exec = Instant::now();
            let out = crate::run_command_exec(&mut cmd, checkout.stream_output, checkout.pty)?;
            (out, t_exec.elapsed().as_micros() as u64)
        };

        #[cfg(unix)]
        let exit_code = {
            use std::os::unix::process::ExitStatusExt;
            output
                .status
                .code()
                .or_else(|| output.status.signal().map(|s| 128 + s))
                .unwrap_or(-1)
        };
        #[cfg(not(unix))]
        let exit_code = output.status.code().unwrap_or(-1);
        Ok(ExecReport {
            exit_code,
            stdout: String::from_utf8_lossy(&output.stdout).to_string(),
            stderr: String::from_utf8_lossy(&output.stderr).to_string(),
            duration_ms: t0.elapsed().as_millis(),
            duration_us: exec_us,
        })
    }

    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError> {
        let post = Self::snapshot_source_tree(&checkout.mount_path);
        // Lazily initialize the split-plane classifier so no-op runs never walk the repo for `.gitignore` files.
        let mut classifier: Option<SplitPlaneClassifier> = None;
        let mut writes = Vec::new();
        let mut ignored_artifacts = Vec::new();
        let mut changed_paths = Vec::new();

        for (rel, (len, mtime)) in &post {
            let changed = match checkout.pre_snapshot.get(rel) {
                None => true,
                Some((old_len, old_mtime)) => old_len != len || old_mtime != mtime,
            };
            if changed {
                changed_paths.push(rel.clone());
                let clf = classifier
                    .get_or_insert_with(|| SplitPlaneClassifier::for_repo(&self.repo_root));
                // Classify BEFORE reading bytes for untracked files: skip `fs::read()` completely
                // for non-cacheable build/runtime artifacts (e.g. 64 MiB `.pyc`) to keep RSS tiny,
                // while ALWAYS capturing tracked files even if they live under an ignored directory.
                if clf.is_artifact(rel, false) && !clf.is_cacheable_build_artifact(rel) {
                    let is_tracked = checkout.applied_paths.iter().any(|p| p == rel)
                        || vepo_direct::read_base_file(&self.repo_root, Some(&self.base_oid), rel)
                            .ok()
                            .flatten()
                            .is_some();
                    if !is_tracked {
                        ignored_artifacts.push(rel.clone());
                        continue;
                    }
                }
                let full = checkout.mount_path.join(rel);
                let is_symlink = fs::symlink_metadata(&full)
                    .map(|m| m.file_type().is_symlink())
                    .unwrap_or(false);
                if is_symlink {
                    let target = fs::read_link(&full)?.to_string_lossy().to_string();
                    writes.push(RawWrite {
                        path: rel.clone(),
                        content: None,
                        executable: false,
                        symlink_target: Some(target),
                    });
                } else {
                    let bytes = fs::read(&full)?;
                    #[cfg(unix)]
                    let executable = {
                        use std::os::unix::fs::PermissionsExt;
                        fs::metadata(&full)
                            .map(|m| m.permissions().mode() & 0o111 != 0)
                            .unwrap_or(false)
                    };
                    #[cfg(not(unix))]
                    let executable = false;

                    writes.push(RawWrite {
                        path: rel.clone(),
                        content: Some(bytes),
                        executable,
                        symlink_target: None,
                    });
                }
            }
        }

        for rel in checkout.pre_snapshot.keys() {
            if !post.contains_key(rel) {
                changed_paths.push(rel.clone());
                let clf = classifier
                    .get_or_insert_with(|| SplitPlaneClassifier::for_repo(&self.repo_root));
                if clf.is_artifact(rel, false) && !clf.is_cacheable_build_artifact(rel) {
                    ignored_artifacts.push(rel.clone());
                    continue;
                }
                writes.push(RawWrite {
                    path: rel.clone(),
                    content: None,
                    executable: false,
                    symlink_target: None,
                });
            }
        }

        // Cache ALL changed/deleted paths (including ignored artifacts) so `unmount()` cleans
        // everything without a redundant full-tree walk.
        if let Ok(mut guard) = checkout.captured_changed_paths.lock() {
            *guard = Some(changed_paths);
        }

        Ok(RawWriteSet {
            writes,
            ignored_artifacts,
        })
    }

    fn unmount(&self, checkout: MountedCheckout) -> Result<(), ProjectError> {
        let slot_dir = &checkout.mount_path;
        // Short-lived commands can replace intent-to-add placeholders with
        // staged blobs. Refuse before restoring files or removing any entries.
        let t_idx_chk = Instant::now();
        if is_full_git_oid(&self.base_oid) && slot_dir.join(".git").exists() {
            crate::slot_head::check_slot_index(slot_dir)?;
        }
        crate::trace_slot_phase("unmount_index_check", t_idx_chk);
        let applied_set: BTreeSet<String> = checkout.applied_paths.into_iter().collect();
        let mut to_restore: BTreeSet<String> = BTreeSet::new();

        let t_post_snap = Instant::now();
        if !checkout.readonly_slot {
            let cached = checkout
                .captured_changed_paths
                .lock()
                .ok()
                .and_then(|mut g| g.take());
            if let Some(paths) = cached {
                to_restore.extend(paths);
            } else {
                let post = Self::snapshot_source_tree(slot_dir);
                for (rel, (len, mtime)) in &post {
                    let changed = match checkout.pre_snapshot.get(rel) {
                        None => true,
                        Some((old_len, old_mtime)) => old_len != len || old_mtime != mtime,
                    };
                    if changed {
                        to_restore.insert(rel.clone());
                    }
                }
                for rel in checkout.pre_snapshot.keys() {
                    if !post.contains_key(rel) {
                        to_restore.insert(rel.clone());
                    }
                }
            }
        }
        crate::trace_slot_phase("unmount_post_snapshot", t_post_snap);
        let t_restore = Instant::now();

        let use_git_base = !to_restore.is_empty() && self.base_oid.len() == 40;
        let clean_restore: Vec<String> = to_restore
            .iter()
            .filter_map(|rel| validate_rel_path(rel).ok())
            .collect();
        let base_entries_opt: Option<Vec<Option<vepo_direct::GitTreeEntry>>> = if use_git_base
            && !clean_restore.is_empty()
        {
            vepo_direct::read_entries_from_git_oid(&self.repo_root, &self.base_oid, &clean_restore)
        } else {
            None
        };
        let mut restore_errors: Vec<String> = Vec::new();
        for (idx, clean_rel) in clean_restore.iter().enumerate() {
            let dst = slot_dir.join(clean_rel);
            if let Err(e) = fs::remove_file(&dst) {
                if e.kind() != std::io::ErrorKind::NotFound {
                    if fs::symlink_metadata(&dst).is_ok_and(|m| m.is_dir()) {
                        // Defense-in-depth: never recursively delete a tracked Git tree
                        // even if a directory path somehow entered `to_restore`.
                        if use_git_base
                            && vepo_direct::is_tracked_tree_in_git_oid(
                                &self.repo_root,
                                &self.base_oid,
                                clean_rel,
                            )
                        {
                            continue;
                        }
                        if let Err(de) = fs::remove_dir_all(&dst) {
                            restore_errors.push(format!("{clean_rel}: remove dir failed: {de}"));
                            continue;
                        }
                    } else {
                        restore_errors.push(format!("{clean_rel}: remove failed: {e}"));
                        continue;
                    }
                }
            }
            if use_git_base {
                match base_entries_opt.as_ref().and_then(|v| v.get(idx)) {
                    Some(Some(vepo_direct::GitTreeEntry::File { bytes, executable })) => {
                        if let Some(p) = dst.parent() {
                            if let Err(e) = fs::create_dir_all(p) {
                                restore_errors
                                    .push(format!("{clean_rel}: create parent dir failed: {e}"));
                                continue;
                            }
                        }
                        if let Err(e) = fs::write(&dst, bytes) {
                            restore_errors.push(format!("{clean_rel}: write failed: {e}"));
                            continue;
                        }
                        #[cfg(unix)]
                        if *executable {
                            use std::os::unix::fs::PermissionsExt;
                            if let Err(e) =
                                fs::set_permissions(&dst, fs::Permissions::from_mode(0o755))
                            {
                                restore_errors.push(format!("{clean_rel}: chmod failed: {e}"));
                                continue;
                            }
                        }
                    }
                    #[cfg(unix)]
                    Some(Some(vepo_direct::GitTreeEntry::Symlink { target })) => {
                        if let Some(p) = dst.parent() {
                            if let Err(e) = fs::create_dir_all(p) {
                                restore_errors
                                    .push(format!("{clean_rel}: create parent dir failed: {e}"));
                                continue;
                            }
                        }
                        if let Err(e) = std::os::unix::fs::symlink(target, &dst) {
                            restore_errors
                                .push(format!("{clean_rel}: restore symlink failed: {e}"));
                            continue;
                        }
                    }
                    Some(Some(vepo_direct::GitTreeEntry::Submodule)) | Some(None) => {}
                    None => {
                        // Fallback if gix batch read returned None
                        match vepo_direct::read_file_from_git_oid(
                            &self.repo_root,
                            &self.base_oid,
                            clean_rel,
                        ) {
                            Ok(Some((bytes, exec))) => {
                                if let Some(p) = dst.parent() {
                                    let _ = fs::create_dir_all(p);
                                }
                                if let Err(e) = fs::write(&dst, &bytes) {
                                    restore_errors.push(format!("{clean_rel}: write failed: {e}"));
                                    continue;
                                }
                                #[cfg(unix)]
                                if exec {
                                    use std::os::unix::fs::PermissionsExt;
                                    let _ = fs::set_permissions(
                                        &dst,
                                        fs::Permissions::from_mode(0o755),
                                    );
                                }
                            }
                            Ok(None) => {}
                            Err(e) => {
                                restore_errors
                                    .push(format!("{clean_rel}: read base blob failed: {e}"));
                                continue;
                            }
                        }
                    }
                }
            } else {
                let src = self.repo_root.join(clean_rel);
                if let Ok(meta) = fs::symlink_metadata(&src) {
                    if let Some(p) = dst.parent() {
                        if let Err(e) = fs::create_dir_all(p) {
                            restore_errors
                                .push(format!("{clean_rel}: create parent dir failed: {e}"));
                            continue;
                        }
                    }
                    #[cfg(unix)]
                    if meta.file_type().is_symlink() {
                        match fs::read_link(&src) {
                            Ok(target) => {
                                if let Err(e) = std::os::unix::fs::symlink(target, &dst) {
                                    restore_errors
                                        .push(format!("{clean_rel}: restore symlink failed: {e}"));
                                }
                            }
                            Err(e) => {
                                restore_errors.push(format!("{clean_rel}: readlink failed: {e}"));
                            }
                        }
                        continue;
                    }
                    if meta.is_file() {
                        if let Err(e) = apfs_clonefile(&src, &dst) {
                            restore_errors.push(format!("{clean_rel}: clonefile failed: {e}"));
                            continue;
                        }
                    }
                }
            }
            if fs::symlink_metadata(&dst).is_err() {
                prune_empty_parents(slot_dir, &dst);
            }
        }

        if !restore_errors.is_empty() {
            // Keep `.vepo-slot-dirty` in place so a contaminated slot is never reused as clean.
            drop(checkout.slot_lock);
            return Err(ProjectError::Backend(format!(
                "slot unmount failed to restore {} path(s) in {}: {}",
                restore_errors.len(),
                slot_dir.display(),
                restore_errors.join("; ")
            )));
        }

        // Persist remaining projected Delta paths so the next run on the same Delta preserves
        // file mtimes (zero needless `cargo`/`tsc`/`vite` recompilation!). Any restored path
        // is removed from the retained set.
        let retained: Vec<&str> = applied_set
            .iter()
            .filter(|p| !to_restore.contains(*p))
            .map(String::as_str)
            .collect();
        if retained.is_empty() {
            let _ = fs::remove_file(slot_dir.join(".vepo-slot-applied"));
        } else {
            let _ = fs::write(
                slot_dir.join(".vepo-slot-applied"),
                retained.join(
                    "
",
                ),
            );
        }

        // Remove intent-to-add index entries ONLY for paths that were reverted/deleted during
        // unmount; retained paths stay tracked in `.vepo-slot-intent-added` so subsequent mounts
        // on the same delta (or sibling-cloned slots) skip redundant `git` subprocess spawns.
        let intent_marker = slot_dir.join(".vepo-slot-intent-added");
        // A local commit may now track a former placeholder. Leave that
        // index intact. The next mount rebuilds a Slot whose HEAD moved.
        if intent_marker.is_file()
            && (!is_full_git_oid(&self.base_oid)
                || current_git_head_oid(slot_dir).as_deref() == Some(self.base_oid.as_str()))
        {
            if let Ok(raw) = fs::read_to_string(&intent_marker) {
                let all_intent: Vec<String> = raw
                    .lines()
                    .map(str::trim)
                    .filter(|l| !l.is_empty())
                    .map(str::to_string)
                    .collect();
                let base_tracked = self.base_tracked_paths(&all_intent);
                let mut to_remove_intent: Vec<String> = Vec::new();
                let mut retained_intent: Vec<String> = Vec::new();
                for path in all_intent {
                    if base_tracked.contains(&path) {
                        continue;
                    }
                    if to_restore.contains(&path) {
                        to_remove_intent.push(path);
                    } else {
                        retained_intent.push(path);
                    }
                }
                if !to_remove_intent.is_empty()
                    && crate::slot_git_dir(slot_dir).is_some_and(|g| g.join("index").is_file())
                {
                    // An entry Git failed to remove stays in the marker for the next mount.
                    retained_intent.extend(force_remove_index_entries(slot_dir, &to_remove_intent));
                }
                if retained_intent.is_empty() {
                    let _ = fs::remove_file(&intent_marker);
                } else if !to_remove_intent.is_empty() || !base_tracked.is_empty() {
                    let _ = fs::write(&intent_marker, retained_intent.join("\n"));
                }
            }
        }

        // Slot is now provably clean -> clear dirty marker before releasing flock!
        let _ = fs::remove_file(slot_dir.join(".vepo-slot-dirty"));
        crate::trace_slot_phase("unmount_restore", t_restore);
        drop(checkout.slot_lock);
        Ok(())
    }

    fn prewarm_slots(&self, count: usize) {
        #[cfg(target_os = "macos")]
        {
            if count <= 1 {
                return;
            }
            let target_count = count.min(16);
            // Find an unlocked clean warm slot already at `self.base_oid` to serve as APFS clone source.
            let mut src_slot: Option<(usize, PathBuf, File)> = None;
            for idx in 0..8 {
                let candidate = self.pool_root.join(format!("slot-{idx}"));
                if !candidate.is_dir() {
                    continue;
                }
                let lock_path = self.pool_root.join(format!("slot-{idx}.lock"));
                let Ok(lock) = OpenOptions::new()
                    .create(true)
                    .read(true)
                    .write(true)
                    .truncate(false)
                    .open(&lock_path)
                else {
                    continue;
                };
                if !try_flock_shared(&lock) {
                    continue;
                }
                let is_clean = slot_available(&candidate)
                    && slot_at_base(&candidate, &self.base_oid)
                    && fs::read_to_string(candidate.join(".vepo-skeleton-ready"))
                        .map(|s| s.trim() == self.base_oid)
                        .unwrap_or(false);
                if is_clean {
                    src_slot = Some((idx, candidate, lock));
                    break;
                }
            }
            let Some((src_idx, src_dir, _src_lock)) = src_slot else {
                return;
            };
            // Clone into up to `target_count` warm slots via O(1) APFS `clonefile(2)`.
            let mut warm_count = 1usize;
            for idx in 0..16 {
                if warm_count >= target_count {
                    break;
                }
                if idx == src_idx {
                    continue;
                }
                let dst_dir = self.pool_root.join(format!("slot-{idx}"));
                let lock_path = self.pool_root.join(format!("slot-{idx}.lock"));
                let Ok(dst_lock) = OpenOptions::new()
                    .create(true)
                    .read(true)
                    .write(true)
                    .truncate(false)
                    .open(&lock_path)
                else {
                    continue;
                };
                if !try_flock_exclusive(&dst_lock) {
                    continue;
                }
                if !slot_available(&dst_dir) {
                    continue;
                }
                let already_warm = fs::read_to_string(dst_dir.join(".vepo-skeleton-ready"))
                    .map(|s| s.trim() == self.base_oid)
                    .unwrap_or(false);
                if already_warm {
                    warm_count += 1;
                    continue;
                }
                if dst_dir.exists() {
                    let _ = fs::remove_dir_all(&dst_dir);
                }
                if apfs_clonefile(&src_dir, &dst_dir).is_ok() {
                    let _ = fs::remove_file(dst_dir.join(".vepo-slot-cookie"));
                    let _ = fs::remove_file(dst_dir.join(".vepo-slot-meta"));
                    let _ = crate::python_venv::retarget_or_isolate_slot_venvs_filtered(
                        &self.repo_root,
                        &src_dir,
                        &dst_dir,
                        |name| self.has_tracked_under(Path::new(name)),
                    );
                    warm_count += 1;
                }
            }
        }
        #[cfg(not(target_os = "macos"))]
        {
            let _ = count;
        }
    }
}

/// Remove `paths` from `slot_dir/.git/index` (`git update-index --force-remove`) and return
/// the ones Git did not remove. A busy `index.lock` makes the call fail, so each failed chunk
/// is retried once; callers keep what still failed so a later mount retries it.
pub(crate) fn force_remove_index_entries(slot_dir: &Path, paths: &[String]) -> Vec<String> {
    let run = |chunk: &[String]| {
        crate::slot_head::git_command()
            .arg("-C")
            .arg(slot_dir)
            .args(["update-index", "--force-remove", "--"])
            .args(chunk)
            .stdout(std::process::Stdio::null())
            .stderr(std::process::Stdio::null())
            .status()
            .is_ok_and(|s| s.success())
    };
    let mut failed = Vec::new();
    for chunk in paths.chunks(256) {
        if run(chunk) {
            continue;
        }
        std::thread::sleep(std::time::Duration::from_millis(50));
        if !run(chunk) {
            failed.extend(chunk.iter().cloned());
        }
    }
    failed
}

/// After `removed` was deleted from `slot_dir`, remove each parent directory that is now
/// empty, stopping at the first non-empty one and never touching `slot_dir` itself.
///
/// Git does not track directories, so a fresh checkout of the base has no empty ones: an
/// empty directory left behind after reverting a Delta's file is a leftover of that Delta.
///
/// `rmdir` resolves symlinks in intermediate components, so if any directory between
/// `slot_dir` and `removed` is a symlink (for example `target/` linked into a shared cache),
/// prune nothing: the directories it would reach live outside the Slot.
pub(crate) fn prune_empty_parents(slot_dir: &Path, removed: &Path) {
    let Some(parent) = removed.parent() else {
        return;
    };
    let Ok(rel) = parent.strip_prefix(slot_dir) else {
        return;
    };
    let mut walk = slot_dir.to_path_buf();
    for comp in rel.components() {
        if !matches!(comp, std::path::Component::Normal(_)) {
            return;
        }
        walk.push(comp);
        match fs::symlink_metadata(&walk) {
            Ok(m) if m.file_type().is_dir() => {}
            _ => return,
        }
    }
    let mut cur = removed.parent();
    while let Some(p) = cur {
        if p == slot_dir || !p.starts_with(slot_dir) {
            break;
        }
        if fs::remove_dir(p).is_err() {
            break;
        }
        cur = p.parent();
    }
}

/// Called under the pool lock, before roll-forward, cloning or cold rebuild.
/// Older daemons could leave a private staged blob in an apparently clean Slot.
/// Leave the whole directory intact for recovery, even on a base mismatch.
pub fn slot_available(dir: &Path) -> bool {
    if [".vepo-slot-dirty", ".vepo-slot-quarantined"]
        .iter()
        .any(|marker| dir.join(marker).try_exists().unwrap_or(true))
    {
        return false;
    }
    if dir.join(".git").try_exists().unwrap_or(true)
        || fs::read_to_string(dir.join(".vepo-skeleton-ready"))
            .is_ok_and(|base| is_full_git_oid(base.trim()))
    {
        if let Err(err) = crate::slot_head::check_slot_index(dir) {
            eprintln!("vepo: {err}");
            return false;
        }
    }
    // A moved checkout still points back to its old private Git directory.
    // Reusing that number must not overwrite staged data held there.
    let private = private_slot_git_dir(dir);
    if private.try_exists().unwrap_or(true) {
        let same = crate::slot_git_dir(dir).is_some_and(|active| {
            active == private || matches!((active.canonicalize(), private.canonicalize()), (Ok(a), Ok(b)) if a == b)
        });
        if !same {
            if let Err(err) = crate::slot_head::check_detached_index(&private) {
                eprintln!("vepo: {err}");
                return false;
            }
        }
    }
    true
}

/// Like [`slot_available`], for a Slot whose owning repository has already been deleted from disk.
///
/// Dirty/quarantined markers and active Git locks still block reclamation. When the Slot's
/// `objects/info/alternates` still resolves on disk (for example, a deleted Git worktree whose
/// main repository still exists), the full index check runs so staged changes are preserved.
/// When the owning repository's object store is gone too, `git diff --cached HEAD` cannot run
/// even on a cleanly released Slot, so the index check is skipped.
pub fn slot_available_for_orphaned_pool(dir: &Path) -> bool {
    if [".vepo-slot-dirty", ".vepo-slot-quarantined"]
        .iter()
        .any(|marker| dir.join(marker).try_exists().unwrap_or(true))
    {
        return false;
    }
    let private = private_slot_git_dir(dir);
    let active = crate::slot_git_dir(dir);
    for git_dir in active.iter().chain(std::iter::once(&private)) {
        if ["index.lock", "HEAD.lock"]
            .iter()
            .any(|name| git_dir.join(name).try_exists().unwrap_or(true))
        {
            return false;
        }
    }
    let alternates_live = active
        .iter()
        .chain(std::iter::once(&private))
        .any(|gd| slot_git_alternates_exist(gd));
    if alternates_live {
        return slot_available(dir);
    }
    true
}

fn slot_git_alternates_exist(git_dir: &Path) -> bool {
    let objects_dir = git_dir.join("objects");
    let raw = match fs::read(objects_dir.join("info/alternates")) {
        Ok(bytes) => bytes,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
            // Without an alternates file, a local `objects/` directory (or non-dangling symlink)
            // may hold the Slot's own object store (e.g. a full clone or legacy Slot).
            return objects_dir.try_exists().unwrap_or(true);
        }
        Err(_) => {
            // Fail closed on permission or I/O errors reading alternates.
            return true;
        }
    };
    let mut saw_entry = false;
    for mut line in raw.split(|&b| b == b'\n') {
        if let Some(stripped) = line.strip_suffix(b"\r") {
            line = stripped;
        }
        if line.is_empty() || line.starts_with(b"#") {
            continue;
        }
        saw_entry = true;
        #[cfg(unix)]
        let alt_path = {
            use std::os::unix::ffi::OsStrExt;
            Path::new(std::ffi::OsStr::from_bytes(line))
        };
        #[cfg(not(unix))]
        let alt_path = match std::str::from_utf8(line) {
            Ok(s) => Path::new(s),
            Err(_) => return true,
        };
        let resolved = if alt_path.is_relative() {
            objects_dir.join(alt_path)
        } else {
            alt_path.to_path_buf()
        };
        if resolved.try_exists().unwrap_or(true) {
            return true;
        }
    }
    if !saw_entry {
        return objects_dir.try_exists().unwrap_or(true);
    }
    false
}

fn slot_at_base(dir: &Path, base: &str) -> bool {
    current_git_head_oid(dir).as_deref() == Some(base) && crate::check_slot_head(dir, base).is_ok()
}

pub(crate) fn is_full_git_oid(s: &str) -> bool {
    s.len() == 40 && s.bytes().all(|b| b.is_ascii_hexdigit())
}

/// Compute the 40-hex Git blob SHA-1 OID for `data` (`"blob <len>\0" + data`) in pure Rust.
fn git_blob_sha1_hex(data: &[u8]) -> String {
    let header = format!("blob {}\0", data.len());
    let total_len = (header.len() + data.len()) as u64;
    let mut h0: u32 = 0x6745_2301;
    let mut h1: u32 = 0xefcd_ab89;
    let mut h2: u32 = 0x98ba_dcfe;
    let mut h3: u32 = 0x1032_5476;
    let mut h4: u32 = 0xc3d2_e1f0;

    let mut block = [0u8; 64];
    let mut blk_len = 0usize;

    let process = |blk: &[u8; 64],
                   h0: &mut u32,
                   h1: &mut u32,
                   h2: &mut u32,
                   h3: &mut u32,
                   h4: &mut u32| {
        let mut w = [0u32; 80];
        for i in 0..16 {
            w[i] = u32::from_be_bytes([blk[i * 4], blk[i * 4 + 1], blk[i * 4 + 2], blk[i * 4 + 3]]);
        }
        for i in 16..80 {
            w[i] = (w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16]).rotate_left(1);
        }
        let (mut a, mut b, mut c, mut d, mut e) = (*h0, *h1, *h2, *h3, *h4);
        for (i, &wi) in w.iter().enumerate() {
            let (f, k) = match i {
                0..=19 => ((b & c) | ((!b) & d), 0x5a82_7999u32),
                20..=39 => (b ^ c ^ d, 0x6ed9_eba1u32),
                40..=59 => ((b & c) | (b & d) | (c & d), 0x8f1b_bcdc_u32),
                _ => (b ^ c ^ d, 0xca62_c1d6u32),
            };
            let temp = a
                .rotate_left(5)
                .wrapping_add(f)
                .wrapping_add(e)
                .wrapping_add(k)
                .wrapping_add(wi);
            e = d;
            d = c;
            c = b.rotate_left(30);
            b = a;
            a = temp;
        }
        *h0 = h0.wrapping_add(a);
        *h1 = h1.wrapping_add(b);
        *h2 = h2.wrapping_add(c);
        *h3 = h3.wrapping_add(d);
        *h4 = h4.wrapping_add(e);
    };

    for slice in [header.as_bytes(), data] {
        let mut pos = 0;
        while pos < slice.len() {
            let take = (64 - blk_len).min(slice.len() - pos);
            block[blk_len..blk_len + take].copy_from_slice(&slice[pos..pos + take]);
            blk_len += take;
            pos += take;
            if blk_len == 64 {
                process(&block, &mut h0, &mut h1, &mut h2, &mut h3, &mut h4);
                blk_len = 0;
            }
        }
    }

    block[blk_len] = 0x80;
    blk_len += 1;
    if blk_len > 56 {
        block[blk_len..64].fill(0);
        process(&block, &mut h0, &mut h1, &mut h2, &mut h3, &mut h4);
        blk_len = 0;
    }
    block[blk_len..56].fill(0);
    block[56..64].copy_from_slice(&(total_len * 8).to_be_bytes());
    process(&block, &mut h0, &mut h1, &mut h2, &mut h3, &mut h4);

    format!("{h0:08x}{h1:08x}{h2:08x}{h3:08x}{h4:08x}")
}

/// O(1) default local secret/config file discovery when `opts.sync_files` is empty.
/// Never runs a recursive `WalkDir` over the repository tree.
pub(crate) fn discover_default_sync_files(repo_root: &Path) -> Vec<String> {
    let mut found = BTreeSet::new();
    const ROOT_CANDIDATES: &[&str] = &[
        ".env",
        ".env.local",
        ".dev.vars",
        "config/master.key",
        "config/credentials/development.key",
    ];
    for rel in ROOT_CANDIDATES {
        if repo_root.join(rel).is_file() {
            found.insert((*rel).to_string());
        }
    }
    let creds_dir = repo_root.join("config/credentials");
    if let Ok(entries) = fs::read_dir(&creds_dir) {
        for entry in entries.take(64).flatten() {
            if entry.file_type().map(|t| t.is_file()).unwrap_or(false) {
                let name = entry.file_name();
                let name_str = name.to_string_lossy();
                if name_str.ends_with(".key") {
                    let rel = format!("config/credentials/{name_str}");
                    if let Ok(clean) = validate_rel_path(&rel) {
                        found.insert(clean);
                    }
                }
            }
        }
    }
    for parent in ["apps", "tools"] {
        let parent_dir = repo_root.join(parent);
        if let Ok(entries) = fs::read_dir(&parent_dir) {
            for entry in entries.take(64).flatten() {
                if !entry.file_type().map(|t| t.is_dir()).unwrap_or(false) {
                    continue;
                }
                let child = entry.file_name();
                let child_str = child.to_string_lossy();
                let child_path = entry.path();
                for fname in [".env", ".env.local", ".dev.vars"] {
                    if child_path.join(fname).is_file() {
                        let rel = format!("{parent}/{child_str}/{fname}");
                        if let Ok(clean) = validate_rel_path(&rel) {
                            found.insert(clean);
                        }
                    }
                }
            }
        }
    }
    found.into_iter().collect()
}

fn seg_glob_match(pat: &str, text: &str) -> bool {
    let pb = pat.as_bytes();
    let tb = text.as_bytes();
    let (mut pi, mut ti) = (0usize, 0usize);
    let (mut star_pi, mut star_ti) = (None, 0usize);
    while ti < tb.len() {
        if pi < pb.len() && (pb[pi] == b'?' || pb[pi] == tb[ti]) {
            pi += 1;
            ti += 1;
        } else if pi < pb.len() && pb[pi] == b'*' {
            star_pi = Some(pi);
            star_ti = ti;
            pi += 1;
        } else if let Some(sp) = star_pi {
            pi = sp + 1;
            star_ti += 1;
            ti = star_ti;
        } else {
            return false;
        }
    }
    while pi < pb.len() && pb[pi] == b'*' {
        pi += 1;
    }
    pi == pb.len()
}

fn glob_match(pattern: &str, path: &str) -> bool {
    let pat_segs: Vec<&str> = pattern
        .trim_start_matches("./")
        .trim_end_matches('/')
        .split('/')
        .filter(|s| !s.is_empty())
        .collect();
    let path_segs: Vec<&str> = path
        .trim_start_matches("./")
        .trim_end_matches('/')
        .split('/')
        .filter(|s| !s.is_empty())
        .collect();

    fn rec(ps: &[&str], ts: &[&str], pi: usize, ti: usize) -> bool {
        if pi == ps.len() {
            return ti == ts.len();
        }
        if ps[pi] == "**" {
            // `**` matches 0 segments or 1+ segments
            if rec(ps, ts, pi + 1, ti) {
                return true;
            }
            if ti < ts.len() && rec(ps, ts, pi, ti + 1) {
                return true;
            }
            return false;
        }
        if ti < ts.len() && seg_glob_match(ps[pi], ts[ti]) {
            return rec(ps, ts, pi + 1, ti + 1);
        }
        false
    }

    rec(&pat_segs, &path_segs, 0, 0)
}

fn strip_yaml_inline_comment(s: &str) -> &str {
    let mut in_single = false;
    let mut in_double = false;
    for (i, ch) in s.char_indices() {
        match ch {
            '\'' if !in_double => in_single = !in_single,
            '"' if !in_single => in_double = !in_double,
            '#' if !in_single && !in_double => return s[..i].trim_end(),
            _ => {}
        }
    }
    s.trim_end()
}

fn clean_yaml_pattern(raw: &str) -> String {
    let t = strip_yaml_inline_comment(raw).trim();
    let unquoted = if (t.starts_with('\'') && t.ends_with('\'') && t.len() >= 2)
        || (t.starts_with('"') && t.ends_with('"') && t.len() >= 2)
    {
        &t[1..t.len() - 1]
    } else {
        t
    };
    unquoted
        .trim()
        .trim_start_matches("./")
        .trim_end_matches('/')
        .to_string()
}

// A nested package may be a fixture or an independent project. Only a
// declared member belongs to the root install command.
fn workspace_patterns(root: &Path) -> (Vec<String>, Vec<String>) {
    if let Ok(yaml) = fs::read_to_string(root.join("pnpm-workspace.yaml")) {
        return parse_pnpm_workspace_patterns(&yaml);
    }
    let mut includes = Vec::new();
    let mut excludes = Vec::new();
    if let Some(json) = fs::read(root.join("package.json"))
        .ok()
        .and_then(|buf| serde_json::from_slice::<serde_json::Value>(&buf).ok())
    {
        let ws = &json["workspaces"];
        if let Some(patterns) = ws.as_array().or_else(|| ws["packages"].as_array()) {
            for pat in patterns.iter().filter_map(|v| v.as_str()) {
                if let Some(pat) = pat.strip_prefix('!') {
                    excludes.push(pat.to_owned());
                } else {
                    includes.push(pat.to_owned());
                }
            }
        }
    }
    (includes, excludes)
}

fn parse_pnpm_workspace_patterns(yaml: &str) -> (Vec<String>, Vec<String>) {
    let mut includes = Vec::new();
    let mut excludes = Vec::new();
    let mut in_packages = false;
    for line in yaml.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        let indented = line.starts_with(' ') || line.starts_with('\t');
        if !indented {
            if let Some(rest) = trimmed.strip_prefix("packages:") {
                in_packages = true;
                let rest = strip_yaml_inline_comment(rest).trim();
                if rest.starts_with('[') && rest.ends_with(']') {
                    for item in rest[1..rest.len() - 1].split(',') {
                        let p = clean_yaml_pattern(item);
                        if let Some(neg) = p.strip_prefix('!') {
                            if !neg.is_empty() {
                                excludes.push(neg.to_string());
                            }
                        } else if !p.is_empty() {
                            includes.push(p);
                        }
                    }
                    in_packages = false;
                }
                continue;
            }
            if !trimmed.starts_with('-') {
                in_packages = false;
                continue;
            }
        }
        if in_packages {
            if let Some(item) = trimmed.strip_prefix('-') {
                let p = clean_yaml_pattern(item);
                if let Some(neg) = p.strip_prefix('!') {
                    if !neg.is_empty() {
                        excludes.push(neg.to_string());
                    }
                } else if !p.is_empty() {
                    includes.push(p);
                }
            }
        }
    }
    (includes, excludes)
}

fn resolve_sync_file_paths(repo_root: &Path, patterns: &[String]) -> Vec<String> {
    let mut resolved = BTreeSet::new();
    let mut globs: Vec<String> = Vec::new();
    for raw in patterns {
        let pat = raw.trim().trim_start_matches("./");
        if pat.is_empty() {
            continue;
        }
        if pat.contains('*') || pat.contains('?') {
            globs.push(pat.to_string());
        } else if let Ok(clean) = validate_rel_path(pat) {
            if repo_root.join(&clean).is_file() {
                resolved.insert(clean);
            }
        }
    }
    if !globs.is_empty() {
        const SKIP: &[&str] = &[
            ".git",
            ".vepo",
            "node_modules",
            "target",
            ".build",
            ".pnpm-store",
            ".worktrees",
            "venv",
            ".venv",
        ];
        let mut it = WalkDir::new(repo_root).into_iter();
        while let Some(Ok(entry)) = it.next() {
            let p = entry.path();
            if p == repo_root {
                continue;
            }
            let name = entry.file_name().to_string_lossy();
            if entry.file_type().is_dir() {
                if SKIP.contains(&name.as_ref()) {
                    it.skip_current_dir();
                }
                continue;
            }
            if !entry.file_type().is_file() {
                continue;
            }
            let Ok(rel) = p.strip_prefix(repo_root) else {
                continue;
            };
            let rel_posix = rel.to_string_lossy().replace('\\', "/");
            if globs.iter().any(|g| glob_match(g, &rel_posix)) {
                if let Ok(clean) = validate_rel_path(&rel_posix) {
                    resolved.insert(clean);
                }
            }
        }
    }
    resolved.into_iter().collect()
}

fn extract_env_key(line: &str) -> Option<&str> {
    let trimmed = line.trim_start();
    if trimmed.is_empty() || trimmed.starts_with('#') {
        return None;
    }
    let body = trimmed
        .strip_prefix("export ")
        .unwrap_or(trimmed)
        .trim_start();
    let (k, _) = body.split_once('=')?;
    let key = k.trim();
    if key.is_empty() {
        None
    } else {
        Some(key)
    }
}

fn merge_env_content(existing: &str, overrides: &str) -> String {
    let mut override_order: Vec<(String, String)> = Vec::new();
    let mut override_map: BTreeMap<String, String> = BTreeMap::new();
    for line in overrides.lines() {
        if let Some(k) = extract_env_key(line) {
            let key = k.to_string();
            if !override_map.contains_key(&key) {
                override_order.push((key.clone(), line.to_string()));
            }
            override_map.insert(key, line.to_string());
        }
    }
    let mut replaced: BTreeSet<String> = BTreeSet::new();
    let mut out_lines: Vec<String> = Vec::new();
    for line in existing.lines() {
        if let Some(k) = extract_env_key(line) {
            if let Some(new_line) = override_map.get(k) {
                if !replaced.contains(k) {
                    out_lines.push(new_line.clone());
                    replaced.insert(k.to_string());
                }
                continue;
            }
        }
        out_lines.push(line.to_string());
    }
    for (k, _) in override_order {
        if !replaced.contains(&k) {
            if let Some(val_line) = override_map.get(&k) {
                out_lines.push(val_line.clone());
            }
        }
    }
    let mut out = out_lines.join("\n");
    if !out.is_empty() && !out.ends_with('\n') {
        out.push('\n');
    }
    out
}

/// In-flight `git update-index` / `git read-tree` handle for overlapping `.git/index` refresh
/// with `mount()` and `snapshot_source_tree()`.
struct PendingIndexChild {
    child: std::process::Child,
    used_update_index: bool,
    /// Hard link to the Slot index as it was before `git read-tree` replaced it, kept as a stat
    /// source for the post-mount stat sync (only when that index is trusted).
    prev_index: Option<PathBuf>,
}

/// Name of the hard link holding a Slot's pre-`read-tree` index (inside the Slot's `.git`).
const PREV_INDEX_LINK: &str = "vepo-index-before-read-tree";

/// Keep the Slot's current index (if its stat data is trusted) under [`PREV_INDEX_LINK`] so it
/// can vouch for unchanged files after `git read-tree` zeroes every entry's stat data.
fn link_prev_slot_index(slot_git: &Path) -> Option<PathBuf> {
    let link = slot_git.join(PREV_INDEX_LINK);
    let _ = fs::remove_file(&link);
    if !slot_git
        .join(crate::index_stat_sync::STAT_TRUST_MARKER)
        .is_file()
    {
        return None;
    }
    fs::hard_link(slot_git.join("index"), &link).ok()?;
    Some(link)
}

/// Stat-cache work `mount()` must do once every projection write is finished.
#[derive(Default)]
struct IndexStatSyncPlan {
    source: Option<crate::index_stat_sync::StatSource>,
    /// Paths written from something other than the index blob (never stamped).
    exclude: std::collections::HashSet<String>,
}

#[cfg(test)]
thread_local! {
    /// Unit-test hook: make this thread's Slot `git read-tree` calls fail.
    static TEST_FAIL_READ_TREE: std::cell::Cell<bool> = const { std::cell::Cell::new(false) };
    /// Unit-test hook: a copy gate for this thread's Slot builds (see `VEPO_TEST_COPY_GATE`).
    static TEST_COPY_GATE: std::cell::RefCell<Option<PathBuf>> =
        const { std::cell::RefCell::new(None) };
    /// Unit-test hook: pause before this thread's post-mount index stat sync.
    static TEST_PAUSE_BEFORE_INDEX_SYNC: std::cell::Cell<bool> =
        const { std::cell::Cell::new(false) };
}

/// The tree a Slot `git read-tree` should load (unit tests can make it fail).
fn read_tree_target(base_oid: &str) -> &str {
    #[cfg(test)]
    if TEST_FAIL_READ_TREE.with(|f| f.get()) {
        return "vepo-test-invalid-tree";
    }
    base_oid
}

fn test_copy_gate_override() -> Option<PathBuf> {
    #[cfg(test)]
    {
        TEST_COPY_GATE.with(|g| g.borrow().clone())
    }
    #[cfg(not(test))]
    {
        None
    }
}

/// Spawn a detached `rm -rf` restricted to a single filesystem so it never crosses mount points.
/// On macOS, invokes `/bin/rm -x` explicitly to avoid GNU coreutils `rm` in `PATH` rejecting `-x`.
fn spawn_rm_rf_one_fs(path: &Path) -> bool {
    #[cfg(target_os = "macos")]
    let mut rm_cmd = Command::new("/bin/rm");
    #[cfg(not(target_os = "macos"))]
    let mut rm_cmd = Command::new("rm");
    rm_cmd.arg("-rf");
    #[cfg(target_os = "linux")]
    rm_cmd.arg("--one-file-system");
    #[cfg(target_os = "macos")]
    rm_cmd.arg("-x");
    rm_cmd
        .arg(path)
        .stdin(std::process::Stdio::null())
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .spawn()
        .is_ok()
}

/// Remove a directory tree without crossing mount-point device boundaries.
///
/// On Unix, captures `st_dev` of `dir` via `symlink_metadata`, walks without following
/// symlinks, refuses to descend into or delete any child whose `st_dev != root_dev`
/// (preserving mounted filesystems), and removes only entries on `root_dev`.
pub fn remove_dir_all_one_fs(dir: &Path) -> std::io::Result<()> {
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        remove_dir_all_with_dev_check_impl(dir, &|_, m| Some(m.dev()), false)
    }
    #[cfg(not(unix))]
    {
        match fs::symlink_metadata(dir) {
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(()),
            Err(e) => Err(e),
            Ok(m) if m.file_type().is_symlink() || !m.file_type().is_dir() => fs::remove_file(dir),
            Ok(_) => fs::remove_dir_all(dir),
        }
    }
}

/// Remove a directory tree using `dev_of` to enforce a single-filesystem device boundary.
///
/// Any child whose `dev_of(child)` differs from `dev_of(dir)` (or returns `None`) is left
/// untouched and never descended into. Symlinks are unlinked as links and never followed.
#[cfg(test)]
pub(crate) fn remove_dir_all_with_dev_check<F>(dir: &Path, dev_of: &F) -> std::io::Result<()>
where
    F: Fn(&Path) -> Option<u64> + Sync,
{
    remove_dir_all_with_dev_check_impl(dir, &|p, _| dev_of(p), false)
}

fn remove_dir_all_with_dev_check_impl<F>(
    dir: &Path,
    dev_of: &F,
    parallel: bool,
) -> std::io::Result<()>
where
    F: Fn(&Path, &fs::Metadata) -> Option<u64> + Sync,
{
    fn rm_rec<F>(
        path: &Path,
        root_dev: u64,
        dev_of: &F,
        depth: usize,
        parallel: bool,
    ) -> std::io::Result<()>
    where
        F: Fn(&Path, &fs::Metadata) -> Option<u64> + Sync,
    {
        let rd = match fs::read_dir(path) {
            Ok(rd) => rd,
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(()),
            Err(e) => return Err(e),
        };
        let mut subdirs = Vec::new();
        let mut files = Vec::new();
        let mut first_err: Option<std::io::Error> = None;
        for entry in rd {
            let entry = match entry {
                Ok(e) => e,
                Err(e) => {
                    first_err.get_or_insert(e);
                    continue;
                }
            };
            let p = entry.path();
            let meta = match fs::symlink_metadata(&p) {
                Ok(m) => m,
                Err(e) if e.kind() == std::io::ErrorKind::NotFound => continue,
                Err(e) => {
                    first_err.get_or_insert(e);
                    continue;
                }
            };
            if dev_of(&p, &meta) != Some(root_dev) {
                // Never descend into or delete entries on a different device (mount point).
                continue;
            }
            if meta.file_type().is_symlink() || !meta.file_type().is_dir() {
                files.push(p);
            } else {
                subdirs.push(p);
            }
        }
        for f in files {
            if let Err(e) = fs::remove_file(&f) {
                if e.kind() != std::io::ErrorKind::NotFound {
                    first_err.get_or_insert(e);
                }
            }
        }
        if parallel && depth < 2 && subdirs.len() > 1 {
            subdirs.par_iter().for_each(|sub| {
                let _ = rm_rec(sub, root_dev, dev_of, depth + 1, false);
            });
        } else if parallel && depth < 2 && subdirs.len() == 1 {
            if let Err(e) = rm_rec(&subdirs[0], root_dev, dev_of, depth + 1, true) {
                first_err.get_or_insert(e);
            }
        } else {
            for sub in subdirs {
                if let Err(e) = rm_rec(&sub, root_dev, dev_of, depth + 1, false) {
                    first_err.get_or_insert(e);
                }
            }
        }
        match fs::remove_dir(path) {
            Ok(()) => match first_err {
                Some(e) => Err(e),
                None => Ok(()),
            },
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => match first_err {
                Some(fe) => Err(fe),
                None => Ok(()),
            },
            Err(e) => Err(e),
        }
    }

    // A symlink is removed as a link: `read_dir` would follow it and delete the target's files.
    let root_meta = match fs::symlink_metadata(dir) {
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(()),
        Err(e) => return Err(e),
        Ok(m) if m.file_type().is_symlink() || !m.file_type().is_dir() => {
            return fs::remove_file(dir);
        }
        Ok(m) => m,
    };
    let Some(root_dev) = dev_of(dir, &root_meta) else {
        return Err(std::io::Error::other(
            "unable to determine device id for root directory",
        ));
    };
    rm_rec(dir, root_dev, dev_of, 0, parallel)
}

/// Remove a directory tree in parallel across top-level and second-level subdirectories,
/// without crossing mount-point device boundaries.
pub(crate) fn remove_dir_all_par(dir: &Path) -> std::io::Result<()> {
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        remove_dir_all_with_dev_check_impl(dir, &|_, m| Some(m.dev()), true)
    }
    #[cfg(not(unix))]
    {
        remove_dir_all_one_fs(dir)
    }
}

/// Resolve `(git_dir, common_git_dir)` in pure Rust (zero `git rev-parse` subprocesses),
/// supporting both ordinary `.git/` directories and linked Git worktree `.git` files.
pub(crate) fn resolve_git_dirs(repo_root: &Path) -> Option<(PathBuf, PathBuf)> {
    let dot_git = repo_root.join(".git");
    if dot_git.is_dir() {
        let canon = fs::canonicalize(&dot_git).unwrap_or(dot_git);
        return Some((canon.clone(), canon));
    }
    if dot_git.is_file() {
        let raw = fs::read_to_string(&dot_git).ok()?;
        let rest = raw.lines().next()?.trim().strip_prefix("gitdir:")?.trim();
        let gd = Path::new(rest);
        let git_dir_raw = if gd.is_absolute() {
            gd.to_path_buf()
        } else {
            repo_root.join(gd)
        };
        let git_dir = fs::canonicalize(&git_dir_raw).unwrap_or(git_dir_raw);
        let common_dir = if let Ok(cd) = fs::read_to_string(git_dir.join("commondir")) {
            let c = cd.trim();
            if !c.is_empty() {
                let cp = Path::new(c);
                let abs = if cp.is_absolute() {
                    cp.to_path_buf()
                } else {
                    git_dir.join(cp)
                };
                fs::canonicalize(&abs).unwrap_or(abs)
            } else {
                git_dir.clone()
            }
        } else {
            git_dir.clone()
        };
        return Some((git_dir, common_dir));
    }
    None
}

/// Resolve current `HEAD` commit OID in pure Rust (zero `git` subprocesses).
pub(crate) fn current_git_head_oid(repo_root: &Path) -> Option<String> {
    let (git_dir, common_dir) = resolve_git_dirs(repo_root)?;
    let head = fs::read_to_string(git_dir.join("HEAD")).ok()?;
    let trimmed = head.trim();
    if is_full_git_oid(trimmed) {
        return Some(trimmed.to_string());
    }
    let ref_name = trimmed.strip_prefix("ref:")?.trim();
    if let Ok(raw) = fs::read_to_string(common_dir.join(ref_name)) {
        let oid = raw.trim();
        if is_full_git_oid(oid) {
            return Some(oid.to_string());
        }
    }
    if let Ok(packed) = fs::read_to_string(common_dir.join("packed-refs")) {
        for line in packed.lines() {
            let line = line.trim();
            if line.is_empty() || line.starts_with('#') || line.starts_with('^') {
                continue;
            }
            if let Some((oid, name)) = line.split_once(' ') {
                if name.trim() == ref_name && is_full_git_oid(oid) {
                    return Some(oid.to_string());
                }
            }
        }
    }
    None
}

/// Write `slot/.git/HEAD` and maintain a slot-owned `.git/refs/` directory so that symbolic
/// branch names (`## main`, `## feature/foo`) work in `git status --short --branch` while
/// `git rev-parse HEAD` stays strictly frozen at `base_oid` even if the host repo commits to
/// the same branch while this slot is warm.
fn copy_git_ref_entry(src: &Path, dst: &Path) {
    let Ok(meta) = fs::symlink_metadata(src) else {
        return;
    };
    if meta.file_type().is_file() {
        let _ = fs::copy(src, dst);
    } else if meta.file_type().is_dir() {
        if fs::create_dir_all(dst).is_err() {
            return;
        }
        if let Ok(rd) = fs::read_dir(src) {
            for e in rd.flatten() {
                copy_git_ref_entry(&e.path(), &dst.join(e.file_name()));
            }
        }
    }
}

pub(crate) fn freeze_slot_git_head(
    slot_git: &Path,
    common_git: &Path,
    head_content: &str,
    base_oid: &str,
) {
    if !slot_git.is_dir() {
        return;
    }
    let slot_refs = slot_git.join("refs");
    // Migrate any legacy symlinked `.git/refs` from an older warm slot into a real directory.
    if slot_refs
        .symlink_metadata()
        .map(|m| m.file_type().is_symlink())
        .unwrap_or(false)
    {
        let _ = fs::remove_file(&slot_refs);
    }
    let _ = fs::create_dir_all(&slot_refs);

    // Copy `refs/remotes` and `refs/tags` (and any non-heads subdirs) into the Slot's private
    // gitdir so `origin/main` and tags resolve without symlinking into the host repository.
    let host_refs = common_git.join("refs");
    if let Ok(rd) = fs::read_dir(&host_refs) {
        for entry in rd.flatten() {
            let name = entry.file_name();
            if name == "heads" {
                continue;
            }
            let src = entry.path();
            let dst = slot_refs.join(&name);
            if dst
                .symlink_metadata()
                .map(|m| m.file_type().is_symlink())
                .unwrap_or(false)
            {
                let _ = fs::remove_file(&dst);
            }
            if dst.symlink_metadata().is_err() {
                copy_git_ref_entry(&src, &dst);
            }
        }
    }

    let _ = fs::write(slot_git.join("HEAD"), head_content);
    // A reused Slot starts a new history: drop the previous session's HEAD reflog so
    // `slot_head::check_slot_head` judges only moves made since this reset. Never follow a
    // symlinked `logs` into the host repository.
    let slot_logs = slot_git.join("logs");
    if slot_logs
        .symlink_metadata()
        .map(|m| m.file_type().is_dir())
        .unwrap_or(false)
    {
        let _ = fs::remove_file(slot_logs.join("HEAD"));
    }

    // If HEAD is symbolic (`ref: refs/heads/...`), pin that branch ref in the slot to `base_oid`.
    if let Some(ref_rel) = head_content.trim().strip_prefix("ref: ") {
        let ref_rel = ref_rel.trim();
        if ref_rel.starts_with("refs/heads/") && !ref_rel.contains("..") && base_oid.len() == 40 {
            let ref_path = slot_git.join(ref_rel);
            if let Some(parent) = ref_path.parent() {
                let _ = fs::create_dir_all(parent);
            }
            let _ = fs::write(&ref_path, format!("{base_oid}\n"));
        }
    }
}

/// Create a real slot-owned `.git/info` directory (never mutating the host repo's `.git/info/exclude`),
/// seeding `info/exclude` from `common_git/info/exclude` if present, symlinking any sibling `info/*`
/// entries (such as `info/attributes`), and excluding vepo slot markers & `.worktrees/` so `git status`
/// inside a slot stays spotless.
fn format_git_config_path(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for ch in s.chars() {
        match ch {
            '\\' => out.push_str("\\\\"),
            '"' => out.push_str("\\\""),
            _ => out.push(ch),
        }
    }
    out.push('"');
    out
}

/// Private per-Slot Git directory stored alongside the Slot in `<pool_root>/.git-slots/<slot_name>`,
/// referenced by a standard `.git` gitfile (`gitdir: ...`) inside `slot_dir`.
fn private_slot_git_dir(slot_dir: &Path) -> PathBuf {
    match (slot_dir.parent(), slot_dir.file_name()) {
        (Some(pool_root), Some(slot_name)) => pool_root.join(".git-slots").join(slot_name),
        _ => slot_dir.join(".git"),
    }
}

/// Initialize an isolated worktree-style `.git` file + private gitdir for `slot_dir`,
/// with zero symlinks into `common_git`.
fn init_isolated_slot_git(slot_dir: &Path, common_git: &Path) -> std::io::Result<PathBuf> {
    let slot_git = private_slot_git_dir(slot_dir);
    if slot_git.exists() {
        let _ = remove_dir_all_one_fs(&slot_git);
    }
    fs::create_dir_all(slot_git.join("objects/info"))?;
    fs::create_dir_all(slot_git.join("refs"))?;

    let host_objects = common_git.join("objects");
    if host_objects.is_dir() {
        let canon_objects = fs::canonicalize(&host_objects).unwrap_or(host_objects);
        fs::write(
            slot_git.join("objects/info/alternates"),
            format!("{}\n", canon_objects.display()),
        )?;
    }

    let common_config = common_git.join("config");
    let mut slot_config = String::new();
    if common_config.is_file() {
        let canon_cfg = fs::canonicalize(&common_config).unwrap_or(common_config);
        slot_config.push_str("[include]\n\tpath = ");
        slot_config.push_str(&format_git_config_path(&canon_cfg.to_string_lossy()));
        slot_config.push('\n');
    }
    fs::write(slot_git.join("config"), slot_config)?;

    let packed_refs = common_git.join("packed-refs");
    if packed_refs.is_file() {
        let _ = fs::copy(&packed_refs, slot_git.join("packed-refs"));
    }

    ensure_slot_git_info_excludes(&slot_git, common_git);

    let dot_git = slot_dir.join(".git");
    if dot_git.is_dir() {
        let _ = remove_dir_all_one_fs(&dot_git);
    } else if dot_git.symlink_metadata().is_ok() {
        let _ = fs::remove_file(&dot_git);
    }
    let canon_slot_git = fs::canonicalize(&slot_git).unwrap_or_else(|_| slot_git.clone());
    fs::write(&dot_git, format!("gitdir: {}\n", canon_slot_git.display()))?;
    Ok(canon_slot_git)
}

pub(crate) fn ensure_slot_git_info_excludes(slot_git: &Path, common_git: &Path) {
    if !slot_git.is_dir() {
        return;
    }
    let slot_info = slot_git.join("info");
    if slot_info
        .symlink_metadata()
        .map(|m| m.file_type().is_symlink())
        .unwrap_or(false)
    {
        let _ = fs::remove_file(&slot_info);
    }
    if fs::create_dir_all(&slot_info).is_err() {
        return;
    }
    let host_info = common_git.join("info");
    if host_info.is_dir() {
        if let Ok(entries) = fs::read_dir(&host_info) {
            for entry in entries.flatten() {
                let name = entry.file_name();
                if name == "exclude" {
                    continue;
                }
                let dst = slot_info.join(&name);
                if !dst.exists() && dst.symlink_metadata().is_err() && entry.path().is_file() {
                    let _ = fs::copy(entry.path(), &dst);
                }
            }
        }
    }
    let exclude = slot_info.join("exclude");
    let raw_existing = if exclude.is_file() {
        fs::read_to_string(&exclude).unwrap_or_default()
    } else {
        fs::read_to_string(host_info.join("exclude")).unwrap_or_default()
    };
    // Strip legacy wildcard lines (`.vepo-slot-*` / `/.vepo-slot-*`) from reused slots so
    // user-tracked files like `.vepo-slot-notes` are never hidden from `git status`.
    let mut had_legacy_wildcard = false;
    let mut existing = String::with_capacity(raw_existing.len());
    for line in raw_existing.lines() {
        let trimmed = line.trim();
        if trimmed == ".vepo-slot-*" || trimmed == "/.vepo-slot-*" {
            had_legacy_wildcard = true;
            continue;
        }
        existing.push_str(line);
        existing.push('\n');
    }
    let mut markers: Vec<String> = vepo_core::SLOT_MARKER_FILES
        .iter()
        .map(|m| format!("/{m}"))
        .collect();
    markers.push("/.vepo-repo-root".to_string());
    markers.push(".worktrees/".to_string());
    let missing: Vec<&str> = markers
        .iter()
        .map(String::as_str)
        .filter(|m| !existing.lines().any(|l| l.trim() == *m))
        .collect();
    if had_legacy_wildcard || !missing.is_empty() || !exclude.is_file() {
        let mut updated = existing;
        if !updated.is_empty() && !updated.ends_with('\n') {
            updated.push('\n');
        }
        for m in missing {
            updated.push_str(m);
            updated.push('\n');
        }
        let _ = fs::write(&exclude, updated);
    }
}

#[derive(Debug, Clone, Default)]
pub struct HydrateReport {
    pub node_modules: usize,
    pub dist_dirs: usize,
    pub sync_files: usize,
    pub elapsed_ms: u128,
}

/// Environment for a Slot's own dependency install. A package manager that
/// links files from a shared store would let an edit in this Slot change the
/// store, the host and every other Slot. These cover `setup_cmd` too, for
/// package managers that read them; [`break_shared_module_links`] covers the rest.
const PRIVATE_INSTALL_ENV: &[(&str, &str)] = &[
    ("pnpm_config_package_import_method", "clone-or-copy"),
    ("pnpm_config_enable_global_virtual_store", "false"),
    // Yarn Berry's `hardlinks-global` links packages to its global cache.
    ("YARN_NM_MODE", "classic"),
];

/// The install command for a Slot whose dependency inputs differ from the
/// host's. pnpm hard-links from its store where it cannot clone (ext4), and
/// `pnpm-workspace.yaml` settings outrank environment variables in pnpm 10+,
/// so pass the import method on the command line. Bun hard-links from its
/// cache by default on Linux.
fn auto_install_cmd(slot_dir: &Path) -> Option<String> {
    if !slot_dir.join("package.json").is_file() {
        return None;
    }
    if slot_dir.join("pnpm-lock.yaml").is_file() {
        Some(
            "pnpm install --frozen-lockfile --prefer-offline \
             --config.package-import-method=clone-or-copy \
             --config.enable-global-virtual-store=false \
             --config.confirm-modules-purge=false"
                .to_owned(),
        )
    } else if slot_dir.join("bun.lock").is_file() || slot_dir.join("bun.lockb").is_file() {
        Some(if cfg!(target_os = "macos") {
            "bun install --frozen-lockfile".to_owned()
        } else {
            "bun install --frozen-lockfile --backend=copyfile".to_owned()
        })
    } else if slot_dir.join("package-lock.json").is_file()
        || slot_dir.join("npm-shrinkwrap.json").is_file()
    {
        Some("npm ci".to_string())
    } else if slot_dir.join("yarn.lock").is_file() {
        Some(
            if slot_dir.join(".yarnrc.yml").exists() {
                "yarn install --immutable"
            } else {
                "yarn install --frozen-lockfile"
            }
            .to_owned(),
        )
    } else {
        None
    }
}

/// Replace every hard-linked file under a `node_modules` directory of the
/// Slot with its own copy. Returns how many files were copied.
#[cfg(unix)]
fn break_shared_module_links(slot_dir: &Path) -> std::io::Result<usize> {
    use std::os::unix::fs::MetadataExt;
    let mut linked = Vec::new();
    let mut it = WalkDir::new(slot_dir).min_depth(1).into_iter();
    while let Some(entry) = it.next() {
        let entry = match entry {
            Ok(entry) => entry,
            Err(e)
                if e.io_error()
                    .is_some_and(|e| e.kind() == std::io::ErrorKind::NotFound) =>
            {
                continue
            }
            Err(e) => return Err(e.into()),
        };
        let rel = entry
            .path()
            .strip_prefix(slot_dir)
            .expect("walked below slot");
        if entry.file_type().is_dir()
            && entry.depth() == 1
            && matches!(
                entry.file_name().to_str(),
                Some(".git" | ".vepo" | ".worktrees" | ".pnpm-store" | "target")
            )
        {
            it.skip_current_dir();
        } else if entry.file_type().is_file()
            && entry.metadata()?.nlink() > 1
            && rel.components().any(|c| c.as_os_str() == "node_modules")
        {
            linked.push(entry.into_path());
        }
    }
    linked.par_iter().try_for_each(|path| {
        let tmp = path.with_file_name(format!(
            ".vepo-unlink-{}",
            path.file_name().unwrap_or_default().to_string_lossy()
        ));
        let _ = fs::remove_file(&tmp);
        // A clone shares no inode with the original: writes stay private.
        clone_file_preserving_mtime(path, &tmp).or_else(|_| fs::copy(path, &tmp).map(drop))?;
        fs::rename(&tmp, path)
    })?;
    Ok(linked.len())
}

fn with_dep_progress<T>(path: Option<&Path>, work: impl FnOnce() -> T) -> T {
    let Some(path) = path else {
        return work();
    };
    std::thread::scope(|scope| {
        let (stop, rx) = std::sync::mpsc::channel::<()>();
        scope.spawn(move || {
            let progress = crate::StartupProgress::new(Some(path.to_owned()));
            let mut ticks = 0;
            while let Err(std::sync::mpsc::RecvTimeoutError::Timeout) =
                rx.recv_timeout(std::time::Duration::from_millis(500))
            {
                ticks += 1;
                progress.tick("deps-install", ticks, 0);
            }
        });
        let result = work();
        drop(stop);
        result
    })
}

// Overlay files are path-addressed. Following a package alias here could
// modify another workspace or an externally installed dependency.
fn check_module_parents(slot: &Path, rel: &str) -> Result<(), ProjectError> {
    if rel.split('/').any(|name| name == "node_modules")
        && Path::new(rel)
            .ancestors()
            .skip(1)
            .any(|p| slot.join(p).is_symlink())
    {
        return Err(ProjectError::Backend(format!(
            "Cannot overlay dependencies through a linked parent: {rel}"
        )));
    }
    Ok(())
}

/// Package caches recreated empty in a Slot instead of copied (as the
/// read-only projection does). Their contents never decide test results.
const EPHEMERAL_MODULE_DIRS: &[&str] = &[".vite", ".vite-temp", ".cache"];
/// Per-package fingerprint of a Slot's private copy, kept inside that copy.
const WRITABLE_MANIFEST: &str = ".vepo-writable-manifest";
const WRITABLE_MANIFEST_VERSION: &str = "vepo-writable-modules v2";

/// Seed `dst` with a private copy of `src` (a host or cached `node_modules`),
/// retaining pnpm's relative links inside that copy. Never populate an old
/// projection in place: it may contain host links. A symlinked virtual store
/// gets its own copy as well.
///
/// The copy is reused across assignments: `dst` keeps a per-package
/// fingerprint (inode, size, mtime and ctime of every entry) taken when it was
/// seeded, and the identity of each source package entry (one `lstat`, plus
/// the target of a link). Only packages whose fingerprint or source identity
/// changed, or that either side added or removed, are seeded again. A new
/// installation on the host, or anything that cannot be verified, leads to a
/// full seed.
fn replace_writable_modules(
    host: &Path,
    slot: &Path,
    src: &Path,
    dst: &Path,
) -> std::io::Result<()> {
    let seed = WritableSeed::new(host, slot, src, dst)?;
    #[cfg(unix)]
    if let Some(recorded) = seed.read_manifest() {
        match seed.refresh(&recorded) {
            Ok(()) => return Ok(()),
            Err(e) => eprintln!(
                "[vepo deps] could not refresh {} in place ({e}); copying it again",
                dst.display()
            ),
        }
    }
    #[cfg(unix)]
    let (stamp, sources) = (seed.source_stamp(), seed.source_ids()?);
    remove_dir_all_par(dst)?;
    if let Some(parent) = dst.parent() {
        fs::create_dir_all(parent)?;
    }
    fs::create_dir(dst)?;
    let entries: Vec<_> = fs::read_dir(&seed.source_root)?.collect::<Result<_, _>>()?;
    entries.par_iter().try_for_each(|entry| {
        let name = entry.file_name();
        let target = dst.join(&name);
        if name == WRITABLE_MANIFEST {
            Ok(())
        } else if EPHEMERAL_MODULE_DIRS.iter().any(|e| name == *e) {
            fs::create_dir(&target)
        } else if name == ".pnpm" {
            match &seed.store_source {
                Some(store) => clone_tree_par(store, &target, 1),
                None => clone_tree_par(&entry.path(), &target, 0),
            }
        } else {
            clone_tree_par(&entry.path(), &target, 1)
        }
    })?;
    #[cfg(unix)]
    {
        let units = seed.units()?;
        units
            .par_iter()
            .try_for_each(|unit| seed.relink(&dst.join(unit)))?;
        let (prints, fine) = seed.fingerprints(&units)?;
        // The record must describe what was copied: a host install that ran
        // during the copy leaves no record, so the next open copies again.
        if seed.source_stamp() == stamp
            && seed.source_ids().ok().as_ref() == Some(&sources)
            && units.iter().eq(sources.keys())
        {
            seed.write_manifest(prints, &sources, fine, &stamp)?;
        } else {
            seed.forget_manifest()?;
        }
    }
    Ok(())
}

/// Clone `src` to `dst` (which must not exist). Directories up to `split`
/// levels down are cloned entry by entry in parallel; deeper ones whole.
fn clone_tree_par(src: &Path, dst: &Path, split: usize) -> std::io::Result<()> {
    let ft = fs::symlink_metadata(src)?.file_type();
    if ft.is_symlink() {
        #[cfg(unix)]
        std::os::unix::fs::symlink(fs::read_link(src)?, dst)?;
        Ok(())
    } else if !ft.is_dir() {
        apfs_clonefile(src, dst)
    } else if split == 0 {
        clone_or_copy_dir(src, dst)
    } else {
        fs::create_dir(dst)?;
        let entries: Vec<_> = fs::read_dir(src)?.collect::<Result<_, _>>()?;
        entries
            .par_iter()
            .try_for_each(|e| clone_tree_par(&e.path(), &dst.join(e.file_name()), split - 1))
    }
}

/// Merkle hash of the metadata of `path` and everything below it, walking
/// directories in parallel (one package can hold most of the files). Also
/// reports whether any ctime had a sub-second part.
#[cfg(unix)]
fn tree_fingerprint(path: &Path, meta: &fs::Metadata) -> std::io::Result<(blake3::Hash, bool)> {
    use std::os::unix::fs::MetadataExt;
    let mut hash = blake3::Hasher::new();
    let mut fine_ctime = meta.ctime_nsec() != 0;
    for v in [
        meta.mode() as i64,
        meta.ino() as i64,
        meta.size() as i64,
        meta.mtime(),
        meta.mtime_nsec(),
        meta.ctime(),
        meta.ctime_nsec(),
        meta.nlink() as i64,
    ] {
        hash.update(&v.to_le_bytes());
    }
    if meta.is_dir() {
        let mut children: Vec<_> = fs::read_dir(path)?
            .map(|e| e.map(|e| e.file_name()))
            .collect::<Result<_, _>>()?;
        children.sort();
        let prints = children
            .par_iter()
            .map(|name| {
                let child = path.join(name);
                tree_fingerprint(&child, &fs::symlink_metadata(&child)?)
            })
            .collect::<std::io::Result<Vec<_>>>()?;
        for (name, (print, fine)) in children.iter().zip(prints) {
            hash.update(name.as_encoded_bytes());
            hash.update(b"\0");
            hash.update(print.as_bytes());
            fine_ctime |= fine;
        }
    }
    Ok((hash.finalize(), fine_ctime))
}

/// Packages are the unit of reuse: entries of `.pnpm` (read from `store` when
/// given, which may be a linked virtual store), entries of scope directories,
/// and every other top-level entry of `root`.
#[cfg(unix)]
fn list_module_units(root: &Path, store: Option<&Path>) -> std::io::Result<Vec<String>> {
    let utf8 = |name: std::ffi::OsString| {
        name.into_string()
            .map_err(|_| std::io::Error::other("non-UTF-8 package name"))
    };
    let mut units = Vec::new();
    for entry in fs::read_dir(root)? {
        let entry = entry?;
        let name = utf8(entry.file_name())?;
        if name == WRITABLE_MANIFEST || EPHEMERAL_MODULE_DIRS.contains(&name.as_str()) {
            continue;
        }
        let is_dir = entry.file_type()?.is_dir();
        let container = match (name.as_str(), store) {
            (".pnpm", Some(store)) => Some(store.to_owned()),
            (".pnpm", None) if is_dir => Some(entry.path()),
            (n, _) if n.starts_with('@') && is_dir => Some(entry.path()),
            _ => None,
        };
        match container {
            Some(dir) => {
                for child in fs::read_dir(dir)? {
                    units.push(format!("{name}/{}", utf8(child?.file_name())?));
                }
            }
            None => units.push(name),
        }
    }
    if units.iter().any(|u| u.contains(['\t', '\n'])) {
        return Err(std::io::Error::other("unsupported package name"));
    }
    units.sort();
    Ok(units)
}

struct WritableSeed<'a> {
    host: &'a Path,
    canonical_host: PathBuf,
    slot: &'a Path,
    dst: &'a Path,
    source_root: PathBuf,
    /// The source's virtual store when it is a separate (symlinked) directory.
    store_source: Option<PathBuf>,
    canonical_store: Option<PathBuf>,
}

impl<'a> WritableSeed<'a> {
    fn new(host: &'a Path, slot: &'a Path, src: &Path, dst: &'a Path) -> std::io::Result<Self> {
        let source_root = fs::canonicalize(src)?;
        let canonical_store = fs::canonicalize(src.join(".pnpm")).ok();
        let store_source = canonical_store
            .clone()
            .filter(|_| src.join(".pnpm").is_symlink());
        Ok(Self {
            host,
            canonical_host: fs::canonicalize(host)?,
            slot,
            dst,
            source_root,
            store_source,
            canonical_store,
        })
    }

    /// The source path a unit of `dst` was copied from.
    fn unit_source(&self, unit: &str) -> PathBuf {
        match (unit.strip_prefix(".pnpm/"), &self.canonical_store) {
            (Some(rest), Some(store)) => store.join(rest),
            _ => self.source_root.join(unit),
        }
    }

    /// An absolute link into the host (or a linked virtual store) still
    /// points outside a clone. Use relative paths so sibling clones work too.
    #[cfg(unix)]
    fn relink(&self, root: &Path) -> std::io::Result<()> {
        let store = self.dst.join(".pnpm");
        for entry in WalkDir::new(root).follow_root_links(false) {
            let entry = entry?;
            if !entry.file_type().is_symlink() {
                continue;
            }
            let link = fs::read_link(entry.path())?;
            if !link.is_absolute() {
                continue;
            }
            let mapped = self
                .canonical_store
                .as_ref()
                .and_then(|base| link.strip_prefix(base).ok())
                .map(|rel| store.join(rel))
                .or_else(|| {
                    link.strip_prefix(&self.source_root)
                        .ok()
                        .map(|rel| self.dst.join(rel))
                })
                .or_else(|| {
                    link.strip_prefix(self.host)
                        .or_else(|_| link.strip_prefix(&self.canonical_host))
                        .ok()
                        .map(|rel| self.slot.join(rel))
                });
            if let Some(target) = mapped {
                let parent = entry.path().parent().expect("nested symlink");
                let mut relative = PathBuf::new();
                for _ in parent
                    .strip_prefix(self.slot)
                    .expect("under slot")
                    .components()
                {
                    relative.push("..");
                }
                relative.push(target.strip_prefix(self.slot).expect("mapped to slot"));
                fs::remove_file(entry.path())?;
                std::os::unix::fs::symlink(relative, entry.path())?;
            }
        }
        Ok(())
    }

    /// Identity of the source installation. Package managers rewrite these
    /// files and directories on every install; a change means a full seed.
    #[cfg(unix)]
    fn source_stamp(&self) -> String {
        use std::os::unix::fs::MetadataExt;
        let store = self
            .canonical_store
            .clone()
            .unwrap_or_else(|| self.source_root.join(".pnpm"));
        let mut stamp = format!("{}|{}", self.source_root.display(), store.display());
        // A nested installation (`packages/app/node_modules`) has no install
        // metadata of its own; the root installation's covers it.
        let root = self.host.join("node_modules");
        for path in [
            root.join(".modules.yaml"),
            root.join(".pnpm/lock.yaml"),
            root.join(".package-lock.json"),
            root.join(".yarn-integrity"),
            root.join(".yarn-state.yml"),
            root.join(".bun-tag"),
            self.source_root.clone(),
            store.clone(),
            self.source_root.join(".modules.yaml"),
            store.join("lock.yaml"),
            self.source_root.join(".package-lock.json"),
            self.source_root.join(".yarn-integrity"),
            self.source_root.join(".yarn-state.yml"),
        ] {
            match fs::symlink_metadata(&path) {
                Ok(m) => stamp.push_str(&format!(
                    "|{}:{}:{}:{}.{}",
                    m.dev(),
                    m.ino(),
                    m.size(),
                    m.mtime(),
                    m.mtime_nsec()
                )),
                Err(_) => stamp.push_str("|-"),
            }
        }
        stamp
    }

    #[cfg(unix)]
    fn dst_identity(&self) -> Option<String> {
        use std::os::unix::fs::MetadataExt;
        let m = fs::symlink_metadata(self.dst).ok()?;
        m.is_dir()
            .then(|| format!("{}|{}:{}", self.dst.display(), m.dev(), m.ino()))
    }

    /// Packages are the unit of reuse: entries of `.pnpm`, scoped packages,
    /// and every other top-level entry.
    #[cfg(unix)]
    fn units(&self) -> std::io::Result<Vec<String>> {
        list_module_units(self.dst, None)
    }

    /// Identity of every source package entry: about one `lstat` per
    /// package. Catches what the install metadata does not, such as a
    /// re-pointed link inside a scope directory or a hoisted package
    /// replaced in place.
    #[cfg(unix)]
    fn source_ids(&self) -> std::io::Result<BTreeMap<String, String>> {
        use std::os::unix::fs::MetadataExt;
        list_module_units(&self.source_root, self.canonical_store.as_deref())?
            .into_par_iter()
            .map(|unit| {
                let path = self.unit_source(&unit);
                let m = fs::symlink_metadata(&path)?;
                let mut id = format!(
                    "{}:{}:{}:{}:{}.{}:{}.{}",
                    m.mode(),
                    m.dev(),
                    m.ino(),
                    m.size(),
                    m.mtime(),
                    m.mtime_nsec(),
                    m.ctime(),
                    m.ctime_nsec()
                );
                if m.file_type().is_symlink() {
                    id.push_str(&fs::read_link(&path)?.to_string_lossy());
                }
                Ok((unit, blake3::hash(id.as_bytes()).to_hex()[..32].to_owned()))
            })
            .collect()
    }

    #[cfg(unix)]
    fn forget_manifest(&self) -> std::io::Result<()> {
        match fs::remove_file(self.dst.join(WRITABLE_MANIFEST)) {
            Err(e) if e.kind() != std::io::ErrorKind::NotFound => Err(e),
            _ => Ok(()),
        }
    }

    /// Hash the metadata of every entry of one unit. Any write to a file
    /// changes its ctime; replacing it changes its inode.
    #[cfg(unix)]
    fn fingerprint(&self, unit: &str) -> std::io::Result<(String, bool)> {
        let path = self.dst.join(unit);
        let (hash, fine_ctime) = tree_fingerprint(&path, &fs::symlink_metadata(&path)?)?;
        Ok((hash.to_hex()[..32].to_owned(), fine_ctime))
    }

    #[cfg(unix)]
    fn fingerprints(&self, units: &[String]) -> std::io::Result<(BTreeMap<String, String>, bool)> {
        let all: Vec<_> = units
            .par_iter()
            .map(|u| self.fingerprint(u).map(|(h, fine)| (u.clone(), h, fine)))
            .collect::<Result<_, _>>()?;
        let fine = all.iter().any(|(_, _, fine)| *fine);
        Ok((all.into_iter().map(|(u, h, _)| (u, h)).collect(), fine))
    }

    #[cfg(unix)]
    fn write_manifest(
        &self,
        prints: BTreeMap<String, String>,
        sources: &BTreeMap<String, String>,
        fine: bool,
        stamp: &str,
    ) -> std::io::Result<()> {
        let path = self.dst.join(WRITABLE_MANIFEST);
        let Some(identity) = self.dst_identity() else {
            return Ok(());
        };
        if !fine && !prints.is_empty() {
            // Whole-second timestamps cannot reveal a same-size write made
            // in the second the copy was taken. Seed again next time.
            return self.forget_manifest();
        }
        let mut text = format!("{WRITABLE_MANIFEST_VERSION}\n{stamp}\n{identity}\n");
        for (unit, hash) in prints {
            let Some(source) = sources.get(&unit) else {
                return self.forget_manifest();
            };
            text.push_str(&format!("{unit}\t{hash}\t{source}\n"));
        }
        let tmp = self.dst.join(format!("{WRITABLE_MANIFEST}.tmp"));
        fs::write(&tmp, text)?;
        fs::rename(tmp, path)
    }

    /// The recorded fingerprints, if they describe this copy of this source.
    #[cfg(unix)]
    fn read_manifest(&self) -> Option<BTreeMap<String, (String, String)>> {
        let text = fs::read_to_string(self.dst.join(WRITABLE_MANIFEST)).ok()?;
        let mut lines = text.lines();
        if lines.next()? != WRITABLE_MANIFEST_VERSION
            || lines.next()? != self.source_stamp()
            || lines.next()? != self.dst_identity()?
        {
            return None;
        }
        lines
            .map(|line| {
                let mut fields = line.split('\t');
                let (unit, hash, source) = (fields.next()?, fields.next()?, fields.next()?);
                Some((unit.to_owned(), (hash.to_owned(), source.to_owned())))
            })
            .collect()
    }

    /// Seed again only the units whose fingerprint or source identity
    /// changed since the copy was taken; drop units the source no longer has
    /// and add the ones it gained.
    #[cfg(unix)]
    fn refresh(&self, recorded: &BTreeMap<String, (String, String)>) -> std::io::Result<()> {
        let stamp = self.source_stamp();
        let sources = self.source_ids()?;
        let current_units = self.units()?;
        let (mut current, fine) = self.fingerprints(&current_units)?;
        let stale: BTreeSet<String> = current
            .keys()
            .chain(recorded.keys())
            .chain(sources.keys())
            .filter(|unit| {
                let Some((hash, source)) = recorded.get(*unit) else {
                    return true;
                };
                current.get(*unit) != Some(hash) || sources.get(*unit) != Some(source)
            })
            .cloned()
            .collect();
        if stale.is_empty() {
            return Ok(());
        }
        for unit in &stale {
            remove_dir_all_par(&self.dst.join(unit))?;
            current.remove(unit);
        }
        let reseeded: Vec<_> = stale
            .par_iter()
            .filter(|unit| sources.contains_key(*unit))
            .map(|unit| {
                let target = self.dst.join(unit);
                if let Some(parent) = target.parent() {
                    fs::create_dir_all(parent)?;
                }
                clone_tree_par(&self.unit_source(unit), &target, 0)?;
                self.relink(&target)?;
                Ok((unit.clone(), self.fingerprint(unit)?.0))
            })
            .collect::<std::io::Result<_>>()?;
        current.extend(reseeded);
        if self.units()?.iter().ne(sources.keys()) || current.keys().ne(sources.keys()) {
            return Err(std::io::Error::other("package set differs from the source"));
        }
        if self.source_stamp() != stamp || self.source_ids()? != sources {
            return self.forget_manifest();
        }
        self.write_manifest(current, &sources, fine, &stamp)
    }
}

fn clone_or_copy_dir(src: &Path, dst: &Path) -> std::io::Result<()> {
    #[cfg(target_os = "macos")]
    {
        if apfs_clonefile(src, dst).is_ok() {
            return Ok(());
        }
    }
    fs::create_dir_all(dst)?;
    for entry in WalkDir::new(src) {
        let entry = entry?;
        let p = entry.path();
        let Ok(rel) = p.strip_prefix(src) else {
            continue;
        };
        if rel.as_os_str().is_empty() {
            continue;
        }
        let target = dst.join(rel);
        let ft = entry.file_type();
        if ft.is_dir() {
            fs::create_dir_all(&target)?;
        } else if ft.is_symlink() {
            let link = fs::read_link(p)?;
            #[cfg(unix)]
            std::os::unix::fs::symlink(link, &target)?;
            #[cfg(not(unix))]
            let _ = fs::write(&target, link.to_string_lossy().as_bytes());
        } else if ft.is_file() {
            if let Some(parent) = target.parent() {
                fs::create_dir_all(parent)?;
            }
            apfs_clonefile(p, &target)?;
        }
    }
    Ok(())
}

/// Fast, idempotent hydration of a GUI-created cold Git worktree (Codex Desktop, T3 Code,
/// Cursor, Windsurf, Zed, VS Code Copilot) from `source_repo`:
/// - Projects `node_modules` (shallow symlinks + local `.bin`/`@scope` clones)
/// - CoW-clones pre-built workspace `dist/` directories (depth <= 3)
/// - Copies/clones declared `sync_files` from `vepo.toml`
pub fn hydrate_worktree(
    source_repo: &Path,
    target_dir: &Path,
    sync_files: &[String],
    writable_deps: bool,
    force: bool,
) -> Result<HydrateReport, ProjectError> {
    let t0 = Instant::now();
    let src_canon = fs::canonicalize(source_repo).unwrap_or_else(|_| source_repo.to_path_buf());
    let dst_canon = fs::canonicalize(target_dir).unwrap_or_else(|_| target_dir.to_path_buf());
    if src_canon == dst_canon {
        return Ok(HydrateReport {
            elapsed_ms: t0.elapsed().as_millis(),
            ..Default::default()
        });
    }

    let helper = MacWarmSkeletonProjector::new(&src_canon, "HEAD");
    let mut report = HydrateReport::default();

    let mut it = WalkDir::new(&src_canon).max_depth(3).into_iter();
    while let Some(Ok(entry)) = it.next() {
        let p = entry.path();
        if p == src_canon || !entry.file_type().is_dir() {
            continue;
        }
        let name = entry.file_name().to_string_lossy();
        if matches!(
            name.as_ref(),
            ".git" | ".vepo" | "target" | ".pnpm-store" | ".worktrees"
        ) {
            it.skip_current_dir();
            continue;
        }
        if name == "node_modules" {
            if let Ok(rel) = p.strip_prefix(&src_canon) {
                let dst_nm = dst_canon.join(rel);
                if force && (dst_nm.exists() || dst_nm.symlink_metadata().is_ok()) {
                    let _ = fs::remove_dir_all(&dst_nm);
                    let _ = fs::remove_file(&dst_nm);
                }
                if !dst_nm.exists() && dst_nm.symlink_metadata().is_err() {
                    if let Some(parent) = dst_nm.parent() {
                        let _ = fs::create_dir_all(parent);
                    }
                    if helper.project_node_modules(p, &dst_nm).is_ok() {
                        if writable_deps {
                            let dst_pnpm = dst_nm.join(".pnpm");
                            let src_pnpm = p.join(".pnpm");
                            if dst_pnpm
                                .symlink_metadata()
                                .map(|m| m.file_type().is_symlink())
                                .unwrap_or(false)
                                && src_pnpm.is_dir()
                            {
                                let _ = fs::remove_file(&dst_pnpm);
                                let _ = clone_or_copy_dir(&src_pnpm, &dst_pnpm);
                            }
                        }
                        report.node_modules += 1;
                    }
                }
            }
            it.skip_current_dir();
            continue;
        }
        if name == "dist" {
            if let Ok(rel) = p.strip_prefix(&src_canon) {
                let dst_dist = dst_canon.join(rel);
                if force && (dst_dist.exists() || dst_dist.symlink_metadata().is_ok()) {
                    let _ = fs::remove_dir_all(&dst_dist);
                }
                if !dst_dist.exists() && dst_dist.symlink_metadata().is_err() {
                    if let Some(parent) = dst_dist.parent() {
                        let _ = fs::create_dir_all(parent);
                    }
                    if clone_or_copy_dir(p, &dst_dist).is_ok() {
                        report.dist_dirs += 1;
                    }
                }
            }
            it.skip_current_dir();
        }
    }

    for clean in resolve_sync_file_paths(&src_canon, sync_files) {
        let src = src_canon.join(&clean);
        let dst = dst_canon.join(&clean);
        if src.is_file() {
            if force && (dst.exists() || dst.symlink_metadata().is_ok()) {
                let _ = fs::remove_file(&dst);
            }
            if !dst.exists() {
                if let Some(parent) = dst.parent() {
                    let _ = fs::create_dir_all(parent);
                }
                if apfs_clonefile(&src, &dst).is_ok() {
                    report.sync_files += 1;
                }
            }
        }
    }

    report.elapsed_ms = t0.elapsed().as_millis();
    Ok(report)
}

/// pnpm 10+ writes `pnpm-lock.yaml` as two YAML documents: an "env" document (package-manager and
/// config dependencies) followed by the main lockfile. `node_modules/.pnpm/lock.yaml` records only
/// the main document. Return the main document so the two can be compared and hashed consistently.
pub fn pnpm_main_lock_document(bytes: &[u8]) -> &[u8] {
    if !bytes.starts_with(b"---\n") && !bytes.starts_with(b"---\r\n") {
        return bytes;
    }
    let mut last = None;
    let mut i = 0;
    while let Some(pos) = bytes[i..].windows(5).position(|w| w == b"\n---\n") {
        last = Some(i + pos + 5);
        i += pos + 1;
    }
    match last {
        Some(start) => &bytes[start..],
        None => &bytes[4..],
    }
}

/// Fast (<0.5 ms), non-fatal staleness check run when `sync_slot_deps` reuses host/warm
/// `node_modules/` without running a fresh package-manager install.
/// Emits a single clear `[vepo] WARNING: ...` to stderr and returns `Some(msg)` if the
/// installed lock metadata does not match the slot's lockfile; returns `None` silently when clean.
fn warn_if_warm_deps_stale(_repo_root: &Path, slot_dir: &Path) -> Option<String> {
    let pnpm_lock = slot_dir.join("pnpm-lock.yaml");
    let pnpm_installed = slot_dir.join("node_modules/.pnpm/lock.yaml");
    if let (Ok(lock_meta), Ok(installed_meta)) =
        (fs::metadata(&pnpm_lock), fs::metadata(&pnpm_installed))
    {
        if lock_meta.is_file() && installed_meta.is_file() {
            let differs = match (fs::read(&pnpm_lock), fs::read(&pnpm_installed)) {
                (Ok(a), Ok(b)) => pnpm_main_lock_document(&a) != pnpm_main_lock_document(&b),
                _ => false,
            };
            if differs {
                let msg = "[vepo] WARNING: warm node_modules/.pnpm/lock.yaml does not match pnpm-lock.yaml; test results may use stale packages (run install or use --writable-deps)".to_string();
                eprintln!("{msg}");
                return Some(msg);
            }
            return None;
        }
    }

    let npm_lock = slot_dir.join("package-lock.json");
    let npm_installed = slot_dir.join("node_modules/.package-lock.json");
    if let (Ok(lock_meta), Ok(installed_meta)) =
        (fs::metadata(&npm_lock), fs::metadata(&npm_installed))
    {
        if lock_meta.is_file() && installed_meta.is_file() {
            let is_newer = match (lock_meta.modified(), installed_meta.modified()) {
                (Ok(lock_t), Ok(inst_t)) => lock_t
                    .duration_since(inst_t)
                    .map(|d| d > std::time::Duration::from_secs(1))
                    .unwrap_or(false),
                _ => false,
            };
            if is_newer {
                let msg = "[vepo] WARNING: warm node_modules/.package-lock.json is older than package-lock.json; test results may use stale packages (run install or use --writable-deps)".to_string();
                eprintln!("{msg}");
                return Some(msg);
            }
            return None;
        }
    }

    None
}

#[cfg(test)]
mod tests {
    #[test]
    fn prune_empty_parents_stops_at_non_empty_dir_and_slot_root() {
        let td = tempfile::tempdir().unwrap();
        let slot = td.path().join("slot-0");
        std::fs::create_dir_all(slot.join("pfv/new")).unwrap();
        std::fs::create_dir_all(slot.join("src/a/b")).unwrap();
        std::fs::write(slot.join("src/keep.txt"), "x").unwrap();

        // Only empty ancestors of the removed file go; the slot root always stays.
        super::prune_empty_parents(&slot, &slot.join("pfv/new/added.txt"));
        assert!(!slot.join("pfv").exists());
        assert!(slot.is_dir());

        // Stops at the first non-empty ancestor (`src` still holds `keep.txt`).
        super::prune_empty_parents(&slot, &slot.join("src/a/b/gone.txt"));
        assert!(!slot.join("src/a").exists());
        assert!(slot.join("src/keep.txt").is_file());

        // A file directly under the root, or a path outside the slot, prunes nothing.
        super::prune_empty_parents(&slot, &slot.join("top.txt"));
        let outside = td.path().join("elsewhere/empty");
        std::fs::create_dir_all(&outside).unwrap();
        super::prune_empty_parents(&slot, &outside.join("f.txt"));
        assert!(slot.is_dir());
        assert!(outside.is_dir());

        // A symlinked component (`target` -> shared cache): never rmdir through it.
        #[cfg(unix)]
        {
            let cache = td.path().join("shared-cache");
            std::fs::create_dir_all(cache.join("debug/deps")).unwrap();
            std::os::unix::fs::symlink(&cache, slot.join("target")).unwrap();
            super::prune_empty_parents(&slot, &slot.join("target/debug/deps/x.o"));
            assert!(
                cache.join("debug/deps").is_dir(),
                "pruned through a symlink"
            );
            assert!(slot.join("target").symlink_metadata().is_ok());
        }
    }

    #[test]
    fn pnpm_main_lock_document_strips_pnpm10_env_document() {
        let main = b"lockfileVersion: '9.0'\n\nimporters:\n  .: {}\n";
        let multi = [
            b"---\nlockfileVersion: '9.0'\n\nimporters:\n  .:\n    packageManagerDependencies: {}\n---\n".as_slice(),
            main.as_slice(),
        ]
        .concat();
        assert_eq!(super::pnpm_main_lock_document(&multi), main.as_slice());
        // Single-document lockfiles (pnpm <= 9, and the installed copy) are returned unchanged.
        assert_eq!(super::pnpm_main_lock_document(main), main.as_slice());
        let single_with_marker = b"---\nlockfileVersion: '9.0'\n";
        assert_eq!(
            super::pnpm_main_lock_document(single_with_marker),
            b"lockfileVersion: '9.0'\n".as_slice()
        );
    }

    use super::*;

    #[test]
    fn git_blob_sha1_hex_matches_git_hash_object() {
        // Known git hash-object outputs:
        // printf '' | git hash-object --stdin
        assert_eq!(
            git_blob_sha1_hex(b""),
            "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
        );
        // printf 'hello\n' | git hash-object --stdin
        assert_eq!(
            git_blob_sha1_hex(b"hello\n"),
            "ce013625030ba8dba906f756967f9e9ca394464a"
        );
        // Multi-block input (>64 bytes)
        let long = b"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef\n";
        let out = Command::new("git")
            .args(["hash-object", "--stdin"])
            .stdin(std::process::Stdio::piped())
            .stdout(std::process::Stdio::piped())
            .spawn()
            .and_then(|mut ch| {
                use std::io::Write;
                ch.stdin.as_mut().unwrap().write_all(long)?;
                ch.wait_with_output()
            });
        if let Ok(o) = out {
            if o.status.success() {
                let expected = String::from_utf8_lossy(&o.stdout).trim().to_string();
                assert_eq!(git_blob_sha1_hex(long), expected);
            }
        }
    }

    #[test]
    fn discover_default_sync_files_is_shallow_o1() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        fs::write(root.join(".env"), "A=1\n").unwrap();
        fs::write(root.join(".dev.vars"), "B=2\n").unwrap();
        fs::create_dir_all(root.join("config/credentials")).unwrap();
        fs::write(root.join("config/master.key"), "k1").unwrap();
        fs::write(root.join("config/credentials/development.key"), "k2").unwrap();
        fs::write(root.join("config/credentials/staging.key"), "k3").unwrap();
        fs::write(root.join("config/credentials/readme.txt"), "ignore").unwrap();
        fs::create_dir_all(root.join("apps/web")).unwrap();
        fs::write(root.join("apps/web/.env.local"), "C=3\n").unwrap();
        fs::create_dir_all(root.join("tools/cli")).unwrap();
        fs::write(root.join("tools/cli/.dev.vars"), "D=4\n").unwrap();
        // Deeply nested under packages/ should NOT be discovered by the O(1) default check
        fs::create_dir_all(root.join("packages/pkg-0/src")).unwrap();
        fs::write(root.join("packages/pkg-0/src/.env"), "DEEP=1\n").unwrap();

        let found = discover_default_sync_files(root);
        assert_eq!(
            found,
            vec![
                ".dev.vars",
                ".env",
                "apps/web/.env.local",
                "config/credentials/development.key",
                "config/credentials/staging.key",
                "config/master.key",
                "tools/cli/.dev.vars",
            ]
        );
    }

    #[test]
    fn compute_dep_env_key_from_host_prefers_installed_pnpm_lock() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        let cas = vepo_core::CasStore::open(root.join(".vepo-cas")).unwrap();

        fs::write(root.join("package.json"), "{\"name\":\"app\"}\n").unwrap();
        fs::write(
            root.join("pnpm-lock.yaml"),
            "lockfileVersion: '9.0'\nv: 2\n",
        )
        .unwrap();

        // 1. Fresh host: `node_modules/.pnpm/lock.yaml` matches `pnpm-lock.yaml` -> matches view key (fast path).
        fs::create_dir_all(root.join("node_modules/.pnpm")).unwrap();
        fs::write(
            root.join("node_modules/.pnpm/lock.yaml"),
            "lockfileVersion: '9.0'\nv: 2\n",
        )
        .unwrap();
        let view = VirtualView::new(root, &[], &cas);
        let view_key = MacWarmSkeletonProjector::compute_dep_env_key_from_view(&view);
        let host_key_fresh = MacWarmSkeletonProjector::compute_dep_env_key_from_host(root);
        assert!(view_key.is_some());
        assert_eq!(host_key_fresh, view_key);

        // 2. Stale host: `node_modules/.pnpm/lock.yaml` is older than `pnpm-lock.yaml` -> keys diverge!
        fs::write(
            root.join("node_modules/.pnpm/lock.yaml"),
            "lockfileVersion: '9.0'\nv: 1\n",
        )
        .unwrap();
        let host_key_stale = MacWarmSkeletonProjector::compute_dep_env_key_from_host(root);
        assert!(host_key_stale.is_some());
        assert_ne!(host_key_stale, view_key);

        // 3. Incomplete host: `node_modules/` exists with `pnpm-lock.yaml` but `.pnpm/lock.yaml` is missing -> None.
        fs::remove_file(root.join("node_modules/.pnpm/lock.yaml")).unwrap();
        let host_key_missing_lock = MacWarmSkeletonProjector::compute_dep_env_key_from_host(root);
        assert_eq!(host_key_missing_lock, None);
    }

    #[test]
    fn sync_slot_deps_writable_deps_skips_frozen_lockfile_when_pkg_changed() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        fs::create_dir_all(repo.join("node_modules/.pnpm/pkg@1.0.0")).unwrap();
        fs::create_dir_all(&slot).unwrap();

        fs::write(
            repo.join("package.json"),
            "{\"name\":\"app\",\"dependencies\":{}}\n",
        )
        .unwrap();
        fs::write(repo.join("pnpm-lock.yaml"), "lockfileVersion: '9.0'\n").unwrap();
        fs::write(
            repo.join("node_modules/.pnpm/lock.yaml"),
            "lockfileVersion: '9.0'\n",
        )
        .unwrap();
        fs::write(
            repo.join("node_modules/.pnpm/pkg@1.0.0/index.js"),
            "module.exports = 1;\n",
        )
        .unwrap();
        fs::write(
            slot.join("package.json"),
            "{\"name\":\"app\",\"dependencies\":{\"new-dep\":\"1.0.0\"}}\n",
        )
        .unwrap();
        fs::write(slot.join("pnpm-lock.yaml"), "lockfileVersion: '9.0'\n").unwrap();

        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let new_pkg = b"{\"name\":\"app\",\"dependencies\":{\"new-dep\":\"1.0.0\"}}\n";
        let blob_id = cas.put(new_pkg).unwrap();
        let ops = vec![vepo_core::DeltaOp {
            path: "package.json".to_string(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".to_string(),
            op: vepo_core::OpKind::PutBlob {
                blob: blob_id,
                executable: false,
                base_hash: None,
            },
        }];
        let view = VirtualView::new(&repo, &ops, &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");

        // Use a failing setup_cmd to prove `sync_slot_deps` skips running any pre-step under `writable_deps: true`.
        let opts = MountOpts {
            writable_deps: true,
            setup_cmd: Some("exit 99".to_string()),
            ..Default::default()
        };
        proj.sync_slot_deps(&slot, &view, &opts)
            .expect("writable_deps should skip frozen-lockfile/setup_cmd pre-step");

        assert_eq!(
            fs::read_to_string(slot.join(".vepo-slot-dep-key"))
                .unwrap()
                .trim(),
            "writable"
        );
        let slot_pnpm = slot.join("node_modules/.pnpm");
        assert!(
            slot_pnpm
                .symlink_metadata()
                .map(|m| m.file_type().is_dir())
                .unwrap_or(false),
            "slot node_modules/.pnpm should be a real writable directory"
        );
        assert!(slot_pnpm.join("pkg@1.0.0/index.js").is_file());
    }

    #[test]
    fn sync_slot_deps_keep_artifacts_preserves_prior_writable_pnpm() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        fs::create_dir_all(repo.join("node_modules/.pnpm")).unwrap();
        fs::create_dir_all(slot.join("node_modules/.pnpm/added-in-slot@2.0.0")).unwrap();

        fs::write(repo.join("package.json"), "{\"name\":\"app\"}\n").unwrap();
        fs::write(repo.join("pnpm-lock.yaml"), "lockfileVersion: '9.0'\n").unwrap();
        fs::write(
            repo.join("node_modules/.pnpm/lock.yaml"),
            "lockfileVersion: '9.0'\n",
        )
        .unwrap();
        fs::write(
            slot.join("node_modules/.pnpm/added-in-slot@2.0.0/marker.txt"),
            "kept\n",
        )
        .unwrap();
        fs::write(slot.join(".vepo-slot-dep-key"), "writable").unwrap();

        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let view = VirtualView::new(&repo, &[], &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");

        let opts = MountOpts {
            keep_artifacts: true,
            writable_deps: false,
            setup_cmd: Some("exit 99".to_string()),
            ..Default::default()
        };
        proj.sync_slot_deps(&slot, &view, &opts)
            .expect("keep_artifacts should preserve existing writable .pnpm dir");

        assert!(
            slot.join("node_modules/.pnpm/added-in-slot@2.0.0/marker.txt")
                .is_file(),
            "prior writable .pnpm contents must not be wiped"
        );
        assert_eq!(
            fs::read_to_string(slot.join(".vepo-slot-dep-key"))
                .unwrap()
                .trim(),
            "writable"
        );
    }

    #[test]
    fn slot_git_status_is_clean_with_symbolic_branch_and_readable_pool_name() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("vantage-core");
        fs::create_dir_all(repo.join("app/javascript/routes")).unwrap();
        fs::write(repo.join(".gitignore"), "app/javascript/routes/\n").unwrap();
        fs::write(repo.join("README.md"), "base\n").unwrap();
        fs::write(
            repo.join("app/javascript/app.ts"),
            "export const app = 1;\n",
        )
        .unwrap();
        fs::write(
            repo.join("app/javascript/routes/index.js"),
            "export const routes = {};\n",
        )
        .unwrap();

        let run_git = |args: &[&str]| {
            let out = Command::new("git")
                .args(args)
                .current_dir(&repo)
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
        run_git(&["init", "-q", "-b", "feature/tokenomics"]);
        run_git(&["config", "user.email", "qa@vepo.dev"]);
        run_git(&["config", "user.name", "QA"]);
        run_git(&["add", "."]);
        run_git(&["commit", "-q", "-m", "init"]);
        let head_oid = run_git(&["rev-parse", "HEAD"]);

        // Dirty the host working tree AND stage a new file to simulate a real dirty branch
        fs::write(repo.join("README.md"), "dirty-host-edit\n").unwrap();
        fs::write(repo.join("staged_only.txt"), "staged\n").unwrap();
        run_git(&["add", "staged_only.txt"]);

        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let view = VirtualView::new(&repo, &[], &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, &head_oid);

        // 1. Human-readable pool path uses clean repo basename (`vantage-core`)
        let pool_name = proj
            .pool_path()
            .file_name()
            .and_then(|s| s.to_str())
            .unwrap();
        assert_eq!(
            pool_name, "vantage-core",
            "expected clean repo basename pool dir, got `{pool_name}`"
        );

        let checkout = proj.mount(&view, &MountOpts::default()).unwrap();

        // Simulate untracked `.worktrees/` and exact vepo slot markers inside the slot
        fs::create_dir_all(checkout.mount_path.join(".worktrees/wt-1")).unwrap();
        fs::write(checkout.mount_path.join(".worktrees/wt-1/file.txt"), "x\n").unwrap();
        fs::write(checkout.mount_path.join(".vepo-slot-dirty"), "y\n").unwrap();
        fs::write(checkout.mount_path.join(".vepo-repo-root"), "z\n").unwrap();

        // Verify slot uses a real `.git` file pointing to an isolated private gitdir (no symlinks
        // into host `.git/`), `info` is a real directory, and host exclude/config are untouched.
        assert!(
            checkout
                .mount_path
                .join(".git")
                .symlink_metadata()
                .map(|m| m.file_type().is_file())
                .unwrap_or(false),
            "slot .git must be a regular gitfile, not a symlinked directory"
        );
        let slot_git = crate::slot_git_dir(&checkout.mount_path)
            .expect("slot_git_dir must resolve slot .git file");
        assert!(
            slot_git
                .join("config")
                .symlink_metadata()
                .map(|m| m.file_type().is_file())
                .unwrap_or(false),
            "slot git config must be a private file (not a symlink to host config)"
        );
        assert!(
            slot_git.join("objects/info/alternates").is_file(),
            "slot git objects must use alternates instead of symlinking host objects"
        );
        let slot_info = slot_git.join("info");
        assert!(
            slot_info
                .symlink_metadata()
                .map(|m| m.file_type().is_dir())
                .unwrap_or(false),
            "slot .git/info must be a real directory, not a symlink"
        );
        // Verify zero symlinks exist inside the Slot's private gitdir and `git config` in the
        // Slot never mutates the host repository's `.git/config`.
        for entry in walkdir::WalkDir::new(&slot_git).into_iter().flatten() {
            assert!(
                !entry.file_type().is_symlink(),
                "slot gitdir must not contain symlinks into host repo: {}",
                entry.path().display()
            );
        }
        let host_cfg_before = fs::read_to_string(repo.join(".git/config")).unwrap();
        let cfg_st = Command::new("git")
            .args(["config", "user.name", "Slot Isolated User"])
            .current_dir(&checkout.mount_path)
            .status()
            .unwrap();
        assert!(cfg_st.success());
        assert_eq!(
            fs::read_to_string(repo.join(".git/config")).unwrap(),
            host_cfg_before,
            "git config inside a Slot must not modify host .git/config"
        );
        let slot_exclude = fs::read_to_string(slot_info.join("exclude")).unwrap();
        assert!(slot_exclude.contains(".worktrees/"));
        assert!(slot_exclude.contains("/.vepo-slot-dirty"));
        assert!(
            !slot_exclude.contains(".vepo-slot-*"),
            "slot exclude must use exact marker names, not wildcard"
        );
        assert!(slot_exclude.contains("/.vepo-repo-root"));

        // 2. `git status --short --branch` shows real symbolic branch and ZERO ghost entries!
        let st = Command::new("git")
            .args(["status", "--short", "--branch"])
            .current_dir(&checkout.mount_path)
            .output()
            .unwrap();
        assert!(st.status.success());
        let st_out = String::from_utf8_lossy(&st.stdout);
        let lines: Vec<&str> = st_out.lines().collect();
        assert_eq!(
            lines,
            vec!["## feature/tokenomics"],
            "slot git status must be 100% clean with symbolic branch, got:\n{st_out}"
        );

        // 3. Generated Rails JS routes helper was cloned into the slot
        assert!(
            checkout
                .mount_path
                .join("app/javascript/routes/index.js")
                .is_file(),
            "generated app/javascript/routes/index.js should be preserved in slot"
        );

        proj.unmount(checkout).unwrap();
    }

    #[test]
    fn pool_root_uses_clean_repo_name_and_falls_back_to_hash4_on_collision() {
        let tmp = tempfile::tempdir().unwrap();
        let cache_base = tmp.path().join("vepo-root");
        let repo_a = tmp.path().join("org-a/core");
        let repo_b = tmp.path().join("org-b/core");
        fs::create_dir_all(&repo_a).unwrap();
        fs::create_dir_all(&repo_b).unwrap();
        let canon_a = fs::canonicalize(&repo_a).unwrap();
        let canon_b = fs::canonicalize(&repo_b).unwrap();

        // 1. Fresh cache base -> clean `<cache_base>/core`
        let p_a = MacWarmSkeletonProjector::resolve_pool_root_in(
            &cache_base,
            &canon_a,
            "1111aaaa2222bbbb",
        );
        assert_eq!(p_a, cache_base.join("core"));

        // 2. Same repo already owns `<cache_base>/core` -> reuses `<cache_base>/core`
        fs::create_dir_all(&p_a).unwrap();
        fs::write(
            p_a.join(".vepo-repo-root"),
            canon_a.to_string_lossy().as_bytes(),
        )
        .unwrap();
        let p_a_again = MacWarmSkeletonProjector::resolve_pool_root_in(
            &cache_base,
            &canon_a,
            "1111aaaa2222bbbb",
        );
        assert_eq!(p_a_again, cache_base.join("core"));

        // 3. Different repo with the same basename -> falls back to `<cache_base>/core-<hash4>`
        let p_b = MacWarmSkeletonProjector::resolve_pool_root_in(
            &cache_base,
            &canon_b,
            "abcd9999efgh0000",
        );
        assert_eq!(p_b, cache_base.join("core-abcd"));
    }

    #[test]
    fn slot_git_info_exclude_copies_host_exclude_and_preserves_host() {
        let tmp = tempfile::tempdir().unwrap();
        let host_git = tmp.path().join("host.git");
        let slot_git = tmp.path().join("slot.git");
        fs::create_dir_all(host_git.join("info")).unwrap();
        fs::create_dir_all(&slot_git).unwrap();
        fs::write(host_git.join("info/exclude"), "*.host-custom\n").unwrap();
        fs::write(host_git.join("info/attributes"), "*.rs merge=vepo\n").unwrap();

        // Pre-populate a legacy wildcard exclude to verify migration strips `.vepo-slot-*`.
        fs::create_dir_all(slot_git.join("info")).unwrap();
        fs::write(
            slot_git.join("info/exclude"),
            "*.host-custom\n.vepo-slot-*\n",
        )
        .unwrap();

        ensure_slot_git_info_excludes(&slot_git, &host_git);

        let slot_exclude = fs::read_to_string(slot_git.join("info/exclude")).unwrap();
        assert!(slot_exclude.contains("*.host-custom"));
        assert!(slot_exclude.contains(".worktrees/"));
        assert!(
            !slot_exclude.contains(".vepo-slot-*"),
            "legacy wildcard must be stripped from slot exclude"
        );
        for m in vepo_core::SLOT_MARKER_FILES {
            assert!(
                slot_exclude.lines().any(|l| l.trim() == format!("/{m}")),
                "slot exclude missing /{m}"
            );
        }
        assert!(slot_exclude.contains("/.vepo-repo-root"));
        assert!(slot_git.join("info/attributes").exists());

        // Host exclude must NOT be modified
        let host_exclude = fs::read_to_string(host_git.join("info/exclude")).unwrap();
        assert_eq!(host_exclude, "*.host-custom\n");
    }

    #[test]
    fn warm_deps_staleness_check_warns_on_mismatched_pnpm_lock_and_is_silent_when_matching() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot-0");
        fs::create_dir_all(&repo).unwrap();
        fs::create_dir_all(slot.join("node_modules/.pnpm")).unwrap();

        // No lockfiles -> silent
        assert_eq!(warn_if_warm_deps_stale(&repo, &slot), None);

        // Matching pnpm-lock.yaml and node_modules/.pnpm/lock.yaml -> silent
        let lock_v1 =
            "lockfileVersion: '9.0'\nimporters:\n  .:\n    dependencies:\n      foo: 1.0.0\n";
        fs::write(slot.join("pnpm-lock.yaml"), lock_v1).unwrap();
        fs::write(slot.join("node_modules/.pnpm/lock.yaml"), lock_v1).unwrap();
        assert_eq!(warn_if_warm_deps_stale(&repo, &slot), None);

        // Mismatched (same length, different version) -> warns
        let lock_v2 =
            "lockfileVersion: '9.0'\nimporters:\n  .:\n    dependencies:\n      foo: 2.0.0\n";
        fs::write(slot.join("pnpm-lock.yaml"), lock_v2).unwrap();
        let warn = warn_if_warm_deps_stale(&repo, &slot);
        assert_eq!(
            warn.as_deref(),
            Some("[vepo] WARNING: warm node_modules/.pnpm/lock.yaml does not match pnpm-lock.yaml; test results may use stale packages (run install or use --writable-deps)")
        );

        // Mismatched (different length) -> warns
        fs::write(slot.join("pnpm-lock.yaml"), "lockfileVersion: '9.0'\n").unwrap();
        assert!(warn_if_warm_deps_stale(&repo, &slot).is_some());

        // Synced again -> silent
        fs::write(
            slot.join("node_modules/.pnpm/lock.yaml"),
            "lockfileVersion: '9.0'\n",
        )
        .unwrap();
        assert_eq!(warn_if_warm_deps_stale(&repo, &slot), None);
    }

    #[test]
    fn remove_dir_all_one_fs_and_par_delete_nested_trees() {
        let tmp = tempfile::tempdir().unwrap();

        let tree1 = tmp.path().join("tree1");
        fs::create_dir_all(tree1.join("a/b/c")).unwrap();
        fs::create_dir_all(tree1.join("d/e")).unwrap();
        fs::write(tree1.join("root.txt"), "root").unwrap();
        fs::write(tree1.join("a/b/c/deep.txt"), "deep").unwrap();
        fs::write(tree1.join("d/e/other.txt"), "other").unwrap();

        remove_dir_all_one_fs(&tree1).unwrap();
        assert!(!tree1.exists());
        // Removing a non-existent path is a no-op.
        remove_dir_all_one_fs(&tree1).unwrap();

        let tree2 = tmp.path().join("tree2");
        fs::create_dir_all(tree2.join("s1/x")).unwrap();
        fs::create_dir_all(tree2.join("s2/y")).unwrap();
        fs::create_dir_all(tree2.join("s3/z")).unwrap();
        fs::write(tree2.join("s1/x/1.txt"), "1").unwrap();
        fs::write(tree2.join("s2/y/2.txt"), "2").unwrap();
        fs::write(tree2.join("s3/z/3.txt"), "3").unwrap();

        remove_dir_all_par(&tree2).unwrap();
        assert!(!tree2.exists());
    }

    #[cfg(unix)]
    #[test]
    fn remove_dir_all_one_fs_does_not_follow_symlinks_to_external_dirs() {
        let tmp = tempfile::tempdir().unwrap();
        let external = tmp.path().join("external");
        fs::create_dir_all(external.join("nested")).unwrap();
        fs::write(external.join("nested/keep.txt"), "keep").unwrap();

        // 1. Nested symlink inside tree pointing to external directory.
        let tree = tmp.path().join("tree");
        fs::create_dir_all(tree.join("sub")).unwrap();
        fs::write(tree.join("sub/delete_me.txt"), "bye").unwrap();
        let nested_link = tree.join("sub/ext_link");
        std::os::unix::fs::symlink(&external, &nested_link).unwrap();

        remove_dir_all_one_fs(&tree).unwrap();
        assert!(!tree.exists());
        assert!(external.join("nested/keep.txt").is_file());
        assert_eq!(
            fs::read_to_string(external.join("nested/keep.txt")).unwrap(),
            "keep"
        );

        // 2. Top-level symlink passed directly.
        let top_link = tmp.path().join("top_link");
        std::os::unix::fs::symlink(&external, &top_link).unwrap();
        remove_dir_all_one_fs(&top_link).unwrap();
        assert!(top_link.symlink_metadata().is_err());
        assert!(external.join("nested/keep.txt").is_file());
    }

    #[test]
    fn remove_dir_all_with_dev_check_refuses_to_cross_mount_boundary() {
        for parallel in [false, true] {
            let tmp = tempfile::tempdir().unwrap();
            let root = tmp.path().join("trash");
            let mnt = root.join("sub/mnt");
            fs::create_dir_all(mnt.join("nested")).unwrap();
            fs::write(mnt.join("inside.txt"), "mounted-data").unwrap();
            fs::write(mnt.join("nested/deep.txt"), "deep-mounted-data").unwrap();

            // Sibling files and directories on the same device as `root`.
            fs::create_dir_all(root.join("same_dev_dir/a")).unwrap();
            fs::write(root.join("same_dev_dir/a/file.txt"), "gone").unwrap();
            fs::write(root.join("sub/sibling.txt"), "gone").unwrap();
            fs::write(root.join("top.txt"), "gone").unwrap();

            let mnt_for_check = mnt.clone();
            let dev_of = |p: &Path| -> Option<u64> {
                if p.starts_with(&mnt_for_check) {
                    Some(2)
                } else {
                    Some(1)
                }
            };

            let res = if parallel {
                remove_dir_all_with_dev_check_impl(&root, &|p, _| dev_of(p), true)
            } else {
                remove_dir_all_with_dev_check(&root, &dev_of)
            };

            // Root cannot be rmdir'd because the mount point was preserved inside it.
            assert!(
                res.is_err(),
                "expected Err when mount point remains (parallel={parallel})"
            );
            // Everything on `root_dev` (1) was deleted.
            assert!(!root.join("top.txt").exists());
            assert!(!root.join("same_dev_dir").exists());
            assert!(!root.join("sub/sibling.txt").exists());
            // Everything on the mounted device (2) was preserved untouched.
            assert!(mnt.is_dir());
            assert_eq!(
                fs::read_to_string(mnt.join("inside.txt")).unwrap(),
                "mounted-data"
            );
            assert_eq!(
                fs::read_to_string(mnt.join("nested/deep.txt")).unwrap(),
                "deep-mounted-data"
            );
        }
    }

    #[test]
    fn remove_dir_all_with_dev_check_preserves_entry_when_dev_unknown() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path().join("trash");
        let unknown = root.join("unknown_dev");
        fs::create_dir_all(&unknown).unwrap();
        fs::write(unknown.join("keep.txt"), "safe").unwrap();
        fs::write(root.join("delete.txt"), "gone").unwrap();

        let unknown_for_check = unknown.clone();
        let res = remove_dir_all_with_dev_check(&root, &|p: &Path| {
            if p.starts_with(&unknown_for_check) {
                None
            } else {
                Some(1)
            }
        });

        assert!(res.is_err());
        assert!(!root.join("delete.txt").exists());
        assert_eq!(
            fs::read_to_string(unknown.join("keep.txt")).unwrap(),
            "safe"
        );
    }

    #[test]
    fn mount_does_not_force_remove_base_tracked_intent_entry() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool = tmp.path().join("pool");
        fs::create_dir_all(&repo).unwrap();
        fs::write(repo.join("README.md"), "base\n").unwrap();

        let run_git = |dir: &Path, args: &[&str]| {
            let out = Command::new("git")
                .args(args)
                .current_dir(dir)
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "git {:?} failed in {}: {}",
                args,
                dir.display(),
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).trim().to_string()
        };

        run_git(&repo, &["init", "-q", "-b", "main"]);
        run_git(&repo, &["config", "user.email", "test@vepo.dev"]);
        run_git(&repo, &["config", "user.name", "Test"]);
        run_git(&repo, &["add", "."]);
        run_git(&repo, &["commit", "-q", "-m", "base A"]);
        let base_a = run_git(&repo, &["rev-parse", "HEAD"]);

        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let make_proj = |base_oid: &str| MacWarmSkeletonProjector {
            repo_root: fs::canonicalize(&repo).unwrap(),
            base_oid: base_oid.to_string(),
            repo_hash: "0000000000000001".to_string(),
            pool_root: pool.clone(),
        };

        // 1. Mount & unmount on base A so slot-0 is warm at base A.
        let proj_a = make_proj(&base_a);
        let view_a = VirtualView::new(&repo, &[], &cas);
        let checkout_a = proj_a.mount(&view_a, &MountOpts::default()).unwrap();
        let slot_dir = checkout_a.mount_path.clone();
        proj_a.unmount(checkout_a).unwrap();

        // 2. Advance base to commit B which now tracks `src/promoted.txt`.
        fs::create_dir_all(repo.join("src")).unwrap();
        fs::write(repo.join("src/promoted.txt"), "now tracked in base\n").unwrap();
        run_git(&repo, &["add", "src/promoted.txt"]);
        run_git(&repo, &["commit", "-q", "-m", "base B tracks promoted.txt"]);
        let base_b = run_git(&repo, &["rev-parse", "HEAD"]);

        // Simulate a leftover `.vepo-slot-intent-added` entry from before the base change
        // (e.g. a failed index removal that outlived commit A -> commit B).
        let intent_marker = slot_dir.join(".vepo-slot-intent-added");
        fs::write(&intent_marker, "src/promoted.txt\n").unwrap();

        // 3. Mount on base B: slot rolls forward to base B and must NOT force-remove
        // `src/promoted.txt` from `.git/index`.
        let proj_b = make_proj(&base_b);
        let view_b = VirtualView::new(&repo, &[], &cas);
        let checkout_b = proj_b.mount(&view_b, &MountOpts::default()).unwrap();
        assert_eq!(checkout_b.mount_path, slot_dir);

        let ls = Command::new("git")
            .args(["ls-files", "--error-unmatch", "src/promoted.txt"])
            .current_dir(&checkout_b.mount_path)
            .output()
            .unwrap();
        assert!(
            ls.status.success(),
            "src/promoted.txt must remain tracked in slot .git/index; stderr: {}",
            String::from_utf8_lossy(&ls.stderr)
        );

        let st = run_git(&checkout_b.mount_path, &["status", "--porcelain"]);
        assert!(
            st.is_empty(),
            "slot git status must be clean after mount, got:\n{st}"
        );

        let remaining_intent = fs::read_to_string(&intent_marker).unwrap_or_default();
        assert!(
            !remaining_intent
                .lines()
                .any(|l| l.trim() == "src/promoted.txt"),
            "base-tracked path must be dropped from .vepo-slot-intent-added, got:\n{remaining_intent}"
        );

        proj_b.unmount(checkout_b).unwrap();
    }

    #[test]
    fn unmount_does_not_force_remove_base_tracked_intent_entry() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool = tmp.path().join("pool");
        fs::create_dir_all(repo.join("src")).unwrap();
        fs::write(repo.join("src/promoted.txt"), "tracked in base\n").unwrap();

        let run_git = |dir: &Path, args: &[&str]| {
            let out = Command::new("git")
                .args(args)
                .current_dir(dir)
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "git {:?} failed in {}: {}",
                args,
                dir.display(),
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).trim().to_string()
        };

        run_git(&repo, &["init", "-q", "-b", "main"]);
        run_git(&repo, &["config", "user.email", "test@vepo.dev"]);
        run_git(&repo, &["config", "user.name", "Test"]);
        run_git(&repo, &["add", "."]);
        run_git(&repo, &["commit", "-q", "-m", "base"]);
        let base_oid = run_git(&repo, &["rev-parse", "HEAD"]);

        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let proj = MacWarmSkeletonProjector {
            repo_root: fs::canonicalize(&repo).unwrap(),
            base_oid: base_oid.clone(),
            repo_hash: "0000000000000002".to_string(),
            pool_root: pool,
        };
        let view = VirtualView::new(&repo, &[], &cas);
        let checkout = proj.mount(&view, &MountOpts::default()).unwrap();
        let slot_dir = checkout.mount_path.clone();

        // Simulate a base-tracked path present in `.vepo-slot-intent-added` AND modified
        // in the slot so `unmount()` puts it in `to_restore`.
        fs::write(slot_dir.join("src/promoted.txt"), "ephemeral edit\n").unwrap();
        let intent_marker = slot_dir.join(".vepo-slot-intent-added");
        fs::write(&intent_marker, "src/promoted.txt\nkeep_untracked.txt\n").unwrap();

        proj.unmount(checkout).unwrap();

        let ls = Command::new("git")
            .args(["ls-files", "--error-unmatch", "src/promoted.txt"])
            .current_dir(&slot_dir)
            .output()
            .unwrap();
        assert!(
            ls.status.success(),
            "src/promoted.txt must remain tracked in slot .git/index after unmount; stderr: {}",
            String::from_utf8_lossy(&ls.stderr)
        );

        let st = run_git(&slot_dir, &["status", "--porcelain"]);
        assert!(
            st.is_empty(),
            "slot git status must be clean after unmount, got:\n{st}"
        );

        let remaining_intent = fs::read_to_string(&intent_marker).unwrap_or_default();
        assert_eq!(
            remaining_intent.trim(),
            "keep_untracked.txt",
            "base-tracked path must be dropped from .vepo-slot-intent-added while non-base entries remain"
        );
    }

    #[test]
    fn cold_slot_first_git_status_does_not_rehash_tracked_files() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool_base = tmp.path().join("pool");
        fs::create_dir_all(&repo).unwrap();
        fs::create_dir_all(&pool_base).unwrap();

        let git = |dir: &Path, args: &[&str]| {
            let out = Command::new("git")
                .arg("-C")
                .arg(dir)
                .args(args)
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "git {args:?} failed: {}",
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).to_string()
        };

        git(&repo, &["init", "-q"]);
        git(&repo, &["config", "user.email", "test@example.com"]);
        git(&repo, &["config", "user.name", "Test"]);
        for d in 0..20 {
            let sub = repo.join(format!("d{d:02}"));
            fs::create_dir_all(&sub).unwrap();
            for f in 0..100 {
                fs::write(
                    sub.join(format!("f{f:03}.txt")),
                    format!("content-{d}-{f}\n"),
                )
                .unwrap();
            }
        }
        git(&repo, &["add", "."]);
        git(&repo, &["commit", "-q", "-m", "init 2000 files"]);
        // Cross a 1-second boundary so file mtimes are strictly older than the index mtime
        // (matching real repositories and avoiding Git's racy-git rehash of same-second files).
        std::thread::sleep(std::time::Duration::from_millis(1100));
        git(&repo, &["status", "--porcelain"]);

        let base_oid = git(&repo, &["rev-parse", "HEAD"]).trim().to_string();
        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view = VirtualView::new(&repo, &[], store.cas());
        let proj = MacWarmSkeletonProjector {
            repo_root: fs::canonicalize(&repo).unwrap(),
            base_oid: base_oid.clone(),
            repo_hash: "0123456789abcdef".into(),
            pool_root: pool_base.join("repo"),
        };

        let check_no_rehash = |slot_path: &Path, label: &str| {
            let trace_file = tmp.path().join(format!("trace-{label}.log"));
            let out = Command::new("git")
                .arg("-C")
                .arg(slot_path)
                .env("GIT_TRACE2_PERF", &trace_file)
                .args(["status", "--porcelain"])
                .output()
                .unwrap();
            assert!(out.status.success());
            assert!(
                out.stdout.is_empty(),
                "{label}: expected clean git status, got:\n{}",
                String::from_utf8_lossy(&out.stdout)
            );
            let trace = fs::read_to_string(&trace_file).unwrap();
            assert!(
                trace.contains("refresh/sum_scan:0"),
                "{label}: first git status rehashed files instead of sum_scan:0; trace:\n{trace}"
            );
            assert!(
                !trace.contains("label:do_write_index"),
                "{label}: first git status rewrote .git/index; trace:\n{trace}"
            );
        };

        // 1. Cold Slot (slot-0)
        let checkout0 = proj.mount(&view, &MountOpts::default()).unwrap();
        check_no_rehash(&checkout0.mount_path, "cold-slot-0");

        // 2. Sibling-cloned Slot (slot-1) while slot-0 is held
        let checkout1 = proj.mount(&view, &MountOpts::default()).unwrap();
        check_no_rehash(&checkout1.mount_path, "sibling-slot-1");

        // 3. Verify Git's default stat checking is intact (not weakened by checkStat=minimal):
        // a same-size edit in slot-0 is detected immediately.
        let edited = checkout0.mount_path.join("d00/f000.txt");
        fs::write(&edited, "CONTENT-0-0\n").unwrap();
        let st = git(&checkout0.mount_path, &["status", "--porcelain"]);
        assert!(
            st.contains("d00/f000.txt"),
            "expected same-size edit to be detected by git status, got: {st}"
        );

        proj.unmount(checkout1).unwrap();
        proj.unmount(checkout0).unwrap();
    }

    #[test]
    fn dirty_host_cold_slot_and_large_roll_forward_do_not_rehash_unchanged_files() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool_base = tmp.path().join("pool");
        fs::create_dir_all(&repo).unwrap();
        fs::create_dir_all(&pool_base).unwrap();

        let git = |dir: &Path, args: &[&str]| {
            let out = Command::new("git")
                .arg("-C")
                .arg(dir)
                .args(args)
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "git {args:?} failed: {}",
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).to_string()
        };

        git(&repo, &["init", "-q"]);
        git(&repo, &["config", "user.email", "test@example.com"]);
        git(&repo, &["config", "user.name", "Test"]);
        for d in 0..10 {
            let sub = repo.join(format!("d{d:02}"));
            fs::create_dir_all(&sub).unwrap();
            for f in 0..50 {
                fs::write(sub.join(format!("f{f:03}.txt")), format!("v1-{d}-{f}\n")).unwrap();
            }
        }
        git(&repo, &["add", "."]);
        git(&repo, &["commit", "-q", "-m", "v1"]);
        let base_v1 = git(&repo, &["rev-parse", "HEAD"]).trim().to_string();

        // Force hydration of a dirty host path alongside the cold index build.
        fs::write(repo.join("d00/f000.txt"), "uncommitted-host-edit\n").unwrap();
        std::thread::sleep(std::time::Duration::from_millis(1100));

        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view_v1 = VirtualView::new(&repo, &[], store.cas());
        let proj_v1 = MacWarmSkeletonProjector {
            repo_root: fs::canonicalize(&repo).unwrap(),
            base_oid: base_v1.clone(),
            repo_hash: "fedcba9876543210".into(),
            pool_root: pool_base.join("repo"),
        };

        let checkout_dirty = proj_v1.mount(&view_v1, &MountOpts::default()).unwrap();
        let trace_dirty = tmp.path().join("trace-dirty.log");
        let out = Command::new("git")
            .arg("-C")
            .arg(&checkout_dirty.mount_path)
            .env("GIT_TRACE2_PERF", &trace_dirty)
            .args(["status", "--porcelain"])
            .output()
            .unwrap();
        assert!(out.status.success());
        assert!(out.stdout.is_empty());
        let trace = fs::read_to_string(&trace_dirty).unwrap();
        // Only the 1 hydrated file written in the current second may be racy; the other 499 must not rehash.
        let scanned: usize = trace
            .lines()
            .find_map(|l| l.split("refresh/sum_scan:").nth(1))
            .and_then(|s| s.trim().parse().ok())
            .expect("missing refresh/sum_scan in GIT_TRACE2_PERF");
        assert!(
            scanned <= 2,
            "dirty-host cold slot rehashed {scanned}/500 files (expected <=2); trace:\n{trace}"
        );
        proj_v1.unmount(checkout_dirty).unwrap();

        // Now advance HEAD by 40 files (>32 threshold) to force `roll_forward_slot` to run
        // `git read-tree <base_v2>`, while overlaying a Delta write on `d09/f049.txt`.
        fs::write(repo.join("d00/f000.txt"), "v1-0-0\n").unwrap();
        for f in 0..40 {
            fs::write(repo.join(format!("d01/f{f:03}.txt")), format!("v2-1-{f}\n")).unwrap();
        }
        git(&repo, &["add", "."]);
        git(&repo, &["commit", "-q", "-m", "v2 (40 files)"]);
        let base_v2 = git(&repo, &["rev-parse", "HEAD"]).trim().to_string();
        std::thread::sleep(std::time::Duration::from_millis(1100));

        let blob = store.cas().put(b"delta-edit\n").unwrap();
        let ops = vec![vepo_core::DeltaOp {
            path: "d09/f049.txt".into(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".into(),
            op: vepo_core::OpKind::PutBlob {
                blob,
                executable: false,
                base_hash: None,
            },
        }];
        let view_v2 = VirtualView::new(&repo, &ops, store.cas());
        let proj_v2 = MacWarmSkeletonProjector {
            repo_root: fs::canonicalize(&repo).unwrap(),
            base_oid: base_v2,
            repo_hash: "fedcba9876543210".into(),
            pool_root: pool_base.join("repo"),
        };

        let checkout_rf = proj_v2.mount(&view_v2, &MountOpts::default()).unwrap();
        let trace_rf = tmp.path().join("trace-rf.log");
        let out = Command::new("git")
            .arg("-C")
            .arg(&checkout_rf.mount_path)
            .env("GIT_TRACE2_PERF", &trace_rf)
            .args(["status", "--porcelain"])
            .output()
            .unwrap();
        assert!(out.status.success());
        let st_out = String::from_utf8_lossy(&out.stdout);
        assert!(
            st_out.contains("M d09/f049.txt") || st_out.contains(" M d09/f049.txt"),
            "Delta-edited file must still be detected as modified after roll-forward, got:\n{st_out}"
        );
        let trace = fs::read_to_string(&trace_rf).unwrap();
        let scanned: usize = trace
            .lines()
            .find_map(|l| l.split("refresh/sum_scan:").nth(1))
            .and_then(|s| s.trim().parse().ok())
            .expect("missing refresh/sum_scan in GIT_TRACE2_PERF");
        // At most the 40 newly-written roll-forward files (same-second racy) + 1 Delta file,
        // NEVER all 500 tracked files.
        assert!(
            scanned <= 45,
            "large roll-forward rehashed {scanned}/500 files (expected <=45); trace:\n{trace}"
        );
        proj_v2.unmount(checkout_rf).unwrap();
    }

    // ---- Slot index stat sync must never report a differing file as clean ----

    fn git_ok(dir: &Path, args: &[&str]) -> String {
        let out = Command::new("git")
            .arg("-C")
            .arg(dir)
            .args(args)
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "git {args:?} failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).to_string()
    }

    fn porcelain(dir: &Path) -> String {
        git_ok(dir, &["status", "--porcelain"])
    }

    #[cfg(unix)]
    #[test]
    fn writable_modules_keep_package_edits_out_of_host_and_next_slot() {
        use std::os::unix::fs::symlink;
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        init_stat_repo(&repo);
        fs::write(repo.join(".gitignore"), "node_modules/\n").unwrap();
        fs::write(repo.join("package.json"), "{}\n").unwrap();
        fs::create_dir_all(repo.join("packages/app/node_modules")).unwrap();
        fs::write(repo.join("packages/app/package.json"), "{}\n").unwrap();
        let store_path = ".pnpm/widget@1/node_modules/widget";
        let modules = repo.join("node_modules");
        fs::create_dir_all(modules.join(store_path)).unwrap();
        fs::create_dir_all(modules.join("plain")).unwrap();
        fs::write(modules.join("plain/index.js"), "plain").unwrap();
        fs::write(modules.join(store_path).join("index.js"), "original").unwrap();
        symlink(store_path, modules.join("widget")).unwrap();
        symlink(
            "../../../node_modules/widget",
            repo.join("packages/app/node_modules/widget"),
        )
        .unwrap();
        let base = commit_all(&repo, "base");
        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view = VirtualView::new(&repo, &[], store.cas());
        let proj = stat_projector(&repo, &base, &tmp.path().join("pool"));
        let opts = MountOpts {
            writable_deps: true,
            install_diverged_deps: true,
            ..Default::default()
        };
        let a = proj.mount(&view, &opts).unwrap();
        let dir = a.mount_path.clone();
        let plain = "node_modules/plain/index.js";
        let link = "node_modules/widget/index.js";
        let nested = "packages/app/node_modules/widget/index.js";
        fs::write(dir.join(plain), "private").unwrap();
        fs::write(dir.join(nested), "private").unwrap();
        assert_eq!(fs::read_to_string(dir.join(link)).unwrap(), "private");
        assert_eq!(fs::read_to_string(repo.join(plain)).unwrap(), "plain");
        assert_eq!(fs::read_to_string(repo.join(link)).unwrap(), "original");

        // Exercise refresh in this exact directory while we still own it.
        // The allocator is free to pick a different directory for the next lease.
        proj.sync_slot_deps(&dir, &view, &opts).unwrap();
        assert_eq!(fs::read_to_string(dir.join(plain)).unwrap(), "plain");
        assert_eq!(fs::read_to_string(dir.join(nested)).unwrap(), "original");
        fs::write(dir.join(plain), "private again").unwrap();
        fs::write(dir.join(nested), "private again").unwrap();
        proj.unmount(a).unwrap();

        let b = proj.mount(&view, &opts).unwrap();
        assert_eq!(
            fs::read_to_string(b.mount_path.join(plain)).unwrap(),
            "plain"
        );
        assert_eq!(
            fs::read_to_string(b.mount_path.join(nested)).unwrap(),
            "original"
        );
        proj.unmount(b).unwrap();
    }

    #[test]
    fn warm_readonly_finds_new_host_installations_without_key_changes() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        for root in [&repo, &slot] {
            fs::create_dir_all(root.join("packages/ui")).unwrap();
            fs::write(root.join("package.json"), "{}").unwrap();
        }
        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let view = VirtualView::new(&repo, &[], &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");
        let opts = MountOpts::default();
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        let packages = ["node_modules/plain", "packages/ui/node_modules/plain"];
        for pkg in packages {
            fs::create_dir_all(repo.join(pkg)).unwrap();
            fs::write(repo.join(pkg).join("index.js"), "installed").unwrap();
        }
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        for pkg in packages {
            assert_eq!(
                fs::read_to_string(slot.join(pkg).join("index.js")).unwrap(),
                "installed"
            );
        }
    }

    #[cfg(unix)]
    #[test]
    fn writable_delta_detaches_virtual_store_before_overlay() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        init_stat_repo(&repo);
        fs::write(repo.join(".gitignore"), "node_modules/\n").unwrap();
        fs::write(repo.join("package.json"), "{}").unwrap();
        let rel = "node_modules/.pnpm/lock.yaml";
        fs::create_dir_all(repo.join("node_modules/.pnpm")).unwrap();
        fs::write(repo.join(rel), "host").unwrap();
        let base = commit_all(&repo, "base");
        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let ops = [vepo_core::DeltaOp {
            path: rel.into(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".into(),
            op: vepo_core::OpKind::PutBlob {
                blob: store.cas().put(b"slot").unwrap(),
                executable: false,
                base_hash: None,
            },
        }];
        let view = VirtualView::new(&repo, &ops, store.cas());
        let proj = stat_projector(&repo, &base, &tmp.path().join("pool"));
        let checkout = proj
            .mount(
                &view,
                &MountOpts {
                    writable_deps: true,
                    ..Default::default()
                },
            )
            .unwrap();
        assert_eq!(fs::read_to_string(repo.join(rel)).unwrap(), "host");
        assert_eq!(
            fs::read_to_string(checkout.mount_path.join(rel)).unwrap(),
            "slot"
        );
        proj.unmount(checkout).unwrap();
        assert_eq!(fs::read_to_string(repo.join(rel)).unwrap(), "host");
    }

    #[cfg(unix)]
    #[test]
    fn writable_absolute_package_links_stay_in_slot() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        let src = repo.join("node_modules");
        let dst = slot.join("node_modules");
        fs::create_dir_all(&src).unwrap();
        fs::create_dir_all(&slot).unwrap();
        for (name, path) in [
            ("widget", "node_modules/.pnpm/widget/node_modules/widget"),
            ("ui", "packages/ui"),
        ] {
            fs::create_dir_all(repo.join(path)).unwrap();
            fs::write(repo.join(path).join("index.js"), "host").unwrap();
            std::os::unix::fs::symlink(repo.join(path), src.join(name)).unwrap();
        }
        fs::create_dir_all(slot.join("packages/ui")).unwrap();
        replace_writable_modules(&repo, &slot, &src, &dst).unwrap();
        for name in ["widget", "ui"] {
            fs::write(dst.join(name).join("index.js"), "changed").unwrap();
            assert_eq!(
                fs::read_to_string(src.join(name).join("index.js")).unwrap(),
                "host"
            );
        }
    }

    #[test]
    fn writable_fixture_manifest_does_not_require_workspace_install() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        for root in [&repo, &slot] {
            fs::create_dir_all(root.join("test/fixtures")).unwrap();
            fs::write(root.join("test/fixtures/package.json"), "{}").unwrap();
        }
        fs::write(repo.join("package.json"), "{}").unwrap();
        let new = br#"{"version":"1.0.1"}"#;
        fs::write(slot.join("package.json"), new).unwrap();
        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let ops = [vepo_core::DeltaOp {
            path: "package.json".into(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".into(),
            op: vepo_core::OpKind::PutBlob {
                blob: cas.put(new).unwrap(),
                executable: false,
                base_hash: None,
            },
        }];
        let view = VirtualView::new(&repo, &ops, &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");
        proj.sync_slot_deps(
            &slot,
            &view,
            &MountOpts {
                writable_deps: true,
                install_diverged_deps: true,
                ..Default::default()
            },
        )
        .unwrap();
    }

    #[test]
    fn writable_deep_install_does_not_survive_readonly_assignment() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        fs::create_dir_all(&slot).unwrap();
        for dir in ["apps/team/ui/node_modules/plain", "node_modules/plain"] {
            fs::create_dir_all(repo.join(dir)).unwrap();
            fs::write(repo.join(dir).join("index.js"), "host").unwrap();
        }
        fs::write(repo.join("apps/team/ui/package.json"), "{}").unwrap();
        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let view = VirtualView::new(&repo, &[], &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");
        let paths = [
            "apps/team/ui/node_modules/plain/index.js",
            "node_modules/plain/index.js",
        ];
        let writable = MountOpts {
            writable_deps: true,
            ..Default::default()
        };
        proj.sync_slot_deps(&slot, &view, &writable).unwrap();
        for path in paths {
            fs::write(slot.join(path), "slot edit").unwrap();
            assert_eq!(fs::read_to_string(repo.join(path)).unwrap(), "host");
        }
        proj.sync_slot_deps(&slot, &view, &MountOpts::default())
            .unwrap();
        for path in paths {
            assert_eq!(fs::read_to_string(slot.join(path)).unwrap(), "host");
        }
    }

    #[test]
    fn diverged_workspace_reinstalls_instead_of_mixing_host_and_cached_versions() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        let nested = "packages/app/node_modules/widget";
        fs::create_dir_all(repo.join(nested)).unwrap();
        fs::create_dir_all(slot.join("packages/app")).unwrap();
        fs::write(repo.join(nested).join("version"), "host").unwrap();
        fs::write(
            repo.join("package.json"),
            r#"{"workspaces":["packages/*"]}"#,
        )
        .unwrap();
        fs::write(repo.join("package-lock.json"), "v1").unwrap();
        fs::write(
            slot.join("package.json"),
            r#"{"workspaces":["packages/*"]}"#,
        )
        .unwrap();
        fs::write(slot.join("package-lock.json"), "v2").unwrap();
        let other = "tools/independent/node_modules/tool";
        fs::create_dir_all(repo.join(other)).unwrap();
        fs::write(repo.join(other).join("version"), "independent").unwrap();
        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let ops = [vepo_core::DeltaOp {
            path: "package-lock.json".into(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".into(),
            op: vepo_core::OpKind::PutBlob {
                blob: cas.put(b"v2").unwrap(),
                executable: false,
                base_hash: None,
            },
        }];
        let view = VirtualView::new(&repo, &ops, &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");
        let opts = MountOpts {
            writable_deps: true,
            install_diverged_deps: true,
            setup_cmd: Some(format!(
                "mkdir -p node_modules {nested} && cp package-lock.json {nested}/version"
            )),
            ..Default::default()
        };
        for _ in 0..2 {
            proj.sync_slot_deps(&slot, &view, &opts).unwrap();
            assert_eq!(
                fs::read_to_string(slot.join(other).join("version")).unwrap(),
                "independent"
            );
            assert_eq!(
                fs::read_to_string(slot.join(nested).join("version")).unwrap(),
                "v2"
            );
            fs::write(slot.join(nested).join("version"), "private").unwrap();
            assert_eq!(
                fs::read_to_string(repo.join(nested).join("version")).unwrap(),
                "host"
            );
        }
    }

    #[cfg(unix)]
    fn ino(path: &Path) -> u64 {
        use std::os::unix::fs::MetadataExt;
        fs::symlink_metadata(path).unwrap().ino()
    }

    /// Host `node_modules` laid out by pnpm: a virtual store, top-level links
    /// into it, a plain package directory and a scoped package.
    #[cfg(unix)]
    fn pnpm_like_host(repo: &Path) {
        let modules = repo.join("node_modules");
        for pkg in ["a", "b"] {
            let dir = modules.join(format!(".pnpm/{pkg}@1/node_modules/{pkg}"));
            fs::create_dir_all(&dir).unwrap();
            fs::write(dir.join("index.js"), format!("host {pkg}")).unwrap();
            std::os::unix::fs::symlink(
                format!(".pnpm/{pkg}@1/node_modules/{pkg}"),
                modules.join(pkg),
            )
            .unwrap();
        }
        fs::create_dir_all(modules.join("plain")).unwrap();
        fs::write(modules.join("plain/index.js"), "host plain").unwrap();
        fs::create_dir_all(modules.join("@scope/pkg")).unwrap();
        fs::write(modules.join("@scope/pkg/index.js"), "host scoped").unwrap();
        fs::write(modules.join(".modules.yaml"), "layout").unwrap();
        fs::create_dir_all(modules.join(".cache/tool")).unwrap();
        fs::write(modules.join(".cache/tool/big"), "host cache").unwrap();
    }

    #[cfg(unix)]
    #[test]
    fn writable_reuse_keeps_unmodified_packages_and_reseeds_changed_ones() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        fs::create_dir_all(&slot).unwrap();
        pnpm_like_host(&repo);
        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let view = VirtualView::new(&repo, &[], &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");
        let opts = MountOpts {
            writable_deps: true,
            install_diverged_deps: true,
            ..Default::default()
        };
        let nm = slot.join("node_modules");
        let a = nm.join(".pnpm/a@1/node_modules/a/index.js");
        let b = nm.join(".pnpm/b@1/node_modules/b/index.js");
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert!(nm.join(".pnpm").symlink_metadata().unwrap().is_dir());
        assert!(
            fs::read_dir(nm.join(".cache")).unwrap().next().is_none(),
            "package caches start empty, as in the read-only projection"
        );
        let first = [ino(&a), ino(&b), ino(&nm.join("plain/index.js"))];

        // Unmodified: nothing is copied again.
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert_eq!([ino(&a), ino(&b), ino(&nm.join("plain/index.js"))], first);

        // Edits, additions and removals are reset; untouched packages stay.
        same_size_same_mtime_edit(&a, "slot a");
        fs::write(nm.join("@scope/pkg/index.js"), "slot scoped").unwrap();
        fs::remove_dir_all(nm.join("plain")).unwrap();
        fs::create_dir_all(nm.join(".pnpm/c@1/node_modules/c")).unwrap();
        std::os::unix::fs::symlink(".pnpm/c@1/node_modules/c", nm.join("c")).unwrap();
        fs::write(nm.join(".cache/big"), "slot cache").unwrap();
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert_eq!(fs::read_to_string(&a).unwrap(), "host a");
        assert_eq!(fs::read_to_string(nm.join("a/index.js")).unwrap(), "host a");
        assert_eq!(
            fs::read_to_string(nm.join("@scope/pkg/index.js")).unwrap(),
            "host scoped"
        );
        assert_eq!(
            fs::read_to_string(nm.join("plain/index.js")).unwrap(),
            "host plain"
        );
        assert!(!nm.join("c").exists() && !nm.join(".pnpm/c@1").exists());
        assert_eq!(
            ino(&b),
            first[1],
            "an untouched package is not copied again"
        );
        assert_eq!(
            fs::read_to_string(repo.join("node_modules/.pnpm/a@1/node_modules/a/index.js"))
                .unwrap(),
            "host a"
        );

        // The refreshed record is trusted again.
        let refreshed = ino(&a);
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert_eq!(ino(&a), refreshed);

        // A new host installation means a full copy.
        fs::write(
            repo.join("node_modules/.pnpm/b@1/node_modules/b/index.js"),
            "reinstalled b",
        )
        .unwrap();
        fs::write(repo.join("node_modules/.modules.yaml"), "layout v2").unwrap();
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert_eq!(fs::read_to_string(&b).unwrap(), "reinstalled b");

        // A record that does not describe this copy is never trusted.
        fs::write(nm.join(WRITABLE_MANIFEST), "garbage").unwrap();
        fs::write(&b, "slot b").unwrap();
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert_eq!(fs::read_to_string(&b).unwrap(), "reinstalled b");
        let moved = tmp.path().join("moved");
        fs::rename(&slot, &moved).unwrap();
        fs::create_dir_all(&slot).unwrap();
        fs::rename(moved.join("node_modules"), &nm).unwrap();
        fs::write(&b, "slot b").unwrap();
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert_eq!(fs::read_to_string(&b).unwrap(), "reinstalled b");
    }

    /// A host install can re-point a scoped link in a nested installation
    /// without touching that directory or any install metadata.
    #[cfg(unix)]
    #[test]
    fn writable_reuse_follows_host_changes_in_nested_scoped_links() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        fs::create_dir_all(slot.join("packages/app")).unwrap();
        for version in ["1.0.0", "2.0.0"] {
            let dir = repo.join(format!("node_modules/.pnpm/y@{version}/node_modules/@x/y"));
            fs::create_dir_all(&dir).unwrap();
            fs::write(dir.join("index.js"), version).unwrap();
        }
        fs::create_dir_all(repo.join("packages/app/node_modules/@x")).unwrap();
        fs::write(repo.join("packages/app/package.json"), "{}").unwrap();
        let link = repo.join("packages/app/node_modules/@x/y");
        let point = |version: &str| {
            let _ = fs::remove_file(&link);
            std::os::unix::fs::symlink(
                format!("../../../../node_modules/.pnpm/y@{version}/node_modules/@x/y"),
                &link,
            )
            .unwrap();
        };
        point("1.0.0");
        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let view = VirtualView::new(&repo, &[], &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");
        let opts = MountOpts {
            writable_deps: true,
            ..Default::default()
        };
        let installed = slot.join("packages/app/node_modules/@x/y/index.js");
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert_eq!(fs::read_to_string(&installed).unwrap(), "1.0.0");
        let nested = repo.join("packages/app/node_modules");
        let before = fs::symlink_metadata(&nested).unwrap().modified().unwrap();
        point("2.0.0");
        assert_eq!(
            fs::symlink_metadata(&nested).unwrap().modified().unwrap(),
            before,
            "the fixture must leave the nested directory itself unchanged"
        );
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        assert_eq!(fs::read_to_string(&installed).unwrap(), "2.0.0");
    }

    #[test]
    fn slot_install_command_never_links_from_a_shared_store() {
        let tmp = tempfile::tempdir().unwrap();
        fs::write(tmp.path().join("package.json"), "{}").unwrap();
        fs::write(tmp.path().join("pnpm-lock.yaml"), "").unwrap();
        let cmd = auto_install_cmd(tmp.path()).unwrap();
        assert!(cmd.starts_with("pnpm install --frozen-lockfile"), "{cmd}");
        assert!(
            cmd.contains(" --config.package-import-method=clone-or-copy "),
            "{cmd}"
        );
        assert!(
            cmd.contains(" --config.enable-global-virtual-store=false"),
            "{cmd}"
        );
        fs::remove_file(tmp.path().join("pnpm-lock.yaml")).unwrap();
        fs::write(tmp.path().join("bun.lock"), "").unwrap();
        let bun = auto_install_cmd(tmp.path()).unwrap();
        #[cfg(not(target_os = "macos"))]
        assert!(bun.contains("--backend=copyfile"), "{bun}");
        #[cfg(target_os = "macos")]
        assert!(bun.starts_with("bun install"), "{bun}");
    }

    /// Fixture for a Slot whose lockfile differs from the host, so the Slot
    /// runs its own install.
    fn diverged_lockfile(
        tmp: &Path,
        lock_name: &str,
        host: &[u8],
        delta: &[u8],
    ) -> Vec<vepo_core::DeltaOp> {
        let repo = tmp.join("repo");
        let slot = tmp.join("slot");
        fs::create_dir_all(&repo).unwrap();
        fs::create_dir_all(&slot).unwrap();
        fs::write(repo.join(lock_name), host).unwrap();
        fs::write(slot.join(lock_name), delta).unwrap();
        let cas = vepo_core::CasStore::open(tmp.join("cas")).unwrap();
        vec![vepo_core::DeltaOp {
            path: lock_name.into(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".into(),
            op: vepo_core::OpKind::PutBlob {
                blob: cas.put(delta).unwrap(),
                executable: false,
                base_hash: None,
            },
        }]
    }

    #[cfg(unix)]
    #[test]
    fn slot_install_leaves_no_file_shared_with_a_store() {
        use std::os::unix::fs::MetadataExt;
        let tmp = tempfile::tempdir().unwrap();
        let ops = diverged_lockfile(tmp.path(), "package-lock.json", b"v1", b"v2");
        let (repo, slot) = (tmp.path().join("repo"), tmp.path().join("slot"));
        for root in [&repo, &slot] {
            fs::write(root.join("package.json"), "{}").unwrap();
        }
        // A package manager store outside the Slot that hard-links files.
        let store = tmp.path().join("store");
        fs::create_dir_all(&store).unwrap();
        fs::write(store.join("index.js"), "store").unwrap();
        let cas = vepo_core::CasStore::open(tmp.path().join("cas")).unwrap();
        let view = VirtualView::new(&repo, &ops, &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");
        let opts = MountOpts {
            writable_deps: true,
            install_diverged_deps: true,
            setup_cmd: Some(format!(
                "mkdir -p node_modules/x && ln '{}' node_modules/x/index.js && printf %s \"$pnpm_config_package_import_method\" > node_modules/x/method",
                store.join("index.js").display()
            )),
            ..Default::default()
        };
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        let installed = slot.join("node_modules/x/index.js");
        let meta = fs::metadata(&installed).unwrap();
        assert_eq!(meta.nlink(), 1);
        assert_ne!(meta.ino(), ino(&store.join("index.js")));
        assert_eq!(fs::read_to_string(&installed).unwrap(), "store");
        fs::write(&installed, "slot").unwrap();
        assert_eq!(fs::read_to_string(store.join("index.js")).unwrap(), "store");
        assert_eq!(
            fs::read_to_string(slot.join("node_modules/x/method")).unwrap(),
            "clone-or-copy"
        );
        let _ = fs::remove_dir_all(crate::cache_prune::dep_envs_base().join(&proj.repo_hash));
    }

    /// The same check with a real pnpm configured to hard-link from its
    /// store. Skipped where pnpm is not installed.
    #[cfg(unix)]
    #[test]
    fn real_pnpm_slot_install_does_not_share_files_with_its_store() {
        use std::os::unix::fs::MetadataExt;
        if Command::new("pnpm").arg("--version").output().is_err() {
            eprintln!("skipping: pnpm is not installed");
            return;
        }
        let tmp = tempfile::tempdir().unwrap();
        let root = fs::canonicalize(tmp.path()).unwrap();
        let pkg = root.join("pkg/package");
        fs::create_dir_all(&pkg).unwrap();
        fs::write(
            pkg.join("package.json"),
            r#"{"name":"xpkg","version":"1.0.0"}"#,
        )
        .unwrap();
        fs::write(pkg.join("index.js"), "module.exports = 1;\n").unwrap();
        assert!(Command::new("tar")
            .args(["-czf", "xpkg-1.0.0.tgz", "package"])
            .env("COPYFILE_DISABLE", "1")
            .current_dir(root.join("pkg"))
            .status()
            .unwrap()
            .success());
        let workspace = format!(
            "packageImportMethod: hardlink\nstoreDir: {}\n",
            root.join("store").display()
        );
        let manifest = r#"{"name":"p","version":"1.0.0","dependencies":{"xpkg":"file:../pkg/xpkg-1.0.0.tgz"}}"#;
        let gen = root.join("gen");
        fs::create_dir_all(&gen).unwrap();
        fs::write(gen.join("package.json"), manifest).unwrap();
        fs::write(gen.join("pnpm-workspace.yaml"), &workspace).unwrap();
        // Populate the store and the lockfile the Slot installs from.
        let out = Command::new("pnpm")
            .args(["install", "--silent"])
            .current_dir(&gen)
            .output()
            .unwrap();
        if !out.status.success() {
            eprintln!(
                "skipping: pnpm cannot install here: {}",
                String::from_utf8_lossy(&out.stderr)
            );
            return;
        }
        let lock = fs::read(gen.join("pnpm-lock.yaml")).unwrap();
        let ops = diverged_lockfile(&root, "pnpm-lock.yaml", b"lockfileVersion: '9.0'\n", &lock);
        let (repo, slot) = (root.join("repo"), root.join("slot"));
        for dir in [&repo, &slot] {
            fs::write(dir.join("package.json"), manifest).unwrap();
            fs::write(dir.join("pnpm-workspace.yaml"), &workspace).unwrap();
        }
        let cas = vepo_core::CasStore::open(root.join("cas")).unwrap();
        let view = VirtualView::new(&repo, &ops, &cas);
        let proj = MacWarmSkeletonProjector::new(&repo, "HEAD");
        let opts = MountOpts {
            writable_deps: true,
            install_diverged_deps: true,
            ..Default::default()
        };
        proj.sync_slot_deps(&slot, &view, &opts).unwrap();
        let mut files = 0;
        for entry in WalkDir::new(slot.join("node_modules")) {
            let entry = entry.unwrap();
            if entry.file_type().is_file() {
                files += 1;
                assert_eq!(
                    entry.metadata().unwrap().nlink(),
                    1,
                    "{} shares an inode with a file outside the Slot",
                    entry.path().display()
                );
            }
        }
        assert!(files > 0);
        let gen_file = WalkDir::new(gen.join("node_modules/.pnpm"))
            .into_iter()
            .flatten()
            .find(|e| e.file_name() == "index.js")
            .unwrap();
        assert!(
            gen_file.metadata().unwrap().nlink() > 1,
            "the fixture must hard-link from the store, or this test proves nothing"
        );
        let _ = fs::remove_dir_all(crate::cache_prune::dep_envs_base().join(&proj.repo_hash));
    }

    #[test]
    fn dependency_progress_updates_during_a_long_refresh() {
        let tmp = tempfile::tempdir().unwrap();
        let path = tmp.path().join("progress");
        with_dep_progress(Some(&path), || {
            let start = Instant::now();
            let mut first = None;
            while start.elapsed() < std::time::Duration::from_secs(5) {
                if let Ok(value) = fs::read_to_string(&path) {
                    if value.contains("deps-install")
                        && first.get_or_insert_with(|| value.clone()) != &value
                    {
                        return;
                    }
                }
                std::thread::sleep(std::time::Duration::from_millis(50));
            }
            panic!("dependency refresh did not report progress twice");
        });
    }

    fn init_stat_repo(repo: &Path) {
        fs::create_dir_all(repo).unwrap();
        git_ok(repo, &["init", "-q"]);
        git_ok(repo, &["config", "user.email", "test@example.com"]);
        git_ok(repo, &["config", "user.name", "Test"]);
    }

    /// Commit everything, wait past the second so file mtimes are strictly older than the index
    /// (non-racy, like a real repository), and refresh the host index.
    fn commit_all(repo: &Path, msg: &str) -> String {
        git_ok(repo, &["add", "-A"]);
        git_ok(repo, &["commit", "-q", "-m", msg]);
        std::thread::sleep(std::time::Duration::from_millis(1100));
        git_ok(repo, &["status", "--porcelain"]);
        git_ok(repo, &["rev-parse", "HEAD"]).trim().to_string()
    }

    fn stat_projector(repo: &Path, base: &str, pool: &Path) -> MacWarmSkeletonProjector {
        MacWarmSkeletonProjector {
            repo_root: fs::canonicalize(repo).unwrap(),
            base_oid: base.to_string(),
            repo_hash: "5a5a5a5a5a5a5a5a".into(),
            pool_root: pool.join("repo"),
        }
    }

    /// Rewrite `path` with same-size content and restore its mtime: only ctime/inode change.
    fn same_size_same_mtime_edit(path: &Path, content: &str) {
        let before = fs::metadata(path).unwrap();
        assert_eq!(before.len(), content.len() as u64);
        let mtime = before.modified().unwrap();
        fs::write(path, content).unwrap();
        OpenOptions::new()
            .write(true)
            .open(path)
            .unwrap()
            .set_modified(mtime)
            .unwrap();
        let after = fs::metadata(path).unwrap();
        assert_eq!(after.len(), before.len());
        assert_eq!(after.modified().unwrap(), mtime);
    }

    /// B1: a tracked host file edited after the build's `git diff` but before the copy is cloned
    /// with the edit and never restored; the Slot index must not vouch for it.
    #[test]
    fn cold_slot_reports_host_file_edited_between_diff_and_copy() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool = tmp.path().join("pool");
        init_stat_repo(&repo);
        for i in 0..20 {
            fs::write(repo.join(format!("f{i:03}.txt")), format!("content-{i}\n")).unwrap();
        }
        let base = commit_all(&repo, "init");

        let gate = tmp.path().join("gate");
        fs::write(&gate, "0").unwrap();
        let waiting = tmp.path().join("gate.copy-waiting");
        let (checkout, proj) = std::thread::scope(|s| {
            let h = s.spawn(|| {
                TEST_COPY_GATE.with(|g| *g.borrow_mut() = Some(gate.clone()));
                let store = vepo_core::VepoStore::init(&repo).unwrap();
                let view = VirtualView::new(&repo, &[], store.cas());
                let proj = stat_projector(&repo, &base, &pool);
                let checkout = proj.mount(&view, &MountOpts::default());
                TEST_COPY_GATE.with(|g| *g.borrow_mut() = None);
                checkout.map(|c| (c, proj))
            });
            let deadline = Instant::now() + std::time::Duration::from_secs(120);
            while !waiting.exists() {
                assert!(Instant::now() < deadline, "copy never reached the gate");
                std::thread::sleep(std::time::Duration::from_millis(5));
            }
            // The build's `git diff` is done and no file has been copied yet.
            fs::write(repo.join("f005.txt"), "EDITED-DURING-BUILD\n").unwrap();
            // Keep the edit older than the Slot index, so Git's racy-timestamp check cannot
            // hide a wrongly recorded entry.
            std::thread::sleep(std::time::Duration::from_millis(1100));
            fs::write(&gate, u64::MAX.to_string()).unwrap();
            h.join().unwrap().unwrap()
        });
        let slot = checkout.mount_path.clone();
        assert_eq!(
            fs::read_to_string(slot.join("f005.txt")).unwrap(),
            "EDITED-DURING-BUILD\n",
            "the edit must have reached the Slot through the copy"
        );
        assert_eq!(
            porcelain(&slot).trim(),
            "M f005.txt",
            "Slot git status must report the edited file and nothing else"
        );
        proj.unmount(checkout).unwrap();
    }

    /// B3: host HEAD and working tree at the base but a different blob staged: `git diff <base>`
    /// is empty. The staged blob belongs to the host alone.
    #[test]
    fn cold_slot_never_inherits_staged_host_blob() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool = tmp.path().join("pool");
        init_stat_repo(&repo);
        fs::write(repo.join("a.txt"), "base\n").unwrap();
        fs::write(repo.join("b.txt"), "other\n").unwrap();
        let base = commit_all(&repo, "init");
        fs::write(repo.join("a.txt"), "staged\n").unwrap();
        git_ok(&repo, &["add", "a.txt"]);
        fs::write(repo.join("a.txt"), "base\n").unwrap();
        // Not racy: the restored file is older than every index written from here on.
        std::thread::sleep(std::time::Duration::from_millis(1100));
        assert_eq!(porcelain(&repo).trim(), "MM a.txt");

        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view = VirtualView::new(&repo, &[], store.cas());
        let proj = stat_projector(&repo, &base, &pool);
        let checkout = proj.mount(&view, &MountOpts::default()).unwrap();
        assert_eq!(porcelain(&checkout.mount_path).trim(), "");
        crate::slot_head::check_slot_index(&checkout.mount_path).unwrap();
        assert_eq!(porcelain(&repo).trim(), "MM a.txt");
        proj.unmount(checkout).unwrap();
    }

    /// B2 (collision check, any OS): two index entries resolving to one file (here a hard link,
    /// on macOS also case-folded names) can never both be vouched for by stat data, even when a
    /// stat source records matching stat data for both.
    #[test]
    fn stat_sync_never_vouches_for_entries_sharing_one_file() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        init_stat_repo(&slot);
        fs::write(slot.join("a.txt"), "AAAA\n").unwrap();
        fs::write(slot.join("b.txt"), "BBBB\n").unwrap();
        fs::write(slot.join("c.txt"), "CCCC\n").unwrap();
        git_ok(&slot, &["add", "-A"]);
        git_ok(&slot, &["commit", "-q", "-m", "init"]);
        fs::remove_file(slot.join("b.txt")).unwrap();
        fs::hard_link(slot.join("a.txt"), slot.join("b.txt")).unwrap();
        let hour_ago = std::time::SystemTime::now() - std::time::Duration::from_secs(3600);
        for f in ["a.txt", "c.txt"] {
            OpenOptions::new()
                .write(true)
                .open(slot.join(f))
                .unwrap()
                .set_modified(hour_ago)
                .unwrap();
        }
        let stat_of = |f: &str| {
            let meta = gix::index::fs::Metadata::from_path_no_follow(&slot.join(f)).unwrap();
            gix::index::entry::Stat::from_fs(&meta).unwrap()
        };

        // A stat source claiming every file is clean against its current stat data.
        let src_path = tmp.path().join("source-index");
        fs::copy(slot.join(".git/index"), &src_path).unwrap();
        let mut src =
            gix::index::File::at(&src_path, gix::hash::Kind::Sha1, false, Default::default())
                .unwrap();
        for (entry, path) in src.entries_mut_with_paths() {
            entry.stat = stat_of(&path.to_string());
        }
        src.write(gix::index::write::Options::default()).unwrap();
        let source = crate::index_stat_sync::StatSource::load(&src_path, &slot).unwrap();

        let report = crate::index_stat_sync::sync_slot_index_stats(
            &slot,
            Some(&source),
            &Default::default(),
        )
        .expect("sync ran");
        assert_eq!(
            report.from_source, 1,
            "only c.txt may be vouched for by the source: {report:?}"
        );
        assert_eq!(porcelain(&slot).trim(), "M b.txt");
    }

    /// B2 end to end (macOS / any case-insensitive file system): index entries differing only
    /// by case share one file, which can match at most one of their blobs. The host index here
    /// even records stat data matching that file for both entries (so the host `git diff` sees
    /// nothing to hydrate and the host index vouches for both): only the collision check keeps
    /// the Slot from reporting both clean.
    #[test]
    fn case_colliding_index_entries_are_not_both_reported_clean() {
        let tmp = tempfile::tempdir().unwrap();
        fs::write(tmp.path().join("CaseProbe"), "x").unwrap();
        if !tmp.path().join("caseprobe").exists() {
            eprintln!("skipping: temporary directory is on a case-sensitive file system");
            return;
        }
        let repo = tmp.path().join("repo");
        let pool = tmp.path().join("pool");
        init_stat_repo(&repo);
        fs::write(repo.join("Foo.txt"), "AAAA\n").unwrap();
        git_ok(&repo, &["add", "Foo.txt"]);
        let other = tmp.path().join("other-content");
        fs::write(&other, "BBBB\n").unwrap();
        let blob = git_ok(&repo, &["hash-object", "-w", other.to_str().unwrap()]);
        let cacheinfo = format!("100644,{},foo.txt", blob.trim());
        git_ok(&repo, &["update-index", "--add", "--cacheinfo", &cacheinfo]);
        git_ok(&repo, &["commit", "-q", "-m", "case collision"]);
        assert_eq!(
            git_ok(&repo, &["ls-files"]).lines().count(),
            2,
            "fixture needs two entries differing only by case"
        );
        let hour_ago = std::time::SystemTime::now() - std::time::Duration::from_secs(3600);
        OpenOptions::new()
            .write(true)
            .open(repo.join("Foo.txt"))
            .unwrap()
            .set_modified(hour_ago)
            .unwrap();
        let meta = gix::index::fs::Metadata::from_path_no_follow(&repo.join("Foo.txt")).unwrap();
        let shared = gix::index::entry::Stat::from_fs(&meta).unwrap();
        let mut host_index = gix::index::File::at(
            repo.join(".git/index"),
            gix::hash::Kind::Sha1,
            false,
            Default::default(),
        )
        .unwrap();
        for entry in host_index.entries_mut() {
            entry.stat = shared;
        }
        host_index
            .write(gix::index::write::Options::default())
            .unwrap();
        let host_diff = git_ok(&repo, &["diff", "--name-only", "HEAD"]);
        assert!(
            host_diff.is_empty(),
            "host must see nothing to hydrate: {host_diff}"
        );
        let base = git_ok(&repo, &["rev-parse", "HEAD"]).trim().to_string();

        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view = VirtualView::new(&repo, &[], store.cas());
        let proj = stat_projector(&repo, &base, &pool);
        let checkout = proj.mount(&view, &MountOpts::default()).unwrap();
        let st = porcelain(&checkout.mount_path);
        assert!(
            st.to_lowercase().contains("foo.txt"),
            "one of the colliding entries always differs from its blob, got status:\n{st}"
        );
        proj.unmount(checkout).unwrap();
    }

    /// B4: after a roll-forward through `git read-tree`, files mount wrote from something other
    /// than the base blob (artifact overlay, sync file from a dirty host, rendered `.env`) and a
    /// same-size same-mtime leftover from a previous session must all show as modified, while the
    /// rolled-forward files stay clean.
    #[test]
    fn roll_forward_reports_overlays_sync_files_env_and_leftovers() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool = tmp.path().join("pool");
        init_stat_repo(&repo);
        fs::create_dir_all(repo.join("d01")).unwrap();
        for i in 0..40 {
            fs::write(repo.join(format!("d01/f{i:03}.txt")), format!("v1-{i}\n")).unwrap();
        }
        for (p, c) in [
            ("dist/app.js", "built-v1\n"),
            ("config/settings.txt", "setting=1\n"),
            (".env", "BASE=1\n"),
            ("keep/left.txt", "left-original\n"),
            ("keep/other.txt", "untouched\n"),
        ] {
            let f = repo.join(p);
            fs::create_dir_all(f.parent().unwrap()).unwrap();
            fs::write(f, c).unwrap();
        }
        let v1 = commit_all(&repo, "v1");
        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view = VirtualView::new(&repo, &[], store.cas());
        let proj_v1 = stat_projector(&repo, &v1, &pool);
        let first = proj_v1.mount(&view, &MountOpts::default()).unwrap();
        let slot = first.mount_path.clone();
        assert!(porcelain(&slot).is_empty());
        proj_v1.unmount(first).unwrap();

        // Something a previous session left behind that unmount did not restore.
        same_size_same_mtime_edit(&slot.join("keep/left.txt"), "LEFT-ORIGINAL\n");

        for i in 0..40 {
            fs::write(repo.join(format!("d01/f{i:03}.txt")), format!("v2-{i}\n")).unwrap();
        }
        let v2 = commit_all(&repo, "v2");
        fs::write(repo.join("config/settings.txt"), "setting=2\n").unwrap();
        let art = tmp.path().join("artifacts");
        fs::create_dir_all(art.join("dist")).unwrap();
        fs::write(art.join("dist/app.js"), "built-overlay\n").unwrap();
        let opts = MountOpts {
            artifact_overlay_dir: Some(art),
            sync_files: vec!["config/settings.txt".into()],
            virtual_env_file: Some("VEPO_EXTRA=1\n".into()),
            ..MountOpts::default()
        };
        let view_v2 = VirtualView::new(&repo, &[], store.cas());
        let proj_v2 = stat_projector(&repo, &v2, &pool);
        let checkout = proj_v2.mount(&view_v2, &opts).unwrap();
        assert_eq!(
            checkout.mount_path, slot,
            "expected a roll-forward of the same Slot"
        );
        let s = &checkout.mount_path;
        assert_eq!(
            fs::read_to_string(s.join("dist/app.js")).unwrap(),
            "built-overlay\n"
        );
        assert_eq!(
            fs::read_to_string(s.join("config/settings.txt")).unwrap(),
            "setting=2\n"
        );
        assert!(fs::read_to_string(s.join(".env"))
            .unwrap()
            .contains("VEPO_EXTRA=1"));
        assert_eq!(
            fs::read_to_string(s.join("d01/f007.txt")).unwrap(),
            "v2-7\n"
        );

        let st = porcelain(s);
        let mut lines: Vec<&str> = st.lines().collect();
        lines.sort();
        assert_eq!(
            lines,
            vec![
                " M .env",
                " M config/settings.txt",
                " M dist/app.js",
                " M keep/left.txt"
            ],
            "unexpected Slot status after roll-forward:\n{st}"
        );
        proj_v2.unmount(checkout).unwrap();
    }

    /// A failed roll-forward must never expose a previous base's index to the new task.
    #[test]
    fn failed_roll_forward_read_tree_refuses_checkout() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool = tmp.path().join("pool");
        init_stat_repo(&repo);
        fs::create_dir_all(repo.join("d01")).unwrap();
        for i in 0..40 {
            fs::write(repo.join(format!("d01/f{i:03}.txt")), format!("v1-{i}\n")).unwrap();
        }
        let v1 = commit_all(&repo, "v1");
        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view = VirtualView::new(&repo, &[], store.cas());
        let proj_v1 = stat_projector(&repo, &v1, &pool);
        let first = proj_v1.mount(&view, &MountOpts::default()).unwrap();
        let slot = first.mount_path.clone();
        proj_v1.unmount(first).unwrap();

        for i in 0..40 {
            fs::write(repo.join(format!("d01/f{i:03}.txt")), format!("v2-{i}\n")).unwrap();
        }
        let v2 = commit_all(&repo, "v2");
        let proj_v2 = stat_projector(&repo, &v2, &pool);
        TEST_FAIL_READ_TREE.with(|f| f.set(true));
        let checkout = proj_v2.mount(&view, &MountOpts::default());
        TEST_FAIL_READ_TREE.with(|f| f.set(false));
        let err = checkout.expect_err("stale index must prevent checkout");
        assert!(err.to_string().contains("failed to update Slot index"));
        assert!(slot.join(".vepo-slot-dirty").is_file());
        let retry = proj_v2.mount(&view, &MountOpts::default()).unwrap();
        assert_ne!(retry.mount_path, slot);
        assert_eq!(porcelain(&retry.mount_path).trim(), "");
        proj_v2.unmount(retry).unwrap();
    }

    /// B5 (macOS sibling clone): a leftover in an idle sibling Slot is cloned into the new Slot
    /// and must be reported there.
    #[cfg(target_os = "macos")]
    #[test]
    fn sibling_cloned_slot_reports_leftover_from_sibling() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let pool = tmp.path().join("pool");
        init_stat_repo(&repo);
        for i in 0..20 {
            fs::write(repo.join(format!("f{i:03}.txt")), format!("content-{i}\n")).unwrap();
        }
        fs::create_dir_all(repo.join("keep")).unwrap();
        fs::write(repo.join("keep/left.txt"), "left-original\n").unwrap();
        let base = commit_all(&repo, "init");
        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view = VirtualView::new(&repo, &[], store.cas());
        let proj = stat_projector(&repo, &base, &pool);
        let first = proj.mount(&view, &MountOpts::default()).unwrap();
        let slot0 = first.mount_path.clone();
        proj.unmount(first).unwrap();
        same_size_same_mtime_edit(&slot0.join("keep/left.txt"), "LEFT-ORIGINAL\n");

        // A shared lock on slot-0 (as another reader would hold) makes `acquire_slot` pass over
        // it while the sibling loop may still clone it: the same state as a lease releasing
        // slot-0 between slot selection and the build of a new Slot.
        let sib_lock = File::open(proj.pool_root.join("slot-0.lock")).unwrap();
        // Unmount may release the lease lock asynchronously.
        let deadline = Instant::now() + std::time::Duration::from_secs(30);
        while !try_flock_shared(&sib_lock) {
            assert!(Instant::now() < deadline, "slot-0 lease was never released");
            std::thread::sleep(std::time::Duration::from_millis(20));
        }
        let sibling = proj.mount(&view, &MountOpts::default()).unwrap();
        drop(sib_lock);
        assert_ne!(sibling.mount_path, slot0);
        assert_eq!(
            fs::read_to_string(sibling.mount_path.join("keep/left.txt")).unwrap(),
            "LEFT-ORIGINAL\n",
            "the new Slot must be a clone of the sibling (leftover included)"
        );
        assert_eq!(porcelain(&sibling.mount_path).trim(), "M keep/left.txt");
        proj.unmount(sibling).unwrap();
    }

    /// Manual benchmark: `VEPO_BENCH_REPO=<committed repo with installed node_modules>
    /// cargo test -p vepo-project --release writable_reuse_bench -- --ignored --nocapture`.
    #[test]
    #[ignore]
    fn writable_reuse_bench() {
        let Some(repo) = std::env::var_os("VEPO_BENCH_REPO").map(PathBuf::from) else {
            return;
        };
        let tmp = tempfile::tempdir().unwrap();
        let base = git_ok(&repo, &["rev-parse", "HEAD"]).trim().to_string();
        let store = vepo_core::VepoStore::init(&repo).unwrap();
        let view = VirtualView::new(&repo, &[], store.cas());
        let proj = stat_projector(&repo, &base, &tmp.path().join("pool"));
        let opts = MountOpts {
            writable_deps: true,
            install_diverged_deps: true,
            skip_pre_snapshot: true,
            ..Default::default()
        };
        let edit = fs::read_dir(repo.join("node_modules/.pnpm"))
            .unwrap()
            .flatten()
            .map(|e| e.path())
            .find(|p| p.join("node_modules").is_dir())
            .and_then(|pkg| {
                WalkDir::new(pkg)
                    .into_iter()
                    .flatten()
                    .find(|e| e.file_type().is_file())
                    .map(|e| e.path().strip_prefix(&repo).unwrap().to_owned())
            })
            .unwrap();
        for round in 0..5 {
            let start = Instant::now();
            let checkout = proj.mount(&view, &opts).unwrap();
            let mount = start.elapsed();
            let start = Instant::now();
            proj.sync_slot_deps(&checkout.mount_path, &view, &opts)
                .unwrap();
            let sync = start.elapsed();
            eprintln!(
                "bench round={round} mount_ms={} resync_ms={}",
                mount.as_millis(),
                sync.as_millis()
            );
            if round == 3 {
                fs::write(checkout.mount_path.join(&edit), "edited").unwrap();
            }
            proj.unmount(checkout).unwrap();
        }
        let _ = fs::remove_dir_all(repo.join(".vepo"));
    }
}

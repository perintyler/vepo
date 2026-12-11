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

#[cfg(not(target_os = "macos"))]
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

impl MacWarmSkeletonProjector {
    pub fn new(repo_root: impl AsRef<Path>, base_oid: &str) -> Self {
        let repo_root = fs::canonicalize(repo_root.as_ref())
            .unwrap_or_else(|_| repo_root.as_ref().to_path_buf());
        // Store materialized skeletons OUT-OF-TREE in a single repo-wide pool
        // (`~/.cache/vepo/skeletons/<repo_hash>/slot-N`) so advancing HEAD rolls slots forward
        // incrementally instead of rebuilding all files per commit!
        let mut h: u64 = 0xcbf29ce484222325;
        for b in repo_root.to_string_lossy().as_bytes() {
            h ^= *b as u64;
            h = h.wrapping_mul(0x100000001b3);
        }
        let repo_hash = format!("{h:016x}");
        let cache_base = std::env::var_os("VEPO_SKELETON_DIR")
            .map(PathBuf::from)
            .or_else(|| {
                std::env::var_os("HOME").map(|home| {
                    PathBuf::from(home)
                        .join(".cache")
                        .join("vepo")
                        .join("skeletons")
                })
            })
            .unwrap_or_else(|| std::env::temp_dir().join("vepo-skeletons"));
        let pool_root = cache_base.join(&repo_hash);
        Self {
            repo_root,
            base_oid: base_oid.to_string(),
            repo_hash,
            pool_root,
        }
    }

    pub fn pool_path(&self) -> &Path {
        &self.pool_root
    }

    // Compute a fast (<0.5ms) BLAKE3 identity key for JS/TS dependency inputs in `view`.
    pub fn compute_dep_env_key_from_view(view: &VirtualView<'_>) -> Option<String> {
        const INPUTS: [&str; 5] = [
            "pnpm-lock.yaml",
            "package-lock.json",
            "yarn.lock",
            "package.json",
            "pnpm-workspace.yaml",
        ];
        let mut hasher = blake3::Hasher::new();
        let mut any = false;
        for rel in INPUTS {
            if let Ok(Some((bytes, _))) = view.read_file(rel) {
                any = true;
                hasher.update(rel.as_bytes());
                hasher.update(&[0]);
                hasher.update(&bytes);
                hasher.update(&[0]);
            }
        }
        if any {
            Some(hasher.finalize().to_hex().to_string()[..24].to_string())
        } else {
            None
        }
    }

    // Compute the same BLAKE3 dependency identity key from the host working tree.
    pub fn compute_dep_env_key_from_host(repo_root: &Path) -> Option<String> {
        const INPUTS: [&str; 5] = [
            "pnpm-lock.yaml",
            "package-lock.json",
            "yarn.lock",
            "package.json",
            "pnpm-workspace.yaml",
        ];
        let mut hasher = blake3::Hasher::new();
        let mut any = false;
        for rel in INPUTS {
            if let Ok(bytes) = fs::read(repo_root.join(rel)) {
                any = true;
                hasher.update(rel.as_bytes());
                hasher.update(&[0]);
                hasher.update(&bytes);
                hasher.update(&[0]);
            }
        }
        if any {
            Some(hasher.finalize().to_hex().to_string()[..24].to_string())
        } else {
            None
        }
    }

    fn has_missing_workspace_node_modules(slot_dir: &Path) -> bool {
        if !slot_dir.join("pnpm-workspace.yaml").is_file() {
            return false;
        }
        for top in ["packages", "apps", "engine", "libs", "sdk"] {
            let base = slot_dir.join(top);
            if !base.is_dir() {
                continue;
            }
            if base.join("package.json").is_file()
                && !base.join("node_modules").exists()
                && Self::pkg_declares_deps(&base.join("package.json"))
            {
                return true;
            }
            if let Ok(rd) = fs::read_dir(&base) {
                for entry in rd.flatten() {
                    let sub = entry.path();
                    if sub.is_dir()
                        && sub.join("package.json").is_file()
                        && !sub.join("node_modules").exists()
                        && Self::pkg_declares_deps(&sub.join("package.json"))
                    {
                        return true;
                    }
                }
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
        let base = std::env::var_os("VEPO_DEP_CACHE_DIR")
            .map(PathBuf::from)
            .or_else(|| {
                std::env::var_os("HOME").map(|home| {
                    PathBuf::from(home)
                        .join(".cache")
                        .join("vepo")
                        .join("dep-envs")
                })
            })
            .unwrap_or_else(|| std::env::temp_dir().join("vepo-dep-envs"));
        base.join(repo_hash).join(dep_key)
    }

    // Guarantee `slot_dir/node_modules` matches the Delta's declared dependency identity (`dep_env_key`).
    pub fn sync_slot_deps(
        &self,
        slot_dir: &Path,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<(), ProjectError> {
        let Some(delta_key) = Self::compute_dep_env_key_from_view(view) else {
            return Ok(());
        };
        let host_key = Self::compute_dep_env_key_from_host(&self.repo_root);
        let host_nm = self.repo_root.join("node_modules");
        let slot_nm = slot_dir.join("node_modules");
        let dep_marker = slot_dir.join(".vepo-slot-dep-key");
        let prev_key = fs::read_to_string(&dep_marker)
            .ok()
            .map(|s| s.trim().to_string());

        // Check whether a pnpm workspace has a newly-merged package whose `node_modules` is missing
        // on the host (e.g. host hasn't re-run `pnpm install` since origin/master advanced).
        let missing_ws_nm = Self::has_missing_workspace_node_modules(slot_dir);

        // Fast path: Delta deps match host AND host has `node_modules` AND no workspace package is missing deps.
        if host_key.as_deref() == Some(delta_key.as_str()) && host_nm.is_dir() && !missing_ws_nm {
            if prev_key.as_deref() != Some(delta_key.as_str()) {
                if slot_nm.exists() || slot_nm.symlink_metadata().is_ok() {
                    let _ = fs::remove_dir_all(&slot_nm);
                    let _ = fs::remove_file(&slot_nm);
                }
                self.project_node_modules(&host_nm, &slot_nm)?;
            }
            if opts.writable_deps {
                let slot_pnpm = slot_nm.join(".pnpm");
                let host_pnpm = host_nm.join(".pnpm");
                if slot_pnpm
                    .symlink_metadata()
                    .map(|m| m.file_type().is_symlink())
                    .unwrap_or(false)
                    && host_pnpm.is_dir()
                {
                    let _ = fs::remove_file(&slot_pnpm);
                    let _ = apfs_clonefile(&host_pnpm, &slot_pnpm);
                }
                let _ = fs::write(&dep_marker, "writable");
            } else {
                let _ = fs::write(&dep_marker, &delta_key);
            }
            return Ok(());
        }

        // Diverged deps path (lockfile/manifest changed relative to host, or host has no node_modules).
        if !missing_ws_nm && prev_key.as_deref() == Some(delta_key.as_str()) && slot_nm.is_dir() {
            return Ok(());
        }

        let cache_dir = self.dep_cache_dir(&delta_key);
        let cache_nm = cache_dir.join("node_modules");
        if !missing_ws_nm && cache_nm.is_dir() {
            if slot_nm.exists() || slot_nm.symlink_metadata().is_ok() {
                let _ = fs::remove_dir_all(&slot_nm);
                let _ = fs::remove_file(&slot_nm);
            }
            apfs_clonefile(&cache_nm, &slot_nm)?;
            let _ = fs::write(&dep_marker, &delta_key);
            return Ok(());
        }

        // Determine install command: explicit `setup_cmd` from vepo.toml, or auto-detect from lockfile.
        let install_cmd: Option<String> = opts.setup_cmd.clone().or_else(|| {
            if !slot_dir.join("package.json").is_file() {
                return None;
            }
            if slot_dir.join("pnpm-lock.yaml").is_file() {
                Some("pnpm install --frozen-lockfile --prefer-offline".to_string())
            } else if slot_dir.join("package-lock.json").is_file() {
                Some("npm ci".to_string())
            } else if slot_dir.join("yarn.lock").is_file() {
                Some("yarn install --frozen-lockfile".to_string())
            } else {
                None
            }
        });
        let Some(cmd_str) = install_cmd else {
            return Ok(());
        };

        // Seed writable `slot/node_modules` from host (if present) so package manager only updates deltas.
        if slot_nm.exists() || slot_nm.symlink_metadata().is_ok() {
            let _ = fs::remove_dir_all(&slot_nm);
            let _ = fs::remove_file(&slot_nm);
        }
        if host_nm.is_dir() {
            let _ = apfs_clonefile(&host_nm, &slot_nm);
        }

        eprintln!(
            "[vepo deps] dependencies differ from host — running private setup (`{cmd_str}`)..."
        );
        let out = Command::new("sh")
            .args(["-c", &cmd_str])
            .current_dir(slot_dir)
            .env("pnpm_config_verify_deps_before_run", "false")
            .output()?;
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

        if slot_nm.is_dir() {
            if let Some(parent) = cache_nm.parent() {
                let _ = fs::create_dir_all(parent);
            }
            let tmp_cache = cache_dir.join(format!("node_modules.tmp-{}", std::process::id()));
            let _ = fs::remove_dir_all(&tmp_cache);
            if apfs_clonefile(&slot_nm, &tmp_cache).is_ok()
                && fs::rename(&tmp_cache, &cache_nm).is_err()
            {
                let _ = fs::remove_dir_all(&tmp_cache);
            }
            let _ = fs::write(&dep_marker, &delta_key);
        }
        Ok(())
    }

    // Best-effort bounded disk hygiene run ONLY on cold skeleton builds (0 ms on warm runs):
    // 1) Enforces an LRU cap of 3 base_oid pools per repo (never deleting active or busy pools).
    // 2) Sweeps orphaned sibling repo caches whose `.vepo-repo-root` no longer exists on disk.
    fn auto_prune_stale_pools(&self) {
        let repo_skel_dir = &self.pool_root;
        // 1. Remove legacy per-commit `<base12>` subdirs inside `<repo_hash>/`
        // (repo-wide slots now live directly at `slot-0`, `slot-1`, ...).
        if let Ok(entries) = fs::read_dir(repo_skel_dir) {
            for entry in entries.flatten() {
                let p = entry.path();
                if !p.is_dir() {
                    continue;
                }
                let name = entry.file_name().to_string_lossy().to_string();
                if !name.starts_with("slot-") && !crate::is_skeleton_pool_busy(&p) {
                    let _ = fs::remove_dir_all(&p);
                }
            }
        }
        // 2. Sweep orphaned sibling repo caches whose source directory was deleted (e.g. `wt.sh rm` or TempDir)
        if let Some(cache_base) = repo_skel_dir.parent() {
            if let Ok(entries) = fs::read_dir(cache_base) {
                for entry in entries.flatten() {
                    let p = entry.path();
                    if !p.is_dir() || p == *repo_skel_dir {
                        continue;
                    }
                    let marker = p.join(".vepo-repo-root");
                    if let Ok(raw) = fs::read_to_string(&marker) {
                        let src = Path::new(raw.trim());
                        if !src.exists() {
                            let any_busy = crate::is_skeleton_pool_busy(&p)
                                || fs::read_dir(&p)
                                    .ok()
                                    .map(|rd| {
                                        rd.flatten().any(|sub| {
                                            sub.path().is_dir()
                                                && crate::is_skeleton_pool_busy(&sub.path())
                                        })
                                    })
                                    .unwrap_or(false);
                            if !any_busy {
                                let _ = fs::remove_dir_all(&p);
                            }
                        }
                    }
                }
            }
            // 3. Global size-based LRU cap across `~/.cache/vepo/skeletons/` (`VEPO_MAX_CACHE_GB`, default 10 GiB).
            // Throttled to once per 10 minutes (unless `VEPO_MAX_CACHE_GB` is explicitly set) so concurrent
            // cold mounts never stampede recursive directory walks.
            let explicit_cap = std::env::var("VEPO_MAX_CACHE_GB").ok();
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
                let _ = fs::write(&sweep_stamp, b"1");
                let max_bytes = max_gb.saturating_mul(1024 * 1024 * 1024);
                let mut pools: Vec<(std::time::SystemTime, u64, PathBuf)> = Vec::new();
                let mut total_bytes: u64 = 0;
                if let Ok(repo_dirs) = fs::read_dir(cache_base) {
                    for repo_entry in repo_dirs.flatten() {
                        let rp = repo_entry.path();
                        if !rp.is_dir() {
                            continue;
                        }
                        if let Ok(oid_dirs) = fs::read_dir(&rp) {
                            for oid_entry in oid_dirs.flatten() {
                                let op = oid_entry.path();
                                if !op.is_dir() {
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
                if total_bytes > max_bytes {
                    pools.sort_by_key(|p| p.0);
                    for (_, sz, pool_path) in pools {
                        if total_bytes <= max_bytes {
                            break;
                        }
                        if pool_path == self.pool_root || crate::is_skeleton_pool_busy(&pool_path) {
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
                        if fs::remove_dir_all(&pool_path).is_ok() {
                            total_bytes = total_bytes.saturating_sub(sz);
                        }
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

    fn acquire_slot(&self) -> Result<(usize, PathBuf, Arc<File>), ProjectError> {
        fs::create_dir_all(&self.pool_root)?;
        let root_marker = self.pool_root.join(".vepo-repo-root");
        if !root_marker.exists() {
            let _ = fs::write(&root_marker, self.repo_root.to_string_lossy().as_bytes());
        }
        // Pass 1 (base affinity): prefer an unlocked warm slot already at `self.base_oid`
        // for an exact 0ms warm hit when alternating between `--base A` and `--base B`.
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
            if try_flock_exclusive(&file) {
                return Ok((idx, slot_dir, Arc::new(file)));
            }
        }
        // Pass 2: take the first unlocked slot (to roll forward incrementally or cold-build).
        for idx in 0..64 {
            let lock_path = self.pool_root.join(format!("slot-{idx}.lock"));
            let file = OpenOptions::new()
                .create(true)
                .read(true)
                .write(true)
                .truncate(false)
                .open(&lock_path)?;
            if try_flock_exclusive(&file) {
                let slot_dir = self.pool_root.join(format!("slot-{idx}"));
                return Ok((idx, slot_dir, Arc::new(file)));
            }
        }
        Err(ProjectError::Backend(
            "all 64 Warm Skeleton slots are currently busy".into(),
        ))
    }

    /// Incrementally roll a clean warm slot from `prev_base` to `self.base_oid` via `git diff -z`
    /// and a single in-process `gix` tree lookup. Returns `Ok(false)` to fall back to a full rebuild.
    fn roll_forward_slot(&self, slot_dir: &Path, prev_base: &str) -> Result<bool, ProjectError> {
        let diff_out = Command::new("git")
            .arg("-C")
            .arg(&self.repo_root)
            .args([
                "diff",
                "-z",
                "--name-only",
                "--no-renames",
                prev_base,
                &self.base_oid,
            ])
            .output()?;
        if !diff_out.status.success() {
            return Ok(false);
        }
        let mut changed: Vec<String> = Vec::new();
        for raw in diff_out.stdout.split(|&b| b == 0) {
            if raw.is_empty() {
                continue;
            }
            let rel = String::from_utf8_lossy(raw);
            let Ok(clean) = validate_rel_path(rel.as_ref()) else {
                return Ok(false);
            };
            changed.push(clean);
        }
        // Fall back to full cold rebuild only if the diff is massive (> 25,000 files).
        if changed.len() > 25_000 {
            return Ok(false);
        }

        let Some(entries) =
            vepo_direct::read_entries_from_git_oid(&self.repo_root, &self.base_oid, &changed)
        else {
            return Ok(false);
        };
        if entries
            .iter()
            .any(|e| matches!(e, Some(vepo_direct::GitTreeEntry::Submodule)))
        {
            return Ok(false);
        }

        // Crash guard: mark slot dirty before mutating any file on disk.
        let dirty = slot_dir.join(".vepo-slot-dirty");
        fs::write(&dirty, b"rolling-forward")?;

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
                let mut cur_parent = dst.parent();
                while let Some(p) = cur_parent {
                    if p == slot_dir || !p.starts_with(slot_dir) {
                        break;
                    }
                    if fs::remove_dir(p).is_err() {
                        break;
                    }
                    cur_parent = p.parent();
                }
            }
        }

        // Pass B: Additions & modifications (parallel in-place writes on APFS: 8x faster than sequential unlink+write!).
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
        changed.par_iter().zip(entries.par_iter()).try_for_each(
            |(rel, entry)| -> std::io::Result<()> {
                let Some(e) = entry else {
                    return Ok(());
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
                Ok(())
            },
        )?;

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

        // Keep slot `.git/HEAD` & `.git/index` in sync with `self.base_oid` via `git read-tree`
        // (18ms vs 839ms for `git reset -- <paths>`, and immune to ARG_MAX on large diffs!).
        let slot_git = slot_dir.join(".git");
        if slot_git.is_dir() {
            let _ = fs::write(slot_git.join("HEAD"), format!("{}\n", self.base_oid));
            if !changed.is_empty() && slot_git.join("index").is_file() {
                let _ = Command::new("git")
                    .arg("-C")
                    .arg(slot_dir)
                    .args(["read-tree", &self.base_oid])
                    .output();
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
        if root_dep_changed {
            let _ = fs::remove_file(slot_dir.join(".vepo-slot-dep-key"));
        }
        for p in &changed {
            if let Some(pkg_dir) = p.strip_suffix("/package.json") {
                let _ = fs::remove_file(slot_dir.join(".vepo-slot-dep-key"));
                let ws_nm = slot_dir.join(pkg_dir).join("node_modules");
                if ws_nm.exists() || ws_nm.symlink_metadata().is_ok() {
                    let _ = fs::remove_dir_all(&ws_nm);
                }
            }
        }

        fs::write(
            slot_dir.join(".vepo-skeleton-ready"),
            self.base_oid.as_bytes(),
        )?;
        let _ = fs::remove_file(&dirty);
        Ok(true)
    }

    /// Ensure `slot_dir` is a clean Warm Skeleton at `self.base_oid`.
    /// Returns `(is_cold_rebuild, elapsed_ms)`:
    /// - Warm hit (exact base match): `(false, 0)`
    /// - Incremental roll-forward: `(false, ~5-15ms)`
    /// - Full cold rebuild: `(true, cold_ms)`
    fn ensure_slot_warm(&self, slot_dir: &Path) -> Result<(bool, u128), ProjectError> {
        let marker = slot_dir.join(".vepo-skeleton-ready");
        let dirty = slot_dir.join(".vepo-slot-dirty");
        if !dirty.exists() {
            if let Ok(prev_raw) = fs::read_to_string(&marker) {
                let prev = prev_raw.trim();
                if prev == self.base_oid {
                    return Ok((false, 0));
                }
                if is_full_git_oid(prev) && is_full_git_oid(&self.base_oid) {
                    let t_rf = Instant::now();
                    if self.roll_forward_slot(slot_dir, prev)? {
                        return Ok((false, t_rf.elapsed().as_millis()));
                    }
                }
            }
        }

        let t0 = Instant::now();
        ensure_vepo_slot_git_excludes(&self.repo_root);
        self.auto_prune_stale_pools();
        if slot_dir.exists() {
            fs::remove_dir_all(slot_dir)?;
        }
        fs::create_dir_all(slot_dir)?;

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
        ];

        // Seed only tracked files from `base_oid` (+ cacheable pre-built workspace dist/build outputs)
        // so undeclared untracked host source files can never satisfy verification [RB-3].
        let tracked_at_base: Option<std::collections::HashSet<String>> =
            if self.base_oid.len() == 40 {
                Command::new("git")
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
                            .collect()
                    })
            } else {
                None
            };
        let classifier = SplitPlaneClassifier::for_repo(&self.repo_root);

        // Identify directories containing any untracked/ignored entries so clean tracked subtrees
        // can be cloned in a single O(1) APFS `clonefile(2)` syscall on macOS!
        let dirty_ancestors: Option<std::collections::HashSet<PathBuf>> =
            if cfg!(target_os = "macos") && tracked_at_base.is_some() {
                Command::new("git")
                    .arg("-C")
                    .arg(&self.repo_root)
                    .args(["ls-files", "--others", "--directory", "-z"])
                    .output()
                    .ok()
                    .filter(|o| o.status.success())
                    .map(|o| {
                        let mut anc = std::collections::HashSet::new();
                        for raw in o.stdout.split(|&b| b == 0) {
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
                    })
            } else {
                None
            };

        let mut it = WalkDir::new(&self.repo_root).into_iter();
        while let Some(entry_res) = it.next() {
            let entry = match entry_res {
                Ok(e) => e,
                Err(_) => continue,
            };
            let path = entry.path();
            if path == self.repo_root {
                continue;
            }
            let name = entry.file_name().to_string_lossy();
            if entry.file_type().is_dir() {
                if skip_dirs.contains(&name.as_ref()) {
                    it.skip_current_dir();
                    continue;
                }
                if name == "node_modules" {
                    if let Ok(rel) = path.strip_prefix(&self.repo_root) {
                        nm_dirs.push(rel.to_path_buf());
                    }
                    it.skip_current_dir();
                    continue;
                }
                if let Ok(rel) = path.strip_prefix(&self.repo_root) {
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

        for d in &dirs_to_create {
            fs::create_dir_all(slot_dir.join(d))?;
        }
        subtrees_to_clone.par_iter().for_each(|rel| {
            let _ = apfs_clonefile(&self.repo_root.join(rel), &slot_dir.join(rel));
        });

        files_to_clone
            .par_iter()
            .try_for_each(|rel| -> std::io::Result<()> {
                let src = self.repo_root.join(rel);
                let dst = slot_dir.join(rel);
                let meta = fs::symlink_metadata(&src)?;
                if meta.file_type().is_symlink() {
                    let target = fs::read_link(&src)?;
                    #[cfg(unix)]
                    std::os::unix::fs::symlink(target, &dst)?;
                    Ok(())
                } else {
                    apfs_clonefile(&src, &dst)
                }
            })?;

        for nm_rel in &nm_dirs {
            self.project_node_modules(&self.repo_root.join(nm_rel), &slot_dir.join(nm_rel))?;
        }

        for venv_name in [".venv", "venv"] {
            let src_v = self.repo_root.join(venv_name);
            if src_v.is_dir() {
                #[cfg(unix)]
                let _ = std::os::unix::fs::symlink(&src_v, slot_dir.join(venv_name));
            }
        }

        // Create a lightweight read-only-backed `.git/` inside the slot (~6 inodes, 0 bytes copied)
        // using Git plumbing (`--git-common-dir` / `--git-dir`) so BOTH ordinary clones AND linked
        // Git worktrees get a real slot-owned `.git/` whose `HEAD` accurately reflects `self.base_oid`.
        let resolve_git_dir = |flag: &str| -> Option<PathBuf> {
            let out = Command::new("git")
                .arg("-C")
                .arg(&self.repo_root)
                .args(["rev-parse", flag])
                .output()
                .ok()?;
            if !out.status.success() {
                return None;
            }
            let raw = String::from_utf8_lossy(&out.stdout).trim().to_string();
            if raw.is_empty() {
                return None;
            }
            let p = PathBuf::from(&raw);
            let abs = if p.is_absolute() {
                p
            } else {
                self.repo_root.join(p)
            };
            Some(fs::canonicalize(&abs).unwrap_or(abs))
        };
        if let Some(common_git) = resolve_git_dir("--git-common-dir") {
            let host_git_dir = resolve_git_dir("--git-dir").unwrap_or_else(|| common_git.clone());
            let slot_git = slot_dir.join(".git");
            let _ = fs::create_dir_all(&slot_git);
            for item in ["objects", "refs", "packed-refs", "config", "info", "hooks"] {
                let src_i = common_git.join(item);
                if src_i.exists() {
                    #[cfg(unix)]
                    let _ = std::os::unix::fs::symlink(&src_i, slot_git.join(item));
                }
            }
            let head_content = if self.base_oid.len() == 40 {
                format!("{}\n", self.base_oid)
            } else {
                fs::read_to_string(host_git_dir.join("HEAD"))
                    .unwrap_or_else(|_| "ref: refs/heads/main\n".into())
            };
            let _ = fs::write(slot_git.join("HEAD"), head_content);
            let host_idx = host_git_dir.join("index");
            if host_idx.is_file() {
                let _ = apfs_clonefile(&host_idx, &slot_git.join("index"));
            }
        }

        // Hydrate any tracked paths that differ between the host working tree and `self.base_oid`
        // (covers BOTH non-HEAD bases like `--base origin/master` AND dirty uncommitted host edits!).
        if self.base_oid.len() == 40 {
            self.hydrate_non_head_base(slot_dir)?;
        }

        fs::write(&marker, self.base_oid.as_bytes())?;
        Ok((true, t0.elapsed().as_millis()))
    }

    fn hydrate_non_head_base(&self, slot_dir: &Path) -> Result<(), ProjectError> {
        let out = Command::new("git")
            .arg("-C")
            .arg(&self.repo_root)
            .args(["diff", "-z", "--name-only", "--no-renames", &self.base_oid])
            .output()?;
        if !out.status.success() {
            return Ok(());
        }
        for raw in out.stdout.split(|&b| b == 0) {
            if raw.is_empty() {
                continue;
            }
            let rel = String::from_utf8_lossy(raw);
            let rel = rel.as_ref();
            let Ok(clean_rel) = validate_rel_path(rel) else {
                continue;
            };
            let dst = slot_dir.join(&clean_rel);
            let _ = fs::remove_file(&dst);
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

    fn snapshot_source_tree(slot_dir: &Path) -> BTreeMap<String, (u64, i128)> {
        type SnapChunks = std::sync::Mutex<Vec<Vec<(String, (u64, i128))>>>;
        fn walk_dir_par(slot_dir: &Path, dir: &Path, depth: usize, out: &SnapChunks) {
            const SKIP: &[&str] = &[
                ".git",
                ".vepo",
                "node_modules",
                "target",
                ".pnpm-store",
                "venv",
                ".venv",
            ];
            const MARKERS: &[&str] = &[
                ".vepo-skeleton-ready",
                ".vepo-slot-dirty",
                ".vepo-slot-applied",
                ".vepo-slot-dep-key",
                ".vepo-slot-cookie",
            ];
            let Ok(rd) = fs::read_dir(dir) else {
                return;
            };
            let mut local = Vec::new();
            let mut subdirs = Vec::new();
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
                        subdirs.push(entry.path());
                    }
                    continue;
                }
                let p = entry.path();
                if ft.is_file() {
                    if let (Ok(rel), Ok(meta)) = (p.strip_prefix(slot_dir), entry.metadata()) {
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
                        local.push((
                            rel.to_string_lossy().replace('\\', "/"),
                            (meta.len(), (mtime << 2) | (exec_bit << 1)),
                        ));
                    }
                } else if ft.is_symlink() {
                    if let (Ok(rel), Ok(target)) = (p.strip_prefix(slot_dir), fs::read_link(&p)) {
                        let h = blake3::hash(target.to_string_lossy().as_bytes());
                        let b = h.as_bytes();
                        let sig = i128::from_le_bytes([
                            b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], b[9], b[10],
                            b[11], b[12], b[13], b[14], 0,
                        ]);
                        local.push((
                            rel.to_string_lossy().replace('\\', "/"),
                            (u64::MAX, (sig << 2) | 1),
                        ));
                    }
                }
            }
            if !local.is_empty() {
                if let Ok(mut g) = out.lock() {
                    g.push(local);
                }
            }
            if subdirs.len() > 1 && depth < 3 {
                subdirs.par_iter().for_each(|sub| {
                    walk_dir_par(slot_dir, sub, depth + 1, out);
                });
            } else {
                for sub in subdirs {
                    walk_dir_par(slot_dir, &sub, depth + 1, out);
                }
            }
        }

        let collected = std::sync::Mutex::new(Vec::new());
        walk_dir_par(slot_dir, slot_dir, 0, &collected);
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
}

impl Projector for MacWarmSkeletonProjector {
    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError> {
        let (slot_index, slot_dir, slot_lock) = self.acquire_slot()?;
        let (is_cold_rebuild, cold_ms) = self.ensure_slot_warm(&slot_dir)?;
        let t0 = Instant::now();

        // If the host built workspace `dist/` directories (e.g. `sdk/dist`, `engine/*/dist`)
        // AFTER this skeleton was warmed (or rolled forward), APFS-clone any missing `dist/` dir into the slot.
        if !is_cold_rebuild {
            let mut it = WalkDir::new(&self.repo_root).max_depth(3).into_iter();
            while let Some(Ok(entry)) = it.next() {
                let p = entry.path();
                if p == self.repo_root || !entry.file_type().is_dir() {
                    continue;
                }
                let name = entry.file_name().to_string_lossy();
                if name == "node_modules" {
                    if let Ok(rel) = p.strip_prefix(&self.repo_root) {
                        let dst_nm = slot_dir.join(rel);
                        if !dst_nm.exists() {
                            let _ = self.project_node_modules(p, &dst_nm);
                        }
                    }
                    it.skip_current_dir();
                    continue;
                }
                if matches!(name.as_ref(), ".git" | ".vepo" | "target" | ".pnpm-store") {
                    it.skip_current_dir();
                    continue;
                }
                if name == "dist" {
                    if let Ok(rel) = p.strip_prefix(&self.repo_root) {
                        let dst_dist = slot_dir.join(rel);
                        if !dst_dist.exists() {
                            if let Some(parent) = dst_dist.parent() {
                                let _ = fs::create_dir_all(parent);
                            }
                            let _ = apfs_clonefile(p, &dst_dist);
                        }
                    }
                    it.skip_current_dir();
                }
            }
            // Refresh declared local config files (`sync_files` in `vepo.toml`) if host copy changed.
            for raw_sync in &opts.sync_files {
                let Ok(clean) = validate_rel_path(raw_sync) else {
                    continue;
                };
                let src = self.repo_root.join(&clean);
                let dst = slot_dir.join(&clean);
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
        }

        // Mark slot dirty BEFORE mutating so a crash mid-run triggers a clean rebuild next time.
        fs::write(slot_dir.join(".vepo-slot-dirty"), b"dirty")?;

        // If `--writable-deps` is requested, replace the `.pnpm` symlink with a local APFS clonefile
        // so `pnpm add` can mutate dependencies safely inside this slot.
        if opts.writable_deps {
            let slot_pnpm = slot_dir.join("node_modules").join(".pnpm");
            let host_pnpm = self.repo_root.join("node_modules").join(".pnpm");
            if slot_pnpm
                .symlink_metadata()
                .map(|m| m.file_type().is_symlink())
                .unwrap_or(false)
                && host_pnpm.is_dir()
            {
                let _ = fs::remove_file(&slot_pnpm);
                let _ = apfs_clonefile(&host_pnpm, &slot_pnpm);
            }
        }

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
        for raw_rel in view.touched_paths() {
            // Defense-in-depth: never allow a path outside slot_dir!
            let rel = validate_rel_path(&raw_rel)?;
            let dst = slot_dir.join(&rel);
            if let Some(sym_target) = view.symlink_target(&rel) {
                let unchanged = fs::read_link(&dst)
                    .map(|cur| cur.to_string_lossy() == sym_target)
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
                    fs::write(&dst, sym_target.as_bytes())?;
                }
            } else if let Some((bytes, executable)) = view.read_file(&rel)? {
                let bytes_unchanged = dst.is_file()
                    && fs::read(&dst)
                        .map(|existing| existing == bytes)
                        .unwrap_or(false);
                if !bytes_unchanged {
                    if dst.exists() || dst.symlink_metadata().is_ok() {
                        let _ = fs::remove_file(&dst);
                    }
                    if let Some(parent) = dst.parent() {
                        fs::create_dir_all(parent)?;
                    }
                    fs::write(&dst, &bytes)?;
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
            let unchanged = env_path.is_file()
                && fs::read_to_string(&env_path)
                    .map(|existing| existing == *env_content)
                    .unwrap_or(false);
            if !unchanged {
                let _ = fs::remove_file(&env_path);
                fs::write(&env_path, env_content)?;
            }
            new_applied_set.insert(".env".to_string());
            applied_paths.push(".env".to_string());
        }

        // 3. Restore any paths from the PREVIOUS delta in this slot that are no longer touched.
        let stale_prev: Vec<String> = prev_applied.difference(&new_applied_set).cloned().collect();
        if !stale_prev.is_empty() {
            // Invalidate `*.tsbuildinfo` across delta swaps so `tsc --build` never skips emitting `dist/`.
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
            let use_git_base = self.base_oid.len() == 40;
            for rel in stale_prev {
                let Ok(clean_rel) = validate_rel_path(&rel) else {
                    continue;
                };
                let dst = slot_dir.join(&clean_rel);
                let _ = fs::remove_file(&dst);
                if use_git_base {
                    if let Ok(Some((bytes, exec))) = vepo_direct::read_file_from_git_oid(
                        &self.repo_root,
                        &self.base_oid,
                        &clean_rel,
                    ) {
                        if let Some(p) = dst.parent() {
                            let _ = fs::create_dir_all(p);
                        }
                        let _ = fs::write(&dst, &bytes);
                        #[cfg(unix)]
                        if exec {
                            use std::os::unix::fs::PermissionsExt;
                            let _ = fs::set_permissions(&dst, fs::Permissions::from_mode(0o755));
                        }
                    }
                } else {
                    let src = self.repo_root.join(&clean_rel);
                    if src.is_file() {
                        if let Some(p) = dst.parent() {
                            let _ = fs::create_dir_all(p);
                        }
                        let _ = apfs_clonefile(&src, &dst);
                    }
                }
            }
        }

        // Ensure `slot_dir/node_modules` matches the Delta's declared dependency identity (`dep_env_key`).
        self.sync_slot_deps(&slot_dir, view, opts)?;

        // Allow ephemeral writes inside the slot even under `--no-capture` / `vepo verify`
        // (needed by `pnpm` `_tmp_*`, `tsc` `.tsbuildinfo`, `cargo` `.cargo-lock`), while still
        // skipping lifting and reverting all slot writes cleanly on unmount.
        let readonly_slot = false;
        let pre_snapshot = if readonly_slot {
            BTreeMap::new()
        } else {
            Self::snapshot_source_tree(&slot_dir)
        };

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
            slot_index,
            readonly_slot,
            slot_lock: Some(slot_lock),
            captured_changed_paths: std::sync::Arc::new(std::sync::Mutex::new(None)),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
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
        let output = {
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
            let out = crate::run_command_exec(&mut cmd, checkout.stream_output, checkout.pty)?;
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
                crate::run_command_exec(&mut fb, checkout.stream_output, checkout.pty)?
            } else {
                out
            }
        };

        #[cfg(not(target_os = "macos"))]
        let output = {
            let _ = readonly_paths;
            let mut cmd = Command::new(program);
            cmd.args(args).current_dir(&checkout.mount_path);
            for (k, v) in extra_env {
                cmd.env(k, v);
            }
            crate::run_command_exec(&mut cmd, checkout.stream_output, checkout.pty)?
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
        })
    }

    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError> {
        let post = Self::snapshot_source_tree(&checkout.mount_path);
        let classifier = SplitPlaneClassifier::for_repo(&self.repo_root);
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
                // Classify BEFORE reading bytes for untracked files: skip `fs::read()` completely
                // for non-cacheable build/runtime artifacts (e.g. 64 MiB `.pyc`) to keep RSS tiny,
                // while ALWAYS capturing tracked files even if they live under an ignored directory.
                if classifier.is_artifact(rel, false)
                    && !classifier.is_cacheable_build_artifact(rel)
                {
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
                if classifier.is_artifact(rel, false)
                    && !classifier.is_cacheable_build_artifact(rel)
                {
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
        let applied_set: BTreeSet<String> = checkout.applied_paths.into_iter().collect();
        let mut to_restore: BTreeSet<String> = BTreeSet::new();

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

        let use_git_base = !to_restore.is_empty() && self.base_oid.len() == 40;
        for rel in &to_restore {
            let Ok(clean_rel) = validate_rel_path(rel) else {
                continue;
            };
            let dst = slot_dir.join(&clean_rel);
            let _ = fs::remove_file(&dst);
            if use_git_base {
                if let Ok(Some((bytes, exec))) =
                    vepo_direct::read_file_from_git_oid(&self.repo_root, &self.base_oid, &clean_rel)
                {
                    if let Some(p) = dst.parent() {
                        let _ = fs::create_dir_all(p);
                    }
                    let _ = fs::write(&dst, &bytes);
                    #[cfg(unix)]
                    if exec {
                        use std::os::unix::fs::PermissionsExt;
                        let _ = fs::set_permissions(&dst, fs::Permissions::from_mode(0o755));
                    }
                }
            } else {
                let src = self.repo_root.join(&clean_rel);
                if src.is_file() {
                    if let Some(p) = dst.parent() {
                        let _ = fs::create_dir_all(p);
                    }
                    let _ = apfs_clonefile(&src, &dst);
                }
            }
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

        // Slot is now provably clean -> clear dirty marker before releasing flock!
        let _ = fs::remove_file(slot_dir.join(".vepo-slot-dirty"));
        drop(checkout.slot_lock);
        Ok(())
    }
}

fn is_full_git_oid(s: &str) -> bool {
    s.len() == 40 && s.bytes().all(|b| b.is_ascii_hexdigit())
}

/// Add vepo slot marker files to `.git/info/exclude` so `git status` inside a slot stays spotless [#7].
fn ensure_vepo_slot_git_excludes(repo_root: &Path) {
    let git_dir_out = Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["rev-parse", "--git-common-dir"])
        .output();
    let git_dir = match git_dir_out {
        Ok(o) if o.status.success() => {
            let s = String::from_utf8_lossy(&o.stdout).trim().to_string();
            let p = PathBuf::from(&s);
            if p.is_absolute() {
                p
            } else {
                repo_root.join(p)
            }
        }
        _ => return,
    };
    if !git_dir.is_dir() {
        return;
    }
    let exclude = git_dir.join("info").join("exclude");
    let existing = fs::read_to_string(&exclude).unwrap_or_default();
    let markers = [
        ".vepo-skeleton-ready",
        ".vepo-slot-dirty",
        ".vepo-slot-applied",
        ".vepo-slot-dep-key",
        ".vepo-slot-cookie",
    ];
    let missing: Vec<&str> = markers
        .iter()
        .copied()
        .filter(|m| !existing.lines().any(|l| l.trim() == *m))
        .collect();
    if !missing.is_empty() {
        if let Some(parent) = exclude.parent() {
            let _ = fs::create_dir_all(parent);
        }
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

fn clone_or_copy_dir(src: &Path, dst: &Path) -> std::io::Result<()> {
    #[cfg(target_os = "macos")]
    {
        if apfs_clonefile(src, dst).is_ok() {
            return Ok(());
        }
    }
    fs::create_dir_all(dst)?;
    for entry in WalkDir::new(src).into_iter().flatten() {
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
            let _ = std::os::unix::fs::symlink(link, &target);
            #[cfg(not(unix))]
            let _ = fs::write(&target, link.to_string_lossy().as_bytes());
        } else if ft.is_file() {
            if let Some(parent) = target.parent() {
                fs::create_dir_all(parent)?;
            }
            let _ = apfs_clonefile(p, &target);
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

    for raw_sync in sync_files {
        let Ok(clean) = validate_rel_path(raw_sync) else {
            continue;
        };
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

//! Opt-in btrfs snapshot Slot seeding and fast cold Slot creation on Linux.
//!
//! Behind `VEPO_BTRFS_SNAPSHOT=1` (off by default). When enabled on a source-only
//! repository whose pool and seed live on btrfs, cold Slot creation snapshots a
//! read-only seed subvolume keyed by Git **tree OID** (never commit OID), wires up
//! the Slot's private `.git/` using the seed's prebuilt settled index (zero rehash
//! on first `git status`), and falls through unchanged to the existing native path
//! whenever btrfs, the seed, or eligibility requirements are not met.

#[cfg(target_os = "linux")]
use crate::mac_skeleton::{
    current_git_head_oid, ensure_slot_git_info_excludes, freeze_slot_git_head, resolve_git_dirs,
};
use crate::mac_skeleton::{discover_default_sync_files, is_full_git_oid, remove_dir_all_par};
use crate::{MacWarmSkeletonProjector, MountOpts, ProjectError};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
#[cfg(target_os = "linux")]
use std::time::{Duration, Instant};
use vepo_direct::VirtualView;

pub const ENV_ENABLE: &str = "VEPO_BTRFS_SNAPSHOT";
pub const ENV_SEED_DIR: &str = "VEPO_BTRFS_SEED_DIR";
pub const SEED_READY_MARKER: &str = ".vepo-seed-ready";
pub const SEED_INDEX_FILE: &str = ".vepo-seed-index";
pub const SLOT_BTRFS_MARKER: &str = ".vepo-slot-btrfs";

#[cfg(target_os = "linux")]
const BTRFS_SUPER_MAGIC: u32 = 0x9123_683e;

fn now_nanos() -> u128 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0)
}

#[cfg(any(target_os = "linux", test))]
fn format_git_config_string(s: &str) -> String {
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

/// Returns true only when the user explicitly opts in with `VEPO_BTRFS_SNAPSHOT=1`.
pub fn is_enabled() -> bool {
    std::env::var(ENV_ENABLE).as_deref() == Ok("1")
}

/// Return the directory where btrfs tree seeds are stored for a given pool root.
///
/// Uses `VEPO_BTRFS_SEED_DIR` when set and non-empty; otherwise stores seeds in
/// `<pool_parent>/.btrfs-seeds` so they share the same filesystem as the pool and
/// are shared across repositories/commits that have the exact same Git tree OID.
pub fn seeds_root_for_pool(pool_root: &Path) -> PathBuf {
    if let Some(dir) = std::env::var_os(ENV_SEED_DIR).filter(|v| !v.is_empty()) {
        return PathBuf::from(dir);
    }
    pool_root.parent().unwrap_or(pool_root).join(".btrfs-seeds")
}

/// Check whether `path` (or its nearest existing ancestor) resides on a btrfs filesystem.
#[cfg(target_os = "linux")]
pub fn is_btrfs(path: &Path) -> bool {
    use std::ffi::CString;
    use std::os::unix::ffi::OsStrExt;

    let mut cur = Some(path);
    while let Some(p) = cur {
        if p.exists() {
            let Ok(cpath) = CString::new(p.as_os_str().as_bytes()) else {
                return false;
            };
            let mut st: libc::statfs = unsafe { std::mem::zeroed() };
            let rc = unsafe { libc::statfs(cpath.as_ptr(), &mut st) };
            return rc == 0 && (st.f_type as u32) == BTRFS_SUPER_MAGIC;
        }
        cur = p.parent();
    }
    false
}

#[cfg(not(target_os = "linux"))]
pub fn is_btrfs(_path: &Path) -> bool {
    false
}

/// Read the 16-byte btrfs filesystem UUID (`fsid`) via `BTRFS_IOC_FS_INFO`.
///
/// Unlike `statfs.f_fsid` (into which the Linux btrfs driver XORs each subvolume's
/// `root_id`, causing two subvolumes on the *same* btrfs filesystem to report different
/// `statfs.f_fsid` values), `BTRFS_IOC_FS_INFO.fsid` is identical for every subvolume
/// on the same btrfs filesystem and distinct across separate btrfs filesystems.
#[cfg(target_os = "linux")]
fn btrfs_fs_uuid(path: &Path) -> Option<[u8; 16]> {
    use std::os::unix::io::AsRawFd;

    // `_IOR(0x94, 31, struct btrfs_ioctl_fs_info_args)` (struct size = 1024 bytes).
    const BTRFS_IOC_FS_INFO: libc::Ioctl = 0x8400_941f_u32 as libc::Ioctl;

    let mut cur = Some(path);
    while let Some(p) = cur {
        if p.exists() {
            if !is_btrfs(p) {
                return None;
            }
            let file = fs::File::open(p).ok()?;
            let mut buf = [0u8; 1024];
            let rc = unsafe { libc::ioctl(file.as_raw_fd(), BTRFS_IOC_FS_INFO, buf.as_mut_ptr()) };
            if rc != 0 {
                return None;
            }
            let mut fsid = [0u8; 16];
            // `struct btrfs_ioctl_fs_info_args`: max_id (u64, 0..8), num_devices (u64, 8..16),
            // fsid ([u8; 16], 16..32).
            fsid.copy_from_slice(&buf[16..32]);
            return Some(fsid);
        }
        cur = p.parent();
    }
    None
}

/// Check whether `a` and `b` reside on the *same* btrfs filesystem (matching `BTRFS_SUPER_MAGIC`
/// and `BTRFS_IOC_FS_INFO.fsid`).
#[cfg(target_os = "linux")]
pub fn same_btrfs_fs(a: &Path, b: &Path) -> bool {
    match (btrfs_fs_uuid(a), btrfs_fs_uuid(b)) {
        (Some(fa), Some(fb)) => fa == fb,
        _ => false,
    }
}

#[cfg(not(target_os = "linux"))]
pub fn same_btrfs_fs(_a: &Path, _b: &Path) -> bool {
    false
}

/// Conservative source-only eligibility gate.
///
/// Any dependency-bearing project (JS/Python/Rust manifests or installed trees,
/// submodules, setup commands, services, synced local config/secrets, env templates,
/// writable deps, or artifact overlays) takes the existing native skeleton path unchanged.
pub fn is_source_only_eligible(repo_root: &Path, view: &VirtualView<'_>, opts: &MountOpts) -> bool {
    // Explicit `vepo run --writable-deps` (or `writable_deps = true` in `vepo.toml`) sets
    // `writable_deps: true` with `install_diverged_deps: false`. Lease Slots (`vepo slot create`)
    // set both unconditionally even on source-only repos, so only reject explicit `--writable-deps`.
    if (opts.writable_deps && !opts.install_diverged_deps)
        || opts.setup_cmd.is_some()
        || !opts.services.is_empty()
        || !opts.sync_files.is_empty()
        || !opts.env_templates.is_empty()
        || opts.artifact_overlay_dir.is_some()
        || !discover_default_sync_files(repo_root).is_empty()
        || ["node_modules", ".venv", "venv", "Cargo.toml", ".gitmodules"]
            .iter()
            .any(|p| repo_root.join(p).exists())
        || view.read_file(".gitmodules").ok().flatten().is_some()
        || view.read_file("Cargo.toml").ok().flatten().is_some()
        || MacWarmSkeletonProjector::compute_dep_inputs_key_from_host_files(repo_root).is_some()
        || MacWarmSkeletonProjector::compute_dep_env_key_from_view(view).is_some()
        || view
            .touched_paths()
            .iter()
            .any(|p| p.ends_with("package.json") || p.ends_with("Cargo.toml") || p == ".gitmodules")
    {
        return false;
    }

    // Reject repos with nested dependency trees or build output dirs (bounded depth-3 walk,
    // skipping `.git` and `.vepo` so large source-only repos stay <2 ms).
    let has_nested_dep_or_dist = walkdir::WalkDir::new(repo_root)
        .max_depth(3)
        .into_iter()
        .filter_entry(|e| {
            e.depth() == 0 || !matches!(e.file_name().to_str(), Some(".git" | ".vepo"))
        })
        .filter_map(Result::ok)
        .any(|e| {
            if e.depth() == 0 {
                return false;
            }
            match e.file_name().to_str() {
                Some("package.json" | "Cargo.toml") => true,
                Some("node_modules" | "dist") => e.file_type().is_dir(),
                _ => false,
            }
        });
    !has_nested_dep_or_dist
}

/// Resolve the 40-hex Git tree OID for `commit_oid`, using in-process `gix` first and
/// falling back to `git rev-parse <commit>^{tree}`.
pub fn resolve_tree_oid(repo_root: &Path, commit_oid: &str) -> Option<String> {
    if !is_full_git_oid(commit_oid) {
        return None;
    }
    if let Some(tree) = vepo_direct::resolve_commit_tree_oid(repo_root, commit_oid) {
        if is_full_git_oid(&tree) {
            return Some(tree);
        }
    }
    let out = Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["rev-parse", "--verify", &format!("{commit_oid}^{{tree}}")])
        .output()
        .ok()?;
    if !out.status.success() {
        return None;
    }
    let tree = String::from_utf8_lossy(&out.stdout).trim().to_string();
    is_full_git_oid(&tree).then_some(tree)
}

/// Return true if `seed_dir` is a complete, ready seed for `tree_oid`.
pub fn is_valid_seed(seed_dir: &Path, tree_oid: &str) -> bool {
    if !seed_dir.is_dir() {
        return false;
    }
    let ready = fs::read_to_string(seed_dir.join(SEED_READY_MARKER))
        .map(|s| s.trim() == tree_oid)
        .unwrap_or(false);
    ready && seed_dir.join(SEED_INDEX_FILE).is_file()
}

/// Report returned by [`build_seed`].
#[derive(Debug, Clone)]
pub struct SeedBuildReport {
    pub tree_oid: String,
    pub path: PathBuf,
    pub reused: bool,
    pub total_ms: u128,
    pub checkout_ms: u128,
    pub settle_ms: u128,
    pub refresh_ms: u128,
}

#[cfg(target_os = "linux")]
fn try_btrfs_subvolume_delete(path: &Path) -> bool {
    // `btrfs` resolves symlinks: never clear `ro` on, or delete, whatever a link points at.
    if !fs::symlink_metadata(path).is_ok_and(|m| m.file_type().is_dir()) {
        return false;
    }
    let _ = Command::new("btrfs")
        .args(["property", "set", "-ts"])
        .arg(path)
        .args(["ro", "false"])
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .status();
    Command::new("btrfs")
        .args(["subvolume", "delete"])
        .arg(path)
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .status()
        .map(|s| s.success())
        .unwrap_or(false)
}

/// Remove a btrfs subvolume (read-only or writable).
///
/// Clears the read-only property if set, tries O(1) `btrfs subvolume delete` first
/// (fast when `user_subvol_rm_allowed` is enabled or running privileged), and falls
/// back to parallel unlinking (`remove_dir_all_par`), which works unprivileged on
/// Linux kernels >= 4.18 when `user_subvol_rm_allowed` is not mounted.
pub fn remove_subvolume(path: &Path) -> std::io::Result<()> {
    match path.symlink_metadata() {
        Err(_) => return Ok(()),
        // Remove a link as a link; never delete through it.
        Ok(m) if m.file_type().is_symlink() => return fs::remove_file(path),
        Ok(_) => {}
    }
    #[cfg(target_os = "linux")]
    if try_btrfs_subvolume_delete(path) {
        return Ok(());
    }
    remove_dir_all_par(path)
}

/// Delete a directory that was already renamed aside (`.trash-*`), without blocking the caller
/// and without depending on the caller staying alive.
///
/// An in-process thread dies with the process (a one-shot `vepo run`, or a lease daemon that
/// exits right after `vepo slot remove`), leaving a half-deleted `.trash-*` copy of a whole
/// Slot in the pool. A detached `rm -rf --one-file-system` outlives the process while refusing
/// to cross mount points inside the old Slot; the thread only reaps it so a long-lived daemon
/// collects no zombies. Unprivileged `rm -rf` also removes the emptied subvolume root (`rmdir`
/// of an empty subvolume, Linux >= 4.18). If `rm` cannot be spawned, delete synchronously rather
/// than risk the leak.
#[cfg(target_os = "linux")]
fn reclaim_detached(trash: PathBuf) {
    let spawned = Command::new("rm")
        .arg("-rf")
        .arg("--one-file-system")
        .arg(&trash)
        .stdin(std::process::Stdio::null())
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .spawn();
    match spawned {
        Ok(mut child) => {
            std::thread::spawn(move || {
                let _ = child.wait();
            });
        }
        Err(_) => {
            let _ = remove_subvolume(&trash);
        }
    }
}

#[cfg(target_os = "linux")]
fn flock_exclusive_blocking(file: &fs::File) -> std::io::Result<()> {
    use std::os::unix::io::AsRawFd;
    loop {
        let rc = unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX) };
        if rc == 0 {
            return Ok(());
        }
        let err = std::io::Error::last_os_error();
        if err.kind() != std::io::ErrorKind::Interrupted {
            return Err(err);
        }
    }
}

/// Sweep orphaned `.staging-<tree12>-<pid>-<nanos>` directories whose creator PID is dead.
#[cfg(target_os = "linux")]
fn sweep_stale_staging_dirs(seeds_root: &Path) {
    let Ok(rd) = fs::read_dir(seeds_root) else {
        return;
    };
    for entry in rd.flatten() {
        let name = entry.file_name();
        let Some(name_str) = name.to_str() else {
            continue;
        };
        if !name_str.starts_with(".staging-") {
            continue;
        }
        let parts: Vec<&str> = name_str.split('-').collect();
        // Format: .staging-<tree12>-<pid>-<nanos>
        let Some(pid) = parts.get(2).and_then(|s| s.parse::<libc::pid_t>().ok()) else {
            continue;
        };
        if pid <= 0 {
            continue;
        }
        let rc = unsafe { libc::kill(pid, 0) };
        if rc != 0 && std::io::Error::last_os_error().raw_os_error() == Some(libc::ESRCH) {
            let _ = remove_subvolume(&entry.path());
        }
    }
}

/// Build (or reuse) a read-only btrfs seed subvolume for the Git tree of `base_oid`.
///
/// The seed is keyed strictly by Git tree OID (never commit OID). Building populates a
/// staging subvolume via `git read-tree --reset -u <tree_oid>` with a private index,
/// lets file timestamps settle so Git will not rehash racy entries, refreshes the index,
/// marks the subvolume read-only, and renames it atomically into place.
#[cfg(target_os = "linux")]
pub fn build_seed(repo_root: &Path, base_oid: &str) -> Result<SeedBuildReport, ProjectError> {
    let t_total = Instant::now();
    let repo_root = fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let tree_oid = resolve_tree_oid(&repo_root, base_oid).ok_or_else(|| {
        ProjectError::Backend(format!("failed to resolve Git tree OID for `{base_oid}`"))
    })?;
    let projector = MacWarmSkeletonProjector::new(&repo_root, base_oid);
    let seeds_root = seeds_root_for_pool(projector.pool_path());
    fs::create_dir_all(&seeds_root)?;
    if !is_btrfs(&seeds_root) {
        return Err(ProjectError::Backend(format!(
            "seed directory `{}` is not on a btrfs filesystem",
            seeds_root.display()
        )));
    }
    let seed_dir = seeds_root.join(&tree_oid);
    if is_valid_seed(&seed_dir, &tree_oid) {
        return Ok(SeedBuildReport {
            tree_oid,
            path: seed_dir,
            reused: true,
            total_ms: t_total.elapsed().as_millis(),
            checkout_ms: 0,
            settle_ms: 0,
            refresh_ms: 0,
        });
    }

    // Serialize concurrent `build_seed` calls for the same tree OID so they never
    // duplicate full checkouts, and safely recover from any prior crashed/corrupt seed.
    let lock_path = seeds_root.join(format!(".{tree_oid}.lock"));
    let _lock_file = fs::OpenOptions::new()
        .create(true)
        .read(true)
        .write(true)
        .truncate(false)
        .open(&lock_path)?;
    flock_exclusive_blocking(&_lock_file)?;

    if is_valid_seed(&seed_dir, &tree_oid) {
        return Ok(SeedBuildReport {
            tree_oid,
            path: seed_dir,
            reused: true,
            total_ms: t_total.elapsed().as_millis(),
            checkout_ms: 0,
            settle_ms: 0,
            refresh_ms: 0,
        });
    }
    sweep_stale_staging_dirs(&seeds_root);

    let (_, common_git) = resolve_git_dirs(&repo_root).ok_or_else(|| {
        ProjectError::Backend(format!(
            "failed to resolve Git directory for `{}`",
            repo_root.display()
        ))
    })?;

    let staging = seeds_root.join(format!(
        ".staging-{}-{}-{}",
        &tree_oid[..12],
        std::process::id(),
        now_nanos()
    ));
    let create_out = Command::new("btrfs")
        .args(["subvolume", "create"])
        .arg(&staging)
        .output()
        .map_err(|e| {
            ProjectError::Backend(format!("failed to run `btrfs subvolume create`: {e}"))
        })?;
    if !create_out.status.success() {
        return Err(ProjectError::Backend(format!(
            "`btrfs subvolume create` failed: {}",
            String::from_utf8_lossy(&create_out.stderr).trim()
        )));
    }

    let index_path = staging.join(SEED_INDEX_FILE);
    let build_res = (|| -> Result<(u128, u128, u128), ProjectError> {
        let t_checkout = Instant::now();
        let out = Command::new("git")
            .args(["-c", "core.sparseCheckout=false"])
            .arg("--git-dir")
            .arg(&common_git)
            .arg("--work-tree")
            .arg(&staging)
            .env("GIT_INDEX_FILE", &index_path)
            .args(["read-tree", "--reset", "-u", &tree_oid])
            .output()?;
        if !out.status.success() {
            return Err(ProjectError::Backend(format!(
                "`git read-tree --reset -u {tree_oid}` failed: {}",
                String::from_utf8_lossy(&out.stderr).trim()
            )));
        }
        let checkout_ms = t_checkout.elapsed().as_millis();

        // Let file timestamps settle past the 1-second racy-git boundary before
        // refreshing the index, so the index mtime is strictly newer than every
        // checked-out file and Git will not rehash on first `git status`.
        let t_settle = Instant::now();
        std::thread::sleep(Duration::from_millis(2100));
        let settle_ms = t_settle.elapsed().as_millis();

        let t_refresh = Instant::now();
        let refresh = Command::new("git")
            .args(["-c", "core.sparseCheckout=false"])
            .arg("--git-dir")
            .arg(&common_git)
            .arg("--work-tree")
            .arg(&staging)
            .env("GIT_INDEX_FILE", &index_path)
            .args(["update-index", "-q", "--refresh"])
            .output()?;
        if !refresh.status.success() {
            return Err(ProjectError::Backend(format!(
                "`git update-index --refresh` failed: {}",
                String::from_utf8_lossy(&refresh.stderr).trim()
            )));
        }
        let refresh_ms = t_refresh.elapsed().as_millis();

        fs::write(staging.join(SEED_READY_MARKER), format!("{tree_oid}\n"))?;

        // Lock the seed read-only so no Slot or user can accidentally mutate it.
        let ro_out = Command::new("btrfs")
            .args(["property", "set", "-ts"])
            .arg(&staging)
            .args(["ro", "true"])
            .output()?;
        if !ro_out.status.success() {
            return Err(ProjectError::Backend(format!(
                "`btrfs property set ro true` failed: {}",
                String::from_utf8_lossy(&ro_out.stderr).trim()
            )));
        }
        Ok((checkout_ms, settle_ms, refresh_ms))
    })();

    let (checkout_ms, settle_ms, refresh_ms) = match build_res {
        Ok(times) => times,
        Err(err) => {
            let _ = remove_subvolume(&staging);
            return Err(err);
        }
    };

    // If a corrupt/incomplete `seed_dir` exists at the destination, move it aside
    // atomically and remove it before publishing `staging`.
    if (seed_dir.exists() || seed_dir.symlink_metadata().is_ok())
        && !is_valid_seed(&seed_dir, &tree_oid)
    {
        let removing_tmp = seeds_root.join(format!(
            ".removing-{}-{}-{}",
            &tree_oid[..12],
            std::process::id(),
            now_nanos()
        ));
        if fs::rename(&seed_dir, &removing_tmp).is_ok() {
            let _ = remove_subvolume(&removing_tmp);
        } else {
            let _ = remove_subvolume(&seed_dir);
        }
    }

    if let Err(err) = fs::rename(&staging, &seed_dir) {
        let _ = remove_subvolume(&staging);
        if is_valid_seed(&seed_dir, &tree_oid) {
            return Ok(SeedBuildReport {
                tree_oid,
                path: seed_dir,
                reused: true,
                total_ms: t_total.elapsed().as_millis(),
                checkout_ms,
                settle_ms,
                refresh_ms,
            });
        }
        return Err(ProjectError::Io(err));
    }

    Ok(SeedBuildReport {
        tree_oid,
        path: seed_dir,
        reused: false,
        total_ms: t_total.elapsed().as_millis(),
        checkout_ms,
        settle_ms,
        refresh_ms,
    })
}

#[cfg(not(target_os = "linux"))]
pub fn build_seed(_repo_root: &Path, _base_oid: &str) -> Result<SeedBuildReport, ProjectError> {
    Err(ProjectError::Backend(
        "btrfs snapshot seeds are only supported on Linux".into(),
    ))
}

/// Remove the btrfs seed for `base_oid`'s tree, if present. Returns `Ok(true)` if removed.
pub fn remove_seed(repo_root: &Path, base_oid: &str) -> Result<(String, bool), ProjectError> {
    let repo_root = fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let tree_oid = resolve_tree_oid(&repo_root, base_oid).ok_or_else(|| {
        ProjectError::Backend(format!("failed to resolve Git tree OID for `{base_oid}`"))
    })?;
    let projector = MacWarmSkeletonProjector::new(&repo_root, base_oid);
    let seeds_root = seeds_root_for_pool(projector.pool_path());
    let seed_dir = seeds_root.join(&tree_oid);
    if !seed_dir.exists() && seed_dir.symlink_metadata().is_err() {
        return Ok((tree_oid, false));
    }
    // Atomically move the seed out of its canonical path before clearing `ro=false`
    // and deleting it, so concurrent `try_snapshot_seed` calls can never snapshot a
    // half-deleted or writable seed.
    let removing_tmp = seeds_root.join(format!(
        ".removing-{}-{}-{}",
        &tree_oid[..tree_oid.len().min(12)],
        std::process::id(),
        now_nanos()
    ));
    match fs::rename(&seed_dir, &removing_tmp) {
        Ok(()) => {
            remove_subvolume(&removing_tmp)?;
            Ok((tree_oid, true))
        }
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok((tree_oid, false)),
        Err(e) => Err(ProjectError::Io(e)),
    }
}

/// The valid seed for the tree of `base_oid`, if snapshots are enabled and the seed is on the
/// pool's btrfs filesystem. Returns the tree OID and the seed directory.
#[cfg(target_os = "linux")]
fn usable_seed(repo_root: &Path, pool_root: &Path, base_oid: &str) -> Option<(String, PathBuf)> {
    if !is_enabled() {
        return None;
    }
    let tree_oid = resolve_tree_oid(repo_root, base_oid)?;
    let seed_dir = seeds_root_for_pool(pool_root).join(&tree_oid);
    (is_valid_seed(&seed_dir, &tree_oid) && same_btrfs_fs(pool_root, &seed_dir))
        .then_some((tree_oid, seed_dir))
}

/// `btrfs subvolume snapshot <seed_dir> <dest>`. `dest` must not exist. Leaves nothing at
/// `dest` on failure.
#[cfg(target_os = "linux")]
fn snapshot_subvolume(seed_dir: &Path, dest: &Path) -> bool {
    let t_snap = Instant::now();
    let snap_out = Command::new("btrfs")
        .args(["subvolume", "snapshot"])
        .arg(seed_dir)
        .arg(dest)
        .output();
    crate::trace_slot_phase("btrfs_snapshot", t_snap);
    match snap_out {
        Ok(out) if out.status.success() => true,
        Ok(_) => {
            let _ = remove_subvolume(dest);
            false
        }
        Err(_) => false,
    }
}

/// Create the vacant `slot_dir` of a fresh lease as a writable snapshot of the seed for the
/// tree of `base_oid`.
///
/// Returns false, leaving no `slot_dir`, when snapshots are off, no valid seed shares the
/// pool's btrfs filesystem, or the snapshot fails: the caller then builds the Slot file by
/// file. On success the snapshot holds the base tree plus [`SEED_INDEX_FILE`] and
/// [`SEED_READY_MARKER`] and has no `.git`: the caller creates the Slot's own Git directory,
/// adopts the index and applies the Delta.
#[cfg(target_os = "linux")]
pub(crate) fn snapshot_seed_for_lease(
    repo_root: &Path,
    pool_root: &Path,
    slot_dir: &Path,
    base_oid: &str,
) -> bool {
    if slot_dir.symlink_metadata().is_ok() {
        return false;
    }
    usable_seed(repo_root, pool_root, base_oid)
        .is_some_and(|(_, seed_dir)| snapshot_subvolume(&seed_dir, slot_dir))
}

#[cfg(not(target_os = "linux"))]
pub(crate) fn snapshot_seed_for_lease(
    _repo_root: &Path,
    _pool_root: &Path,
    _slot_dir: &Path,
    _base_oid: &str,
) -> bool {
    false
}

/// Attempt to materialize `slot_dir` by snapshotting a matching btrfs tree seed.
///
/// Returns `Ok(true)` if the Slot was created from a btrfs snapshot and its Git state
/// is ready at `base_oid`. Returns `Ok(false)` when no valid seed exists or the pool/seed
/// do not share the same btrfs filesystem (caller falls through to the existing native path
/// unchanged).
#[cfg(target_os = "linux")]
pub(crate) fn try_snapshot_seed(
    repo_root: &Path,
    pool_root: &Path,
    slot_dir: &Path,
    base_oid: &str,
) -> Result<bool, ProjectError> {
    let Some((tree_oid, seed_dir)) = usable_seed(repo_root, pool_root, base_oid) else {
        return Ok(false);
    };
    let Some((host_git_dir, common_git)) = resolve_git_dirs(repo_root) else {
        return Ok(false);
    };

    // Clear any stale/dirty existing slot directory so `btrfs subvolume snapshot` gets a
    // non-existent destination path. Try O(1) `btrfs subvolume delete` first if it is a
    // btrfs subvolume (needs privilege or `user_subvol_rm_allowed`); otherwise rename aside
    // in O(1) and reclaim it off the critical path.
    if slot_dir.exists() || slot_dir.symlink_metadata().is_ok() {
        let deleted_inline =
            slot_dir.join(SLOT_BTRFS_MARKER).is_file() && try_btrfs_subvolume_delete(slot_dir);
        if !deleted_inline {
            let trash = pool_root.join(format!(".trash-{}-{}", std::process::id(), now_nanos()));
            if fs::rename(slot_dir, &trash).is_ok() {
                reclaim_detached(trash);
            } else {
                remove_subvolume(slot_dir)?;
            }
        }
    }

    if !snapshot_subvolume(&seed_dir, slot_dir) {
        return Ok(false);
    }

    let t_git = Instant::now();
    let setup_res = (|| -> Result<(), ProjectError> {
        let slot_git = slot_dir.join(".git");
        fs::create_dir_all(&slot_git)?;
        for item in ["objects", "packed-refs", "hooks"] {
            let src_i = common_git.join(item);
            if src_i.exists() {
                std::os::unix::fs::symlink(&src_i, slot_git.join(item))?;
            }
        }
        // Write a slot-local `.git/config` that includes `common_git/config` and sets
        // `core.checkStat = minimal` so prebuilt seed index entries do not trigger a 100%
        // rehash on Git builds compiled with `USE_STDEV` when the snapshot's `st_dev`
        // differs from the staging subvolume's `st_dev`.
        let mut slot_config = String::new();
        let common_config = common_git.join("config");
        if common_config.exists() {
            slot_config.push_str("[include]\n\tpath = ");
            slot_config.push_str(&format_git_config_string(&common_config.to_string_lossy()));
            slot_config.push('\n');
        }
        slot_config.push_str("[core]\n\tcheckStat = minimal\n");
        fs::write(slot_git.join("config"), slot_config)?;

        ensure_slot_git_info_excludes(&slot_git, &common_git);

        let host_head_matches = current_git_head_oid(repo_root).as_deref() == Some(base_oid);
        let head_content = if host_head_matches {
            fs::read_to_string(host_git_dir.join("HEAD"))
                .unwrap_or_else(|_| format!("{base_oid}\n"))
        } else {
            format!("{base_oid}\n")
        };
        freeze_slot_git_head(&slot_git, &common_git, &head_content, base_oid);

        // Move the prebuilt, settled index from the snapshot into `.git/index` in O(1),
        // preserving its mtime so Git does not rehash any unmodified file.
        let snap_index = slot_dir.join(SEED_INDEX_FILE);
        fs::rename(&snap_index, slot_git.join("index"))?;
        let _ = fs::remove_file(slot_dir.join(SEED_READY_MARKER));

        fs::write(slot_dir.join(SLOT_BTRFS_MARKER), format!("{tree_oid}\n"))?;
        fs::write(slot_dir.join(".vepo-skeleton-ready"), base_oid.as_bytes())?;
        Ok(())
    })();
    crate::trace_slot_phase("btrfs_git_setup", t_git);

    if let Err(err) = setup_res {
        let _ = remove_subvolume(slot_dir);
        return Err(err);
    }

    Ok(true)
}

#[cfg(not(target_os = "linux"))]
pub(crate) fn try_snapshot_seed(
    _repo_root: &Path,
    _pool_root: &Path,
    _slot_dir: &Path,
    _base_oid: &str,
) -> Result<bool, ProjectError> {
    Ok(false)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn seeds_root_defaults_beside_pool() {
        let pool = PathBuf::from("/work/skeletons/linux");
        if std::env::var_os(ENV_SEED_DIR).is_none() {
            assert_eq!(
                seeds_root_for_pool(&pool),
                PathBuf::from("/work/skeletons/.btrfs-seeds")
            );
        }
    }

    #[test]
    fn is_valid_seed_requires_matching_tree_oid_and_index() {
        let td = tempfile::tempdir().unwrap();
        let tree_oid = "a".repeat(40);
        assert!(!is_valid_seed(td.path(), &tree_oid));
        fs::write(td.path().join(SEED_READY_MARKER), format!("{tree_oid}\n")).unwrap();
        assert!(!is_valid_seed(td.path(), &tree_oid));
        fs::write(td.path().join(SEED_INDEX_FILE), b"DIRC").unwrap();
        assert!(is_valid_seed(td.path(), &tree_oid));
        assert!(!is_valid_seed(td.path(), &"b".repeat(40)));
    }

    #[cfg(unix)]
    #[test]
    fn remove_subvolume_removes_a_symlink_as_a_link() {
        let td = tempfile::tempdir().unwrap();
        let target = td.path().join("target");
        fs::create_dir_all(target.join("sub")).unwrap();
        fs::write(target.join("sub/keep.txt"), "keep").unwrap();
        let link = td.path().join(".trash-1-1");
        std::os::unix::fs::symlink(&target, &link).unwrap();
        remove_subvolume(&link).unwrap();
        assert!(link.symlink_metadata().is_err());
        assert!(target.join("sub/keep.txt").is_file());

        let link2 = td.path().join("link2");
        std::os::unix::fs::symlink(&target, &link2).unwrap();
        crate::mac_skeleton::remove_dir_all_par(&link2).unwrap();
        assert!(link2.symlink_metadata().is_err());
        assert!(target.join("sub/keep.txt").is_file());
    }

    #[test]
    fn format_git_config_string_escapes_quotes_and_backslashes() {
        assert_eq!(
            format_git_config_string("/work/my repo/.git/config"),
            "\"/work/my repo/.git/config\""
        );
        assert_eq!(
            format_git_config_string(r#"/tmp/a"b\c"#),
            r#""/tmp/a\"b\\c""#
        );
    }
}

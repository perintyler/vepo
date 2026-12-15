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
const BTRFS_SUPER_MAGIC: i64 = 0x9123_683e;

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
            return rc == 0 && (st.f_type as i64) == BTRFS_SUPER_MAGIC;
        }
        cur = p.parent();
    }
    false
}

#[cfg(not(target_os = "linux"))]
pub fn is_btrfs(_path: &Path) -> bool {
    false
}

/// Conservative source-only eligibility gate.
///
/// Any dependency-bearing project (JS/Python/Rust manifests or installed trees,
/// submodules, setup commands, services, synced local config/secrets, env templates,
/// or artifact overlays) takes the existing native skeleton path unchanged.
pub fn is_source_only_eligible(repo_root: &Path, view: &VirtualView<'_>, opts: &MountOpts) -> bool {
    if opts.setup_cmd.is_some()
        || !opts.services.is_empty()
        || !opts.sync_files.is_empty()
        || !opts.env_templates.is_empty()
        || opts.artifact_overlay_dir.is_some()
        || !discover_default_sync_files(repo_root).is_empty()
        || ["node_modules", ".venv", "venv", "Cargo.toml", ".gitmodules"]
            .iter()
            .any(|p| repo_root.join(p).exists())
        || MacWarmSkeletonProjector::compute_dep_inputs_key_from_host_files(repo_root).is_some()
        || MacWarmSkeletonProjector::compute_dep_env_key_from_view(view).is_some()
        || view
            .touched_paths()
            .iter()
            .any(|p| p.ends_with("package.json"))
    {
        return false;
    }
    true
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

/// Remove a btrfs subvolume (read-only or writable).
///
/// Clears the read-only property if set, tries O(1) `btrfs subvolume delete` first
/// (fast when `user_subvol_rm_allowed` is enabled or running privileged), and falls
/// back to parallel unlinking (`remove_dir_all_par`), which works unprivileged on
/// Linux kernels >= 4.18 when `user_subvol_rm_allowed` is not mounted.
pub fn remove_subvolume(path: &Path) -> std::io::Result<()> {
    if !path.exists() && path.symlink_metadata().is_err() {
        return Ok(());
    }
    #[cfg(target_os = "linux")]
    {
        let _ = Command::new("btrfs")
            .args(["property", "set", "-ts"])
            .arg(path)
            .args(["ro", "false"])
            .stdout(std::process::Stdio::null())
            .stderr(std::process::Stdio::null())
            .status();
        let deleted = Command::new("btrfs")
            .args(["subvolume", "delete"])
            .arg(path)
            .stdout(std::process::Stdio::null())
            .stderr(std::process::Stdio::null())
            .status()
            .map(|s| s.success())
            .unwrap_or(false);
        if deleted {
            return Ok(());
        }
    }
    remove_dir_all_par(path)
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

    let (_, common_git) = resolve_git_dirs(&repo_root).ok_or_else(|| {
        ProjectError::Backend(format!(
            "failed to resolve Git directory for `{}`",
            repo_root.display()
        ))
    })?;

    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let staging = seeds_root.join(format!(
        ".staging-{}-{}-{}",
        &tree_oid[..12],
        std::process::id(),
        nanos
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
    let seed_dir = seeds_root_for_pool(projector.pool_path()).join(&tree_oid);
    if !seed_dir.exists() {
        return Ok((tree_oid, false));
    }
    remove_subvolume(&seed_dir)?;
    Ok((tree_oid, true))
}

/// Attempt to materialize `slot_dir` by snapshotting a matching btrfs tree seed.
///
/// Returns `Ok(true)` if the Slot was created from a btrfs snapshot and its Git state
/// is ready at `base_oid`. Returns `Ok(false)` when no valid seed exists or the pool/seed
/// is not on btrfs (caller falls through to the existing native path unchanged).
#[cfg(target_os = "linux")]
pub(crate) fn try_snapshot_seed(
    repo_root: &Path,
    pool_root: &Path,
    slot_dir: &Path,
    base_oid: &str,
) -> Result<bool, ProjectError> {
    if !is_enabled() {
        return Ok(false);
    }
    let Some(tree_oid) = resolve_tree_oid(repo_root, base_oid) else {
        return Ok(false);
    };
    let seed_dir = seeds_root_for_pool(pool_root).join(&tree_oid);
    if !is_valid_seed(&seed_dir, &tree_oid) {
        return Ok(false);
    }
    if !is_btrfs(pool_root) || !is_btrfs(&seed_dir) {
        return Ok(false);
    }
    let Some((host_git_dir, common_git)) = resolve_git_dirs(repo_root) else {
        return Ok(false);
    };

    // Move any stale/dirty existing slot directory out of the way in O(1) so
    // `btrfs subvolume snapshot` gets a non-existent destination path.
    if slot_dir.exists() || slot_dir.symlink_metadata().is_ok() {
        let nanos = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0);
        let trash = pool_root.join(format!(".trash-{}-{}", std::process::id(), nanos));
        if fs::rename(slot_dir, &trash).is_ok() {
            let spawned = Command::new("rm")
                .arg("-rf")
                .arg(&trash)
                .stdin(std::process::Stdio::null())
                .stdout(std::process::Stdio::null())
                .stderr(std::process::Stdio::null())
                .spawn()
                .is_ok();
            if !spawned {
                let _ = remove_subvolume(&trash);
            }
        } else {
            remove_subvolume(slot_dir)?;
        }
    }

    let t_snap = Instant::now();
    let snap_out = Command::new("btrfs")
        .args(["subvolume", "snapshot"])
        .arg(&seed_dir)
        .arg(slot_dir)
        .output();
    crate::trace_slot_phase("btrfs_snapshot", t_snap);
    let Ok(snap_out) = snap_out else {
        return Ok(false);
    };
    if !snap_out.status.success() {
        let _ = remove_subvolume(slot_dir);
        return Ok(false);
    }

    let t_git = Instant::now();
    let setup_res = (|| -> Result<(), ProjectError> {
        let slot_git = slot_dir.join(".git");
        fs::create_dir_all(&slot_git)?;
        for item in ["objects", "packed-refs", "config", "hooks"] {
            let src_i = common_git.join(item);
            if src_i.exists() {
                std::os::unix::fs::symlink(&src_i, slot_git.join(item))?;
            }
        }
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
}

//! Age- and size-based pruning of vepo's machine-wide caches under `~/.cache/vepo/`
//! (`cargo-target/<repo_hash8>/<child>` and `dep-envs/<repo_hash>/<dep_key>`), plus the
//! allow-list helpers used when sweeping Slot pool directories.
//!
//! Safety rules (see `docs/` "Cache pruning"):
//! - Only children of hex-named repo directories below the two cache roots are ever removed.
//!   Nothing else under `~/.cache/vepo/` and nothing in a Slot pool is touched here.
//! - An entry is *live* (never removed) when its Slot is leased (`slot-N.lock` flock held in the
//!   owning pool), when a `.cargo-lock` inside it is flock-held, or when it is listed in
//!   `PruneOptions::protected`.
//! - Entries whose repository cannot be resolved from a `.vepo-repo-root` marker in a pool
//!   (throwaway repos, deleted pools) cannot be proven idle per Slot, so the size cap only
//!   removes them once they have been unused for a day ([`UNKNOWN_REPO_MIN_IDLE`]).
//!
//! Sizes are disk blocks (`st_blocks * 512`, hard links counted once), so sparse files are not
//! overcounted. APFS `clonefile`'d data shares blocks but is still counted at its apparent size.

use std::collections::{HashMap, HashSet};
use std::fs;
use std::io;
use std::path::{Path, PathBuf};
use std::time::{Duration, SystemTime};

pub const DEFAULT_MAX_GB: f64 = 10.0;
pub const DEFAULT_MAX_AGE_DAYS: f64 = 7.0;
/// Entries touched more recently than this are never removed by the size cap.
pub const MIN_IDLE_FOR_SIZE_CAP: Duration = Duration::from_secs(3600);
/// Minimum time between automatic runs.
pub const AUTO_INTERVAL: Duration = Duration::from_secs(24 * 3600);
/// How long an entry of an unresolvable repo must be unused before the size cap may remove it.
pub const UNKNOWN_REPO_MIN_IDLE: Duration = Duration::from_secs(24 * 60 * 60);
const LOCK_FILE: &str = ".prune.lock";
const AUTO_STAMP_FILE: &str = ".last-auto-prune";
const TRASH_PREFIX: &str = ".vepo-prune-";
const STAMP_SUFFIX: &str = ".last-used";

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct CachePolicy {
    pub max_bytes: u64,
    pub max_age: Duration,
    /// Entries used more recently than this are skipped by the size cap.
    pub min_idle: Duration,
}

impl Default for CachePolicy {
    fn default() -> Self {
        Self::from_limits(DEFAULT_MAX_GB, DEFAULT_MAX_AGE_DAYS)
    }
}

impl CachePolicy {
    pub fn from_limits(max_gb: f64, max_age_days: f64) -> Self {
        let gb = if max_gb.is_finite() && max_gb >= 0.0 {
            max_gb
        } else {
            DEFAULT_MAX_GB
        };
        let days = if max_age_days.is_finite() && max_age_days >= 0.0 {
            max_age_days
        } else {
            DEFAULT_MAX_AGE_DAYS
        };
        Self {
            max_bytes: (gb * 1024.0 * 1024.0 * 1024.0) as u64,
            max_age: Duration::from_secs_f64(days * 86400.0),
            min_idle: MIN_IDLE_FOR_SIZE_CAP,
        }
    }

    /// Resolve the policy: defaults, then `[cache]` from `vepo.toml`, then `VEPO_CACHE_MAX_GB` /
    /// `VEPO_CACHE_MAX_AGE_DAYS`. `env` is injectable for tests.
    pub fn resolve(
        cfg_max_gb: Option<f64>,
        cfg_max_age_days: Option<f64>,
        env: &dyn Fn(&str) -> Option<String>,
    ) -> Self {
        let parse = |k: &str| env(k).and_then(|v| v.trim().parse::<f64>().ok());
        Self::from_limits(
            parse("VEPO_CACHE_MAX_GB")
                .or(cfg_max_gb)
                .unwrap_or(DEFAULT_MAX_GB),
            parse("VEPO_CACHE_MAX_AGE_DAYS")
                .or(cfg_max_age_days)
                .unwrap_or(DEFAULT_MAX_AGE_DAYS),
        )
    }

    /// Remove every non-live entry (explicit `vepo gc --all-caches`).
    pub fn wipe_all() -> Self {
        Self {
            max_bytes: 0,
            max_age: Duration::ZERO,
            min_idle: Duration::ZERO,
        }
    }
}

/// `VEPO_CACHE_AUTO_PRUNE=0` (or `false`/`off`/`no`) disables the automatic run.
pub fn auto_prune_enabled(env: &dyn Fn(&str) -> Option<String>) -> bool {
    !matches!(
        env("VEPO_CACHE_AUTO_PRUNE")
            .map(|v| v.trim().to_ascii_lowercase())
            .as_deref(),
        Some("0" | "false" | "off" | "no")
    )
}

pub struct PruneOptions {
    /// `~/.cache/vepo`: holds the prune lock and the auto-run stamp.
    pub cache_root: PathBuf,
    /// Parent of the `<repo_hash8>/slot-N` dirs (`~/.cache/vepo/cargo-target`).
    pub cargo_target_root: PathBuf,
    /// Parent of the `<repo_hash>/<dep_key>` dirs (`$VEPO_DEP_CACHE_DIR` or `~/.cache/vepo/dep-envs`).
    pub dep_envs_root: PathBuf,
    /// Directories whose children are per-repo Slot pools (`~/.vepo`, `~/.cache/vepo/skeletons`).
    pub pool_bases: Vec<PathBuf>,
    pub policy: CachePolicy,
    pub now: SystemTime,
    pub dry_run: bool,
    /// Paths (e.g. the current `CARGO_TARGET_DIR`) that must not be removed, nor anything inside.
    pub protected: Vec<PathBuf>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum PruneReason {
    Age,
    SizeCap,
    Wipe,
    Leftover,
}

#[derive(Debug, Clone)]
pub struct PrunedEntry {
    pub path: PathBuf,
    pub bytes: u64,
    pub reason: PruneReason,
}

#[derive(Debug, Clone, Default)]
pub struct PruneReport {
    pub dry_run: bool,
    /// Another prune held the lock; nothing was done.
    pub locked: bool,
    pub removed: Vec<PrunedEntry>,
    pub bytes_freed: u64,
    pub skipped_live: Vec<PathBuf>,
    pub total_bytes_before: u64,
    pub total_bytes_after: u64,
}

// ---------------------------------------------------------------------------------------------
// default locations
// ---------------------------------------------------------------------------------------------

/// `~/.cache/vepo`: where vepo's machine-wide caches live. The writers (`vepo run` env setup,
/// `vepo slot create`) all derive their paths from this, so the pruner must too.
pub fn vepo_cache_home() -> PathBuf {
    std::env::var_os("HOME")
        .map(|h| PathBuf::from(h).join(".cache").join("vepo"))
        .unwrap_or_else(|| std::env::temp_dir().join("vepo-cache"))
}

/// Parent of the per-repo `CARGO_TARGET_DIR`s (`<this>/<repo_hash8>/slot-N`).
pub fn cargo_target_base() -> PathBuf {
    std::env::var_os("HOME")
        .map(|h| {
            PathBuf::from(h)
                .join(".cache")
                .join("vepo")
                .join("cargo-target")
        })
        .unwrap_or_else(|| std::env::temp_dir().join("vepo-cargo-target"))
}

/// Parent of the per-repo dependency caches (`<this>/<repo_hash>/<dep_key>`).
pub fn dep_envs_base() -> PathBuf {
    std::env::var_os("VEPO_DEP_CACHE_DIR")
        .map(PathBuf::from)
        .or_else(|| {
            std::env::var_os("HOME").map(|home| {
                PathBuf::from(home)
                    .join(".cache")
                    .join("vepo")
                    .join("dep-envs")
            })
        })
        .unwrap_or_else(|| std::env::temp_dir().join("vepo-dep-envs"))
}

/// `~/.cache/vepo` (same as [`vepo_cache_home`]); `VEPO_SKELETON_DIR` only moves the Slot pools.
pub fn default_cache_root() -> PathBuf {
    vepo_cache_home()
}

/// Directories that hold per-repo Slot pools: `$VEPO_SKELETON_DIR` when set, plus the default
/// `~/.vepo` and legacy `~/.cache/vepo/skeletons`. Pools are only read to detect live leases, so
/// looking at more of them is always the safe direction.
pub fn default_pool_bases() -> Vec<PathBuf> {
    let mut bases: Vec<PathBuf> = Vec::new();
    if let Some(dir) = std::env::var_os("VEPO_SKELETON_DIR") {
        bases.push(PathBuf::from(dir));
    }
    if let Some(home) = std::env::var_os("HOME") {
        let home = PathBuf::from(home);
        #[cfg(target_os = "macos")]
        bases.push(home.join(".vepo").join("slots.noindex"));
        bases.push(home.join(".vepo"));
        bases.push(home.join(".cache").join("vepo").join("skeletons"));
    } else {
        #[cfg(target_os = "macos")]
        bases.push(std::env::temp_dir().join("vepo-skeletons.noindex"));
        bases.push(std::env::temp_dir().join("vepo-skeletons"));
    }
    let mut seen = HashSet::new();
    bases.retain(|b| seen.insert(b.clone()));
    bases
}

/// Paths the prune must never remove: the current `CARGO_TARGET_DIR` (an empty value counts as
/// unset, like Cargo does).
pub fn protected_from_env() -> Vec<PathBuf> {
    protected_paths(std::env::var_os("CARGO_TARGET_DIR"))
}

fn protected_paths(cargo_target_dir: Option<std::ffi::OsString>) -> Vec<PathBuf> {
    cargo_target_dir
        .filter(|d| !d.is_empty())
        .map(|d| vec![PathBuf::from(d)])
        .unwrap_or_default()
}

/// `CARGO_TARGET_DIR` vepo hands to slot `slot_index` of `repo_root`.
pub fn cargo_target_slot_dir(repo_root: &Path, slot_index: usize) -> PathBuf {
    cargo_target_base()
        .join(crate::cargo_target::repo_hash8(repo_root))
        .join(format!("slot-{slot_index}"))
}

// ---------------------------------------------------------------------------------------------
// last-used stamps
// ---------------------------------------------------------------------------------------------

fn stamp_path(entry: &Path) -> Option<PathBuf> {
    let name = entry.file_name()?.to_string_lossy().to_string();
    Some(entry.parent()?.join(format!(".{name}{STAMP_SUFFIX}")))
}

/// Record that `entry` (a cargo-target slot dir or dep-env dir) was just handed to a command.
/// The stamp is a sibling file (`.<name>.last-used`) so the entry itself stays untouched (an
/// empty target dir must stay empty for seeding). Best effort; rewritten at most once a minute.
pub fn touch_last_used(entry: &Path) {
    let Some(stamp) = stamp_path(entry) else {
        return;
    };
    if let Ok(m) = fs::metadata(&stamp).and_then(|m| m.modified()) {
        if SystemTime::now()
            .duration_since(m)
            .map(|d| d < Duration::from_secs(60))
            .unwrap_or(true)
        {
            return;
        }
    }
    if let Ok(f) = fs::OpenOptions::new()
        .create(true)
        .write(true)
        .truncate(false)
        .open(&stamp)
    {
        let _ = f.set_modified(SystemTime::now());
    }
}

fn newest_mtime_shallow(dir: &Path) -> Option<SystemTime> {
    let mut newest = fs::metadata(dir).and_then(|m| m.modified()).ok();
    if let Ok(rd) = fs::read_dir(dir) {
        for e in rd.flatten() {
            if let Ok(m) = e.metadata().and_then(|m| m.modified()) {
                newest = Some(newest.map_or(m, |n| n.max(m)));
            }
        }
    }
    newest
}

/// Last-used time: the newer of the stamp and the newest mtime of the entry dir and its
/// immediate children (activity that never went through a stamp-touching path still counts).
pub fn last_used(entry: &Path) -> Option<SystemTime> {
    let stamp = stamp_path(entry).and_then(|s| fs::metadata(s).and_then(|m| m.modified()).ok());
    match (stamp, newest_mtime_shallow(entry)) {
        (Some(a), Some(b)) => Some(a.max(b)),
        (a, b) => a.or(b),
    }
}

// ---------------------------------------------------------------------------------------------
// size
// ---------------------------------------------------------------------------------------------

/// Disk usage of `dir` in bytes: allocated blocks, hard links counted once, symlinks not followed.
pub fn disk_usage(dir: &Path) -> u64 {
    let mut total = 0u64;
    let mut seen: HashSet<(u64, u64)> = HashSet::new();
    let mut stack = vec![dir.to_path_buf()];
    while let Some(cur) = stack.pop() {
        let Ok(rd) = fs::read_dir(&cur) else {
            continue;
        };
        for entry in rd.flatten() {
            let Ok(meta) = entry.path().symlink_metadata() else {
                continue;
            };
            let ft = meta.file_type();
            if ft.is_symlink() {
                continue;
            }
            if ft.is_dir() {
                stack.push(entry.path());
                continue;
            }
            #[cfg(unix)]
            {
                use std::os::unix::fs::MetadataExt;
                if meta.nlink() > 1 && !seen.insert((meta.dev(), meta.ino())) {
                    continue;
                }
                total = total.saturating_add(meta.blocks().saturating_mul(512));
            }
            #[cfg(not(unix))]
            {
                let _ = &mut seen;
                total = total.saturating_add(meta.len());
            }
        }
    }
    total
}

// ---------------------------------------------------------------------------------------------
// liveness
// ---------------------------------------------------------------------------------------------

#[cfg(unix)]
fn flock_held(path: &Path) -> bool {
    use std::os::unix::io::AsRawFd;
    let Ok(f) = fs::OpenOptions::new().read(true).open(path) else {
        return false;
    };
    let rc = unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) };
    if rc != 0 {
        return true;
    }
    unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_UN) };
    false
}

#[cfg(not(unix))]
fn flock_held(_path: &Path) -> bool {
    false
}

/// Lock files Cargo creates in a profile directory. A running build holds `.cargo-lock` shared
/// and the other two exclusive, so an exclusive probe on any of them detects it.
pub const CARGO_LOCK_FILES: [&str; 3] =
    [".cargo-lock", ".cargo-build-lock", ".cargo-artifact-lock"];

/// True if a cargo build is running in the target dir `dir`: one of Cargo's lock files is held
/// in `dir`, `dir/<profile>` or `dir/<triple>/<profile>`.
fn cargo_lock_held(dir: &Path) -> bool {
    fn held_at(dir: &Path, depth: usize) -> bool {
        if CARGO_LOCK_FILES.iter().any(|n| flock_held(&dir.join(n))) {
            return true;
        }
        if depth == 0 {
            return false;
        }
        let Ok(rd) = fs::read_dir(dir) else {
            return false;
        };
        rd.flatten().any(|e| {
            e.file_type().map(|t| t.is_dir()).unwrap_or(false) && held_at(&e.path(), depth - 1)
        })
    }
    held_at(dir, 2)
}

fn fnv_hash16(path: &str) -> String {
    let mut h: u64 = 0xcbf29ce484222325;
    for b in path.as_bytes() {
        h ^= *b as u64;
        h = h.wrapping_mul(0x100000001b3);
    }
    format!("{h:016x}")
}

/// Pools (per-repo Slot pool dirs with a `.vepo-repo-root` marker) keyed by the two repo hashes
/// used by the caches: blake3 first 8 hex (cargo-target) and FNV-1a 16 hex (dep-envs).
#[derive(Default)]
struct PoolIndex {
    by_hash8: HashMap<String, Vec<PathBuf>>,
    by_hash16: HashMap<String, Vec<PathBuf>>,
}

impl PoolIndex {
    fn build(bases: &[PathBuf]) -> Self {
        let mut idx = Self::default();
        for base in bases {
            let Ok(rd) = fs::read_dir(base) else { continue };
            for e in rd.flatten() {
                let pool = e.path();
                let Ok(raw) = fs::read_to_string(pool.join(".vepo-repo-root")) else {
                    continue;
                };
                let raw = raw.trim();
                if raw.is_empty() {
                    continue;
                }
                let root = PathBuf::from(raw);
                let canon = fs::canonicalize(&root).unwrap_or(root);
                let s = canon.to_string_lossy();
                let h8 = blake3::hash(s.as_bytes()).to_hex().to_string()[..8].to_string();
                idx.by_hash8.entry(h8).or_default().push(pool.clone());
                idx.by_hash16.entry(fnv_hash16(&s)).or_default().push(pool);
            }
        }
        idx
    }
}

fn is_hex(s: &str, len: usize) -> bool {
    s.len() == len && s.bytes().all(|b| b.is_ascii_hexdigit())
}

/// `slot-<digits>`
pub fn is_slot_dir_name(name: &str) -> bool {
    name.strip_prefix("slot-")
        .is_some_and(|n| !n.is_empty() && n.bytes().all(|b| b.is_ascii_digit()))
}

/// Legacy per-commit pool subdir (`<base12>`: 12 hex chars).
pub fn is_legacy_base_dir_name(name: &str) -> bool {
    is_hex(name, 12)
}

/// Names inside a repo Slot pool that vepo itself creates and may therefore delete.
pub fn is_vepo_owned_pool_child(name: &str) -> bool {
    if name == ".vepo-repo-root"
        || name == ".git-slots"
        || name.starts_with(".trash-")
        || is_legacy_base_dir_name(name)
    {
        return true;
    }
    let base = name.strip_suffix(".lock").unwrap_or(name);
    is_slot_dir_name(base)
}

#[cfg(target_os = "linux")]
fn linux_external_mount_point(path: &Path) -> Option<PathBuf> {
    use std::path::Component;
    if let Ok(rel) = path.strip_prefix("/mnt") {
        let mut comps = rel.components();
        if let Some(Component::Normal(vol)) = comps.next() {
            return Some(PathBuf::from("/mnt").join(vol));
        }
    }
    for prefix in ["/media", "/run/media"] {
        if let Ok(rel) = path.strip_prefix(prefix) {
            let mut comps = rel.components();
            if let (Some(Component::Normal(user)), Some(Component::Normal(vol))) =
                (comps.next(), comps.next())
            {
                return Some(PathBuf::from(prefix).join(user).join(vol));
            }
        }
    }
    None
}

#[cfg(target_os = "linux")]
fn is_mount_point_mounted(mount_point: &Path) -> bool {
    use std::os::unix::fs::MetadataExt;
    let Some(parent) = mount_point.parent() else {
        return false;
    };
    let (Ok(mp_meta), Ok(parent_meta)) = (fs::metadata(mount_point), fs::metadata(parent)) else {
        return false;
    };
    mp_meta.dev() != parent_meta.dev()
}

/// If `pool` has a valid `.vepo-repo-root` marker pointing to an absolute path that is
/// confirmed not to exist on disk, return that missing repository root path.
///
/// Returns `None` when:
/// - `.vepo-repo-root` is missing, unreadable, empty/whitespace-only, contains UTF-8 replacement
///   characters (`\u{FFFD}` from legacy lossy writes), or is not an absolute path (unknown origin);
/// - the recorded repository path still exists or its existence cannot be verified (e.g. EACCES);
/// - on macOS, the path lives under an unmounted `/Volumes/<vol>` mount point;
/// - on Linux, the path lives under an unmounted `/mnt/<vol>`, `/media/<user>/<vol>`, or
///   `/run/media/<user>/<vol>` mount point.
pub fn orphaned_pool_repo_root(pool: &Path) -> Option<PathBuf> {
    let raw = fs::read(pool.join(".vepo-repo-root")).ok()?;
    let mut bytes = raw.as_slice();
    while let Some(&last) = bytes.last() {
        if last == b'\n' || last == b'\r' {
            bytes = &bytes[..bytes.len() - 1];
        } else {
            break;
        }
    }
    if bytes.is_empty() || bytes.iter().all(|b| b.is_ascii_whitespace()) {
        return None;
    }
    // Reject markers containing U+FFFD (`\u{FFFD}` = EF BF BD) written by legacy lossy UTF-8 paths.
    if bytes.windows(3).any(|w| w == [0xEF, 0xBF, 0xBD]) {
        return None;
    }
    #[cfg(unix)]
    let repo_root = {
        use std::os::unix::ffi::OsStrExt;
        PathBuf::from(std::ffi::OsStr::from_bytes(bytes))
    };
    #[cfg(not(unix))]
    let repo_root = PathBuf::from(std::str::from_utf8(bytes).ok()?);
    if !repo_root.is_absolute() {
        return None;
    }
    #[cfg(target_os = "macos")]
    if let Ok(rel) = repo_root.strip_prefix("/Volumes") {
        if let Some(vol) = rel.components().next() {
            if !Path::new("/Volumes")
                .join(vol)
                .try_exists()
                .unwrap_or(false)
            {
                return None;
            }
        }
    }
    #[cfg(target_os = "linux")]
    if let Some(mp) = linux_external_mount_point(&repo_root) {
        if !is_mount_point_mounted(&mp) {
            return None;
        }
    }
    match repo_root.try_exists() {
        Ok(false) => Some(repo_root),
        Ok(true) | Err(_) => None,
    }
}

/// Keep idle Slot locks until the owning pool has been reclaimed.
pub struct PoolGuard(Vec<SlotGuard>);

/// Enumerated, lock-held snapshot of a pool ready for reclamation.
struct HeldPool {
    _guard: PoolGuard,
    owned_dirs: Vec<PathBuf>,
    owned_symlinks: Vec<PathBuf>,
    owned_locks: Vec<PathBuf>,
}

/// Legacy per-commit directories can hold staged changes just like current pools.
pub fn hold_legacy_pool(pool: &Path) -> Option<PoolGuard> {
    hold_pool(pool, false, false)
        .ok()
        .flatten()
        .map(|h| h._guard)
}

/// Non-creating lock probe: returns `true` if `path` is currently locked or cannot be probed
/// safely; returns `false` if `path` does not exist or is unlocked. Never creates `path`.
#[cfg(unix)]
fn lock_file_busy_no_create(path: &Path) -> bool {
    use std::os::unix::io::AsRawFd;
    let f = match fs::OpenOptions::new().read(true).open(path) {
        Ok(f) => f,
        Err(e) if e.kind() == io::ErrorKind::NotFound => return false,
        Err(_) => return true,
    };
    let rc = unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) };
    if rc != 0 {
        return true;
    }
    unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_UN) };
    false
}

#[cfg(not(unix))]
fn lock_file_busy_no_create(_path: &Path) -> bool {
    false
}

fn probe_pool_reclaimable(pool: &Path, include_legacy: bool, repo_gone: bool) -> io::Result<bool> {
    let mut slots = HashSet::new();
    for entry in fs::read_dir(pool)? {
        let entry = entry?;
        let name = entry.file_name().to_string_lossy().into_owned();
        if !entry.file_type()?.is_dir() {
            if let Some(slot_name) = name.strip_suffix(".lock") {
                if is_slot_dir_name(slot_name) {
                    slots.insert(slot_name.to_owned());
                }
            }
            continue;
        }
        if include_legacy && is_legacy_base_dir_name(&name) {
            if !probe_pool_reclaimable(&entry.path(), false, repo_gone)? {
                return Ok(false);
            }
        } else if is_slot_dir_name(&name) {
            slots.insert(name);
        } else if name == ".git-slots" {
            for child in fs::read_dir(entry.path())? {
                let name = child?.file_name().to_string_lossy().into_owned();
                if !is_slot_dir_name(&name) {
                    return Ok(false);
                }
                slots.insert(name);
            }
        }
    }
    for name in slots {
        if lock_file_busy_no_create(&pool.join(format!("{name}.lock"))) {
            return Ok(false);
        }
        let slot_path = pool.join(&name);
        let available = if repo_gone {
            crate::mac_skeleton::slot_available_for_orphaned_pool(&slot_path)
        } else {
            crate::mac_skeleton::slot_available(&slot_path)
        };
        if !available {
            return Ok(false);
        }
    }
    Ok(true)
}

/// True if `pool` belongs to a deleted repository and can currently be reclaimed (no locked,
/// dirty, quarantined, or unverified Slots). Never creates `.lock` files; used by `--dry-run`.
pub fn can_reclaim_orphaned_pool(pool: &Path) -> bool {
    orphaned_pool_repo_root(pool).is_some()
        && probe_pool_reclaimable(pool, true, true).unwrap_or(false)
}

fn hold_pool(pool: &Path, include_legacy: bool, repo_gone: bool) -> io::Result<Option<HeldPool>> {
    // Take the locks before removing any pool metadata. A kept Slot
    // must retain both its lock file and the marker identifying its repo.
    let mut guards = Vec::new();
    let mut slots = HashSet::new();
    let mut owned_dirs = Vec::new();
    let mut owned_symlinks = Vec::new();
    let mut owned_locks = Vec::new();
    for entry in fs::read_dir(pool)? {
        let entry = entry?;
        let name = entry.file_name().to_string_lossy().into_owned();
        let ft = entry.file_type()?;
        if !ft.is_dir() {
            if let Some(slot_name) = name.strip_suffix(".lock") {
                if is_slot_dir_name(slot_name) {
                    slots.insert(slot_name.to_owned());
                    owned_locks.push(entry.path());
                }
            } else if ft.is_symlink() && name.starts_with(".trash-") {
                owned_symlinks.push(entry.path());
            }
            continue;
        }
        if include_legacy && is_legacy_base_dir_name(&name) {
            let Some(nested) = hold_pool(&entry.path(), false, repo_gone)? else {
                return Ok(None);
            };
            guards.extend(nested._guard.0);
            owned_dirs.push(entry.path());
        } else if is_slot_dir_name(&name) {
            slots.insert(name);
            owned_dirs.push(entry.path());
        } else if name == ".git-slots" {
            // Private indexes can outlive their checkout directories.
            for child in fs::read_dir(entry.path())? {
                let name = child?.file_name().to_string_lossy().into_owned();
                if !is_slot_dir_name(&name) {
                    return Ok(None);
                }
                slots.insert(name);
            }
            owned_dirs.push(entry.path());
        } else if name.starts_with(".trash-") {
            owned_dirs.push(entry.path());
        }
    }
    for name in slots {
        let lock_path = pool.join(format!("{name}.lock"));
        let Some(lock) = try_hold(&lock_path) else {
            return Ok(None);
        };
        let slot_path = pool.join(&name);
        let available = if repo_gone {
            crate::mac_skeleton::slot_available_for_orphaned_pool(&slot_path)
        } else {
            crate::mac_skeleton::slot_available(&slot_path)
        };
        if !available {
            return Ok(None);
        }
        if !owned_locks.contains(&lock_path) {
            owned_locks.push(lock_path);
        }
        guards.push(lock);
    }
    Ok(Some(HeldPool {
        _guard: PoolGuard(guards),
        owned_dirs,
        owned_symlinks,
        owned_locks,
    }))
}

fn remove_held_pool(
    pool: &Path,
    held: HeldPool,
    reclaim: &dyn Fn(&Path) -> io::Result<()>,
) -> io::Result<bool> {
    let mut all_dirs_removed = true;
    for dir in &held.owned_dirs {
        if reclaim(dir).is_err() {
            all_dirs_removed = false;
        }
    }
    for link in &held.owned_symlinks {
        if let Err(e) = fs::remove_file(link) {
            if e.kind() != io::ErrorKind::NotFound {
                all_dirs_removed = false;
            }
        }
    }
    if !all_dirs_removed {
        return Ok(false);
    }
    for lock_path in &held.owned_locks {
        let _ = fs::remove_file(lock_path);
    }
    let _ = fs::remove_file(pool.join(".vepo-repo-root"));
    Ok(fs::remove_dir(pool).is_ok())
}

/// Remove only vepo-owned children of an orphaned repo Slot pool (whose `.vepo-repo-root` is
/// confirmed missing on disk both before and after acquiring Slot locks) via `reclaim`, then
/// `rmdir` the pool if nothing else is left.
pub fn remove_orphaned_pool_contents(
    pool: &Path,
    reclaim: &dyn Fn(&Path) -> io::Result<()>,
) -> io::Result<bool> {
    if orphaned_pool_repo_root(pool).is_none() {
        return Ok(false);
    }
    let Some(held) = hold_pool(pool, true, true)? else {
        return Ok(false);
    };
    // Re-verify under the Slot locks so a repository recreated concurrently is never reclaimed.
    if orphaned_pool_repo_root(pool).is_none() {
        return Ok(false);
    }
    remove_held_pool(pool, held, reclaim)
}

/// Remove only vepo-owned children (see `is_vepo_owned_pool_child`) of a repo Slot pool via
/// `reclaim`, then `rmdir` the pool if nothing else is left. Unknown children (for example an
/// agent's recovery folder) are never touched, and the pool dir then stays. Returns whether
/// the pool dir itself is gone.
pub fn remove_owned_pool_contents(
    pool: &Path,
    reclaim: &dyn Fn(&Path) -> io::Result<()>,
) -> io::Result<bool> {
    let repo_gone = orphaned_pool_repo_root(pool).is_some();
    let Some(held) = hold_pool(pool, true, repo_gone)? else {
        return Ok(false);
    };
    if repo_gone && orphaned_pool_repo_root(pool).is_none() {
        return Ok(false);
    }
    remove_held_pool(pool, held, reclaim)
}

// ---------------------------------------------------------------------------------------------
// pruning
// ---------------------------------------------------------------------------------------------

struct Entry {
    path: PathBuf,
    /// `cargo-target/<h8>/<name>` (else `dep-envs/<h>/<name>`).
    cargo: bool,
    name: String,
    /// Slot pools of the owning repo (empty when the repo cannot be resolved).
    pools: Vec<PathBuf>,
    live: bool,
    known: bool,
    last_used: SystemTime,
    bytes: u64,
}

/// Is a lease running against this entry's Slot (flock held on the owning pool's lock files)?
fn lease_busy(e: &Entry) -> bool {
    e.pools.iter().any(|pool| {
        if e.cargo && is_slot_dir_name(&e.name) {
            crate::is_skeleton_pool_busy(&pool.join(&e.name))
        } else {
            crate::is_skeleton_pool_busy(pool)
                || fs::read_dir(pool)
                    .map(|rd| {
                        rd.flatten().any(|s| {
                            is_slot_dir_name(&s.file_name().to_string_lossy())
                                && crate::is_skeleton_pool_busy(&s.path())
                        })
                    })
                    .unwrap_or(false)
        }
    })
}

fn is_protected(opts: &PruneOptions, path: &Path) -> bool {
    opts.protected
        .iter()
        .any(|p| !p.as_os_str().is_empty() && (p.starts_with(path) || path.starts_with(p)))
}

fn collect_entries(opts: &PruneOptions) -> Vec<Entry> {
    let index = PoolIndex::build(&opts.pool_bases);
    let mut out = Vec::new();
    for (cargo, sub_root) in cache_roots(opts) {
        let hash_len = if cargo { 8 } else { 16 };
        let Ok(repos) = fs::read_dir(sub_root) else {
            continue;
        };
        for repo in repos.flatten() {
            let rname = repo.file_name().to_string_lossy().to_string();
            if !is_hex(&rname, hash_len) || !repo.path().is_dir() {
                continue;
            }
            let pools: Vec<PathBuf> = if cargo {
                index.by_hash8.get(&rname)
            } else {
                index.by_hash16.get(&rname)
            }
            .cloned()
            .unwrap_or_default();
            let Ok(children) = fs::read_dir(repo.path()) else {
                continue;
            };
            for child in children.flatten() {
                let name = child.file_name().to_string_lossy().to_string();
                if name.starts_with('.') || !child.path().is_dir() {
                    continue;
                }
                let path = child.path();
                let mut e = Entry {
                    path,
                    cargo,
                    name,
                    known: !pools.is_empty(),
                    pools: pools.clone(),
                    live: false,
                    last_used: opts.now,
                    bytes: 0,
                };
                e.live = is_protected(opts, &e.path) || lease_busy(&e) || cargo_lock_held(&e.path);
                // Unknown timestamps count as "just used" so they are never pruned.
                e.last_used = last_used(&e.path).unwrap_or(opts.now);
                out.push(e);
            }
        }
    }
    out
}

fn cache_roots(opts: &PruneOptions) -> [(bool, &Path); 2] {
    [
        (true, opts.cargo_target_root.as_path()),
        (false, opts.dep_envs_root.as_path()),
    ]
}

/// Would the policy remove `e` (not live) for `reason`, given its last-used time `last`?
/// Used at scan time and again right before removal with a fresh `last`.
fn eligible(opts: &PruneOptions, e: &Entry, reason: &PruneReason, last: SystemTime) -> bool {
    let idle = age_of(opts.now, last);
    let policy = &opts.policy;
    match reason {
        PruneReason::Age => idle > policy.max_age,
        PruneReason::SizeCap => {
            let min_idle = if e.known {
                policy.min_idle
            } else {
                policy.min_idle.max(UNKNOWN_REPO_MIN_IDLE)
            };
            idle >= min_idle
        }
        // An unresolvable repo may belong to a lease in a pool this process cannot see, so a
        // recently used entry survives even `--all-caches`.
        PruneReason::Wipe => e.known || idle >= UNKNOWN_REPO_MIN_IDLE,
        PruneReason::Leftover => true,
    }
}

/// Non-blocking exclusive hold on a Slot lock file; released on drop.
struct SlotGuard(#[allow(dead_code)] Option<fs::File>);

#[cfg(unix)]
fn try_hold(path: &Path) -> Option<SlotGuard> {
    use std::os::unix::io::AsRawFd;
    let f = fs::OpenOptions::new()
        .create(true)
        .truncate(false)
        .read(true)
        .write(true)
        .open(path)
        .ok()?;
    (unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) } == 0)
        .then_some(SlotGuard(Some(f)))
}

#[cfg(not(unix))]
fn try_hold(_path: &Path) -> Option<SlotGuard> {
    Some(SlotGuard(None))
}

/// Hold every Slot lock a lease on `e` would take: `<pool>/slot-N.lock` for a slot target dir,
/// all `<pool>/slot-*.lock` for anything else of that repo. `None` when one is held elsewhere.
fn hold_slot_locks(e: &Entry) -> Option<Vec<SlotGuard>> {
    let mut guards = Vec::new();
    for pool in &e.pools {
        if e.cargo && is_slot_dir_name(&e.name) {
            guards.push(try_hold(&pool.join(format!("{}.lock", e.name)))?);
        } else if let Ok(rd) = fs::read_dir(pool) {
            for s in rd.flatten() {
                let n = s.file_name().to_string_lossy().to_string();
                if n.starts_with("slot-") && n.ends_with(".lock") {
                    guards.push(try_hold(&s.path())?);
                }
            }
        }
    }
    Some(guards)
}

/// Move the entry aside (so a concurrent starter never sees a half-deleted dir) and delete it.
fn remove_entry(path: &Path) -> bool {
    let (Some(parent), Some(name)) = (path.parent(), path.file_name()) else {
        return false;
    };
    let nanos = SystemTime::now()
        .duration_since(SystemTime::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let aside = parent.join(format!(
        "{TRASH_PREFIX}{}-{nanos}-{}",
        std::process::id(),
        name.to_string_lossy()
    ));
    if fs::rename(path, &aside).is_err() {
        return false;
    }
    if let Some(stamp) = stamp_path(path) {
        let _ = fs::remove_file(stamp);
    }
    let _ = crate::mac_skeleton::remove_dir_all_one_fs(&aside);
    true
}

fn age_of(now: SystemTime, t: SystemTime) -> Duration {
    now.duration_since(t).unwrap_or(Duration::ZERO)
}

#[cfg(unix)]
struct LockGuard(fs::File);

/// Unlock explicitly. Closing the file is not enough: a child process this program is spawning
/// holds a copy of the descriptor from `fork` until its `exec`, and `flock` keeps the lock until
/// the last copy is closed. The next prune would then find the lock held and do nothing.
#[cfg(unix)]
impl Drop for LockGuard {
    fn drop(&mut self) {
        use std::os::unix::io::AsRawFd;
        unsafe { libc::flock(self.0.as_raw_fd(), libc::LOCK_UN) };
    }
}
#[cfg(not(unix))]
struct LockGuard;

fn try_lock(root: &Path) -> Option<LockGuard> {
    #[cfg(unix)]
    {
        use std::os::unix::io::AsRawFd;
        let f = fs::OpenOptions::new()
            .create(true)
            .truncate(false)
            .write(true)
            .read(true)
            .open(root.join(LOCK_FILE))
            .ok()?;
        (unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) } == 0)
            .then_some(LockGuard(f))
    }
    #[cfg(not(unix))]
    {
        let _ = root;
        Some(LockGuard)
    }
}

/// Run one prune pass. Never returns an error: filesystem problems just skip entries.
pub fn prune(opts: &PruneOptions) -> PruneReport {
    prune_inner(opts, None)
}

/// Throttled automatic run. Returns `None` when disabled by the caller, not yet due (last run
/// less than 24 h ago), or another prune holds the lock.
pub fn prune_if_due(opts: &PruneOptions) -> Option<PruneReport> {
    if !auto_due(&opts.cache_root, opts.now) {
        return None;
    }
    let r = prune_inner(opts, Some(AUTO_STAMP_FILE));
    (!r.locked).then_some(r)
}

/// Cheap check used before spawning the background prune (one `stat`).
pub fn auto_due(cache_root: &Path, now: SystemTime) -> bool {
    if !cache_root.is_dir() {
        return false;
    }
    match fs::metadata(cache_root.join(AUTO_STAMP_FILE)).and_then(|m| m.modified()) {
        Ok(t) => age_of(now, t) >= AUTO_INTERVAL,
        Err(_) => true,
    }
}

fn prune_inner(opts: &PruneOptions, stamp: Option<&str>) -> PruneReport {
    let mut report = PruneReport {
        dry_run: opts.dry_run,
        ..Default::default()
    };
    if !cache_roots(opts).iter().any(|(_, r)| r.is_dir()) {
        return report;
    }
    // The dep-env root can live elsewhere (`VEPO_DEP_CACHE_DIR`); the lock still needs a home.
    let _ = fs::create_dir_all(&opts.cache_root);
    let Some(_guard) = try_lock(&opts.cache_root) else {
        report.locked = true;
        return report;
    };
    if let Some(stamp) = stamp {
        // Re-check under the lock so two concurrent starters don't both run.
        if !auto_due(&opts.cache_root, opts.now) {
            report.locked = true;
            return report;
        }
        if let Ok(f) = fs::File::create(opts.cache_root.join(stamp)) {
            let _ = f.set_modified(opts.now);
        }
    }

    let policy = opts.policy;
    // Leftovers from a crashed prune (we created them, by prefix).
    sweep_leftovers(opts, &mut report);

    let mut entries = collect_entries(opts);
    for e in &mut entries {
        e.bytes = disk_usage(&e.path);
    }
    report.total_bytes_before = entries.iter().map(|e| e.bytes).sum::<u64>() + report.bytes_freed;
    let wipe = policy.max_age.is_zero() && policy.max_bytes == 0;

    let mut remaining: Vec<Entry> = Vec::new();
    for e in entries {
        if e.live {
            report.skipped_live.push(e.path.clone());
            remaining.push(e);
            continue;
        }
        let reason = if wipe {
            PruneReason::Wipe
        } else {
            PruneReason::Age
        };
        if eligible(opts, &e, &reason, e.last_used) {
            if !try_remove(opts, &e, reason, &mut report) {
                remaining.push(e);
            }
        } else {
            remaining.push(e);
        }
    }

    let mut total: u64 = remaining.iter().map(|e| e.bytes).sum();
    if total > policy.max_bytes {
        let mut cands: Vec<usize> = (0..remaining.len())
            .filter(|&i| {
                let e = &remaining[i];
                !e.live && eligible(opts, e, &PruneReason::SizeCap, e.last_used)
            })
            .collect();
        cands.sort_by_key(|&i| remaining[i].last_used);
        for i in cands {
            if total <= policy.max_bytes {
                break;
            }
            let e = &remaining[i];
            if try_remove(opts, e, PruneReason::SizeCap, &mut report) {
                total = total.saturating_sub(e.bytes);
            }
        }
    }
    report.total_bytes_after = report.total_bytes_before.saturating_sub(report.bytes_freed);
    if !opts.dry_run {
        cleanup_parents(opts);
    }
    report
}

fn try_remove(
    opts: &PruneOptions,
    e: &Entry,
    reason: PruneReason,
    report: &mut PruneReport,
) -> bool {
    if !opts.dry_run {
        // The scan (liveness, last-used) is old by now: sizing every entry is slow, and a lease
        // may have started or the entry may have been used since. Take the Slot's lock
        // ourselves and keep it across the rename so no lease can start in between, then
        // re-evaluate everything against the current state.
        let Some(_slot_guards) = hold_slot_locks(e) else {
            return false;
        };
        if is_protected(opts, &e.path) || cargo_lock_held(&e.path) {
            return false;
        }
        let fresh = last_used(&e.path).unwrap_or(opts.now);
        if !eligible(opts, e, &reason, fresh) || !remove_entry(&e.path) {
            return false;
        }
    }
    report.bytes_freed = report.bytes_freed.saturating_add(e.bytes);
    report.removed.push(PrunedEntry {
        path: e.path.clone(),
        bytes: e.bytes,
        reason,
    });
    true
}

fn sweep_leftovers(opts: &PruneOptions, report: &mut PruneReport) {
    for (cargo, sub_root) in cache_roots(opts) {
        let Ok(repos) = fs::read_dir(sub_root) else {
            continue;
        };
        for repo in repos.flatten() {
            let Ok(children) = fs::read_dir(repo.path()) else {
                continue;
            };
            let children: Vec<_> = children.flatten().collect();
            for c in &children {
                let name = c.file_name().to_string_lossy().into_owned();
                let leftover = name.starts_with(TRASH_PREFIX)
                    || (cargo && seed_staging_orphaned(opts, &repo.path(), c, &name))
                    || (cargo && seed_marker_orphaned(&repo.path(), &children, &name));
                if !leftover {
                    continue;
                }
                let bytes = disk_usage(&c.path());
                let removed = opts.dry_run
                    || if c.file_type().map(|ft| ft.is_dir()).unwrap_or(false) {
                        crate::mac_skeleton::remove_dir_all_one_fs(&c.path()).is_ok()
                    } else {
                        fs::remove_file(c.path()).is_ok()
                    };
                if removed {
                    report.bytes_freed = report.bytes_freed.saturating_add(bytes);
                    report.removed.push(PrunedEntry {
                        path: c.path(),
                        bytes,
                        reason: PruneReason::Leftover,
                    });
                }
            }
        }
    }
}

/// Age after which a `.seed-slot-N-<pid>` staging dir (see `cargo_target`) is considered orphaned.
const SEED_STAGING_MAX_AGE: Duration = Duration::from_secs(3600);

/// `.seed-<slot>-<pid>` staging directory of an interrupted seed: older than an hour by mtime and
/// not being written by a live background copy (which holds `.<slot>.seed-lock`).
fn seed_staging_orphaned(
    opts: &PruneOptions,
    repo_dir: &Path,
    c: &fs::DirEntry,
    name: &str,
) -> bool {
    let Some(rest) = name.strip_prefix(".seed-") else {
        return false;
    };
    let Some((slot, _pid)) = rest.rsplit_once('-') else {
        return false;
    };
    if !c.path().is_dir() || flock_held(&repo_dir.join(format!(".{slot}.seed-lock"))) {
        return false;
    }
    let Ok(m) = c.metadata().and_then(|m| m.modified()) else {
        return false;
    };
    age_of(opts.now, m) >= SEED_STAGING_MAX_AGE
}

/// A seed skip marker (`.slot-N.seed-skip`) or lock file (`.slot-N.seed-lock`) whose Slot dir is gone.
fn seed_marker_orphaned(repo_dir: &Path, siblings: &[fs::DirEntry], name: &str) -> bool {
    let Some(slot) = name.strip_prefix('.').and_then(|n| {
        n.strip_suffix(".seed-skip")
            .or_else(|| n.strip_suffix(".seed-lock"))
    }) else {
        return false;
    };
    !siblings.iter().any(|o| o.file_name() == slot) && !flock_held(&repo_dir.join(name))
}

/// Drop orphaned stamp files and now-empty hex repo dirs (non-recursive `rmdir`, so anything
/// unexpected inside keeps the dir alive).
fn cleanup_parents(opts: &PruneOptions) {
    for (cargo, sub_root) in cache_roots(opts) {
        let hash_len = if cargo { 8 } else { 16 };
        let Ok(repos) = fs::read_dir(sub_root) else {
            continue;
        };
        for repo in repos.flatten() {
            if !is_hex(&repo.file_name().to_string_lossy(), hash_len) {
                continue;
            }
            let dir = repo.path();
            let Ok(children) = fs::read_dir(&dir) else {
                continue;
            };
            let names: Vec<String> = children
                .flatten()
                .map(|c| c.file_name().to_string_lossy().to_string())
                .collect();
            for n in &names {
                if let Some(base) = n
                    .strip_prefix('.')
                    .and_then(|s| s.strip_suffix(STAMP_SUFFIX))
                {
                    if !names.iter().any(|o| o == base) {
                        let _ = fs::remove_file(dir.join(n));
                    }
                }
            }
            let _ = fs::remove_dir(&dir);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    const DAY: u64 = 86400;

    struct Fixture {
        _td: TempDir,
        root: PathBuf,
        pools: PathBuf,
        now: SystemTime,
    }

    fn fixture() -> Fixture {
        let td = TempDir::new().unwrap();
        let root = td.path().join("cache");
        let pools = td.path().join("pools");
        fs::create_dir_all(root.join("cargo-target")).unwrap();
        fs::create_dir_all(root.join("dep-envs")).unwrap();
        fs::create_dir_all(&pools).unwrap();
        Fixture {
            root,
            pools,
            // Fake clock: far in the future relative to real mtimes is avoided by pinning
            // stamps explicitly to `now - age`.
            now: SystemTime::now(),
            _td: td,
        }
    }

    /// Make the entry look last used `days` ago: stamp and the mtimes `last_used` also reads.
    fn set_age(f: &Fixture, entry: &Path, days: f64) {
        touch_last_used(entry);
        let t = f.now - Duration::from_secs_f64(days * DAY as f64);
        let set = |p: &Path| {
            fs::File::open(p).unwrap().set_modified(t).unwrap();
        };
        set(&stamp_path(entry).unwrap());
        for c in fs::read_dir(entry).unwrap().flatten() {
            set(&c.path());
        }
        set(entry);
    }

    fn make_entry(
        f: &Fixture,
        sub: &str,
        repo: &str,
        name: &str,
        kib: usize,
        days: f64,
    ) -> PathBuf {
        let p = f.root.join(sub).join(repo).join(name);
        fs::create_dir_all(p.join("debug")).unwrap();
        fs::write(p.join("debug/blob"), vec![7u8; kib * 1024]).unwrap();
        set_age(f, &p, days);
        p
    }

    /// Register a repo pool so `repo_root` resolves to a *known* repo; returns (hash8, pool).
    fn register_repo(f: &Fixture, slug: &str, repo_root: &Path) -> (String, PathBuf) {
        let pool = f.pools.join(slug);
        fs::create_dir_all(&pool).unwrap();
        fs::write(
            pool.join(".vepo-repo-root"),
            repo_root.to_string_lossy().as_bytes(),
        )
        .unwrap();
        let canon = fs::canonicalize(repo_root).unwrap();
        let h8 = blake3::hash(canon.to_string_lossy().as_bytes())
            .to_hex()
            .to_string()[..8]
            .to_string();
        (h8, pool)
    }

    fn opts(f: &Fixture, policy: CachePolicy) -> PruneOptions {
        PruneOptions {
            cache_root: f.root.clone(),
            cargo_target_root: f.root.join("cargo-target"),
            dep_envs_root: f.root.join("dep-envs"),
            pool_bases: vec![f.pools.clone()],
            policy,
            now: f.now,
            dry_run: false,
            protected: vec![],
        }
    }

    #[test]
    fn sweeps_orphaned_seed_staging_dirs_and_markers() {
        use std::os::unix::io::AsRawFd;
        let f = fixture();
        let live = make_entry(&f, "cargo-target", "aaaaaaaa", "slot-0", 4, 1.0);
        let repo = live.parent().unwrap().to_path_buf();
        let age = |p: &Path, secs: u64| {
            fs::File::open(p)
                .unwrap()
                .set_modified(f.now - Duration::from_secs(secs))
                .unwrap();
        };
        let mk = |name: &str, secs: u64| {
            let d = repo.join(name);
            fs::create_dir_all(d.join("debug")).unwrap();
            fs::write(d.join("debug/x"), "x").unwrap();
            age(&d, secs);
            d
        };
        let old = mk(".seed-slot-3-4242", 2 * 3600);
        let fresh = mk(".seed-slot-3-4343", 60);
        // Old staging dir of a still-running background copy: its lock is held.
        let busy = mk(".seed-slot-5-4444", 2 * 3600);
        let busy_lock = repo.join(".slot-5.seed-lock");
        let lock_file = fs::File::create(&busy_lock).unwrap();
        assert_eq!(
            unsafe { libc::flock(lock_file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) },
            0
        );
        // Markers: one for a Slot that still exists, two whose Slot dir is gone.
        fs::write(repo.join(".slot-0.seed-skip"), "x\n1\nwhy\n").unwrap();
        fs::write(repo.join(".slot-9.seed-skip"), "x\n1\nwhy\n").unwrap();
        fs::write(repo.join(".slot-9.seed-lock"), "").unwrap();

        let r = prune(&opts(&f, CachePolicy::default()));
        assert!(!old.exists(), "old orphaned staging dir kept");
        assert!(fresh.exists(), "recent staging dir (maybe in use) removed");
        assert!(busy.exists(), "staging dir of a running copy removed");
        assert!(busy_lock.exists(), "held seed lock removed");
        assert!(!repo.join(".slot-9.seed-skip").exists());
        assert!(!repo.join(".slot-9.seed-lock").exists());
        assert!(repo.join(".slot-0.seed-skip").exists());
        assert!(live.exists());
        assert!(r.removed.iter().any(|e| e.path == old));
        drop(lock_file);
    }

    #[test]
    fn age_prunes_old_entries_regardless_of_size() {
        let f = fixture();
        let old = make_entry(&f, "cargo-target", "aaaaaaaa", "slot-0", 4, 8.0);
        let fresh = make_entry(&f, "cargo-target", "aaaaaaaa", "slot-1", 4, 1.0);
        let old_dep = make_entry(&f, "dep-envs", "0123456789abcdef", "k1", 4, 30.0);
        let r = prune(&opts(&f, CachePolicy::default()));
        assert!(!old.exists() && !old_dep.exists());
        assert!(fresh.exists());
        assert_eq!(r.removed.len(), 2);
        assert!(r.removed.iter().all(|e| e.reason == PruneReason::Age));
        assert!(r.bytes_freed >= 8 * 1024);
    }

    /// A prune must release its lock when it returns, even while other threads are spawning
    /// processes. The lock used to be released only by closing the file, so a child between
    /// `fork` and `exec` kept it held and the next prune reported `locked` and removed nothing.
    #[cfg(unix)]
    #[test]
    fn prune_lock_is_released_while_processes_are_being_spawned() {
        use std::sync::atomic::{AtomicBool, Ordering};
        let stop = AtomicBool::new(false);
        let f = fixture();
        let repo = TempDir::new().unwrap();
        let (h8, _pool) = register_repo(&f, "r", repo.path());
        make_entry(&f, "cargo-target", &h8, "slot-0", 64, 3.0);
        let locked = std::thread::scope(|scope| {
            for _ in 0..2 {
                scope.spawn(|| {
                    while !stop.load(Ordering::Relaxed) {
                        let _ = std::process::Command::new("true").status();
                    }
                });
            }
            let locked = (0..800)
                .filter(|_| prune(&opts(&f, CachePolicy::default())).locked)
                .count();
            stop.store(true, Ordering::Relaxed);
            locked
        });
        assert_eq!(
            locked, 0,
            "prunes that found their own earlier lock still held"
        );
    }

    #[test]
    fn size_cap_removes_least_recently_used_first_for_known_repos() {
        let f = fixture();
        let repo = TempDir::new().unwrap();
        let (h8, _pool) = register_repo(&f, "r", repo.path());
        let a = make_entry(&f, "cargo-target", &h8, "slot-0", 64, 3.0);
        let b = make_entry(&f, "cargo-target", &h8, "slot-1", 64, 5.0);
        let c = make_entry(&f, "cargo-target", &h8, "slot-2", 64, 1.0);
        // Cap fits roughly two entries.
        let one = disk_usage(&a);
        let policy = CachePolicy {
            max_bytes: one * 2 + one / 2,
            ..CachePolicy::default()
        };
        let r = prune(&opts(&f, policy));
        assert!(!b.exists(), "oldest goes first");
        assert!(a.exists() && c.exists());
        assert_eq!(r.removed.len(), 1);
        assert_eq!(r.removed[0].reason, PruneReason::SizeCap);
        // Tighter cap: next oldest (a) goes too, never the freshest.
        let policy = CachePolicy {
            max_bytes: one + one / 2,
            ..CachePolicy::default()
        };
        prune(&opts(&f, policy));
        assert!(!a.exists() && c.exists());
    }

    #[test]
    fn size_cap_removes_unresolvable_repo_entries_only_after_a_day_unused() {
        let f = fixture();
        let e = make_entry(&f, "cargo-target", "bbbbbbbb", "slot-0", 64, 0.5);
        let old = make_entry(&f, "cargo-target", "dddddddd", "slot-0", 64, 3.0);
        let policy = CachePolicy {
            max_bytes: 0,
            max_age: Duration::from_secs(7 * DAY),
            min_idle: MIN_IDLE_FOR_SIZE_CAP,
        };
        let r = prune(&opts(&f, policy));
        assert!(e.exists(), "used 12h ago: kept");
        assert!(!old.exists(), "unused for 3 days: removed by the size cap");
        assert_eq!(r.removed.len(), 1);
    }

    #[cfg(unix)]
    #[test]
    fn leased_slot_and_cargo_lock_are_skipped() {
        use std::os::unix::io::AsRawFd;
        let f = fixture();
        let repo = TempDir::new().unwrap();
        let (h8, pool) = register_repo(&f, "r", repo.path());
        let leased = make_entry(&f, "cargo-target", &h8, "slot-0", 4, 30.0);
        let idle = make_entry(&f, "cargo-target", &h8, "slot-1", 4, 30.0);
        let locked_unknown = make_entry(&f, "cargo-target", "cccccccc", "slot-0", 4, 30.0);
        // A live lease holds flock on `<pool>/slot-0.lock`.
        fs::create_dir_all(pool.join("slot-0")).unwrap();
        let lock = fs::File::create(pool.join("slot-0.lock")).unwrap();
        assert_eq!(unsafe { libc::flock(lock.as_raw_fd(), libc::LOCK_EX) }, 0);
        // cargo holds its build lock in an unknown repo's target dir: `.cargo-lock` shared, as
        // a real build does.
        let cl = fs::File::create(locked_unknown.join("debug/.cargo-lock")).unwrap();
        assert_eq!(unsafe { libc::flock(cl.as_raw_fd(), libc::LOCK_SH) }, 0);
        // A cross-compiling build: `<triple>/<profile>/.cargo-build-lock` held exclusively.
        let cross = make_entry(&f, "cargo-target", "eeeeeeee", "slot-0", 4, 30.0);
        fs::create_dir_all(cross.join("aarch64-apple-darwin/release")).unwrap();
        let bl =
            fs::File::create(cross.join("aarch64-apple-darwin/release/.cargo-build-lock")).unwrap();
        assert_eq!(unsafe { libc::flock(bl.as_raw_fd(), libc::LOCK_EX) }, 0);

        let r = prune(&opts(&f, CachePolicy::default()));
        assert!(leased.exists(), "leased slot must survive");
        assert!(locked_unknown.exists(), ".cargo-lock holder must survive");
        assert!(cross.exists(), ".cargo-build-lock holder must survive");
        assert!(!idle.exists(), "idle old slot of the same repo is pruned");
        assert_eq!(r.skipped_live.len(), 3);
    }

    #[test]
    fn protected_path_is_skipped() {
        let f = fixture();
        let e = make_entry(&f, "cargo-target", "dddddddd", "slot-3", 4, 30.0);
        let mut o = opts(&f, CachePolicy::default());
        o.protected = vec![e.join("debug")];
        let r = prune(&o);
        assert!(e.exists());
        assert_eq!(r.skipped_live.len(), 1);
    }

    #[test]
    fn dry_run_deletes_nothing_but_reports() {
        let f = fixture();
        let e = make_entry(&f, "cargo-target", "eeeeeeee", "slot-0", 4, 30.0);
        let mut o = opts(&f, CachePolicy::default());
        o.dry_run = true;
        let r = prune(&o);
        assert!(e.exists());
        assert_eq!(r.removed.len(), 1);
        assert!(r.bytes_freed > 0);
        assert!(r.dry_run);
    }

    #[test]
    fn unknown_dirs_and_files_survive_every_policy() {
        let f = fixture();
        make_entry(&f, "cargo-target", "ffffffff", "slot-0", 4, 30.0);
        // Non-hex dir under the cache root, loose file, and an unknown dir next to the cache subdirs.
        let foreign = f.root.join("cargo-target").join("agent-recovery");
        fs::create_dir_all(&foreign).unwrap();
        fs::write(foreign.join("notes.txt"), "keep").unwrap();
        let sibling = f.root.join("agent-recovery");
        fs::create_dir_all(&sibling).unwrap();
        fs::write(sibling.join("notes.txt"), "keep").unwrap();
        for policy in [CachePolicy::default(), CachePolicy::wipe_all()] {
            prune(&opts(&f, policy));
            assert!(foreign.join("notes.txt").is_file());
            assert!(sibling.join("notes.txt").is_file());
        }
        assert!(!f.root.join("cargo-target/ffffffff").exists());
    }

    #[test]
    fn wipe_all_removes_idle_but_not_live() {
        let f = fixture();
        let repo = TempDir::new().unwrap();
        let (h8, _pool) = register_repo(&f, "r", repo.path());
        let e = make_entry(&f, "cargo-target", &h8, "slot-0", 4, 0.0);
        let r = prune(&opts(&f, CachePolicy::wipe_all()));
        assert!(!e.exists());
        assert_eq!(r.removed[0].reason, PruneReason::Wipe);
    }

    #[test]
    fn auto_run_is_throttled_to_once_a_day() {
        let f = fixture();
        let e1 = make_entry(&f, "cargo-target", "22222222", "slot-0", 4, 30.0);
        let o = opts(&f, CachePolicy::default());
        assert!(prune_if_due(&o).is_some());
        assert!(!e1.exists());
        let e2 = make_entry(&f, "cargo-target", "22222222", "slot-1", 4, 30.0);
        assert!(
            prune_if_due(&o).is_none(),
            "second run within 24h is a no-op"
        );
        assert!(e2.exists());
        let mut later = opts(&f, CachePolicy::default());
        later.now = f.now + AUTO_INTERVAL + Duration::from_secs(1);
        assert!(prune_if_due(&later).is_some());
        assert!(!e2.exists());
    }

    #[cfg(unix)]
    #[test]
    fn concurrent_run_is_skipped_by_lock() {
        let f = fixture();
        let e = make_entry(&f, "cargo-target", "33333333", "slot-0", 4, 30.0);
        let _held = try_lock(&f.root).unwrap();
        let r = prune(&opts(&f, CachePolicy::default()));
        assert!(r.locked);
        assert!(e.exists());
    }

    #[test]
    fn stamp_wins_over_mtime_and_mtime_is_the_fallback() {
        let f = fixture();
        let e = f.root.join("cargo-target/44444444/slot-0");
        fs::create_dir_all(&e).unwrap();
        fs::write(e.join("x"), "x").unwrap();
        // No stamp: fallback is "now-ish" (just written).
        let t = last_used(&e).unwrap();
        assert!(age_of(SystemTime::now(), t) < Duration::from_secs(60));
        set_age(&f, &e, 9.0);
        let t = last_used(&e).unwrap();
        assert!(age_of(f.now, t) > Duration::from_secs(8 * DAY));
        // Fresh activity inside the entry beats an old stamp.
        fs::write(e.join("y"), "y").unwrap();
        let t = last_used(&e).unwrap();
        assert!(age_of(SystemTime::now(), t) < Duration::from_secs(60));
    }

    #[test]
    fn dep_env_root_is_separate_from_cache_root() {
        let f = fixture();
        let dep_root = f.root.parent().unwrap().join("custom-dep-envs");
        let e = dep_root.join("0123456789abcdef/k1");
        fs::create_dir_all(e.join("node_modules")).unwrap();
        fs::write(e.join("node_modules/x"), vec![1u8; 4096]).unwrap();
        set_age(&f, &e, 30.0);
        let mut o = opts(&f, CachePolicy::default());
        o.dep_envs_root = dep_root.clone();
        let r = prune(&o);
        assert!(!e.exists(), "entry under VEPO_DEP_CACHE_DIR is pruned");
        assert_eq!(r.removed.len(), 1);
    }

    #[test]
    fn empty_cargo_target_dir_is_not_protected() {
        assert!(protected_paths(Some("".into())).is_empty());
        assert!(protected_paths(None).is_empty());
        assert_eq!(
            protected_paths(Some("/x/t".into())),
            vec![PathBuf::from("/x/t")]
        );
        // An empty protected path must not match every entry either.
        let f = fixture();
        let e = make_entry(&f, "cargo-target", "aaaaaaaa", "slot-0", 4, 30.0);
        let mut o = opts(&f, CachePolicy::default());
        o.protected = vec![PathBuf::new()];
        prune(&o);
        assert!(!e.exists());
    }

    #[test]
    fn wipe_keeps_recently_used_unresolvable_entries() {
        let f = fixture();
        let fresh = make_entry(&f, "cargo-target", "aaaaaaaa", "slot-0", 4, 0.1);
        let stale = make_entry(&f, "cargo-target", "bbbbbbbb", "slot-0", 4, 2.0);
        let r = prune(&opts(&f, CachePolicy::wipe_all()));
        assert!(fresh.exists(), "may belong to a lease in an unseen pool");
        assert!(!stale.exists());
        assert_eq!(r.removed.len(), 1);
    }

    #[cfg(unix)]
    #[test]
    fn lease_started_after_scan_blocks_removal() {
        use std::os::unix::io::AsRawFd;
        let f = fixture();
        let repo = TempDir::new().unwrap();
        let (h8, pool) = register_repo(&f, "r", repo.path());
        let e = make_entry(&f, "cargo-target", &h8, "slot-0", 4, 30.0);
        fs::create_dir_all(pool.join("slot-0")).unwrap();
        let o = opts(&f, CachePolicy::default());
        let scanned = collect_entries(&o);
        assert_eq!(scanned.len(), 1);
        assert!(!scanned[0].live, "idle at scan time");
        // A lease takes the Slot lock after the scan.
        let lock = fs::File::create(pool.join("slot-0.lock")).unwrap();
        assert_eq!(unsafe { libc::flock(lock.as_raw_fd(), libc::LOCK_EX) }, 0);
        let mut report = PruneReport::default();
        assert!(!try_remove(&o, &scanned[0], PruneReason::Age, &mut report));
        assert!(e.exists() && report.removed.is_empty());
        // Another test may have forked while we held this lock. Release it
        // explicitly so a child between fork and exec cannot extend the lease.
        assert_eq!(unsafe { libc::flock(lock.as_raw_fd(), libc::LOCK_UN) }, 0);
        drop(lock);
        assert!(try_remove(&o, &scanned[0], PruneReason::Age, &mut report));
        assert!(!e.exists());
    }

    #[test]
    fn entry_used_after_scan_is_not_removed() {
        let f = fixture();
        let e = make_entry(&f, "cargo-target", "aaaaaaaa", "slot-0", 4, 30.0);
        let o = opts(&f, CachePolicy::default());
        let scanned = collect_entries(&o);
        assert!(age_of(f.now, scanned[0].last_used) > Duration::from_secs(29 * DAY));
        // vepo hands the dir to a command after the scan: stamp refreshed.
        let stamp = stamp_path(&e).unwrap();
        fs::File::options()
            .write(true)
            .open(&stamp)
            .unwrap()
            .set_modified(f.now)
            .unwrap();
        let mut report = PruneReport::default();
        assert!(!try_remove(&o, &scanned[0], PruneReason::Age, &mut report));
        assert!(e.exists());
        // Same for the size cap's idle floor.
        assert!(!try_remove(
            &o,
            &scanned[0],
            PruneReason::SizeCap,
            &mut report
        ));
        assert!(e.exists());
    }

    #[test]
    fn policy_resolution_prefers_env_over_config_over_default() {
        let none = |_: &str| None;
        let p = CachePolicy::resolve(None, None, &none);
        assert_eq!(p, CachePolicy::default());
        let p = CachePolicy::resolve(Some(2.0), Some(1.0), &none);
        assert_eq!(p.max_bytes, 2 * 1024 * 1024 * 1024);
        assert_eq!(p.max_age, Duration::from_secs(DAY));
        let env = |k: &str| match k {
            "VEPO_CACHE_MAX_GB" => Some("0.5".to_string()),
            "VEPO_CACHE_MAX_AGE_DAYS" => Some("2".to_string()),
            _ => None,
        };
        let p = CachePolicy::resolve(Some(2.0), Some(1.0), &env);
        assert_eq!(p.max_bytes, 512 * 1024 * 1024);
        assert_eq!(p.max_age, Duration::from_secs(2 * DAY));
        assert!(!auto_prune_enabled(
            &|k| (k == "VEPO_CACHE_AUTO_PRUNE").then(|| "0".to_string())
        ));
        assert!(auto_prune_enabled(&none));
    }

    #[test]
    fn empty_repo_dirs_and_orphan_stamps_are_cleaned() {
        let f = fixture();
        make_entry(&f, "dep-envs", "0123456789abcdef", "k1", 4, 30.0);
        prune(&opts(&f, CachePolicy::default()));
        assert!(!f.root.join("dep-envs/0123456789abcdef").exists());
    }

    #[test]
    fn owned_pool_child_allow_list_leaves_unknown_dirs() {
        let td = TempDir::new().unwrap();
        let pool = td.path().join("repo");
        fs::create_dir_all(pool.join("slot-0")).unwrap();
        fs::create_dir_all(pool.join("0123456789ab")).unwrap();
        fs::write(pool.join("slot-0.lock"), "").unwrap();
        fs::write(pool.join(".vepo-repo-root"), "/x").unwrap();
        fs::create_dir_all(pool.join("agent-recovery")).unwrap();
        fs::write(pool.join("agent-recovery/f"), "keep").unwrap();
        let gone = remove_owned_pool_contents(&pool, &|p| fs::remove_dir_all(p)).unwrap();
        assert!(!gone, "pool with foreign content must stay");
        assert!(pool.join("agent-recovery/f").is_file());
        assert!(!pool.join("slot-0").exists() && !pool.join("0123456789ab").exists());
        fs::remove_dir_all(pool.join("agent-recovery")).unwrap();
        assert!(remove_owned_pool_contents(&pool, &|p| fs::remove_dir_all(p)).unwrap());
    }

    #[test]
    fn orphaned_pool_marker_rejects_replacement_char_and_preserves_trailing_space() {
        let td = TempDir::new().unwrap();
        // Existing repo whose name ends with a space must NOT be treated as missing.
        let spaced_repo = td.path().join("repo with trailing space ");
        fs::create_dir_all(&spaced_repo).unwrap();
        let pool_spaced = td.path().join("pool-spaced");
        fs::create_dir_all(&pool_spaced).unwrap();
        fs::write(
            pool_spaced.join(".vepo-repo-root"),
            format!("{}\n", spaced_repo.display()),
        )
        .unwrap();
        assert!(
            orphaned_pool_repo_root(&pool_spaced).is_none(),
            "existing repo with trailing space must not be treated as orphaned"
        );

        // Once the spaced repo is actually deleted, it is recognized as orphaned.
        fs::remove_dir_all(&spaced_repo).unwrap();
        assert_eq!(orphaned_pool_repo_root(&pool_spaced), Some(spaced_repo));

        // Legacy lossy UTF-8 marker containing U+FFFD must be rejected.
        let pool_lossy = td.path().join("pool-lossy");
        fs::create_dir_all(&pool_lossy).unwrap();
        fs::write(
            pool_lossy.join(".vepo-repo-root"),
            "/nonexistent/bad\u{FFFD}path\n",
        )
        .unwrap();
        assert!(
            orphaned_pool_repo_root(&pool_lossy).is_none(),
            "marker containing U+FFFD must be rejected"
        );
    }

    #[test]
    fn dry_run_probe_never_creates_lock_files() {
        let td = TempDir::new().unwrap();
        let pool = td.path().join("orphan-no-lock");
        fs::create_dir_all(pool.join("slot-0")).unwrap();
        fs::write(pool.join(".vepo-repo-root"), "/nonexistent/gone-repo\n").unwrap();
        let lock_path = pool.join("slot-0.lock");
        assert!(!lock_path.exists());
        assert!(can_reclaim_orphaned_pool(&pool));
        assert!(
            !lock_path.exists(),
            "can_reclaim_orphaned_pool must not create slot-0.lock"
        );
    }

    #[test]
    fn failed_reclaim_keeps_marker_and_locks_intact() {
        let td = TempDir::new().unwrap();
        let pool = td.path().join("orphan-fail");
        fs::create_dir_all(pool.join("slot-0")).unwrap();
        fs::write(pool.join("slot-0.lock"), "").unwrap();
        fs::write(pool.join(".vepo-repo-root"), "/nonexistent/gone-repo\n").unwrap();

        let gone = remove_orphaned_pool_contents(&pool, &|_p| {
            Err(io::Error::new(io::ErrorKind::PermissionDenied, "boom"))
        })
        .unwrap();
        assert!(!gone);
        assert!(
            pool.join(".vepo-repo-root").is_file(),
            ".vepo-repo-root must stay when directory removal fails"
        );
        assert!(
            pool.join("slot-0.lock").is_file(),
            "slot-0.lock must stay when directory removal fails"
        );
    }
}

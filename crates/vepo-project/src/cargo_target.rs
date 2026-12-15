//! Warm, per-Slot Rust build directories.
//!
//! Every Slot of a repository gets its own `CARGO_TARGET_DIR` at
//! `~/.cache/vepo/cargo-target/<repo_hash8>/slot-N`, so two Slots building at once never queue on one
//! Cargo build-directory lock and never overwrite each other's artifacts (path-dependency unit hashes
//! are workspace-relative, so Slots with different edits would otherwise fight over the same files).
//!
//! A brand new (empty) Slot directory is seeded from the freshest warm directory that exists for the
//! repository: the primary checkout's `target/` or a sibling `slot-M` directory. Seeding is a
//! copy-on-write clone where the filesystem has one (APFS `clonefile`, Linux `FICLONE`); on filesystems
//! without it a full copy is made only when the source is below a size cap, otherwise the Slot starts
//! cold. Hard links are never shared with the source (Cargo rewrites files in place, so that would be
//! unsafe), but hard links *inside* the source are re-created inside the copy.
//!
//! This module is the only place that computes the repository hash and the cache paths; every caller
//! (`vepo run`, `vepo slot env`, `vepo slot create --json`, the MCP server, Slot materialization) goes
//! through it so they cannot disagree.

#[cfg(not(target_os = "macos"))]
use std::collections::HashMap;
use std::fs::{self, File};
use std::io;
use std::path::{Path, PathBuf};
use std::time::SystemTime;

/// Default cap for a full (non-CoW) copy when seeding, in GiB. `VEPO_CARGO_TARGET_SEED_MAX_GB` overrides.
const DEFAULT_COPY_CAP_GB: u64 = 8;

/// Short, stable identifier of a repository: BLAKE3 of the canonicalized repo root, first 8 hex chars.
///
/// The path is canonicalized so `/tmp/x` vs `/private/tmp/x`, symlinked home directories and
/// relative paths all map to the same cache directory.
pub fn repo_hash8(repo_root: &Path) -> String {
    let canon = fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    blake3::hash(canon.to_string_lossy().as_bytes()).to_hex()[..8].to_string()
}

/// `~/.cache/vepo` (or a temp-dir fallback when `HOME` is unset).
pub fn vepo_cache_home() -> PathBuf {
    std::env::var_os("HOME")
        .map(|h| PathBuf::from(h).join(".cache").join("vepo"))
        .unwrap_or_else(|| std::env::temp_dir().join("vepo-cache"))
}

/// `~/.cache/vepo/cargo-target` (the directory other tooling prunes as `<sub>/<repo_hash8>/<name>`).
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

/// `~/.cache/vepo/cargo-target/<repo_hash8>`.
pub fn cargo_target_repo_dir(repo_root: &Path) -> PathBuf {
    cargo_target_base().join(repo_hash8(repo_root))
}

/// `~/.cache/vepo/cargo-target/<repo_hash8>/slot-N`: the `CARGO_TARGET_DIR` of Slot `slot_index`.
pub fn cargo_target_slot_dir(repo_root: &Path, slot_index: usize) -> PathBuf {
    cargo_target_repo_dir(repo_root).join(format!("slot-{slot_index}"))
}

/// How a new Slot target directory may be seeded (`VEPO_CARGO_TARGET_SEED`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SeedPolicy {
    /// Reflink when possible, otherwise copy if the source is at most `copy_cap_bytes`. (Default.)
    Auto { copy_cap_bytes: u64 },
    /// Reflink only; never fall back to a full copy.
    ReflinkOnly,
    /// Never seed.
    Off,
}

impl SeedPolicy {
    pub fn from_env() -> Self {
        let cap_gb = std::env::var("VEPO_CARGO_TARGET_SEED_MAX_GB")
            .ok()
            .and_then(|v| v.trim().parse::<u64>().ok())
            .unwrap_or(DEFAULT_COPY_CAP_GB);
        let cap = cap_gb.saturating_mul(1024 * 1024 * 1024);
        match std::env::var("VEPO_CARGO_TARGET_SEED")
            .unwrap_or_default()
            .trim()
            .to_ascii_lowercase()
            .as_str()
        {
            "off" | "0" | "false" | "no" => SeedPolicy::Off,
            "reflink" => SeedPolicy::ReflinkOnly,
            _ => SeedPolicy::Auto {
                copy_cap_bytes: cap,
            },
        }
    }
}

/// What `seed_target_dir` did.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum SeedOutcome {
    /// Seeded from `source`; `reflinked` is true when no file data was physically copied.
    Seeded {
        source: PathBuf,
        reflinked: bool,
    },
    /// The destination already has content; nothing was touched.
    AlreadyPopulated,
    /// No candidate holds a usable, idle Cargo build directory.
    NoSource,
    /// Disabled, or the filesystem cannot reflink and a copy is not allowed (policy or size cap).
    Skipped(&'static str),
    Failed(String),
}

/// Ensure `~/.cache/vepo/cargo-target/<hash>/slot-N` exists and, for a Rust repo, is warm.
///
/// Idempotent and cheap when the directory already has content. Never fails: a Slot without a seed is
/// merely cold.
pub fn prepare_slot_cargo_target_dir(repo_root: &Path, slot_index: usize) -> PathBuf {
    let dst = cargo_target_slot_dir(repo_root, slot_index);
    if repo_root.join("Cargo.toml").is_file() {
        let repo_dir = cargo_target_repo_dir(repo_root);
        let candidates = seed_candidates(repo_root, &repo_dir, &dst);
        let _ = seed_target_dir(&dst, &candidates, SeedPolicy::from_env());
    }
    let _ = fs::create_dir_all(&dst);
    // Mark the entry as in use for the cache pruner (`cache_prune`).
    crate::cache_prune::touch_last_used(&dst);
    dst
}

/// Candidate seed sources for `dst`: the primary checkout's `target/` and every sibling `slot-M`.
pub fn seed_candidates(repo_root: &Path, repo_dir: &Path, dst: &Path) -> Vec<PathBuf> {
    let mut out = vec![repo_root.join("target")];
    if let Ok(rd) = fs::read_dir(repo_dir) {
        let mut sibs: Vec<PathBuf> = rd
            .flatten()
            .filter(|e| {
                let n = e.file_name();
                let n = n.to_string_lossy();
                n.starts_with("slot-") && e.path() != dst
            })
            .map(|e| e.path())
            .collect();
        sibs.sort();
        out.extend(sibs);
    }
    out
}

/// Seed `dst` (missing or empty) from the freshest of `candidates`. See the module docs.
pub fn seed_target_dir(dst: &Path, candidates: &[PathBuf], policy: SeedPolicy) -> SeedOutcome {
    if policy == SeedPolicy::Off {
        return SeedOutcome::Skipped("disabled by VEPO_CARGO_TARGET_SEED=off");
    }
    if !dir_is_empty_or_missing(dst) {
        return SeedOutcome::AlreadyPopulated;
    }
    let Some(src) = select_seed_source(candidates, dst) else {
        return SeedOutcome::NoSource;
    };
    let Some(parent) = dst.parent() else {
        return SeedOutcome::Failed("destination has no parent".into());
    };
    if let Err(e) = fs::create_dir_all(parent) {
        return SeedOutcome::Failed(e.to_string());
    }
    let name = dst
        .file_name()
        .map(|n| n.to_string_lossy().into_owned())
        .unwrap_or_default();
    remove_stale_staging(parent, &name);
    let staging = parent.join(format!(".seed-{name}-{}", std::process::id()));
    let _ = fs::remove_dir_all(&staging);
    match clone_tree(&src, &staging, policy) {
        Ok(reflinked) => {
            // `dst` is empty or missing: rename replaces an empty directory atomically. If another
            // process populated it meanwhile the rename fails and the staging copy is discarded.
            match fs::rename(&staging, dst) {
                Ok(()) => SeedOutcome::Seeded {
                    source: src,
                    reflinked,
                },
                Err(_) => {
                    let _ = fs::remove_dir_all(&staging);
                    if dir_is_empty_or_missing(dst) {
                        SeedOutcome::Failed("could not move seeded directory into place".into())
                    } else {
                        SeedOutcome::AlreadyPopulated
                    }
                }
            }
        }
        Err(CloneError::Skipped(why)) => {
            let _ = fs::remove_dir_all(&staging);
            SeedOutcome::Skipped(why)
        }
        Err(CloneError::Io(e)) => {
            let _ = fs::remove_dir_all(&staging);
            SeedOutcome::Failed(e.to_string())
        }
    }
}

fn dir_is_empty_or_missing(p: &Path) -> bool {
    match fs::read_dir(p) {
        Ok(mut rd) => rd.next().is_none(),
        Err(_) => !p.exists(),
    }
}

/// Remove `.seed-<name>-<pid>` leftovers whose process is gone (crashed mid-seed).
fn remove_stale_staging(parent: &Path, name: &str) {
    let prefix = format!(".seed-{name}-");
    let Ok(rd) = fs::read_dir(parent) else {
        return;
    };
    for e in rd.flatten() {
        let fname = e.file_name();
        let fname = fname.to_string_lossy();
        let Some(pid) = fname
            .strip_prefix(&prefix)
            .and_then(|p| p.parse::<i32>().ok())
        else {
            continue;
        };
        #[cfg(unix)]
        let alive = unsafe { libc::kill(pid, 0) == 0 }
            || io::Error::last_os_error().raw_os_error() == Some(libc::EPERM);
        #[cfg(not(unix))]
        let alive = pid as u32 == std::process::id();
        if !alive {
            let _ = fs::remove_dir_all(e.path());
        }
    }
}

/// Lock files Cargo keeps in a profile directory (`.cargo-lock`; `.cargo-build-lock` and
/// `.cargo-artifact-lock` since the split build-directory locks). All three are dropped from a seed.
const CARGO_LOCK_FILES: [&str; 3] = [".cargo-lock", ".cargo-build-lock", ".cargo-artifact-lock"];

fn is_cargo_lock_file(name: &std::ffi::OsStr) -> bool {
    CARGO_LOCK_FILES.iter().any(|l| name == *l)
}

/// Newest mtime among the build-profile directories (`debug/`, `release/`, `<triple>/debug/`, ...) of a
/// Cargo target directory, or `None` when it holds no Cargo build output.
///
/// Works for both on-disk layouts: the classic one (`.fingerprint/`, `deps/`, `build/<pkg>-<hash>/`)
/// and the newer one that keeps fingerprints and intermediates under `build/<pkg>/<hash>/` and has no
/// `.fingerprint/` or `deps/`. The profile directory itself is included (final artifacts are replaced
/// there) and so are the per-crate `incremental/*` directories (a new session dir appears per rebuild).
pub fn warm_stamp(dir: &Path) -> Option<SystemTime> {
    let mut best: Option<SystemTime> = None;
    let mut note = |p: &Path| {
        if let Ok(m) = fs::metadata(p).and_then(|m| m.modified()) {
            best = Some(best.map_or(m, |b| b.max(m)));
        }
    };
    for profile in profile_dirs(dir) {
        note(&profile);
        for sub in [".fingerprint", "deps", "build", "incremental"] {
            note(&profile.join(sub));
        }
        if let Ok(rd) = fs::read_dir(profile.join("incremental")) {
            for e in rd.flatten() {
                note(&e.path());
            }
        }
    }
    best
}

/// A build-profile directory has `.fingerprint/` (classic layout), `build/` (both layouts), or one of
/// Cargo's lock files.
fn is_profile_dir(p: &Path) -> bool {
    p.join(".fingerprint").is_dir()
        || p.join("build").is_dir()
        || CARGO_LOCK_FILES.iter().any(|l| p.join(l).is_file())
}

/// Profile directories, one or two levels below `dir`.
fn profile_dirs(dir: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    let Ok(rd) = fs::read_dir(dir) else {
        return out;
    };
    for e in rd.flatten() {
        let p = e.path();
        if !p.is_dir() {
            continue;
        }
        if is_profile_dir(&p) {
            out.push(p);
        } else if let Ok(rd2) = fs::read_dir(&p) {
            for e2 in rd2.flatten() {
                let p2 = e2.path();
                if p2.is_dir() && is_profile_dir(&p2) {
                    out.push(p2);
                }
            }
        }
    }
    out
}

/// True when a Cargo process currently holds any build lock of any profile in `dir`.
///
/// Measured with Cargo 1.97 and 1.100.1 alike: while building, `.cargo-build-lock` and
/// `.cargo-artifact-lock` are held exclusively and `.cargo-lock` is held shared. Probing each with an
/// exclusive non-blocking lock therefore detects a running build whichever file/mode applies.
fn build_in_progress(dir: &Path) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::io::AsRawFd;
        for profile in profile_dirs(dir) {
            for name in CARGO_LOCK_FILES {
                let Ok(f) = File::open(profile.join(name)) else {
                    continue;
                };
                let got = unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) } == 0;
                if !got {
                    return true;
                }
            }
        }
    }
    #[cfg(not(unix))]
    let _ = dir;
    false
}

/// Pick the freshest usable candidate: a real directory (not `dst`) with Cargo build output and no
/// build running in it. Ties go to the earlier candidate.
pub fn select_seed_source(candidates: &[PathBuf], dst: &Path) -> Option<PathBuf> {
    let dst_canon = fs::canonicalize(dst).ok();
    let mut best: Option<(SystemTime, PathBuf)> = None;
    for c in candidates {
        if !c.is_dir() {
            continue;
        }
        if let (Some(d), Ok(cc)) = (&dst_canon, fs::canonicalize(c)) {
            if *d == cc {
                continue;
            }
        }
        let Some(stamp) = warm_stamp(c) else {
            continue;
        };
        if build_in_progress(c) {
            continue;
        }
        if best.as_ref().is_none_or(|(t, _)| stamp > *t) {
            best = Some((stamp, c.clone()));
        }
    }
    best.map(|(_, p)| p)
}

#[cfg_attr(target_os = "macos", allow(dead_code))]
enum CloneError {
    Skipped(&'static str),
    Io(io::Error),
}

impl From<io::Error> for CloneError {
    fn from(e: io::Error) -> Self {
        CloneError::Io(e)
    }
}

/// Clone `src` into the not-yet-existing `dst`. Returns true when no data was physically copied.
fn clone_tree(src: &Path, dst: &Path, policy: SeedPolicy) -> Result<bool, CloneError> {
    #[cfg(target_os = "macos")]
    {
        let _ = policy;
        macos_clonefile(src, dst)?;
        remove_cargo_locks(dst);
        Ok(true)
    }
    #[cfg(not(target_os = "macos"))]
    {
        walk_clone(src, dst, policy)
    }
}

#[cfg(target_os = "macos")]
fn macos_clonefile(src: &Path, dst: &Path) -> io::Result<()> {
    use std::ffi::CString;
    use std::os::unix::ffi::OsStrExt;
    extern "C" {
        fn clonefile(src: *const libc::c_char, dst: *const libc::c_char, flags: u32)
            -> libc::c_int;
    }
    let c_src = CString::new(src.as_os_str().as_bytes())
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidInput, e))?;
    let c_dst = CString::new(dst.as_os_str().as_bytes())
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidInput, e))?;
    if unsafe { clonefile(c_src.as_ptr(), c_dst.as_ptr(), 0) } == 0 {
        Ok(())
    } else {
        Err(io::Error::last_os_error())
    }
}

/// Delete every Cargo lock file below `root` (lock files are meaningless in a copy).
#[cfg(target_os = "macos")]
fn remove_cargo_locks(root: &Path) {
    for e in walkdir::WalkDir::new(root)
        .max_depth(3)
        .into_iter()
        .flatten()
    {
        if is_cargo_lock_file(e.file_name()) {
            let _ = fs::remove_file(e.path());
        }
    }
}

#[cfg(not(target_os = "macos"))]
enum Item {
    Dir(PathBuf),
    File(PathBuf),
    Link(PathBuf, PathBuf),
    HardLink(PathBuf, PathBuf),
}

#[cfg(not(target_os = "macos"))]
fn walk_clone(src: &Path, dst: &Path, policy: SeedPolicy) -> Result<bool, CloneError> {
    use rayon::prelude::*;
    use std::os::unix::fs::MetadataExt;

    // 1. Inventory the tree (symlinks are not followed; hard links inside the source are remembered).
    let mut items: Vec<Item> = Vec::new();
    let mut total_bytes: u64 = 0;
    let mut first_file: Option<PathBuf> = None;
    let mut seen: HashMap<(u64, u64), PathBuf> = HashMap::new();
    for entry in walkdir::WalkDir::new(src).min_depth(1) {
        let entry = entry.map_err(io::Error::from)?;
        let rel = entry.path().strip_prefix(src).unwrap().to_path_buf();
        let ft = entry.file_type();
        if ft.is_dir() {
            items.push(Item::Dir(rel));
        } else if ft.is_symlink() {
            items.push(Item::Link(rel.clone(), fs::read_link(entry.path())?));
        } else if ft.is_file() {
            if is_cargo_lock_file(entry.file_name()) {
                continue;
            }
            let md = entry.metadata().map_err(io::Error::from)?;
            if md.nlink() > 1 {
                match seen.get(&(md.dev(), md.ino())) {
                    Some(first) => {
                        items.push(Item::HardLink(rel, first.clone()));
                        continue;
                    }
                    None => {
                        seen.insert((md.dev(), md.ino()), rel.clone());
                    }
                }
            }
            total_bytes += md.len();
            if first_file.is_none() && md.len() > 0 {
                first_file = Some(entry.path().to_path_buf());
            }
            items.push(Item::File(rel));
        }
    }

    fs::create_dir(dst)?;
    // 2. Decide how to copy file data.
    let reflink = match &first_file {
        Some(f) => probe_reflink(f, dst),
        None => true,
    };
    if !reflink {
        match policy {
            SeedPolicy::ReflinkOnly => return Err(CloneError::Skipped("filesystem cannot reflink")),
            SeedPolicy::Auto { copy_cap_bytes } if total_bytes > copy_cap_bytes => {
                return Err(CloneError::Skipped(
                    "filesystem cannot reflink and the source exceeds VEPO_CARGO_TARGET_SEED_MAX_GB",
                ))
            }
            _ => {}
        }
    }

    // 3. Directories first (sequential), then file data in parallel, then links.
    for it in &items {
        if let Item::Dir(rel) = it {
            fs::create_dir_all(dst.join(rel))?;
        }
    }
    let files: Vec<&PathBuf> = items
        .iter()
        .filter_map(|i| if let Item::File(r) = i { Some(r) } else { None })
        .collect();
    files
        .par_iter()
        .try_for_each(|rel| clone_file(&src.join(rel), &dst.join(rel), reflink))?;
    for it in &items {
        match it {
            Item::Link(rel, target) => std::os::unix::fs::symlink(target, dst.join(rel))?,
            Item::HardLink(rel, first) => fs::hard_link(dst.join(first), dst.join(rel))?,
            _ => {}
        }
    }
    // 4. Directory permissions last (a read-only directory would block the steps above).
    for it in items.iter().rev() {
        if let Item::Dir(rel) = it {
            if let Ok(md) = fs::metadata(src.join(rel)) {
                let _ = fs::set_permissions(dst.join(rel), md.permissions());
            }
        }
    }
    Ok(reflink)
}

#[cfg(not(target_os = "macos"))]
fn reflink_file(src: &Path, dst: &Path) -> io::Result<()> {
    #[cfg(target_os = "linux")]
    {
        use std::os::unix::io::AsRawFd;
        const FICLONE: libc::c_ulong = 0x4004_9409;
        let s = File::open(src)?;
        let d = fs::OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(dst)?;
        let rc = unsafe { libc::ioctl(d.as_raw_fd(), FICLONE as _, s.as_raw_fd()) };
        if rc == 0 {
            return Ok(());
        }
        let err = io::Error::last_os_error();
        drop(d);
        let _ = fs::remove_file(dst);
        Err(err)
    }
    #[cfg(not(target_os = "linux"))]
    {
        let _ = (src, dst);
        Err(io::Error::from(io::ErrorKind::Unsupported))
    }
}

/// Can `FICLONE` copy a file from `sample` into the destination filesystem?
#[cfg(not(target_os = "macos"))]
fn probe_reflink(sample: &Path, dst_dir: &Path) -> bool {
    let probe = dst_dir.join(".reflink-probe");
    let ok = reflink_file(sample, &probe).is_ok();
    let _ = fs::remove_file(&probe);
    ok
}

#[cfg(not(target_os = "macos"))]
fn clone_file(src: &Path, dst: &Path, reflink: bool) -> io::Result<()> {
    let md = fs::metadata(src)?;
    let cloned = reflink && reflink_file(src, dst).is_ok();
    if !cloned {
        fs::copy(src, dst)?;
    }
    // Cargo compares dep-info mtimes with source mtimes, so mtimes must survive the copy.
    if let Ok(mtime) = md.modified() {
        if let Ok(f) = fs::OpenOptions::new().write(true).open(dst) {
            let _ = f.set_modified(mtime);
        }
    }
    fs::set_permissions(dst, md.permissions())?;
    Ok(())
}

// --- `target` symlink for agent shells started directly in a Slot ------------------------------

/// Make `<slot_dir>/target` point at the Slot's cache directory, so a Cargo started in the Slot with
/// no `CARGO_TARGET_DIR` (an agent shell opened with cwd = Slot) still builds incrementally.
///
/// Conservative: only a missing path, an empty directory or an existing symlink is replaced; a real,
/// non-empty `target/` (possibly tracked content) is left alone. The link is also added to the Slot's
/// own `.git/info/exclude` so `git status` in the Slot stays clean. Returns true when the link is in
/// place afterwards.
pub fn link_slot_target_dir(slot_dir: &Path, cargo_dir: &Path) -> bool {
    #[cfg(unix)]
    {
        if !slot_dir.join("Cargo.toml").is_file() {
            return false;
        }
        let link = slot_dir.join("target");
        match fs::symlink_metadata(&link) {
            Ok(md) if md.file_type().is_symlink() => {
                if fs::read_link(&link).ok().as_deref() == Some(cargo_dir) {
                    exclude_target_in_slot_git(slot_dir);
                    return true;
                }
                if fs::remove_file(&link).is_err() {
                    return false;
                }
            }
            Ok(md) if md.is_dir() => {
                if fs::remove_dir(&link).is_err() {
                    return false; // non-empty real directory: leave it alone
                }
            }
            Ok(_) => return false,
            Err(_) => {}
        }
        if std::os::unix::fs::symlink(cargo_dir, &link).is_err() {
            return false;
        }
        exclude_target_in_slot_git(slot_dir);
        true
    }
    #[cfg(not(unix))]
    {
        let _ = (slot_dir, cargo_dir);
        false
    }
}

fn exclude_target_in_slot_git(slot_dir: &Path) {
    let git = slot_dir.join(".git");
    if !git.is_dir() {
        return;
    }
    let info = git.join("info");
    if info
        .symlink_metadata()
        .map(|m| m.file_type().is_symlink())
        .unwrap_or(true)
    {
        // Never write through a shared `info/` symlinked into the host repository.
        return;
    }
    let exclude = info.join("exclude");
    let existing = fs::read_to_string(&exclude).unwrap_or_default();
    if existing.lines().any(|l| l.trim() == "/target") {
        return;
    }
    let mut updated = existing;
    if !updated.is_empty() && !updated.ends_with('\n') {
        updated.push('\n');
    }
    updated.push_str("/target\n");
    let _ = fs::write(&exclude, updated);
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;

    const LOCKS: [&str; 3] = [".cargo-lock", ".cargo-build-lock", ".cargo-artifact-lock"];

    /// Classic layout: `.fingerprint/`, `deps/`, one `.cargo-lock`.
    fn fake_target(root: &Path, age_secs: u64, marker: &str) {
        let p = root.join("debug");
        let deps = p.join("deps");
        fs::create_dir_all(&deps).unwrap();
        fs::create_dir_all(p.join(".fingerprint")).unwrap();
        fs::write(deps.join("libx.rlib"), marker).unwrap();
        fs::write(p.join(".cargo-lock"), "").unwrap();
        age(&[p.clone(), deps, p.join(".fingerprint")], age_secs);
    }

    /// Cargo >= 1.100 layout: no `.fingerprint/` or `deps/`; everything under `build/<pkg>/<hash>/`;
    /// three lock files.
    fn fake_target_new(root: &Path, age_secs: u64, marker: &str) {
        let p = root.join("debug");
        let unit = p.join("build").join("pkg").join("0123abcd");
        fs::create_dir_all(unit.join("fingerprint")).unwrap();
        fs::create_dir_all(unit.join("out")).unwrap();
        fs::create_dir_all(p.join("incremental").join("pkg-xyz")).unwrap();
        fs::write(unit.join("out").join("libpkg.rlib"), marker).unwrap();
        fs::write(p.join("libpkg.rlib"), marker).unwrap();
        for l in LOCKS {
            fs::write(p.join(l), "").unwrap();
        }
        age(
            &[
                p.clone(),
                p.join("build"),
                p.join("incremental").join("pkg-xyz"),
                p.join("incremental"),
            ],
            age_secs,
        );
    }

    fn age(dirs: &[PathBuf], age_secs: u64) {
        let t = SystemTime::now() - Duration::from_secs(age_secs);
        for d in dirs {
            File::open(d).unwrap().set_modified(t).unwrap();
        }
    }

    type Fake = fn(&Path, u64, &str);
    const LAYOUTS: [(&str, Fake); 2] = [("classic", fake_target), ("new", fake_target_new)];

    #[test]
    fn repo_hash_is_canonical() {
        let tmp = tempfile::tempdir().unwrap();
        let real = tmp.path().join("repo");
        fs::create_dir_all(real.join("sub")).unwrap();
        let link = tmp.path().join("link");
        std::os::unix::fs::symlink(&real, &link).unwrap();
        let h = repo_hash8(&real);
        assert_eq!(h.len(), 8);
        assert_eq!(h, repo_hash8(&link));
        assert_eq!(h, repo_hash8(&real.join("sub").join("..")));
        assert_eq!(h, repo_hash8(&fs::canonicalize(&real).unwrap()));
        assert_ne!(h, repo_hash8(&real.join("sub")));
    }

    #[test]
    fn cache_paths_share_one_layout() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("r");
        fs::create_dir_all(&repo).unwrap();
        let slot = cargo_target_slot_dir(&repo, 3);
        assert_eq!(slot.file_name().unwrap(), "slot-3");
        assert_eq!(
            slot.parent()
                .unwrap()
                .file_name()
                .unwrap()
                .to_string_lossy(),
            repo_hash8(&repo)
        );
        assert_eq!(slot.parent().unwrap(), cargo_target_repo_dir(&repo));
        assert_eq!(
            slot.parent().unwrap().parent().unwrap(),
            cargo_target_base()
        );
    }

    #[test]
    fn selects_freshest_idle_source_in_both_layouts() {
        for (name, fake) in LAYOUTS {
            let tmp = tempfile::tempdir().unwrap();
            let old = tmp.path().join("old");
            let new = tmp.path().join("new");
            let empty = tmp.path().join("empty");
            let dst = tmp.path().join("dst");
            fake(&old, 1000, "old");
            fake(&new, 10, "new");
            fs::create_dir_all(&empty).unwrap();
            let missing = tmp.path().join("missing");
            let c = vec![missing, empty, old.clone(), new.clone(), dst.clone()];
            fs::create_dir_all(&dst).unwrap();
            assert_eq!(select_seed_source(&c, &dst), Some(new.clone()), "{name}");
            // `dst` itself is never a source, and no candidates means no source.
            assert_eq!(select_seed_source(std::slice::from_ref(&dst), &dst), None);
            assert_eq!(select_seed_source(&[], &dst), None);
        }
        // Layouts can be mixed (a Slot built by an older Cargo next to a primary built by a newer one).
        let tmp = tempfile::tempdir().unwrap();
        let (a, b) = (tmp.path().join("a"), tmp.path().join("b"));
        fake_target(&a, 500, "a");
        fake_target_new(&b, 5, "b");
        let dst = tmp.path().join("dst");
        assert_eq!(select_seed_source(&[a, b.clone()], &dst), Some(b));
    }

    #[test]
    fn skips_source_with_build_in_progress_for_every_lock_file_and_mode() {
        use std::os::unix::io::AsRawFd;
        for (name, fake) in LAYOUTS {
            let present: Vec<&str> = LOCKS
                .iter()
                .copied()
                .filter(|l| {
                    let tmp = tempfile::tempdir().unwrap();
                    fake(tmp.path(), 1, "x");
                    tmp.path().join("debug").join(l).is_file()
                })
                .collect();
            assert!(!present.is_empty(), "{name}");
            for lock_name in present {
                for (mode, mode_name) in [(libc::LOCK_EX, "exclusive"), (libc::LOCK_SH, "shared")] {
                    let tmp = tempfile::tempdir().unwrap();
                    let busy = tmp.path().join("busy");
                    let idle = tmp.path().join("idle");
                    fake(&busy, 1, "busy");
                    fake(&idle, 500, "idle");
                    let dst = tmp.path().join("dst");
                    let lock = File::open(busy.join("debug").join(lock_name)).unwrap();
                    assert_eq!(
                        unsafe { libc::flock(lock.as_raw_fd(), mode | libc::LOCK_NB) },
                        0
                    );
                    assert_eq!(
                        select_seed_source(&[busy.clone(), idle.clone()], &dst),
                        Some(idle),
                        "{name} {lock_name} held {mode_name}"
                    );
                    drop(lock);
                    // Another test thread may have forked a child while `lock` was open; the
                    // child keeps the flock until its exec closes the fd, so allow a moment.
                    let mut got = None;
                    for _ in 0..200 {
                        got = select_seed_source(std::slice::from_ref(&busy), &dst);
                        if got.is_some() {
                            break;
                        }
                        std::thread::sleep(std::time::Duration::from_millis(10));
                    }
                    assert_eq!(got, Some(busy));
                }
            }
        }
    }

    #[cfg(not(target_os = "macos"))]
    #[test]
    fn seeds_empty_dir_preserving_mtime_modes_links_and_not_locks() {
        use std::os::unix::fs::{MetadataExt, PermissionsExt};
        let tmp = tempfile::tempdir().unwrap();
        let src = tmp.path().join("src");
        fake_target(&src, 100, "payload");
        let deps = src.join("debug").join("deps");
        let bin = deps.join("tool-abc");
        fs::write(&bin, "binary").unwrap();
        fs::set_permissions(&bin, fs::Permissions::from_mode(0o755)).unwrap();
        fs::hard_link(&bin, src.join("debug").join("tool")).unwrap();
        std::os::unix::fs::symlink("libx.rlib", deps.join("liby.rlib")).unwrap();
        let old = SystemTime::now() - Duration::from_secs(5000);
        File::options()
            .write(true)
            .open(deps.join("libx.rlib"))
            .unwrap()
            .set_modified(old)
            .unwrap();

        let dst = tmp.path().join("cache").join("slot-1");
        fs::create_dir_all(&dst).unwrap(); // pre-created empty dir, as `slot env` does
        let out = seed_target_dir(
            &dst,
            std::slice::from_ref(&src),
            SeedPolicy::Auto {
                copy_cap_bytes: 1 << 30,
            },
        );
        assert!(matches!(out, SeedOutcome::Seeded { .. }), "{out:?}");
        let d = dst.join("debug").join("deps");
        assert_eq!(fs::read_to_string(d.join("libx.rlib")).unwrap(), "payload");
        let m = fs::metadata(d.join("libx.rlib"))
            .unwrap()
            .modified()
            .unwrap();
        let delta = m.duration_since(old).unwrap_or_else(|e| e.duration());
        assert!(
            delta < Duration::from_secs(2),
            "mtime not preserved: {delta:?}"
        );
        assert_eq!(
            fs::metadata(d.join("tool-abc"))
                .unwrap()
                .permissions()
                .mode()
                & 0o777,
            0o755
        );
        assert_eq!(
            fs::metadata(d.join("tool-abc")).unwrap().ino(),
            fs::metadata(dst.join("debug").join("tool")).unwrap().ino(),
            "hard link inside the copy is kept"
        );
        assert_ne!(
            fs::metadata(d.join("tool-abc")).unwrap().ino(),
            fs::metadata(&bin).unwrap().ino(),
            "copy must not share inodes with the source"
        );
        assert_eq!(
            fs::read_link(d.join("liby.rlib")).unwrap(),
            PathBuf::from("libx.rlib")
        );
        assert!(!dst.join("debug").join(".cargo-lock").exists());
        // The source is untouched and no staging dir is left behind.
        assert!(src.join("debug").join(".cargo-lock").exists());
        let names: Vec<_> = fs::read_dir(dst.parent().unwrap())
            .unwrap()
            .flatten()
            .map(|e| e.file_name().to_string_lossy().into_owned())
            .collect();
        assert_eq!(names, vec!["slot-1".to_string()]);
    }

    #[cfg(not(target_os = "macos"))]
    #[test]
    fn seed_of_new_layout_drops_all_lock_files() {
        let tmp = tempfile::tempdir().unwrap();
        let src = tmp.path().join("src");
        fake_target_new(&src, 100, "payload");
        let dst = tmp.path().join("slot-1");
        let out = seed_target_dir(
            &dst,
            std::slice::from_ref(&src),
            SeedPolicy::Auto {
                copy_cap_bytes: 1 << 30,
            },
        );
        assert!(matches!(out, SeedOutcome::Seeded { .. }), "{out:?}");
        for l in LOCKS {
            assert!(!dst.join("debug").join(l).exists(), "{l} copied");
            assert!(src.join("debug").join(l).exists());
        }
        assert_eq!(
            fs::read_to_string(dst.join("debug/build/pkg/0123abcd/out/libpkg.rlib")).unwrap(),
            "payload"
        );
        assert!(warm_stamp(&dst).is_some());
    }

    #[test]
    fn never_reseeds_a_populated_dir() {
        let tmp = tempfile::tempdir().unwrap();
        let src = tmp.path().join("src");
        fake_target(&src, 10, "fresh");
        let dst = tmp.path().join("slot-0");
        fs::create_dir_all(&dst).unwrap();
        fs::write(dst.join("keep"), "mine").unwrap();
        let out = seed_target_dir(
            &dst,
            &[src],
            SeedPolicy::Auto {
                copy_cap_bytes: 1 << 30,
            },
        );
        assert_eq!(out, SeedOutcome::AlreadyPopulated);
        assert_eq!(fs::read_to_string(dst.join("keep")).unwrap(), "mine");
        assert!(!dst.join("debug").exists());
    }

    #[test]
    fn off_policy_and_no_source() {
        let tmp = tempfile::tempdir().unwrap();
        let src = tmp.path().join("src");
        fake_target(&src, 10, "x");
        let dst = tmp.path().join("slot-0");
        assert!(matches!(
            seed_target_dir(&dst, &[src], SeedPolicy::Off),
            SeedOutcome::Skipped(_)
        ));
        assert_eq!(
            seed_target_dir(
                &dst,
                &[],
                SeedPolicy::Auto {
                    copy_cap_bytes: 1 << 30
                }
            ),
            SeedOutcome::NoSource
        );
    }

    #[cfg(not(target_os = "macos"))]
    #[test]
    fn size_cap_blocks_full_copy_when_reflink_unavailable() {
        let tmp = tempfile::tempdir().unwrap();
        let src = tmp.path().join("src");
        fake_target(&src, 10, "0123456789");
        let dst = tmp.path().join("slot-0");
        // A zero cap forbids a full copy. If the test filesystem can reflink the seed legitimately
        // succeeds without copying; either way no partial directory may remain.
        let out = seed_target_dir(&dst, &[src], SeedPolicy::Auto { copy_cap_bytes: 0 });
        match out {
            SeedOutcome::Skipped(_) => assert!(!dst.exists() || dir_is_empty_or_missing(&dst)),
            SeedOutcome::Seeded { reflinked, .. } => assert!(reflinked),
            other => panic!("unexpected {other:?}"),
        }
        let leftovers: Vec<_> = fs::read_dir(tmp.path())
            .unwrap()
            .flatten()
            .filter(|e| e.file_name().to_string_lossy().starts_with(".seed-"))
            .collect();
        assert!(leftovers.is_empty());
    }

    #[test]
    fn stale_staging_dirs_are_removed() {
        let tmp = tempfile::tempdir().unwrap();
        let stale = tmp.path().join(".seed-slot-0-999999999");
        fs::create_dir_all(stale.join("x")).unwrap();
        let live = tmp
            .path()
            .join(format!(".seed-slot-0-{}", std::process::id()));
        fs::create_dir_all(&live).unwrap();
        remove_stale_staging(tmp.path(), "slot-0");
        assert!(!stale.exists());
        assert!(live.exists());
    }

    #[test]
    fn link_slot_target_replaces_only_safe_paths() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        let cache = tmp.path().join("cache").join("slot-0");
        fs::create_dir_all(slot.join(".git").join("info")).unwrap();
        fs::create_dir_all(&cache).unwrap();
        // Not a Rust repo: untouched.
        assert!(!link_slot_target_dir(&slot, &cache));
        fs::write(slot.join("Cargo.toml"), "[package]\n").unwrap();
        // Empty real dir (what Slot materialization leaves) is replaced.
        fs::create_dir_all(slot.join("target")).unwrap();
        assert!(link_slot_target_dir(&slot, &cache));
        assert_eq!(fs::read_link(slot.join("target")).unwrap(), cache);
        let ex = fs::read_to_string(slot.join(".git/info/exclude")).unwrap();
        assert_eq!(ex.lines().filter(|l| *l == "/target").count(), 1);
        // Idempotent, and a stale link is re-pointed.
        assert!(link_slot_target_dir(&slot, &cache));
        let other = tmp.path().join("cache").join("slot-9");
        assert!(link_slot_target_dir(&slot, &other));
        assert_eq!(fs::read_link(slot.join("target")).unwrap(), other);
        let ex = fs::read_to_string(slot.join(".git/info/exclude")).unwrap();
        assert_eq!(ex.lines().filter(|l| *l == "/target").count(), 1);
        // A real, non-empty directory is never replaced.
        let slot2 = tmp.path().join("slot2");
        fs::create_dir_all(slot2.join("target")).unwrap();
        fs::write(slot2.join("target").join("tracked.txt"), "x").unwrap();
        fs::write(slot2.join("Cargo.toml"), "[package]\n").unwrap();
        assert!(!link_slot_target_dir(&slot2, &cache));
        assert!(slot2.join("target").join("tracked.txt").is_file());
    }
}

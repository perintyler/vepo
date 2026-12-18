//! Warm, per-Slot Rust build directories.
//!
//! Every Slot of a repository gets its own `CARGO_TARGET_DIR` at
//! `~/.cache/vepo/cargo-target/<repo_hash8>/slot-N`, so two Slots building at once never queue on one
//! Cargo build-directory lock and never overwrite each other's artifacts (path-dependency unit hashes
//! are workspace-relative, so Slots with different edits would otherwise fight over the same files).
//!
//! A brand new (empty) Slot directory is seeded from the freshest warm directory that exists for the
//! repository: the primary checkout's `target/` or a sibling `slot-M` directory. Each Slot therefore
//! holds its own copy (or copy-on-write clone) of the target; the cache pruner counts clones at their
//! apparent size, so idle, unleased Slot directories can be evicted and are re-seeded on next use.
//!
//! Seeding is only ever done synchronously when it is cheap:
//!
//! * a copy-on-write clone (APFS `clonefile`, Linux `FICLONE`) made within a small time budget
//!   ([`FOREGROUND_BUDGET`]). Whether the destination filesystem can reflink is probed with one file
//!   *before* the source is inventoried.
//! * Where the filesystem cannot reflink (e.g. ext4), a multi-GB copy would blow the lease-start
//!   deadline, so it is done off the critical path: a detached `vepo seed-target` child (own process
//!   group, null stdio, reaped by a thread) stages the copy and renames it into place only if the
//!   destination is still empty. A Slot whose cargo gets there first simply stays cold. The child is only
//!   spawned when the running executable is the `vepo` binary (library callers such as test binaries
//!   or `vepo-mcp` cannot reliably find it, so they skip the copy and the Slot starts cold).
//!
//! A full copy is skipped when the source exceeds `VEPO_CARGO_TARGET_SEED_MAX_GB` or the destination
//! filesystem lacks `source size + margin` free space. Skipped seeds are recorded in a dot-prefixed
//! marker next to the Slot dir (source path + its warm stamp) so an unchanged, unusable source is not
//! re-inventoried on every `vepo run`. Before a staged clone is renamed into place the source is
//! re-checked (no build started, stamp unchanged); otherwise the staging dir is discarded.
//!
//! Hard links are never shared with the source (Cargo rewrites files in place, so that would be
//! unsafe), but hard links *inside* the source are re-created inside the copy.
//!
//! This module is the only place that computes the repository hash and the cache paths; every caller
//! (`vepo run`, `vepo slot env`, `vepo slot create --json`, the MCP server, Slot materialization) goes
//! through it so they cannot disagree. The path helpers live in `cache_prune` (the pruner of the same
//! directories) and are re-exported here.

#[cfg(not(target_os = "macos"))]
use std::collections::HashMap;
use std::fs::{self, File};
use std::io;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant, SystemTime};

use crate::cache_prune::CARGO_LOCK_FILES;
pub use crate::cache_prune::{cargo_target_base, cargo_target_slot_dir, vepo_cache_home};

/// Default cap for a full (non-CoW) copy when seeding, in GiB. `VEPO_CARGO_TARGET_SEED_MAX_GB` overrides.
const DEFAULT_COPY_CAP_GB: u64 = 8;

/// Longest a clone may take on the lease-start / `vepo run` path before it is abandoned (and, if a
/// reflink works, retried in the background).
pub const FOREGROUND_BUDGET: Duration = Duration::from_secs(3);

/// Free space that must remain after a full copy.
#[cfg(not(target_os = "macos"))]
const COPY_FREE_SPACE_MARGIN: u64 = 1 << 30;

/// Short, stable identifier of a repository: BLAKE3 of the canonicalized repo root, first 8 hex chars.
///
/// The path is canonicalized so `/tmp/x` vs `/private/tmp/x`, symlinked home directories and
/// relative paths all map to the same cache directory.
pub fn repo_hash8(repo_root: &Path) -> String {
    let canon = fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    blake3::hash(canon.to_string_lossy().as_bytes()).to_hex()[..8].to_string()
}

/// `~/.cache/vepo/cargo-target/<repo_hash8>`.
pub fn cargo_target_repo_dir(repo_root: &Path) -> PathBuf {
    cargo_target_base().join(repo_hash8(repo_root))
}

/// Keep final artifacts and split intermediates in the same private cache,
/// including when Cargo reads build.build-dir from a configuration file.
pub fn private_cargo_env(target: &Path) -> std::collections::BTreeMap<String, String> {
    let mut env = std::collections::BTreeMap::new();
    for key in ["CARGO_TARGET_DIR", "CARGO_BUILD_BUILD_DIR"] {
        env.insert(key.into(), target.display().to_string());
    }
    if std::env::var_os("CARGO_BUILD_TARGET_DIR").is_some() {
        env.insert(
            "CARGO_BUILD_TARGET_DIR".into(),
            target.display().to_string(),
        );
    }
    env
}

/// How a new Slot target directory may be seeded (`VEPO_CARGO_TARGET_SEED`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SeedPolicy {
    /// Reflink when possible, otherwise copy (in the background) if the source is at most
    /// `copy_cap_bytes`. (Default.)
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

/// Where a seed runs: on the latency-sensitive path (reflink only, time-budgeted) or in the detached
/// background worker (full copy allowed, no deadline).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SeedMode {
    Foreground,
    Background,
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
    /// Disabled, or the filesystem cannot reflink and a copy is not allowed (policy, size cap, free
    /// space), or an unchanged source was already found unusable.
    Skipped(String),
    /// Foreground only: the clone is not cheap (no reflink, or over the time budget). A background
    /// copy from `source` (warm stamp `stamp`) should be started.
    CopyDeferred {
        source: PathBuf,
        stamp: SystemTime,
    },
    Failed(String),
}

/// Ensure `~/.cache/vepo/cargo-target/<hash>/slot-N` exists and, for a Rust repo, is warm.
///
/// Idempotent and cheap when the directory already has content or a seed was already skipped. Never
/// fails and never copies synchronously: a Slot without a seed is merely cold.
pub fn prepare_slot_cargo_target_dir(repo_root: &Path, slot_index: usize) -> PathBuf {
    let dst = cargo_target_slot_dir(repo_root, slot_index);
    if repo_root.join("Cargo.toml").is_file() {
        let repo_dir = cargo_target_repo_dir(repo_root);
        let candidates = seed_candidates(repo_root, &repo_dir, &dst);
        let policy = SeedPolicy::from_env();
        if let SeedOutcome::CopyDeferred { source, stamp } =
            seed_target_dir_mode(&dst, &candidates, policy, SeedMode::Foreground)
        {
            if !spawn_background_seed(repo_root, slot_index) {
                write_skip_marker(
                    &dst,
                    &source,
                    stamp,
                    "no vepo binary to run the background copy",
                );
            }
        }
    }
    let _ = fs::create_dir_all(&dst);
    // Mark the entry as in use for the cache pruner (`cache_prune`).
    crate::cache_prune::touch_last_used(&dst);
    dst
}

/// Body of the hidden `vepo seed-target` command: the detached full-copy seed of Slot `slot_index`.
/// Best effort; returns the outcome for logging.
pub fn seed_in_background(repo_root: &Path, slot_index: usize) -> SeedOutcome {
    let dst = cargo_target_slot_dir(repo_root, slot_index);
    // A detached worker can start after a different job has projected its
    // sources. Never publish newer dep-info into an occupied Slot.
    let pool = crate::MacWarmSkeletonProjector::new(repo_root, "");
    let path = pool.pool_path().join(format!("slot-{slot_index}.lock"));
    let deadline = Instant::now() + FOREGROUND_BUDGET;
    let _slot = loop {
        if !dir_is_empty_or_missing(&dst) {
            return SeedOutcome::AlreadyPopulated;
        }
        if let Some(lock) = SeedLock::acquire(&path) {
            break lock;
        }
        if Instant::now() >= deadline {
            return SeedOutcome::Skipped("Slot is busy".into());
        }
        std::thread::sleep(Duration::from_millis(25));
    };
    let repo_dir = cargo_target_repo_dir(repo_root);
    let candidates = seed_candidates(repo_root, &repo_dir, &dst);
    seed_target_dir_mode(
        &dst,
        &candidates,
        SeedPolicy::from_env(),
        SeedMode::Background,
    )
}

/// Start `vepo seed-target` detached. Returns false when it cannot be started (the running
/// executable is not `vepo`, or spawning failed).
fn spawn_background_seed(repo_root: &Path, slot_index: usize) -> bool {
    let Ok(exe) = std::env::current_exe() else {
        return false;
    };
    let is_vepo = exe.file_stem().is_some_and(|n| n == "vepo");
    if !is_vepo {
        return false;
    }
    let mut cmd = std::process::Command::new(exe);
    cmd.current_dir(repo_root)
        .arg("seed-target")
        .arg("--repo")
        .arg(repo_root)
        .arg("--slot")
        .arg(slot_index.to_string())
        .stdin(std::process::Stdio::null())
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null());
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        cmd.process_group(0);
    }
    match cmd.spawn() {
        Ok(mut child) => {
            // Reap off the hot path so a long-lived caller (lease daemon, MCP server) leaves no zombie.
            std::thread::spawn(move || {
                let _ = child.wait();
            });
            true
        }
        Err(_) => false,
    }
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

/// Seed `dst` (missing or empty) from the freshest of `candidates` on the latency-sensitive path:
/// reflink only, within [`FOREGROUND_BUDGET`]. See the module docs.
pub fn seed_target_dir(dst: &Path, candidates: &[PathBuf], policy: SeedPolicy) -> SeedOutcome {
    seed_target_dir_mode(dst, candidates, policy, SeedMode::Foreground)
}

pub fn seed_target_dir_mode(
    dst: &Path,
    candidates: &[PathBuf],
    policy: SeedPolicy,
    mode: SeedMode,
) -> SeedOutcome {
    if policy == SeedPolicy::Off {
        return SeedOutcome::Skipped("disabled by VEPO_CARGO_TARGET_SEED=off".into());
    }
    if !dir_is_empty_or_missing(dst) {
        return SeedOutcome::AlreadyPopulated;
    }
    // The freshest candidate is often a sibling Slot that was itself seeded moments ago (a fresh
    // clone's directories carry new mtimes) and whose own `cargo build` can start while we clone
    // it. That discards the clone; fall back to the next candidate (e.g. the idle primary
    // `target/`) instead of leaving this Slot cold. The foreground budget covers all attempts.
    let deadline = (mode == SeedMode::Foreground).then(|| Instant::now() + FOREGROUND_BUDGET);
    let mut lock: Option<Option<SeedLock>> = None;
    let mut changed: Vec<PathBuf> = Vec::new();
    loop {
        let remaining: Vec<PathBuf> = candidates
            .iter()
            .filter(|c| !changed.contains(c))
            .cloned()
            .collect();
        let Some((src, stamp)) = select_seed_source_stamped(&remaining, dst) else {
            return if changed.is_empty() {
                SeedOutcome::NoSource
            } else {
                SeedOutcome::Skipped(SOURCE_CHANGED.into())
            };
        };
        if let Some(why) = skip_marker_matches(dst, &src, stamp) {
            return SeedOutcome::Skipped(format!("previously skipped: {why}"));
        }
        if lock.is_none() {
            match acquire_seed_lock(dst, mode) {
                Ok(l) => lock = Some(l),
                Err(out) => return out,
            }
        }
        match seed_from(dst, &src, stamp, policy, deadline) {
            SeedOutcome::Skipped(why) if why == SOURCE_CHANGED => {
                if deadline.is_some_and(|d| Instant::now() > d) {
                    return SeedOutcome::Skipped(why);
                }
                changed.push(src);
            }
            out => return out,
        }
    }
}

const SOURCE_CHANGED: &str = "source changed while seeding";

/// Create `dst`'s parent and take this Slot dir's seeding lock: one seeder per Slot dir at a time;
/// the background worker holds the lock for its whole run, the foreground only checks it.
fn acquire_seed_lock(dst: &Path, mode: SeedMode) -> Result<Option<SeedLock>, SeedOutcome> {
    let Some(parent) = dst.parent() else {
        return Err(SeedOutcome::Failed("destination has no parent".into()));
    };
    if let Err(e) = fs::create_dir_all(parent) {
        return Err(SeedOutcome::Failed(e.to_string()));
    }
    let name = dst
        .file_name()
        .map(|n| n.to_string_lossy().into_owned())
        .unwrap_or_default();
    let lock_path = parent.join(format!(".{name}.seed-lock"));
    match mode {
        SeedMode::Background => match SeedLock::acquire(&lock_path) {
            Some(l) => Ok(Some(l)),
            None => Err(SeedOutcome::Skipped("another seed is in progress".into())),
        },
        SeedMode::Foreground => {
            if SeedLock::is_held(&lock_path) {
                return Err(SeedOutcome::Skipped(
                    "a background copy is in progress".into(),
                ));
            }
            Ok(None)
        }
    }
}

/// Clone `src` (chosen at warm stamp `stamp`) into a staging dir and rename it onto the empty `dst`.
fn seed_from(
    dst: &Path,
    src: &Path,
    stamp: SystemTime,
    policy: SeedPolicy,
    deadline: Option<Instant>,
) -> SeedOutcome {
    let Some(parent) = dst.parent() else {
        return SeedOutcome::Failed("destination has no parent".into());
    };
    let name = dst
        .file_name()
        .map(|n| n.to_string_lossy().into_owned())
        .unwrap_or_default();
    let src = src.to_path_buf();
    remove_stale_staging(parent, &name);
    let staging = parent.join(format!(".seed-{name}-{}", std::process::id()));
    let _ = fs::remove_dir_all(&staging);
    let discard = |staging: &Path| {
        let _ = fs::remove_dir_all(staging);
    };
    match clone_tree(&src, &staging, policy, deadline) {
        Ok(reflinked) => {
            #[cfg(test)]
            hooks::AFTER_CLONE.with(|h| {
                if let Some(f) = h.borrow().as_ref() {
                    f();
                }
            });
            // The clone can take a while: make sure the source stayed idle and unchanged.
            if build_in_progress(&src) || warm_stamp(&src) != Some(stamp) {
                discard(&staging);
                return SeedOutcome::Skipped(SOURCE_CHANGED.into());
            }
            // `dst` is empty or missing: rename replaces an empty directory atomically. If another
            // process populated it meanwhile the rename fails and the staging copy is discarded.
            match fs::rename(&staging, dst) {
                Ok(()) => SeedOutcome::Seeded {
                    source: src,
                    reflinked,
                },
                Err(_) => {
                    discard(&staging);
                    if dir_is_empty_or_missing(dst) {
                        SeedOutcome::Failed("could not move seeded directory into place".into())
                    } else {
                        SeedOutcome::AlreadyPopulated
                    }
                }
            }
        }
        Err(CloneError::NeedsCopy) => {
            discard(&staging);
            SeedOutcome::CopyDeferred { source: src, stamp }
        }
        Err(CloneError::Skipped(why)) => {
            discard(&staging);
            write_skip_marker(dst, &src, stamp, &why);
            SeedOutcome::Skipped(why)
        }
        Err(CloneError::Io(e)) => {
            discard(&staging);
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

// --- skip marker and seed lock -----------------------------------------------------------------

fn stamp_nanos(t: SystemTime) -> u128 {
    t.duration_since(SystemTime::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0)
}

fn skip_marker_path(dst: &Path) -> Option<PathBuf> {
    let name = dst.file_name()?.to_string_lossy().into_owned();
    Some(dst.parent()?.join(format!(".{name}.seed-skip")))
}

/// Record that seeding `dst` from `source` (at warm stamp `stamp`) is not possible, so the next call
/// with an unchanged source costs a few stats instead of an inventory walk. Best effort.
pub fn write_skip_marker(dst: &Path, source: &Path, stamp: SystemTime, why: &str) {
    if let Some(m) = skip_marker_path(dst) {
        let _ = fs::write(
            m,
            format!("{}\n{}\n{}\n", source.display(), stamp_nanos(stamp), why),
        );
    }
}

/// The recorded reason when a skip marker exists for exactly this source and warm stamp.
fn skip_marker_matches(dst: &Path, source: &Path, stamp: SystemTime) -> Option<String> {
    let text = fs::read_to_string(skip_marker_path(dst)?).ok()?;
    let mut lines = text.lines();
    let (src, nanos, why) = (lines.next()?, lines.next()?, lines.next().unwrap_or(""));
    (Path::new(src) == source && nanos == stamp_nanos(stamp).to_string()).then(|| why.to_string())
}

/// Probe whether another open file description currently holds a conflicting `flock` on `file`.
///
/// Explicitly calls `LOCK_UN` after a successful probe so a concurrent `fork()` in another thread
/// cannot inherit the open file description and keep the probe's temporary `LOCK_EX` alive until
/// the child calls `exec()`.
#[cfg(unix)]
fn flock_probe_is_held(file: &File) -> bool {
    use std::os::unix::io::AsRawFd;
    let fd = file.as_raw_fd();
    let got = unsafe { libc::flock(fd, libc::LOCK_EX | libc::LOCK_NB) } == 0;
    if got {
        unsafe {
            libc::flock(fd, libc::LOCK_UN);
        }
        false
    } else {
        true
    }
}

/// Exclusive per-Slot-dir seeding lock (`flock`; released when the holder drops or exits).
struct SeedLock {
    #[allow(dead_code)]
    file: File,
}

#[cfg(unix)]
impl Drop for SeedLock {
    fn drop(&mut self) {
        use std::os::unix::io::AsRawFd;
        unsafe {
            libc::flock(self.file.as_raw_fd(), libc::LOCK_UN);
        }
    }
}

impl SeedLock {
    #[cfg(unix)]
    fn acquire(path: &Path) -> Option<Self> {
        use std::os::unix::io::AsRawFd;
        let file = fs::OpenOptions::new()
            .create(true)
            .truncate(false)
            .write(true)
            .open(path)
            .ok()?;
        (unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) } == 0)
            .then_some(SeedLock { file })
    }

    #[cfg(not(unix))]
    fn acquire(path: &Path) -> Option<Self> {
        File::create(path).ok().map(|file| SeedLock { file })
    }

    fn is_held(path: &Path) -> bool {
        #[cfg(unix)]
        {
            let Ok(f) = File::open(path) else {
                return false;
            };
            flock_probe_is_held(&f)
        }
        #[cfg(not(unix))]
        {
            let _ = path;
            false
        }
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

#[cfg(not(target_os = "macos"))]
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
        for profile in profile_dirs(dir) {
            for name in CARGO_LOCK_FILES {
                let Ok(f) = File::open(profile.join(name)) else {
                    continue;
                };
                if flock_probe_is_held(&f) {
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
    select_seed_source_stamped(candidates, dst).map(|(p, _)| p)
}

/// [`select_seed_source`] plus the warm stamp it was chosen at.
fn select_seed_source_stamped(candidates: &[PathBuf], dst: &Path) -> Option<(PathBuf, SystemTime)> {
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
    best.map(|(t, p)| (p, t))
}

#[cfg_attr(target_os = "macos", allow(dead_code))]
enum CloneError {
    /// Permanently (for this source state) not seedable; recorded in a skip marker.
    Skipped(String),
    /// Foreground only: not cheap enough for the hot path.
    NeedsCopy,
    Io(io::Error),
}

impl From<io::Error> for CloneError {
    fn from(e: io::Error) -> Self {
        CloneError::Io(e)
    }
}

/// Clone `src` into the not-yet-existing `dst`. Returns true when no data was physically copied.
/// `deadline` is set on the latency-sensitive path (reflink only, time-budgeted).
fn clone_tree(
    src: &Path,
    dst: &Path,
    policy: SeedPolicy,
    deadline: Option<Instant>,
) -> Result<bool, CloneError> {
    #[cfg(target_os = "macos")]
    {
        let _ = (policy, deadline);
        macos_clonefile(src, dst)?;
        remove_cargo_locks(dst);
        Ok(true)
    }
    #[cfg(not(target_os = "macos"))]
    {
        walk_clone(src, dst, policy, deadline)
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
        if CARGO_LOCK_FILES.iter().any(|l| e.file_name() == *l) {
            let _ = fs::remove_file(e.path());
        }
    }
}

/// Test-only knobs (thread-local, so parallel tests do not interfere).
#[cfg(test)]
#[allow(dead_code)]
mod hooks {
    use std::cell::{Cell, RefCell};
    thread_local! {
        pub static NO_REFLINK: Cell<bool> = const { Cell::new(false) };
        pub static FREE_SPACE: Cell<Option<u64>> = const { Cell::new(None) };
        pub static AFTER_CLONE: RefCell<Option<Box<dyn Fn()>>> = RefCell::new(None);
    }
}

/// Free bytes on the filesystem holding `path` (an existing directory), if it can be determined.
pub fn free_space(path: &Path) -> Option<u64> {
    #[cfg(test)]
    if let Some(v) = hooks::FREE_SPACE.with(|c| c.get()) {
        return Some(v);
    }
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStrExt;
        let c = std::ffi::CString::new(path.as_os_str().as_bytes()).ok()?;
        let mut st: libc::statvfs = unsafe { std::mem::zeroed() };
        if unsafe { libc::statvfs(c.as_ptr(), &mut st) } != 0 {
            return None;
        }
        #[allow(clippy::unnecessary_cast)]
        Some((st.f_bavail as u64).saturating_mul(st.f_frsize as u64))
    }
    #[cfg(not(unix))]
    {
        let _ = path;
        None
    }
}

#[cfg(not(target_os = "macos"))]
enum Item {
    Dir(PathBuf),
    File(PathBuf),
    Link(PathBuf, PathBuf),
    HardLink(PathBuf, PathBuf),
}

/// First non-empty regular file (not a Cargo lock file) below `src`: the reflink probe sample.
#[cfg(not(target_os = "macos"))]
fn find_sample_file(src: &Path) -> Option<PathBuf> {
    walkdir::WalkDir::new(src)
        .min_depth(1)
        .into_iter()
        .flatten()
        .find(|e| {
            e.file_type().is_file()
                && !is_cargo_lock_file(e.file_name())
                && e.metadata().is_ok_and(|m| m.len() > 0)
        })
        .map(|e| e.into_path())
}

#[cfg(not(target_os = "macos"))]
fn walk_clone(
    src: &Path,
    dst: &Path,
    policy: SeedPolicy,
    deadline: Option<Instant>,
) -> Result<bool, CloneError> {
    use rayon::prelude::*;
    use std::os::unix::fs::MetadataExt;

    let timed_out = || deadline.is_some_and(|d| Instant::now() > d);

    // 1. Can the destination filesystem reflink? Decided from one file, before any inventory.
    fs::create_dir(dst)?;
    let reflink = match find_sample_file(src) {
        Some(f) => probe_reflink(&f, dst),
        None => true,
    };
    if !reflink {
        if policy == SeedPolicy::ReflinkOnly {
            return Err(CloneError::Skipped("filesystem cannot reflink".into()));
        }
        if deadline.is_some() {
            // A full copy does not belong on the hot path: hand it to the background worker.
            return Err(CloneError::NeedsCopy);
        }
    }

    // 2. Inventory the tree (symlinks are not followed; hard links inside the source are remembered).
    let mut items: Vec<Item> = Vec::new();
    let mut total_bytes: u64 = 0;
    let mut seen: HashMap<(u64, u64), PathBuf> = HashMap::new();
    for entry in walkdir::WalkDir::new(src).min_depth(1) {
        if timed_out() {
            return Err(CloneError::NeedsCopy);
        }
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
            items.push(Item::File(rel));
        }
    }

    // 3. A full copy needs the size cap and enough free space on the destination filesystem.
    if !reflink {
        if let SeedPolicy::Auto { copy_cap_bytes } = policy {
            if total_bytes > copy_cap_bytes {
                return Err(CloneError::Skipped(
                    "filesystem cannot reflink and the source exceeds VEPO_CARGO_TARGET_SEED_MAX_GB"
                        .into(),
                ));
            }
        }
        if free_space(dst)
            .is_some_and(|free| free < total_bytes.saturating_add(COPY_FREE_SPACE_MARGIN))
        {
            return Err(CloneError::Skipped(
                "filesystem cannot reflink and has too little free space for a full copy".into(),
            ));
        }
    }

    // 4. Directories first (sequential), then file data in parallel, then links.
    for it in &items {
        if let Item::Dir(rel) = it {
            fs::create_dir_all(dst.join(rel))?;
        }
    }
    let files: Vec<&PathBuf> = items
        .iter()
        .filter_map(|i| if let Item::File(r) = i { Some(r) } else { None })
        .collect();
    files.par_iter().try_for_each(|rel| {
        if timed_out() {
            return Err(CloneError::NeedsCopy);
        }
        clone_file(&src.join(rel), &dst.join(rel), reflink).map_err(CloneError::Io)
    })?;
    for it in &items {
        match it {
            Item::Link(rel, target) => std::os::unix::fs::symlink(target, dst.join(rel))?,
            Item::HardLink(rel, first) => fs::hard_link(dst.join(first), dst.join(rel))?,
            _ => {}
        }
    }
    // 5. Directory permissions last (a read-only directory would block the steps above).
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
    #[cfg(test)]
    if hooks::NO_REFLINK.with(|c| c.get()) {
        return false;
    }
    // Hidden switch so integration tests can exercise the no-reflink path on any filesystem.
    if std::env::var_os("VEPO_CARGO_TARGET_SEED_NO_REFLINK").is_some() {
        return false;
    }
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
/// Conservative: only a missing path, an empty directory or an existing untracked symlink is replaced; a real,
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
                // A `target` symlink that is part of the Slot's own tree is not ours to replace.
                if tracked_in_git(slot_dir, "target") || fs::remove_file(&link).is_err() {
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

/// True when `path` (relative to `slot_dir`) is in the Slot's git index. False when git is unavailable
/// or `slot_dir` is not a repository (nothing can be tracked then).
fn tracked_in_git(slot_dir: &Path, path: &str) -> bool {
    std::process::Command::new("git")
        .arg("-C")
        .arg(slot_dir)
        .args(["ls-files", "-z", "--", path])
        .stdin(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .output()
        .is_ok_and(|o| o.status.success() && !o.stdout.is_empty())
}

fn exclude_target_in_slot_git(slot_dir: &Path) {
    let Some(git) = crate::slot_git_dir(slot_dir) else {
        return;
    };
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
        let out = seed_target_dir_mode(
            &dst,
            std::slice::from_ref(&src),
            SeedPolicy::Auto {
                copy_cap_bytes: 1 << 30,
            },
            SeedMode::Background,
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
        assert_eq!(
            names
                .iter()
                .filter(|n| !n.ends_with(".seed-lock"))
                .collect::<Vec<_>>(),
            vec!["slot-1"]
        );
    }

    #[cfg(not(target_os = "macos"))]
    #[test]
    fn seed_of_new_layout_drops_all_lock_files() {
        let tmp = tempfile::tempdir().unwrap();
        let src = tmp.path().join("src");
        fake_target_new(&src, 100, "payload");
        let dst = tmp.path().join("slot-1");
        let out = seed_target_dir_mode(
            &dst,
            std::slice::from_ref(&src),
            SeedPolicy::Auto {
                copy_cap_bytes: 1 << 30,
            },
            SeedMode::Background,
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
        let out = seed_target_dir_mode(
            &dst,
            &[src],
            SeedPolicy::Auto { copy_cap_bytes: 0 },
            SeedMode::Background,
        );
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

    /// Concurrent Slot allocations: the freshest candidate is a sibling Slot that was seeded a
    /// moment ago and starts its own build while we clone it. The clone is discarded, and the
    /// Slot must then be seeded from the next candidate instead of staying cold.
    #[test]
    fn seed_falls_back_to_next_candidate_when_the_freshest_source_changes_meanwhile() {
        let tmp = tempfile::tempdir().unwrap();
        let primary = tmp.path().join("primary-target");
        let sibling = tmp.path().join("cache").join("slot-0");
        fake_target(&primary, 100, "primary");
        fake_target(&sibling, 10, "sibling");
        let dst = tmp.path().join("cache").join("slot-1");
        let s = sibling.clone();
        hooks::AFTER_CLONE.with(|h| {
            *h.borrow_mut() = Some(Box::new(move || {
                // The sibling's build touches its profile dir.
                File::open(s.join("debug"))
                    .unwrap()
                    .set_modified(SystemTime::now())
                    .unwrap();
            }))
        });
        let policy = SeedPolicy::Auto {
            copy_cap_bytes: 1 << 30,
        };
        // Background mode: it copies on any filesystem (the foreground path only reflinks and
        // would defer on ext4), so the fallback is exercised everywhere; both modes share it.
        let out = seed_target_dir_mode(
            &dst,
            &[primary.clone(), sibling.clone()],
            policy,
            SeedMode::Background,
        );
        hooks::AFTER_CLONE.with(|h| *h.borrow_mut() = None);
        assert!(
            matches!(&out, SeedOutcome::Seeded { source, .. } if *source == primary),
            "{out:?}"
        );
        assert_eq!(
            fs::read_to_string(dst.join("debug/deps/libx.rlib")).unwrap(),
            "primary"
        );
        let leftovers: Vec<String> = fs::read_dir(dst.parent().unwrap())
            .unwrap()
            .flatten()
            .map(|e| e.file_name().to_string_lossy().into_owned())
            .filter(|n| n.starts_with(".seed-slot"))
            .collect();
        assert!(leftovers.is_empty(), "{leftovers:?}");
    }

    #[cfg(not(target_os = "macos"))]
    mod seeding {
        use super::*;

        fn auto(cap: u64) -> SeedPolicy {
            SeedPolicy::Auto {
                copy_cap_bytes: cap,
            }
        }

        fn no_reflink() {
            hooks::NO_REFLINK.with(|c| c.set(true));
        }

        fn names(dir: &Path) -> Vec<String> {
            let mut v: Vec<String> = fs::read_dir(dir)
                .unwrap()
                .flatten()
                .map(|e| e.file_name().to_string_lossy().into_owned())
                .collect();
            v.sort();
            v
        }

        #[test]
        fn foreground_defers_a_full_copy_without_reflink() {
            no_reflink();
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 10, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            let out = seed_target_dir(&dst, std::slice::from_ref(&src), auto(1 << 30));
            assert!(matches!(out, SeedOutcome::CopyDeferred { .. }), "{out:?}");
            assert!(dir_is_empty_or_missing(&dst));
            // No staging dir and no skip marker: the background worker decides.
            assert!(names(dst.parent().unwrap()).is_empty());
        }

        #[test]
        fn background_copies_without_reflink_and_lands_in_place() {
            no_reflink();
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 10, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            let out = seed_target_dir_mode(
                &dst,
                std::slice::from_ref(&src),
                auto(1 << 30),
                SeedMode::Background,
            );
            assert!(
                matches!(
                    out,
                    SeedOutcome::Seeded {
                        reflinked: false,
                        ..
                    }
                ),
                "{out:?}"
            );
            assert_eq!(
                fs::read_to_string(dst.join("debug/deps/libx.rlib")).unwrap(),
                "payload"
            );
            assert!(!dst.join("debug/.cargo-lock").exists());
            let n = names(dst.parent().unwrap());
            assert!(n.iter().all(|f| !f.starts_with(".seed-slot")), "{n:?}");
        }

        #[test]
        fn background_copy_does_not_overwrite_a_slot_that_got_content() {
            no_reflink();
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 10, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            let d = dst.clone();
            hooks::AFTER_CLONE.with(|h| {
                *h.borrow_mut() = Some(Box::new(move || {
                    fs::create_dir_all(&d).unwrap();
                    fs::write(d.join("cargo-was-here"), "x").unwrap();
                }))
            });
            let out = seed_target_dir_mode(
                &dst,
                std::slice::from_ref(&src),
                auto(1 << 30),
                SeedMode::Background,
            );
            hooks::AFTER_CLONE.with(|h| *h.borrow_mut() = None);
            assert_eq!(out, SeedOutcome::AlreadyPopulated);
            assert_eq!(names(&dst), vec!["cargo-was-here".to_string()]);
            assert!(!names(dst.parent().unwrap())
                .iter()
                .any(|n| n.starts_with(".seed-slot")));
        }

        #[test]
        fn clone_is_discarded_when_the_source_changed_meanwhile() {
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 100, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            let s = src.clone();
            hooks::AFTER_CLONE.with(|h| {
                *h.borrow_mut() = Some(Box::new(move || {
                    // A build touched the profile dir.
                    File::open(s.join("debug"))
                        .unwrap()
                        .set_modified(SystemTime::now())
                        .unwrap();
                }))
            });
            let out = seed_target_dir(&dst, std::slice::from_ref(&src), auto(1 << 30));
            hooks::AFTER_CLONE.with(|h| *h.borrow_mut() = None);
            if matches!(out, SeedOutcome::CopyDeferred { .. }) {
                return; // filesystem cannot reflink; covered by the background tests
            }
            assert!(
                matches!(&out, SeedOutcome::Skipped(w) if w.contains("changed")),
                "{out:?}"
            );
            assert!(dir_is_empty_or_missing(&dst));
            assert!(names(dst.parent().unwrap()).is_empty());
        }

        #[test]
        fn clone_is_discarded_when_a_build_started_meanwhile() {
            use std::os::unix::io::AsRawFd;
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 100, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            let held: std::rc::Rc<std::cell::RefCell<Option<File>>> = Default::default();
            let (h2, p) = (held.clone(), src.join("debug/.cargo-lock"));
            hooks::AFTER_CLONE.with(|h| {
                *h.borrow_mut() = Some(Box::new(move || {
                    // A build starts: take the Cargo lock and keep it past the recheck.
                    let f = File::open(&p).unwrap();
                    assert_eq!(
                        unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) },
                        0
                    );
                    *h2.borrow_mut() = Some(f);
                }))
            });
            let out = seed_target_dir(&dst, std::slice::from_ref(&src), auto(1 << 30));
            hooks::AFTER_CLONE.with(|h| *h.borrow_mut() = None);
            if matches!(out, SeedOutcome::CopyDeferred { .. }) {
                return; // filesystem cannot reflink; covered by the background tests
            }
            assert!(
                matches!(&out, SeedOutcome::Skipped(w) if w.contains("changed")),
                "{out:?}"
            );
            assert!(dir_is_empty_or_missing(&dst));
            assert!(names(dst.parent().unwrap()).is_empty());
        }

        #[test]
        fn unusable_source_is_remembered_until_it_changes() {
            no_reflink();
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 100, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            let c = std::slice::from_ref(&src);
            // Over the cap: the background worker records a skip marker.
            let out = seed_target_dir_mode(&dst, c, auto(0), SeedMode::Background);
            assert!(matches!(out, SeedOutcome::Skipped(_)), "{out:?}");
            assert!(tmp.path().join("cache/.slot-1.seed-skip").is_file());
            // Unchanged source: answered from the marker, without touching the filesystem further.
            let out = seed_target_dir(&dst, c, auto(1 << 30));
            assert!(
                matches!(&out, SeedOutcome::Skipped(w) if w.starts_with("previously skipped")),
                "{out:?}"
            );
            // A source that changed is looked at again.
            File::open(src.join("debug"))
                .unwrap()
                .set_modified(SystemTime::now())
                .unwrap();
            let out = seed_target_dir(&dst, c, auto(1 << 30));
            assert!(matches!(out, SeedOutcome::CopyDeferred { .. }), "{out:?}");
        }

        #[test]
        fn reflink_only_policy_records_a_skip_without_copying() {
            no_reflink();
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 100, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            let out = seed_target_dir(&dst, std::slice::from_ref(&src), SeedPolicy::ReflinkOnly);
            assert!(matches!(out, SeedOutcome::Skipped(_)), "{out:?}");
            assert!(tmp.path().join("cache/.slot-1.seed-skip").is_file());
            assert!(dir_is_empty_or_missing(&dst));
        }

        #[test]
        fn background_copy_needs_free_space() {
            no_reflink();
            hooks::FREE_SPACE.with(|c| c.set(Some(1000)));
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 100, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            let out = seed_target_dir_mode(
                &dst,
                std::slice::from_ref(&src),
                auto(1 << 30),
                SeedMode::Background,
            );
            hooks::FREE_SPACE.with(|c| c.set(None));
            assert!(
                matches!(&out, SeedOutcome::Skipped(w) if w.contains("free space")),
                "{out:?}"
            );
            assert!(dir_is_empty_or_missing(&dst));
            assert!(free_space(tmp.path()).is_some_and(|f| f > 0));
        }

        #[test]
        fn only_one_background_seeder_per_slot() {
            no_reflink();
            let tmp = tempfile::tempdir().unwrap();
            let src = tmp.path().join("src");
            fake_target(&src, 100, "payload");
            let dst = tmp.path().join("cache").join("slot-1");
            fs::create_dir_all(dst.parent().unwrap()).unwrap();
            let held = SeedLock::acquire(&tmp.path().join("cache/.slot-1.seed-lock")).unwrap();
            let c = std::slice::from_ref(&src);
            for mode in [SeedMode::Foreground, SeedMode::Background] {
                let out = seed_target_dir_mode(&dst, c, auto(1 << 30), mode);
                assert!(matches!(out, SeedOutcome::Skipped(_)), "{mode:?} {out:?}");
            }
            drop(held);
            let out = seed_target_dir_mode(&dst, c, auto(1 << 30), SeedMode::Background);
            assert!(matches!(out, SeedOutcome::Seeded { .. }), "{out:?}");
        }
    }

    #[cfg(unix)]
    #[test]
    fn seed_lock_drop_releases_flock_even_with_inherited_dup_fd() {
        use std::os::unix::io::AsRawFd;
        let tmp = tempfile::tempdir().unwrap();
        let lock_path = tmp.path().join(".slot-1.seed-lock");
        let held = SeedLock::acquire(&lock_path).unwrap();
        // Simulate a concurrent thread calling `fork()` while `held` is open: the child
        // temporarily holds a duplicated fd referring to the same open file description
        // until `exec()` closes CLOEXEC fds.
        let dup_fd = unsafe { libc::dup(held.file.as_raw_fd()) };
        assert!(dup_fd >= 0);
        drop(held);
        let still_held = SeedLock::is_held(&lock_path);
        unsafe {
            libc::close(dup_fd);
        }
        assert!(
            !still_held,
            "SeedLock drop must explicitly LOCK_UN so a dup'd/fork-inherited fd cannot keep the lock held"
        );
    }

    #[cfg(unix)]
    #[test]
    fn flock_probe_releases_lock_even_with_inherited_dup_fd() {
        use std::os::unix::io::AsRawFd;
        let tmp = tempfile::tempdir().unwrap();
        let lock_path = tmp.path().join(".cargo-lock");
        fs::write(&lock_path, "").unwrap();
        let f = File::open(&lock_path).unwrap();
        // Simulate a concurrent `fork()` duplicating `f`'s open file description while
        // `build_in_progress` / `SeedLock::is_held` probes the lock.
        let dup_fd = unsafe { libc::dup(f.as_raw_fd()) };
        assert!(dup_fd >= 0);
        assert!(!flock_probe_is_held(&f));
        drop(f);
        // A second probe on a fresh open file description must not see a stale lock.
        let f2 = File::open(&lock_path).unwrap();
        let second_held = flock_probe_is_held(&f2);
        unsafe {
            libc::close(dup_fd);
        }
        assert!(
            !second_held,
            "flock_probe_is_held must explicitly LOCK_UN so a dup'd/fork-inherited fd cannot cause false busy/NoSource"
        );
    }

    #[test]
    fn link_slot_target_leaves_a_tracked_symlink_alone() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        let cache = tmp.path().join("cache").join("slot-0");
        fs::create_dir_all(&slot).unwrap();
        fs::create_dir_all(&cache).unwrap();
        fs::write(slot.join("Cargo.toml"), "[package]\n").unwrap();
        std::os::unix::fs::symlink("/somewhere/else", slot.join("target")).unwrap();
        let git = |args: &[&str]| {
            let ok = std::process::Command::new("git")
                .args(["-c", "user.email=t@t", "-c", "user.name=t"])
                .args(args)
                .current_dir(&slot)
                .output()
                .unwrap()
                .status
                .success();
            assert!(ok, "git {args:?}");
        };
        git(&["init", "-q"]);
        git(&["add", "-A"]);
        git(&["commit", "-q", "-m", "x"]);
        assert!(!link_slot_target_dir(&slot, &cache));
        assert_eq!(
            fs::read_link(slot.join("target")).unwrap(),
            PathBuf::from("/somewhere/else")
        );
    }
}

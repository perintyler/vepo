pub mod btrfs_snapshot;
pub mod cache_prune;
pub mod cargo_target;
pub mod compute;
pub mod diagnostic;
pub mod execution;
mod git_lower;
mod index_stat_sync;
pub mod isolation;
#[cfg(any(target_os = "linux", target_os = "macos"))]
pub mod lazy_slot;
pub mod lease_client;
#[cfg(target_os = "linux")]
mod linux_fuse;
pub mod linux_overlay;
pub mod live;
pub mod local_files;
pub mod mac_fskit;
pub mod mac_skeleton;
#[cfg(unix)]
pub use mac_skeleton::private::{run_private_checkout, PrivateUse};
pub mod mac_vm;
pub mod pnpm;
pub mod python_venv;
mod rebase;
pub mod reconcile;
pub mod remote_overlay;
pub mod slot_guidance;
pub mod slot_head;
pub mod split_plane;
mod upper_capture;
pub mod vfs_engine;
pub mod vfs_server;

pub use linux_overlay::LinuxOverlayProjector;
pub use mac_fskit::{
    decode_superblock_image, detect_fskit_status, encode_superblock_image, FskitDiagnostics,
    FskitMountRecord, MacFSKitProjector, VepoSuperblock,
};
pub use mac_skeleton::{
    hydrate_worktree, remove_dir_all_one_fs, HydrateReport, MacWarmSkeletonProjector,
};
pub use mac_vm::MacMicroVMProjector;
pub use rebase::rebase_delta_onto;
pub use remote_overlay::RemoteOverlayProjector;
pub use slot_head::{check_checkout_head, check_slot_head, slot_git_dir, CaptureStamp, HeadMoved};
pub use split_plane::{should_skip_watch_path, SplitPlaneClassifier};

use crate::reconcile::source::LeafEntry as _;
pub use plugin::PluginProjector;
use serde::{Deserialize, Serialize};
pub use services::{prepare_port_offset_overrides, ServiceLease};
use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use thiserror::Error;
use vepo_core::{Delta, DeltaOp, PathError, Provenance, ServiceConfig, StoreError, VepoStore};
use vepo_direct::{DirectError, VirtualView};
use vepo_lift::LiftError;

#[derive(Debug, Error)]
pub enum ProjectError {
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
    #[error("invalid path: {0}")]
    InvalidPath(#[from] PathError),
    #[error("direct view error: {0}")]
    Direct(#[from] DirectError),
    #[error("lift error: {0}")]
    Lift(#[from] LiftError),
    #[error("store error: {0}")]
    Store(#[from] StoreError),
    #[error("projector backend error: {0}")]
    Backend(String),
    #[error("{0}")]
    SlotHeadMoved(String),
    #[error("source changed during observation: {0}")]
    ObservationChanged(String),
    #[error("CAPTURE_FAILED ({status}). {cause}\n{recovery}")]
    CaptureFailed {
        status: String,
        recovery: String,
        cause: Box<ProjectError>,
    },
}

/// Map a typed `ProjectError` directly to a privacy-safe `Outcome` without substring matching.
pub fn outcome_from_project_error(err: &ProjectError) -> vepo_core::events::Outcome {
    use vepo_core::events::Outcome;
    match err {
        ProjectError::CaptureFailed { cause, .. } => outcome_from_project_error(cause),
        ProjectError::SlotHeadMoved(_) => Outcome::HeadMoved,
        ProjectError::Store(e) => Outcome::from_store_error(e),
        ProjectError::InvalidPath(_) => Outcome::InvalidInput,
        ProjectError::Io(_) | ProjectError::ObservationChanged(_) => Outcome::Io,
        ProjectError::Direct(_) | ProjectError::Lift(_) => Outcome::Store,
        ProjectError::Backend(_) => Outcome::Lease,
    }
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum RunIntent {
    Capture,
    Build,
    Diagnostic,
}

/// A private directory must be the actual directory in which the child runs.
pub fn require_private_backend(backend: &str) -> Result<(), ProjectError> {
    match backend {
        "auto" | "mac-skeleton" => Ok(()),
        _ => Err(ProjectError::Backend(format!("PRIVATE_EXECUTION_UNAVAILABLE: backend {backend} cannot validate a private native source tree"))),
    }
}

#[derive(Debug, Clone)]
pub struct MountOpts {
    /// Optional synthesized `.env` content projected only inside the virtual checkout.
    pub virtual_env_file: Option<String>,
    /// Optional `[env]` templates rendered AFTER slot allocation using the real `slot_index`.
    pub env_templates: BTreeMap<String, String>,
    /// Subpaths to enforce read-only during execution (e.g. `tests/` anti-cheat mode).
    pub readonly_paths: Vec<String>,
    /// Optional shell hook run after mount (receives `VEPO_MOUNT_PATH`).
    pub on_mount_hook: Option<String>,
    /// Optional shell hook run before unmount.
    pub on_teardown_hook: Option<String>,
    /// Whether source writes should be saved. This does not imply write protection.
    pub capture_writes: bool,
    /// Optional per-Delta cached build artifacts directory to overlay onto the checkout (e.g. `dist/`).
    pub artifact_overlay_dir: Option<PathBuf>,
    /// When true on macOS, clone `node_modules/.pnpm` locally so `pnpm add` can mutate deps.
    pub writable_deps: bool,
    /// With `writable_deps`: when the Delta's dependencies differ from the host's and no cached
    /// install exists for them, run the private install instead of seeding the host's packages.
    /// Lease Slots set this; an explicit `vepo run --writable-deps` leaves updates to the user.
    pub install_diverged_deps: bool,
    /// Logical delta name (injected as `VEPO_DELTA`).
    pub delta_name: Option<String>,
    /// Declarative per-slot ephemeral services (`[services.*]` in `vepo.toml`). Zero overhead when empty.
    pub services: BTreeMap<String, ServiceConfig>,
    /// Local config files (`sync_files` in `vepo.toml`) refreshed from host on warm mount and excluded from source capture.
    pub sync_files: Vec<String>,
    /// Optional explicit output path for the structured JSON runtime manifest.
    pub manifest_path: Option<PathBuf>,
    /// Stream child stdout/stderr live to the terminal while still capturing bytes.
    pub stream_output: bool,
    /// Optional project-defined dependency setup command (from `vepo.toml`).
    pub setup_cmd: Option<String>,
    /// When true alongside `--no-capture`, still persist cacheable build artifacts (`dist/`, `*.tsbuildinfo`)
    /// into `.vepo/artifacts/<delta_id>/` while lifting zero source files (`lifted=0`).
    pub keep_artifacts: bool,
    /// When true, allocate/inherit a real interactive PTY so `isatty(1)` is true for TUIs and watch modes.
    pub pty: bool,
    /// Block outbound network access (allow localhost only) inside macOS Seatbelt / Linux netns.
    pub net_isolate: bool,
    /// Request read-only operation on a backend that can enforce it.
    pub readonly_slot: bool,
    /// When true, skip OS sandboxing (macOS Seatbelt `sandbox-exec`) for this execution.
    pub no_sandbox: bool,
    /// When true, skip synchronous `snapshot_source_tree` during `mount()` (used by lease daemons
    /// that track writes via FSEvents and fall back to `git status` on overflow).
    pub skip_pre_snapshot: bool,
    /// When true on macOS (single-threaded callers only), apply the Seatbelt profile directly via
    /// `sandbox_init` in `pre_exec` instead of spawning `/usr/bin/sandbox-exec`.
    pub direct_seatbelt: bool,
    /// Optional parent operation ID for local metrics correlation.
    pub parent_op_id: Option<String>,
    /// Optional progress file path updated during slow Slot materialization so a waiting client
    /// can distinguish active progress from a stalled daemon.
    pub startup_progress_path: Option<PathBuf>,
}

impl Default for MountOpts {
    fn default() -> Self {
        Self {
            virtual_env_file: None,
            env_templates: BTreeMap::new(),
            readonly_paths: Vec::new(),
            on_mount_hook: None,
            on_teardown_hook: None,
            capture_writes: true,
            artifact_overlay_dir: None,
            writable_deps: false,
            install_diverged_deps: false,
            delta_name: None,
            services: BTreeMap::new(),
            sync_files: Vec::new(),
            manifest_path: None,
            stream_output: false,
            setup_cmd: None,
            keep_artifacts: false,
            pty: false,
            net_isolate: false,
            readonly_slot: false,
            no_sandbox: false,
            skip_pre_snapshot: false,
            direct_seatbelt: false,
            parent_op_id: None,
            startup_progress_path: None,
        }
    }
}

/// Lightweight, throttled startup progress reporter written by a lease daemon during Slot
/// materialization and polled by the waiting client so slow copies (e.g. large trees without
/// reflinks) do not hit a fixed wall-clock deadline while genuinely stalled daemons still time out.
pub struct StartupProgress {
    path: Option<PathBuf>,
    started: std::time::Instant,
    last_write_ms: std::sync::atomic::AtomicU64,
    seq: std::sync::atomic::AtomicU64,
}

impl StartupProgress {
    const TICK_INTERVAL_MS: u64 = 200;

    pub fn new(path: Option<PathBuf>) -> Self {
        Self {
            path,
            started: std::time::Instant::now(),
            last_write_ms: std::sync::atomic::AtomicU64::new(0),
            seq: std::sync::atomic::AtomicU64::new(0),
        }
    }

    /// Record a phase transition immediately (unthrottled).
    pub fn phase(&self, phase: &str) {
        let Some(ref path) = self.path else {
            return;
        };
        let elapsed_ms = self.started.elapsed().as_millis() as u64;
        self.last_write_ms
            .store(elapsed_ms, std::sync::atomic::Ordering::Relaxed);
        let seq = self.seq.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1;
        let _ = std::fs::write(path, format!("{seq} {phase}\n"));
    }

    /// Record incremental progress within a phase, throttled across all threads.
    pub fn tick(&self, phase: &str, done: u64, total: u64) {
        let Some(ref path) = self.path else {
            return;
        };
        let elapsed_ms = self.started.elapsed().as_millis() as u64;
        let prev = self
            .last_write_ms
            .load(std::sync::atomic::Ordering::Relaxed);
        if elapsed_ms.saturating_sub(prev) < Self::TICK_INTERVAL_MS {
            return;
        }
        if self
            .last_write_ms
            .compare_exchange(
                prev,
                elapsed_ms,
                std::sync::atomic::Ordering::AcqRel,
                std::sync::atomic::Ordering::Relaxed,
            )
            .is_err()
        {
            return;
        }
        let seq = self.seq.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1;
        let msg = if total > 0 {
            format!("{seq} {phase} {done}/{total}\n")
        } else {
            format!("{seq} {phase} {done}\n")
        };
        let _ = std::fs::write(path, msg);
    }
}

/// A live lease supplies its own reset list. A one-shot observation
/// must be repeated before cleanup, including absence and file type.
#[derive(Debug, Clone)]
pub enum ResetPlan {
    Lease(Vec<String>),
    Observed(BTreeMap<String, reconcile::Entry>),
}

#[derive(Debug, Clone)]
pub struct MountedCheckout {
    pub mount_path: PathBuf,
    pub canonical_path: PathBuf,
    pub applied_paths: Vec<String>,
    pub deleted_paths: Vec<String>,
    pub pre_snapshot: BTreeMap<String, reconcile::Entry>,
    pub upper_dir: Option<PathBuf>,
    pub work_dir: Option<PathBuf>,
    /// Cold slot preparation time (skeleton build) in ms; 0 when slot was already warm.
    pub cold_ms: u128,
    pub mount_ms: u128,
    /// Projector-reported cold/warm state (Unknown if projector does not distinguish).
    pub warmth: vepo_core::events::RunWarmth,
    /// Slot index in the Warm Skeleton pool (used to inject `VEPO_SLOT` and `VEPO_PORT_OFFSET`).
    pub slot_index: usize,
    /// Backend-specific read-only state. Native directory jobs always need cleanup.
    pub readonly_slot: bool,
    /// Optional exclusive OS file lock (`flock`) held for the lifetime of a Warm Skeleton slot.
    pub slot_lock: Option<std::sync::Arc<std::fs::File>>,
    pub captured_changed_paths: std::sync::Arc<std::sync::Mutex<Option<ResetPlan>>>,
    /// Whether `exec()` should tee child stdout/stderr live to the terminal.
    pub stream_output: bool,
    /// Whether `exec()` should run under a real PTY / inherited TTY.
    pub pty: bool,
    pub net_isolate: bool,
    /// Whether `exec()` should skip OS sandboxing (macOS Seatbelt `sandbox-exec`).
    pub no_sandbox: bool,
    /// Whether `exec()` on macOS may apply Seatbelt directly via `sandbox_init` in `pre_exec`
    /// (safe for single-threaded callers; avoids spawning `/usr/bin/sandbox-exec`).
    pub direct_seatbelt: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExecReport {
    pub exit_code: i32,
    pub stdout: String,
    pub stderr: String,
    pub duration_ms: u128,
    #[serde(default)]
    pub duration_us: u64,
}

#[derive(Debug, Clone)]
pub struct RawWrite {
    pub path: String,
    pub content: Option<Vec<u8>>,
    pub executable: bool,
    pub symlink_target: Option<String>,
}

#[derive(Debug, Clone)]
pub struct RawWriteSet {
    pub writes: Vec<RawWrite>,
    /// Non-cacheable ignored artifact paths detected during capture without reading their bytes into RAM.
    pub ignored_artifacts: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RunOutcome {
    pub exec: ExecReport,
    pub cold_ms: u128,
    pub mount_ms: u128,
    pub source_files_lifted: Vec<String>,
    pub artifact_files_ignored: Vec<String>,
    pub new_delta_id: Option<String>,
    /// Net change to projected inputs at command exit. Cannot exclude an
    /// edit followed by a restore. None when the backend didn't observe it.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub inputs_changed: Option<bool>,
    /// Digest of the projected diagnostic inputs, including rendered and synced
    /// files. External dependencies and the process environment are unsealed.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub input_digest: Option<String>,
    /// Synced and rendered files, port overrides and service bindings,
    /// excluding the source edits under test. Internal diagnostic evidence.
    #[serde(skip)]
    pub auxiliary_digest: Option<String>,
}

/// Emit a single timing line to stderr when `VEPO_SLOT_TRACE=1`.
/// Lease daemons redirect stderr to `.vepo/leases/<hash>.stderr.log`, so
/// callers can read phase timings without altering stdout or IPC schemas.
pub fn trace_slot_phase(name: &str, start: std::time::Instant) {
    static ENABLED: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    let on = *ENABLED.get_or_init(|| std::env::var("VEPO_SLOT_TRACE").as_deref() == Ok("1"));
    if on {
        eprintln!("vepo-slot-phase {name} {}", start.elapsed().as_micros());
    }
}

pub trait Projector {
    /// Record how this checkout was obtained independently of Slot warmth.
    fn run_context(&self) -> vepo_core::events::RunContext {
        vepo_core::events::RunContext::Projected
    }

    fn execution_site(&self) -> execution::ExecutionSite {
        execution::ExecutionSite::External
    }

    /// Whether to derive Compose and Wrangler overrides from the host checkout.
    fn use_host_port_overrides(&self) -> bool {
        true
    }

    /// This backend can keep a failed one-shot capture at its original
    /// path by leaving the dirty Slot out of circulation.
    fn can_quarantine_capture(&self) -> bool {
        false
    }

    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError>;
    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        extra_env: &BTreeMap<String, String>,
        readonly_paths: &[String],
    ) -> Result<ExecReport, ProjectError>;
    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError>;
    fn unmount(&self, checkout: MountedCheckout) -> Result<(), ProjectError>;
    fn auxiliary_files(&self) -> Option<&BTreeMap<String, reconcile::Entry>> {
        None
    }
    fn inputs_changed(&self, _checkout: &MountedCheckout) -> Result<Option<bool>, ProjectError> {
        Ok(None)
    }
}

/// Copy a file using zero-copy APFS `clonefile(2)` on macOS (sharing physical extents so
/// per-delta `.vepo/artifacts/<delta_id>/` snapshots don't multiply disk usage), falling back
/// to `std::fs::copy` if `clonefile` fails (e.g. `EXDEV`/`ENOTSUP`).
#[cfg(target_os = "macos")]
fn copy_or_clonefile(src: &Path, dst: &Path) -> std::io::Result<()> {
    use std::ffi::CString;
    use std::os::unix::ffi::OsStrExt;
    extern "C" {
        fn clonefile(src: *const libc::c_char, dst: *const libc::c_char, flags: u32)
            -> libc::c_int;
    }
    if dst.exists() {
        let _ = std::fs::remove_file(dst);
    }
    if let (Ok(c_src), Ok(c_dst)) = (
        CString::new(src.as_os_str().as_bytes()),
        CString::new(dst.as_os_str().as_bytes()),
    ) {
        let rc = unsafe { clonefile(c_src.as_ptr(), c_dst.as_ptr(), 0) };
        if rc == 0 {
            return Ok(());
        }
    }
    std::fs::copy(src, dst)?;
    Ok(())
}

#[cfg(not(target_os = "macos"))]
fn copy_or_clonefile(src: &Path, dst: &Path) -> std::io::Result<()> {
    std::fs::copy(src, dst)?;
    Ok(())
}

/// Remove any pre-existing Apple Python external bytecode cache directory for a Slot path
/// (`~/Library/Caches/com.apple.python/<abs-slot-path>`) so `PYTHONDONTWRITEBYTECODE=1`
/// cannot accidentally read stale `.pyc` files left by earlier interactive runs.
#[cfg(target_os = "macos")]
fn open_dir_nofollow(
    parent_fd: std::os::fd::RawFd,
    name: &std::ffi::OsStr,
) -> Option<std::os::fd::OwnedFd> {
    use std::ffi::CString;
    use std::os::fd::FromRawFd;
    use std::os::unix::ffi::OsStrExt;
    let bytes = name.as_bytes();
    if bytes.is_empty() || bytes == b"." || bytes == b".." {
        return None;
    }
    let c_name = CString::new(bytes).ok()?;
    let fd = unsafe {
        libc::openat(
            parent_fd,
            c_name.as_ptr(),
            libc::O_RDONLY | libc::O_NOFOLLOW | libc::O_DIRECTORY | libc::O_CLOEXEC,
        )
    };
    if fd < 0 {
        None
    } else {
        Some(unsafe { std::os::fd::OwnedFd::from_raw_fd(fd) })
    }
}

#[cfg(target_os = "macos")]
fn remove_dir_contents_nofollow(dir_fd: std::os::fd::OwnedFd) {
    use std::ffi::{CStr, CString};
    use std::os::fd::{FromRawFd, IntoRawFd};

    struct DirGuard(*mut libc::DIR);
    impl Drop for DirGuard {
        fn drop(&mut self) {
            unsafe {
                libc::closedir(self.0);
            }
        }
    }

    let raw = dir_fd.into_raw_fd();
    let dirp = unsafe { libc::fdopendir(raw) };
    if dirp.is_null() {
        unsafe {
            libc::close(raw);
        }
        return;
    }
    let _guard = DirGuard(dirp);
    let fd = unsafe { libc::dirfd(dirp) };
    if fd < 0 {
        return;
    }

    let mut names: Vec<CString> = Vec::new();
    loop {
        let ent = unsafe { libc::readdir(dirp) };
        if ent.is_null() {
            break;
        }
        let name_bytes = unsafe { CStr::from_ptr((*ent).d_name.as_ptr()).to_bytes() };
        if name_bytes == b"." || name_bytes == b".." {
            continue;
        }
        if let Ok(c_name) = CString::new(name_bytes) {
            names.push(c_name);
        }
    }

    for c_name in names {
        let mut st: libc::stat = unsafe { std::mem::zeroed() };
        if unsafe { libc::fstatat(fd, c_name.as_ptr(), &mut st, libc::AT_SYMLINK_NOFOLLOW) } != 0 {
            continue;
        }
        if (st.st_mode & libc::S_IFMT) == libc::S_IFDIR {
            let child_fd = unsafe {
                libc::openat(
                    fd,
                    c_name.as_ptr(),
                    libc::O_RDONLY | libc::O_NOFOLLOW | libc::O_DIRECTORY | libc::O_CLOEXEC,
                )
            };
            if child_fd >= 0 {
                remove_dir_contents_nofollow(unsafe {
                    std::os::fd::OwnedFd::from_raw_fd(child_fd)
                });
                unsafe {
                    libc::unlinkat(fd, c_name.as_ptr(), libc::AT_REMOVEDIR);
                }
            }
        } else {
            unsafe {
                libc::unlinkat(fd, c_name.as_ptr(), 0);
            }
        }
    }
}

#[cfg(target_os = "macos")]
fn purge_apple_python_slot_cache_in_home(home: &Path, mount_path: &Path) {
    use std::ffi::CString;
    use std::os::fd::{AsRawFd, FromRawFd, OwnedFd};
    use std::os::unix::ffi::OsStrExt;

    let Ok(c_home) = CString::new(home.as_os_str().as_bytes()) else {
        return;
    };
    let home_raw = unsafe {
        libc::open(
            c_home.as_ptr(),
            libc::O_RDONLY | libc::O_DIRECTORY | libc::O_CLOEXEC,
        )
    };
    if home_raw < 0 {
        return;
    }
    let home_fd = unsafe { OwnedFd::from_raw_fd(home_raw) };

    // Strictly verify every ancestor component below $HOME with O_NOFOLLOW | O_DIRECTORY.
    let Some(lib_fd) = open_dir_nofollow(home_fd.as_raw_fd(), std::ffi::OsStr::new("Library"))
    else {
        return;
    };
    let Some(caches_fd) = open_dir_nofollow(lib_fd.as_raw_fd(), std::ffi::OsStr::new("Caches"))
    else {
        return;
    };
    let Some(base_fd) = open_dir_nofollow(
        caches_fd.as_raw_fd(),
        std::ffi::OsStr::new("com.apple.python"),
    ) else {
        return;
    };

    let canon = std::fs::canonicalize(mount_path).ok();
    let second = canon.as_deref().filter(|c| *c != mount_path);
    for candidate in [Some(mount_path), second] {
        let Some(p) = candidate else {
            continue;
        };
        let stripped = p.strip_prefix("/").unwrap_or(p);
        let mut comps: Vec<&std::ffi::OsStr> = Vec::new();
        let mut valid = true;
        for c in stripped.components() {
            match c {
                std::path::Component::Normal(name) => comps.push(name),
                _ => {
                    valid = false;
                    break;
                }
            }
        }
        if !valid || comps.is_empty() {
            continue;
        }

        let mut parent_fd_owned: Option<OwnedFd> = None;
        let mut ok = true;
        for comp in &comps[..comps.len() - 1] {
            let cur_raw = parent_fd_owned
                .as_ref()
                .map_or_else(|| base_fd.as_raw_fd(), |f| f.as_raw_fd());
            match open_dir_nofollow(cur_raw, comp) {
                Some(next_fd) => parent_fd_owned = Some(next_fd),
                None => {
                    ok = false;
                    break;
                }
            }
        }
        if !ok {
            continue;
        }
        let leaf = comps[comps.len() - 1];
        let parent_raw = parent_fd_owned
            .as_ref()
            .map_or_else(|| base_fd.as_raw_fd(), |f| f.as_raw_fd());
        let Some(target_fd) = open_dir_nofollow(parent_raw, leaf) else {
            continue;
        };
        remove_dir_contents_nofollow(target_fd);
        if let Ok(c_leaf) = CString::new(leaf.as_bytes()) {
            unsafe {
                libc::unlinkat(parent_raw, c_leaf.as_ptr(), libc::AT_REMOVEDIR);
            }
        }
    }
}

#[cfg(target_os = "macos")]
fn purge_apple_python_slot_cache(mount_path: &Path) {
    let Some(home) = std::env::var_os("HOME") else {
        return;
    };
    purge_apple_python_slot_cache_in_home(Path::new(&home), mount_path);
}

#[cfg(target_os = "macos")]
fn token_mentions_python(token: &str) -> bool {
    let lower = token.to_ascii_lowercase();
    let base = Path::new(&lower)
        .file_name()
        .and_then(|n| n.to_str())
        .unwrap_or(&lower);
    base == "python"
        || base.starts_with("python3")
        || base.starts_with("python2")
        || base == "pytest"
        || base == "pip"
        || base.starts_with("pip3")
        || base == "uv"
        || base == "tox"
        || lower.ends_with(".py")
}

#[cfg(target_os = "macos")]
fn command_or_repo_involves_python(
    repo_root: &Path,
    program: &str,
    args: &[String],
    eff_env: &BTreeMap<String, String>,
) -> bool {
    let prog_base = Path::new(program)
        .file_name()
        .and_then(|n| n.to_str())
        .unwrap_or(program)
        .to_ascii_lowercase();
    if matches!(prog_base.as_str(), "sh" | "bash" | "zsh")
        || eff_env.contains_key("PYTHONPATH")
        || eff_env.contains_key("VIRTUAL_ENV")
        || repo_root.join("pyproject.toml").is_file()
        || repo_root.join("setup.py").is_file()
        || repo_root.join("requirements.txt").is_file()
        || repo_root.join(".venv").is_dir()
    {
        return true;
    }
    let arg_matches = |s: &str| {
        s.split(|c: char| {
            c.is_ascii_whitespace() || matches!(c, ';' | '&' | '|' | '(' | ')' | '\"' | '=' | '\'')
        })
        .any(token_mentions_python)
    };
    arg_matches(program) || args.iter().any(|a| arg_matches(a))
}

/// Locate the most recent cached artifact directory for `delta` (walking its first-parent chain).
pub fn find_artifact_cache_dir(store: &VepoStore, delta: &Delta) -> Option<PathBuf> {
    let art_root = store.vepo_dir().join("artifacts");
    let direct = art_root.join(delta.id.as_str());
    if direct.is_dir() {
        return Some(direct);
    }
    let mut cur_parent = delta.parents.first().cloned();
    let mut hops = 0;
    while let Some(pid) = cur_parent {
        if hops >= 16 {
            break;
        }
        let candidate = art_root.join(pid.as_str());
        if candidate.is_dir() {
            return Some(candidate);
        }
        cur_parent = store
            .get_delta(&pid)
            .ok()
            .and_then(|d| d.parents.first().cloned());
        hops += 1;
    }
    None
}

/// High-level closed-loop execution:
/// 1. Mounts `Base ⊕ Δ` (plus any cached per-Delta build artifacts) via the chosen `Projector`
/// 2. Auto-injects deterministic `VEPO_DELTA`, `VEPO_SLOT`, `VEPO_PORT_OFFSET` env vars
/// 3. Runs optional `on_mount` hook
/// 4. Executes `program args...` with write isolation
/// 5. Captures writes and classifies them via `SplitPlaneClassifier`:
///    - Source Plane writes -> automatically lifted via Tree-sitter / Tier-2 hunks into a new child `Delta`
///    - Cacheable Build Artifacts (`dist/`, `build/`, `*.tsbuildinfo`) -> persisted in `.vepo/artifacts/<delta_id>/`
///    - Ephemeral runtime junk -> discarded
/// 6. Releases the checkout or retains a failed native capture for recovery.
#[allow(clippy::too_many_arguments)]
pub fn run_in_virtual_checkout(
    projector: &dyn Projector,
    store: &VepoStore,
    repo_root: &Path,
    delta: &Delta,
    ref_to_update: Option<&str>,
    program: &str,
    args: &[String],
    extra_env: &BTreeMap<String, String>,
    opts: &MountOpts,
    capture_to_delta: bool,
) -> Result<RunOutcome, ProjectError> {
    #[cfg(test)]
    {
        static TEST_DATA_DIR: std::sync::OnceLock<tempfile::TempDir> = std::sync::OnceLock::new();
        if std::env::var_os("VEPO_DATA_DIR").is_none() {
            let dir = TEST_DATA_DIR.get_or_init(|| tempfile::TempDir::new().unwrap());
            std::env::set_var("VEPO_DATA_DIR", dir.path());
        }
    }
    let t_total = std::time::Instant::now();
    let run_op_id = vepo_core::events::new_op_id();
    let view = VirtualView::for_delta(repo_root, delta, store.cas());
    let mut mount_opts = opts.clone();
    mount_opts.capture_writes = capture_to_delta;
    // Validate the actual projector too. Library callers may bypass admission.
    projector
        .execution_site()
        .validate(&mount_opts, capture_to_delta)
        .map_err(ProjectError::Backend)?;
    let native_capture = capture_to_delta && projector.can_quarantine_capture();
    if native_capture {
        // Only live leases can replace the baseline with their journal.
        mount_opts.skip_pre_snapshot = false;
    }
    if mount_opts.artifact_overlay_dir.is_none()
        && (capture_to_delta || ref_to_update.is_some() || opts.keep_artifacts)
    {
        mount_opts.artifact_overlay_dir = find_artifact_cache_dir(store, delta);
    }
    let t_mount = std::time::Instant::now();
    let checkout = projector.mount(&view, &mount_opts)?;
    let mount_us = t_mount.elapsed().as_micros() as u64;
    trace_slot_phase("run_mount_total", t_mount);
    let t_env_setup = std::time::Instant::now();
    let cold_ms = checkout.cold_ms;
    let mount_ms = checkout.mount_ms;
    let warmth = checkout.warmth;

    // Auto-inject deterministic per-slot isolation env vars (`VEPO_DELTA`, `VEPO_DELTA_ID`,
    // `VEPO_BASE_OID`, `VEPO_SLOT`, `VEPO_PORT_OFFSET`, `COMPOSE_PROJECT_NAME`).
    let canon_repo = std::fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let repo_hash8 = cargo_target::repo_hash8(&canon_repo);
    let repo_hash8 = repo_hash8.as_str();
    let compose_project = format!("vepo-{repo_hash8}-slot-{}", checkout.slot_index);
    let port_offset = checkout.slot_index * 100;
    let delta_label = ref_to_update
        .or(opts.delta_name.as_deref())
        .map(str::to_string);

    let mut eff_env = extra_env.clone();
    eff_env
        .entry("VEPO_SLOT".to_string())
        .or_insert_with(|| checkout.slot_index.to_string());
    eff_env
        .entry("VEPO_PORT_OFFSET".to_string())
        .or_insert_with(|| port_offset.to_string());
    eff_env
        .entry("VEPO_DELTA_ID".to_string())
        .or_insert_with(|| delta.id.0.clone());
    eff_env
        .entry("VEPO_BASE_OID".to_string())
        .or_insert_with(|| delta.base.git_oid.clone());
    eff_env
        .entry("COMPOSE_PROJECT_NAME".to_string())
        .or_insert_with(|| compose_project.clone());
    let port_overrides = if projector.use_host_port_overrides() {
        prepare_port_offset_overrides(repo_root, checkout.slot_index)
    } else {
        BTreeMap::new()
    };
    for (k, v) in &port_overrides {
        eff_env.entry(k.clone()).or_insert_with(|| v.clone());
    }
    // Prevent `pnpm` from attempting to rewrite `.bin` shims due to relocated slot path.
    eff_env
        .entry("pnpm_config_verify_deps_before_run".to_string())
        .or_insert_with(|| "false".to_string());
    // For Python repos, prepend the slot's own source roots to `PYTHONPATH` so parallel workers
    // import their own edited source instead of a host `.venv` editable `.pth` install.
    if repo_root.join("pyproject.toml").is_file()
        || repo_root.join("setup.py").is_file()
        || repo_root.join(".venv").is_dir()
    {
        let mut py_roots = vec![checkout.mount_path.display().to_string()];
        let slot_src = checkout.mount_path.join("src");
        if slot_src.is_dir() {
            py_roots.insert(0, slot_src.display().to_string());
        }
        let existing_py = eff_env
            .get("PYTHONPATH")
            .cloned()
            .or_else(|| std::env::var("PYTHONPATH").ok())
            .unwrap_or_default();
        if !existing_py.is_empty() {
            py_roots.push(existing_py);
        }
        eff_env.insert("PYTHONPATH".to_string(), py_roots.join(":"));
    }
    python_venv::isolate_venv_env(repo_root, &checkout.mount_path, &mut eff_env);
    // Prevent stale Python bytecode caches (notably macOS Apple Python's
    // `~/Library/Caches/com.apple.python/<abs-slot-path>/`) from serving stale `.pyc` files when
    // two Deltas reuse the same Slot path within the same wall-clock second with equal file size.
    // Use `PYTHONDONTWRITEBYTECODE=1` rather than `PYTHONPYCACHEPREFIX` so CPython still reads
    // precompiled stdlib and site-packages `.pyc` files at native speed.
    let has_pycache_prefix = eff_env
        .get("PYTHONPYCACHEPREFIX")
        .is_some_and(|v| !v.is_empty())
        || (!eff_env.contains_key("PYTHONPYCACHEPREFIX")
            && std::env::var_os("PYTHONPYCACHEPREFIX").is_some_and(|v| !v.is_empty()));
    let has_dont_write_bytecode = eff_env.contains_key("PYTHONDONTWRITEBYTECODE")
        || std::env::var_os("PYTHONDONTWRITEBYTECODE").is_some();
    if !has_pycache_prefix && !has_dont_write_bytecode {
        eff_env.insert("PYTHONDONTWRITEBYTECODE".to_string(), "1".to_string());
    }
    #[cfg(target_os = "macos")]
    {
        let dont_write_active = eff_env
            .get("PYTHONDONTWRITEBYTECODE")
            .is_some_and(|v| !v.is_empty())
            || (!eff_env.contains_key("PYTHONDONTWRITEBYTECODE")
                && std::env::var_os("PYTHONDONTWRITEBYTECODE").is_some_and(|v| !v.is_empty()));
        if dont_write_active
            && !has_pycache_prefix
            && command_or_repo_involves_python(repo_root, program, args, &eff_env)
        {
            purge_apple_python_slot_cache(&checkout.mount_path);
        }
    }
    // A nested private run inherits the *caller's* Cargo paths. Cargo's lock
    // serializes builds, but an earlier checkout can look fresh against a
    // later checkout's dep-info. Use the numbered lock held by this checkout.
    // Diagnostics already supply a disposable target through extra_env.
    let private = !capture_to_delta
        && matches!(
            projector.execution_site(),
            execution::ExecutionSite::NativeDirectory
        );
    let inherited_target = std::env::var_os("CARGO_TARGET_DIR").is_some();
    let rust_repo = repo_root.join("Cargo.toml").is_file();
    if private {
        // A nested manifest or Cargo config may redirect intermediates even
        // when there is no manifest at the repository root.
        let target = eff_env
            .get("CARGO_TARGET_DIR")
            .map(std::path::PathBuf::from)
            .unwrap_or_else(|| cargo_target::cargo_target_slot_dir(repo_root, checkout.slot_index));
        eff_env.extend(cargo_target::private_cargo_env(&target));
    } else if rust_repo && !eff_env.contains_key("CARGO_TARGET_DIR") && !inherited_target {
        let cargo_dir = cargo_target::prepare_slot_cargo_target_dir(repo_root, checkout.slot_index);
        eff_env.insert(
            "CARGO_TARGET_DIR".to_string(),
            cargo_dir.display().to_string(),
        );
    }
    // Ecosystem build-cache parity: persist Go, C/C++ (ccache), and Gradle caches outside skeletons
    // so incremental builds survive across new base commits and parallel slots.
    let vepo_cache_home = cache_prune::vepo_cache_home();
    if repo_root.join("go.mod").is_file()
        && !eff_env.contains_key("GOCACHE")
        && std::env::var_os("GOCACHE").is_none()
    {
        let go_dir = vepo_cache_home.join("go-build").join(repo_hash8);
        let _ = std::fs::create_dir_all(&go_dir);
        eff_env.insert("GOCACHE".to_string(), go_dir.display().to_string());
    }
    if (repo_root.join("CMakeLists.txt").is_file() || repo_root.join("Makefile").is_file())
        && !eff_env.contains_key("CCACHE_DIR")
        && std::env::var_os("CCACHE_DIR").is_none()
    {
        let cc_dir = vepo_cache_home.join("ccache").join(repo_hash8);
        let _ = std::fs::create_dir_all(&cc_dir);
        eff_env.insert("CCACHE_DIR".to_string(), cc_dir.display().to_string());
    }
    if (repo_root.join("build.gradle").is_file() || repo_root.join("build.gradle.kts").is_file())
        && !eff_env.contains_key("GRADLE_USER_HOME")
        && std::env::var_os("GRADLE_USER_HOME").is_none()
    {
        let gr_dir = vepo_cache_home.join("gradle").join(repo_hash8);
        let _ = std::fs::create_dir_all(&gr_dir);
        eff_env.insert("GRADLE_USER_HOME".to_string(), gr_dir.display().to_string());
    }
    if let Some(ref dname) = delta_label {
        eff_env
            .entry("VEPO_DELTA".to_string())
            .or_insert_with(|| dname.clone());
    }

    let mut auto_manifest_to_clean: Option<PathBuf> = None;
    let mut recorded_exec_us: u64 = 0;
    let mut recorded_exit_class = vepo_core::events::ExitClass::Error;

    let mut new_delta_id = None;
    let mut child_exit = None;
    let mut started = false;
    let body_res: Result<RunOutcome, ProjectError> = (|| {
        // Start declarative per-slot ephemeral services (0-overhead fast path when empty).
        let _service_lease = ServiceLease::start(repo_root, checkout.slot_index, &opts.services)?;
        for (k, v) in _service_lease.env() {
            eff_env.insert(k.clone(), v.clone());
        }

        // Write structured runtime manifest so agents, test runners, and preview tools can verify
        // exact revision, slot, Compose project, and active service endpoints.
        let manifest_path = if let Some(explicit) = &opts.manifest_path {
            explicit.clone()
        } else {
            let dir = store.vepo_dir().join("manifests");
            let _ = std::fs::create_dir_all(&dir);
            let p = dir.join(format!(
                "slot-{}-{}.json",
                checkout.slot_index,
                std::process::id()
            ));
            auto_manifest_to_clean = Some(p.clone());
            p
        };
        if let Some(parent) = manifest_path.parent() {
            let _ = std::fs::create_dir_all(parent);
        }
        let manifest_json = serde_json::json!({
            "repo_root": canon_repo.display().to_string(),
            "delta_name": delta_label,
            "delta_id": delta.id.0,
            "base_oid": delta.base.git_oid,
            "slot_index": checkout.slot_index,
            "mount_path": checkout.mount_path.display().to_string(),
            "port_offset": port_offset,
            "compose_project": eff_env.get("COMPOSE_PROJECT_NAME").cloned().unwrap_or(compose_project),
            "services": _service_lease.env(),
        });
        if let Ok(raw) = serde_json::to_string_pretty(&manifest_json) {
            let _ = std::fs::write(&manifest_path, raw);
            eff_env
                .entry("VEPO_MANIFEST".to_string())
                .or_insert_with(|| manifest_path.display().to_string());
        }
        let run_hook = |hook: &str| -> Result<(), ProjectError> {
            let mut command = std::process::Command::new("sh");
            command
                .args(["-c", hook])
                .env("VEPO_MOUNT_PATH", &checkout.mount_path)
                .env("VEPO_SLOT", checkout.slot_index.to_string());
            if !capture_to_delta {
                // Relative hook writes must stay in the disposable checkout.
                let status = command
                    .current_dir(&checkout.mount_path)
                    .envs(&eff_env)
                    .status()?;
                if !status.success() {
                    return Err(ProjectError::Backend(format!(
                        "checkout hook failed: {status}"
                    )));
                }
            } else {
                let _ = command.status();
            }
            Ok(())
        };
        started = true;
        if let Some(hook) = &opts.on_mount_hook {
            run_hook(hook)?;
        }

        trace_slot_phase("run_env_setup", t_env_setup);
        let t_exec = std::time::Instant::now();
        let exec = projector.exec(&checkout, program, args, &eff_env, &opts.readonly_paths)?;
        trace_slot_phase("run_exec_total", t_exec);
        child_exit = Some(exec.exit_code);
        recorded_exec_us = exec.duration_us;
        recorded_exit_class = vepo_core::events::ExitClass::from_exit_code(exec.exit_code);

        let auxiliary_digest = if let Some(files) = projector.auxiliary_files() {
            let mut hash = blake3::Hasher::new();
            serde_json::to_writer(&mut hash, &(files, &port_overrides, _service_lease.env()))
                .map_err(|e| ProjectError::Backend(e.to_string()))?;
            Some(hash.finalize().to_hex().to_string())
        } else {
            None
        };
        let inputs_changed = projector.inputs_changed(&checkout)?;
        let input_digest = if inputs_changed.is_some() {
            // Hash the original ordered manifest, never the tree left by the command.
            let mut hash = blake3::Hasher::new();
            serde_json::to_writer(&mut hash, &checkout.pre_snapshot)
                .map_err(|e| ProjectError::Backend(e.to_string()))?;
            Some(hash.finalize().to_hex().to_string())
        } else {
            None
        };
        let mut source_files_lifted = Vec::new();
        let mut artifact_files_ignored = Vec::new();
        let mut cacheable_artifacts: Vec<(String, Vec<u8>)> = Vec::new();
        let mut deleted_cacheable_artifacts: Vec<String> = Vec::new();

        // Under `--no-capture`, still persist cacheable build artifacts (`dist/`, `*.tsbuildinfo`)
        // for named Deltas while lifting 0 source files (`lifted=0`), so iterative test runs
        // don't need to rebuild upstream workspace `dist/` on every invocation.
        let preserve_artifacts =
            opts.keep_artifacts || (!capture_to_delta && ref_to_update.is_some());
        if capture_to_delta || preserve_artifacts {
            let t_save = std::time::Instant::now();
            let mut save_added: u32 = 0;
            let mut save_modified: u32 = 0;
            let mut save_deleted: u32 = 0;
            let mut save_tiers: BTreeMap<
                vepo_core::events::Language,
                vepo_core::events::TierCounts,
            > = BTreeMap::new();
            let save_res: Result<(), ProjectError> = (|| {
                let refused = |moved: HeadMoved| {
                    let name = delta_label.as_deref().unwrap_or(&delta.id.0);
                    ProjectError::SlotHeadMoved(moved.message(&checkout.mount_path, name))
                };
                let stamp = capture_to_delta
                    .then(|| CaptureStamp::begin(&checkout, &delta.base.git_oid))
                    .transpose()
                    .map_err(refused)?;
                let native_git =
                    native_capture && mac_skeleton::is_full_git_oid(&delta.base.git_oid);
                if native_git {
                    slot_head::check_slot_index(&checkout.mount_path)?;
                }
                let t_cap = std::time::Instant::now();
                let raw_writes = projector.capture_writes(&checkout)?;
                trace_slot_phase("run_capture_writes", t_cap);
                let t_lift = std::time::Instant::now();
                if let Some(stamp) = &stamp {
                    stamp
                        .verify(&checkout, &delta.base.git_oid)
                        .map_err(refused)?;
                }
                artifact_files_ignored.extend(raw_writes.ignored_artifacts);
                if raw_writes.writes.is_empty() {
                    return Ok(());
                }
                let classifier =
                    SplitPlaneClassifier::for_checkout(&checkout.mount_path, repo_root);
                let rule =
                    local_files::DisposableRule::new(&classifier, repo_root, &delta.base.git_oid);
                // Hold a shared GC publication lock across `lift_file` (`cas.put`) through
                // `put_delta_and_set_ref` so a concurrent `vepo gc` cannot sweep newly written
                // CAS blobs before the referencing Delta is committed to SQLite.
                let _pub_guard = store.acquire_pub_lock()?;
                let mut next_ops: Vec<DeltaOp> = delta.ops.clone();
                // Precompute per-path existence in `delta` in memory so large saves
                // never pay an extra Git/CAS `view.read_file` per changed file.
                let mut delta_path_exists: std::collections::HashMap<&str, bool> =
                    std::collections::HashMap::with_capacity(delta.ops.len());
                for op in &delta.ops {
                    let exists = !matches!(op.op, vepo_core::OpKind::DeleteFile);
                    delta_path_exists.insert(op.path.as_str(), exists);
                }

                // Resolve tracked status and link identity from the pinned tree.
                // Never classify a failed Git read as an untracked artifact.
                use reconcile::source::{self, Leaf};
                let repo = if native_git {
                    Some(
                        source::open_repo(repo_root)
                            .map_err(|e| ProjectError::Backend(e.to_string()))?,
                    )
                } else {
                    None
                };
                let tree = repo
                    .as_ref()
                    .map(|r| source::open_tree(r, &delta.base.git_oid))
                    .transpose()?;
                let mut expected = BTreeMap::new();
                for w in raw_writes.writes {
                    if opts.sync_files.iter().any(|s| s == &w.path) {
                        artifact_files_ignored.push(w.path);
                        continue;
                    }
                    let original = if let Some(tree) = &tree {
                        source::read_leaf(tree, &w.path)?
                    } else {
                        vepo_direct::source::read_base(
                            repo_root,
                            Some(&delta.base.git_oid),
                            &w.path,
                        )?
                    };
                    let had_base = original != Leaf::Absent;
                    let is_tracked = had_base || delta_path_exists.contains_key(w.path.as_str());
                    if !is_tracked && rule.skips_untracked_artifact(&w.path) {
                        if classifier.is_cacheable_build_artifact(&w.path) {
                            if let Some(bytes) = w.content {
                                cacheable_artifacts.push((w.path.clone(), bytes));
                            } else {
                                deleted_cacheable_artifacts.push(w.path.clone());
                            }
                        }
                        artifact_files_ignored.push(w.path);
                        continue;
                    }
                    if !capture_to_delta {
                        continue;
                    }
                    let existed_before = delta_path_exists
                        .get(w.path.as_str())
                        .copied()
                        .unwrap_or(had_base);
                    let disk = match (w.symlink_target, w.content) {
                        (Some(target), _) => Leaf::Link(target.into_bytes()),
                        (None, Some(bytes)) => Leaf::File(bytes, w.executable),
                        (None, None) => Leaf::Absent,
                    };
                    let exists_after = disk != Leaf::Absent;
                    if native_git {
                        expected.insert(w.path.clone(), disk.entry());
                    }
                    let lifted = disk.lift_from(&w.path, &original, store)?;
                    match (existed_before, exists_after) {
                        (false, true) => save_added = save_added.saturating_add(1),
                        (true, true) => save_modified = save_modified.saturating_add(1),
                        (true, false) => save_deleted = save_deleted.saturating_add(1),
                        (false, false) => {}
                    }
                    if had_base && exists_after {
                        vepo_core::events::accumulate_lifted_tiers(
                            &mut save_tiers,
                            &w.path,
                            &lifted,
                            &delta.ops,
                        );
                    }
                    next_ops.retain(|op| op.path != w.path);
                    next_ops.extend(lifted);
                    source_files_lifted.push(w.path);
                }

                let target_artifact_delta_id = if !source_files_lifted.is_empty() {
                    let next_delta = Delta::new(
                        vec![delta.id.clone()],
                        delta.base.clone(),
                        next_ops,
                        delta.conflicts.clone(),
                        Provenance::new("vepo-run", format!("exec: {program} {}", args.join(" "))),
                    );
                    store.put_delta(&next_delta)?;
                    if let Some(repo) = &repo {
                        let saved = store.get_delta(&next_delta.id)?;
                        if saved.base != delta.base || saved.ops != next_delta.ops {
                            return Err(ProjectError::Backend(
                                "stored Delta differs from capture".into(),
                            ));
                        }
                        let base = source::Base::open(repo, &saved.base.git_oid, store.cas())?;
                        let mut by_path: BTreeMap<String, Vec<DeltaOp>> = BTreeMap::new();
                        for op in saved.ops {
                            by_path.entry(op.path.clone()).or_default().push(op);
                        }
                        for (path, entry) in expected {
                            let ops = by_path.get(&path).map(Vec::as_slice).unwrap_or_default();
                            if base.project(&path, ops)?.entry() != entry {
                                return Err(ProjectError::Backend(format!(
                                    "saved Delta does not reproduce {path}"
                                )));
                            }
                        }
                        if let Some(stamp) = &stamp {
                            stamp
                                .verify(&checkout, &delta.base.git_oid)
                                .map_err(refused)?;
                        }
                    }
                    if let Some(r) = ref_to_update {
                        store.cas_ref(r, &delta.id, &next_delta.id)?;
                    }
                    new_delta_id = Some(next_delta.id.0.clone());
                    next_delta.id.0
                } else {
                    delta.id.0.clone()
                };

                // Persist cacheable build artifacts (`dist/`, `build/`, `*.tsbuildinfo`) under `.vepo/artifacts/<delta_id>/`
                if !cacheable_artifacts.is_empty() || !deleted_cacheable_artifacts.is_empty() {
                    let art_dir = store
                        .vepo_dir()
                        .join("artifacts")
                        .join(&target_artifact_delta_id);
                    let _ = std::fs::create_dir_all(&art_dir);
                    if target_artifact_delta_id != delta.id.0 {
                        if let Some(prev_art_dir) = &mount_opts.artifact_overlay_dir {
                            if prev_art_dir.is_dir() && prev_art_dir != &art_dir {
                                for entry in
                                    walkdir::WalkDir::new(prev_art_dir).into_iter().flatten()
                                {
                                    if !entry.file_type().is_file() {
                                        continue;
                                    }
                                    if let Ok(rel_p) = entry.path().strip_prefix(prev_art_dir) {
                                        let dst = art_dir.join(rel_p);
                                        if let Some(p) = dst.parent() {
                                            let _ = std::fs::create_dir_all(p);
                                        }
                                        let _ = copy_or_clonefile(entry.path(), &dst);
                                    }
                                }
                            }
                        }
                    }
                    for rel in &deleted_cacheable_artifacts {
                        if let Ok(clean) = vepo_core::validate_rel_path(rel) {
                            let _ = std::fs::remove_file(art_dir.join(&clean));
                        }
                    }
                    for (rel, bytes) in cacheable_artifacts {
                        if let Ok(clean) = vepo_core::validate_rel_path(&rel) {
                            let dst = art_dir.join(&clean);
                            if let Some(p) = dst.parent() {
                                let _ = std::fs::create_dir_all(p);
                            }
                            let _ = std::fs::write(&dst, &bytes);
                        }
                    }
                }
                trace_slot_phase("run_lift_commit", t_lift);
                Ok(())
            })();
            if capture_to_delta {
                let save_dur_us = t_save.elapsed().as_micros() as u64;
                match &save_res {
                    Ok(()) => {
                        if save_added > 0 || save_modified > 0 || save_deleted > 0 {
                            vepo_core::events::record_save(
                                Some(repo_root),
                                Some(&run_op_id),
                                vepo_core::events::SaveOrigin::Run,
                                vepo_core::events::Outcome::Ok,
                                save_dur_us,
                                save_added,
                                save_modified,
                                save_deleted,
                                save_tiers,
                            );
                        }
                    }
                    Err(e) => {
                        vepo_core::events::record_save(
                            Some(repo_root),
                            Some(&run_op_id),
                            vepo_core::events::SaveOrigin::Run,
                            outcome_from_project_error(e),
                            save_dur_us,
                            save_added,
                            save_modified,
                            save_deleted,
                            save_tiers,
                        );
                    }
                }
            }
            save_res?;
        }

        if let Some(hook) = &opts.on_teardown_hook {
            run_hook(hook)?;
            if native_capture && mac_skeleton::is_full_git_oid(&delta.base.git_oid) {
                slot_head::check_slot_index(&checkout.mount_path)?;
            }
            // A native unmount compares its new scan with the capture,
            // so hook writes cannot silently become part of the reset list.
        }

        Ok(RunOutcome {
            exec,
            cold_ms,
            mount_ms,
            source_files_lifted,
            artifact_files_ignored,
            new_delta_id: new_delta_id.take(),
            inputs_changed,
            input_digest,
            auxiliary_digest,
        })
    })();

    let t_unmount = std::time::Instant::now();
    // Keep the lock through quarantine, even if unmount consumed the checkout.
    let result = if native_capture && started {
        let _lock = checkout.slot_lock.clone();
        let root = checkout.mount_path.clone();
        match body_res {
            Err(e) => Err(capture_failure(
                &root,
                child_exit,
                new_delta_id.as_deref(),
                e,
            )),
            Ok(out) => match projector.unmount(checkout) {
                Ok(()) => Ok(out),
                Err(e) => Err(capture_failure(
                    &root,
                    child_exit,
                    out.new_delta_id.as_deref(),
                    e,
                )),
            },
        }
    } else {
        let unmount = projector.unmount(checkout);
        body_res.and_then(|out| unmount.map(|_| out))
    };
    trace_slot_phase("run_unmount_total", t_unmount);
    if let Some(p) = auto_manifest_to_clean {
        let _ = std::fs::remove_file(p);
    }
    let total_us = t_total.elapsed().as_micros() as u64;
    vepo_core::events::record_run_with_context(
        Some(repo_root),
        &run_op_id,
        opts.parent_op_id.as_deref(),
        total_us,
        recorded_exec_us,
        mount_us,
        warmth,
        projector.run_context(),
        false,
        capture_to_delta,
        recorded_exit_class,
    );
    result
}

fn capture_failure(
    root: &Path,
    exit: Option<i32>,
    saved: Option<&str>,
    cause: ProjectError,
) -> ProjectError {
    let child = exit.map_or_else(
        || "child exit unknown".into(),
        |code| format!("child exit {code}"),
    );
    let status = match saved {
        Some(id) => format!("{child}, saved Delta {id}, cleanup failed"),
        None => format!("{child}, no new Delta confirmed"),
    };
    // Leave the directory and its private index together. A failed save
    // must never call the destructive reset path. The dirty marker was
    // written before the child started and independently blocks reuse.
    let marker = root.join(".vepo-slot-quarantined");
    let recovery = match std::fs::File::create_new(&marker).and_then(|f| f.sync_all()) {
        Ok(()) => format!(
            "Slot held for recovery at {}. Inspect the working files and Git index before retrying.",
            root.display()
        ),
        Err(e) => format!(
            "Could not mark Slot for recovery ({e}). Inspect {} immediately.",
            root.display()
        ),
    };
    ProjectError::CaptureFailed {
        status,
        recovery,
        cause: Box::new(cause),
    }
}

#[cfg(all(unix, not(target_os = "macos")))]
fn shell_escape_os(s: &std::ffi::OsStr) -> String {
    let raw = s.to_string_lossy();
    format!("'{}'", raw.replace('\'', "'\\''"))
}

// Run a command, optionally teeing stdout/stderr live to the terminal while still capturing both.
/// Escape a filesystem path for safe interpolation inside a macOS Seatbelt (SBPL) double-quoted literal.
pub fn escape_sbpl_path(p: &Path) -> String {
    p.to_string_lossy()
        .replace('\\', "\\\\")
        .replace('"', "\\\"")
}

/// Build the macOS Seatbelt profile that denies writes to `repo_root`, the resolved Git dir,
/// and the Git common dir (closing the linked-worktree `.git/hooks` escape), while allowing
/// writes inside `slot_dir` except for declared `readonly_paths`.
pub fn build_macos_seatbelt_profile(
    repo_root: &Path,
    slot_dir: &Path,
    readonly_paths: &[String],
    net_isolate: bool,
) -> Result<String, ProjectError> {
    let canon_repo = std::fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let canon_slot = std::fs::canonicalize(slot_dir).unwrap_or_else(|_| slot_dir.to_path_buf());
    let mut profile = format!(
        "(version 1)\n(allow default)\n(deny file-write* (subpath \"{}\"))\n",
        escape_sbpl_path(&canon_repo)
    );
    if canon_repo != repo_root {
        profile.push_str(&format!(
            "(deny file-write* (subpath \"{}\"))\n",
            escape_sbpl_path(repo_root)
        ));
    }
    // Pure-Rust `.git` / linked-worktree `gitdir:` + `commondir` resolution (~0.05ms vs 17.6ms for 2x `git rev-parse`).
    let mut git_dirs: Vec<PathBuf> = Vec::new();
    let dot_git = canon_repo.join(".git");
    if dot_git.is_dir() {
        git_dirs.push(dot_git);
    } else if dot_git.is_file() {
        if let Ok(raw) = std::fs::read_to_string(&dot_git) {
            if let Some(rest) = raw.trim().strip_prefix("gitdir:") {
                let gpath = PathBuf::from(rest.trim());
                let abs_git = if gpath.is_absolute() {
                    gpath
                } else {
                    canon_repo.join(gpath)
                };
                let canon_git = std::fs::canonicalize(&abs_git).unwrap_or(abs_git);
                if let Ok(common_raw) = std::fs::read_to_string(canon_git.join("commondir")) {
                    let cpath = PathBuf::from(common_raw.trim());
                    let abs_common = if cpath.is_absolute() {
                        cpath
                    } else {
                        canon_git.join(cpath)
                    };
                    git_dirs.push(std::fs::canonicalize(&abs_common).unwrap_or(abs_common));
                }
                git_dirs.push(canon_git);
            }
        }
    }
    for canon_g in git_dirs {
        profile.push_str(&format!(
            "(deny file-write* (subpath \"{}\"))\n",
            escape_sbpl_path(&canon_g)
        ));
    }
    profile.push_str(&format!(
        "(allow file-write* (subpath \"{}\"))\n",
        escape_sbpl_path(&canon_slot)
    ));
    if canon_slot != slot_dir {
        profile.push_str(&format!(
            "(allow file-write* (subpath \"{}\"))\n",
            escape_sbpl_path(slot_dir)
        ));
    }
    for ro in readonly_paths {
        let clean_ro = vepo_core::validate_rel_path(ro)?;
        let full_ro = canon_slot.join(&clean_ro);
        profile.push_str(&format!(
            "(deny file-write* (subpath \"{}\"))\n",
            escape_sbpl_path(&full_ro)
        ));
    }
    let private_bases = cache_prune::vepo_cache_home().join("private-bases");
    let canon_private_bases = canonicalize_best_effort(&private_bases);
    profile.push_str(&format!(
        "(deny file-write* (subpath \"{}\"))\n",
        escape_sbpl_path(&private_bases)
    ));
    if canon_private_bases != private_bases {
        profile.push_str(&format!(
            "(deny file-write* (subpath \"{}\"))\n",
            escape_sbpl_path(&canon_private_bases)
        ));
    }
    if net_isolate {
        profile.push_str("(deny network*)\n(allow network* (local ip))\n");
    }
    Ok(profile)
}

fn canonicalize_best_effort(path: &Path) -> PathBuf {
    if let Ok(canon) = std::fs::canonicalize(path) {
        return canon;
    }
    let mut missing_suffix: Vec<std::ffi::OsString> = Vec::new();
    let mut cur = path;
    while let Some(parent) = cur.parent() {
        if let Some(name) = cur.file_name() {
            missing_suffix.push(name.to_os_string());
        } else {
            break;
        }
        if let Ok(mut canon) = std::fs::canonicalize(parent) {
            for comp in missing_suffix.into_iter().rev() {
                canon.push(comp);
            }
            return canon;
        }
        cur = parent;
    }
    path.to_path_buf()
}

#[cfg(target_os = "macos")]
pub const NESTED_SEATBELT_WARNING: &str = "[vepo sandbox] WARNING: outer kernel sandbox blocked nested sandbox-exec; running inside slot without inner Seatbelt";

/// Whether `out` is `sandbox-exec` failing to apply its profile before launching the child.
#[cfg(target_os = "macos")]
pub fn seatbelt_apply_refused(out: &std::process::Output) -> bool {
    out.status.code() == Some(71)
        && String::from_utf8_lossy(&out.stderr).contains("sandbox_apply: Operation not permitted")
}

/// Whether this process already runs inside a kernel sandbox that refuses a second Seatbelt
/// profile. Probed once with a benign `/usr/bin/true`, never from a user command's output.
#[cfg(target_os = "macos")]
pub fn macos_nested_seatbelt_blocked() -> bool {
    static BLOCKED: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    *BLOCKED.get_or_init(|| {
        std::process::Command::new("sandbox-exec")
            .args(["-p", "(version 1)(allow default)", "/usr/bin/true"])
            .stdin(std::process::Stdio::null())
            .output()
            .map(|o| seatbelt_apply_refused(&o))
            .unwrap_or(false)
    })
}

/// Whether the kernel refuses to apply exactly `profile` in `dir`, probed with benign
/// `/usr/bin/true` so child stdout/stderr can never spoof an unsandboxed retry.
#[cfg(target_os = "macos")]
pub fn macos_seatbelt_profile_blocked(profile: &str, dir: &Path) -> bool {
    std::process::Command::new("sandbox-exec")
        .args(["-p", profile, "/usr/bin/true"])
        .current_dir(dir)
        .stdin(std::process::Stdio::null())
        .output()
        .map(|o| seatbelt_apply_refused(&o))
        .unwrap_or(false)
}

/// Apply a macOS Seatbelt profile directly in the forked child via `sandbox_init` (`pre_exec`),
/// avoiding the ~12-18ms `/usr/bin/sandbox-exec` process spawn while enforcing the exact same
/// kernel Seatbelt profile.
///
/// When `fail_closed` is `true` (e.g. `--readonly` or `--net-isolate` was requested), nested
/// `Operation not permitted` fails rather than silently running unsandboxed.
///
/// SAFETY: Callers MUST only use this from single-threaded processes (or when no other threads
/// are running), because `sandbox_init` may allocate inside `libsystem_sandbox` after `fork()`.
#[cfg(target_os = "macos")]
pub fn apply_macos_seatbelt_pre_exec(
    cmd: &mut std::process::Command,
    profile: String,
    fail_closed: bool,
) -> Result<(), ProjectError> {
    use std::ffi::CString;
    use std::os::unix::process::CommandExt;

    extern "C" {
        fn sandbox_init(
            profile: *const libc::c_char,
            flags: u64,
            errorbuf: *mut *mut libc::c_char,
        ) -> libc::c_int;
        fn sandbox_free_error(errorbuf: *mut libc::c_char);
    }

    let c_profile = CString::new(profile)
        .map_err(|e| ProjectError::Backend(format!("invalid seatbelt profile: {e}")))?;
    // SAFETY: `c_profile` is owned by the closure and lives until `execve`. Callers ensure
    // single-threaded invocation before `fork()`.
    unsafe {
        cmd.pre_exec(move || {
            let mut errbuf: *mut libc::c_char = std::ptr::null_mut();
            let rc = sandbox_init(c_profile.as_ptr(), 0, &mut errbuf);
            if rc == 0 {
                return Ok(());
            }
            let mut is_nested = false;
            let mut err_msg = String::from("sandbox_init failed");
            if !errbuf.is_null() {
                if let Ok(s) = std::ffi::CStr::from_ptr(errbuf).to_str() {
                    if s.contains("Operation not permitted") {
                        is_nested = true;
                    }
                    err_msg = format!("sandbox_init failed: {s}");
                }
                sandbox_free_error(errbuf);
            }
            if is_nested {
                if fail_closed {
                    // Only raw errno survives the pre_exec error pipe. A custom
                    // PermissionDenied would reach the parent as EINVAL.
                    return Err(std::io::Error::from_raw_os_error(libc::EPERM));
                }
                let warn = b"[vepo sandbox] WARNING: outer kernel sandbox blocked nested sandbox_init; running inside slot without inner Seatbelt\n";
                let _ = libc::write(
                    libc::STDERR_FILENO,
                    warn.as_ptr() as *const libc::c_void,
                    warn.len(),
                );
                return Ok(());
            }
            Err(std::io::Error::new(
                std::io::ErrorKind::PermissionDenied,
                err_msg,
            ))
        });
    }
    Ok(())
}

/// Execute `cmd` with optional interactive PTY / TTY passthrough (`pty`) or pipe-tee streaming (`stream`).
pub fn run_command_exec(
    cmd: &mut std::process::Command,
    stream: bool,
    pty: bool,
) -> std::io::Result<std::process::Output> {
    if !pty {
        return run_command_tee(cmd, stream);
    }
    #[cfg(unix)]
    {
        use std::process::Stdio;
        let stdout_is_tty = unsafe { libc::isatty(libc::STDOUT_FILENO) != 0 };
        if stdout_is_tty {
            cmd.stdin(Stdio::inherit())
                .stdout(Stdio::inherit())
                .stderr(Stdio::inherit());
            let status = cmd.status()?;
            return Ok(std::process::Output {
                status,
                stdout: Vec::new(),
                stderr: Vec::new(),
            });
        }
        // Piped/headless caller explicitly requested `--pty`: wrap via `script` so the child gets a real PTY (`isatty(1) == 1`).
        let prog = cmd.get_program().to_os_string();
        let args: Vec<std::ffi::OsString> = cmd.get_args().map(|a| a.to_os_string()).collect();
        let mut pty_cmd = std::process::Command::new("script");
        pty_cmd.stdin(Stdio::null());
        #[cfg(target_os = "macos")]
        {
            pty_cmd.arg("-q").arg("/dev/null").arg(&prog).args(&args);
        }
        #[cfg(not(target_os = "macos"))]
        {
            let mut joined = shell_escape_os(&prog);
            for a in &args {
                joined.push(' ');
                joined.push_str(&shell_escape_os(a));
            }
            pty_cmd.arg("-qec").arg(joined).arg("/dev/null");
        }
        if let Some(cwd) = cmd.get_current_dir() {
            pty_cmd.current_dir(cwd);
        }
        for (k, v) in cmd.get_envs() {
            if let Some(val) = v {
                pty_cmd.env(k, val);
            } else {
                pty_cmd.env_remove(k);
            }
        }
        run_command_tee(&mut pty_cmd, stream)
    }
    #[cfg(not(unix))]
    {
        run_command_tee(cmd, stream)
    }
}

pub fn run_command_tee(
    cmd: &mut std::process::Command,
    stream: bool,
) -> std::io::Result<std::process::Output> {
    if !stream {
        return cmd.output();
    }
    use std::io::{Read, Write};
    use std::process::Stdio;
    cmd.stdout(Stdio::piped()).stderr(Stdio::piped());
    let mut child = cmd.spawn()?;
    let mut child_out = child.stdout.take();
    let mut child_err = child.stderr.take();

    let t_out = std::thread::spawn(move || -> Vec<u8> {
        let mut captured = Vec::new();
        if let Some(ref mut r) = child_out {
            let mut buf = [0u8; 8192];
            let mut stdout = std::io::stdout();
            while let Ok(n) = r.read(&mut buf) {
                if n == 0 {
                    break;
                }
                let _ = stdout.write_all(&buf[..n]);
                let _ = stdout.flush();
                captured.extend_from_slice(&buf[..n]);
            }
        }
        captured
    });
    let t_err = std::thread::spawn(move || -> Vec<u8> {
        let mut captured = Vec::new();
        if let Some(ref mut r) = child_err {
            let mut buf = [0u8; 8192];
            let mut stderr = std::io::stderr();
            while let Ok(n) = r.read(&mut buf) {
                if n == 0 {
                    break;
                }
                let _ = stderr.write_all(&buf[..n]);
                let _ = stderr.flush();
                captured.extend_from_slice(&buf[..n]);
            }
        }
        captured
    });

    let status = child.wait()?;
    let stdout = t_out.join().unwrap_or_default();
    let stderr = t_err.join().unwrap_or_default();
    Ok(std::process::Output {
        status,
        stdout,
        stderr,
    })
}

#[cfg(unix)]
fn is_lock_file_busy(lock_path: &Path) -> bool {
    use std::os::unix::io::AsRawFd;
    if let Ok(f) = std::fs::OpenOptions::new()
        .read(true)
        .write(true)
        .open(lock_path)
    {
        let rc = unsafe { libc::flock(f.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) };
        if rc != 0 {
            return true;
        }
        unsafe {
            libc::flock(f.as_raw_fd(), libc::LOCK_UN);
        }
    }
    false
}

/// Returns true when a live lease or a pending recovery protects this Slot.
/// checks both (a) a sibling `<dir_name>.lock` (for repo-wide `slot-N` dirs) and
/// (b) any `slot-*.lock` directly inside `pool_dir` (for `<repo_hash>/` or legacy pool dirs).
pub fn is_skeleton_pool_busy(pool_dir: &Path) -> bool {
    #[cfg(unix)]
    {
        if let (Some(parent), Some(name)) = (pool_dir.parent(), pool_dir.file_name()) {
            if cache_prune::is_slot_dir_name(&name.to_string_lossy())
                && reconcile::native::recovery_pending(pool_dir)
            {
                return true;
            }
            let sibling_lock = parent.join(format!("{}.lock", name.to_string_lossy()));
            if sibling_lock.is_file() && is_lock_file_busy(&sibling_lock) {
                return true;
            }
        }
        let Ok(entries) = std::fs::read_dir(pool_dir) else {
            return false;
        };
        for entry in entries.flatten() {
            let name = entry.file_name().to_string_lossy().to_string();
            if name.starts_with("slot-")
                && name.ends_with(".lock")
                && is_lock_file_busy(&entry.path())
            {
                return true;
            }
        }
        false
    }
    #[cfg(not(unix))]
    {
        let _ = pool_dir;
        false
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;
    use tempfile::TempDir;
    use vepo_core::BaseRef;

    #[test]
    fn mac_warm_skeleton_runs_isolated_and_lifts_source_writes_only() {
        // This fixture has no Git repository. Never ask for an invented pinned base.
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        fs::create_dir_all(root.join("src")).unwrap();
        fs::write(root.join(".gitignore"), "dist/\n*.log\n").unwrap();
        fs::write(
            root.join("src/lib.ts"),
            "export function greet() { return 'base'; }\n",
        )
        .unwrap();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("agent-a"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: "UNBORN".into(),
                },
                vec![],
                Provenance::new("agent-a", "init"),
            )
            .unwrap();

        let projector = MacWarmSkeletonProjector::new(root, "UNBORN");

        // Run a command that writes BOTH a source file (src/lib.ts) AND an ignored artifact (dist/out.js)
        let outcome = run_in_virtual_checkout(
            &projector,
            &store,
            root,
            &d0,
            Some("agent-a"),
            "sh",
            &[
                "-c".into(),
                "mkdir -p dist && echo 'artifact' > dist/out.js && printf \"export function greet() { return 'base'; }\\n\\nexport function added() { return 42; }\\n\" > src/lib.ts".into(),
            ],
            &BTreeMap::new(),
            &MountOpts::default(),
            true,
        )
        .unwrap();

        assert_eq!(outcome.exec.exit_code, 0);
        assert_eq!(outcome.source_files_lifted, vec!["src/lib.ts"]);
        assert!(outcome
            .artifact_files_ignored
            .iter()
            .any(|p| p == "dist/out.js"));
        assert!(outcome.new_delta_id.is_some());

        // Host file MUST be 100% untouched!
        let host_txt = fs::read_to_string(root.join("src/lib.ts")).unwrap();
        assert!(!host_txt.contains("added"));
        assert!(!root.join("dist/out.js").exists());

        // Delta now has the lifted Tier-1 `AddDecl(added)` op!
        let d1 = store.resolve("agent-a").unwrap();
        assert_eq!(d1.ops.len(), 1);
        assert_eq!(d1.ops[0].key, "decl:added#body");
    }

    #[test]
    fn mac_warm_skeleton_pool_handles_concurrent_runs_and_file_deletions() {
        let dir = TempDir::new().unwrap();
        let root = dir.path().to_path_buf();
        fs::create_dir_all(root.join("src")).unwrap();
        fs::write(root.join("src/keep.ts"), "export const v = 1;\n").unwrap();
        fs::write(root.join("src/delete_me.ts"), "export const dead = true;\n").unwrap();

        let store = VepoStore::init(&root).unwrap();
        let mut deltas = Vec::new();
        for i in 0..4 {
            let name = format!("worker-{i}");
            let d = store
                .create_delta(
                    Some(&name),
                    vec![],
                    BaseRef {
                        repo_root: root.display().to_string(),
                        git_oid: "UNBORN".into(),
                    },
                    vec![],
                    Provenance::new(&name, "init"),
                )
                .unwrap();
            deltas.push((name, d));
        }

        // Spawn 4 simultaneous runs against the same repo!
        let handles: Vec<_> = deltas
            .into_iter()
            .enumerate()
            .map(|(i, (name, d))| {
                let root_c = root.clone();
                std::thread::spawn(move || {
                    let s = VepoStore::open(&root_c).unwrap();
                    let proj = MacWarmSkeletonProjector::new(&root_c, "UNBORN");
                    let cmd = if i == 0 {
                        // Worker 0 deletes `src/delete_me.ts`!
                        "sleep 0.05 && rm src/delete_me.ts && echo worker-0-ok".to_string()
                    } else {
                        format!(
                            "sleep 0.05 && echo 'export const w{i} = {i};' > src/w{i}.ts && echo worker-{i}-ok"
                        )
                    };
                    let out = run_in_virtual_checkout(
                        &proj,
                        &s,
                        &root_c,
                        &d,
                        Some(&name),
                        "sh",
                        &["-c".into(), cmd],
                        &BTreeMap::new(),
                        &MountOpts::default(),
                        true,
                    )
                    .unwrap();
                    assert_eq!(out.exec.exit_code, 0);
                    assert!(out.exec.stdout.contains(&format!("worker-{i}-ok")));
                })
            })
            .collect();

        for h in handles {
            h.join().expect("concurrent worker panicked");
        }

        // Host repo MUST still have `src/delete_me.ts` and NONE of `w1..w3`!
        assert!(root.join("src/delete_me.ts").exists());
        assert!(!root.join("src/w1.ts").exists());

        // Worker 0's Delta recorded `DeleteFile` for `src/delete_me.ts`!
        let d0 = store.resolve("worker-0").unwrap();
        assert!(d0
            .ops
            .iter()
            .any(|op| op.path == "src/delete_me.ts"
                && matches!(op.op, vepo_core::OpKind::DeleteFile)));
    }

    #[cfg(target_os = "macos")]
    #[test]
    fn purge_apple_python_slot_cache_refuses_ancestor_symlinks_and_preserves_target() {
        use std::os::unix::fs::symlink;

        let tmp = TempDir::new().unwrap();
        let victim = tmp.path().join("victim");
        let victim_slot = victim.join("com.apple.python/fake/slot-0");
        fs::create_dir_all(&victim_slot).unwrap();
        let sentinel_a = victim_slot.join("sentinel.txt");
        fs::write(&sentinel_a, b"do-not-delete").unwrap();

        // Case 1: Symlink at $HOME/Library/Caches -> victim
        let home1 = tmp.path().join("home1");
        fs::create_dir_all(home1.join("Library")).unwrap();
        symlink(&victim, home1.join("Library/Caches")).unwrap();
        purge_apple_python_slot_cache_in_home(&home1, Path::new("/fake/slot-0"));
        assert!(
            sentinel_a.exists(),
            "sentinel behind Library/Caches symlink must NEVER be deleted"
        );

        // Case 2: Symlink at an intermediate component below com.apple.python
        let home2 = tmp.path().join("home2");
        let py_base2 = home2.join("Library/Caches/com.apple.python");
        fs::create_dir_all(&py_base2).unwrap();
        let victim2 = tmp.path().join("victim2");
        let victim2_slot = victim2.join("slot-0");
        fs::create_dir_all(&victim2_slot).unwrap();
        let sentinel_b = victim2_slot.join("sentinel.txt");
        fs::write(&sentinel_b, b"do-not-delete-2").unwrap();
        symlink(&victim2, py_base2.join("fake")).unwrap();
        purge_apple_python_slot_cache_in_home(&home2, Path::new("/fake/slot-0"));
        assert!(
            sentinel_b.exists(),
            "sentinel behind intermediate symlink must NEVER be deleted"
        );

        // Case 3: Legitimate non-symlink cache directory IS removed safely.
        let home3 = tmp.path().join("home3");
        let legit_slot = home3.join("Library/Caches/com.apple.python/fake/slot-0/sub");
        fs::create_dir_all(&legit_slot).unwrap();
        fs::write(legit_slot.join("mod.pyc"), b"pyc-bytes").unwrap();
        purge_apple_python_slot_cache_in_home(&home3, Path::new("/fake/slot-0"));
        assert!(
            !home3
                .join("Library/Caches/com.apple.python/fake/slot-0")
                .exists(),
            "legitimate non-symlink Apple Python slot cache must be removed"
        );

        // Case 4: Python detection predicate skips non-Python commands/repos,
        // while still matching shells and Python env vars.
        let non_py_repo = tmp.path().join("rust-repo");
        fs::create_dir_all(&non_py_repo).unwrap();
        let empty_env = BTreeMap::new();
        assert!(!command_or_repo_involves_python(
            &non_py_repo,
            "cargo",
            &["test".to_string()],
            &empty_env,
        ));
        assert!(command_or_repo_involves_python(
            &non_py_repo,
            "sh",
            &["-c".to_string(), "make test".to_string()],
            &empty_env,
        ));
        assert!(command_or_repo_involves_python(
            &non_py_repo,
            "/bin/bash",
            &["-c".to_string(), "echo ok".to_string()],
            &empty_env,
        ));
        assert!(command_or_repo_involves_python(
            &non_py_repo,
            "zsh",
            &["-c".to_string(), "echo ok".to_string()],
            &empty_env,
        ));
        let mut py_env = BTreeMap::new();
        py_env.insert("PYTHONPATH".to_string(), "/tmp/lib".to_string());
        assert!(command_or_repo_involves_python(
            &non_py_repo,
            "cargo",
            &["test".to_string()],
            &py_env,
        ));
        let mut venv_env = BTreeMap::new();
        venv_env.insert("VIRTUAL_ENV".to_string(), "/tmp/venv".to_string());
        assert!(command_or_repo_involves_python(
            &non_py_repo,
            "cargo",
            &["test".to_string()],
            &venv_env,
        ));
        assert!(command_or_repo_involves_python(
            &non_py_repo,
            "uv",
            &["run".to_string(), "test".to_string()],
            &empty_env,
        ));
        fs::write(non_py_repo.join("pyproject.toml"), b"[project]\n").unwrap();
        assert!(command_or_repo_involves_python(
            &non_py_repo,
            "make",
            &["test".to_string()],
            &empty_env,
        ));
    }
}

pub mod plugin;

pub mod services;
pub mod syntax;

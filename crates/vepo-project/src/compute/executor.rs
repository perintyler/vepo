//! Fast Copy-on-Write workspace materializer + sandboxed command executor.
//!
//! - Caches immutable base trees under `.vepo/compute/bases/<base_oid>/` (populated once per OID).
//! - Clones per-job workspaces via APFS `clonefile` (macOS) with recursive copy fallback.
//! - Overlays ONLY the Delta's touched files + deletes tombstones (with symlink-ancestor checks).
//! - Materializes upstream cached artifacts as read-only via `clonefile` / copy.
//! - Executes commands with macOS Seatbelt isolation (probed once via `/usr/bin/true`, never
//!   child-spoofable) and `PYTHONDONTWRITEBYTECODE=1`.
//! - Measures both wall time (`duration_ms`) and exact per-child CPU time (`cpu_ms` via `wait4`).

use super::spec::ComputeSpec;
use super::store::{
    apfs_clonefile, create_symlink, ensure_no_symlink_ancestors, make_writable,
    remove_dir_all_writable, ArtifactCas,
};
use super::ComputeError;
use ignore::WalkBuilder;
use std::collections::BTreeMap;
use std::ffi::OsString;
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::Instant;
use tempfile::TempDir;
use vepo_core::validate_rel_path;
use vepo_direct::source::{self, Leaf};
use vepo_direct::VirtualView;
use walkdir::WalkDir;

static JOB_SEQ: AtomicU64 = AtomicU64::new(1);

/// Probe once per process whether macOS Seatbelt (`sandbox-exec`) can be applied in this
/// environment. Using a benign `/usr/bin/true` probe avoids ever letting an untrusted child
/// spoof a nested-sandbox error to bypass Seatbelt.
#[cfg(target_os = "macos")]
fn macos_seatbelt_available() -> bool {
    use std::sync::OnceLock;
    static AVAILABLE: OnceLock<bool> = OnceLock::new();
    *AVAILABLE.get_or_init(|| {
        Command::new("/usr/bin/sandbox-exec")
            .args(["-p", "(version 1)(allow default)", "/usr/bin/true"])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status()
            .map(|s| s.success())
            .unwrap_or(false)
    })
}

/// Output of executing one step in an ephemeral CoW job workspace.
#[derive(Debug, Clone)]
pub struct ExecOutcome {
    pub exit_code: i32,
    pub stdout: String,
    pub stderr: String,
    pub duration_ms: u64,
    pub cpu_ms: u64,
    pub artifact_digest: Option<String>,
}

/// Drop guard that always removes the ephemeral job workspace.
struct TempJobDir {
    path: PathBuf,
}

impl Drop for TempJobDir {
    fn drop(&mut self) {
        let _ = remove_dir_all_writable(&self.path);
    }
}

pub(super) type StepEnv = BTreeMap<OsString, OsString>;

/// Keep the environment in memory only. Keys and execution must use this same snapshot.
pub(super) fn step_env(spec: &ComputeSpec) -> StepEnv {
    let mut env: StepEnv = std::env::vars_os().collect();
    env.insert("PYTHONDONTWRITEBYTECODE".into(), "1".into());
    env.extend(spec.env.iter().map(|(k, v)| (k.into(), v.into())));
    // Git must not use the enclosing checkout, even when launched from a hook.
    env.retain(|k, _| {
        ![
            "GIT_DIR",
            "GIT_WORK_TREE",
            "GIT_COMMON_DIR",
            "GIT_INDEX_FILE",
            "GIT_OBJECT_DIRECTORY",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES",
            "GIT_CEILING_DIRECTORIES",
        ]
        .iter()
        .any(|name| k.eq_ignore_ascii_case(name))
    });
    env
}

/// CoW workspace pool and command runner.
pub struct ComputeExecutor {
    repo_root: PathBuf,
    bases_dir: PathBuf,
    jobs_dir: PathBuf,
}

impl ComputeExecutor {
    pub fn new(repo_root: &Path, compute_root: &Path) -> Result<Self, ComputeError> {
        let bases_dir = compute_root.join("bases");
        let jobs_dir = compute_root.join("jobs");
        fs::create_dir_all(&bases_dir)?;
        fs::create_dir_all(&jobs_dir)?;
        Ok(Self {
            repo_root: repo_root.to_path_buf(),
            bases_dir,
            jobs_dir,
        })
    }

    pub(super) fn environment(&self, spec: &ComputeSpec) -> Result<StepEnv, ComputeError> {
        let mut env = step_env(spec);
        // Jobs live below the host repository. Stop Git before it climbs out of the job.
        let ceiling = std::env::join_paths([self.jobs_dir.canonicalize()?])
            .map_err(|e| ComputeError::Execution(format!("invalid Git ceiling: {e}")))?;
        env.insert("GIT_CEILING_DIRECTORIES".into(), ceiling);
        Ok(env)
    }

    /// Materialize an ephemeral CoW workspace for `(view, upstream_artifacts)`, execute `spec`,
    /// capture outputs into `cas` (only on `exit_code == 0`), and clean up the workspace.
    pub fn execute_step(
        &self,
        view: &VirtualView<'_>,
        spec: &ComputeSpec,
        upstream_artifacts: &BTreeMap<String, String>,
        cas: &ArtifactCas,
    ) -> Result<ExecOutcome, ComputeError> {
        self.execute_with_env(
            view,
            spec,
            &self.environment(spec)?,
            upstream_artifacts,
            cas,
        )
    }

    pub(super) fn execute_with_env(
        &self,
        view: &VirtualView<'_>,
        spec: &ComputeSpec,
        env: &StepEnv,
        upstream_artifacts: &BTreeMap<String, String>,
        cas: &ArtifactCas,
    ) -> Result<ExecOutcome, ComputeError> {
        let job_id = format!(
            "job-{}-{}",
            std::process::id(),
            JOB_SEQ.fetch_add(1, Ordering::Relaxed)
        );
        let job_dir = self.jobs_dir.join(&job_id);
        let _cleanup = TempJobDir {
            path: job_dir.clone(),
        };

        // 1. Clone immutable base tree (or copy working tree for UNBORN repos).
        if let Some(base_oid) = pinned_git_oid(view.base_oid()) {
            let base_dir = self.ensure_base_tree(base_oid)?;
            clone_tree_cow(&base_dir, &job_dir)?;
        } else {
            materialize_unborn_base(&self.repo_root, &job_dir)?;
        }

        // 2. Overlay ONLY Delta's touched paths (creates, updates, renames, tombstones).
        for rel in view.touched_paths() {
            let rel = validate_rel_path(&rel)?;
            ensure_no_symlink_ancestors(&job_dir, &rel)?;
            let dst = job_dir.join(&rel);
            match view.leaf(&rel)? {
                Leaf::Absent => {
                    if let Ok(meta) = fs::symlink_metadata(&dst) {
                        let _ = make_writable(&dst);
                        if meta.is_dir() {
                            let _ = remove_dir_all_writable(&dst);
                        } else {
                            let _ = fs::remove_file(&dst);
                        }
                        prune_empty_ancestors(&job_dir, dst.parent())?;
                    }
                }
                Leaf::File(bytes, executable) => {
                    if let Some(parent) = dst.parent() {
                        fs::create_dir_all(parent)?;
                    }
                    if let Ok(meta) = fs::symlink_metadata(&dst) {
                        let _ = make_writable(&dst);
                        if meta.is_dir() {
                            let _ = remove_dir_all_writable(&dst);
                        } else {
                            let _ = fs::remove_file(&dst);
                        }
                    }
                    let mut f = File::create(&dst)?;
                    f.write_all(&bytes)?;
                    #[cfg(unix)]
                    {
                        use std::os::unix::fs::PermissionsExt;
                        let mode = if executable { 0o755 } else { 0o644 };
                        fs::set_permissions(&dst, fs::Permissions::from_mode(mode))?;
                    }
                }
                Leaf::Link(target) => {
                    if let Some(parent) = dst.parent() {
                        fs::create_dir_all(parent)?;
                    }
                    if let Ok(meta) = fs::symlink_metadata(&dst) {
                        let _ = make_writable(&dst);
                        if meta.is_dir() {
                            let _ = remove_dir_all_writable(&dst);
                        } else {
                            let _ = fs::remove_file(&dst);
                        }
                    }
                    let target_path = bytes_to_path(&target)?;
                    create_symlink(&target_path, &dst)?;
                }
            }
        }

        // 3. Materialize upstream cached artifacts (read-only) via clonefile / copy.
        for artifact_digest in upstream_artifacts.values() {
            cas.materialize_artifact(artifact_digest, &job_dir, true)?;
        }

        // 4. Execute command with isolation and PYTHONDONTWRITEBYTECODE=1.
        let (exit_code, stdout, stderr, duration_ms, cpu_ms) =
            self.run_command(&job_dir, spec, env)?;

        // 5. Capture declared outputs into CAS ONLY when execution succeeded.
        let artifact_digest = if exit_code == 0 && !spec.outputs.is_empty() {
            cas.publish_outputs(&job_dir, &spec.outputs)?
        } else {
            None
        };

        Ok(ExecOutcome {
            exit_code,
            stdout,
            stderr,
            duration_ms,
            cpu_ms,
            artifact_digest,
        })
    }

    /// Ensure `.vepo/compute/bases/<base_oid>/` is populated once and immutable.
    ///
    /// Readiness is recorded in a sibling file `.vepo/compute/bases/<base_oid>.ready`
    /// (outside `base_dir`) so real repository files named `.vepo-base-ready` are never
    /// overwritten or stripped.
    fn ensure_base_tree(&self, base_oid: &str) -> Result<PathBuf, ComputeError> {
        let base_dir = self.bases_dir.join(base_oid);
        let ready_marker = self.bases_dir.join(format!("{base_oid}.ready"));
        if ready_marker.is_file() && base_dir.is_dir() {
            return Ok(base_dir);
        }

        let lock_path = self.bases_dir.join(format!("{base_oid}.lock"));
        let lock_file = OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(&lock_path)?;
        flock_exclusive(&lock_file)?;

        if ready_marker.is_file() && base_dir.is_dir() {
            flock_unlock(&lock_file);
            return Ok(base_dir);
        }

        let _ = fs::remove_file(&ready_marker);

        let tmp_parent = self.bases_dir.join(".tmp");
        fs::create_dir_all(&tmp_parent)?;

        if let Ok(meta) = fs::symlink_metadata(&base_dir) {
            let stale_path = tmp_parent.join(format!(
                ".stale-{base_oid}-{}-{}",
                std::process::id(),
                JOB_SEQ.fetch_add(1, Ordering::Relaxed)
            ));
            let _ = make_writable(&base_dir);
            if fs::rename(&base_dir, &stale_path).is_ok() {
                if meta.is_dir() {
                    let _ = remove_dir_all_writable(&stale_path);
                } else {
                    let _ = fs::remove_file(&stale_path);
                }
            } else if meta.is_dir() {
                let _ = remove_dir_all_writable(&base_dir);
            } else {
                let _ = fs::remove_file(&base_dir);
            }
        }

        let stage = TempDir::new_in(&tmp_parent)?;

        extract_git_tree_gix(&self.repo_root, base_oid, stage.path())?;

        let stage_path = stage.keep();
        let res = match fs::rename(&stage_path, &base_dir) {
            Ok(()) => {
                let tmp_ready = tmp_parent.join(format!(
                    ".ready-{base_oid}-{}-{}",
                    std::process::id(),
                    JOB_SEQ.fetch_add(1, Ordering::Relaxed)
                ));
                let publish_res = File::create(&tmp_ready)
                    .and_then(|f| f.sync_all())
                    .and_then(|()| fs::rename(&tmp_ready, &ready_marker));
                match publish_res {
                    Ok(()) => Ok(base_dir),
                    Err(e) => {
                        let _ = fs::remove_file(&tmp_ready);
                        Err(ComputeError::Io(e))
                    }
                }
            }
            Err(e) => {
                let _ = remove_dir_all_writable(&stage_path);
                if ready_marker.is_file() && base_dir.is_dir() {
                    Ok(base_dir)
                } else {
                    Err(ComputeError::Io(e))
                }
            }
        };

        flock_unlock(&lock_file);
        res
    }

    fn run_command(
        &self,
        job_dir: &Path,
        spec: &ComputeSpec,
        env: &StepEnv,
    ) -> Result<(i32, String, String, u64, u64), ComputeError> {
        let program = &spec.command[0];
        let args = &spec.command[1..];

        let configure = |cmd: &mut Command| {
            cmd.current_dir(job_dir).env_clear().envs(env);
        };

        #[cfg(target_os = "macos")]
        {
            if macos_seatbelt_available() {
                let profile = crate::build_macos_seatbelt_profile(
                    &self.repo_root,
                    job_dir,
                    &spec.readonly_paths,
                    false,
                )?;
                let mut cmd = Command::new("/usr/bin/sandbox-exec");
                cmd.arg("-p").arg(&profile).arg(program).args(args);
                configure(&mut cmd);

                let (code, stdout, stderr, wall_ms, cpu_ms) = spawn_and_measure(&mut cmd)?;

                // Map sandbox-exec execvp failure cleanly without ever re-running unsandboxed.
                if code == 71
                    && stderr.contains("sandbox-exec: execvp(")
                    && (stderr.contains("No such file or directory")
                        || stderr.contains("Permission denied"))
                {
                    let mapped = if stderr.contains("Permission denied") {
                        126
                    } else {
                        127
                    };
                    return Ok((
                        mapped,
                        stdout,
                        format!("vepo compute: command not found: {program}\n"),
                        wall_ms,
                        cpu_ms,
                    ));
                }
                return Ok((code, stdout, stderr, wall_ms, cpu_ms));
            }
            apply_readonly_chmod(job_dir, &spec.readonly_paths);
            let mut fb = Command::new(program);
            fb.args(args);
            configure(&mut fb);
            spawn_and_measure(&mut fb)
        }

        #[cfg(not(target_os = "macos"))]
        {
            apply_readonly_chmod(job_dir, &spec.readonly_paths);
            let mut cmd = Command::new(program);
            cmd.args(args);
            configure(&mut cmd);
            spawn_and_measure(&mut cmd)
        }
    }
}

/// Spawn `cmd`, drain stdout & stderr concurrently, and reap via `wait4` on Unix to
/// measure exact per-child CPU time (`ru_utime + ru_stime`) alongside wall time.
fn spawn_and_measure(cmd: &mut Command) -> Result<(i32, String, String, u64, u64), ComputeError> {
    cmd.stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());

    let t0 = Instant::now();
    let mut child = cmd.spawn().map_err(|e| {
        ComputeError::Execution(format!("failed to spawn {:?}: {e}", cmd.get_program()))
    })?;

    let mut out_pipe = child.stdout.take();
    let mut err_pipe = child.stderr.take();

    let (stdout_bytes, stderr_bytes) = std::thread::scope(|s| {
        let h_out = s.spawn(move || {
            let mut buf = Vec::new();
            if let Some(mut r) = out_pipe.take() {
                let _ = r.read_to_end(&mut buf);
            }
            buf
        });
        let h_err = s.spawn(move || {
            let mut buf = Vec::new();
            if let Some(mut r) = err_pipe.take() {
                let _ = r.read_to_end(&mut buf);
            }
            buf
        });
        (
            h_out.join().unwrap_or_default(),
            h_err.join().unwrap_or_default(),
        )
    });

    #[cfg(unix)]
    let (exit_code, cpu_ms) = {
        let pid = child.id() as libc::pid_t;
        let mut status: libc::c_int = 0;
        let mut rusage: libc::rusage = unsafe { std::mem::zeroed() };
        loop {
            let rc = unsafe { libc::wait4(pid, &mut status, 0, &mut rusage) };
            if rc >= 0 {
                break;
            }
            let err = std::io::Error::last_os_error();
            if err.kind() != std::io::ErrorKind::Interrupted {
                let st = child.wait()?;
                let code = st.code().unwrap_or(-1);
                let wall_ms = t0.elapsed().as_millis() as u64;
                return Ok((
                    code,
                    String::from_utf8_lossy(&stdout_bytes).to_string(),
                    String::from_utf8_lossy(&stderr_bytes).to_string(),
                    wall_ms,
                    0,
                ));
            }
        }
        let code = if libc::WIFEXITED(status) {
            libc::WEXITSTATUS(status)
        } else if libc::WIFSIGNALED(status) {
            128 + libc::WTERMSIG(status)
        } else {
            -1
        };
        let user_us =
            (rusage.ru_utime.tv_sec as u64) * 1_000_000 + (rusage.ru_utime.tv_usec as u64);
        let sys_us = (rusage.ru_stime.tv_sec as u64) * 1_000_000 + (rusage.ru_stime.tv_usec as u64);
        let cpu_ms = (user_us + sys_us) / 1000;
        (code, cpu_ms)
    };

    #[cfg(not(unix))]
    let (exit_code, cpu_ms) = {
        let st = child.wait()?;
        (st.code().unwrap_or(-1), 0u64)
    };

    let wall_ms = t0.elapsed().as_millis() as u64;
    Ok((
        exit_code,
        String::from_utf8_lossy(&stdout_bytes).to_string(),
        String::from_utf8_lossy(&stderr_bytes).to_string(),
        wall_ms,
        cpu_ms,
    ))
}

fn pinned_git_oid(base_oid: Option<&str>) -> Option<&str> {
    let oid = base_oid?;
    if oid.len() >= 40 && oid.bytes().all(|b| b.is_ascii_hexdigit()) {
        Some(oid)
    } else {
        None
    }
}

/// Extract a Git commit's tree into `dest` using in-process `gix` (zero subprocesses).
fn extract_git_tree_gix(repo_root: &Path, base_oid: &str, dest: &Path) -> Result<(), ComputeError> {
    let repo = match gix::open_opts(repo_root, gix::open::Options::isolated()) {
        Ok(repo) => repo,
        Err(_) => gix::open(repo_root)
            .map_err(|e| ComputeError::Execution(format!("failed to open git repo: {e}")))?,
    };
    let tree = source::open_tree(&repo, base_oid)?;
    extract_tree_recursive(&repo, tree.id, dest)
}

fn extract_tree_recursive(
    repo: &gix::Repository,
    tree_id: gix::ObjectId,
    dest: &Path,
) -> Result<(), ComputeError> {
    fs::create_dir_all(dest)?;
    let tree = source::tree(repo, tree_id)?;
    for entry_res in tree.iter() {
        let entry = entry_res.map_err(|e| ComputeError::Execution(e.to_string()))?;
        let name = std::str::from_utf8(entry.filename().as_ref())
            .map_err(|e| ComputeError::Execution(format!("non-UTF-8 git filename: {e}")))?;
        let child_path = dest.join(name);
        let mode = entry.mode();
        if mode.is_tree() {
            extract_tree_recursive(repo, entry.object_id(), &child_path)?;
        } else if mode.is_link() {
            let obj = source::object(repo, entry.object_id())?;
            let target = bytes_to_path(&obj.data)?;
            create_symlink(&target, &child_path)?;
        } else if mode.is_blob() {
            let obj = source::object(repo, entry.object_id())?;
            let mut f = File::create(&child_path)?;
            f.write_all(&obj.data)?;
            #[cfg(unix)]
            if mode.is_executable() {
                use std::os::unix::fs::PermissionsExt;
                fs::set_permissions(&child_path, fs::Permissions::from_mode(0o755))?;
            }
        }
    }
    Ok(())
}

/// Materialize an `UNBORN` repository's non-ignored files into `dest`.
fn materialize_unborn_base(repo_root: &Path, dest: &Path) -> Result<(), ComputeError> {
    fs::create_dir_all(dest)?;
    let walker = WalkBuilder::new(repo_root)
        .hidden(false)
        .git_ignore(true)
        .git_global(false)
        .filter_entry(|e| {
            let name = e.file_name().to_string_lossy();
            name != ".git" && name != ".vepo" && name != "node_modules" && name != "target"
        })
        .build();

    for entry in walker.flatten() {
        let ft = match entry.file_type() {
            Some(ft) => ft,
            None => continue,
        };
        let Ok(rel) = entry.path().strip_prefix(repo_root) else {
            continue;
        };
        if rel.as_os_str().is_empty() {
            continue;
        }
        let dst = dest.join(rel);
        if ft.is_dir() {
            fs::create_dir_all(&dst)?;
        } else if ft.is_symlink() {
            if let Some(p) = dst.parent() {
                fs::create_dir_all(p)?;
            }
            let target = fs::read_link(entry.path())?;
            create_symlink(&target, &dst)?;
        } else if ft.is_file() {
            if let Some(p) = dst.parent() {
                fs::create_dir_all(p)?;
            }
            if apfs_clonefile(entry.path(), &dst).is_err() {
                fs::copy(entry.path(), &dst)?;
            }
        }
    }
    Ok(())
}

/// Walk up ancestor directories inside `job_dir` and remove empty directories
/// (stopping at `job_dir`), matching Git's tree representation.
/// Propagates real I/O errors, ignoring only `NotFound` and `DirectoryNotEmpty`.
fn prune_empty_ancestors(job_dir: &Path, mut cur: Option<&Path>) -> Result<(), ComputeError> {
    while let Some(dir) = cur {
        if dir == job_dir || !dir.starts_with(job_dir) {
            break;
        }
        match fs::remove_dir(dir) {
            Ok(()) => {
                cur = dir.parent();
            }
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
                cur = dir.parent();
            }
            Err(e) if e.kind() == std::io::ErrorKind::DirectoryNotEmpty => {
                break;
            }
            Err(e) => return Err(ComputeError::Io(e)),
        }
    }
    Ok(())
}

/// Clone `src_dir` to `dst_dir` using a single APFS directory `clonefile(2)` syscall on macOS,
/// falling back to a recursive file clone/copy on other filesystems/OSes.
fn clone_tree_cow(src_dir: &Path, dst_dir: &Path) -> Result<(), ComputeError> {
    if apfs_clonefile(src_dir, dst_dir).is_ok() {
        return Ok(());
    }
    fs::create_dir_all(dst_dir)?;
    for entry in WalkDir::new(src_dir)
        .follow_links(false)
        .into_iter()
        .flatten()
    {
        let Ok(rel) = entry.path().strip_prefix(src_dir) else {
            continue;
        };
        if rel.as_os_str().is_empty() {
            continue;
        }
        let dst = dst_dir.join(rel);
        let ft = entry.file_type();
        if ft.is_dir() {
            fs::create_dir_all(&dst)?;
        } else if ft.is_symlink() {
            if let Some(p) = dst.parent() {
                fs::create_dir_all(p)?;
            }
            let target = fs::read_link(entry.path())?;
            create_symlink(&target, &dst)?;
        } else if ft.is_file() {
            if let Some(p) = dst.parent() {
                fs::create_dir_all(p)?;
            }
            if apfs_clonefile(entry.path(), &dst).is_err() {
                fs::copy(entry.path(), &dst)?;
            }
        }
    }
    Ok(())
}

fn apply_readonly_chmod(job_dir: &Path, readonly_paths: &[String]) {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        for rel in readonly_paths {
            let p = job_dir.join(rel.trim_end_matches('/'));
            if !p.exists() {
                continue;
            }
            for entry in WalkDir::new(&p).follow_links(false).into_iter().flatten() {
                if let Ok(meta) = fs::symlink_metadata(entry.path()) {
                    if !meta.file_type().is_symlink() {
                        let mode = meta.permissions().mode() & !0o222;
                        let _ = fs::set_permissions(entry.path(), fs::Permissions::from_mode(mode));
                    }
                }
            }
        }
    }
    #[cfg(not(unix))]
    {
        let _ = (job_dir, readonly_paths);
    }
}

fn bytes_to_path(raw: &[u8]) -> Result<PathBuf, ComputeError> {
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStringExt;
        Ok(std::ffi::OsString::from_vec(raw.to_vec()).into())
    }
    #[cfg(not(unix))]
    {
        let s = String::from_utf8(raw.to_vec())
            .map_err(|e| ComputeError::Execution(format!("invalid symlink target UTF-8: {e}")))?;
        Ok(PathBuf::from(s))
    }
}

#[cfg(unix)]
fn flock_exclusive(file: &File) -> std::io::Result<()> {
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

#[cfg(not(unix))]
fn flock_exclusive(_file: &File) -> std::io::Result<()> {
    Ok(())
}

#[cfg(unix)]
fn flock_unlock(file: &File) {
    use std::os::unix::io::AsRawFd;
    unsafe {
        libc::flock(file.as_raw_fd(), libc::LOCK_UN);
    }
}

#[cfg(not(unix))]
fn flock_unlock(_file: &File) {}

//! Fast Copy-on-Write workspace materializer + sandboxed command executor.
//!
//! - Caches immutable base trees under `.vepo/compute/bases/<base_oid>/` (populated once per OID).
//! - Clones per-job workspaces via APFS `clonefile` (macOS) with recursive copy fallback.
//! - Overlays ONLY the Delta's touched files + deletes tombstones (with symlink-ancestor checks).
//! - Selected jobs hydrate only the Merkle input tree and check each leaf before writing.
//! - Materializes upstream cached artifacts as read-only via `clonefile` / copy.
//! - Executes commands with macOS Seatbelt isolation (probed once via `/usr/bin/true`, never
//!   child-spoofable) and `PYTHONDONTWRITEBYTECODE=1`.
//! - Measures both wall time (`duration_ms`) and exact per-child CPU time (`cpu_ms` via `wait4`).

use super::key::DEFAULT_COMPUTE_PATH;
use super::spec::ComputeSpec;
use super::store::{
    apfs_clonefile, create_symlink, ensure_no_symlink_ancestors, make_writable,
    remove_dir_all_writable, ArtifactCas,
};
use super::ComputeError;
use ignore::WalkBuilder;
use std::collections::{BTreeMap, HashSet};
use std::fs::{self, File, OpenOptions};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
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
pub(super) fn macos_seatbelt_available() -> bool {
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
        // Unlinking files on Unix only needs write access to their directories.
        // Avoid a second tree walk and chmod on ordinary job files. Repair
        // permissions on the remaining subtree if direct removal failed.
        if fs::remove_dir_all(&self.path).is_err() {
            let _ = remove_dir_all_writable(&self.path);
        }
    }
}

/// CoW workspace pool and command runner.
pub struct ComputeExecutor {
    repo_root: PathBuf,
    #[cfg_attr(not(target_os = "macos"), allow(dead_code))]
    compute_root: PathBuf,
    bases_dir: PathBuf,
    pub(super) jobs_dir: PathBuf,
    pub(super) warm_programs: HashSet<String>,
}

impl ComputeExecutor {
    pub fn new(repo_root: &Path, compute_root: &Path) -> Result<Self, ComputeError> {
        let bases_dir = compute_root.join("bases");
        let jobs_dir = compute_root.join("jobs");
        fs::create_dir_all(&bases_dir)?;
        fs::create_dir_all(&jobs_dir)?;
        Ok(Self {
            repo_root: repo_root.to_path_buf(),
            compute_root: compute_root.to_path_buf(),
            bases_dir,
            jobs_dir,
            warm_programs: HashSet::new(),
        })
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
        self.execute_step_with_cancel(view, spec, upstream_artifacts, cas, None)
    }

    pub(super) fn execute_step_with_cancel(
        &self,
        view: &VirtualView<'_>,
        spec: &ComputeSpec,
        upstream_artifacts: &BTreeMap<String, String>,
        cas: &ArtifactCas,
        cancel: Option<&AtomicBool>,
    ) -> Result<ExecOutcome, ComputeError> {
        self.run_job(spec, upstream_artifacts, cas, cancel, |dir| {
            self.materialize_native(view, dir)
        })
    }

    /// Install only keyed leaves. Never merge an existing entry, even when
    /// different spellings alias on the host filesystem.
    pub(super) fn execute_selected_step(
        &self,
        view: &mut vepo_direct::PinnedView<'_>,
        source: &super::key::MerkleNode,
        spec: &ComputeSpec,
        upstream_artifacts: &BTreeMap<String, String>,
        cas: &ArtifactCas,
        cancel: Option<&AtomicBool>,
    ) -> Result<ExecOutcome, ComputeError> {
        self.run_job(spec, upstream_artifacts, cas, cancel, |dir| {
            fs::create_dir(dir)?;
            let mut pending = vec![(String::new(), source)];
            while let Some((prefix, node)) = pending.pop() {
                let child = |name: &str| -> Result<String, ComputeError> {
                    let rel = format!("{prefix}{name}");
                    if name.contains('/') || validate_rel_path(&rel)? != rel {
                        return Err(ComputeError::Execution(format!(
                            "noncanonical selected path: {rel:?}"
                        )));
                    }
                    Ok(rel)
                };
                for (name, subtree) in &node.dirs {
                    let mut rel = child(name)?;
                    fs::create_dir(dir.join(&rel))?;
                    rel.push('/');
                    pending.push((rel, subtree.as_ref()));
                }
                for (name, expected) in &node.files {
                    let rel = child(name)?;
                    let leaf = view.leaf(&rel)?;
                    if super::key::hash_leaf(&rel, &leaf).as_ref() != Some(expected) {
                        return Err(ComputeError::Execution(format!(
                            "selected source differs from its input digest: {rel:?}"
                        )));
                    }
                    let dst = dir.join(rel);
                    match leaf {
                        Leaf::File(bytes, executable) => {
                            let mut file = File::create_new(dst)?;
                            file.write_all(&bytes)?;
                            #[cfg(unix)]
                            {
                                use std::os::unix::fs::PermissionsExt;
                                let mode = if executable { 0o755 } else { 0o644 };
                                file.set_permissions(fs::Permissions::from_mode(mode))?;
                            }
                        }
                        Leaf::Link(target) => create_symlink(&bytes_to_path(&target)?, &dst)?,
                        Leaf::Absent => unreachable!("absent leaves have no digest"),
                    }
                }
            }
            Ok(())
        })
    }

    fn materialize_native(
        &self,
        view: &VirtualView<'_>,
        job_dir: &Path,
    ) -> Result<(), ComputeError> {
        // 1. Clone immutable base tree (or copy working tree for UNBORN repos).
        if let Some(base_oid) = pinned_git_oid(view.base_oid()) {
            let base_dir = self.ensure_base_tree(base_oid)?;
            clone_tree_cow(&base_dir, job_dir)?;
        } else {
            materialize_unborn_base(&self.repo_root, job_dir)?;
        }

        // 2. Overlay ONLY Delta's touched paths in two passes so tombstones under a replaced
        //    directory (e.g. `foo/bar.txt` -> Absent) are deleted BEFORE a replacement file
        //    or symlink at `foo` is created.
        let mut deletions: Vec<String> = Vec::new();
        let mut creations: Vec<(String, Leaf)> = Vec::new();
        for raw_rel in view.touched_paths() {
            let rel = validate_rel_path(&raw_rel)?;
            match view.leaf(&rel)? {
                Leaf::Absent => deletions.push(rel),
                leaf => creations.push((rel, leaf)),
            }
        }

        // Pass 1: apply all Leaf::Absent tombstones deepest-first (reverse depth, then reverse lex).
        deletions.sort_by(|a, b| {
            let depth_a = a.bytes().filter(|&c| c == b'/').count();
            let depth_b = b.bytes().filter(|&c| c == b'/').count();
            depth_b.cmp(&depth_a).then_with(|| b.cmp(a))
        });
        for rel in deletions {
            ensure_no_symlink_ancestors(job_dir, &rel)?;
            let dst = job_dir.join(&rel);
            match fs::symlink_metadata(&dst) {
                Ok(meta) => {
                    let _ = make_writable(&dst);
                    let rm_res = if meta.is_dir() {
                        remove_dir_all_writable(&dst)
                    } else {
                        fs::remove_file(&dst)
                    };
                    if let Err(e) = rm_res {
                        if e.kind() != std::io::ErrorKind::NotFound {
                            return Err(ComputeError::Io(e));
                        }
                    }
                    prune_empty_ancestors(job_dir, dst.parent())?;
                }
                Err(e) if e.kind() == std::io::ErrorKind::NotFound => {}
                Err(e) => return Err(ComputeError::Io(e)),
            }
        }

        // Pass 2: apply all Leaf::File and Leaf::Link creations.
        for (rel, leaf) in creations {
            ensure_no_symlink_ancestors(job_dir, &rel)?;
            let dst = job_dir.join(&rel);
            match leaf {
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
                Leaf::Absent => unreachable!("absent leaves handled in pass 1"),
            }
        }

        Ok(())
    }

    fn run_job(
        &self,
        spec: &ComputeSpec,
        upstream_artifacts: &BTreeMap<String, String>,
        cas: &ArtifactCas,
        cancel: Option<&AtomicBool>,
        materialize: impl FnOnce(&Path) -> Result<(), ComputeError>,
    ) -> Result<ExecOutcome, ComputeError> {
        super::check_cancelled(cancel)?;
        let mut builder = tempfile::Builder::new();
        builder.prefix("job-");
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            builder.permissions(fs::Permissions::from_mode(0o700));
        }
        let job = TempJobDir {
            path: builder.tempdir_in(&self.jobs_dir)?.keep(),
        };
        let job_dir = job.path.join("ws");
        fs::create_dir(job.path.join("home"))?;
        fs::create_dir(job.path.join("tmp"))?;
        materialize(&job_dir)?;

        // 3. Materialize upstream cached artifacts (read-only) via clonefile / copy.
        for artifact_digest in upstream_artifacts.values() {
            cas.materialize_artifact(artifact_digest, &job_dir, true)?;
        }

        // 4. Execute command with isolation and PYTHONDONTWRITEBYTECODE=1.
        let warm = if self.warm_programs.contains(&spec.name) {
            let mut inputs = upstream_artifacts.values();
            let (Some(digest), None) = (inputs.next(), inputs.next()) else {
                return Err(ComputeError::InvalidPlan(
                    "a warm program requires exactly one upstream artifact".into(),
                ));
            };
            Some((cas, digest.as_str()))
        } else {
            None
        };
        let (exit_code, stdout, stderr, duration_ms, cpu_ms) =
            self.run_command(&job_dir, spec, warm, cancel)?;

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
        warm: Option<(&ArtifactCas, &str)>,
        cancel: Option<&AtomicBool>,
    ) -> Result<(i32, String, String, u64, u64), ComputeError> {
        super::check_cancelled(cancel)?;
        let Some((program, args)) = spec.command.split_first() else {
            return Err(ComputeError::InvalidPlan(
                "step command cannot be empty".into(),
            ));
        };

        let job_parent = job_dir.parent().unwrap_or(job_dir);
        let job_home = job_parent.join("home");
        let job_tmp = job_parent.join("tmp");
        fs::create_dir_all(&job_home)?;
        fs::create_dir_all(&job_tmp)?;

        let mut env_map: BTreeMap<String, String> = BTreeMap::new();
        env_map.insert("PATH".to_string(), DEFAULT_COMPUTE_PATH.to_string());
        env_map.insert("HOME".to_string(), job_home.to_string_lossy().into_owned());
        env_map.insert("TMPDIR".to_string(), job_tmp.to_string_lossy().into_owned());
        env_map.insert("LANG".to_string(), "C.UTF-8".to_string());
        env_map.insert("LC_ALL".to_string(), "C".to_string());
        env_map.insert("PYTHONDONTWRITEBYTECODE".to_string(), "1".to_string());
        for (k, v) in &spec.env {
            env_map.insert(k.clone(), v.clone());
        }
        // Stop Git discovery before it reaches the enclosing repository.
        let ceiling = std::env::join_paths([job_parent.canonicalize()?])
            .map_err(|e| ComputeError::Execution(format!("invalid Git ceiling: {e}")))?;
        env_map.insert(
            "GIT_CEILING_DIRECTORIES".into(),
            ceiling
                .into_string()
                .map_err(|_| ComputeError::Execution("non-UTF-8 Git ceiling".into()))?,
        );

        #[cfg(target_os = "macos")]
        {
            if macos_seatbelt_available() {
                let mut profile = crate::build_macos_seatbelt_profile(
                    &self.repo_root,
                    job_dir,
                    &spec.readonly_paths,
                    false,
                )?;
                append_seatbelt_dir_rule(&mut profile, "deny", &self.compute_root);
                append_seatbelt_dir_rule(&mut profile, "allow", job_dir);
                append_seatbelt_dir_rule(&mut profile, "allow", &job_home);
                append_seatbelt_dir_rule(&mut profile, "allow", &job_tmp);
                let canon_job = fs::canonicalize(job_dir).unwrap_or_else(|_| job_dir.to_path_buf());
                for ro in &spec.readonly_paths {
                    let clean_ro = vepo_core::validate_rel_path(ro)
                        .map_err(|e| ComputeError::InvalidPlan(e.to_string()))?;
                    let full_ro = canon_job.join(&clean_ro);
                    profile.push_str(&format!(
                        "(deny file-write* (subpath \"{}\"))\n",
                        escape_seatbelt_path(&full_ro)
                    ));
                }
                let executable = if let Some((cas, digest)) = warm {
                    let name = super::engine::warm_program_name(program)?;
                    let path = cas.warm_program(digest, name, cancel)?;
                    let artifact = self
                        .compute_root
                        .canonicalize()?
                        .join("artifacts")
                        .join(digest);
                    if !path.starts_with(&artifact)
                        || artifact
                            .to_str()
                            .is_none_or(|s| s.chars().any(char::is_control))
                    {
                        return Err(ComputeError::ArtifactIntegrity(
                            "unexpected warm program location".into(),
                        ));
                    }
                    // Keep the verified mirror read-only even after workspace allowances.
                    append_seatbelt_dir_rule(&mut profile, "deny", &artifact);
                    path
                } else {
                    PathBuf::from(program)
                };
                let mut cmd = Command::new("/usr/bin/sandbox-exec");
                cmd.env_clear()
                    .arg("-p")
                    .arg(&profile)
                    .arg(executable)
                    .args(args)
                    .current_dir(job_dir)
                    .envs(&env_map);

                let (code, stdout, stderr, wall_ms, cpu_ms) = spawn_and_measure(&mut cmd, cancel)?;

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
        }

        if warm.is_some() {
            return Err(ComputeError::Execution(
                "warm programs require macOS Seatbelt".into(),
            ));
        }
        apply_readonly_chmod(job_dir, &spec.readonly_paths);
        let mut cmd = Command::new(program);
        cmd.env_clear()
            .args(args)
            .current_dir(job_dir)
            .envs(&env_map);
        spawn_and_measure(&mut cmd, cancel)
    }
}

#[cfg(target_os = "macos")]
fn escape_seatbelt_path(p: &Path) -> String {
    p.to_string_lossy()
        .replace('\\', "\\\\")
        .replace('"', "\\\"")
}

#[cfg(target_os = "macos")]
fn append_seatbelt_dir_rule(profile: &mut String, action: &str, dir: &Path) {
    let canon = fs::canonicalize(dir).unwrap_or_else(|_| dir.to_path_buf());
    profile.push_str(&format!(
        "({action} file-write* (subpath \"{}\"))\n",
        escape_seatbelt_path(&canon)
    ));
    if canon != dir {
        profile.push_str(&format!(
            "({action} file-write* (subpath \"{}\"))\n",
            escape_seatbelt_path(dir)
        ));
    }
}

/// Spawn `cmd`, drain stdout & stderr concurrently, and reap via `wait4` on Unix to
/// measure exact per-child CPU time (`ru_utime + ru_stime`) alongside wall time.
fn spawn_and_measure(
    cmd: &mut Command,
    cancel: Option<&AtomicBool>,
) -> Result<(i32, String, String, u64, u64), ComputeError> {
    cmd.stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());

    let t0 = Instant::now();
    let spawned = {
        // Where std cannot create a pipe with close-on-exec set atomically
        // (macOS has no `pipe2`), a step spawned by another worker in that
        // window inherits this step's output pipes. The drain below would then
        // wait for that unrelated step to exit. Spawn one step at a time.
        static SPAWN: std::sync::Mutex<()> = std::sync::Mutex::new(());
        let _one_at_a_time = SPAWN.lock().unwrap_or_else(|e| e.into_inner());
        super::check_cancelled(cancel)?;
        cmd.spawn()
    };
    let mut child = spawned.map_err(|e| {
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
        if name.is_empty()
            || matches!(name, "." | ".." | ".git" | ".vepo")
            || name.contains(['/', '\\', '\0'])
        {
            return Err(ComputeError::Execution(format!(
                "invalid git tree entry name {name:?}"
            )));
        }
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
            let clean_rel = rel.trim_end_matches('/');
            if vepo_core::validate_rel_path(clean_rel).as_deref() != Ok(clean_rel) {
                continue;
            }
            if ensure_no_symlink_ancestors(job_dir, clean_rel).is_err() {
                continue;
            }
            let p = job_dir.join(clean_rel);
            let Ok(meta) = fs::symlink_metadata(&p) else {
                continue;
            };
            if meta.file_type().is_symlink() {
                continue;
            }
            for entry in WalkDir::new(&p)
                .follow_links(false)
                .follow_root_links(false)
                .into_iter()
                .flatten()
            {
                if entry.file_type().is_symlink() {
                    continue;
                }
                if let Ok(entry_meta) = fs::symlink_metadata(entry.path()) {
                    if !entry_meta.file_type().is_symlink() {
                        let mode = entry_meta.permissions().mode() & !0o222;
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

#[cfg(all(test, unix))]
mod cleanup_tests {
    use super::*;
    use std::os::unix::fs::{symlink, PermissionsExt};

    #[test]
    fn writable_job_unlinks_readonly_files_without_chmod() {
        let root = TempDir::new().unwrap();
        let path = root.path().join("job");
        fs::create_dir_all(path.join("ws")).unwrap();
        let file = root.path().join("original");
        fs::write(&file, "shared").unwrap();
        fs::set_permissions(&file, fs::Permissions::from_mode(0o444)).unwrap();
        fs::hard_link(&file, path.join("ws/input")).unwrap();
        drop(TempJobDir { path: path.clone() });
        assert!(!path.try_exists().unwrap());
        assert_eq!(file.metadata().unwrap().permissions().mode() & 0o777, 0o444);
    }

    #[test]
    fn readonly_job_subdirectory_is_removed_without_following_links() {
        let root = TempDir::new().unwrap();
        let path = root.path().join("job");
        let output = path.join("ws/artifacts");
        fs::create_dir_all(&output).unwrap();
        let outside = root.path().join("outside");
        fs::create_dir(&outside).unwrap();
        let sentinel = outside.join("sentinel");
        fs::write(&sentinel, "keep").unwrap();
        fs::set_permissions(&sentinel, fs::Permissions::from_mode(0o444)).unwrap();
        symlink(&outside, output.join("link")).unwrap();
        fs::write(output.join("result"), "done").unwrap();
        fs::set_permissions(&output, fs::Permissions::from_mode(0o555)).unwrap();
        drop(TempJobDir { path: path.clone() });
        assert!(!path.try_exists().unwrap());
        assert_eq!(fs::read_to_string(&sentinel).unwrap(), "keep");
        assert_eq!(
            sentinel.metadata().unwrap().permissions().mode() & 0o777,
            0o444
        );
    }
}

#[cfg(all(test, unix))]
mod spawn_fd_tests {
    use super::*;

    /// A step must not inherit the output pipes of a step spawned concurrently
    /// by another worker. Otherwise the short step's report is held until the
    /// long step exits. Nothing else in this test binary may create a pipe or
    /// spawn while this runs, so it is ignored by default:
    /// `cargo test -p vepo-project --lib peer_pipes -- --ignored`
    #[test]
    #[ignore = "needs a process with no other spawning threads"]
    fn concurrent_steps_do_not_inherit_peer_pipes() {
        let fds = || {
            let mut cmd = Command::new("/bin/ls");
            cmd.arg("/dev/fd");
            let (code, stdout, _, _, _) = spawn_and_measure(&mut cmd, None).unwrap();
            assert_eq!(code, 0);
            stdout
        };
        let expected = fds();
        let leaks: usize = std::thread::scope(|s| {
            let workers: Vec<_> = (0..8)
                .map(|_| s.spawn(|| (0..150).filter(|_| fds() != expected).count()))
                .collect();
            workers.into_iter().map(|w| w.join().unwrap()).sum()
        });
        assert_eq!(
            leaks, 0,
            "of 1200 concurrent spawns (expected {expected:?})"
        );
    }
}

use crate::linux_overlay::shell_escape;
use crate::{
    ExecReport, MountOpts, MountedCheckout, ProjectError, Projector, RawWrite, RawWriteSet,
};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::Instant;
use vepo_core::validate_rel_path;
use vepo_direct::VirtualView;

static VM_COUNTER: AtomicU64 = AtomicU64::new(0);

/// macOS MicroVM Projector (VirtioFS + In-Guest Linux Kernel `overlayfs` via Lima):
/// Gives macOS hosts full canonical path invariance (Python `.venv`, CMake),
/// O(1) 3ms `overlayfs` mounts, `readonly_paths` bind-mounts, and `DeleteFile` whiteouts!
pub struct MacMicroVMProjector {
    repo_root: PathBuf,
    vm_name: String,
    guest_repo_path: String,
}

impl MacMicroVMProjector {
    pub fn new(repo_root: impl AsRef<Path>, vm_name: impl Into<String>) -> Self {
        let repo_root = fs::canonicalize(repo_root.as_ref())
            .unwrap_or_else(|_| repo_root.as_ref().to_path_buf());
        let guest_repo_path = repo_root.to_string_lossy().to_string();
        Self {
            repo_root,
            vm_name: vm_name.into(),
            guest_repo_path,
        }
    }

    pub fn detect_running_lima_vm() -> Option<String> {
        let out = Command::new("limactl")
            .args(["list", "--format", "{{.Name}}\t{{.Status}}"])
            .output()
            .ok()?;
        if !out.status.success() {
            return None;
        }
        let text = String::from_utf8_lossy(&out.stdout);
        for line in text.lines() {
            let mut parts = line.split('\t');
            if let (Some(name), Some(status)) = (parts.next(), parts.next()) {
                if status.trim().eq_ignore_ascii_case("running") {
                    return Some(name.trim().to_string());
                }
            }
        }
        None
    }
}

impl Projector for MacMicroVMProjector {
    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError> {
        let t0 = Instant::now();
        let seq = VM_COUNTER.fetch_add(1, Ordering::Relaxed);
        let run_id = format!("vm-ovl-{}-{seq}", std::process::id());
        let guest_base = format!("/tmp/vepo-{run_id}");
        let host_stage = self.repo_root.join(".vepo").join("vm-stage").join(&run_id);
        fs::create_dir_all(&host_stage)?;

        let mut applied_paths = Vec::new();
        let mut deleted_paths = Vec::new();
        for raw_rel in view.touched_paths() {
            let rel = validate_rel_path(&raw_rel)?;
            if let Some((bytes, executable)) = view.read_file(&rel)? {
                let dst = host_stage.join(&rel);
                if let Some(p) = dst.parent() {
                    fs::create_dir_all(p)?;
                }
                fs::write(&dst, &bytes)?;
                #[cfg(unix)]
                if executable {
                    use std::os::unix::fs::PermissionsExt;
                    let _ = fs::set_permissions(&dst, fs::Permissions::from_mode(0o755));
                }
                applied_paths.push(rel);
            } else {
                deleted_paths.push(rel);
            }
        }
        if let Some(env_content) = &opts.virtual_env_file {
            fs::write(host_stage.join(".env"), env_content)?;
            applied_paths.push(".env".to_string());
        }

        Ok(MountedCheckout {
            mount_path: PathBuf::from(&self.guest_repo_path),
            canonical_path: self.repo_root.clone(),
            applied_paths,
            deleted_paths,
            pre_snapshot: BTreeMap::new(),
            upper_dir: Some(host_stage),
            work_dir: Some(PathBuf::from(guest_base)),
            cold_ms: 0,
            mount_ms: t0.elapsed().as_millis(),
            warmth: vepo_core::events::RunWarmth::Unknown,
            slot_index: 0,
            readonly_slot: false,
            slot_lock: None,
            captured_changed_paths: std::sync::Arc::new(std::sync::Mutex::new(None)),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
            no_sandbox: opts.no_sandbox,
            direct_seatbelt: false,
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
        let host_stage = checkout
            .upper_dir
            .as_ref()
            .ok_or_else(|| ProjectError::Backend("missing stage dir".into()))?;
        let guest_tmp = checkout
            .work_dir
            .as_ref()
            .ok_or_else(|| ProjectError::Backend("missing guest work dir".into()))?;

        let guest_upper = format!("{}/upper", guest_tmp.display());
        let guest_work = format!("{}/work", guest_tmp.display());

        let mut env_prefix = String::new();
        for (k, v) in extra_env {
            env_prefix.push_str(&format!("export {}={}; ", k, shell_escape(v)));
        }

        let mut inner_setup = format!(
            "mount -t overlay overlay -o lowerdir={repo},upperdir={upper},workdir={work} {repo} && cd {repo}",
            repo = shell_escape(&self.guest_repo_path),
            upper = shell_escape(&guest_upper),
            work = shell_escape(&guest_work),
        );
        for del in &checkout.deleted_paths {
            let clean = validate_rel_path(del)?;
            inner_setup.push_str(&format!(" && rm -f {}", shell_escape(&clean)));
        }
        for ro in readonly_paths {
            let clean = validate_rel_path(ro)?;
            let esc = shell_escape(&clean);
            inner_setup.push_str(&format!(
                " && if [ -e {esc} ]; then mount --bind {esc} {esc} && mount -o remount,ro,bind {esc}; fi"
            ));
        }
        let inner_script = format!("{inner_setup} && {env_prefix}exec \"$@\"");

        let guest_args_str = std::iter::once(shell_escape(program))
            .chain(args.iter().map(|a| shell_escape(a)))
            .collect::<Vec<_>>()
            .join(" ");

        let guest_script = format!(
            "set -e; mkdir -p {upper} {work}; \
             if [ -d {stage} ]; then cp -a {stage}/. {upper}/ 2>/dev/null || true; fi; \
             sudo unshare -m sh -c {inner} -- {cmd_args}",
            upper = shell_escape(&guest_upper),
            work = shell_escape(&guest_work),
            stage = shell_escape(&host_stage.to_string_lossy()),
            inner = shell_escape(&inner_script),
            cmd_args = guest_args_str,
        );

        let t_exec = Instant::now();
        let output = Command::new("limactl")
            .args(["shell", &self.vm_name, "--", "bash", "-c", &guest_script])
            .output()?;
        let exec_us = t_exec.elapsed().as_micros() as u64;

        Ok(ExecReport {
            exit_code: output.status.code().unwrap_or(-1),
            stdout: String::from_utf8_lossy(&output.stdout).to_string(),
            stderr: String::from_utf8_lossy(&output.stderr).to_string(),
            duration_ms: t0.elapsed().as_millis(),
            duration_us: exec_us,
        })
    }

    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError> {
        let Some(guest_tmp) = &checkout.work_dir else {
            return Ok(RawWriteSet {
                writes: Vec::new(),
                ignored_artifacts: Vec::new(),
            });
        };
        let guest_upper = format!("{}/upper", guest_tmp.display());
        let list_out = Command::new("limactl")
            .args([
                "shell",
                &self.vm_name,
                "--",
                "find",
                &guest_upper,
                "-type",
                "f",
                "-printf",
                "%P\\n",
            ])
            .output()?;

        let mut writes = Vec::new();
        if list_out.status.success() {
            for rel in String::from_utf8_lossy(&list_out.stdout).lines() {
                if rel.is_empty() {
                    continue;
                }
                let full_guest = format!("{guest_upper}/{rel}");
                let cat = Command::new("limactl")
                    .args(["shell", &self.vm_name, "--", "cat", &full_guest])
                    .output()?;
                if cat.status.success() {
                    writes.push(RawWrite {
                        path: rel.to_string(),
                        content: Some(cat.stdout),
                        executable: false,
                        symlink_target: None,
                    });
                }
            }
        }
        Ok(RawWriteSet {
            writes,
            ignored_artifacts: Vec::new(),
        })
    }

    fn unmount(&self, checkout: MountedCheckout) -> Result<(), ProjectError> {
        if let Some(host_stage) = checkout.upper_dir {
            let _ = fs::remove_dir_all(host_stage);
        }
        if let Some(guest_tmp) = checkout.work_dir {
            let _ = Command::new("limactl")
                .args([
                    "shell",
                    &self.vm_name,
                    "--",
                    "sudo",
                    "rm",
                    "-rf",
                    &guest_tmp.to_string_lossy(),
                ])
                .output();
        }
        Ok(())
    }
}

use crate::linux_overlay::shell_escape;
use crate::{
    ExecReport, MountOpts, MountedCheckout, ProjectError, Projector, RawWrite, RawWriteSet,
};
use std::collections::BTreeMap;
use std::fs;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::Instant;
use vepo_core::validate_rel_path;
use vepo_direct::VirtualView;

static REMOTE_COUNTER: AtomicU64 = AtomicU64::new(0);

/// Remote Linux Execution Projector ("Thin Authoring, Thick Virtual Execution"):
/// Ships only the tiny Delta (~10 KB) over SSH to a remote Linux host that already holds `Base`
/// and warm `target/` / `node_modules`, mounts kernel `overlayfs` at the canonical remote repo path,
/// executes the command, and streams results + source writes back!
pub struct RemoteOverlayProjector {
    remote_host: String,
    remote_repo: String,
    use_sudo: bool,
}

impl RemoteOverlayProjector {
    pub fn new(
        remote_host: impl Into<String>,
        remote_repo: impl Into<String>,
        use_sudo: bool,
    ) -> Self {
        Self {
            remote_host: remote_host.into(),
            remote_repo: remote_repo.into(),
            use_sudo,
        }
    }
}

impl Projector for RemoteOverlayProjector {
    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError> {
        let t0 = Instant::now();
        let seq = REMOTE_COUNTER.fetch_add(1, Ordering::Relaxed);
        let run_id = format!("remote-ovl-{}-{seq}", std::process::id());
        let local_stage = std::env::temp_dir().join("vepo-remote-stage").join(&run_id);
        let remote_tmp = format!("/tmp/vepo-{run_id}");
        fs::create_dir_all(&local_stage)?;

        let mut applied_paths = Vec::new();
        let mut deleted_paths = Vec::new();
        for raw_rel in view.touched_paths() {
            let rel = validate_rel_path(&raw_rel)?;
            if let Some((bytes, executable)) = view.read_file(&rel)? {
                let dst = local_stage.join(&rel);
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
            fs::write(local_stage.join(".env"), env_content)?;
            applied_paths.push(".env".to_string());
        }

        // Ship tiny staged Delta (~KB) to remote Linux host via `tar -cf - | ssh <host> tar -xf -`
        let mut tar = Command::new("tar")
            .args(["-C", &local_stage.to_string_lossy(), "-cf", "-", "."])
            .stdout(Stdio::piped())
            .spawn()?;
        let tar_out = tar
            .stdout
            .take()
            .ok_or_else(|| ProjectError::Backend("failed to capture tar stdout".into()))?;
        let remote_unpack = format!(
            "mkdir -p {rt}/upper {rt}/work && tar -C {rt}/upper -xf -",
            rt = shell_escape(&remote_tmp)
        );
        let ssh_status = Command::new("ssh")
            .args([&self.remote_host, &remote_unpack])
            .stdin(Stdio::from(tar_out))
            .status()?;
        let _ = tar.wait();
        if !ssh_status.success() {
            return Err(ProjectError::Backend(format!(
                "failed to ship delta over ssh to {}",
                self.remote_host
            )));
        }

        Ok(MountedCheckout {
            mount_path: PathBuf::from(&self.remote_repo),
            canonical_path: PathBuf::from(&self.remote_repo),
            applied_paths,
            deleted_paths,
            pre_snapshot: BTreeMap::new(),
            upper_dir: Some(local_stage),
            work_dir: Some(PathBuf::from(remote_tmp)),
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
        let remote_tmp = checkout
            .work_dir
            .as_ref()
            .ok_or_else(|| ProjectError::Backend("missing remote tmp dir".into()))?;
        let upper = format!("{}/upper", remote_tmp.display());
        let work = format!("{}/work", remote_tmp.display());

        let mut env_prefix = String::new();
        for (k, v) in extra_env {
            env_prefix.push_str(&format!("export {}={}; ", k, shell_escape(v)));
        }

        let mut inner_setup = format!(
            "mount -t overlay overlay -o lowerdir={repo},upperdir={upper},workdir={work} {repo} && cd {repo}",
            repo = shell_escape(&self.remote_repo),
            upper = shell_escape(&upper),
            work = shell_escape(&work),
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
        let cmd_args = std::iter::once(shell_escape(program))
            .chain(args.iter().map(|a| shell_escape(a)))
            .collect::<Vec<_>>()
            .join(" ");

        let unshare_prefix = if self.use_sudo {
            "sudo unshare -m"
        } else {
            "unshare -r -m"
        };
        let remote_cmd = format!(
            "{unshare_prefix} sh -c {} -- {}",
            shell_escape(&inner_script),
            cmd_args
        );

        let t_exec = Instant::now();
        let output = Command::new("ssh")
            .args([&self.remote_host, &remote_cmd])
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
        let Some(remote_tmp) = &checkout.work_dir else {
            return Ok(RawWriteSet {
                writes: Vec::new(),
                ignored_artifacts: Vec::new(),
            });
        };
        let upper = format!("{}/upper", remote_tmp.display());
        let list_cmd = format!("find {} -type f -printf '%P\\n'", shell_escape(&upper));
        let list_out = Command::new("ssh")
            .args([&self.remote_host, &list_cmd])
            .output()?;
        let mut writes = Vec::new();
        if list_out.status.success() {
            for rel in String::from_utf8_lossy(&list_out.stdout).lines() {
                if rel.is_empty() {
                    continue;
                }
                let cat_cmd = format!("cat {}", shell_escape(&format!("{upper}/{rel}")));
                let cat = Command::new("ssh")
                    .args([&self.remote_host, &cat_cmd])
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
        if let Some(local_stage) = checkout.upper_dir {
            let _ = fs::remove_dir_all(local_stage);
        }
        if let Some(remote_tmp) = checkout.work_dir {
            let rm_cmd = format!("rm -rf {}", shell_escape(&remote_tmp.to_string_lossy()));
            let _ = Command::new("ssh")
                .args([&self.remote_host, &rm_cmd])
                .output();
        }
        Ok(())
    }
}

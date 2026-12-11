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
use walkdir::WalkDir;

static OVERLAY_COUNTER: AtomicU64 = AtomicU64::new(0);

pub struct LinuxOverlayProjector {
    repo_root: PathBuf,
    use_sudo: bool,
    isolate_network: bool,
}

impl LinuxOverlayProjector {
    pub fn new(repo_root: impl AsRef<Path>, use_sudo: bool, isolate_network: bool) -> Self {
        let repo_root = fs::canonicalize(repo_root.as_ref())
            .unwrap_or_else(|_| repo_root.as_ref().to_path_buf());
        Self {
            repo_root,
            use_sudo,
            isolate_network,
        }
    }
}

impl Projector for LinuxOverlayProjector {
    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError> {
        let t0 = Instant::now();
        let seq = OVERLAY_COUNTER.fetch_add(1, Ordering::Relaxed);
        let run_id = format!("ovl-{}-{seq}", std::process::id());
        // Always place upper/work OUTSIDE repo_root lowerdir (required by Linux overlayfs!)
        let base_tmp = std::env::temp_dir().join("vepo-overlays").join(run_id);
        let upper = base_tmp.join("upper");
        let work = base_tmp.join("work");
        fs::create_dir_all(&upper)?;
        fs::create_dir_all(&work)?;

        let mut applied_paths = Vec::new();
        let mut deleted_paths = Vec::new();
        for raw_rel in view.touched_paths() {
            let rel = validate_rel_path(&raw_rel)?;
            let dst = upper.join(&rel);
            if let Some((bytes, executable)) = view.read_file(&rel)? {
                if let Some(parent) = dst.parent() {
                    fs::create_dir_all(parent)?;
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

        let (slot_index, slot_lock) = acquire_linux_slot()?;
        let rendered_env = opts.virtual_env_file.clone().or_else(|| {
            vepo_core::VepoConfig::render_env_map(
                &opts.env_templates,
                slot_index,
                opts.delta_name.as_deref().unwrap_or("delta"),
            )
        });
        if let Some(env_content) = &rendered_env {
            fs::write(upper.join(".env"), env_content)?;
            applied_paths.push(".env".to_string());
        }
        Ok(MountedCheckout {
            mount_path: self.repo_root.clone(),
            canonical_path: self.repo_root.clone(),
            applied_paths,
            deleted_paths,
            pre_snapshot: BTreeMap::new(),
            upper_dir: Some(upper),
            work_dir: Some(work),
            cold_ms: 0,
            mount_ms: t0.elapsed().as_millis(),
            slot_index,
            readonly_slot: false,
            slot_lock: Some(slot_lock),
            captured_changed_paths: std::sync::Arc::new(std::sync::Mutex::new(None)),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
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
        let upper = checkout
            .upper_dir
            .as_ref()
            .ok_or_else(|| ProjectError::Backend("missing upper_dir".into()))?;
        let work = checkout
            .work_dir
            .as_ref()
            .ok_or_else(|| ProjectError::Backend("missing work_dir".into()))?;

        let mut setup = format!(
            "mount -t overlay overlay -o lowerdir={repo},upperdir={upper},workdir={work} {repo} && cd {repo}",
            repo = shell_escape(&self.repo_root.to_string_lossy()),
            upper = shell_escape(&upper.to_string_lossy()),
            work = shell_escape(&work.to_string_lossy()),
        );
        if self.isolate_network {
            setup = format!("ip link set lo up 2>/dev/null || true; {setup}");
        }

        // Materialize DeleteFile ops inside the mounted overlay (creates proper kernel whiteouts!)
        for del in &checkout.deleted_paths {
            let clean = validate_rel_path(del)?;
            setup.push_str(&format!(" && rm -f {}", shell_escape(&clean)));
        }

        // Enforce readonly_paths via read-only bind mounts inside the private mount namespace!
        for ro in readonly_paths {
            let clean = validate_rel_path(ro)?;
            let esc = shell_escape(&clean);
            setup.push_str(&format!(
                " && if [ -e {esc} ]; then mount --bind {esc} {esc} && mount -o remount,ro,bind {esc}; fi"
            ));
        }

        let shell_cmd = format!("{setup} && exec \"$@\"");

        let mut cmd = if self.use_sudo {
            let mut c = Command::new("sudo");
            c.arg("unshare");
            c
        } else {
            Command::new("unshare")
        };

        if !self.use_sudo {
            cmd.arg("-r");
        }
        cmd.arg("-m");
        if self.isolate_network {
            cmd.arg("-n");
        }
        cmd.arg("sh")
            .arg("-c")
            .arg(&shell_cmd)
            .arg("--")
            .arg(program)
            .args(args);

        for (k, v) in extra_env {
            cmd.env(k, v);
        }

        let output = crate::run_command_tee(&mut cmd, checkout.stream_output)?;
        Ok(ExecReport {
            exit_code: output.status.code().unwrap_or(-1),
            stdout: String::from_utf8_lossy(&output.stdout).to_string(),
            stderr: String::from_utf8_lossy(&output.stderr).to_string(),
            duration_ms: t0.elapsed().as_millis(),
        })
    }

    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError> {
        let Some(upper) = &checkout.upper_dir else {
            return Ok(RawWriteSet {
                writes: Vec::new(),
                ignored_artifacts: Vec::new(),
            });
        };

        let mut writes = Vec::new();
        for entry in WalkDir::new(upper).into_iter().flatten() {
            let p = entry.path();
            if p == upper {
                continue;
            }
            let Ok(rel) = p.strip_prefix(upper) else {
                continue;
            };
            let rel_str = rel.to_string_lossy().replace('\\', "/");

            #[cfg(unix)]
            {
                use std::os::unix::fs::{FileTypeExt, MetadataExt, PermissionsExt};
                if let Ok(meta) = fs::symlink_metadata(p) {
                    if meta.file_type().is_char_device() && meta.rdev() == 0 {
                        writes.push(RawWrite {
                            path: rel_str,
                            content: None,
                            executable: false,
                            symlink_target: None,
                        });
                        continue;
                    }
                    if meta.file_type().is_file() {
                        let bytes = fs::read(p)?;
                        let executable = meta.permissions().mode() & 0o111 != 0;
                        writes.push(RawWrite {
                            path: rel_str,
                            content: Some(bytes),
                            executable,
                            symlink_target: None,
                        });
                    }
                }
            }
        }

        Ok(RawWriteSet {
            writes,
            ignored_artifacts: Vec::new(),
        })
    }

    fn unmount(&self, checkout: MountedCheckout) -> Result<(), ProjectError> {
        if let Some(upper) = checkout.upper_dir {
            if let Some(parent) = upper.parent() {
                let _ = fs::remove_dir_all(parent);
            }
        }
        Ok(())
    }
}

pub(crate) fn shell_escape(s: &str) -> String {
    format!("'{}'", s.replace('\'', "'\\''"))
}

fn acquire_linux_slot() -> Result<(usize, std::sync::Arc<fs::File>), ProjectError> {
    let slots_dir = std::env::temp_dir().join("vepo-linux-slots");
    fs::create_dir_all(&slots_dir)?;
    for idx in 0..64 {
        let lock_path = slots_dir.join(format!("slot-{idx}.lock"));
        let file = fs::OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(&lock_path)?;
        #[cfg(unix)]
        let acquired = {
            use std::os::unix::io::AsRawFd;
            unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) == 0 }
        };
        #[cfg(not(unix))]
        let acquired = true;
        if acquired {
            return Ok((idx, std::sync::Arc::new(file)));
        }
    }
    Err(ProjectError::Backend(
        "all 64 Linux overlay slots are currently busy".into(),
    ))
}

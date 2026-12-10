use crate::{ExecReport, MountOpts, MountedCheckout, ProjectError, Projector, RawWrite, RawWriteSet};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Instant;
use vepo_direct::VirtualView;
use walkdir::WalkDir;

/// Linux Kernel `overlayfs` + Private Mount Namespace Projector:
/// - O(1) cold mount (~3 ms) independent of repo size
/// - Mounts directly over the EXACT canonical `<repo_root>` path (`unshare -m`)
/// - Optional network namespace (`unshare -m -n`) for zero port collisions
/// - O(changed) write capture straight from `upper/` (including overlayfs whiteouts)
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
    fn mount(&self, view: &VirtualView<'_>, opts: &MountOpts) -> Result<MountedCheckout, ProjectError> {
        let t0 = Instant::now();
        let run_id = format!(
            "ovl-{}-{}",
            std::process::id(),
            t0.elapsed().as_nanos()
        );
        let base_tmp = self.repo_root.join(".vepo").join("overlays").join(run_id);
        let upper = base_tmp.join("upper");
        let work = base_tmp.join("work");
        fs::create_dir_all(&upper)?;
        fs::create_dir_all(&work)?;

        let mut applied_paths = Vec::new();
        for rel in view.touched_paths() {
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
            }
            applied_paths.push(rel);
        }

        if let Some(env_content) = &opts.virtual_env_file {
            fs::write(upper.join(".env"), env_content)?;
            applied_paths.push(".env".to_string());
        }

        Ok(MountedCheckout {
            mount_path: self.repo_root.clone(),
            canonical_path: self.repo_root.clone(),
            applied_paths,
            pre_snapshot: BTreeMap::new(),
            upper_dir: Some(upper),
            work_dir: Some(work),
            mount_ms: t0.elapsed().as_millis(),
            slot_lock: None,
        })
    }

    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        extra_env: &BTreeMap<String, String>,
        _readonly_paths: &[String],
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

        let mut shell_cmd = format!(
            "mount -t overlay overlay -o lowerdir={repo},upperdir={upper},workdir={work} {repo} && cd {repo} && exec \"$@\"",
            repo = shell_escape(&self.repo_root.to_string_lossy()),
            upper = shell_escape(&upper.to_string_lossy()),
            work = shell_escape(&work.to_string_lossy()),
        );
        if self.isolate_network {
            shell_cmd = format!("ip link set lo up 2>/dev/null || true; {shell_cmd}");
        }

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

        let output = cmd.output()?;
        Ok(ExecReport {
            exit_code: output.status.code().unwrap_or(-1),
            stdout: String::from_utf8_lossy(&output.stdout).to_string(),
            stderr: String::from_utf8_lossy(&output.stderr).to_string(),
            duration_ms: t0.elapsed().as_millis(),
        })
    }

    /// O(changed) write capture straight from `upper/`!
    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError> {
        let Some(upper) = &checkout.upper_dir else {
            return Ok(RawWriteSet { writes: Vec::new() });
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
                    // OverlayFS whiteout is a character device with rdev == 0
                    if meta.file_type().is_char_device() && meta.rdev() == 0 {
                        writes.push(RawWrite {
                            path: rel_str,
                            content: None,
                            executable: false,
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
                        });
                    }
                }
            }
        }

        Ok(RawWriteSet { writes })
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

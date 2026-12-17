use super::{ExecReport, Tools, VfsEngine};
use anyhow::{ensure, Context, Result};
use std::{
    fs,
    path::Path,
    process::Command,
    sync::{Arc, Mutex},
    time::Instant,
};

/// No host worktree, user home, ancestor modules or host environment. Both
/// preparation and execution see /work, including paths baked into bin shims.
fn sandbox(work: &Path, tools: &Tools, install: bool) -> Command {
    let mut cmd = Command::new("/usr/bin/bwrap");
    cmd.env_clear().args([
        "--die-with-parent",
        "--unshare-user",
        "--unshare-pid",
        "--unshare-ipc",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/lib",
        "/lib",
        "--symlink",
        "usr/lib64",
        "/lib64",
        "--symlink",
        "usr/bin",
        "/bin",
        "--dev",
        "/dev",
        "--proc",
        "/proc",
        "--tmpfs",
        "/tmp",
        "--ro-bind",
        "/etc/hosts",
        "/etc/hosts",
        "--ro-bind",
        "/etc/ssl/openssl.cnf",
        "/etc/ssl/openssl.cnf",
        "--setenv",
        "HOME",
        "/tmp/home",
        "--dir",
        "/tmp/home",
        "--setenv",
        "TMPDIR",
        "/tmp",
        "--setenv",
        "PATH",
        "/tools:/usr/bin:/bin",
        "--setenv",
        "CI",
        "true",
        "--setenv",
        "USER",
        "vepo",
    ]);
    if install {
        cmd.args([
            "--ro-bind",
            "/etc/resolv.conf",
            "/etc/resolv.conf",
            "--ro-bind",
            "/etc/ssl/certs",
            "/etc/ssl/certs",
        ]);
    } else {
        // Treat any disagreement as an error. Never let an implicit install
        // replace the requested immutable graph during a command.
        cmd.args([
            "--unshare-net",
            "--setenv",
            "pnpm_config_verify_deps_before_run",
            "error",
        ]);
    }
    cmd.arg("--ro-bind")
        .arg(&tools.node)
        .arg("/tools/node")
        .arg("--ro-bind")
        .arg(&tools.pnpm)
        .arg("/tools/pnpm")
        .arg("--bind")
        .arg(work)
        .args(["/work", "--chdir", "/work", "--"]);
    cmd
}

pub(super) fn install(work: &Path, tools: &Tools, filter: &[String]) -> Result<[String; 2]> {
    let version = |args: &[&str]| -> Result<String> {
        let out = sandbox(work, tools, false)
            .args(args)
            .output()
            .context("launching bubblewrap")?;
        ensure!(
            out.status.success(),
            "standalone {} unavailable: {}",
            args[0],
            String::from_utf8_lossy(&out.stderr)
        );
        Ok(String::from_utf8(out.stdout)?.trim().to_owned())
    };
    let node = version(&[
        "node",
        "-p",
        "JSON.stringify([process.version,process.versions.modules,process.platform,process.arch])",
    ])?;
    let pnpm = version(&["pnpm", "--version"])?;
    let manifest: serde_json::Value =
        serde_json::from_slice(&fs::read(work.join("package.json"))?)?;
    ensure!(
        manifest["packageManager"] == format!("pnpm@{pnpm}"),
        "packageManager must match the standalone pnpm version"
    );
    // Let pnpm expand each exact name to its workspace dependencies.
    // A nested package.json alone does not prove workspace membership. With
    // several selectors pnpm can silently ignore just one unmatched name.
    let selected = |network| {
        let mut cmd = sandbox(work, tools, network);
        cmd.arg("pnpm");
        for pkg in filter {
            cmd.arg("--filter").arg(format!("{pkg}..."));
        }
        cmd
    };
    if !filter.is_empty() {
        let out = selected(false)
            .args(["list", "--recursive", "--depth", "-1", "--json"])
            .output()?;
        ensure!(
            out.status.success(),
            "cannot resolve workspace package filter"
        );
        let projects: Vec<serde_json::Value> = serde_json::from_slice(&out.stdout)
            .context("cannot resolve workspace package filter")?;
        for pkg in filter {
            ensure!(
                projects.iter().any(|p| p["name"] == *pkg),
                "unknown workspace package in filter: {pkg}"
            );
        }
    }
    let out = selected(true)
        .args([
            "install",
            "--frozen-lockfile",
            "--ignore-scripts",
            "--ignore-pnpmfile",
        ])
        .output()?;
    ensure!(
        out.status.success(),
        "frozen pnpm install failed: {}{}",
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr)
    );
    Ok([node, pnpm])
}

pub(super) fn execute(
    engine: VfsEngine,
    tools: &Tools,
    command: &[String],
    registry: &Path,
    cancellation: Option<&super::AtomicBool>,
) -> Result<(ExecReport, String, String)> {
    let attempt = super::attempt::Attempt::begin(registry)?;
    let path = attempt.path();
    let result = (|| {
        let session =
            crate::lazy_slot::mount_engine(Arc::new(Mutex::new(engine)), &path, &attempt.name)?;
        let start = Instant::now();
        let cmd = &mut sandbox(&path, tools, false);
        cmd.args(command);
        let out = match cancellation {
            None => cmd.output()?,
            Some(flag) => cancellable_output(cmd, flag)?,
        };
        let elapsed = start.elapsed();
        drop(session);
        let mut digest = blake3::Hasher::new();
        for bytes in [&out.stdout, &out.stderr] {
            digest
                .update(&(bytes.len() as u64).to_le_bytes())
                .update(bytes);
        }
        Ok((
            ExecReport {
                exit_code: out.status.code().unwrap_or(1),
                stdout: String::from_utf8_lossy(&out.stdout).into_owned(),
                stderr: String::from_utf8_lossy(&out.stderr).into_owned(),
                duration_ms: elapsed.as_millis(),
                duration_us: elapsed.as_micros() as u64,
            },
            attempt.name.clone(),
            digest.finalize().to_string(),
        ))
    })();
    attempt
        .retire()
        .with_context(|| format!("failed to retire {}", path.display()))?;
    result
}

// Own the child handle until reaped. Never signal a cached PID. The two
// readers keep a verbose child from filling either pipe while we wait.
fn cancellable_output(cmd: &mut Command, flag: &super::AtomicBool) -> Result<std::process::Output> {
    use std::{
        io::Read,
        process::{Output, Stdio},
        thread,
        time::Duration,
    };
    super::check_cancelled(Some(flag))?;
    let mut child = cmd
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()?;
    fn read(mut pipe: impl Read) -> std::io::Result<Vec<u8>> {
        let mut bytes = vec![];
        pipe.read_to_end(&mut bytes)?;
        Ok(bytes)
    }
    thread::scope(|scope| {
        let stdout = child.stdout.take().unwrap();
        let stderr = child.stderr.take().unwrap();
        let out = scope.spawn(move || read(stdout));
        let err = scope.spawn(move || read(stderr));
        let status = loop {
            if let Some(status) = child.try_wait()? {
                break status;
            }
            if flag.load(std::sync::atomic::Ordering::Acquire) {
                // Terminating the sandbox supervisor tears down the private
                // PID namespace. Do not release pins before reaping it.
                let _ = child.kill();
                break child.wait()?;
            }
            thread::sleep(Duration::from_millis(20));
        };
        let stdout = out
            .join()
            .map_err(|_| anyhow::anyhow!("stdout reader failed"))??;
        let stderr = err
            .join()
            .map_err(|_| anyhow::anyhow!("stderr reader failed"))??;
        super::check_cancelled(Some(flag))?;
        Ok(Output {
            status,
            stdout,
            stderr,
        })
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::{AtomicBool, Ordering};

    #[test]
    fn cancelled_requests_do_not_launch_or_accept_child_success() {
        let dir = tempfile::tempdir().unwrap();
        let marker = dir.path().join("started");
        let flag = AtomicBool::new(true);
        let mut cmd = Command::new("sh");
        cmd.arg("-c").arg("touch \"$1\"").arg("test").arg(&marker);
        assert!(cancellable_output(&mut cmd, &flag).is_err());
        assert!(!marker.exists());

        flag.store(false, Ordering::Release);
        std::thread::scope(|scope| {
            let worker = scope.spawn(|| {
                let mut cmd = Command::new("sh");
                cmd.arg("-c")
                    .arg("touch \"$1\"; exec sleep 5")
                    .arg("test")
                    .arg(&marker);
                cancellable_output(&mut cmd, &flag)
            });
            for _ in 0..300 {
                if marker.exists() {
                    break;
                }
                std::thread::sleep(std::time::Duration::from_millis(10));
            }
            flag.store(true, Ordering::Release);
            assert!(marker.exists());
            assert!(worker
                .join()
                .unwrap()
                .unwrap_err()
                .to_string()
                .contains("cancelled"));
        });
    }

    #[test]
    fn both_output_pipes_are_drained() {
        let mut cmd = Command::new("sh");
        cmd.args([
            "-c",
            "head -c 262144 /dev/zero; head -c 262145 /dev/zero >&2; exit 7",
        ]);
        let out = cancellable_output(&mut cmd, &AtomicBool::new(false)).unwrap();
        assert_eq!(out.stdout.len(), 262144);
        assert_eq!(out.stderr.len(), 262145);
        assert_eq!(out.status.code(), Some(7));
    }
}

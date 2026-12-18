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
fn sandbox(work: &Path, tools: Option<&Tools>, install: bool) -> Command {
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
        if tools.is_some() {
            "/tools:/usr/bin:/bin"
        } else {
            "/usr/bin:/bin"
        },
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
        cmd.arg("--unshare-net");
    }
    if let Some(tools) = tools {
        // Never let an implicit install replace the requested immutable graph.
        if !install {
            cmd.args(["--setenv", "pnpm_config_verify_deps_before_run", "error"]);
        }
        cmd.arg("--ro-bind")
            .arg(&tools.node)
            .arg("/tools/node")
            .arg("--ro-bind")
            .arg(&tools.pnpm)
            .arg("/tools/pnpm");
    }
    cmd.arg("--bind")
        .arg(work)
        .args(["/work", "--chdir", "/work", "--"]);
    cmd
}

pub(super) fn install(work: &Path, tools: &Tools, filter: &[String]) -> Result<[String; 2]> {
    let version = |args: &[&str]| -> Result<String> {
        let out = sandbox(work, Some(tools), false)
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
        let mut cmd = sandbox(work, Some(tools), network);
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

// Delay propagating errors from the command (or a nested mount) until this
// mount has retired and the FUSE worker has stopped.
fn with_mount<T>(
    registry: &Path,
    engine: Arc<Mutex<VfsEngine>>,
    run: impl FnOnce(&Path) -> Result<T>,
) -> Result<(T, String)> {
    let attempt = super::attempt::Attempt::begin(registry)?;
    let path = attempt.path();
    let retire = || {
        attempt
            .retire()
            .with_context(|| format!("failed to retire {}", path.display()))
    };
    let (output, worker) = match crate::lazy_slot::mount_engine(engine, &path, &attempt.name) {
        // Drop the remaining session fields (including the mount) here.
        Ok(session) => (run(&path), session.guard),
        Err(error) => {
            retire()?;
            return Err(error).context("mounting diagnostic FUSE");
        }
    };
    let retired = retire();
    // A lingering descriptor can outlive lazy unmount. Only seal after the
    // last FUSE request, and fail closed if the worker does not terminate.
    let wait = Instant::now();
    while !worker.is_finished() {
        ensure!(
            wait.elapsed() < std::time::Duration::from_secs(5),
            "diagnostic FUSE worker did not stop"
        );
        std::thread::sleep(std::time::Duration::from_millis(1));
    }
    worker
        .join()
        .map_err(|_| anyhow::anyhow!("diagnostic FUSE worker panicked"))?
        .context("servicing diagnostic FUSE")?;
    retired?;
    Ok((output?, attempt.name.clone()))
}

fn mounted_tools(root: &Path) -> Result<Tools> {
    // A noexec volume can make PATH search continue into /usr/bin. Fail
    // before starting the child when either pinned command is unavailable.
    let tools = Tools {
        node: root.join("node"),
        pnpm: root.join("pnpm"),
    };
    super::pinned::require_executable(&tools.node)?;
    super::pinned::require_executable(&tools.pnpm)?;
    Ok(tools)
}

pub(super) fn execute(
    engine: Arc<Mutex<VfsEngine>>,
    tools: Option<&Tools>,
    command: &[String],
    registry: &Path,
    cancellation: Option<&super::AtomicBool>,
    pinned: Option<&super::pinned::PinnedTools>,
) -> Result<(ExecReport, String, String)> {
    let ((out, elapsed), name) = with_mount(registry, engine, |work| {
        let run = |bindings: Option<&Tools>| {
            let start = Instant::now();
            let mut cmd = sandbox(work, bindings, false);
            cmd.args(command);
            let never_cancel = super::AtomicBool::new(false);
            let out = cancellable_output(&mut cmd, cancellation.unwrap_or(&never_cancel))?;
            Ok((out, start.elapsed()))
        };
        let Some(pair) = pinned else {
            return run(tools);
        };
        // Keep executable names outside the workspace and bind only the
        // authenticated pair. Mount failures must never retry with host tools.
        let tools = VfsEngine::for_tools(pair.node.clone(), pair.pnpm.clone());
        let (result, _) = with_mount(registry, Arc::new(Mutex::new(tools)), |root| {
            run(Some(&mounted_tools(root)?))
        })?;
        Ok(result)
    })?;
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
        name,
        digest.finalize().to_string(),
    ))
}

const STREAM_LIMIT: u64 = 1024 * 1024;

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
    fn read(pipe: impl Read, abort: &super::AtomicBool) -> Result<Vec<u8>> {
        let mut bytes = vec![];
        let result = pipe.take(STREAM_LIMIT + 1).read_to_end(&mut bytes);
        if result.is_err() || bytes.len() as u64 > STREAM_LIMIT {
            // Even a child ignoring EPIPE must be stopped and reaped.
            abort.store(true, std::sync::atomic::Ordering::Release);
            result?;
            anyhow::bail!("virtual diagnostic output exceeds 1 MiB per stream");
        }
        Ok(bytes)
    }
    let abort = super::AtomicBool::new(false);
    thread::scope(|scope| {
        let stdout = child.stdout.take().unwrap();
        let stderr = child.stderr.take().unwrap();
        let out = scope.spawn(|| read(stdout, &abort));
        let err = scope.spawn(|| read(stderr, &abort));
        let status = loop {
            if let Some(status) = child.try_wait()? {
                break status;
            }
            if flag.load(std::sync::atomic::Ordering::Acquire)
                || abort.load(std::sync::atomic::Ordering::Acquire)
            {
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
    fn mounted_tools_require_executable_bind_sources() {
        use std::os::unix::fs::PermissionsExt;
        let dir = tempfile::tempdir().unwrap();
        let root = dir.path();
        for file in ["node", "pnpm"] {
            let path = root.join(file);
            fs::write(&path, b"tool").unwrap();
            assert!(mounted_tools(root).is_err());
            fs::set_permissions(path, fs::Permissions::from_mode(0o700)).unwrap();
        }
        let tools = mounted_tools(root).unwrap();
        let cmd = sandbox(Path::new("/workspace"), Some(&tools), false);
        let args: Vec<_> = cmd.get_args().collect();
        for file in ["node", "pnpm"] {
            let source = root.join(file);
            let target = format!("/tools/{file}");
            assert!(args.windows(3).any(|args| args[0] == "--ro-bind"
                && args[1] == source.as_os_str()
                && args[2] == target.as_str()));
        }
    }

    #[test]
    fn virtual_source_omits_pnpm_bindings_and_keeps_isolation() {
        let cmd = sandbox(Path::new("/example"), None, false);
        let args: Vec<_> = cmd.get_args().map(|arg| arg.to_str().unwrap()).collect();
        for required in [
            "--unshare-net",
            "--unshare-pid",
            "--die-with-parent",
            "/usr/bin:/bin",
            "/work",
        ] {
            assert!(args.contains(&required));
        }
        assert!(!args
            .iter()
            .any(|arg| arg.contains("/tools") || arg.contains("pnpm")));
    }

    #[test]
    fn virtual_source_rejects_excess_output_even_on_success() {
        let mut cmd = Command::new("head");
        cmd.args(["-c", "1048577", "/dev/zero"]);
        let error = cancellable_output(&mut cmd, &AtomicBool::new(false)).unwrap_err();
        assert!(error.to_string().contains("exceeds"));
    }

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

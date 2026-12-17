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
    let mut cmd = sandbox(work, tools, true);
    cmd.arg("pnpm");
    for pkg in filter {
        cmd.arg("--filter").arg(pkg);
    }
    let out = cmd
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
) -> Result<(ExecReport, String, String)> {
    let attempt = super::attempt::Attempt::begin(registry)?;
    let path = attempt.path();
    let result = (|| {
        let session =
            crate::lazy_slot::mount_engine(Arc::new(Mutex::new(engine)), &path, &attempt.name)?;
        let start = Instant::now();
        let out = sandbox(&path, tools, false).args(command).output()?;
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

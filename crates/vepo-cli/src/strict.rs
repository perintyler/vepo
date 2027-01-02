//! Single-use verified publication. A stored diagnostic never grants authority.
//! The worker checks its actual view under the same restrictions as the command.
use anyhow::{bail, ensure, Context, Result};
use serde_json::{json, Value};
use std::{
    fs,
    io::Write,
    path::Path,
    process::{Command, Stdio},
};
use vepo_core::{Delta, VepoConfig, VepoStore};
use vepo_git::PublishTargetPin;
use vepo_project::reconcile::candidate::{check_installed, Candidate, Manifest};

const SEARCH: &str = "/usr/bin:/bin";
const SHELL: &str = "/bin/sh";
pub const WORKER: &str = "__vepo-check-installed";

pub fn worker() -> Result<()> {
    use std::os::unix::process::CommandExt;
    let (files, script): (Manifest, String) = serde_json::from_reader(std::io::stdin().lock())?;
    let root = std::env::current_dir()?;
    check_installed(&root, &files)?;
    // Fail closed if the launcher ran without enforcing its read-only policy.
    match fs::File::create_new(root.join(".vepo-proof-write-probe")) {
        Err(e)
            if matches!(
                e.raw_os_error(),
                Some(libc::EROFS | libc::EACCES | libc::EPERM)
            ) => {}
        _ => bail!("source write protection unavailable"),
    }
    Err(Command::new(SHELL)
        .args(["-ec", &script])
        .env_clear()
        .env("PATH", SEARCH)
        .env("LC_ALL", "C")
        .stdin(Stdio::null())
        .exec()
        .into())
}

#[cfg(target_os = "macos")]
fn launcher(dir: &Path, exe: &Path) -> Result<(Command, &'static str)> {
    let mut cmd = Command::new("/usr/bin/sandbox-exec");
    cmd.arg("-D")
        .arg(format!("ROOT={}", dir.display()))
        .arg("-D")
        .arg(format!("WORKER={}", exe.display()))
        .arg("-p")
        .arg(
            r#"(version 1)
(allow default)
(deny network*)
(deny file-write*)
(deny file-read-data (require-all (vnode-type REGULAR-FILE)
    (require-not (require-any (subpath (param "ROOT")) (literal (param "WORKER"))
    (subpath "/System") (subpath "/usr/lib") (subpath "/usr/bin")
    (subpath "/bin") (subpath "/private/var/db/dyld") (literal "/dev/null")))))
(allow file-write* (literal "/dev/null"))"#,
        )
        .arg(exe);
    Ok((cmd, "macos-seatbelt-readonly-v1"))
}

#[cfg(target_os = "linux")]
fn launcher(dir: &Path, exe: &Path) -> Result<(Command, &'static str)> {
    let mut cmd = Command::new("/usr/bin/bwrap");
    cmd.args([
        "--unshare-user",
        "--unshare-pid",
        "--unshare-net",
        "--unshare-ipc",
        "--unshare-uts",
        "--disable-userns",
        "--die-with-parent",
        "--new-session",
        "--cap-drop",
        "ALL",
        "--ro-bind",
        "/usr",
        "/usr",
        "--ro-bind",
        "/bin",
        "/bin",
        "--ro-bind",
        "/lib",
        "/lib",
        "--ro-bind-try",
        "/lib64",
        "/lib64",
        "--dev-bind",
        "/dev/null",
        "/dev/null",
        "--ro-bind",
    ])
    .arg(dir)
    .arg("/source")
    .arg("--ro-bind")
    .arg(exe)
    .args([
        "/worker",
        "--chdir",
        "/source",
        "--remount-ro",
        "/",
        "--",
        "/worker",
    ]);
    Ok((cmd, "linux-bwrap-readonly-v1"))
}

#[cfg(not(any(target_os = "macos", target_os = "linux")))]
fn launcher(_dir: &Path, _exe: &Path) -> Result<(Command, &'static str)> {
    bail!("no qualified read-only launcher")
}

fn directory_identity(path: &Path) -> Result<(u64, u64)> {
    use std::os::unix::fs::MetadataExt;
    let m = fs::metadata(path)?;
    Ok((m.dev(), m.ino()))
}

fn hash(bytes: impl AsRef<[u8]>) -> String {
    blake3::hash(bytes.as_ref()).to_hex().to_string()
}

fn check_logs(repo: &Path, id: &str, out: &[u8], err: &[u8]) -> Result<()> {
    for (suffix, bytes) in [
        ("stdout", out),
        ("stderr", err),
        ("combined", &[out, err].concat()[..]),
    ] {
        ensure!(
            fs::read(repo.join(".vepo/logs").join(format!("{id}.{suffix}")))? == bytes,
            "verification log changed"
        );
    }
    Ok(())
}

/// Retain the evidence in this process only. Disk records are audit data.
pub fn check(
    repo: &Path,
    store: &VepoStore,
    delta: &Delta,
    refs: &[(&str, &vepo_core::DeltaId)],
    pin: &PublishTargetPin,
    commit: &str,
    script: &str,
) -> Result<Value> {
    ensure!(!script.trim().is_empty(), "empty check");
    ensure!(
        pin.symbolic_branch_ref.is_some(),
        "verified publication requires a branch"
    );
    let repository = (
        directory_identity(repo)?,
        directory_identity(store.vepo_dir())?,
        directory_identity(&repo.join(".git"))?,
    );
    let cfg = VepoConfig::load_checked(repo)?;
    vepo_project::require_private_backend(&cfg.backend)?;
    ensure!(
        cfg.setup_cmd.is_none() && cfg.sync_files.is_empty() && cfg.services.is_empty()
          && cfg.env.is_empty() && cfg.hooks.on_mount.is_none() && cfg.hooks.on_teardown.is_none(),
        "strict verification does not support setup, local inputs, services, hooks or environment templates"
    );
    let config = hash(serde_json::to_vec(&cfg)?);
    let candidate = Candidate::prepare(repo, store, delta, commit)?;
    let root = candidate.root.path().canonicalize()?;
    let exe = std::env::current_exe()?.canonicalize()?;
    let (mut cmd, protection) = launcher(&root, &exe)?;
    let shell = hash(fs::read(SHELL)?);
    let runner = hash(fs::read(&exe)?);
    let payload = serde_json::to_vec(&(&candidate.files, script))?;
    let runtime = cmd.get_program().to_owned();
    let launcher_id = hash(fs::read(&runtime)?);
    let mut child = cmd
        .arg(WORKER)
        .current_dir(&root)
        .env_clear()
        .env("PATH", SEARCH)
        .env("LC_ALL", "C")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .context("starting read-only verifier")?;
    let sent = child
        .stdin
        .take()
        .context("missing verifier pipe")?
        .write_all(&payload);
    let output = child.wait_with_output()?;
    let out = std::str::from_utf8(&output.stdout)?;
    let err = std::str::from_utf8(&output.stderr)?;
    let (log, _, _, _) = crate::verify_engine::persist_bounded_log(repo, out, err, 0);
    check_logs(repo, &log, &output.stdout, &output.stderr)?;
    let record = json!({
        "schema":"vepo.inline.v1","head":pin.head_oid,
        "ordered_delta_ids":refs.iter().map(|(_, id)| id.as_str()).collect::<Vec<_>>(),
        "candidate_delta_id":delta.id.as_str(),
        "branch":pin.symbolic_branch_ref,"repo":hash(&pin.repo_identity),"commit":commit,
        "tree":candidate.tree,"manifest":hash(serde_json::to_vec(&candidate.files)?),
        "checker":runner,"shell":shell,"argv_digest":hash(serde_json::to_vec(&[SHELL,"-ec",script])?),
        "policy":protection,"launcher":launcher_id,"os":std::env::consts::OS,"arch":std::env::consts::ARCH,"dependencies":"tracked-only","extras":[],"config":config,
        "env":{"PATH":SEARCH,"LC_ALL":"C"},"exit":output.status.code(),"log_id":log,
        "stdout":hash(&output.stdout),"stderr":hash(&output.stderr),"reusable":false
    });
    let path = store
        .vepo_dir()
        .join("logs")
        .join(format!("{log}.attempt.json"));
    let raw = serde_json::to_vec_pretty(&record)?;
    for suffix in ["stdout", "stderr", "combined"] {
        fs::File::open(
            store
                .vepo_dir()
                .join("logs")
                .join(format!("{log}.{suffix}")),
        )?
        .sync_all()?;
    }
    let mut file = fs::File::create_new(&path)?;
    file.write_all(&raw)?;
    file.sync_all()?;
    ensure!(
        sent.is_ok() && output.status.success(),
        "read-only verification failed ({}, log {log}): {}",
        output.status,
        err.chars().take(512).collect::<String>()
    );
    crate::test_publish_barrier("verified-publish");
    check_installed(&root, &candidate.files)?;
    candidate.recheck(repo, store, delta, commit)?;
    candidate.root.close()?;
    ensure!(
        repository
            == (
                directory_identity(repo)?,
                directory_identity(store.vepo_dir())?,
                directory_identity(&repo.join(".git"))?
            )
            && hash(fs::read(runtime)?) == launcher_id
            && hash(fs::read(SHELL)?) == shell
            && hash(fs::read(exe)?) == runner
            && hash(serde_json::to_vec(&VepoConfig::load_checked(repo)?)?) == config,
        "verification environment changed"
    );
    check_logs(repo, &log, &output.stdout, &output.stderr)?;
    ensure!(fs::read(path)? == raw, "verification evidence changed");
    let now = vepo_git::pin_host_head(repo)?;
    ensure!(
        now.repo_identity == pin.repo_identity
            && now.symbolic_branch_ref == pin.symbolic_branch_ref
            && now.head_oid == pin.head_oid,
        "publication destination changed"
    );
    Ok(record)
}

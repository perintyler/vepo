#[cfg(unix)]
mod fresh;
#[cfg(unix)]
mod owner;

use anyhow::{bail, Context, Result};
#[cfg(not(target_os = "linux"))]
use notify::{Event, EventKind, RecursiveMode, Watcher};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use vepo_core::{
    validate_rel_path, Delta, DeltaId, DeltaOp, Provenance, StoreError, VepoConfig, VepoStore,
};
use vepo_direct::VirtualView;
use vepo_project::cache_prune::PruneOptions;
#[cfg(unix)]
use vepo_project::reconcile::{
    self,
    native::{self, Intent, Leaf},
    Entry, Index, Ownership, PathState,
};
use vepo_project::{
    MacWarmSkeletonProjector, MountOpts, Projector, ServiceLease, SplitPlaneClassifier,
};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LeaseMeta {
    pub delta: String,
    pub delta_id: String,
    pub base_oid: String,
    pub slot_index: usize,
    pub slot_dir: String,
    pub sock_path: String,
    pub pid: u32,
    #[serde(default)]
    task_locked: bool,
    pub compose_project: String,
    pub services: BTreeMap<String, String>,
}

#[derive(Debug, Default, Serialize, Deserialize)]
struct LeaseReq {
    op: String,
    #[serde(default)]
    capture: bool,
    #[serde(default)]
    discard_staged: bool,
    #[serde(default)]
    rg_req: Option<crate::rg_shim::RgQuery>,
    /// `export`: run `vepo export` (commit, push, PR) on the host on behalf of a sandboxed Slot.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    export: Option<crate::export::ExportReq>,
    /// `export`: the repository the client resolved; the daemon refuses to act on another one.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    repo_root: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    run_id: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    events_off: Option<bool>,
}

fn classify_lease_error(err: &anyhow::Error) -> vepo_core::events::Outcome {
    if let Some(pe) = err.downcast_ref::<vepo_project::ProjectError>() {
        return vepo_project::outcome_from_project_error(pe);
    }
    if let Some(se) = err.downcast_ref::<StoreError>() {
        return vepo_core::events::Outcome::from_store_error(se);
    }
    if err.downcast_ref::<std::io::Error>().is_some() {
        return vepo_core::events::Outcome::Io;
    }
    vepo_core::events::Outcome::from_error_message(&err.to_string())
}

fn req_events_off() -> Option<bool> {
    (!vepo_core::events::events_enabled()).then_some(true)
}

#[derive(Debug, Default, Serialize, Deserialize)]
pub struct LeaseResp {
    #[serde(default, skip_serializing_if = "Option::is_none")]
    retired: Option<bool>,
    pub ok: bool,
    #[serde(default)]
    pub error: Option<String>,
    #[serde(default)]
    pub delta_id: Option<String>,
    #[serde(default)]
    pub base_oid: Option<String>,
    #[serde(default)]
    pub slot_index: usize,
    #[serde(default)]
    pub slot_dir: Option<String>,
    #[serde(default)]
    pub compose_project: Option<String>,
    #[serde(default)]
    pub services: BTreeMap<String, String>,
    #[serde(default)]
    pub lifted: usize,
    #[serde(default)]
    pub artifacts_ignored: usize,
    #[serde(default)]
    pub seatbelt_profile: Option<String>,
    #[serde(default)]
    pub sandbox_off: bool,
    #[serde(default)]
    pub rg_stdout: Option<String>,
    #[serde(default)]
    pub rg_exit: Option<i32>,
    #[serde(default)]
    pub rg_fallback: bool,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub export: Option<crate::export::ExportOut>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub last_autosave_unix: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub last_autosave_error: Option<String>,
    /// `unsaved`: Slot paths whose content differs from the Slot's current Delta, i.e. what
    /// the next checkpoint would save (gitignored files excluded). Read-only: answering does
    /// not checkpoint. Used by `vepo status` and `vepo drop`.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub unsaved_paths: Option<Vec<String>>,
    /// `end`: recovery folder holding local files the Slot held outside the Delta (gitignored
    /// or unsaved, and not build output), moved there before the Slot was reset.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub preserved_dir: Option<String>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub preserved_paths: Vec<String>,
}

/// Provenance key: commits made with Git inside a Slot (JSON [`SlotCommitRecord`]).
pub(crate) const SLOT_COMMITS_KEY: &str = "slot_commits";
/// Provenance key: newline-separated new files (absent at base) that Git in the Slot tracks
/// because the user staged or committed them, i.e. files the user added explicitly.
pub(crate) const GIT_ADDED_KEY: &str = "git_added";

#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub(crate) struct SlotCommit {
    pub oid: String,
    pub message: String,
}

/// Commits made in one Slot session (one lease daemon), oldest first. Each checkpoint of the
/// session records the whole list since the Delta's base.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
pub(crate) struct SlotCommitRecord {
    pub session: String,
    pub commits: Vec<SlotCommit>,
}

/// True when the Slot has a Git index, whether `.git` is a directory or a gitdir file.
fn slot_has_git_index(slot_dir: &Path) -> bool {
    vepo_project::slot_head::slot_git_dir(slot_dir).is_some_and(|d| d.join("index").is_file())
}

fn git_out(dir: &Path, args: &[&str]) -> Option<Vec<u8>> {
    let out = vepo_project::slot_head::git_command()
        .arg("-C")
        .arg(dir)
        .env("GIT_OPTIONAL_LOCKS", "0")
        .args(args)
        .output()
        .ok()?;
    out.status.success().then_some(out.stdout)
}

/// What Git in the Slot says about the user's own Git use since the Delta's base: the commits
/// made there (oldest first) and the new files staged or committed there. vepo's own
/// intent-to-add entries (`.vepo-slot-intent-added`) do not count as the user adding a file.
fn read_slot_git_record(slot_dir: &Path, base_oid: &str) -> (Vec<SlotCommit>, Vec<String>) {
    if !slot_dir.join(".git").exists() {
        return (Vec::new(), Vec::new());
    }
    let head = vepo_project::slot_head::slot_head_oid(slot_dir).unwrap_or_default();
    let mut commits = Vec::new();
    let mut added: BTreeSet<String> = BTreeSet::new();
    let split_z = |raw: Vec<u8>| -> Vec<String> {
        raw.split(|b| *b == 0)
            .filter(|s| !s.is_empty())
            .map(|s| String::from_utf8_lossy(s).into_owned())
            .collect()
    };
    if !head.is_empty() && head != base_oid {
        let range = format!("{base_oid}..{head}");
        if let Some(raw) = git_out(
            slot_dir,
            &["log", "--reverse", "--format=%H%x1f%B%x1e", &range],
        ) {
            for rec in String::from_utf8_lossy(&raw).split('\x1e') {
                let rec = rec.trim_start_matches('\n');
                if let Some((oid, msg)) = rec.split_once('\x1f') {
                    if !oid.trim().is_empty() {
                        commits.push(SlotCommit {
                            oid: oid.trim().to_string(),
                            message: msg.trim().to_string(),
                        });
                    }
                }
            }
        }
        if let Some(raw) = git_out(
            slot_dir,
            &[
                "diff",
                "--name-only",
                "-z",
                "--no-renames",
                "--diff-filter=A",
                base_oid,
                &head,
            ],
        ) {
            added.extend(split_z(raw));
        }
    }
    let vepo_intents: BTreeSet<String> =
        fs::read_to_string(slot_dir.join(".vepo-slot-intent-added"))
            .map(|s| {
                s.lines()
                    .map(str::trim)
                    .filter(|l| !l.is_empty())
                    .map(str::to_string)
                    .collect()
            })
            .unwrap_or_default();
    let staged_against = if head.is_empty() {
        base_oid
    } else {
        head.as_str()
    };
    if let Some(raw) = git_out(
        slot_dir,
        &[
            "diff",
            "--cached",
            "--name-only",
            "-z",
            "--no-renames",
            "--diff-filter=A",
            staged_against,
        ],
    ) {
        added.extend(
            split_z(raw)
                .into_iter()
                .filter(|p| !vepo_intents.contains(p)),
        );
    }
    added.retain(|p| !should_skip_watch_path(p));
    (commits, added.into_iter().collect())
}

/// Combine commit messages into one: a single commit's message unchanged; for several, the
/// first commit's subject, then every commit's message in order as a `* ` list item (bodies
/// indented under their subject).
pub(crate) fn combine_commit_messages(commits: &[SlotCommit]) -> Option<String> {
    let msgs: Vec<&str> = commits
        .iter()
        .map(|c| c.message.trim())
        .filter(|m| !m.is_empty())
        .collect();
    match msgs.as_slice() {
        [] => None,
        [one] => Some((*one).to_string()),
        many => {
            let subject = many[0].lines().next().unwrap_or_default().trim();
            let items: Vec<String> = many
                .iter()
                .map(|m| {
                    let mut lines = m.lines();
                    let mut item = format!("* {}", lines.next().unwrap_or_default().trim());
                    for l in lines {
                        item.push('\n');
                        if !l.trim().is_empty() {
                            item.push_str("  ");
                            item.push_str(l);
                        }
                    }
                    item
                })
                .collect();
            Some(format!("{subject}\n\n{}", items.join("\n")))
        }
    }
}

pub(crate) struct DirtyJournal {
    pub(crate) dirty_paths: BTreeSet<String>,
    pub(crate) all_touched_paths: BTreeSet<String>,
    pub(crate) needs_rescan: bool,
    pub(crate) rescan_gen: u64,
    pub(crate) had_incomplete_scan: bool,
    pub(crate) watcher_registering: bool,
    pub(crate) watcher_dead: bool,
    /// `rescan_gen` of the rescan requested only because deferred Linux watcher registration
    /// finished. While it is the current generation, no overflow, directory move or watcher
    /// error has asked for a rescan since.
    pub(crate) registration_rescan_gen: Option<u64>,
}

/// `do_sync` refused to rewrite Slot paths whose on-disk content is not what the Slot's
/// current Delta says, i.e. writes no checkpoint has saved yet. Overwriting them would lose
/// the writes and leave the directory and the ref silently disagreeing about what happened.
#[derive(Debug)]
struct UnsavedSlotWrites {
    target: String,
    /// Paths a checkpoint would save.
    paths: Vec<String>,
    /// Untracked gitignored or artifact-classified paths (un-ignoring takes effect only after
    /// reopening the Slot because ignore rules are loaded once per Slot).
    ignored: Vec<String>,
    /// Paths permanently excluded from checkpoints (`sync_files`, watcher-skipped directories
    /// like `node_modules/` and `target/`) that cannot be un-ignored.
    excluded: Vec<String>,
    slot_dir: PathBuf,
}

impl std::fmt::Display for UnsavedSlotWrites {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        let all: Vec<&str> = self
            .paths
            .iter()
            .chain(&self.ignored)
            .chain(&self.excluded)
            .map(String::as_str)
            .collect();
        write!(
            f,
            "ref `{}` changed while the Slot has unsaved writes on path(s) the new revision also changes: {} (slot edits preserved at {}; ",
            self.target,
            all.join(", "),
            self.slot_dir.display()
        )?;
        const IGNORED_ADVICE: &str =
            "ignored, so a checkpoint cannot save them; move or delete them, or un-ignore them and reopen the Slot before syncing";
        const EXCLUDED_ADVICE: &str =
            "excluded from checkpoints; move or delete them before syncing";
        let only_one = usize::from(!self.paths.is_empty())
            + usize::from(!self.ignored.is_empty())
            + usize::from(!self.excluded.is_empty())
            == 1;
        let mut parts: Vec<String> = Vec::new();
        if !self.paths.is_empty() {
            if only_one {
                parts.push("checkpoint or resolve them before syncing".to_string());
            } else {
                parts.push(format!(
                    "checkpoint or resolve {} before syncing",
                    self.paths.join(", ")
                ));
            }
        }
        if !self.ignored.is_empty() {
            if only_one {
                parts.push(format!("they are {IGNORED_ADVICE}"));
            } else {
                parts.push(format!("{} are {IGNORED_ADVICE}", self.ignored.join(", ")));
            }
        }
        if !self.excluded.is_empty() {
            if only_one {
                parts.push(format!("they are {EXCLUDED_ADVICE}"));
            } else {
                parts.push(format!(
                    "{} are {EXCLUDED_ADVICE}",
                    self.excluded.join(", ")
                ));
            }
        }
        write!(f, "{})", parts.join("; "))
    }
}

impl std::error::Error for UnsavedSlotWrites {}

/// True when Git in `slot_dir` tracks executable-bit changes (`core.fileMode != false`).
/// When `core.fileMode = false`, `git status` does not report mode-only changes, so the
/// rescan cannot save them and the sync guard must agree by skipping the exec-bit check.
fn git_respects_file_mode(slot_dir: &Path) -> bool {
    #[cfg(not(unix))]
    {
        let _ = slot_dir;
        return false;
    }
    #[cfg(unix)]
    {
        let Ok(out) = vepo_project::slot_head::git_command()
            .arg("-C")
            .arg(slot_dir)
            .args(["config", "--type=bool", "core.fileMode"])
            .output()
        else {
            return true;
        };
        if !out.status.success() {
            return true;
        }
        String::from_utf8_lossy(&out.stdout).trim() != "false"
    }
}

/// Ignore a mode-only local change where Git ignores it. Retain the
/// real on-disk fingerprint for exchange and recovery preconditions.
#[cfg(unix)]
fn installed(previous: Entry, working: Entry, check_mode: bool) -> Entry {
    if !check_mode {
        if let (Entry::File { content: a, .. }, Entry::File { content: b, .. }) =
            (previous, working)
        {
            if a == b {
                return working;
            }
        }
    }
    previous
}

// Used by local-file recovery and rescan only. Incoming writes must
// observe entries through the stricter reconciliation path.
fn slot_path_matches_view(
    dst: &Path,
    view: &VirtualView<'_>,
    rel: &str,
    check_exec_bit: bool,
) -> bool {
    let Ok(expected) = view.read_file(rel) else {
        return false;
    };
    let Ok(link) = view.projected_link(rel) else {
        return false;
    };
    match fs::symlink_metadata(dst) {
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => expected.is_none() && link.is_none(),
        Err(_) => false,
        Ok(m) if m.file_type().is_symlink() => {
            matches!((fs::read_link(dst),link), (Ok(have),Some(want)) if have.as_os_str() == want.as_os_str())
        }
        Ok(_) if link.is_some() => false,
        Ok(m) if m.is_file() => match (fs::read(dst), expected) {
            (Ok(bytes), Some((want, exec))) => {
                #[cfg(unix)]
                if check_exec_bit {
                    use std::os::unix::fs::PermissionsExt;
                    if (m.permissions().mode() & 0o111 != 0) != exec {
                        return false;
                    }
                }
                #[cfg(not(unix))]
                let _ = (exec, check_exec_bit);
                bytes == want
            }
            (Ok(_), None) => false,
            (Err(_), _) => false,
        },
        Ok(_) => expected.is_none(),
    }
}

/// Fail-closed check that a staged Slot path is actually represented in `view` (the captured
/// Delta) with the exact same bytes/mode/symlink target or deletion as on disk. Returns `false`
/// for skipped/ignored files absent from the Delta, directories/gitlinks, and read errors.
fn staged_path_captured_in_view(
    slot_dir: &Path,
    view: &VirtualView<'_>,
    rel: &str,
    sync_files: &[String],
    check_exec_bit: bool,
) -> bool {
    let Ok(clean) = validate_rel_path(rel) else {
        return false;
    };
    if should_skip_watch_path(&clean) || sync_files.iter().any(|s| s == &clean) {
        return false;
    }
    let Ok(expected) = view.read_file(&clean) else {
        return false;
    };
    let full = slot_dir.join(&clean);
    match fs::symlink_metadata(&full) {
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
            expected.is_none() && view.symlink_target(&clean).is_none()
        }
        Err(_) => false,
        Ok(m) if m.file_type().is_symlink() => {
            let Ok(on_disk) = fs::read_link(&full) else {
                return false;
            };
            let on_disk = on_disk.to_string_lossy();
            match view.symlink_target(&clean) {
                Some(t) => t == on_disk,
                None => expected.is_some_and(|(want, _)| want == on_disk.as_bytes()),
            }
        }
        Ok(m) if m.is_file() => {
            if view.symlink_target(&clean).is_some() {
                return false;
            }
            let (Ok(bytes), Some((want, exec))) = (fs::read(&full), expected) else {
                return false;
            };
            #[cfg(unix)]
            if check_exec_bit {
                use std::os::unix::fs::PermissionsExt;
                if (m.permissions().mode() & 0o111 != 0) != exec {
                    return false;
                }
            }
            #[cfg(not(unix))]
            let _ = (exec, check_exec_bit);
            bytes == want
        }
        // Directories, gitlinks, or special files are never captured into a Delta.
        Ok(_) => false,
    }
}

fn now_unix_secs() -> u64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0)
}

pub(crate) fn should_skip_watch_path(rel: &str) -> bool {
    rel.is_empty()
        || vepo_core::is_slot_marker_path(rel)
        || rel.starts_with(".git/")
        || rel == ".git"
        || rel.starts_with(".vepo/")
        || rel == ".vepo"
        || rel.starts_with("node_modules/")
        || rel == "node_modules"
        || rel.starts_with("target/")
        || rel == "target"
}

fn group_ops(ops: &[DeltaOp]) -> BTreeMap<String, Vec<DeltaOp>> {
    let mut m: BTreeMap<String, Vec<DeltaOp>> = BTreeMap::new();
    for op in ops {
        m.entry(op.path.clone()).or_default().push(op.clone());
    }
    m
}

fn is_executable(path: &Path) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::metadata(path)
            .map(|m| m.permissions().mode() & 0o111 != 0)
            .unwrap_or(false)
    }
    #[cfg(not(unix))]
    {
        let _ = path;
        false
    }
}

pub fn lease_sock_path(repo_root: &Path, target: &str) -> PathBuf {
    vepo_project::lease_client::lease_sock_path(repo_root, target)
}

pub fn lease_meta_path(repo_root: &Path, target: &str) -> PathBuf {
    let h = blake3::hash(target.as_bytes()).to_hex();
    repo_root
        .join(".vepo")
        .join("leases")
        .join(format!("{}.json", &h[..16]))
}

const LEASE_FAST_READ_TIMEOUT_SECS: u64 = 30;
const LEASE_SYNC_READ_TIMEOUT_SECS: u64 = 120;
const LEASE_SYNC_TIMEOUT_ENV: &str = "VEPO_LEASE_SYNC_TIMEOUT_SECS";

fn lease_read_timeout(op: &str) -> Duration {
    match op {
        "sync_all" | "checkpoint" | "end" => {
            if let Ok(raw) = std::env::var(LEASE_SYNC_TIMEOUT_ENV) {
                if let Ok(secs) = raw.trim().parse::<u64>() {
                    if secs > 0 {
                        return Duration::from_secs(secs);
                    }
                }
            }
            Duration::from_secs(LEASE_SYNC_READ_TIMEOUT_SECS)
        }
        _ => Duration::from_secs(LEASE_FAST_READ_TIMEOUT_SECS),
    }
}

#[cfg(unix)]
fn send_lease_req(sock_path: &Path, req: &LeaseReq) -> Result<LeaseResp> {
    use std::os::unix::net::UnixStream;
    let stream = UnixStream::connect(sock_path)
        .with_context(|| format!("failed to connect to lease socket {}", sock_path.display()))?;
    send_lease_req_on(stream, req)
}

#[cfg(unix)]
fn send_lease_req_on(
    mut stream: std::os::unix::net::UnixStream,
    req: &LeaseReq,
) -> Result<LeaseResp> {
    let timeout = lease_read_timeout(&req.op);
    stream.set_read_timeout(Some(timeout))?;
    let line = serde_json::to_string(req)?;
    writeln!(stream, "{line}")?;
    stream.flush()?;
    let mut reader = BufReader::new(stream);
    let mut resp_line = String::new();
    if let Err(err) = reader.read_line(&mut resp_line) {
        if matches!(
            err.kind(),
            std::io::ErrorKind::WouldBlock | std::io::ErrorKind::TimedOut
        ) {
            bail!(
                "lease `{}` timed out after {}s while waiting for the daemon; \
                 the daemon may still be completing it (run `vepo slot ls` or retry `vepo slot sync` to observe the result)",
                req.op,
                timeout.as_secs()
            );
        }
        return Err(err.into());
    }
    let resp: LeaseResp = serde_json::from_str(resp_line.trim())
        .with_context(|| format!("invalid lease response: {resp_line}"))?;
    if !resp.ok {
        bail!(
            "lease error: {}",
            resp.error.unwrap_or_else(|| "unknown error".into())
        );
    }
    Ok(resp)
}

#[cfg(not(unix))]
fn send_lease_req(_sock_path: &Path, _req: &LeaseReq) -> Result<LeaseResp> {
    bail!("leased execution requires Unix domain sockets")
}

fn cache_prune_options(repo_root: &Path, dry_run: bool) -> vepo_project::cache_prune::PruneOptions {
    use vepo_project::cache_prune as cp;
    let cfg = VepoConfig::load(repo_root);
    PruneOptions {
        cache_root: cp::default_cache_root(),
        cargo_target_root: cp::cargo_target_base(),
        dep_envs_root: cp::dep_envs_base(),
        pool_bases: cp::default_pool_bases(),
        policy: cp::CachePolicy::resolve(cfg.cache.max_size_gb, cfg.cache.max_age_days, &|k| {
            std::env::var(k).ok()
        }),
        now: std::time::SystemTime::now(),
        dry_run,
        protected: cp::protected_from_env(),
    }
}

/// Body of the hidden `vepo cache-prune [--auto]` command (best effort, never errors).
pub fn run_cache_prune(repo_root: &Path, auto: bool) {
    let opts = cache_prune_options(repo_root, false);
    if auto {
        if vepo_project::cache_prune::auto_prune_enabled(&|k| std::env::var(k).ok()) {
            let _ = vepo_project::cache_prune::prune_if_due(&opts);
        }
    } else {
        let _ = vepo_project::cache_prune::prune(&opts);
    }
}

/// After a lease is granted: if the daily cache prune is due, run it in a detached child
/// process so it can neither delay nor break the lease (a crash there only loses the prune).
fn spawn_cache_prune_if_due(repo_root: &Path) {
    use vepo_project::cache_prune as cp;
    if !cp::auto_prune_enabled(&|k| std::env::var(k).ok())
        || !cp::auto_due(&cp::default_cache_root(), std::time::SystemTime::now())
    {
        return;
    }
    let Ok(exe) = std::env::current_exe() else {
        return;
    };
    let mut cmd = Command::new(exe);
    cmd.arg("-C")
        .arg(repo_root)
        .args(["cache-prune", "--auto"])
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null());
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        cmd.process_group(0);
    }
    if let Ok(mut child) = cmd.spawn() {
        // Reap in the background so a long-lived caller doesn't accumulate zombies.
        std::thread::spawn(move || {
            let _ = child.wait();
        });
    }
}

const LEASE_PROGRESS_PATH_ENV: &str = "VEPO_LEASE_PROGRESS_PATH";

fn lease_progress_path_for_attempt(repo_root: &Path, target: &str) -> PathBuf {
    static ATTEMPT_SEQ: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
    let seq = ATTEMPT_SEQ.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    let pid = std::process::id();
    let meta = lease_meta_path(repo_root, target);
    let stem = meta.file_stem().and_then(|s| s.to_str()).unwrap_or("lease");
    meta.with_file_name(format!("{stem}.{pid}.{seq}.progress"))
}

fn lease_start_stall_timeout() -> Duration {
    const DEFAULT_SECS: u64 = 30;
    if std::env::var("VEPO_TEST_HOOKS").as_deref() == Ok("1") {
        if let Ok(ms) = std::env::var("VEPO_LEASE_START_STALL_TIMEOUT_MS") {
            if let Ok(ms) = ms.trim().parse::<u64>() {
                if ms > 0 {
                    return Duration::from_millis(ms);
                }
            }
        }
    }
    Duration::from_secs(DEFAULT_SECS)
}

#[cfg(unix)]
struct ProgressFileGuard(PathBuf);

#[cfg(unix)]
impl Drop for ProgressFileGuard {
    fn drop(&mut self) {
        let _ = fs::remove_file(&self.0);
    }
}

/// Ensure a background lease daemon is running for `target` and return `(meta, already_active)`.
pub fn start_lease_meta(repo_root: &Path, target: &str) -> Result<(LeaseMeta, bool)> {
    let res = start_lease_meta_inner(repo_root, target);
    if res.is_ok() {
        spawn_cache_prune_if_due(repo_root);
    }
    res
}

fn start_lease_meta_inner(repo_root: &Path, target: &str) -> Result<(LeaseMeta, bool)> {
    #[cfg(unix)]
    if let Some(meta) = owner::active(repo_root, target)? {
        return Ok((meta, true));
    }
    let exe = std::env::current_exe().context("cannot resolve current vepo binary")?;
    let progress_path = lease_progress_path_for_attempt(repo_root, target);
    let err_log_path = progress_path.with_extension("stderr.log");
    let _log_guard = ProgressFileGuard(err_log_path.clone());
    if let Some(parent) = err_log_path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    let _ = fs::remove_file(&progress_path);
    let stderr_stdio = fs::File::create(&err_log_path)
        .map(Stdio::from)
        .unwrap_or_else(|_| Stdio::null());
    let mut child = Command::new(exe)
        .arg("-C")
        .arg(repo_root)
        .args(["lease", "start", target, "--foreground"])
        .env(LEASE_PROGRESS_PATH_ENV, &progress_path)
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(stderr_stdio)
        .spawn()
        .context("failed to spawn lease daemon")?;

    let started = Instant::now();
    let stall_timeout = lease_start_stall_timeout();
    let mut last_progress = started;
    let mut last_progress_marker = String::new();
    while last_progress.elapsed() < stall_timeout {
        let status = child.try_wait()?;
        #[cfg(unix)]
        if let Some(meta) = owner::active(repo_root, target)? {
            // Do not acknowledge a different owner while our child is
            // still free to start after that owner exits.
            if meta.pid == child.id() || status.is_some() {
                let _ = fs::remove_file(&progress_path);
                let joined = meta.pid != child.id();
                return Ok((meta, joined));
            }
        }
        if let Some(status) = status {
            let _ = fs::remove_file(&progress_path);
            let err = fs::read_to_string(&err_log_path).unwrap_or_default();
            bail!("lease daemon exited early ({status}): {}", err.trim());
        }
        if let Ok(marker) = fs::read_to_string(&progress_path) {
            let trimmed = marker.trim();
            if !trimmed.is_empty() && trimmed != last_progress_marker {
                last_progress_marker = trimmed.to_string();
                last_progress = Instant::now();
            }
        }
        let elapsed_ms = started.elapsed().as_millis();
        let sleep_ms = if elapsed_ms < 25 {
            1
        } else if elapsed_ms < 80 {
            2
        } else if elapsed_ms < 250 {
            5
        } else {
            10
        };
        std::thread::sleep(Duration::from_millis(sleep_ms));
    }
    let _ = child.kill();
    let _ = child.wait();
    let _ = fs::remove_file(&progress_path);
    if last_progress_marker.is_empty() {
        bail!(
            "timed out waiting for lease daemon on `{target}` (no progress for {:.1}s)",
            stall_timeout.as_secs_f64()
        );
    } else {
        bail!(
            "timed out waiting for lease daemon on `{target}` (no progress for {:.1}s; last phase: {last_progress_marker})",
            stall_timeout.as_secs_f64()
        );
    }
}

/// Start a leased warm execution slot for `target` (background daemon by default).
pub fn cmd_lease_start(repo_root: &Path, target: &str, foreground: bool) -> Result<()> {
    if !foreground {
        let (meta, existed) = start_lease_meta(repo_root, target)?;
        if existed {
            println!(
                "Lease already active for `{target}` (slot={}, pid={}, path={})",
                meta.slot_index, meta.pid, meta.slot_dir
            );
        } else {
            println!(
                "Leased `{target}` ({}) on slot {} (pid={}, path={})",
                &meta.delta_id[..meta.delta_id.len().min(12)],
                meta.slot_index,
                meta.pid,
                meta.slot_dir
            );
        }
        return Ok(());
    }

    run_lease_daemon(repo_root, target)
}

#[cfg(unix)]
fn run_lease_daemon(repo_root: &Path, target: &str) -> Result<()> {
    use std::os::unix::io::AsRawFd;

    let daemon_start = Instant::now();
    let store = VepoStore::open(repo_root)?;
    let leases_dir = store.vepo_dir().join("leases");
    fs::create_dir_all(&leases_dir)?;
    let mut owner = owner::Owner::acquire(repo_root, target)?;
    let progress_path = std::env::var_os(LEASE_PROGRESS_PATH_ENV)
        .filter(|v| !v.is_empty())
        .map(PathBuf::from)
        .unwrap_or_else(|| lease_progress_path_for_attempt(repo_root, target));
    let progress_guard = ProgressFileGuard(progress_path.clone());
    let progress = vepo_project::StartupProgress::new(Some(progress_path.clone()));
    progress.phase("init");
    if std::env::var("VEPO_TEST_HOOKS").as_deref() == Ok("1") {
        if let Ok(ms) = std::env::var("VEPO_TEST_STALL_STARTUP_MS") {
            if let Ok(ms) = ms.trim().parse::<u64>() {
                if ms > 0 {
                    std::thread::sleep(Duration::from_millis(ms));
                }
            }
        }
    }
    let cfg = VepoConfig::load(repo_root);
    let mut cur = store.resolve(target)?;
    let projector = MacWarmSkeletonProjector::new(repo_root, &cur.base.git_oid);
    let view = VirtualView::for_delta(repo_root, &cur, store.cas());
    let opts = MountOpts {
        env_templates: cfg.env.clone(),
        capture_writes: true,
        // Leased slots run external agents directly in `$SLOT` without Seatbelt, so give each
        // slot its own APFS CoW-cloned `node_modules/.pnpm` (never symlinked to host `.pnpm`).
        writable_deps: true,
        install_diverged_deps: true,
        setup_cmd: cfg.setup_cmd.clone(),
        delta_name: Some(target.to_string()),
        services: cfg.services.clone(),
        sync_files: cfg.sync_files.clone(),
        // Lease daemons track writes via FSEvents and fall back to `git status` on overflow,
        // avoiding a synchronous full-tree `stat` walk across thousands of files on startup.
        skip_pre_snapshot: true,
        startup_progress_path: Some(progress_path.clone()),
        ..Default::default()
    };

    progress.phase("mount");
    let project_start = Instant::now();
    let transition = vepo_project::lease_client::transition_path(repo_root, target);
    // A ref can be moved independently of the lease. Keep the intent if
    // the destination changes while we stage, exchange, or resume its files.
    let require_destination = |id: &DeltaId| -> Result<()> {
        if store.get_ref_id(target)?.as_ref() != Some(id) {
            bail!("Slot destination `{target}` changed during sync (expected {}). Inspect the Slot before retrying.", id.0);
        }
        Ok(())
    };
    let recovery = Intent::read(&transition)?;
    let lazy = if recovery.is_some() {
        None
    } else {
        vepo_project::lazy_slot::LazySlot::try_mount(&projector, &view, &opts)?
    };
    let checkout = match (&recovery, &lazy) {
        (Some(intent), _) => {
            let slot = projector.reopen_transition(intent, &opts, view.touched_paths())?;
            require_destination(&cur.id)?;
            intent.apply(&slot, target, &cur)?;
            slot
        }
        (_, Some(slot)) => slot.checkout.clone(),
        _ => projector.mount_fresh_lease(&store, &cur, &view, &opts)?,
    };
    vepo_project::trace_slot_phase("projection", project_start);
    let private = if lazy.is_none()
        && (recovery.is_none() || checkout.mount_path.join(".git/vepo-cache").try_exists()?)
    {
        Some(fresh::Root::open(&checkout.mount_path)?)
    } else {
        None
    };
    progress.phase("services");
    let service_lease = ServiceLease::start(repo_root, checkout.slot_index, &cfg.services)?;
    progress.phase("watch");
    let sandbox_off = cfg.sandbox.as_deref() == Some("off");
    #[cfg(target_os = "macos")]
    let cached_seatbelt_profile = if sandbox_off {
        None
    } else {
        vepo_project::build_macos_seatbelt_profile(
            repo_root,
            &checkout.mount_path,
            &cfg.readonly_paths,
            false,
        )
        .ok()
    };
    #[cfg(not(target_os = "macos"))]
    let cached_seatbelt_profile: Option<String> = None;

    let repo_hash8 = vepo_project::cargo_target::repo_hash8(repo_root);
    let mut compose_project = format!("vepo-{repo_hash8}-slot-{}", checkout.slot_index);
    let mut lease_env = service_lease.env().clone();
    if private.is_some() {
        let nonce = vepo_core::events::new_op_id();
        compose_project.push_str(&format!("-{nonce}"));
        let cache = checkout.mount_path.join(".git/vepo-cache");
        let cargo = cache.join("cargo");
        let go = cache.join("go");
        fs::create_dir_all(&cargo)?;
        fs::create_dir_all(&go)?;
        lease_env.insert("CARGO_TARGET_DIR".into(), cargo.display().to_string());
        lease_env.insert("GOCACHE".into(), go.display().to_string());
        lease_env.insert("COMPOSE_PROJECT_NAME".into(), compose_project.clone());
        let link = checkout.mount_path.join("target");
        if link.symlink_metadata().is_err() {
            vepo_project::cargo_target::link_slot_target_dir(&checkout.mount_path, &cargo);
        }
    }

    let canonical_mount =
        fs::canonicalize(&checkout.mount_path).unwrap_or_else(|_| checkout.mount_path.clone());
    let defer_watcher = cfg!(target_os = "linux") && lazy.is_none();
    let mut recovered_paths = BTreeSet::new();
    if let Some(intent) = &recovery {
        recovered_paths.extend(intent.paths().cloned());
        // git status omits ignored files. Rebuild the preservation inventory
        // after an interruption, including edits made while no watcher ran.
        let ignored = git_out(
            &checkout.mount_path,
            &[
                "ls-files",
                "--others",
                "--ignored",
                "--exclude-standard",
                "-z",
            ],
        )
        .context("cannot inventory ignored files during Slot recovery")?;
        for raw in ignored.split(|b| *b == 0).filter(|p| !p.is_empty()) {
            let path = std::str::from_utf8(raw)?;
            if !should_skip_watch_path(path) {
                recovered_paths.insert(validate_rel_path(path)?);
            }
        }
    }
    let journal = Arc::new(Mutex::new(DirtyJournal {
        dirty_paths: BTreeSet::new(),
        all_touched_paths: recovered_paths,
        needs_rescan: defer_watcher || recovery.is_some(),
        rescan_gen: u64::from(defer_watcher || recovery.is_some()),
        had_incomplete_scan: false,
        watcher_registering: defer_watcher,
        watcher_dead: false,
        registration_rescan_gen: None,
    }));

    #[cfg(target_os = "linux")]
    let (cookie_tx, cookie_rx) = std::sync::mpsc::channel::<()>();
    #[cfg(not(target_os = "linux"))]
    let (cookie_tx, cookie_rx) = std::sync::mpsc::channel::<u64>();
    // Do not follow symlinks into dependency trees (`.venv`, `node_modules/.pnpm`, ...): they are
    // not source, and following them makes Linux inotify registration walk every installed
    // package (macOS FSEvents never follows them).
    // On Linux, use our direct inotify watcher without `IN_OPEN` (notify 8.2 subscribes to
    // `IN_OPEN` on every directory, slowing down read-only traversals like `git status`) and
    // register watches asynchronously so the lease answers its first request immediately.
    let watch_start = Instant::now();
    #[cfg(target_os = "linux")]
    let watcher_guard = if lazy.is_none() {
        Some(crate::linux_watcher::LinuxInotifyWatcher::spawn(
            canonical_mount.clone(),
            Arc::clone(&journal),
            cookie_tx,
        )?)
    } else {
        None
    };
    #[cfg(not(target_os = "linux"))]
    let watcher_guard = {
        let j_clone = Arc::clone(&journal);
        let cm_clone = canonical_mount.clone();
        let mp_clone = checkout.mount_path.clone();
        let mut watcher = notify::RecommendedWatcher::new(
            move |res: notify::Result<Event>| {
                let Ok(mut j) = j_clone.lock() else {
                    return;
                };
                match res {
                    Ok(ev) => {
                        if ev.need_rescan() {
                            j.needs_rescan = true;
                            j.rescan_gen = j.rescan_gen.wrapping_add(1);
                        }
                        if matches!(
                            ev.kind,
                            EventKind::Create(_)
                                | EventKind::Modify(_)
                                | EventKind::Remove(_)
                                | EventKind::Any
                        ) {
                            for p in ev.paths {
                                let rel_opt = p
                                    .strip_prefix(&cm_clone)
                                    .or_else(|_| p.strip_prefix(&mp_clone))
                                    .ok();
                                if let Some(rel_p) = rel_opt {
                                    let rel = rel_p.to_string_lossy().replace('\\', "/");
                                    if let Some(seq) = rel
                                        .strip_prefix(".vepo-slot-exchange/cookie-")
                                        .and_then(|seq| seq.parse::<u64>().ok())
                                    {
                                        let _ = cookie_tx.send(seq);
                                        continue;
                                    }
                                    if !should_skip_watch_path(&rel) {
                                        j.dirty_paths.insert(rel.clone());
                                        j.all_touched_paths.insert(rel);
                                    }
                                }
                            }
                        }
                    }
                    Err(_) => {
                        j.needs_rescan = true;
                        j.rescan_gen = j.rescan_gen.wrapping_add(1);
                        j.had_incomplete_scan = true;
                    }
                }
            },
            notify::Config::default().with_follow_symlinks(false),
        )?;
        // Recursive inotify registration would enumerate the entire virtual tree.
        // The virtual filesystem already records every write and whiteout.
        if lazy.is_none() {
            watcher.watch(&canonical_mount, RecursiveMode::Recursive)?;
        }
        watcher
    };
    vepo_project::trace_slot_phase("watcher", watch_start);

    let sock_path = lease_sock_path(repo_root, target);

    let meta = LeaseMeta {
        delta: target.to_string(),
        delta_id: cur.id.0.clone(),
        base_oid: cur.base.git_oid.clone(),
        slot_index: checkout.slot_index,
        slot_dir: checkout.mount_path.display().to_string(),
        sock_path: sock_path.display().to_string(),
        pid: std::process::id(),
        task_locked: true,
        compose_project: compose_project.clone(),
        services: lease_env.clone(),
    };
    progress.phase("bind");
    crate::test_publish_barrier("lease-bind");
    let listener = owner.bind(repo_root, &meta)?;
    crate::test_publish_barrier("lease-bound");
    drop(progress_guard);
    vepo_project::lease_client::write_slot_meta(
        &checkout.mount_path,
        &vepo_project::lease_client::SlotMeta {
            delta: target.to_string(),
            sock_path: sock_path.display().to_string(),
            slot_dir: checkout.mount_path.display().to_string(),
            repo_root: repo_root.display().to_string(),
        },
    )?;
    // An agent shell started directly in the Slot has no `CARGO_TARGET_DIR`: make the Slot's own
    // `target/` resolve to its warm, seeded cache dir (ignored by capture and `git status`).
    if private.is_none() && repo_root.join("Cargo.toml").is_file() {
        let cargo_dir = vepo_project::cargo_target::prepare_slot_cargo_target_dir(
            repo_root,
            checkout.slot_index,
        );
        vepo_project::cargo_target::link_slot_target_dir(&checkout.mount_path, &cargo_dir);
    }

    // Non-blocking background pre-warm: honor `cfg.workspace.index_prewarm` and `VEPO_SLOT_PREWARM=0`
    // (avoiding multi-GB RSS spikes on execution-only workers).
    let prewarm = lazy.is_none()
        && std::env::var("VEPO_SLOT_PREWARM").as_deref() != Ok("0")
        && cfg.workspace.index_prewarm != vepo_core::IndexPrewarmPolicy::Never;
    if prewarm {
        let bg_repo = repo_root.to_path_buf();
        let bg_delta = cur.clone();
        let _ = std::thread::Builder::new()
            .name("vepo-index-prewarm".to_string())
            .spawn(move || {
                if let Ok(st) = VepoStore::open(&bg_repo) {
                    let v = VirtualView::for_delta(&bg_repo, &bg_delta, st.cas());
                    let _ = v.ensure_trigram_index();
                }
            });
    }

    // Build the split-plane classifier lazily on first untracked checkpoint file or `rg`/`files`
    // query so lease startup does not block on a depth-6 walk of the host repository.
    let classifier_cell: std::cell::OnceCell<SplitPlaneClassifier> = std::cell::OnceCell::new();
    let get_classifier = || -> &SplitPlaneClassifier {
        classifier_cell.get_or_init(|| {
            let classifier_start = Instant::now();
            let c = SplitPlaneClassifier::for_repo(repo_root);
            vepo_project::trace_slot_phase("classifier", classifier_start);
            c
        })
    };
    // Which untracked paths saves skip as build output, and which files a Slot reset may drop
    // without a recovery copy (`local_files::DisposableRule`). A lease never changes base.
    let base_at_open = cur.base.git_oid.clone();
    let rule_cell: std::cell::OnceCell<vepo_project::local_files::DisposableRule> =
        std::cell::OnceCell::new();
    let get_rule = || {
        rule_cell.get_or_init(|| {
            vepo_project::local_files::DisposableRule::new(
                get_classifier(),
                repo_root,
                &base_at_open,
            )
        })
    };
    let overlays = recovery
        .as_ref()
        .map(|intent| intent.overlays.clone())
        .unwrap_or_else(|| projector.protected_sync_paths(&opts.sync_files, &view.touched_paths()));
    let is_overlay = |path: &str| overlays.matches(path);
    let mut cur_ops_by_path = group_ops(&cur.ops);
    let mut last_committed_id = cur.id.clone();
    if let Some(intent) = recovery {
        require_destination(&cur.id)?;
        intent.finish(&transition)?;
    }

    // Never capture a partially applied incoming transition as a local edit.
    // Retry the journal first, including before autosave and lease teardown.
    let resume = |cur: &mut Delta,
                  ops: &mut BTreeMap<String, Vec<DeltaOp>>,
                  committed: &mut DeltaId|
     -> Result<()> {
        if let Some(intent) = Intent::read(&transition)? {
            let destination = store.resolve(target)?;
            intent.apply(&checkout, target, &destination)?;
            require_destination(&destination.id)?;
            let mut j = journal
                .lock()
                .map_err(|_| anyhow::anyhow!("Slot journal unavailable"))?;
            j.all_touched_paths.extend(intent.paths().cloned());
            j.needs_rescan = true;
            j.rescan_gen = j.rescan_gen.wrapping_add(1);
            *ops = group_ops(&destination.ops);
            *committed = destination.id.clone();
            *cur = destination;
            intent.finish(&transition)?;
        }
        Ok(())
    };

    let refused = |moved: vepo_project::HeadMoved| -> anyhow::Error {
        vepo_project::ProjectError::SlotHeadMoved(format!(
            "{} The files are still in the Slot.",
            moved.message(&checkout.mount_path, target)
        ))
        .into()
    };
    // A long-lived lease can outlive the dependency identity it was
    // installed for. Checkpointing edits also advances cur, so compare with
    // the original installation, even when the store ref hasn't moved.
    let installed_inputs = MacWarmSkeletonProjector::compute_dep_env_key_from_view(&view);
    // Delta IDs identify immutable inputs. Reuse the last successful
    // comparison only for that ID, including after a local checkpoint.
    let mut validated_id = cur.id.clone();
    // `guard_unsaved`: refuse (UnsavedSlotWrites) instead of overwriting a path whose disk content
    // no checkpoint has saved. `sync_all` sets it; the bare `sync` op stays the explicit
    // "adopt the ref's content" primitive used to resolve a refused overlap.
    let mut do_sync = |cur: &mut Delta,
                       cur_ops_by_path: &mut BTreeMap<String, Vec<DeltaOp>>,
                       last_committed_id: &mut DeltaId,
                       guard_unsaved: bool|
     -> Result<()> {
        resume(cur, cur_ops_by_path, last_committed_id)?;
        vepo_project::check_checkout_head(&checkout, &cur.base.git_oid).map_err(refused)?;
        if let Some(latest_id) = store.get_ref_id(target)? {
            let latest = if latest_id != cur.id {
                Some(store.get_delta(&latest_id)?)
            } else {
                None
            };
            let effective = latest.as_ref().unwrap_or(cur);
            let next_view = VirtualView::for_delta(repo_root, effective, store.cas());
            MacWarmSkeletonProjector::check_external_deps(&next_view)?;
            if validated_id != effective.id {
                if MacWarmSkeletonProjector::compute_dep_env_key_from_view(&next_view)
                    != installed_inputs
                {
                    bail!("Dependency inputs changed. Checkpoint and reopen the Slot before running commands.");
                }
                validated_id = effective.id.clone();
            }
            if let Some(latest) = latest {
                if latest.base.git_oid != cur.base.git_oid {
                    // Moving an open Slot to a new base in place is not supported yet (the
                    // projector, Git index, pool marker and dependency identity are all bound to
                    // the base the Slot was opened at). Planner note: an in-place roll forward
                    // belongs in the shared reconciliation planner.
                    let s = |o: &str| o.chars().take(12).collect::<String>();
                    bail!(
                        "base changed: `{target}` now builds on {} (for example after `vepo rebase`), but this Slot at {} still shows {}. \
                         vepo cannot move an open Slot to a new base yet; reopen it with `vepo slot remove {target}` then `vepo slot create {target}`. \
                         What reopening does to the files in this Slot: edits vepo saved are in `{target}`, rebased, and reappear in the new Slot; \
                         gitignored and other local files the Delta does not hold (for example .env, build/local.env) are moved to a \
                         recovery folder next to the Slot pool, and `slot remove` prints its path and the files so you can copy them back; \
                         build output and dependency folders (target/, build/, dist/, node_modules/, .venv/ and similar) are dropped.",
                        s(&latest.base.git_oid),
                        checkout.mount_path.display(),
                        s(&cur.base.git_oid),
                    );
                }
                let new_ops_by_path = group_ops(&latest.ops);
                let rewritten: BTreeSet<_> = new_ops_by_path
                    .keys()
                    .chain(cur_ops_by_path.keys())
                    .filter(|p| new_ops_by_path.get(*p) != cur_ops_by_path.get(*p))
                    .cloned()
                    .collect();
                let mut applied = None;
                if !rewritten.is_empty() {
                    if lazy.is_some() {
                        bail!("Retargeting a virtual Slot requires reopening it");
                    }
                    let root = &checkout.mount_path;
                    let check_mode = git_respects_file_mode(root);
                    let staged = native::staged(root)?;
                    let repo = native::open_repo(repo_root)?;
                    let base = native::Base::open(&repo, &latest.base.git_oid, store.cas())?;
                    let mut states = BTreeMap::new();
                    let mut targets = BTreeMap::new();
                    let mut unsaved = UnsavedSlotWrites {
                        target: target.to_string(),
                        paths: Vec::new(),
                        ignored: Vec::new(),
                        excluded: Vec::new(),
                        slot_dir: root.clone(),
                    };

                    for p in rewritten {
                        let before = base.project(
                            &p,
                            cur_ops_by_path
                                .get(&p)
                                .map(Vec::as_slice)
                                .unwrap_or_default(),
                        )?;
                        let after = base.project(
                            &p,
                            new_ops_by_path
                                .get(&p)
                                .map(Vec::as_slice)
                                .unwrap_or_default(),
                        )?;
                        let disk = native::working(root, &p)
                            .with_context(|| format!("cannot inspect Slot path {p}"))?;
                        let mut previous = installed(before.entry(), disk, check_mode);
                        let desired = after.entry();
                        let overlay = should_skip_watch_path(&p) || is_overlay(&p);
                        let ignored = matches!(before, Leaf::Absent)
                            && !cur_ops_by_path.contains_key(&p)
                            && disk != Entry::Absent
                            && get_rule().skips_untracked_artifact(&p);
                        if overlay || ignored {
                            if overlay {
                                unsaved.excluded.push(p.clone());
                            } else {
                                unsaved.ignored.push(p.clone());
                            }
                        } else if !guard_unsaved {
                            // Only the explicit conflict-resolution request may adopt
                            // the ref over an observed ordinary local edit.
                            previous = disk;
                        } else if reconcile::diverged(previous, disk, desired) {
                            unsaved.paths.push(p.clone());
                        }
                        states.insert(
                            p.clone(),
                            PathState {
                                previous: Some(previous),
                                working: Some(disk),
                                target: Some(desired),
                                ownership: if ignored || overlay {
                                    Ownership::Protected
                                } else {
                                    Ownership::Managed
                                },
                                index: if native::overlaps_index(&staged, &p) {
                                    Index::Staged
                                } else {
                                    Index::Clean
                                },
                            },
                        );
                        targets.insert(p, after);
                    }
                    if !unsaved.paths.is_empty()
                        || !unsaved.ignored.is_empty()
                        || !unsaved.excluded.is_empty()
                    {
                        return Err(unsaved.into());
                    }
                    // Native alias probing runs on the destination filesystem
                    // before the journal is published.
                    let plan =
                        reconcile::plan(&states, |path| Some(path.to_string())).map_err(|e| {
                            anyhow::anyhow!("Slot sync refused at {}: {:?}", e.path, e.reason)
                        })?;
                    native::check_names(root, targets.keys(), &staged)?;
                    require_destination(&latest.id)?;
                    let intent = if !plan.updates.is_empty() {
                        let publication = store.acquire_pub_lock()?;
                        require_destination(&latest.id)?;
                        let intent = Intent::prepare(
                            &transition,
                            &checkout,
                            target,
                            &cur.id,
                            &overlays,
                            &latest,
                            &plan,
                            &targets,
                        )?;
                        drop(publication);
                        require_destination(&latest.id)?;
                        intent.apply(&checkout, target, &latest)?;
                        Some(intent)
                    } else {
                        None
                    };
                    {
                        let mut j = journal
                            .lock()
                            .map_err(|_| anyhow::anyhow!("Slot journal unavailable"))?;
                        for p in states.keys() {
                            if plan.preserved.contains(p.as_str()) {
                                j.dirty_paths.insert(p.clone());
                            }
                            // Keep watcher events arriving during sync. A fresh
                            // checkpoint can distinguish our own writes from edits.
                            j.all_touched_paths.insert(p.clone());
                        }
                    }
                    applied = intent;
                }
                require_destination(&latest.id)?;
                *last_committed_id = latest.id.clone();
                *cur = latest;
                *cur_ops_by_path = new_ops_by_path;
                // Unlink can succeed even if the subsequent directory fsync fails.
                // At that point disk and our in-memory baseline must already agree.
                if let Some(intent) = applied {
                    intent.finish(&transition)?;
                }
            } else {
                *last_committed_id = cur.id.clone();
            }
        }
        Ok(())
    };

    #[cfg(target_os = "linux")]
    let barrier = crate::linux_watcher::CookieBarrier::default();
    let cookie_seq = std::sync::atomic::AtomicU64::new(0);
    // Status requests and checkpoints share one watcher queue. They must
    // also share its outstanding barrier, or a late status event could
    // acknowledge a later checkpoint before the writes have arrived.
    let flush_watcher = || {
        let already_needs_rescan = journal
            .lock()
            .map(|j| j.needs_rescan || j.watcher_registering || j.watcher_dead)
            .unwrap_or(true);
        if already_needs_rescan {
            false
        } else {
            let seq = cookie_seq.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
            #[cfg(target_os = "linux")]
            let cookie_path = checkout.mount_path.join(".vepo-slot-cookie");
            let timeout = Duration::from_millis(50);
            #[cfg(target_os = "linux")]
            {
                barrier.wait(&cookie_path, seq, &cookie_rx, timeout)
            }
            #[cfg(not(target_os = "linux"))]
            {
                // A delayed FSEvent must never acknowledge a newer barrier.
                let Ok(dir) = native::slot_scratch(&checkout.mount_path) else {
                    return false;
                };
                let path = dir.join(format!("cookie-{seq}"));
                if fs::File::create_new(&path).is_err() {
                    return false;
                }
                let deadline = Instant::now() + timeout;
                let matched = loop {
                    let Some(left) = deadline.checked_duration_since(Instant::now()) else {
                        break false;
                    };
                    match cookie_rx.recv_timeout(left) {
                        Ok(id) if id == seq => break true,
                        Ok(_) => continue,
                        Err(_) => break false,
                    }
                };
                let _ = fs::remove_file(path);
                matched
            }
        }
    };
    // Git use inside the Slot (commit messages, explicitly added files), recorded in the
    // provenance of each save. Recomputed only when the Slot's Git index or HEAD changed.
    let slot_session = format!("{}-{}", std::process::id(), now_unix_secs());
    type GitKey = (Option<std::time::SystemTime>, Option<u64>, String);
    type GitRecord = (Vec<SlotCommit>, Vec<String>);
    let git_record_cache: std::cell::RefCell<Option<(GitKey, GitRecord)>> =
        std::cell::RefCell::new(None);
    let slot_git_record = |base_oid: &str| -> (Vec<SlotCommit>, Vec<String>) {
        let slot_dir = &checkout.mount_path;
        if checkout.upper_dir.is_some() {
            return (Vec::new(), Vec::new());
        }
        // `.git` may be a directory or a gitdir file.
        let Some(git_dir) = vepo_project::slot_head::slot_git_dir(slot_dir).filter(|d| d.is_dir())
        else {
            return (Vec::new(), Vec::new());
        };
        let key: GitKey = (
            fs::metadata(git_dir.join("index"))
                .and_then(|m| m.modified())
                .ok(),
            fs::metadata(git_dir.join("logs/HEAD"))
                .ok()
                .map(|m| m.len()),
            format!(
                "{}:{base_oid}",
                vepo_project::slot_head::slot_head_oid(slot_dir).unwrap_or_default()
            ),
        );
        if let Some((k, v)) = git_record_cache.borrow().as_ref() {
            if *k == key {
                return v.clone();
            }
        }
        let v = read_slot_git_record(slot_dir, base_oid);
        *git_record_cache.borrow_mut() = Some((key, v.clone()));
        v
    };
    let do_checkpoint = |cur: &mut Delta,
                         cur_ops_by_path: &mut BTreeMap<String, Vec<DeltaOp>>,
                         last_committed_id: &mut DeltaId,
                         origin: vepo_core::events::SaveOrigin,
                         parent_op_id: Option<&str>,
                         suppress_events: bool|
     -> Result<(usize, usize, String)> {
        resume(cur, cur_ops_by_path, last_committed_id)?;
        let t_save = Instant::now();
        let stamp = match vepo_project::CaptureStamp::begin(&checkout, &cur.base.git_oid)
            .map_err(refused)
        {
            Ok(s) => s,
            Err(e) => {
                if !suppress_events {
                    vepo_core::events::record_save(
                        Some(repo_root),
                        parent_op_id,
                        origin,
                        classify_lease_error(&e),
                        t_save.elapsed().as_micros() as u64,
                        0,
                        0,
                        0,
                        BTreeMap::new(),
                    );
                }
                return Err(e);
            }
        };
        // Watchman-style cookie-file barrier: guarantees all preceding FSEvents/inotify
        // events have been delivered in ~1-3ms on fast hosts, while safely falling back
        // to a full rescan if a busy VM delays FSEvents past 50ms.
        let (dirty, rescan, seen_rescan_gen) = if let Some(slot) = &lazy {
            let paths = slot
                .changed_paths()
                .into_iter()
                .filter(|p| !should_skip_watch_path(p))
                .collect();
            (paths, false, 0)
        } else {
            let cookie_arrived = flush_watcher();
            let mut j = journal.lock().unwrap();
            let d = std::mem::take(&mut j.dirty_paths);
            let r = j.needs_rescan || j.watcher_registering || j.watcher_dead || !cookie_arrived;
            let gen = j.rescan_gen;
            (d, r, gen)
        };

        let mut candidate_paths: BTreeSet<String> = dirty;
        let mut save_added: u32 = 0;
        let mut save_modified: u32 = 0;
        let mut save_deleted: u32 = 0;
        let mut save_tiers: BTreeMap<vepo_core::events::Language, vepo_core::events::TierCounts> =
            BTreeMap::new();
        let run_result: Result<(usize, usize, String)> = (|| {
            if rescan {
                let mut discovered: Vec<String> = Vec::new();
                if checkout.pre_snapshot.is_empty() && slot_has_git_index(&checkout.mount_path) {
                    if let Some(git_dirty) = scan_slot_dirty_paths_git(&checkout.mount_path) {
                        for p in git_dirty {
                            discovered.push(p.clone());
                            candidate_paths.insert(p);
                        }
                        // Git status compares with HEAD, which may itself carry
                        // Slot commits the watcher missed. Include deletions too.
                        let dir = &checkout.mount_path;
                        if vepo_project::slot_head::slot_head_oid(dir).as_deref()
                            != Some(&cur.base.git_oid)
                        {
                            let names = git_out(
                                dir,
                                &[
                                    "diff",
                                    "--name-only",
                                    "--no-renames",
                                    "-z",
                                    &cur.base.git_oid,
                                    "HEAD",
                                    "--",
                                ],
                            )
                            .context("failed to enumerate committed Slot changes")?;
                            for name in names.split(|b| *b == 0).filter(|n| !n.is_empty()) {
                                let path = std::str::from_utf8(name)?.to_owned();
                                discovered.push(path.clone());
                                candidate_paths.insert(path);
                            }
                        }
                        for p in cur_ops_by_path.keys() {
                            discovered.push(p.clone());
                            candidate_paths.insert(p.clone());
                        }
                    } else {
                        if let Ok(mut j) = journal.lock() {
                            j.had_incomplete_scan = true;
                        }
                        let raw = projector.capture_writes(&checkout)?;
                        for w in raw.writes {
                            discovered.push(w.path.clone());
                            candidate_paths.insert(w.path);
                        }
                        for a in raw.ignored_artifacts {
                            discovered.push(a.clone());
                            candidate_paths.insert(a);
                        }
                    }
                } else {
                    let raw = projector.capture_writes(&checkout)?;
                    for w in raw.writes {
                        discovered.push(w.path.clone());
                        candidate_paths.insert(w.path);
                    }
                    for a in raw.ignored_artifacts {
                        discovered.push(a.clone());
                        candidate_paths.insert(a);
                    }
                }
                if let Ok(mut j) = journal.lock() {
                    for p in &discovered {
                        j.all_touched_paths.insert(p.clone());
                    }
                    if j.rescan_gen == seen_rescan_gen && !j.watcher_registering && !j.watcher_dead
                    {
                        j.needs_rescan = false;
                    }
                }
            }

            // Record the user's own Git use in the Slot (commit messages for `land`, files they
            // staged or committed so `land` knows they were added on purpose). A change here is
            // saved even when no file changed (a commit of already-saved edits).
            let (slot_commits, git_added) = slot_git_record(&cur.base.git_oid);
            let mut record_extra: BTreeMap<String, String> = BTreeMap::new();
            let commit_message = combine_commit_messages(&slot_commits);
            if !slot_commits.is_empty() {
                let rec = SlotCommitRecord {
                    session: slot_session.clone(),
                    commits: slot_commits,
                };
                if let Ok(json) = serde_json::to_string(&rec) {
                    record_extra.insert(SLOT_COMMITS_KEY.to_string(), json);
                }
            }
            if !git_added.is_empty() {
                record_extra.insert(GIT_ADDED_KEY.to_string(), git_added.join("\n"));
            }
            let record_changed = record_extra
                .iter()
                .any(|(k, v)| cur.provenance.extra.get(k) != Some(v));
            let provenance = |suffix: &str| {
                let mut p = Provenance::new(
                    "vepo-lease",
                    commit_message
                        .clone()
                        .unwrap_or_else(|| format!("checkpoint `{target}`{suffix}")),
                );
                p.extra = record_extra.clone();
                p
            };

            if candidate_paths.is_empty() && !record_changed {
                return Ok((0, 0, last_committed_id.0.clone()));
            }

            // Hold a shared GC publication lock across `lift_file` (`cas.put`) through
            // `put_delta_and_cas_ref` so a concurrent `vepo gc` cannot sweep newly written
            // CAS blobs before the referencing Delta is committed to SQLite.
            let _pub_guard = store.acquire_pub_lock()?;
            let mut lifted_ops_by_path: BTreeMap<String, Vec<DeltaOp>> = BTreeMap::new();
            let mut ignored_count = 0usize;

            for rel in &candidate_paths {
                let Ok(clean) = validate_rel_path(rel) else {
                    continue;
                };
                if is_overlay(&clean) {
                    ignored_count += 1;
                    continue;
                }
                let base_entry =
                    vepo_direct::read_base_file(repo_root, Some(&cur.base.git_oid), &clean)?;
                let is_tracked = base_entry.is_some() || cur.ops.iter().any(|o| o.path == clean);
                if !is_tracked && get_rule().skips_untracked_artifact(&clean) {
                    ignored_count += 1;
                    continue;
                }
                let full = checkout.mount_path.join(&clean);
                let sym_meta = match fs::symlink_metadata(&full) {
                    Ok(meta) => Some(meta),
                    Err(e) if e.kind() == std::io::ErrorKind::NotFound => None,
                    Err(e) => {
                        return Err(e).with_context(|| format!("cannot inspect Slot path {clean}"))
                    }
                };
                if sym_meta
                    .as_ref()
                    .is_some_and(|m| !m.is_file() && !m.is_dir() && !m.is_symlink())
                {
                    bail!("unsupported Slot entry at {clean}");
                }
                if sym_meta.as_ref().is_some_and(|m| m.file_type().is_dir()) {
                    continue;
                }
                let cur_view = VirtualView::for_delta(repo_root, cur, store.cas());
                if sym_meta
                    .as_ref()
                    .is_some_and(|m| m.file_type().is_symlink())
                {
                    let link = fs::read_link(&full)?;
                    if cur_view
                        .projected_link(&clean)?
                        .as_ref()
                        .is_some_and(|expected| expected.as_os_str() == link.as_os_str())
                    {
                        continue;
                    }
                    let target_str = link.into_os_string().into_string().map_err(|_| anyhow::anyhow!(
                        "cannot save non-UTF-8 symlink at {clean}. The original link remains in the Slot."
                    ))?;
                    let existed_before = cur_ops_by_path
                        .get(&clean)
                        .map(|ops| {
                            !ops.iter()
                                .any(|o| matches!(o.op, vepo_core::OpKind::DeleteFile))
                        })
                        .unwrap_or_else(|| base_entry.is_some());
                    if existed_before {
                        save_modified = save_modified.saturating_add(1);
                    } else {
                        save_added = save_added.saturating_add(1);
                    }
                    let sym_ops = vec![DeltaOp {
                        path: clean.clone(),
                        tier: vepo_core::OpTier::Blob,
                        key: "file:*".to_string(),
                        op: vepo_core::OpKind::PutSymlink { target: target_str },
                    }];
                    if base_entry.is_some() {
                        let prev_ops = cur_ops_by_path
                            .get(&clean)
                            .map(Vec::as_slice)
                            .unwrap_or(&[]);
                        vepo_core::events::accumulate_lifted_tiers(
                            &mut save_tiers,
                            &clean,
                            &sym_ops,
                            prev_ops,
                        );
                    }
                    lifted_ops_by_path.insert(clean.clone(), sym_ops);
                    continue;
                }
                let disk_entry = if sym_meta.as_ref().is_some_and(|m| m.file_type().is_file()) {
                    Some((fs::read(&full)?, is_executable(&full)))
                } else {
                    None
                };
                let cur_entry = cur_view.read_file(&clean)?;
                if disk_entry == cur_entry && cur_view.projected_link(&clean)?.is_none() {
                    continue;
                }
                let existed_before =
                    cur_entry.is_some() || cur_view.symlink_target(&clean).is_some();
                let exists_after = disk_entry.is_some();
                let had_base = base_entry.is_some();
                let (base_bytes, base_exec) = match base_entry {
                    Some((b, e)) => (Some(b), e),
                    None => (None, false),
                };
                let (disk_bytes, disk_exec) = match disk_entry {
                    Some((b, e)) => (Some(b), e),
                    None => (None, false),
                };
                // A regular file replacing a base symlink needs an explicit
                // type-changing op even if its bytes spell the old target.
                let base_link = had_base
                    && disk_bytes.is_some()
                    && vepo_direct::git_link_bytes(repo_root, &cur.base.git_oid, &clean)?.is_some();
                let lifted = if let Some(bytes) = disk_bytes.as_ref().filter(|_| base_link) {
                    vec![DeltaOp {
                        path: clean.clone(),
                        tier: vepo_core::OpTier::Blob,
                        key: "file:*".into(),
                        op: vepo_core::OpKind::PutBlob {
                            blob: store.cas().put(bytes)?,
                            executable: disk_exec,
                            base_hash: base_bytes
                                .as_deref()
                                .map(|b| vepo_core::HashId::from_bytes(b).0),
                        },
                    }]
                } else {
                    vepo_lift::lift_file_with_mode(
                        &clean,
                        base_bytes.as_deref(),
                        disk_bytes.as_deref(),
                        base_exec,
                        disk_exec,
                        store.cas(),
                    )?
                };
                match (existed_before, exists_after) {
                    (false, true) => save_added = save_added.saturating_add(1),
                    (true, true) => save_modified = save_modified.saturating_add(1),
                    (true, false) => save_deleted = save_deleted.saturating_add(1),
                    (false, false) => {}
                }
                if had_base && exists_after {
                    let prev_ops = cur_ops_by_path
                        .get(&clean)
                        .map(Vec::as_slice)
                        .unwrap_or(&[]);
                    vepo_core::events::accumulate_lifted_tiers(
                        &mut save_tiers,
                        &clean,
                        &lifted,
                        prev_ops,
                    );
                }
                lifted_ops_by_path.insert(clean.clone(), lifted);
            }

            stamp
                .verify(&checkout, &cur.base.git_oid)
                .map_err(refused)?;
            let lifted_count = lifted_ops_by_path.len();
            let mut committed_id = last_committed_id.0.clone();
            if lifted_count > 0 || record_changed {
                let apply_lifted = |base_ops: &[DeltaOp]| -> Vec<DeltaOp> {
                    let mut out: Vec<DeltaOp> = base_ops
                        .iter()
                        .filter(|op| !lifted_ops_by_path.contains_key(&op.path))
                        .cloned()
                        .collect();
                    for ops in lifted_ops_by_path.values() {
                        out.extend(ops.iter().cloned());
                    }
                    out
                };

                let next = Delta::new(
                    vec![cur.id.clone()],
                    cur.base.clone(),
                    apply_lifted(&cur.ops),
                    cur.conflicts.clone(),
                    provenance(""),
                );
                match store.put_delta_and_cas_ref(&next, target, &cur.id) {
                    Ok(_) => {
                        *last_committed_id = next.id.clone();
                        committed_id = next.id.0.clone();
                        *cur_ops_by_path = group_ops(&next.ops);
                        *cur = next;
                    }
                    Err(StoreError::ConcurrentUpdate { .. }) => {
                        let mut rebased_ok = false;
                        for _attempt in 0..4 {
                            let latest = store.resolve(target)?;
                            if latest.base.git_oid != cur.base.git_oid {
                                if lifted_ops_by_path.is_empty() {
                                    // Only the Git record changed; nothing on disk is unsaved.
                                    rebased_ok = true;
                                    break;
                                }
                                let s = |o: &str| o.chars().take(12).collect::<String>();
                                bail!(
                                    "`{target}` was moved from {} to {} (for example by `vepo rebase`) while this Slot had unsaved edits on: {}. \
                                     They were not saved, because they were made against the old base, and they are still in the Slot at {}. \
                                     To keep them in `{target}`: run `vepo undo --ref {target}` (back to the old base), `vepo slot sync {target}`, \
                                     then `vepo rebase {target}` again. Do not remove this Slot with --no-capture until they are saved or copied out.",
                                    s(&cur.base.git_oid),
                                    s(&latest.base.git_oid),
                                    lifted_ops_by_path.keys().cloned().collect::<Vec<_>>().join(", "),
                                    checkout.mount_path.display()
                                );
                            }
                            let latest_ops_by_path = group_ops(&latest.ops);
                            let mut overlapping: Vec<String> = Vec::new();
                            for path in lifted_ops_by_path.keys() {
                                if cur_ops_by_path.get(path) != latest_ops_by_path.get(path) {
                                    overlapping.push(path.clone());
                                }
                            }
                            if !overlapping.is_empty() {
                                bail!(
                                    "ref `{target}` changed concurrently on overlapping path(s): {} (slot edits preserved at {}; inspect/resolve before closing)",
                                    overlapping.join(", "),
                                    checkout.mount_path.display()
                                );
                            }
                            // A path and its descendant (or a filesystem alias) cannot
                            // both be leaves. Check before publishing even one rebased ref.
                            if !lifted_ops_by_path.is_empty() && lazy.is_none() {
                                let incoming = latest_ops_by_path
                                    .keys()
                                    .chain(cur_ops_by_path.keys())
                                    .filter(|p| {
                                        latest_ops_by_path.get(*p) != cur_ops_by_path.get(*p)
                                    })
                                    .cloned()
                                    .collect::<BTreeSet<_>>();
                                native::check_names(
                                    &checkout.mount_path,
                                    lifted_ops_by_path.keys(),
                                    &incoming,
                                )?;
                            }
                            let parents = if latest.id == cur.id {
                                vec![latest.id.clone()]
                            } else {
                                vec![latest.id.clone(), cur.id.clone()]
                            };
                            let rebased = Delta::new(
                                parents,
                                latest.base.clone(),
                                apply_lifted(&latest.ops),
                                latest.conflicts.clone(),
                                provenance(" (rebased)"),
                            );
                            match store.put_delta_and_cas_ref(&rebased, target, &latest.id) {
                                Ok(_) => {
                                    *last_committed_id = rebased.id.clone();
                                    committed_id = rebased.id.0.clone();
                                    if latest.id == cur.id {
                                        *cur_ops_by_path = group_ops(&rebased.ops);
                                        *cur = rebased;
                                    } else {
                                        // Ref `target` now points to `rebased` (lifted writes
                                        // merged onto `latest`), while the Slot directory on disk
                                        // still holds `cur` + lifted writes (`next.ops`), not
                                        // `latest`'s other changes. Keep `cur.id` at the last
                                        // persisted Delta ID (never assign unpersisted `next.id`),
                                        // while updating `cur.ops` and `*cur_ops_by_path` to
                                        // reflect disk so `do_sync` still triggers and applies
                                        // `latest`'s diff, and any intervening checkpoint still
                                        // detects overlaps and records valid persisted parents.
                                        *cur_ops_by_path = group_ops(&next.ops);
                                        cur.ops = next.ops;
                                    }
                                    rebased_ok = true;
                                    break;
                                }
                                Err(StoreError::ConcurrentUpdate { .. }) => continue,
                                Err(e) => return Err(e.into()),
                            }
                        }
                        if !rebased_ok {
                            bail!(
                                "ref `{target}` changed concurrently too many times during checkpoint (slot edits preserved at {})",
                                checkout.mount_path.display()
                            );
                        }
                    }
                    Err(e) => return Err(e.into()),
                }
            }
            Ok((lifted_count, ignored_count, committed_id))
        })();

        if !suppress_events {
            let save_dur_us = t_save.elapsed().as_micros() as u64;
            match &run_result {
                Ok((lifted_count, _, _)) if *lifted_count > 0 => {
                    vepo_core::events::record_save(
                        Some(repo_root),
                        parent_op_id,
                        origin,
                        vepo_core::events::Outcome::Ok,
                        save_dur_us,
                        save_added,
                        save_modified,
                        save_deleted,
                        save_tiers,
                    );
                }
                Ok(_) => {}
                Err(e) => {
                    vepo_core::events::record_save(
                        Some(repo_root),
                        parent_op_id,
                        origin,
                        classify_lease_error(e),
                        save_dur_us,
                        save_added,
                        save_modified,
                        save_deleted,
                        save_tiers,
                    );
                }
            }
        }
        if let Err(e) = run_result {
            if let Ok(mut j) = journal.lock() {
                for p in candidate_paths {
                    j.dirty_paths.insert(p);
                }
                if rescan {
                    j.needs_rescan = true;
                    j.rescan_gen = j.rescan_gen.wrapping_add(1);
                }
            }
            return Err(e);
        }
        run_result
    };

    let autosave_secs: u64 = std::env::var("VEPO_LEASE_AUTOSAVE_SECS")
        .ok()
        .and_then(|v| v.trim().parse().ok())
        .unwrap_or(15);
    let autosave_interval = if autosave_secs == 0 {
        None
    } else {
        Some(Duration::from_secs(autosave_secs))
    };
    let mut last_checkpoint = Instant::now();
    let mut last_autosave_unix: Option<u64> = None;
    let mut last_autosave_error: Option<String> = None;
    let mut autosave_paused_missing_ref = false;
    let mut last_head_check = Instant::now();
    let mut last_warmed_head = vepo_git::current_head(repo_root).ok();
    let listener_fd = listener.as_raw_fd();
    let mut final_end_reply: Option<(std::os::unix::net::UnixStream, LeaseResp)> = None;
    let mut end_preserved: Option<vepo_project::local_files::Preserved> = None;
    // The reset list computed when `end` moved local files out; unmount uses exactly this list.
    let mut terminal_files = fresh::Files::new();
    let mut end_reset_paths: Option<Option<Vec<String>>> = None;
    vepo_project::trace_slot_phase("daemon_ready", daemon_start);

    let maybe_autosave = |cur: &mut Delta,
                          cur_ops_by_path: &mut BTreeMap<String, Vec<DeltaOp>>,
                          last_committed_id: &mut DeltaId,
                          last_checkpoint: &mut Instant,
                          last_autosave_unix: &mut Option<u64>,
                          last_autosave_error: &mut Option<String>,
                          autosave_paused_missing_ref: &mut bool| {
        if *autosave_paused_missing_ref || !owner.current() {
            return;
        }
        let Some(interval) = autosave_interval else {
            return;
        };
        if last_checkpoint.elapsed() < interval {
            return;
        }
        let is_dirty = lazy.is_some()
            || journal
                .lock()
                .map(|j| {
                    !j.dirty_paths.is_empty()
                        || j.needs_rescan
                        || j.watcher_registering
                        || j.watcher_dead
                })
                .unwrap_or(false);
        if is_dirty {
            match do_checkpoint(
                cur,
                cur_ops_by_path,
                last_committed_id,
                vepo_core::events::SaveOrigin::LeaseAutosave,
                None,
                false,
            ) {
                Ok(_) => {
                    *last_autosave_unix = Some(now_unix_secs());
                    *last_autosave_error = None;
                }
                Err(e) => {
                    let missing_ref = matches!(
                        e.downcast_ref::<StoreError>(),
                        Some(StoreError::NotFound(_))
                    ) || store.get_ref_id(target).ok().flatten().is_none();
                    if missing_ref {
                        *autosave_paused_missing_ref = true;
                    }
                    *last_autosave_error = Some(e.to_string());
                }
            }
            *last_checkpoint = Instant::now();
        }
    };

    loop {
        // A disabled checkpoint timer must not disable orphan detection.
        let poll_timeout_ms = autosave_interval.map_or(1000, |interval| {
            let is_dirty = !autosave_paused_missing_ref
                && (lazy.is_some()
                    || journal
                        .lock()
                        .map(|j| {
                            !j.dirty_paths.is_empty()
                                || j.needs_rescan
                                || j.watcher_registering
                                || j.watcher_dead
                        })
                        .unwrap_or(false));
            if is_dirty {
                interval
                    .saturating_sub(last_checkpoint.elapsed())
                    .as_millis()
                    .min(1000) as libc::c_int
            } else {
                1000
            }
        });
        let mut pfd = libc::pollfd {
            fd: listener_fd,
            events: libc::POLLIN,
            revents: 0,
        };
        // SAFETY: `pfd` points to a valid `libc::pollfd` for the open `listener_fd`.
        let poll_rc = unsafe { libc::poll(&mut pfd, 1, poll_timeout_ms) };
        if poll_rc == 0 {
            if !owner.same_repo(repo_root) || !checkout.mount_path.exists() || !owner.current() {
                break;
            }
            maybe_autosave(
                &mut cur,
                &mut cur_ops_by_path,
                &mut last_committed_id,
                &mut last_checkpoint,
                &mut last_autosave_unix,
                &mut last_autosave_error,
                &mut autosave_paused_missing_ref,
            );
            if autosave_interval.is_some()
                && prewarm
                && last_head_check.elapsed() >= Duration::from_secs(5)
            {
                last_head_check = Instant::now();
                if let Ok(head_oid) = vepo_git::current_head(repo_root) {
                    if last_warmed_head.as_deref() != Some(head_oid.as_str()) {
                        last_warmed_head = Some(head_oid.clone());
                        let bg_repo = repo_root.to_path_buf();
                        let _ = std::thread::Builder::new()
                            .name("vepo-head-index-refresh".to_string())
                            .spawn(move || {
                                if let Ok(st) = VepoStore::open(&bg_repo) {
                                    let ro_delta = Delta::new(
                                        vec![],
                                        vepo_core::BaseRef {
                                            repo_root: bg_repo.display().to_string(),
                                            git_oid: head_oid,
                                        },
                                        vec![],
                                        vec![],
                                        vepo_core::Provenance::new(
                                            "lease-prewarm",
                                            "background HEAD index refresh",
                                        ),
                                    );
                                    let v = VirtualView::for_delta(&bg_repo, &ro_delta, st.cas());
                                    let _ = v.ensure_trigram_index();
                                }
                            });
                    }
                }
            }
            continue;
        } else if poll_rc < 0 {
            let err = std::io::Error::last_os_error();
            if err.kind() == std::io::ErrorKind::Interrupted {
                continue;
            }
            break;
        } else if (pfd.revents & libc::POLLNVAL) != 0 {
            break;
        }

        let Ok((mut stream, _)) = listener.accept() else {
            continue;
        };
        let _ = stream.set_read_timeout(Some(Duration::from_secs(2)));
        let _ = stream.set_write_timeout(Some(Duration::from_secs(2)));
        let mut line = String::new();
        {
            let mut reader = BufReader::new(&stream);
            if reader.read_line(&mut line).is_err() {
                maybe_autosave(
                    &mut cur,
                    &mut cur_ops_by_path,
                    &mut last_committed_id,
                    &mut last_checkpoint,
                    &mut last_autosave_unix,
                    &mut last_autosave_error,
                    &mut autosave_paused_missing_ref,
                );
                continue;
            }
        }
        let req: LeaseReq = match serde_json::from_str(line.trim()) {
            Ok(r) => r,
            Err(e) => {
                let _ = writeln!(
                    stream,
                    "{}",
                    serde_json::to_string(&LeaseResp {
                        ok: false,
                        error: Some(e.to_string()),
                        delta_id: None,
                        base_oid: None,
                        slot_index: checkout.slot_index,
                        slot_dir: None,
                        compose_project: None,
                        services: BTreeMap::new(),
                        lifted: 0,
                        artifacts_ignored: 0,
                        seatbelt_profile: None,
                        sandbox_off: false,
                        ..Default::default()
                    })?
                );
                maybe_autosave(
                    &mut cur,
                    &mut cur_ops_by_path,
                    &mut last_committed_id,
                    &mut last_checkpoint,
                    &mut last_autosave_unix,
                    &mut last_autosave_error,
                    &mut autosave_paused_missing_ref,
                );
                continue;
            }
        };

        // A new repository at the same pathname cannot safely receive a
        // checkpoint or reset from this process. Keep the dirty checkout.
        if !owner.same_repo(repo_root) {
            drop(listener);
            drop(owner);
            if req.op == "ping" {
                let reply = LeaseResp {
                    ok: true,
                    retired: Some(true),
                    ..Default::default()
                };
                writeln!(stream, "{}", serde_json::to_string(&reply)?)?;
            }
            bail!(
                "repository changed. Slot retained at {}",
                checkout.mount_path.display()
            );
        }
        if !owner.current() {
            bail!(
                "lease registration lost. Slot retained at {}",
                checkout.mount_path.display()
            );
        }
        let mut should_exit = false;
        let resp = match req.op.as_str() {
            "resume" => match resume(&mut cur, &mut cur_ops_by_path, &mut last_committed_id) {
                Ok(()) => LeaseResp {
                    ok: true,
                    ..Default::default()
                },
                Err(e) => LeaseResp {
                    ok: false,
                    error: Some(format!("{e:#}")),
                    ..Default::default()
                },
            },
            "ping" => LeaseResp {
                ok: true,
                error: None,
                delta_id: Some(last_committed_id.0.clone()),
                base_oid: Some(cur.base.git_oid.clone()),
                slot_index: checkout.slot_index,
                slot_dir: Some(checkout.mount_path.display().to_string()),
                compose_project: Some(compose_project.clone()),
                services: lease_env.clone(),
                lifted: 0,
                artifacts_ignored: 0,
                seatbelt_profile: cached_seatbelt_profile.clone(),
                sandbox_off,
                last_autosave_unix,
                last_autosave_error: last_autosave_error.clone(),
                ..Default::default()
            },
            "sync" => match do_sync(
                &mut cur,
                &mut cur_ops_by_path,
                &mut last_committed_id,
                false,
            ) {
                Ok(()) => LeaseResp {
                    ok: true,
                    error: None,
                    delta_id: Some(last_committed_id.0.clone()),
                    base_oid: Some(cur.base.git_oid.clone()),
                    slot_index: checkout.slot_index,
                    slot_dir: Some(checkout.mount_path.display().to_string()),
                    compose_project: Some(compose_project.clone()),
                    services: lease_env.clone(),
                    lifted: 0,
                    artifacts_ignored: 0,
                    seatbelt_profile: cached_seatbelt_profile.clone(),
                    sandbox_off,
                    last_autosave_unix,
                    last_autosave_error: last_autosave_error.clone(),
                    ..Default::default()
                },
                Err(e) => LeaseResp {
                    ok: false,
                    error: Some(e.to_string()),
                    delta_id: None,
                    base_oid: None,
                    slot_index: checkout.slot_index,
                    slot_dir: None,
                    compose_project: None,
                    services: BTreeMap::new(),
                    lifted: 0,
                    artifacts_ignored: 0,
                    seatbelt_profile: None,
                    sandbox_off: false,
                    ..Default::default()
                },
            },
            "export" => {
                let canon = |p: &Path| fs::canonicalize(p).unwrap_or_else(|_| p.to_path_buf());
                let same_repo = req
                    .repo_root
                    .as_deref()
                    .is_some_and(|r| canon(Path::new(r)) == canon(repo_root));
                match (req.export.as_ref(), same_repo) {
                    (Some(ereq), true) => {
                        let _ = stream.set_write_timeout(Some(Duration::from_secs(30)));
                        // Lift the Slot's pending edits first so the export sees the latest Delta.
                        // The request may name this lease's Delta by ref, alias or id: compare the
                        // resolved Delta, and export through the lease's ref once it advanced.
                        let mut ereq = ereq.clone();
                        let is_lease_delta = store
                            .resolve(&ereq.target)
                            .map(|d| {
                                d.id == cur.id
                                    || d.id == last_committed_id
                                    || store.resolve(target).map(|t| t.id == d.id).unwrap_or(false)
                            })
                            .unwrap_or(false);
                        let pre = if is_lease_delta {
                            ereq.target = target.to_string();
                            do_checkpoint(
                                &mut cur,
                                &mut cur_ops_by_path,
                                &mut last_committed_id,
                                vepo_core::events::SaveOrigin::LeaseCheckpoint,
                                req.run_id.as_deref(),
                                req.events_off.unwrap_or(false),
                            )
                            .map(|_| ())
                        } else {
                            Ok(())
                        };
                        match pre.and_then(|()| crate::export::run_export(repo_root, &ereq, true)) {
                            Ok(out) => LeaseResp {
                                ok: true,
                                slot_index: checkout.slot_index,
                                export: Some(out),
                                ..Default::default()
                            },
                            Err(e) => LeaseResp {
                                ok: false,
                                error: Some(format!("{e:#}")),
                                slot_index: checkout.slot_index,
                                ..Default::default()
                            },
                        }
                    }
                    (Some(_), false) => LeaseResp {
                        ok: false,
                        error: Some(
                            "repo mismatch: lease daemon serves a different repository".into(),
                        ),
                        slot_index: checkout.slot_index,
                        ..Default::default()
                    },
                    (None, _) => LeaseResp {
                        ok: false,
                        error: Some("export request missing payload".into()),
                        slot_index: checkout.slot_index,
                        ..Default::default()
                    },
                }
            }
            // Simulates the watcher missing pending writes (a late event or a barrier satisfied
            // too early): the next checkpoint will not see them unless something rescans.
            "debug_forget_dirty" if std::env::var("VEPO_TEST_HOOKS").as_deref() == Ok("1") => {
                if let Ok(mut j) = journal.lock() {
                    j.dirty_paths.clear();
                }
                LeaseResp {
                    ok: true,
                    slot_index: checkout.slot_index,
                    ..Default::default()
                }
            }
            "debug_force_rescan" if std::env::var("VEPO_TEST_HOOKS").as_deref() == Ok("1") => {
                if let Ok(mut j) = journal.lock() {
                    j.needs_rescan = true;
                    j.rescan_gen = j.rescan_gen.wrapping_add(1);
                }
                LeaseResp {
                    ok: true,
                    slot_index: checkout.slot_index,
                    ..Default::default()
                }
            }
            // A checkpoint request that says `capture: false` saves nothing, whoever sends it.
            // Unsaved Slot work stays pending for the next real checkpoint.
            "checkpoint" if !req.capture => LeaseResp {
                ok: true,
                delta_id: Some(last_committed_id.0.clone()),
                base_oid: Some(cur.base.git_oid.clone()),
                slot_index: checkout.slot_index,
                slot_dir: Some(checkout.mount_path.display().to_string()),
                compose_project: Some(compose_project.clone()),
                services: lease_env.clone(),
                sandbox_off,
                last_autosave_unix,
                last_autosave_error: last_autosave_error.clone(),
                ..Default::default()
            },
            "checkpoint" => match do_checkpoint(
                &mut cur,
                &mut cur_ops_by_path,
                &mut last_committed_id,
                vepo_core::events::SaveOrigin::LeaseCheckpoint,
                req.run_id.as_deref(),
                req.events_off.unwrap_or(false),
            ) {
                Ok((lifted, ignored, delta_id)) => {
                    last_checkpoint = Instant::now();
                    last_autosave_error = None;
                    LeaseResp {
                        ok: true,
                        error: None,
                        delta_id: Some(delta_id),
                        base_oid: Some(cur.base.git_oid.clone()),
                        slot_index: checkout.slot_index,
                        slot_dir: Some(checkout.mount_path.display().to_string()),
                        compose_project: Some(compose_project.clone()),
                        services: lease_env.clone(),
                        lifted,
                        artifacts_ignored: ignored,
                        seatbelt_profile: None,
                        sandbox_off,
                        last_autosave_unix,
                        last_autosave_error: last_autosave_error.clone(),
                        ..Default::default()
                    }
                }
                Err(e) => LeaseResp {
                    ok: false,
                    error: Some(e.to_string()),
                    delta_id: None,
                    base_oid: None,
                    slot_index: checkout.slot_index,
                    slot_dir: None,
                    compose_project: None,
                    services: BTreeMap::new(),
                    lifted: 0,
                    artifacts_ignored: 0,
                    seatbelt_profile: None,
                    sandbox_off: false,
                    ..Default::default()
                },
            },
            "sync_all" => {
                // Checkpoint, then apply the ref. If the apply finds a path it would overwrite
                // holding writes the checkpoint did not save (a write that landed after the
                // checkpoint's watcher barrier, or an event the barrier missed), checkpoint once
                // more with a full rescan so those writes are lifted (or refused as an overlap)
                // before anything is overwritten. A second miss is returned as a refusal.
                // The ref moving under the Slot (`vepo fork --force`, `vepo edit`) is rare and is
                // exactly when a write the watcher has not delivered yet would be lost or left
                // out of the ref: pay for a full rescan instead of trusting the event barrier.
                let ref_moved = store
                    .get_ref_id(target)
                    .ok()
                    .flatten()
                    .is_some_and(|id| id != last_committed_id);
                if ref_moved {
                    if let Ok(mut j) = journal.lock() {
                        j.needs_rescan = true;
                        j.rescan_gen = j.rescan_gen.wrapping_add(1);
                    }
                }
                let mut lifted_total = 0usize;
                let mut ignored_total = 0usize;
                let mut outcome: Result<()> = Ok(());
                for attempt in 0..2 {
                    let cp = do_checkpoint(
                        &mut cur,
                        &mut cur_ops_by_path,
                        &mut last_committed_id,
                        vepo_core::events::SaveOrigin::LeaseCheckpoint,
                        req.run_id.as_deref(),
                        req.events_off.unwrap_or(false),
                    );
                    let (lifted, ignored, _) = match cp {
                        Ok(v) => v,
                        Err(e) => {
                            outcome = Err(e);
                            break;
                        }
                    };
                    lifted_total += lifted;
                    ignored_total += ignored;
                    last_checkpoint = Instant::now();
                    last_autosave_error = None;
                    outcome = do_sync(&mut cur, &mut cur_ops_by_path, &mut last_committed_id, true);
                    let retry = attempt == 0
                        && outcome
                            .as_ref()
                            .err()
                            .is_some_and(|e| e.downcast_ref::<UnsavedSlotWrites>().is_some());
                    if !retry {
                        break;
                    }
                    if let Ok(mut j) = journal.lock() {
                        j.needs_rescan = true;
                        j.rescan_gen = j.rescan_gen.wrapping_add(1);
                    }
                }
                match outcome {
                    Ok(()) => LeaseResp {
                        ok: true,
                        error: None,
                        delta_id: Some(last_committed_id.0.clone()),
                        base_oid: Some(cur.base.git_oid.clone()),
                        slot_index: checkout.slot_index,
                        slot_dir: Some(checkout.mount_path.display().to_string()),
                        compose_project: Some(compose_project.clone()),
                        services: lease_env.clone(),
                        lifted: lifted_total,
                        artifacts_ignored: ignored_total,
                        seatbelt_profile: None,
                        sandbox_off,
                        last_autosave_unix,
                        last_autosave_error: last_autosave_error.clone(),
                        ..Default::default()
                    },
                    Err(e) => LeaseResp {
                        ok: false,
                        error: Some(e.to_string()),
                        delta_id: None,
                        base_oid: None,
                        slot_index: checkout.slot_index,
                        slot_dir: None,
                        compose_project: None,
                        services: BTreeMap::new(),
                        lifted: 0,
                        artifacts_ignored: 0,
                        seatbelt_profile: None,
                        sandbox_off: false,
                        ..Default::default()
                    },
                }
            }
            "end" => {
                // Check before checkpointing, including --no-capture and --drop.
                // A refusal follows the ordinary error path and keeps the lease live.
                let check_index = || -> Result<Option<vepo_project::slot_head::SlotIndexState>> {
                    if lazy.is_none() {
                        let state = vepo_project::slot_head::check_slot_index_for_release(
                            &checkout.mount_path,
                            req.capture,
                            req.discard_staged,
                        )?;
                        return Ok(Some(state));
                    }
                    Ok(None)
                };
                let mut local_candidates = Vec::new();
                let cp_res = (|| -> Result<_> {
                    check_index()?;
                    if let Some(root) = &private {
                        resume(&mut cur, &mut cur_ops_by_path, &mut last_committed_id)?;
                        terminal_files = root.inventory(&checkout.mount_path, get_rule())?;
                        if req.capture {
                            let changed = fresh::changes(
                                &checkout.mount_path,
                                repo_root,
                                &store,
                                &cur,
                                &terminal_files,
                            )?;
                            journal.lock().unwrap().dirty_paths.extend(changed);
                        } else {
                            local_candidates.extend(terminal_files.keys().cloned());
                        }
                    }
                    if !req.capture {
                        resume(&mut cur, &mut cur_ops_by_path, &mut last_committed_id)?;
                        return Ok((0, 0, last_committed_id.0.clone()));
                    }
                    let captured = do_checkpoint(
                        &mut cur,
                        &mut cur_ops_by_path,
                        &mut last_committed_id,
                        vepo_core::events::SaveOrigin::LeaseEnd,
                        req.run_id.as_deref(),
                        req.events_off.unwrap_or(false),
                    )?;
                    if let Some(vepo_project::slot_head::SlotIndexState::StagedMatchesWorktree(
                        staged_paths,
                    )) = check_index()?
                    {
                        if !req.discard_staged {
                            let view = VirtualView::for_delta(repo_root, &cur, store.cas());
                            let check_exec_bit = git_respects_file_mode(&checkout.mount_path);
                            let uncaptured: Vec<String> = staged_paths
                                .into_iter()
                                .filter(|p| {
                                    !staged_path_captured_in_view(
                                        &checkout.mount_path,
                                        &view,
                                        p,
                                        &opts.sync_files,
                                        check_exec_bit,
                                    )
                                })
                                .collect();
                            if !uncaptured.is_empty() {
                                let mut preview: Vec<&str> =
                                    uncaptured.iter().take(5).map(String::as_str).collect();
                                if uncaptured.len() > 5 {
                                    preview.push("...");
                                }
                                bail!(
                                    "Cannot release or reuse Slot {}: staged path(s) were not captured into the Delta ({}). Inspect `git status` and `git diff --cached` in the Slot. Unstage them or pass `--discard-staged` to discard staged index state, then retry.",
                                    checkout.mount_path.display(),
                                    preview.join(", ")
                                );
                            }
                        }
                    }
                    if private.is_some() {
                        for path in fresh::changes(
                            &checkout.mount_path,
                            repo_root,
                            &store,
                            &cur,
                            &terminal_files,
                        )? {
                            if !(is_overlay(&path)
                                || get_rule().skips_untracked_artifact(&path)
                                    && !cur_ops_by_path.contains_key(&path)
                                    && vepo_direct::read_base_file(
                                        repo_root,
                                        Some(&cur.base.git_oid),
                                        &path,
                                    )?
                                    .is_none())
                            {
                                bail!("Slot capture incomplete at {path}. Inspect working files and retry");
                            }
                            local_candidates.push(path);
                        }
                    }
                    Ok(captured)
                })();
                // Before closing, move the Slot's local files the Delta does not hold to a
                // recovery folder. If any cannot be moved, refuse and keep the lease (metadata,
                // socket, Slot) running, so the Slot stays findable and `slot remove` can retry.
                let preserve = match &cp_res {
                    Ok(_) if lazy.is_none() => {
                        let paths = if private.is_some() {
                            Some(local_candidates)
                        } else {
                            reset_paths(&journal, req.capture, &checkout, &cur_ops_by_path)
                        };
                        let (p, errors) = preserve_local_files_before_reset(
                            repo_root,
                            target,
                            &checkout,
                            paths.as_deref(),
                            &cur,
                            &store,
                            &is_overlay,
                            get_rule(),
                        );
                        if errors.is_empty() {
                            Ok((p, Some(paths)))
                        } else {
                            Err(format!(
                                "could not move local file(s) out of the Slot before resetting it ({}); the Slot is still open at {}{}. Fix the cause and run `vepo slot remove {target}` again.",
                                errors.join("; "),
                                checkout.mount_path.display(),
                                p.map(|p| format!(", and the files already moved are in {}", p.dir.display()))
                                    .unwrap_or_default()
                            ))
                        }
                    }
                    _ => Ok((None, None)),
                };
                let cp_res = match (cp_res, preserve) {
                    (Ok(v), Ok((p, paths))) => {
                        // Unstage the Slot's private index only once capture and local-file
                        // preservation have both succeeded, so staged entries never leak into
                        // the next Slot while a failed release leaves the index untouched.
                        let unstage_res = match check_index() {
                            Ok(Some(vepo_project::slot_head::SlotIndexState::Clean)) | Ok(None) => {
                                Ok(())
                            }
                            Ok(Some(_)) => {
                                vepo_project::slot_head::unstage_slot_index(&checkout.mount_path)
                                    .map_err(anyhow::Error::from)
                            }
                            Err(e) => Err(e),
                        };
                        match unstage_res {
                            Ok(()) => {
                                end_preserved = p;
                                end_reset_paths = paths;
                                Ok(v)
                            }
                            Err(e) => {
                                if let Some(preserved) = p {
                                    Err(anyhow::anyhow!(
                                        "{e} (local files already moved out of the Slot are in {})",
                                        preserved.dir.display()
                                    ))
                                } else {
                                    Err(e)
                                }
                            }
                        }
                    }
                    (Ok(_), Err(msg)) => Err(anyhow::anyhow!(msg)),
                    (Err(e), _) => Err(e),
                };
                match cp_res {
                    Ok((lifted, ignored, delta_id)) => {
                        should_exit = true;
                        LeaseResp {
                            ok: true,
                            error: None,
                            delta_id: Some(delta_id),
                            base_oid: Some(cur.base.git_oid.clone()),
                            slot_index: checkout.slot_index,
                            slot_dir: Some(checkout.mount_path.display().to_string()),
                            compose_project: Some(compose_project.clone()),
                            services: lease_env.clone(),
                            lifted,
                            artifacts_ignored: ignored,
                            seatbelt_profile: None,
                            sandbox_off,
                            ..Default::default()
                        }
                    }
                    Err(e) => LeaseResp {
                        ok: false,
                        error: Some(e.to_string()),
                        delta_id: Some(last_committed_id.0.clone()),
                        base_oid: Some(cur.base.git_oid.clone()),
                        slot_index: checkout.slot_index,
                        slot_dir: Some(checkout.mount_path.display().to_string()),
                        compose_project: Some(compose_project.clone()),
                        services: lease_env.clone(),
                        lifted: 0,
                        artifacts_ignored: 0,
                        seatbelt_profile: None,
                        sandbox_off,
                        ..Default::default()
                    },
                }
            }
            "rg" | "files" => {
                if lazy.is_none() {
                    reconcile_pending_rescan(
                        &journal,
                        checkout.pre_snapshot.is_empty(),
                        &checkout.mount_path,
                        &cur_ops_by_path,
                    );
                }
                let (needs_rescan, dirty_snapshot) = journal
                    .lock()
                    .map(|j| {
                        (
                            j.needs_rescan || j.watcher_registering || j.watcher_dead,
                            j.dirty_paths.clone(),
                        )
                    })
                    .unwrap_or((true, BTreeSet::new()));
                if needs_rescan {
                    LeaseResp {
                        ok: true,
                        rg_fallback: true,
                        ..Default::default()
                    }
                } else if let Some(q) = req.rg_req {
                    handle_lease_rg_query(
                        repo_root,
                        &checkout.mount_path,
                        &cur,
                        store.cas(),
                        get_classifier(),
                        &dirty_snapshot,
                        &q,
                    )
                } else {
                    LeaseResp {
                        ok: true,
                        rg_fallback: true,
                        ..Default::default()
                    }
                }
            }
            // Read-only: which Slot paths hold writes no checkpoint has saved yet (`vepo status`,
            // `vepo drop`). It never checkpoints, writes the Git index, or changes the journal
            // (dirty set or rescan flag), so the next checkpoint still sees every path. Candidates:
            // the journal's dirty set (after the cookie barrier) plus, whenever the Slot has a Git
            // index, a `git status` scan and the Delta's own paths. When neither the watcher nor
            // `git status` can vouch for the list, it answers ok:false rather than a list that
            // may be incomplete.
            "unsaved" => {
                let candidates: Option<BTreeSet<String>> = if let Some(slot) = &lazy {
                    Some(
                        slot.changed_paths()
                            .into_iter()
                            .filter(|p| !should_skip_watch_path(p))
                            .collect(),
                    )
                } else {
                    let cookie_arrived = flush_watcher();
                    let (snapshot, rescan) = journal
                        .lock()
                        .map(|j| {
                            (
                                j.dirty_paths.clone(),
                                j.needs_rescan
                                    || j.watcher_registering
                                    || j.watcher_dead
                                    || !cookie_arrived,
                            )
                        })
                        .unwrap_or((BTreeSet::new(), true));
                    let git_dirty = if slot_has_git_index(&checkout.mount_path) {
                        scan_slot_dirty_paths_git(&checkout.mount_path)
                    } else {
                        None
                    };
                    match git_dirty {
                        Some(git_dirty) => {
                            let mut all = snapshot;
                            all.extend(git_dirty);
                            all.extend(cur_ops_by_path.keys().cloned());
                            Some(all)
                        }
                        None if !rescan => {
                            let mut all = snapshot;
                            all.extend(cur_ops_by_path.keys().cloned());
                            Some(all)
                        }
                        None => None,
                    }
                };
                match candidates {
                    None => LeaseResp {
                        ok: false,
                        error: Some(
                            "unsaved Slot changes unknown: the file watcher needs a rescan and `git status` is unavailable in the Slot"
                                .to_string(),
                        ),
                        slot_index: checkout.slot_index,
                        slot_dir: Some(checkout.mount_path.display().to_string()),
                        ..Default::default()
                    },
                    Some(candidates) => {
                        let view = VirtualView::for_delta(repo_root, &cur, store.cas());
                        let check_exec_bit = git_respects_file_mode(&checkout.mount_path);
                        let mut unsaved = Vec::new();
                        for rel in candidates {
                            let Ok(clean) = validate_rel_path(&rel) else {
                                continue;
                            };
                            if should_skip_watch_path(&clean)
                                || is_overlay(&clean)
                            {
                                continue;
                            }
                            let full = checkout.mount_path.join(&clean);
                            if fs::symlink_metadata(&full).is_ok_and(|m| m.file_type().is_dir()) {
                                continue;
                            }
                            // A base read error counts the path as tracked, so a changed file is
                            // never dismissed as an ignored artifact.
                            let is_tracked = cur_ops_by_path.contains_key(&clean)
                                || vepo_direct::read_base_file(
                                    repo_root,
                                    Some(&cur.base.git_oid),
                                    &clean,
                                )
                                .map_or(true, |e| e.is_some());
                            if !is_tracked && get_rule().skips_untracked_artifact(&clean) {
                                continue;
                            }
                            if !slot_path_matches_view(&full, &view, &clean, check_exec_bit) {
                                unsaved.push(clean);
                            }
                        }
                        LeaseResp {
                            ok: true,
                            delta_id: Some(last_committed_id.0.clone()),
                            base_oid: Some(cur.base.git_oid.clone()),
                            slot_index: checkout.slot_index,
                            slot_dir: Some(checkout.mount_path.display().to_string()),
                            unsaved_paths: Some(unsaved),
                            ..Default::default()
                        }
                    }
                }
            }
            other => LeaseResp {
                ok: false,
                error: Some(format!("unknown lease op `{other}`")),
                slot_index: checkout.slot_index,
                ..Default::default()
            },
        };

        if should_exit {
            // Defer replying until AFTER `projector.unmount()` releases the slot flock so
            // callers (e.g. `vepo slot remove` followed immediately by `vepo slot create`)
            // observe a clean, unlocked warm slot with zero race condition.
            final_end_reply = Some((stream, resp));
            break;
        }
        let payload = serde_json::to_string(&resp)?;
        let _ = writeln!(stream, "{payload}");
        let _ = stream.flush();

        if resp.ok && matches!(req.op.as_str(), "sync" | "sync_all" | "checkpoint") {
            autosave_paused_missing_ref = false;
        }
        maybe_autosave(
            &mut cur,
            &mut cur_ops_by_path,
            &mut last_committed_id,
            &mut last_checkpoint,
            &mut last_autosave_unix,
            &mut last_autosave_error,
            &mut autosave_paused_missing_ref,
        );
    }

    drop(watcher_guard);
    if final_end_reply.is_none() {
        bail!(
            "lease interrupted. Slot retained at {}",
            checkout.mount_path.display()
        );
    }
    // A reset or even a preservation move could separate an exchanged pair.
    if transition.try_exists()? {
        bail!("unfinished transition retained at {}", transition.display());
    }
    let _ = fs::remove_file(checkout.mount_path.join(".vepo-slot-cookie"));
    let _ = fs::remove_dir(checkout.mount_path.join(".vepo-slot-exchange"));
    vepo_project::lease_client::remove_slot_meta(&checkout.mount_path);
    // Only a successful explicit end reaches reset. It already moved
    // local files while the user could still receive and act on a refusal.
    if let (Some((_, resp)), Some(p)) = (final_end_reply.as_mut(), end_preserved.as_ref()) {
        resp.preserved_dir = Some(p.dir.display().to_string());
        resp.preserved_paths = p.paths.clone();
        for path in &p.paths {
            terminal_files.remove(path);
        }
    }
    crate::test_publish_barrier("lease-close");
    drop(listener);
    drop(service_lease);
    let slot_index = checkout.slot_index;
    // The slot's cargo target was in use until now: record that for the cache pruner.
    let slot_target = vepo_project::cache_prune::cargo_target_slot_dir(repo_root, slot_index);
    if private.is_none() && slot_target.is_dir() {
        vepo_project::cache_prune::touch_last_used(&slot_target);
    }
    let unmount = if let Some(slot) = lazy {
        drop(checkout);
        drop(slot);
        Ok(())
    } else if let Some(root) = private {
        let result = root
            .retire(&checkout.mount_path, get_rule(), &terminal_files)
            .map_err(|e| {
                vepo_project::ProjectError::Backend(format!(
                    "release at {}: {e}",
                    checkout.mount_path.display()
                ))
            });
        drop(checkout);
        result
    } else {
        // Only a pre-upgrade journal can reach the old pool reset.
        if let Ok(mut guard) = checkout.captured_changed_paths.lock() {
            *guard = end_reset_paths
                .flatten()
                .map(vepo_project::ResetPlan::Lease);
        }
        projector.unmount(checkout)
    };
    drop(owner);
    if let Err(e) = unmount {
        if let Some((mut stream, _payload)) = final_end_reply {
            let err_resp = LeaseResp {
                ok: false,
                error: Some(format!(
                    "unmount failed: {e}{}",
                    end_preserved
                        .as_ref()
                        .map(|p| format!(". Local files moved to {}", p.dir.display()))
                        .unwrap_or_default()
                )),
                slot_index,
                ..Default::default()
            };
            if let Ok(err_payload) = serde_json::to_string(&err_resp) {
                let _ = writeln!(stream, "{err_payload}");
                let _ = stream.flush();
            }
        }
        return Err(e.into());
    }
    if let Some((mut stream, resp)) = final_end_reply {
        if let Ok(payload) = serde_json::to_string(&resp) {
            let _ = writeln!(stream, "{payload}");
            let _ = stream.flush();
        }
    }
    Ok(())
}

/// Settle the rescan left pending by deferred Linux watcher registration, without publishing
/// a Delta.
///
/// When registration finishes, writes made before a directory's watch existed were not
/// observed, so a rescan is pending and the `rg`/`files` fast path falls back to real `rg`.
/// Only a checkpoint used to settle it, so with autosave off the fast path never came back on
/// Linux. This runs the same `git status` discovery as the checkpoint rescan and records the
/// result (plus the Delta's own paths) as dirty, so those paths are read from disk.
///
/// Rescans requested for any other reason (overflow, directory move, watcher error) keep the
/// previous behaviour and stay pending until the next checkpoint.
#[cfg(unix)]
fn reconcile_pending_rescan(
    journal: &Mutex<DirtyJournal>,
    pre_snapshot_is_empty: bool,
    mount_path: &Path,
    cur_ops_by_path: &BTreeMap<String, Vec<DeltaOp>>,
) {
    let seen_rescan_gen = match journal.lock() {
        Ok(j)
            if j.needs_rescan
                && !j.watcher_registering
                && !j.watcher_dead
                && j.registration_rescan_gen == Some(j.rescan_gen) =>
        {
            j.rescan_gen
        }
        _ => return,
    };
    if !pre_snapshot_is_empty || !slot_has_git_index(mount_path) {
        return;
    }
    let Some(git_dirty) = scan_slot_dirty_paths_git(mount_path) else {
        return;
    };
    let Ok(mut j) = journal.lock() else {
        return;
    };
    for p in git_dirty.iter().chain(cur_ops_by_path.keys()) {
        j.dirty_paths.insert(p.clone());
        j.all_touched_paths.insert(p.clone());
    }
    // Events that arrived during the scan are already in the journal; a new rescan request
    // (overflow, directory move, watcher death) raced the scan, so leave it pending.
    if j.rescan_gen == seen_rescan_gen && !j.watcher_registering && !j.watcher_dead {
        j.needs_rescan = false;
    }
}

/// The paths a Slot reset (unmount) will restore to the base: the exact touched set when the
/// last save covered everything, otherwise [`resolve_unmount_changed_paths`].
#[cfg(unix)]
fn reset_paths(
    journal: &Mutex<DirtyJournal>,
    captured: bool,
    checkout: &vepo_project::MountedCheckout,
    cur_ops_by_path: &BTreeMap<String, Vec<DeltaOp>>,
) -> Option<Vec<String>> {
    let j = journal.lock().ok()?;
    if captured
        && !j.watcher_registering
        && !j.needs_rescan
        && !j.watcher_dead
        && !j.had_incomplete_scan
    {
        Some(j.all_touched_paths.iter().cloned().collect())
    } else {
        resolve_unmount_changed_paths(
            &j,
            checkout.pre_snapshot.is_empty(),
            &checkout.mount_path,
            cur_ops_by_path,
        )
    }
}

/// Move the files a Slot reset would delete and that belong to the user (gitignored `.env`,
/// local config, unsaved untracked files; not disposable build output or dependencies, see
/// `local_files::DisposableRule`) into a recovery folder. Returns the folder and the errors for
/// files that could not be moved (the caller must not reset the Slot then).
#[cfg(unix)]
#[allow(clippy::too_many_arguments)]
fn preserve_local_files_before_reset(
    repo_root: &Path,
    target: &str,
    checkout: &vepo_project::MountedCheckout,
    reset_paths: Option<&[String]>,
    cur: &Delta,
    store: &VepoStore,
    is_overlay: &dyn Fn(&str) -> bool,
    rule: &vepo_project::local_files::DisposableRule,
) -> (Option<vepo_project::local_files::Preserved>, Vec<String>) {
    let Some(paths) = reset_paths else {
        return (None, Vec::new());
    };
    let cur_view = VirtualView::for_delta(repo_root, cur, store.cas());
    let mut observation_errors = Vec::new();
    let files = rule.user_files_to_keep(&checkout.mount_path, paths, &mut |rel| {
        if should_skip_watch_path(rel) {
            return false;
        }
        // Overlays never enter the Delta. An edited overlay needs a recovery
        // copy even if the same path also exists in the Git base.
        if is_overlay(rel) {
            return match (
                native::working(&checkout.mount_path, rel),
                native::working(repo_root, rel),
            ) {
                (Ok(a), Ok(b)) => a != b,
                (Err(e), _) | (_, Err(e)) => {
                    observation_errors.push(format!("cannot inspect overlay {rel}: {e}"));
                    false
                }
            };
        }
        // Tracked at base: the reset restores it, and its edits were saved (or the caller asked
        // to discard them with `--no-capture`).
        if matches!(
            vepo_direct::read_base_file(repo_root, Some(&cur.base.git_oid), rel),
            Ok(Some(_))
        ) {
            return false;
        }
        let dst = checkout.mount_path.join(rel);
        // Saved in the Delta with these exact bytes: nothing is lost.
        !(matches!(cur_view.read_file(rel), Ok(Some(_)))
            && slot_path_matches_view(&dst, &cur_view, rel, false))
    });
    if !observation_errors.is_empty() {
        return (None, observation_errors);
    }
    // Test hook: fail every move while the file named by `VEPO_TEST_FAIL_RECOVERY_MOVE` exists.
    if std::env::var("VEPO_TEST_HOOKS").as_deref() == Ok("1")
        && std::env::var_os("VEPO_TEST_FAIL_RECOVERY_MOVE").is_some_and(|f| Path::new(&f).exists())
        && !files.is_empty()
    {
        return (
            None,
            vec!["simulated move failure (VEPO_TEST_FAIL_RECOVERY_MOVE)".into()],
        );
    }
    vepo_project::local_files::preserve_files(&checkout.mount_path, repo_root, target, &files)
}

/// Determine the exact path list to pass to `projector.unmount()`.
///
/// When a rescan is still pending (e.g., background Linux watcher registration has not
/// finished yet, or a watcher overflow/error occurred) and `skip_pre_snapshot` left
/// `checkout.pre_snapshot` empty, returning `None` would cause `unmount()` to treat every
/// file in the slot as changed and rewrite the whole tree from Git. Fall back to a
/// `git status` dirty scan instead so only genuinely modified/untracked paths are restored.
#[cfg(unix)]
fn resolve_unmount_changed_paths(
    j: &DirtyJournal,
    pre_snapshot_is_empty: bool,
    mount_path: &Path,
    cur_ops_by_path: &BTreeMap<String, Vec<DeltaOp>>,
) -> Option<Vec<String>> {
    if !j.needs_rescan && !j.watcher_registering && !j.watcher_dead && !j.had_incomplete_scan {
        return Some(j.all_touched_paths.iter().cloned().collect());
    }
    if pre_snapshot_is_empty && slot_has_git_index(mount_path) {
        if let Some(git_dirty) = scan_slot_dirty_paths_git(mount_path) {
            let mut combined = j.all_touched_paths.clone();
            for p in git_dirty {
                combined.insert(p);
            }
            for p in cur_ops_by_path.keys() {
                combined.insert(p.clone());
            }
            return Some(combined.into_iter().collect());
        }
    }
    None
}

/// Fast fallback dirty-path discovery for leased slots when FSEvents overflows and
/// `skip_pre_snapshot` was enabled.
#[cfg(unix)]
fn scan_slot_dirty_paths_git(slot_dir: &Path) -> Option<Vec<String>> {
    let out = vepo_project::slot_head::git_command()
        .arg("-C")
        .arg(slot_dir)
        .env("GIT_OPTIONAL_LOCKS", "0")
        .args(["status", "--porcelain", "-z", "--untracked-files=all"])
        .output()
        .ok()?;
    if !out.status.success() {
        return None;
    }
    let mut paths = Vec::new();
    let mut it = out.stdout.split(|&b| b == 0).peekable();
    while let Some(rec) = it.next() {
        if rec.len() < 4 {
            continue;
        }
        let xy = &rec[0..2];
        let path_bytes = &rec[3..];
        let rel = String::from_utf8_lossy(path_bytes).to_string();
        if !should_skip_watch_path(&rel) {
            paths.push(rel);
        }
        // Renames/copies emit a second NUL-terminated source path entry.
        if xy[0] == b'R' || xy[0] == b'C' || xy[1] == b'R' || xy[1] == b'C' {
            if let Some(orig) = it.next() {
                let orig_rel = String::from_utf8_lossy(orig).to_string();
                if !should_skip_watch_path(&orig_rel) {
                    paths.push(orig_rel);
                }
            }
        }
    }
    Some(paths)
}

#[cfg(not(unix))]
fn run_lease_daemon(_repo_root: &Path, _target: &str) -> Result<()> {
    bail!("leased execution requires Unix")
}

/// Run `vepo export` on the host through the lease daemon named by `VEPO_LEASE_SOCK`.
///
/// Returns `Ok(None)` when there is no usable daemon (variable unset, socket gone, older daemon
/// without the `export` op, or a daemon serving another repository) so the caller can export in
/// the current process. A daemon-side failure is returned as an error and is not retried locally.
#[cfg(unix)]
pub fn export_via_lease(
    repo_root: &Path,
    req: &crate::export::ExportReq,
    parent_op_id: Option<&str>,
) -> Result<Option<crate::export::ExportOut>> {
    use std::os::unix::net::UnixStream;
    let Some(sock) = std::env::var_os("VEPO_LEASE_SOCK").filter(|v| !v.is_empty()) else {
        return Ok(None);
    };
    let Ok(mut stream) = UnixStream::connect(&sock) else {
        return Ok(None);
    };
    // Push and PR creation can take a while; the daemon replies when they finish.
    stream.set_read_timeout(Some(Duration::from_secs(600)))?;
    let line = serde_json::to_string(&LeaseReq {
        op: "export".into(),
        export: Some(req.clone()),
        repo_root: Some(repo_root.display().to_string()),
        run_id: parent_op_id.map(str::to_string),
        events_off: req_events_off(),
        ..Default::default()
    })?;
    writeln!(stream, "{line}")?;
    stream.flush()?;
    let mut reader = BufReader::new(stream);
    let mut resp_line = String::new();
    reader.read_line(&mut resp_line)?;
    let resp: LeaseResp = serde_json::from_str(resp_line.trim())
        .with_context(|| format!("invalid lease response: {resp_line}"))?;
    if !resp.ok {
        let err = resp.error.unwrap_or_else(|| "unknown error".into());
        if err.starts_with("repo mismatch") || err.starts_with("unknown lease op") {
            return Ok(None);
        }
        bail!("{err}");
    }
    Ok(resp.export)
}

#[cfg(not(unix))]
pub fn export_via_lease(
    _repo_root: &Path,
    _req: &crate::export::ExportReq,
    _parent_op_id: Option<&str>,
) -> Result<Option<crate::export::ExportOut>> {
    Ok(None)
}

pub fn cmd_lease_checkpoint(
    repo_root: &Path,
    target: &str,
    parent_op_id: Option<&str>,
) -> Result<()> {
    let sock = lease_sock_path(repo_root, target);
    let resp = send_lease_req(
        &sock,
        &LeaseReq {
            op: "checkpoint".into(),
            capture: true,
            run_id: parent_op_id.map(str::to_string),
            events_off: req_events_off(),
            ..Default::default()
        },
    )?;
    println!(
        "Checkpointed lease `{target}` -> {} (lifted={}, artifacts_ignored={})",
        resp.delta_id
            .as_deref()
            .map(|s| &s[..s.len().min(12)])
            .unwrap_or("?"),
        resp.lifted,
        resp.artifacts_ignored
    );
    Ok(())
}

/// Lift dirty slot edits into the Delta and project any external Delta edits back into the slot.
pub fn sync_lease_resp(
    repo_root: &Path,
    target: &str,
    parent_op_id: Option<&str>,
) -> Result<LeaseResp> {
    // No fallback to `checkpoint` + bare `sync`: a refusal from `sync_all` (unsaved Slot writes,
    // overlapping edits) protects the user's files, and bare `sync` would overwrite them anyway.
    let sock = lease_sock_path(repo_root, target);
    send_lease_req(
        &sock,
        &LeaseReq {
            op: "sync_all".into(),
            capture: true,
            run_id: parent_op_id.map(str::to_string),
            events_off: req_events_off(),
            ..Default::default()
        },
    )
}

/// True when `e` means no lease daemon answers on the socket (missing or stale), as opposed to a
/// live daemon that refused the request. Only the former may fall back to another path.
pub fn is_lease_socket_unusable(e: &anyhow::Error) -> bool {
    e.chain().any(|c| {
        c.downcast_ref::<std::io::Error>().is_some_and(|io| {
            matches!(
                io.kind(),
                std::io::ErrorKind::NotFound | std::io::ErrorKind::ConnectionRefused
            )
        })
    })
}

/// Tell the user where a closing Slot's local files went (stderr).
pub fn report_preserved(delta: &str, resp: &LeaseResp) {
    if let Some(dir) = &resp.preserved_dir {
        eprintln!(
            "Kept {} local file(s) from the Slot for `{delta}` that are not part of the Delta (gitignored or not saved) in {dir}:",
            resp.preserved_paths.len()
        );
        for p in &resp.preserved_paths {
            eprintln!("  {p}");
        }
    }
}

/// End an active lease and return its final response.
pub fn end_lease_resp(
    repo_root: &Path,
    meta: &LeaseMeta,
    capture: bool,
    discard_staged: bool,
    parent_op_id: Option<&str>,
) -> Result<LeaseResp> {
    let req = LeaseReq {
        op: "end".into(),
        capture,
        discard_staged,
        run_id: parent_op_id.map(str::to_string),
        events_off: req_events_off(),
        ..Default::default()
    };
    #[cfg(unix)]
    {
        // Older daemons lack the release guard. Check their actual Slot,
        // then pin the end request to the process described by this record.
        let dir = Path::new(&meta.slot_dir);
        if dir
            .file_name()
            .is_some_and(|n| vepo_project::cache_prune::is_slot_dir_name(&n.to_string_lossy()))
        {
            vepo_project::slot_head::check_slot_index_for_release(dir, capture, discard_staged)?;
        }
        send_lease_req_on(owner::checked_stream(repo_root, &meta.delta, meta)?, &req)
    }
    #[cfg(not(unix))]
    send_lease_req(&lease_sock_path(repo_root, &meta.delta), &req)
}

/// Return all currently alive lease metadata records for `repo_root`.
pub fn list_active_leases(repo_root: &Path) -> Result<Vec<LeaseMeta>> {
    let dir = repo_root.join(".vepo").join("leases");
    if !dir.is_dir() {
        return Ok(Vec::new());
    }
    let mut out = Vec::new();
    for entry in fs::read_dir(&dir)?.flatten() {
        let p = entry.path();
        if p.extension().and_then(|s| s.to_str()) != Some("json") {
            continue;
        }
        if let Ok(raw) = fs::read_to_string(&p) {
            if let Ok(meta) = serde_json::from_str::<LeaseMeta>(&raw) {
                #[cfg(unix)]
                let alive = p == lease_meta_path(repo_root, &meta.delta)
                    && owner::ping(repo_root, &meta.delta)
                        .ok()
                        .flatten()
                        .is_some_and(|(pid, reply)| {
                            owner::matches(repo_root, &meta.delta, &meta, pid, &reply)
                        });
                #[cfg(not(unix))]
                let alive = false;
                if alive {
                    out.push(meta);
                }
            }
        }
    }
    out.sort_by(|a, b| a.delta.cmp(&b.delta));
    Ok(out)
}

/// What `vepo status` knows about a Slot's writes that no checkpoint has saved yet.
#[derive(Debug, Clone)]
pub enum SlotUnsaved {
    /// The lease answered: these paths differ from the Slot's Delta (empty = nothing pending).
    Known(Vec<String>),
    /// The lease could not say (unreachable, older daemon, watcher needs a rescan, ...).
    Unknown(String),
}

impl SlotUnsaved {
    pub fn count(&self) -> Option<usize> {
        match self {
            SlotUnsaved::Known(p) => Some(p.len()),
            SlotUnsaved::Unknown(_) => None,
        }
    }
}

/// One recorded lease and what it says about unsaved Slot writes.
#[derive(Debug, Clone)]
pub struct SlotReport {
    pub meta: LeaseMeta,
    /// False when the lease is recorded but its daemon does not answer (it crashed or was
    /// killed); the Slot directory may still hold edits no checkpoint saved.
    pub reachable: bool,
    pub unsaved: SlotUnsaved,
}

/// Every lease recorded for `repo_root` with its unsaved Slot writes, asked of the lease
/// itself (read-only). A recorded lease whose daemon does not answer is reported as
/// unreachable with unknown unsaved state, never as "nothing unsaved".
#[cfg(unix)]
pub fn slot_reports(repo_root: &Path) -> Vec<SlotReport> {
    let dir = repo_root.join(".vepo").join("leases");
    let Ok(entries) = fs::read_dir(&dir) else {
        return Vec::new();
    };
    let mut out = Vec::new();
    for entry in entries.flatten() {
        let p = entry.path();
        if p.extension().and_then(|s| s.to_str()) != Some("json") {
            continue;
        }
        let Some(meta) = fs::read_to_string(&p)
            .ok()
            .and_then(|raw| serde_json::from_str::<LeaseMeta>(&raw).ok())
        else {
            continue;
        };
        let Ok(stream) = owner::checked_stream(repo_root, &meta.delta, &meta) else {
            // A leftover record whose Slot directory is gone holds nothing to report.
            if Path::new(&meta.slot_dir).is_dir() {
                out.push(SlotReport {
                    meta,
                    reachable: false,
                    unsaved: SlotUnsaved::Unknown("lease not running".to_string()),
                });
            }
            continue;
        };
        let req = LeaseReq {
            op: "unsaved".into(),
            ..Default::default()
        };
        let unsaved = match send_lease_req_on(stream, &req) {
            Ok(LeaseResp {
                unsaved_paths: Some(paths),
                ..
            }) => SlotUnsaved::Known(paths),
            Ok(_) => SlotUnsaved::Unknown("lease did not report unsaved paths".to_string()),
            Err(e) => SlotUnsaved::Unknown(e.to_string()),
        };
        out.push(SlotReport {
            meta,
            reachable: true,
            unsaved,
        });
    }
    out.sort_by(|a, b| a.meta.delta.cmp(&b.meta.delta));
    out
}

#[cfg(not(unix))]
pub fn slot_reports(_repo_root: &Path) -> Vec<SlotReport> {
    Vec::new()
}

/// Resolve an active slot by Delta name OR by a path equal to / inside its `slot_dir`.
pub fn resolve_slot_target(repo_root: &Path, target_or_path: &str) -> Result<Option<LeaseMeta>> {
    let leases = list_active_leases(repo_root)?;
    if let Some(m) = leases.iter().find(|m| m.delta == target_or_path) {
        return Ok(Some(m.clone()));
    }
    let candidate = Path::new(target_or_path);
    let canon_cand = fs::canonicalize(candidate).unwrap_or_else(|_| candidate.to_path_buf());
    for m in leases {
        let slot_p = Path::new(&m.slot_dir);
        let canon_slot = fs::canonicalize(slot_p).unwrap_or_else(|_| slot_p.to_path_buf());
        if canon_cand == canon_slot || canon_cand.starts_with(&canon_slot) {
            return Ok(Some(m));
        }
    }
    Ok(None)
}

pub fn cmd_lease_end(
    repo_root: &Path,
    target: &str,
    no_capture: bool,
    discard_staged: bool,
    parent_op_id: Option<&str>,
) -> Result<()> {
    let meta: LeaseMeta = serde_json::from_slice(&fs::read(lease_meta_path(repo_root, target))?)?;
    if meta.delta != target {
        bail!("lease registration mismatch for `{target}`");
    }
    let resp = end_lease_resp(repo_root, &meta, !no_capture, discard_staged, parent_op_id)?;
    if !resp.ok {
        bail!(
            "lease error: {}",
            resp.error.unwrap_or_else(|| "unknown error".into())
        );
    }
    println!(
        "Released lease `{target}` (slot={}, lifted={}, artifacts_ignored={})",
        resp.slot_index, resp.lifted, resp.artifacts_ignored
    );
    report_preserved(target, &resp);
    Ok(())
}

pub fn cmd_lease_ls(repo_root: &Path) -> Result<()> {
    let leases = list_active_leases(repo_root)?;
    if leases.is_empty() {
        println!("(no active leases)");
        return Ok(());
    }
    for meta in leases {
        println!(
            "{:<20} slot={}  pid={}  {}",
            meta.delta, meta.slot_index, meta.pid, meta.slot_dir
        );
    }
    Ok(())
}

/// Fast-path execution inside an active leased slot (`vepo run` auto-reuses an active lease).
/// Returns `Ok(Some(exit_code))` if an active lease handled the command, or `Ok(None)` if no lease is active.
/// The command's writes are checkpointed into the Delta, so this is only for runs with capture on;
/// `vepo_project::lease_client::plan_capture_off_run` places the others.
#[allow(clippy::too_many_arguments)]
pub fn try_run_in_lease(
    repo_root: &Path,
    target: &str,
    command: &[String],
    _readonly: &[String],
    no_sandbox: bool,
    manifest_path: Option<&Path>,
    parent_op_id: Option<&str>,
) -> Result<Option<i32>> {
    let sock = lease_sock_path(repo_root, target);
    if !sock.exists() {
        return Ok(None);
    }
    let t_total = Instant::now();
    let run_op_id = vepo_core::events::new_op_id();
    let t_sync = Instant::now();
    // `sync_all` saves pending Slot writes before applying a moved ref (bare `sync` would
    // overwrite them), and refuses rather than lose them.
    let sync_resp = match send_lease_req(
        &sock,
        &LeaseReq {
            op: "sync_all".into(),
            capture: true,
            run_id: parent_op_id.map(str::to_string),
            events_off: req_events_off(),
            ..Default::default()
        },
    ) {
        Ok(r) => r,
        // Only a stale socket should fall back to a fresh projection.
        // A live daemon can refuse sync to protect unsaved work.
        Err(e) if is_lease_socket_unusable(&e) => return Ok(None),
        Err(e) => return Err(e),
    };
    let mount_us = t_sync.elapsed().as_micros() as u64;
    let mount_ms = (mount_us / 1000) as u128;
    let slot_dir = PathBuf::from(sync_resp.slot_dir.context("lease missing slot_dir")?);
    let delta_id = sync_resp.delta_id.unwrap_or_default();
    let base_oid = sync_resp.base_oid.unwrap_or_default();
    let compose_project = sync_resp.compose_project.unwrap_or_default();
    let port_offset = sync_resp.slot_index * 100;
    let disable_sandbox = no_sandbox || sync_resp.sandbox_off;

    let mut cmd = {
        #[cfg(target_os = "macos")]
        {
            if disable_sandbox {
                let mut c = Command::new(&command[0]);
                c.args(&command[1..]);
                c
            } else {
                let profile = match sync_resp.seatbelt_profile {
                    Some(p) => p,
                    None => {
                        let cfg = VepoConfig::load(repo_root);
                        vepo_project::build_macos_seatbelt_profile(
                            repo_root,
                            &slot_dir,
                            &cfg.readonly_paths,
                            false,
                        )?
                    }
                };
                let mut c = Command::new(&command[0]);
                c.args(&command[1..]);
                vepo_project::apply_macos_seatbelt_pre_exec(&mut c, profile)?;
                c
            }
        }
        #[cfg(target_os = "linux")]
        {
            let mut paths = VepoConfig::load(repo_root).readonly_paths;
            paths.extend_from_slice(_readonly);
            vepo_project::linux_overlay::directory_command(&command[0], &command[1..], &paths)?
        }
        #[cfg(not(any(target_os = "macos", target_os = "linux")))]
        {
            let _ = disable_sandbox;
            let mut c = Command::new(&command[0]);
            c.args(&command[1..]);
            c
        }
    };

    cmd.current_dir(&slot_dir)
        .env("VEPO_LEASE", "1")
        .env("VEPO_DELTA", target)
        .env("VEPO_DELTA_ID", &delta_id)
        .env("VEPO_BASE_OID", &base_oid)
        .env("VEPO_SLOT", sync_resp.slot_index.to_string())
        .env("VEPO_PORT_OFFSET", port_offset.to_string())
        .env("COMPOSE_PROJECT_NAME", &compose_project)
        .env("pnpm_config_verify_deps_before_run", "false");
    if !disable_sandbox {
        cmd.env("VEPO_IN_SANDBOX", "1");
    }
    for (k, v) in &sync_resp.services {
        cmd.env(k, v);
    }
    if let Some(mp) = manifest_path {
        let mf = serde_json::json!({
            "repo_root": repo_root.display().to_string(),
            "delta_name": target,
            "delta_id": delta_id,
            "base_oid": base_oid,
            "slot_index": sync_resp.slot_index,
            "mount_path": slot_dir.display().to_string(),
            "port_offset": port_offset,
            "compose_project": compose_project,
            "services": sync_resp.services,
            "leased": true,
        });
        if let Some(p) = mp.parent() {
            let _ = fs::create_dir_all(p);
        }
        let _ = fs::write(mp, serde_json::to_string_pretty(&mf)?);
        cmd.env("VEPO_MANIFEST", mp);
    }

    let t_exec = Instant::now();
    let status = cmd
        .stdin(Stdio::inherit())
        .stdout(Stdio::inherit())
        .stderr(Stdio::inherit())
        .status()?;
    let exec_us = t_exec.elapsed().as_micros() as u64;
    let exec_ms = (exec_us / 1000) as u128;
    #[cfg(unix)]
    let exit_code = {
        use std::os::unix::process::ExitStatusExt;
        status
            .code()
            .or_else(|| status.signal().map(|s| 128 + s))
            .unwrap_or(-1)
    };
    #[cfg(not(unix))]
    let exit_code = status.code().unwrap_or(-1);

    let cp_res = send_lease_req(
        &sock,
        &LeaseReq {
            op: "checkpoint".into(),
            capture: true,
            run_id: Some(run_op_id.clone()),
            events_off: req_events_off(),
            ..Default::default()
        },
    )
    .map(|cp| (cp.lifted, cp.artifacts_ignored));
    let total_us = t_total.elapsed().as_micros() as u64;
    vepo_core::events::record_run(
        Some(repo_root),
        &run_op_id,
        parent_op_id,
        total_us,
        exec_us,
        mount_us,
        vepo_core::events::RunWarmth::Warm,
        true,
        true,
        vepo_core::events::ExitClass::from_exit_code(exit_code),
    );
    let (lifted, ignored) = cp_res?;

    eprintln!(
        "[vepo] lease=slot-{} mount={}ms exec={}ms exit={} lifted={} artifacts_ignored={}",
        sync_resp.slot_index, mount_ms, exec_ms, exit_code, lifted, ignored
    );
    Ok(Some(exit_code))
}

fn format_rel_to_cwd(path: &str, cwd_rel: &str) -> String {
    if cwd_rel.is_empty() {
        return path.to_string();
    }
    let prefix = format!("{cwd_rel}/");
    path.strip_prefix(&prefix).unwrap_or(path).to_string()
}

fn is_hidden_rel_path(path: &str) -> bool {
    path.split('/').any(|seg| seg.starts_with('.'))
}

fn handle_lease_rg_query(
    repo_root: &Path,
    slot_dir: &Path,
    delta: &Delta,
    cas: &vepo_core::CasStore,
    classifier: &SplitPlaneClassifier,
    dirty_paths: &BTreeSet<String>,
    q: &crate::rg_shim::RgQuery,
) -> LeaseResp {
    // If `.gitignore` itself has uncheckpointed edits in the slot, fall back to real `rg`
    // so live ignore-rule changes are honored with 100% fidelity.
    if dirty_paths
        .iter()
        .any(|p| p == ".gitignore" || p.ends_with("/.gitignore"))
    {
        return LeaseResp {
            ok: true,
            rg_fallback: true,
            ..Default::default()
        };
    }

    let view = VirtualView::for_delta(repo_root, delta, cas);
    let mut eff_filters = q.paths.clone();
    if eff_filters.is_empty() && !q.cwd_rel.is_empty() {
        eff_filters.push(q.cwd_rel.clone());
    }

    if q.files_list {
        let glob_arg = if q.globs.len() == 1 {
            Some(q.globs[0].as_str())
        } else {
            None
        };
        if q.globs.len() > 1 {
            return LeaseResp {
                ok: true,
                rg_fallback: true,
                ..Default::default()
            };
        }
        let prefix = if eff_filters.len() == 1 {
            Some(eff_filters[0].as_str())
        } else {
            None
        };
        let Ok(res) = view.find_files(glob_arg, None, prefix, 0) else {
            return LeaseResp {
                ok: true,
                rg_fallback: true,
                ..Default::default()
            };
        };
        let mut paths: BTreeSet<String> = BTreeSet::new();
        for (p, _) in res.files {
            if is_hidden_rel_path(&p) {
                continue;
            }
            if eff_filters.len() > 1
                && !eff_filters
                    .iter()
                    .any(|f| p == *f || p.starts_with(&format!("{f}/")))
            {
                continue;
            }
            paths.insert(p);
        }

        if !dirty_paths.is_empty() {
            for raw in dirty_paths {
                let Ok(clean) = validate_rel_path(raw) else {
                    continue;
                };
                let full = slot_dir.join(&clean);
                match fs::metadata(&full) {
                    Ok(meta) if meta.is_file() => {
                        if is_hidden_rel_path(&clean) {
                            continue;
                        }
                        if !eff_filters.is_empty()
                            && !eff_filters
                                .iter()
                                .any(|f| clean == *f || clean.starts_with(&format!("{f}/")))
                        {
                            continue;
                        }
                        if !q.globs.is_empty() && !vepo_direct::path_matches_globs(&clean, &q.globs)
                        {
                            continue;
                        }
                        if !paths.contains(&clean) && classifier.is_artifact(&clean, false) {
                            continue;
                        }
                        paths.insert(clean);
                    }
                    Ok(_) => {
                        // Existing directory or non-regular file: ignore.
                    }
                    Err(_) => {
                        // Deleted file or directory: remove from the live listing.
                        paths.remove(&clean);
                        let dir_prefix = format!("{clean}/");
                        paths.retain(|p| !p.starts_with(&dir_prefix));
                    }
                }
            }
        }

        let mut out = String::new();
        let count = paths.len();
        for p in paths {
            out.push_str(&format_rel_to_cwd(&p, &q.cwd_rel));
            out.push('\n');
        }
        return LeaseResp {
            ok: true,
            rg_stdout: Some(out),
            rg_exit: Some(if count > 0 { 0 } else { 1 }),
            ..Default::default()
        };
    }

    let opts = vepo_direct::GrepOptions {
        ignore_case: q.ignore_case,
        fixed_strings: q.fixed_strings,
        word_regexp: q.word_regexp,
        context_before: q.context_before,
        context_after: q.context_after,
        files_only: q.files_with_matches,
        count_only: q.count_only,
        max_matches: 0,
        max_per_file: q.max_count,
        path_filters: eff_filters,
        globs: q.globs.clone(),
    };

    let Ok(mut hits) = view.grep_with_options(&q.pattern, &opts) else {
        return LeaseResp {
            ok: true,
            rg_fallback: true,
            ..Default::default()
        };
    };

    if !dirty_paths.is_empty() {
        let mut dirty_clean: BTreeSet<String> = BTreeSet::new();
        let mut deleted_prefixes: Vec<String> = Vec::new();
        for raw in dirty_paths {
            if let Ok(clean) = validate_rel_path(raw) {
                if !slot_dir.join(&clean).exists() {
                    deleted_prefixes.push(format!("{clean}/"));
                }
                dirty_clean.insert(clean);
            }
        }
        hits.retain(|h| {
            !dirty_clean.contains(&h.path)
                && !deleted_prefixes.iter().any(|pref| h.path.starts_with(pref))
        });

        let Ok(compiled) = vepo_direct::CompiledGrep::new(&q.pattern, &opts) else {
            return LeaseResp {
                ok: true,
                rg_fallback: true,
                ..Default::default()
            };
        };

        for clean in &dirty_clean {
            let full = slot_dir.join(clean);
            let Ok(meta) = fs::metadata(&full) else {
                continue;
            };
            if !meta.is_file() {
                continue;
            }
            if is_hidden_rel_path(clean) && !q.paths.iter().any(|p| p == clean) {
                continue;
            }
            if !compiled.matches_path(clean) {
                continue;
            }
            if classifier.is_artifact(clean, false) {
                let is_tracked = delta.ops.iter().any(|o| o.path == *clean)
                    || view.read_file(clean).ok().flatten().is_some();
                if !is_tracked {
                    continue;
                }
            }
            let Ok(bytes) = fs::read(&full) else {
                continue;
            };
            if let Some(hit) = compiled.scan_bytes(clean, &bytes, &opts) {
                hits.push(hit);
            }
        }
        hits.sort_by(|a, b| a.path.cmp(&b.path));
    }

    let single_explicit_file =
        q.paths.len() == 1 && !q.paths[0].is_empty() && slot_dir.join(&q.paths[0]).is_file();
    let show_filename = q.with_filename.unwrap_or(!single_explicit_file);

    let mut out = String::new();
    let mut matched_any = false;
    let mut emitted_groups = 0usize;

    for hit in hits {
        if is_hidden_rel_path(&hit.path) && !q.paths.iter().any(|p| p == &hit.path) {
            continue;
        }
        matched_any = true;
        let disp = format_rel_to_cwd(&hit.path, &q.cwd_rel);
        if q.files_with_matches {
            out.push_str(&disp);
            out.push('\n');
            continue;
        }
        if q.count_only {
            if show_filename {
                out.push_str(&format!("{disp}:{}\n", hit.match_count));
            } else {
                out.push_str(&format!("{}\n", hit.match_count));
            }
            continue;
        }
        let mut prev_line_num: Option<usize> = None;
        for line in hit.lines {
            if (q.context_before > 0 || q.context_after > 0)
                && (prev_line_num.is_some_and(|p| line.line_number > p + 1)
                    || (prev_line_num.is_none() && emitted_groups > 0))
            {
                out.push_str("--\n");
            }
            let sep = if line.is_match { ':' } else { '-' };
            if show_filename {
                if q.line_number {
                    out.push_str(&format!(
                        "{disp}{sep}{}{sep}{}\n",
                        line.line_number, line.text
                    ));
                } else {
                    out.push_str(&format!("{disp}{sep}{}\n", line.text));
                }
            } else if q.line_number {
                out.push_str(&format!("{}{sep}{}\n", line.line_number, line.text));
            } else {
                out.push_str(&format!("{}\n", line.text));
            }
            prev_line_num = Some(line.line_number);
        }
        emitted_groups += 1;
    }

    LeaseResp {
        ok: true,
        rg_stdout: Some(out),
        rg_exit: Some(if matched_any { 0 } else { 1 }),
        ..Default::default()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn lease_req_omits_optional_metrics_fields_and_is_ignored_by_old_daemon() {
        let minimal = LeaseReq {
            op: "checkpoint".into(),
            capture: true,
            ..Default::default()
        };
        let raw_min = serde_json::to_string(&minimal).unwrap();
        assert!(!raw_min.contains("run_id"));
        assert!(!raw_min.contains("events_off"));

        let with_meta = LeaseReq {
            op: "checkpoint".into(),
            capture: true,
            run_id: Some("0123456789abcdef".into()),
            events_off: Some(true),
            ..Default::default()
        };
        let raw_meta = serde_json::to_string(&with_meta).unwrap();
        assert!(raw_meta.contains("\"run_id\":\"0123456789abcdef\""));
        assert!(raw_meta.contains("\"events_off\":true"));

        #[derive(Deserialize)]
        struct OldDaemonReq {
            op: String,
            #[serde(default)]
            capture: bool,
        }
        let parsed: OldDaemonReq = serde_json::from_str(&raw_meta).unwrap();
        assert_eq!(parsed.op, "checkpoint");
        assert!(parsed.capture);
    }

    #[test]
    fn watcher_ignores_every_slot_marker_vepo_writes() {
        // Every marker `mac_skeleton` writes into a Slot root (and excludes from its own
        // source snapshot). A captured marker is lifted into the Delta and deleted on release.
        for marker in vepo_core::SLOT_MARKER_FILES {
            assert!(should_skip_watch_path(marker), "{marker} is not ignored");
        }
        assert!(
            !should_skip_watch_path(".vepo-slot-notes"),
            "user file .vepo-slot-notes must not be ignored by watcher"
        );
    }

    #[cfg(unix)]
    #[test]
    fn watcher_dead_forces_rescan_and_blocks_unchecked_unmount_fast_path() {
        let tmp = tempfile::TempDir::new().unwrap();
        let j = DirtyJournal {
            dirty_paths: BTreeSet::new(),
            all_touched_paths: ["a.txt".to_string()].into_iter().collect(),
            needs_rescan: true,
            rescan_gen: 3,
            had_incomplete_scan: true,
            watcher_registering: false,
            watcher_dead: true,
            registration_rescan_gen: None,
        };
        // Even with `needs_rescan == false` simulated, `watcher_dead` must prevent
        // `resolve_unmount_changed_paths` from returning the unchecked `all_touched_paths` set.
        let mut j_cleared_rescan = DirtyJournal {
            dirty_paths: BTreeSet::new(),
            all_touched_paths: ["a.txt".to_string()].into_iter().collect(),
            needs_rescan: false,
            rescan_gen: 3,
            had_incomplete_scan: false,
            watcher_registering: false,
            watcher_dead: true,
            registration_rescan_gen: None,
        };
        let ops = BTreeMap::new();
        assert!(
            resolve_unmount_changed_paths(&j, false, tmp.path(), &ops).is_none(),
            "dead watcher without git fallback must not trust all_touched_paths"
        );
        assert!(
            resolve_unmount_changed_paths(&j_cleared_rescan, false, tmp.path(), &ops).is_none(),
            "watcher_dead alone must prevent unchecked unmount fast path"
        );
        // Simulate checkpoint clear condition: must NOT clear `needs_rescan` when `watcher_dead`.
        j_cleared_rescan.needs_rescan = true;
        let seen_gen = j_cleared_rescan.rescan_gen;
        if j_cleared_rescan.rescan_gen == seen_gen
            && !j_cleared_rescan.watcher_registering
            && !j_cleared_rescan.watcher_dead
        {
            j_cleared_rescan.needs_rescan = false;
        }
        assert!(
            j_cleared_rescan.needs_rescan,
            "checkpoint must not clear needs_rescan when watcher_dead is true"
        );
    }

    #[cfg(unix)]
    #[test]
    fn registration_rescan_is_settled_by_git_scan_but_other_rescans_stay_pending() {
        let tmp = tempfile::TempDir::new().unwrap();
        let slot = tmp.path();
        let git = |args: &[&str]| {
            let ok = Command::new("git")
                .arg("-C")
                .arg(slot)
                .args(args)
                .output()
                .unwrap()
                .status
                .success();
            assert!(ok, "git {args:?} failed");
        };
        fs::write(slot.join("clean.txt"), "clean\n").unwrap();
        fs::write(slot.join("edited.txt"), "before\n").unwrap();
        git(&["init", "-q", "-b", "main"]);
        git(&["add", "."]);
        git(&[
            "-c",
            "user.email=t@example.invalid",
            "-c",
            "user.name=t",
            "commit",
            "-q",
            "-m",
            "base",
        ]);
        // Written while the watcher was still registering, so no event recorded them.
        fs::write(slot.join("edited.txt"), "after\n").unwrap();
        fs::write(slot.join("created.txt"), "new\n").unwrap();

        let journal_after_registration = |registration_gen: Option<u64>| {
            Mutex::new(DirtyJournal {
                dirty_paths: BTreeSet::new(),
                all_touched_paths: BTreeSet::new(),
                needs_rescan: true,
                rescan_gen: 2,
                had_incomplete_scan: false,
                watcher_registering: false,
                watcher_dead: false,
                registration_rescan_gen: registration_gen,
            })
        };
        let delta_ops: BTreeMap<String, Vec<DeltaOp>> =
            [("from_delta.txt".to_string(), Vec::new())]
                .into_iter()
                .collect();

        let settled = journal_after_registration(Some(2));
        reconcile_pending_rescan(&settled, true, slot, &delta_ops);
        let j = settled.lock().unwrap();
        assert!(!j.needs_rescan, "registration rescan must be settled");
        let dirty: Vec<&str> = j.dirty_paths.iter().map(String::as_str).collect();
        assert_eq!(dirty, ["created.txt", "edited.txt", "from_delta.txt"]);
        assert_eq!(j.all_touched_paths, j.dirty_paths);
        drop(j);

        // A later overflow / directory move bumped the generation: keep falling back.
        let overflowed = journal_after_registration(Some(1));
        reconcile_pending_rescan(&overflowed, true, slot, &delta_ops);
        let j = overflowed.lock().unwrap();
        assert!(j.needs_rescan && j.dirty_paths.is_empty());
        drop(j);

        // Without a usable git scan the rescan stays pending.
        let snapshot_slot = journal_after_registration(Some(2));
        reconcile_pending_rescan(&snapshot_slot, false, slot, &delta_ops);
        assert!(snapshot_slot.lock().unwrap().needs_rescan);
    }

    #[test]
    fn unsaved_refusal_advice_matches_what_a_checkpoint_can_save() {
        let refusal = |paths: &[&str], ignored: &[&str], excluded: &[&str]| {
            UnsavedSlotWrites {
                target: "w".into(),
                paths: paths.iter().map(|p| p.to_string()).collect(),
                ignored: ignored.iter().map(|p| p.to_string()).collect(),
                excluded: excluded.iter().map(|p| p.to_string()).collect(),
                slot_dir: PathBuf::from("/slot"),
            }
            .to_string()
        };
        let saveable = refusal(&["b.txt"], &[], &[]);
        assert!(saveable.ends_with(
            ": b.txt (slot edits preserved at /slot; checkpoint or resolve them before syncing)"
        ));
        let ignored = refusal(&[], &[".env"], &[]);
        assert!(ignored.contains(": .env (slot edits preserved at /slot; they are ignored"));
        assert!(ignored.contains("un-ignore them and reopen the Slot"));
        assert!(!ignored.contains("checkpoint or resolve"));
        let excluded = refusal(&[], &[], &["node_modules/pkg/a.js"]);
        assert!(excluded.contains("excluded from checkpoints; move or delete them before syncing"));
        assert!(!excluded.contains("un-ignore"));
        assert!(!excluded.contains("checkpoint or resolve"));
        let mixed = refusal(&["b.txt"], &[".env"], &["target/out.bin"]);
        assert!(mixed.contains(": b.txt, .env, target/out.bin (slot edits preserved at /slot; "));
        assert!(mixed.contains("checkpoint or resolve b.txt before syncing; .env are ignored"));
        assert!(mixed.contains("un-ignore them and reopen the Slot before syncing; target/out.bin are excluded from checkpoints; move or delete them before syncing)"));
    }

    #[cfg(unix)]
    #[test]
    fn slot_path_matches_view_and_git_filemode_agree() {
        use std::os::unix::fs::PermissionsExt;
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path();
        let git = |args: &[&str]| {
            let st = Command::new("git")
                .arg("-C")
                .arg(repo)
                .args(args)
                .status()
                .unwrap();
            assert!(st.success(), "git {args:?}");
        };
        git(&["init", "-q"]);
        git(&["config", "user.email", "t@t.dev"]);
        git(&["config", "user.name", "Test"]);
        fs::write(repo.join("script.sh"), "echo hi\n").unwrap();
        git(&["add", "script.sh"]);
        git(&["commit", "-q", "-m", "init"]);

        // Default on Unix: core.fileMode is true.
        assert!(git_respects_file_mode(repo));
        git(&["config", "core.fileMode", "false"]);
        assert!(!git_respects_file_mode(repo));

        let dst = repo.join("script.sh");
        let before = native::working(repo, "script.sh").unwrap();
        fs::set_permissions(&dst, fs::Permissions::from_mode(0o755)).unwrap();
        let after = native::working(repo, "script.sh").unwrap();
        assert_ne!(installed(before, after, true), after);
        assert_eq!(installed(before, after, false), after);
    }

    static SYNC_TIMEOUT_ENV_LOCK: Mutex<()> = Mutex::new(());

    struct EnvGuard {
        key: &'static str,
        prev: Option<std::ffi::OsString>,
    }

    impl EnvGuard {
        fn set(key: &'static str, val: Option<&str>) -> Self {
            let prev = std::env::var_os(key);
            match val {
                Some(v) => std::env::set_var(key, v),
                None => std::env::remove_var(key),
            }
            Self { key, prev }
        }
    }

    impl Drop for EnvGuard {
        fn drop(&mut self) {
            if let Some(v) = &self.prev {
                std::env::set_var(self.key, v);
            } else {
                std::env::remove_var(self.key);
            }
        }
    }

    #[test]
    fn lease_read_timeout_uses_longer_default_for_sync_ops_and_env_override() {
        let _lock = SYNC_TIMEOUT_ENV_LOCK.lock().unwrap();
        {
            let _unset = EnvGuard::set(LEASE_SYNC_TIMEOUT_ENV, None);
            assert_eq!(lease_read_timeout("sync_all"), Duration::from_secs(120));
            assert_eq!(lease_read_timeout("checkpoint"), Duration::from_secs(120));
            assert_eq!(lease_read_timeout("end"), Duration::from_secs(120));
            assert_eq!(lease_read_timeout("ping"), Duration::from_secs(30));
            assert_eq!(lease_read_timeout("rg"), Duration::from_secs(30));
        }
        {
            let _override = EnvGuard::set(LEASE_SYNC_TIMEOUT_ENV, Some("5"));
            assert_eq!(lease_read_timeout("sync_all"), Duration::from_secs(5));
            assert_eq!(lease_read_timeout("checkpoint"), Duration::from_secs(5));
            assert_eq!(lease_read_timeout("end"), Duration::from_secs(5));
            assert_eq!(lease_read_timeout("ping"), Duration::from_secs(30));
        }
    }

    #[cfg(unix)]
    #[test]
    fn sync_all_timeout_explains_daemon_may_still_complete_and_socket_stays_usable() {
        use std::os::unix::net::UnixListener;

        let _lock = SYNC_TIMEOUT_ENV_LOCK.lock().unwrap();
        let _env_guard = EnvGuard::set(LEASE_SYNC_TIMEOUT_ENV, Some("1"));

        let tmp = tempfile::Builder::new()
            .prefix("vl-to-")
            .tempdir_in("/tmp")
            .unwrap();
        let sock_path = tmp.path().join("lease.sock");
        let listener = UnixListener::bind(&sock_path).unwrap();

        let server = std::thread::spawn(move || {
            let (stream, _) = listener.accept().unwrap();
            let mut reader = BufReader::new(stream.try_clone().unwrap());
            let mut req_line = String::new();
            let _ = reader.read_line(&mut req_line);
            std::thread::sleep(Duration::from_millis(2200));
            let mut writer = stream;
            let _ = writeln!(writer, "{{\"ok\":true}}");
        });

        let err = send_lease_req(
            &sock_path,
            &LeaseReq {
                op: "sync_all".into(),
                capture: true,
                ..Default::default()
            },
        )
        .expect_err("sync_all should time out after VEPO_LEASE_SYNC_TIMEOUT_SECS");

        let msg = err.to_string();
        assert!(
            msg.contains("sync_all") && msg.contains("timed out"),
            "unexpected timeout message: {msg}"
        );
        assert!(
            msg.contains("may still be completing"),
            "timeout message must state daemon may still be completing sync: {msg}"
        );
        assert!(
            msg.contains("vepo slot ls") && msg.contains("vepo slot sync"),
            "timeout message must tell user how to observe result: {msg}"
        );
        assert!(
            !is_lease_socket_unusable(&err),
            "timeout must not mark lease socket unusable"
        );

        server.join().unwrap();
    }

    /// The Slot's own Git use is recorded whether `.git` is a directory or a gitdir file.
    #[test]
    fn slot_git_record_and_index_follow_a_gitdir_file() {
        let tmp = tempfile::TempDir::new().unwrap();
        let slot = tmp.path().join("slot");
        let git_dir = tmp.path().join("gitdir");
        fs::create_dir_all(&slot).unwrap();
        let git = |args: &[&str]| {
            let out = Command::new("git")
                .arg("-C")
                .arg(&slot)
                .args(["-c", "user.name=t", "-c", "user.email=t@t"])
                .args(args)
                .env("GIT_CONFIG_GLOBAL", "/dev/null")
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "{}",
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8_lossy(&out.stdout).trim().to_string()
        };
        git(&[
            "init",
            "-q",
            "-b",
            "main",
            "--separate-git-dir",
            git_dir.to_str().unwrap(),
        ]);
        assert!(slot.join(".git").is_file());
        fs::write(slot.join("a.txt"), "1\n").unwrap();
        git(&["add", "."]);
        git(&["commit", "-qm", "base"]);
        let base = git(&["rev-parse", "HEAD"]);
        fs::write(slot.join("b.txt"), "2\n").unwrap();
        git(&["add", "b.txt"]);
        git(&["commit", "-qm", "Add b"]);
        assert!(slot_has_git_index(&slot));
        let (commits, added) = read_slot_git_record(&slot, &base);
        assert_eq!(commits.len(), 1);
        assert_eq!(commits[0].message, "Add b");
        assert_eq!(added, vec!["b.txt".to_string()]);
    }
}

//! User Primary Workspace (`vepo switch`) and workspace lifecycle management (`vepo workspace`).
//! Implements §3.3 & §9 #1 of `docs/INTERFACE_SPEC.md`.
//!
//! A switch is a reconciliation of one directory from "line P plus whatever the user changed on
//! disk" to "line T". It runs in two phases so that a refusal never leaves anything half done:
//!
//! 1. **Plan** (no writes): read the outgoing line's unsaved work from disk (tracked edits,
//!    deletions and every untracked, non-ignored file), build the Delta it will be saved as, and
//!    compute, for every path either line or either base can affect, what the directory holds now
//!    and what the target view needs. Anything vepo cannot attribute to the outgoing line (for
//!    example a Git-ignored file where the target has a file) makes the switch refuse here.
//! 2. **Commit**: save the outgoing work into the outgoing line only (compare-and-swap on its ref),
//!    rewrite the planned paths, move the workspace's private HEAD and index to the target's base,
//!    then check that the directory equals the target view. A mismatch fails loudly and
//!    quarantines the workspace; it never returns success.
//!
//! The plan / apply / verify split is the piece that would move into the shared reconciliation
//! planner: `plan_projection` is its "desired vs observed" diff, `apply_projection` its single
//! write path, and `verify_projection` its equality check.

use anyhow::{bail, Context, Result};
use std::collections::{BTreeMap, BTreeSet};
use std::fs::{self, OpenOptions};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Instant;
use vepo_core::{
    compose_deltas_with_lca, Delta, DeltaId, DeltaOp, DiskAccounting, ExecutionMeta,
    ExecutionPhasesMs, Provenance, SwitchResult, VepoConfig, VepoStore, WorkerTier, WorkspaceClass,
    WorkspaceInfo, WorkspaceState, SCHEMA_VERSION,
};
use vepo_direct::VirtualView;
use vepo_project::reconcile::{Decision, Entry, PathState};

pub const PRIMARY_WORKSPACE_ID: &str = "user-primary";
const META_FILE: &str = ".vepo-slot-meta";

/// Path to the managed User Primary Workspace (`<repo>/.vepo/workspaces/primary`).
pub fn primary_workspace_path(repo_root: &Path) -> PathBuf {
    repo_root.join(".vepo").join("workspaces").join("primary")
}

fn primary_lock_path(repo_root: &Path) -> PathBuf {
    repo_root
        .join(".vepo")
        .join("workspaces")
        .join("primary.lock")
}

/// Journal of a switch or recover in progress: written (with the workspace record set to
/// `quarantined_dirty`) before anything is saved or written, removed when the directory has been
/// verified. If it exists, a transition was interrupted.
fn transition_journal_path(repo_root: &Path) -> PathBuf {
    repo_root
        .join(".vepo")
        .join("workspaces")
        .join("primary.transition.json")
}

/// Remove the interrupted-transition journal (after the workspace was recovered or purged).
pub fn clear_transition_journal(repo_root: &Path) {
    let _ = fs::remove_file(transition_journal_path(repo_root));
}

fn interrupted_transition_note(repo_root: &Path) -> String {
    let Ok(raw) = fs::read_to_string(transition_journal_path(repo_root)) else {
        return String::new();
    };
    let Ok(v) = serde_json::from_str::<serde_json::Value>(&raw) else {
        return " (an earlier switch was interrupted)".to_string();
    };
    let name = |k: &str| v.get(k).and_then(|x| x.as_str()).unwrap_or("?").to_string();
    format!(
        " (a switch from `{}` to `{}` was interrupted after the outgoing work was saved into `{}`; the directory may hold a mix of both)",
        name("source"),
        name("target"),
        name("saved_into")
    )
}

fn write_durably(path: &Path, bytes: &[u8]) -> Result<()> {
    use std::io::Write;
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)?;
    }
    let tmp = path.with_extension("tmp");
    {
        let mut f = fs::File::create(&tmp)?;
        f.write_all(bytes)?;
        f.sync_all()?;
    }
    fs::rename(&tmp, path)?;
    Ok(())
}

/// When `path` is inside a User Primary Workspace, the host repository that owns it.
///
/// The workspace is a linked Git worktree, so plain upward discovery stops at the workspace's own
/// `.git` file and finds no vepo store there. The workspace's `.vepo-slot-meta` names its
/// repository; it is trusted only when that repository's primary workspace path is this directory
/// and the repository has a vepo store.
pub fn host_repo_for_primary_workspace(path: &Path) -> Option<PathBuf> {
    let start = fs::canonicalize(path).unwrap_or_else(|_| path.to_path_buf());
    for anc in start.ancestors() {
        let meta = anc.join(META_FILE);
        if !meta.is_file() {
            continue;
        }
        let raw = fs::read_to_string(&meta).ok()?;
        let v: serde_json::Value = serde_json::from_str(&raw).ok()?;
        if v.get("class").and_then(|c| c.as_str()) != Some("user_primary") {
            return None;
        }
        let root = PathBuf::from(v.get("repo_root")?.as_str()?);
        let expected = fs::canonicalize(primary_workspace_path(&root)).ok()?;
        if expected == anc && root.join(".vepo").join("vepo.db").is_file() {
            return Some(root);
        }
        return None;
    }
    None
}

/// Check if a PID is still alive on Unix.
pub fn pid_is_alive(pid: u32) -> bool {
    #[cfg(unix)]
    {
        if pid == 0 {
            return false;
        }
        let rc = unsafe { libc::kill(pid as libc::pid_t, 0) };
        if rc == 0 {
            return true;
        }
        std::io::Error::last_os_error().raw_os_error() == Some(libc::EPERM)
    }
    #[cfg(not(unix))]
    {
        let _ = pid;
        true
    }
}

/// Reclassify workspaces from what is true now (§9 #1):
/// - an `active` workspace whose `owner_pid` is dead becomes `crashed_dirty`;
/// - a User Primary Workspace record that names an owner process was written by an older
///   `vepo switch` (which recorded its own, short-lived pid) and becomes `crashed_dirty`: its
///   directory may hold another line's edits (see [`needs_recovery`]);
/// - otherwise the User Primary Workspace has no owning process (the person is its owner).
///   Between switches it is `idle_clean` when it holds no unsaved work and `active` with
///   `pending_writes` when it does, so it is never reported clean while holding edits.
///
/// A reclassification is written back only under the workspace lock and only if the record
/// still has the binding and state it was computed from, so a `list` or `stop` racing a
/// `switch` can never write an old binding back. While a switch holds the lock, the stored
/// record is reported unchanged.
pub fn refresh_workspace_states(repo_root: &Path, store: &VepoStore) -> Result<Vec<WorkspaceInfo>> {
    let mut list = store.list_workspaces()?;
    for ws in &mut list {
        let orig = ws.clone();
        if ws.class == WorkspaceClass::UserPrimary && ws.owner_pid.is_some() {
            if ws.state != WorkspaceState::QuarantinedDirty {
                ws.state = WorkspaceState::CrashedDirty;
            }
            ws.reuse_eligible = false;
            ws.pending_writes = true;
        } else if ws.state == WorkspaceState::Active {
            if let Some(pid) = ws.owner_pid {
                if !pid_is_alive(pid) {
                    ws.state = WorkspaceState::CrashedDirty;
                    ws.reuse_eligible = false;
                    ws.pending_writes = true;
                }
            }
        }
        if ws.class == WorkspaceClass::UserPrimary
            && ws.owner_pid.is_none()
            && matches!(ws.state, WorkspaceState::Active | WorkspaceState::IdleClean)
        {
            let dirty = primary_has_unsaved_work(repo_root, store, ws).unwrap_or(true);
            ws.state = if dirty {
                WorkspaceState::Active
            } else {
                WorkspaceState::IdleClean
            };
            ws.pending_writes = dirty;
        }
        if (orig.state, orig.pending_writes) == (ws.state, ws.pending_writes) {
            continue;
        }
        let _lock = if ws.class == WorkspaceClass::UserPrimary {
            match acquire_nonblocking_lock(&primary_lock_path(repo_root)) {
                Ok(l) => Some(l),
                Err(_) => {
                    // A switch or recover is running: report what is stored.
                    *ws = orig;
                    continue;
                }
            }
        } else {
            None
        };
        match store.get_workspace(&ws.workspace_id)? {
            Some(cur) if same_record_identity(&cur, &orig) => {
                store.upsert_workspace(ws)?;
            }
            Some(cur) => *ws = cur,
            None => *ws = orig,
        }
    }
    Ok(list)
}

/// True when two records describe the same binding in the same state (the fields a
/// reclassification is computed from).
fn same_record_identity(a: &WorkspaceInfo, b: &WorkspaceInfo) -> bool {
    a.state == b.state
        && a.bound_ref == b.bound_ref
        && a.bound_delta_id == b.bound_delta_id
        && a.owner_pid == b.owner_pid
        && a.pending_writes == b.pending_writes
        && a.last_used_at == b.last_used_at
}

/// A workspace whose directory may hold work vepo cannot attribute to its recorded line:
/// quarantined (capture conflict, interrupted or failed switch), crashed, or a User Primary
/// Workspace record written by an older `vepo switch` (those recorded the switch process as
/// owner and never reset the previous line's files, so the directory can hold another line's
/// edits). Only `vepo workspace recover <id> --as <new-ref>` (or purge) may proceed.
pub fn needs_recovery(ws: &WorkspaceInfo) -> bool {
    matches!(
        ws.state,
        WorkspaceState::QuarantinedDirty | WorkspaceState::CrashedDirty
    ) || (ws.class == WorkspaceClass::UserPrimary && ws.owner_pid.is_some())
}

fn primary_has_unsaved_work(
    repo_root: &Path,
    store: &VepoStore,
    ws: &WorkspaceInfo,
) -> Result<bool> {
    let ws_dir = PathBuf::from(&ws.path);
    if !ws_dir.join(".git").exists() {
        return Ok(false);
    }
    let Some(did) = ws.bound_delta_id.as_ref() else {
        return Ok(!git_dirty_paths(&ws_dir)?.is_empty());
    };
    let delta = store.get_delta(&vepo_core::HashId(did.clone()))?;
    if check_workspace_staged_or_commits(&ws_dir, &delta.base.git_oid).is_some() {
        return Ok(true);
    }
    let view = VirtualView::for_delta(repo_root, &delta, store.cas());
    let head = git_head(&ws_dir)?;
    let (ops, _) = collect_dirty_disk_ops(repo_root, &ws_dir, &delta, &view, &head, store, false)?;
    Ok(!ops.is_empty())
}

/// Check for staged-only Git index diffs (`git diff --cached`) or uncaptured private commits
/// ahead of `base_oid` (`git rev-list --count <base_oid>..HEAD`) inside a workspace (§3.3, §9 #1).
pub fn check_workspace_staged_or_commits(ws_dir: &Path, base_oid: &str) -> Option<String> {
    if !ws_dir.join(".git").exists() {
        return None;
    }
    if let Ok(out) = Command::new("git")
        .arg("-C")
        .arg(ws_dir)
        .args(["diff", "--cached", "--name-only"])
        .output()
    {
        if out.status.success() {
            let staged = String::from_utf8_lossy(&out.stdout);
            let files: Vec<&str> = staged.lines().filter(|l| !l.trim().is_empty()).collect();
            if !files.is_empty() {
                return Some(format!(
                    "staged-only Git index changes present in: {} (unstage them with `git -C {} reset`, then retry)",
                    files.into_iter().take(5).collect::<Vec<_>>().join(", "),
                    ws_dir.display()
                ));
            }
        }
    }
    if !base_oid.is_empty() {
        if let Ok(out) = Command::new("git")
            .arg("-C")
            .arg(ws_dir)
            .args(["rev-list", "--count", &format!("{base_oid}..HEAD")])
            .output()
        {
            if out.status.success() {
                let count: usize = String::from_utf8_lossy(&out.stdout)
                    .trim()
                    .parse()
                    .unwrap_or(0);
                if count > 0 {
                    return Some(format!(
                        "{count} uncaptured private commit(s) ahead of base {base_oid} (fold them into the working tree with `git -C {} reset --soft {base_oid} && git -C {} reset`, then retry)",
                        ws_dir.display(),
                        ws_dir.display()
                    ));
                }
            }
        }
    }
    None
}

fn acquire_nonblocking_lock(lock_path: &Path) -> Result<fs::File> {
    if let Some(p) = lock_path.parent() {
        fs::create_dir_all(p)?;
    }
    let file = OpenOptions::new()
        .create(true)
        .read(true)
        .write(true)
        .truncate(false)
        .open(lock_path)?;
    #[cfg(unix)]
    {
        use std::os::unix::io::AsRawFd;
        let rc = unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) };
        if rc != 0 {
            bail!("LOCK_BUSY: User Primary Workspace is locked by another vepo operation");
        }
    }
    Ok(file)
}

// ---------------------------------------------------------------------------------------------
// Disk and view entries
// ---------------------------------------------------------------------------------------------

/// What one path holds on disk.
#[derive(Debug, Clone, PartialEq, Eq)]
enum DiskEntry {
    Missing,
    Dir,
    File { bytes: Vec<u8>, exec: bool },
    Symlink(Vec<u8>),
}

// A Git link is a leaf. Its target never contributes descendants to this view.
fn blocked_parent(root: &Path, rel: &str) -> Result<bool> {
    for (i, _) in rel.match_indices('/') {
        match fs::symlink_metadata(root.join(&rel[..i])) {
            Ok(m) if !m.is_dir() => return Ok(true),
            Ok(_) => (),
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => break,
            Err(e) => return Err(e.into()),
        }
    }
    Ok(false)
}

fn read_disk_entry(root: &Path, rel: &str) -> Result<DiskEntry> {
    if blocked_parent(root, rel)? {
        return Ok(DiskEntry::Missing);
    }
    let full = &root.join(rel);
    let meta = match fs::symlink_metadata(full) {
        Ok(m) => m,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(DiskEntry::Missing),
        // A parent component is a file (ENOTDIR): the path itself does not exist.
        Err(e) if e.raw_os_error() == Some(20) => return Ok(DiskEntry::Missing),
        Err(e) => return Err(e).with_context(|| format!("reading {}", full.display())),
    };
    if meta.file_type().is_symlink() {
        let target = fs::read_link(full)?;
        return Ok(DiskEntry::Symlink(
            target.as_os_str().as_encoded_bytes().to_vec(),
        ));
    }
    if meta.is_dir() {
        return Ok(DiskEntry::Dir);
    }
    #[cfg(unix)]
    let exec = {
        use std::os::unix::fs::PermissionsExt;
        meta.permissions().mode() & 0o111 != 0
    };
    #[cfg(not(unix))]
    let exec = false;
    Ok(DiskEntry::File {
        bytes: fs::read(full)?,
        exec,
    })
}

/// Fingerprint of what a path holds, used to detect changes between planning and writing.
/// A directory and a missing path are the same ("no file here"), as in [`Want::matches`].
type Observed = BTreeMap<String, Entry>;

fn fingerprint(d: &DiskEntry) -> Entry {
    match d {
        DiskEntry::Missing | DiskEntry::Dir => Entry::Absent,
        DiskEntry::File { bytes, exec } => Entry::file(bytes, *exec),
        DiskEntry::Symlink(t) => Entry::link(t),
    }
}

/// What one path should hold in a line's view.
#[derive(Debug, Clone, PartialEq, Eq)]
struct Want {
    content: Option<(Vec<u8>, bool)>,
    symlink: bool,
}

impl Want {
    fn entry(&self) -> Entry {
        match &self.content {
            None => Entry::Absent,
            Some((bytes, _)) if self.symlink => Entry::link(bytes),
            Some((bytes, exec)) => Entry::file(bytes, *exec),
        }
    }

    fn matches(&self, disk: &DiskEntry) -> bool {
        self.entry() == fingerprint(disk)
    }
}

/// Paths a Delta's ops can change, including rename sources.
fn delta_paths(delta: &Delta) -> BTreeSet<String> {
    let mut out = BTreeSet::new();
    for op in &delta.ops {
        out.insert(op.path.clone());
        if let vepo_core::OpKind::RenameFile { from } = &op.op {
            out.insert(from.clone());
        }
    }
    out
}

/// Git tree modes for `paths` at `oid` (only paths that exist in that tree are returned).
fn tree_modes(
    repo_root: &Path,
    oid: &str,
    paths: &BTreeSet<String>,
) -> Result<BTreeMap<String, String>> {
    let mut out = BTreeMap::new();
    let list: Vec<&String> = paths.iter().collect();
    for chunk in list.chunks(500) {
        let mut cmd = Command::new("git");
        cmd.arg("-C")
            .arg(repo_root)
            .args(["ls-tree", "-z", "--full-tree", oid, "--"]);
        for p in chunk {
            cmd.arg(p.as_str());
        }
        let o = cmd.output().context("git ls-tree")?;
        if !o.status.success() {
            bail!(
                "git ls-tree {oid} failed: {}",
                String::from_utf8_lossy(&o.stderr)
            );
        }
        for rec in o.stdout.split(|b| *b == 0).filter(|r| !r.is_empty()) {
            let s = String::from_utf8_lossy(rec);
            if let Some((meta, path)) = s.split_once('\t') {
                if let Some(mode) = meta.split(' ').next() {
                    out.insert(path.to_string(), mode.to_string());
                }
            }
        }
    }
    Ok(out)
}

/// What every path in `paths` should hold in `view` (whose base is `base_oid`).
fn wants_for(
    repo_root: &Path,
    view: &VirtualView<'_>,
    delta: &Delta,
    base_oid: &str,
    paths: &BTreeSet<String>,
) -> Result<BTreeMap<String, Want>> {
    let touched = delta_paths(delta);
    let untouched: BTreeSet<String> = paths.difference(&touched).cloned().collect();
    let modes = tree_modes(repo_root, base_oid, &untouched)?;
    let mut out = BTreeMap::new();
    for p in paths {
        let mode = modes.get(p).map(String::as_str);
        if mode == Some("160000") {
            bail!("UNSUPPORTED: `{p}` is a Git submodule; `vepo switch` cannot project submodules (use a Slot: `vepo slot create <ref>`)");
        }
        let symlink = if touched.contains(p) {
            view.projected_link(p)?.is_some()
        } else {
            mode == Some("120000")
        };
        let content = view
            .read_file(p)
            .with_context(|| format!("reading `{p}` from the target view"))?;
        out.insert(p.clone(), Want { content, symlink });
    }
    Ok(out)
}

// ---------------------------------------------------------------------------------------------
// Git helpers (workspace-local)
// ---------------------------------------------------------------------------------------------

fn git_out(dir: &Path, args: &[&str]) -> Result<Vec<u8>> {
    let o = Command::new("git")
        .arg("-C")
        .arg(dir)
        .args(args)
        .output()
        .with_context(|| format!("running git {}", args.join(" ")))?;
    if !o.status.success() {
        bail!(
            "git {} failed in {}: {}",
            args.join(" "),
            dir.display(),
            String::from_utf8_lossy(&o.stderr).trim()
        );
    }
    Ok(o.stdout)
}

fn git_head(ws_dir: &Path) -> Result<String> {
    Ok(
        String::from_utf8_lossy(&git_out(ws_dir, &["rev-parse", "HEAD"])?)
            .trim()
            .to_string(),
    )
}

fn is_internal_path(p: &str) -> bool {
    vepo_core::is_slot_marker_path(p) || p == ".vepo" || p.starts_with(".vepo/")
}

/// Every path Git reports as different from HEAD (index or working tree), including every
/// untracked, non-ignored file individually (`-uall`, so new directories are listed file by file).
fn git_dirty_paths(ws_dir: &Path) -> Result<BTreeSet<String>> {
    let out = git_out(
        ws_dir,
        &[
            "status",
            "--porcelain=v1",
            "-z",
            "--untracked-files=all",
            "--no-renames",
        ],
    )?;
    let mut set = BTreeSet::new();
    for entry in out.split(|b| *b == 0) {
        if entry.len() > 3 {
            let p = String::from_utf8_lossy(&entry[3..]).to_string();
            if !is_internal_path(&p) {
                set.insert(p);
            }
        }
    }
    Ok(set)
}

fn git_diff_names(repo_root: &Path, a: &str, b: &str) -> Result<BTreeSet<String>> {
    if a == b {
        return Ok(BTreeSet::new());
    }
    let out = git_out(
        repo_root,
        &[
            "diff",
            "--name-only",
            "-z",
            "--no-renames",
            "--no-ext-diff",
            a,
            b,
        ],
    )?;
    Ok(out
        .split(|b| *b == 0)
        .filter(|e| !e.is_empty())
        .map(|e| String::from_utf8_lossy(e).to_string())
        .collect())
}

/// Exclude the workspace marker from Git status (§1.1). Linked worktrees share `info/exclude`
/// with the repository they belong to, so the pattern is written there, anchored at the root.
fn ensure_marker_excluded(ws_dir: &Path) -> Result<()> {
    let raw = git_out(ws_dir, &["rev-parse", "--git-path", "info/exclude"])?;
    let rel = PathBuf::from(String::from_utf8_lossy(&raw).trim());
    let path = if rel.is_absolute() {
        rel
    } else {
        ws_dir.join(rel)
    };
    let pattern = format!("/{META_FILE}");
    let existing = fs::read_to_string(&path).unwrap_or_default();
    if existing.lines().any(|l| l.trim() == pattern) {
        return Ok(());
    }
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)?;
    }
    let mut body = existing;
    if !body.is_empty() && !body.ends_with('\n') {
        body.push('\n');
    }
    body.push_str(&pattern);
    body.push('\n');
    fs::write(&path, body).with_context(|| format!("writing {}", path.display()))?;
    Ok(())
}

// ---------------------------------------------------------------------------------------------
// Capture (outgoing line)
// ---------------------------------------------------------------------------------------------

/// Unsaved work on disk relative to `prev_view`, as ops, plus the set of paths inspected.
///
/// The inspected set is the outgoing line's own paths, every path Git reports dirty (tracked
/// edits, deletions, untracked non-ignored files) and, if HEAD is not the line's base (workspaces
/// created by older versions never moved HEAD), every path that differs between the two.
fn collect_dirty_disk_ops(
    repo_root: &Path,
    ws_dir: &Path,
    prev_delta: &Delta,
    prev_view: &VirtualView<'_>,
    head: &str,
    store: &VepoStore,
    store_blobs: bool,
) -> Result<(Vec<DeltaOp>, Observed)> {
    let mut dirty_paths = delta_paths(prev_delta);
    dirty_paths.extend(git_dirty_paths(ws_dir)?);
    dirty_paths.extend(git_diff_names(repo_root, head, &prev_delta.base.git_oid)?);
    dirty_paths.retain(|p| !is_internal_path(p));

    let wants = wants_for(
        repo_root,
        prev_view,
        prev_delta,
        &prev_delta.base.git_oid,
        &dirty_paths,
    )?;
    let mut ops = Vec::new();
    let mut observed = Observed::new();
    for (rel, want) in &wants {
        let disk = read_disk_entry(ws_dir, rel)?;
        observed.insert(rel.clone(), fingerprint(&disk));
        if want.matches(&disk) {
            continue;
        }
        let op = match disk {
            DiskEntry::File { bytes, exec } => {
                let blob = if store_blobs {
                    store.put_blob(&bytes)?
                } else {
                    vepo_core::HashId::from_bytes(&bytes)
                };
                vepo_core::OpKind::PutBlob {
                    blob,
                    executable: exec,
                    base_hash: None,
                }
            }
            DiskEntry::Symlink(t) => vepo_core::OpKind::PutSymlink {
                target: String::from_utf8(t)
                    .with_context(|| format!("cannot save non-UTF-8 link at {rel}. Move the link itself outside the workspace, then retry recovery with `workspace recover user-primary --as <new-name>`. Keep the original link until you verify the recovered files"))?,
            },
            DiskEntry::Missing | DiskEntry::Dir => vepo_core::OpKind::DeleteFile,
        };
        ops.push(DeltaOp {
            path: rel.clone(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".to_string(),
            op,
        });
    }
    Ok((ops, observed))
}

/// The outgoing line's Delta after capture: its earlier ops on paths that did not change on disk
/// are kept; paths that changed on disk get the disk content.
fn captured_delta(prev_delta: &Delta, disk_ops: &[DeltaOp], message: &str) -> Delta {
    let captured: BTreeSet<&str> = disk_ops.iter().map(|o| o.path.as_str()).collect();
    let mut ops: Vec<DeltaOp> = prev_delta
        .ops
        .iter()
        .filter(|o| !captured.contains(o.path.as_str()))
        .cloned()
        .collect();
    ops.extend(disk_ops.iter().cloned());
    Delta::new(
        vec![prev_delta.id.clone()],
        prev_delta.base.clone(),
        ops,
        prev_delta.conflicts.clone(),
        Provenance::new("human", message),
    )
}

/// How the captured work is saved into its ref.
enum SaveMode {
    /// The ref still points at the Delta the workspace was projected from.
    Cas(DeltaId),
    /// The ref advanced concurrently; `delta` is a clean 3-way merge of both.
    Merged(DeltaId),
    /// The ref does not exist yet.
    Create,
}

struct SavePlan {
    ref_name: String,
    delta: Delta,
    mode: SaveMode,
}

/// Plan saving `disk_ops` (taken against `prev_delta`) into `save_target`.
/// Returns `Err` with `CONFLICT` (after quarantining) when the concurrent advance conflicts.
#[allow(clippy::too_many_arguments)]
fn plan_save(
    store: &VepoStore,
    ws_dir: &Path,
    prev_ws: &WorkspaceInfo,
    prev_delta: &Delta,
    disk_ops: &[DeltaOp],
    save_target: &str,
    allow_create: bool,
    message: &str,
) -> Result<SavePlan> {
    let disk_delta = captured_delta(prev_delta, disk_ops, message);
    match store.get_ref_id(save_target)? {
        Some(cur) if cur == prev_delta.id => Ok(SavePlan {
            ref_name: save_target.to_string(),
            delta: disk_delta,
            mode: SaveMode::Cas(cur),
        }),
        Some(_) if allow_create => bail!(
            "REF_EXISTS: `{save_target}` already exists; saving the workspace into it would mix lines of work. Choose a new ref name"
        ),
        Some(cur) => {
            if !descends_from(store, &cur, &prev_delta.id)? {
                bail!(
                    "REF_REPLACED: `{save_target}` no longer descends from the Delta the workspace was projected from (it was dropped and re-created, reset or rewritten), so the workspace's unsaved work cannot be attributed to it. Nothing was changed. Save the work with `vepo workspace recover {} --as <new-ref>`",
                    prev_ws.workspace_id
                );
            }
            let cur_delta = store.get_delta(&cur)?;
            if cur_delta.base.git_oid != prev_delta.base.git_oid {
                // The line was rebased since the workspace was projected. Composing merges ops
                // only, so saving would put the line back on the old base (undoing the rebase)
                // and turn upstream changes into the line's own edits.
                let mut q = prev_ws.clone();
                q.state = WorkspaceState::QuarantinedDirty;
                q.pending_writes = true;
                q.reuse_eligible = false;
                q.owner_pid = None;
                let _ = store.upsert_workspace(&q);
                bail!(
                    "BASE_CHANGED: `{save_target}` was rebased (base {} -> {}) while the workspace held unsaved work projected on the old base; saving it would undo the rebase. Nothing was changed on disk and the workspace is quarantined at {}. Save the work with `vepo workspace recover {} --as <new-ref>`",
                    short_oid(&prev_delta.base.git_oid),
                    short_oid(&cur_delta.base.git_oid),
                    ws_dir.display(),
                    prev_ws.workspace_id
                );
            }
            let composed = compose_deltas_with_lca(&[&cur_delta, &disk_delta], Some(prev_delta));
            if !composed.is_clean() {
                let mut q = prev_ws.clone();
                q.state = WorkspaceState::QuarantinedDirty;
                q.pending_writes = true;
                q.reuse_eligible = false;
                q.owner_pid = None;
                let _ = store.upsert_workspace(&q);
                bail!("CONFLICT: 3-way capture conflict while saving the workspace into `{save_target}` (it changed since the workspace was projected); nothing was changed on disk and the workspace is quarantined at {}. Recover it with `vepo workspace recover {} --as <new-ref>`", ws_dir.display(), prev_ws.workspace_id);
            }
            let merged = Delta::new(
                vec![cur_delta.id.clone(), disk_delta.id.clone()],
                prev_delta.base.clone(),
                composed.ops,
                vec![],
                Provenance::new("human", format!("3-way {message}")),
            );
            Ok(SavePlan {
                ref_name: save_target.to_string(),
                delta: merged,
                mode: SaveMode::Merged(cur),
            })
        }
        None if allow_create => Ok(SavePlan {
            ref_name: save_target.to_string(),
            delta: disk_delta,
            mode: SaveMode::Create,
        }),
        None => bail!(
            "REF_MISSING: `{save_target}` was dropped while the workspace held unsaved work for it. Nothing was changed. Save the work with `vepo workspace recover {} --as <new-ref>`",
            prev_ws.workspace_id
        ),
    }
}

fn short_oid(oid: &str) -> &str {
    &oid[..oid.len().min(12)]
}

/// True when `ancestor` is `id` or reachable from it through Delta parents.
fn descends_from(store: &VepoStore, id: &DeltaId, ancestor: &DeltaId) -> Result<bool> {
    let mut seen: BTreeSet<String> = BTreeSet::new();
    let mut queue = std::collections::VecDeque::from([id.clone()]);
    while let Some(cur) = queue.pop_front() {
        if &cur == ancestor {
            return Ok(true);
        }
        if !seen.insert(cur.0.clone()) || seen.len() > 100_000 {
            continue;
        }
        if let Ok(d) = store.get_delta(&cur) {
            queue.extend(d.parents.iter().cloned());
        }
    }
    Ok(false)
}

fn commit_save(store: &VepoStore, plan: &SavePlan) -> Result<()> {
    match &plan.mode {
        SaveMode::Cas(old) | SaveMode::Merged(old) => {
            store
                .put_delta_and_cas_ref(&plan.delta, &plan.ref_name, old)
                .with_context(|| {
                    format!(
                        "saving the workspace into `{}` (it moved during the switch; nothing on disk was changed, retry)",
                        plan.ref_name
                    )
                })?;
        }
        SaveMode::Create => {
            if store.get_ref_id(&plan.ref_name)?.is_some() {
                bail!(
                    "REF_EXISTS: `{}` was created during the switch; nothing on disk was changed, retry",
                    plan.ref_name
                );
            }
            store.put_delta_and_set_ref(&plan.delta, &plan.ref_name)?;
        }
    }
    Ok(())
}

// ---------------------------------------------------------------------------------------------
// Projection (incoming line): plan, apply, verify
// ---------------------------------------------------------------------------------------------

struct ProjectionPlan {
    /// Every path the projection may change, with what it must hold afterwards.
    wants: BTreeMap<String, Want>,
    /// What each of those paths held when it was saved or checked; apply refuses to touch a
    /// path that changed since (an editor writing during the switch).
    observed: Observed,
    /// Only these leaves require a write. Verification still covers every path.
    updates: BTreeSet<String>,
}

/// Compute what to write so the directory shows `dest` and refuse if that would touch anything
/// vepo cannot attribute to the outgoing line.
///
/// `known` maps each path whose current disk content is accounted for (the outgoing line's paths
/// and every path Git reports dirty, all of which are saved before anything is written). Every
/// other path the projection touches must currently equal the outgoing view `prev_wants`;
/// otherwise it is a Git-ignored or otherwise invisible file and the switch refuses.
#[allow(clippy::too_many_arguments)]
fn plan_projection(
    repo_root: &Path,
    ws_dir: &Path,
    store: &VepoStore,
    dest: &Delta,
    head: &str,
    known: &Observed,
    prev: Option<(&Delta, &VirtualView<'_>)>,
    dest_name: &str,
) -> Result<ProjectionPlan> {
    let dest_view = VirtualView::for_delta(repo_root, dest, store.cas());
    let mut observed: Observed = known.clone();
    let mut paths: BTreeSet<String> = known.keys().cloned().collect();
    paths.extend(delta_paths(dest));
    paths.extend(git_diff_names(repo_root, head, &dest.base.git_oid)?);
    paths.retain(|p| !is_internal_path(p));
    let wants = wants_for(repo_root, &dest_view, dest, &dest.base.git_oid, &paths)?;

    // Paths whose current content nobody accounts for must equal what the outgoing view says.
    let unknown: BTreeSet<String> = paths
        .iter()
        .filter(|p| !known.contains_key(*p))
        .cloned()
        .collect();
    let prev_wants = match prev {
        Some((d, v)) => wants_for(repo_root, v, d, &d.base.git_oid, &unknown)?,
        None => {
            let empty = Delta::new(
                vec![],
                vepo_core::BaseRef {
                    repo_root: repo_root.display().to_string(),
                    git_oid: head.to_string(),
                },
                vec![],
                vec![],
                Provenance::new("vepo", "workspace head"),
            );
            let v = VirtualView::for_delta(repo_root, &empty, store.cas());
            wants_for(repo_root, &v, &empty, head, &unknown)?
        }
    };
    let mut unattributed = Vec::new();
    let mut updates = BTreeSet::new();
    for (p, want) in &wants {
        // Saved work belongs to the outgoing line. Its exact observed entry
        // becomes the expected baseline for this switch. Other entries must
        // still match one of the two views.
        let (previous, working) = if let Some(&saved) = known.get(p) {
            (saved, saved)
        } else {
            let disk = fingerprint(&read_disk_entry(ws_dir, p)?);
            observed.insert(p.clone(), disk);
            (prev_wants[p].entry(), disk)
        };
        match PathState::managed(previous, working, want.entry()).decide() {
            Ok(Decision::Replace(_)) => {
                updates.insert(p.clone());
            }
            Ok(Decision::Current) => (),
            // The directory changes ownership here. Preserving an unknown
            // local exception in the next line would make the switch untrue.
            Ok(Decision::Preserve) | Err(_) => unattributed.push(p.clone()),
        }
    }

    // A file the target needs where a directory, or a file under a path that must become a
    // directory, can only be replaced if everything in the way is going to be removed.
    let removals: BTreeSet<&String> = wants
        .iter()
        .filter(|(_, w)| w.content.is_none())
        .map(|(p, _)| p)
        .collect();
    for (p, w) in &wants {
        if w.content.is_none() {
            continue;
        }
        let full = ws_dir.join(p);
        if !blocked_parent(ws_dir, p)?
            && fs::symlink_metadata(&full).is_ok_and(|m| m.is_dir() && !m.file_type().is_symlink())
        {
            for f in walk_files(&full)? {
                let rel = f
                    .strip_prefix(ws_dir)
                    .unwrap_or(&f)
                    .to_string_lossy()
                    .to_string();
                if !removals.contains(&rel) {
                    unattributed.push(rel);
                }
            }
        }
        for (i, _) in p.match_indices('/') {
            let rel = &p[..i];
            if fs::symlink_metadata(ws_dir.join(rel)).is_ok_and(|m| !m.is_dir()) {
                if !removals.iter().any(|r| r.as_str() == rel) {
                    unattributed.push(rel.to_owned());
                }
                break;
            }
        }
    }
    if !unattributed.is_empty() {
        unattributed.sort();
        unattributed.dedup();
        bail!(
            "UNATTRIBUTED_FILES: switching to `{dest_name}` would overwrite or delete {} path(s) in {} that vepo cannot attribute to the current line (Git-ignored or otherwise not saved): {}. Nothing was saved or changed. Move or delete them, or add them to the line with `vepo edit`, then retry",
            unattributed.len(),
            ws_dir.display(),
            unattributed.iter().take(10).cloned().collect::<Vec<_>>().join(", ")
        );
    }
    Ok(ProjectionPlan {
        wants,
        observed,
        updates,
    })
}

fn walk_files(dir: &Path) -> Result<Vec<PathBuf>> {
    let mut out = Vec::new();
    let mut stack = vec![dir.to_path_buf()];
    while let Some(d) = stack.pop() {
        for e in fs::read_dir(&d)? {
            let e = e?;
            let ft = e.file_type()?;
            if ft.is_dir() {
                stack.push(e.path());
            } else {
                out.push(e.path());
            }
        }
    }
    Ok(out)
}

/// Write a file while guaranteeing strictly monotonic `mtime` if bytes changed,
/// and preserving `mtime` verbatim if bytes are identical (§3.3 & §9 #3).
fn write_file_monotonic(dst: &Path, bytes: &[u8], executable: bool) -> Result<bool> {
    let is_regular = fs::symlink_metadata(dst).is_ok_and(|m| m.file_type().is_file());
    let unchanged = is_regular
        && fs::read(dst)
            .map(|existing| existing == bytes)
            .unwrap_or(false);
    if !unchanged {
        let prev_mtime = fs::metadata(dst).ok().and_then(|m| m.modified().ok());
        if fs::symlink_metadata(dst).is_ok() {
            fs::remove_file(dst).with_context(|| format!("replacing {}", dst.display()))?;
        }
        if let Some(parent) = dst.parent() {
            fs::create_dir_all(parent)?;
        }
        fs::write(dst, bytes).with_context(|| format!("writing {}", dst.display()))?;
        if let Some(prev) = prev_mtime {
            if let Ok(cur) = fs::metadata(dst).and_then(|m| m.modified()) {
                if cur <= prev {
                    if let Ok(f) = OpenOptions::new().write(true).open(dst) {
                        let _ = f.set_modified(prev + std::time::Duration::from_millis(1));
                    }
                }
            }
        }
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let cur_exec = fs::metadata(dst)
            .map(|m| m.permissions().mode() & 0o111 != 0)
            .unwrap_or(false);
        if cur_exec != executable {
            let mode = if executable { 0o755 } else { 0o644 };
            fs::set_permissions(dst, fs::Permissions::from_mode(mode))?;
            return Ok(true);
        }
    }
    #[cfg(not(unix))]
    let _ = executable;
    Ok(!unchanged)
}

#[cfg(unix)]
fn write_symlink(dst: &Path, target: &[u8]) -> Result<bool> {
    if let Ok(cur) = fs::read_link(dst) {
        if cur.as_os_str().as_encoded_bytes() == target {
            return Ok(false);
        }
    }
    if fs::symlink_metadata(dst).is_ok() {
        fs::remove_file(dst)?;
    }
    if let Some(parent) = dst.parent() {
        fs::create_dir_all(parent)?;
    }
    use std::os::unix::ffi::OsStrExt;
    std::os::unix::fs::symlink(std::ffi::OsStr::from_bytes(target), dst)?;
    Ok(true)
}

#[cfg(not(unix))]
fn write_symlink(dst: &Path, target: &[u8]) -> Result<bool> {
    write_file_monotonic(dst, target, false)
}

/// Remove now-empty directories from `start` upward, stopping at `root`.
fn prune_empty_dirs(root: &Path, start: Option<&Path>) {
    let mut cur = start.map(Path::to_path_buf);
    while let Some(d) = cur {
        if d == root || !d.starts_with(root) {
            break;
        }
        if fs::remove_dir(&d).is_err() {
            break;
        }
        cur = d.parent().map(Path::to_path_buf);
    }
}

/// Remove a directory tree that holds only directories; fails (removing nothing more) on a file.
fn remove_empty_dir_tree(dir: &Path) -> Result<()> {
    for e in fs::read_dir(dir)? {
        let e = e?;
        if !e.file_type()?.is_dir() {
            bail!("{} is not empty", dir.display());
        }
        remove_empty_dir_tree(&e.path())?;
    }
    fs::remove_dir(dir).with_context(|| format!("removing {}", dir.display()))
}

/// `VEPO_TEST_ABORT_SWITCH_AFTER_WRITES=<n>`: exit the process just before the `n+1`th write of
/// a projection, as if it were killed. Honoured only in debug builds (tests).
fn test_abort_after_writes() -> Option<usize> {
    if !cfg!(debug_assertions) {
        return None;
    }
    std::env::var("VEPO_TEST_ABORT_SWITCH_AFTER_WRITES")
        .ok()
        .and_then(|v| v.parse().ok())
}

/// Apply a projection plan, then point the workspace's private HEAD and index at `base_oid`.
fn apply_projection(ws_dir: &Path, plan: &ProjectionPlan, base_oid: &str) -> Result<usize> {
    let mut changed = 0usize;
    let abort_after = test_abort_after_writes();
    let before_write = |rel: &str, disk: &DiskEntry, changed: usize| -> Result<()> {
        if plan.observed.get(rel) != Some(&fingerprint(disk)) {
            bail!(
                "CHANGED_DURING_SWITCH: `{rel}` in {} changed while the switch was running (an editor or another program wrote it); it was not overwritten",
                ws_dir.display()
            );
        }
        if abort_after == Some(changed) {
            // Test hook (debug builds only): behave as if the process were killed here.
            std::process::exit(86);
        }
        Ok(())
    };
    // Removals first, so a file can replace a directory and vice versa.
    for rel in &plan.updates {
        let want = &plan.wants[rel];
        if want.content.is_some() {
            continue;
        }
        let full = ws_dir.join(rel);
        let disk = read_disk_entry(ws_dir, rel)?;
        match disk {
            DiskEntry::File { .. } | DiskEntry::Symlink(_) => {
                before_write(rel, &disk, changed)?;
                fs::remove_file(&full).with_context(|| format!("removing {}", full.display()))?;
                prune_empty_dirs(ws_dir, full.parent());
                changed += 1;
            }
            DiskEntry::Missing | DiskEntry::Dir => {}
        }
    }
    for rel in &plan.updates {
        let want = &plan.wants[rel];
        let Some((bytes, exec)) = &want.content else {
            continue;
        };
        let full = ws_dir.join(rel);
        let disk = read_disk_entry(ws_dir, rel)?;
        if want.matches(&disk) {
            continue;
        }
        before_write(rel, &disk, changed)?;
        if blocked_parent(ws_dir, rel)? {
            bail!("cannot write through a non-directory ancestor of {rel}");
        }
        if fs::symlink_metadata(&full).is_ok_and(|m| m.is_dir() && !m.file_type().is_symlink()) {
            // Planning proved every file under it was removed above; only empty dirs can remain.
            remove_empty_dir_tree(&full)?;
        }
        let wrote = if want.symlink {
            write_symlink(&full, bytes)?
        } else {
            write_file_monotonic(&full, bytes, *exec)?
        };
        if wrote {
            changed += 1;
        }
    }
    // Private HEAD and index follow the target's base; the working tree keeps the Delta's view.
    git_out(ws_dir, &["reset", "-q", "--mixed", base_oid])?;
    Ok(changed)
}

/// Check that the workspace equals `dest`'s view: HEAD is its base, the index has no staged
/// changes, every path Git reports dirty equals the view, and every path the plan touched does.
fn verify_projection(
    repo_root: &Path,
    ws_dir: &Path,
    store: &VepoStore,
    dest: &Delta,
    plan: &ProjectionPlan,
) -> Result<()> {
    let mut problems = Vec::new();
    let head = git_head(ws_dir)?;
    if head != dest.base.git_oid {
        problems.push(format!("HEAD is {head}, expected {}", dest.base.git_oid));
    }
    let staged = git_out(ws_dir, &["diff", "--cached", "--name-only"])?;
    if !staged.is_empty() {
        problems.push(format!(
            "index differs from HEAD: {}",
            String::from_utf8_lossy(&staged).trim()
        ));
    }
    let dest_view = VirtualView::for_delta(repo_root, dest, store.cas());
    let mut check: BTreeSet<String> = git_dirty_paths(ws_dir)?;
    check.extend(plan.wants.keys().cloned());
    let missing: BTreeSet<String> = check
        .iter()
        .filter(|p| !plan.wants.contains_key(*p))
        .cloned()
        .collect();
    let extra = wants_for(repo_root, &dest_view, dest, &dest.base.git_oid, &missing)?;
    for p in &check {
        let want = plan
            .wants
            .get(p)
            .or_else(|| extra.get(p))
            .expect("want computed");
        let disk = read_disk_entry(ws_dir, p)?;
        if !want.matches(&disk) {
            problems.push(format!("`{p}` does not match the target view"));
        }
    }
    if !problems.is_empty() {
        bail!(
            "SWITCH_VERIFY_FAILED: workspace {} does not equal the target view after switching: {}",
            ws_dir.display(),
            problems.into_iter().take(10).collect::<Vec<_>>().join("; ")
        );
    }
    Ok(())
}

fn write_meta(
    repo_root: &Path,
    ws_dir: &Path,
    dest_name: &str,
    dest: &Delta,
    detached: bool,
) -> Result<()> {
    let meta = serde_json::json!({
        "repo_root": repo_root.display().to_string(),
        "workspace_id": PRIMARY_WORKSPACE_ID,
        "class": "user_primary",
        "delta": dest_name,
        "delta_id": dest.id.as_str(),
        "base_oid": dest.base.git_oid,
        "detached": detached,
    });
    fs::write(ws_dir.join(META_FILE), serde_json::to_string_pretty(&meta)?)?;
    ensure_marker_excluded(ws_dir)
}

fn workspace_record(
    repo_root: &Path,
    ws_dir: &Path,
    bound_ref: Option<String>,
    delta: &Delta,
    state: WorkspaceState,
    readiness: WorkerTier,
) -> WorkspaceInfo {
    let cfg = VepoConfig::load(repo_root);
    let deps_fp = cfg.compute_deps_fingerprint(&std::collections::BTreeMap::new());
    WorkspaceInfo {
        workspace_id: PRIMARY_WORKSPACE_ID.to_string(),
        class: WorkspaceClass::UserPrimary,
        state,
        path: ws_dir.display().to_string(),
        bound_ref,
        bound_delta_id: Some(delta.id.0.clone()),
        // The person owns this workspace, not the short-lived `vepo switch` process; recording
        // that process made every workspace look crashed as soon as `switch` exited.
        owner_pid: None,
        deps_fingerprint: Some(deps_fp),
        readiness,
        last_used_at: chrono::Utc::now().to_rfc3339(),
        idle_sec: 0,
        pending_writes: state != WorkspaceState::IdleClean,
        reuse_eligible: false,
        rss_mb: 0,
        disk: DiskAccounting {
            logical_mb: 0.0,
            physical_mb: 0.0,
            shared_mb: 0.0,
            unknown: true,
        },
    }
}

// ---------------------------------------------------------------------------------------------
// Transition core shared by `switch` and `workspace recover`
// ---------------------------------------------------------------------------------------------

enum DestSpec {
    /// An existing (or, with `create`, new) ref.
    Ref { name: String, create: bool },
    /// A Delta id, projected without a ref (`--detached`).
    Detached(String),
}

struct TransitionOutcome {
    previous_ref: Option<String>,
    previous_delta_id: Option<String>,
    ref_name: Option<String>,
    dest: Delta,
    detached: bool,
    captured_ops: usize,
    changed_paths: usize,
    existed: bool,
    capture_ms: u64,
    project_ms: u64,
}

/// Save the workspace's unsaved work into `save_target` (or the bound ref) and project `dest`.
fn transition(
    repo_root: &Path,
    store: &VepoStore,
    dest_spec: DestSpec,
    save_target_override: Option<&str>,
    save_as_fallback: Option<&str>,
    recovering: bool,
) -> Result<TransitionOutcome> {
    let ws_dir = primary_workspace_path(repo_root);
    let existed = ws_dir.join(".git").exists();
    if !existed && ws_dir.is_dir() && fs::read_dir(&ws_dir)?.next().is_some() {
        bail!(
            "WORKSPACE_BROKEN: {} exists but is not a Git worktree; move it away and retry",
            ws_dir.display()
        );
    }

    // Plan: outgoing line.
    let cap_t0 = Instant::now();
    let prev_ws = store.get_workspace(PRIMARY_WORKSPACE_ID)?;
    if let Some(w) = prev_ws.as_ref().filter(|w| needs_recovery(w)) {
        if !recovering {
            // Its directory may mix two views (an interrupted or failed projection, or a
            // workspace left by an older `vepo switch`) or hold work that conflicts with its
            // line; saving it into any existing line could mix work.
            let why = if w.owner_pid.is_some() && w.state != WorkspaceState::QuarantinedDirty {
                " (it was left by an older `vepo switch`, which could leave one line's edits in the directory of another)".to_string()
            } else {
                interrupted_transition_note(repo_root)
            };
            bail!(
                "QUARANTINED: the User Primary Workspace at {} is {}{why}; nothing was changed. Save its contents into a new ref with `vepo workspace recover {} --as <new-ref>` (or discard them with `vepo workspace purge-quarantined {}`), then switch",
                w.path,
                w.state.as_str(),
                w.workspace_id,
                w.workspace_id
            );
        }
    }
    if let (Some(save_as), Some(w)) = (save_as_fallback, prev_ws.as_ref()) {
        if let Some(bound) = &w.bound_ref {
            bail!(
                "SAVE_AS_NOT_DETACHED: --save-as applies only to a detached workspace; this one is on `{bound}` and its unsaved work is saved there (to save it elsewhere use `vepo workspace recover {} --as {save_as}`)",
                w.workspace_id
            );
        }
    }
    if let Some(save_as) = save_as_fallback {
        if store.get_ref_id(save_as)?.is_some() {
            bail!("REF_EXISTS: --save-as `{save_as}` already exists; saving the workspace into it would mix lines of work. Choose a new ref name");
        }
    }
    let previous_ref = prev_ws.as_ref().and_then(|w| w.bound_ref.clone());
    let previous_delta_id = prev_ws.as_ref().and_then(|w| w.bound_delta_id.clone());
    let head = if existed {
        Some(git_head(&ws_dir)?)
    } else {
        None
    };
    let prev_delta = match (&prev_ws, &previous_delta_id, existed) {
        (Some(_), Some(id), true) => Some(
            store
                .get_delta(&vepo_core::HashId(id.clone()))
                .with_context(|| {
                    format!("loading the Delta the workspace was projected from ({id})")
                })?,
        ),
        _ => None,
    };
    let prev_view = prev_delta
        .as_ref()
        .map(|d| VirtualView::for_delta(repo_root, d, store.cas()));

    let mut known: Observed = Observed::new();
    let mut save_plan: Option<SavePlan> = None;
    let mut captured_ops = 0usize;
    if let (true, Some(head)) = (existed, head.as_deref()) {
        match (&prev_delta, &prev_view, &prev_ws) {
            (Some(pd), Some(pv), Some(pw)) => {
                if let Some(git_issue) =
                    check_workspace_staged_or_commits(&ws_dir, &pd.base.git_oid)
                {
                    bail!(
                        "DIRTY_WORKSPACE: cannot switch away from primary workspace: {git_issue}"
                    );
                }
                let (disk_ops, inspected) =
                    collect_dirty_disk_ops(repo_root, &ws_dir, pd, pv, head, store, true)?;
                known = inspected;
                captured_ops = disk_ops.len();
                let save_target = save_target_override
                    .map(str::to_string)
                    .or_else(|| pw.bound_ref.clone())
                    .or_else(|| save_as_fallback.map(str::to_string));
                // Only an explicitly named new ref (`recover --as <new>`, `--save-as <new>` from a
                // detached workspace) may be created; the bound ref is never re-created.
                let allow_create = save_target
                    .as_deref()
                    .is_some_and(|t| pw.bound_ref.as_deref() != Some(t));
                // `recover --as <new>` creates its ref even when nothing on disk changed.
                let must_create = match (save_target_override, &save_target) {
                    (Some(_), Some(t)) => allow_create && store.get_ref_id(t)?.is_none(),
                    _ => false,
                };
                match save_target {
                    Some(t) if !disk_ops.is_empty() || must_create => {
                        save_plan = Some(plan_save(
                            store,
                            &ws_dir,
                            pw,
                            pd,
                            &disk_ops,
                            &t,
                            allow_create,
                            "capture before vepo switch",
                        )?);
                    }
                    Some(_) => {}
                    None if disk_ops.is_empty() => {}
                    None => bail!(
                        "DIRTY_WORKSPACE: detached primary workspace has {} uncaptured edit(s); pass --save-as <ref> to preserve them",
                        disk_ops.len()
                    ),
                }
            }
            _ => {
                // No record of what this directory was projected from: nothing on disk can be
                // attributed to a line, so only a clean directory may be switched.
                let dirty = git_dirty_paths(&ws_dir)?;
                if !dirty.is_empty() {
                    bail!(
                        "UNATTRIBUTED_FILES: {} has {} changed or untracked path(s) but vepo has no record of which line they belong to: {}. Nothing was changed. Move them out of the workspace, or save them with `vepo workspace recover {PRIMARY_WORKSPACE_ID} --as <ref>`",
                        ws_dir.display(),
                        dirty.len(),
                        dirty.iter().take(10).cloned().collect::<Vec<_>>().join(", ")
                    );
                }
                if let Some(git_issue) = check_workspace_staged_or_commits(&ws_dir, head) {
                    bail!("DIRTY_WORKSPACE: {git_issue}");
                }
            }
        }
    }
    let capture_ms = cap_t0.elapsed().as_millis() as u64;

    // Plan: incoming line (resolved after the save plan, so switching to the line being saved
    // projects the saved content).
    let proj_t0 = Instant::now();
    let mut create_ref: Option<String> = None;
    let (ref_name, dest, detached) = match dest_spec {
        DestSpec::Detached(did) => {
            // `--detached` takes a Delta id (a ref name is accepted too).
            let d = match store.get_delta(&vepo_core::HashId(did.clone())) {
                Ok(d) => d,
                Err(_) => store
                    .resolve_ref_delta(&did)?
                    .ok_or_else(|| anyhow::anyhow!("UNKNOWN_REF: delta `{did}` not found"))?,
            };
            (None, d, true)
        }
        DestSpec::Ref { name, create } => {
            let d = if let Some(sp) = save_plan.as_ref().filter(|sp| sp.ref_name == name) {
                sp.delta.clone()
            } else {
                match store.get_ref_id(&name)? {
                    Some(id) => store.get_delta(&id)?,
                    None if create => {
                        let head_oid = vepo_git::resolve_commit(repo_root, "HEAD")
                            .context("resolving HEAD for --create")?;
                        create_ref = Some(name.clone());
                        Delta::new(
                            vec![],
                            vepo_core::BaseRef {
                                repo_root: repo_root.display().to_string(),
                                git_oid: head_oid,
                            },
                            vec![],
                            vec![],
                            Provenance::new("human", format!("vepo switch --create {name}")),
                        )
                    }
                    None => {
                        bail!("UNKNOWN_REF: ref `{name}` not found (pass --create to create it)")
                    }
                }
            };
            (Some(name), d, false)
        }
    };
    let dest_name = ref_name.clone().unwrap_or_else(|| dest.id.0.clone());

    let plan = if existed {
        let head = head.as_deref().expect("head of existing workspace");
        Some(plan_projection(
            repo_root,
            &ws_dir,
            store,
            &dest,
            head,
            &known,
            prev_delta.as_ref().zip(prev_view.as_ref()),
            &dest_name,
        )?)
    } else {
        None
    };

    // Commit. First record durably that a transition is in progress: the workspace becomes
    // `quarantined_dirty` (still naming the outgoing line) and the journal names source, target
    // and where the outgoing work is saved. If the process dies anywhere below, the next switch
    // refuses and only `recover --as <new-ref>` proceeds, so a half-written directory can never be
    // captured into an existing line.
    let readiness = if existed {
        WorkerTier::Live
    } else {
        WorkerTier::Cold
    };
    let journal = serde_json::json!({
        "source": previous_ref.clone().or_else(|| previous_delta_id.clone()).unwrap_or_else(|| "(new workspace)".into()),
        "source_delta_id": previous_delta_id,
        "saved_into": save_plan.as_ref().map(|s| s.ref_name.clone()).unwrap_or_else(|| "(nothing to save)".into()),
        "saved_delta_id": save_plan.as_ref().map(|s| s.delta.id.0.clone()),
        "target": dest_name,
        "target_delta_id": dest.id.0,
        "started_at": chrono::Utc::now().to_rfc3339(),
    });
    write_durably(
        &transition_journal_path(repo_root),
        serde_json::to_string_pretty(&journal)?.as_bytes(),
    )?;
    let mut transitional = match &prev_ws {
        Some(w) => w.clone(),
        None => workspace_record(
            repo_root,
            &ws_dir,
            ref_name.clone(),
            &dest,
            WorkspaceState::QuarantinedDirty,
            readiness,
        ),
    };
    transitional.state = WorkspaceState::QuarantinedDirty;
    transitional.pending_writes = true;
    transitional.reuse_eligible = false;
    transitional.owner_pid = None;
    store.upsert_workspace(&transitional)?;

    // Save the outgoing work first; only then touch the directory.
    if let Some(sp) = &save_plan {
        if let Err(e) = commit_save(store, sp) {
            // Nothing was saved or written: put the record back as it was.
            match &prev_ws {
                Some(w) => {
                    let _ = store.upsert_workspace(w);
                }
                None => {
                    let _ = store.remove_workspace(PRIMARY_WORKSPACE_ID);
                }
            }
            clear_transition_journal(repo_root);
            return Err(e);
        }
    }
    let mut dest = dest;
    if let Some(name) = &create_ref {
        dest = store.create_delta(
            Some(name),
            vec![],
            dest.base.clone(),
            vec![],
            Provenance::new("human", format!("vepo switch --create {name}")),
        )?;
    }

    let plan = match plan {
        Some(p) => p,
        None => {
            fs::create_dir_all(&ws_dir)?;
            seed_workspace_from_base(repo_root, &ws_dir, &dest.base.git_oid)?;
            plan_projection(
                repo_root,
                &ws_dir,
                store,
                &dest,
                &dest.base.git_oid,
                &Observed::new(),
                None,
                &dest_name,
            )?
        }
    };

    let applied = apply_projection(&ws_dir, &plan, &dest.base.git_oid)
        .and_then(|n| write_meta(repo_root, &ws_dir, &dest_name, &dest, detached).map(|_| n))
        .and_then(|n| verify_projection(repo_root, &ws_dir, store, &dest, &plan).map(|_| n));
    let changed_paths = match applied {
        Ok(n) => n,
        Err(e) => {
            // The transitional record (quarantined, outgoing binding) and the journal stay.
            return Err(e.context(format!(
                "the outgoing work was saved{}; the workspace is quarantined. Save what it holds with `vepo workspace recover {PRIMARY_WORKSPACE_ID} --as <new-ref>` (target was `{dest_name}`), or inspect {}",
                save_plan
                    .as_ref()
                    .map(|s| format!(" into `{}`", s.ref_name))
                    .unwrap_or_default(),
                ws_dir.display()
            )));
        }
    };
    let rec = workspace_record(
        repo_root,
        &ws_dir,
        ref_name.clone(),
        &dest,
        WorkspaceState::IdleClean,
        readiness,
    );
    store.upsert_workspace(&rec)?;
    clear_transition_journal(repo_root);
    let project_ms = proj_t0.elapsed().as_millis() as u64;

    Ok(TransitionOutcome {
        previous_ref,
        previous_delta_id,
        ref_name,
        dest,
        detached,
        captured_ops,
        changed_paths,
        existed,
        capture_ms,
        project_ms,
    })
}

/// Perform `vepo switch (<write_target> | --detached <delta_id>) [--create] [--save-as <ref>]`.
pub fn switch_primary_workspace(
    repo_root: &Path,
    store: &VepoStore,
    target_ref: Option<&str>,
    detached_id: Option<&str>,
    create_if_missing: bool,
    save_as_ref: Option<&str>,
) -> Result<SwitchResult> {
    let total_t0 = Instant::now();
    let acq_t0 = Instant::now();
    let _lock = acquire_nonblocking_lock(&primary_lock_path(repo_root))?;
    let acquire_ms = acq_t0.elapsed().as_millis() as u64;

    let spec = if let Some(did) = detached_id {
        DestSpec::Detached(did.to_string())
    } else if let Some(r) = target_ref {
        DestSpec::Ref {
            name: r.to_string(),
            create: create_if_missing,
        }
    } else {
        bail!("TARGET_REQUIRED: specify `<ref>` or `--detached <delta_id>`");
    };
    let out = transition(repo_root, store, spec, None, save_as_ref, false)?;

    let total_ms = total_t0.elapsed().as_millis() as u64;
    let worker_tier = if out.existed {
        WorkerTier::Live
    } else {
        WorkerTier::Cold
    };
    Ok(SwitchResult {
        schema_version: SCHEMA_VERSION,
        path: primary_workspace_path(repo_root).display().to_string(),
        previous_ref: out.previous_ref,
        ref_name: out.ref_name,
        delta_id: out.dest.id.0,
        detached: out.detached,
        captured_ops: out.captured_ops,
        execution: ExecutionMeta {
            worker_tier,
            previous_delta_id: out.previous_delta_id,
            changed_paths_count: out.changed_paths,
            reuse_reason: if out.existed {
                "user_primary_in_place".to_string()
            } else {
                "user_primary_created".to_string()
            },
            deps_synced: false,
            total_ms,
            phases_ms: ExecutionPhasesMs {
                acquire: acquire_ms,
                project: out.project_ms,
                deps: 0,
                exec: 0,
                capture: out.capture_ms,
                cleanup: 0,
            },
        },
    })
}

/// Why `vepo drop <ref>` must refuse because of the User Primary Workspace, if it must: the
/// workspace is on `<ref>` and holds unsaved work (or cannot be shown not to), spec §3.3.
/// `--force` drops anyway; the work stays on disk and the next switch refuses until it is saved
/// with `vepo workspace recover user-primary --as <new-ref>`.
pub fn drop_refusal(repo_root: &Path, store: &VepoStore, target: &str) -> Option<String> {
    bound_dirty_refusal(repo_root, store, target).map(|m| format!("{m}, or pass --force"))
}

/// Why `vepo rebase <ref>` (or `queue --auto-rebase`) must refuse because of the User Primary
/// Workspace, if it must: the workspace is on `<ref>` and holds unsaved work projected on the
/// current base. Rebasing under it would leave that work unattributable (the next switch
/// refuses with `BASE_CHANGED`), so it is refused up front.
pub fn rebase_refusal(repo_root: &Path, store: &VepoStore, target: &str) -> Option<String> {
    bound_dirty_refusal(repo_root, store, target)
}

fn bound_dirty_refusal(repo_root: &Path, store: &VepoStore, target: &str) -> Option<String> {
    let ws = store.get_workspace(PRIMARY_WORKSPACE_ID).ok()??;
    if ws.bound_ref.as_deref() != Some(target) {
        return None;
    }
    let dirty =
        needs_recovery(&ws) || primary_has_unsaved_work(repo_root, store, &ws).unwrap_or(true);
    dirty.then(|| {
        format!(
            "DIRTY_WORKSPACE: the User Primary Workspace at {} is on `{target}` and holds unsaved work; switch away first (`vepo switch <other-ref>` saves it into `{target}`), or save it elsewhere with `vepo workspace recover {PRIMARY_WORKSPACE_ID} --as <new-ref>`",
            ws.path
        )
    })
}

/// Result of `vepo workspace recover`.
pub struct RecoverResult {
    pub ref_name: String,
    pub delta_id: String,
    pub captured_ops: usize,
}

/// `vepo workspace recover <id> [--as <ref>]`: save the workspace's unsaved work into `<ref>`
/// (default: its bound ref, or `recovered-<id>` when detached), bind the workspace to that ref and
/// mark it `idle_clean` only after checking the directory equals the ref's view.
///
/// Recovering into a ref other than the bound one requires a new ref name, so work is never
/// mixed into another existing line.
pub fn recover_workspace(
    repo_root: &Path,
    store: &VepoStore,
    workspace_id: &str,
    as_ref: Option<&str>,
) -> Result<RecoverResult> {
    if workspace_id != PRIMARY_WORKSPACE_ID {
        bail!("UNSUPPORTED: only the User Primary Workspace (`{PRIMARY_WORKSPACE_ID}`) can be recovered");
    }
    // Lock before reading anything, so the record and refs checked below cannot change.
    let _lock = acquire_nonblocking_lock(&primary_lock_path(repo_root))?;
    let Some(ws) = store.get_workspace(workspace_id)? else {
        bail!("workspace `{workspace_id}` not found");
    };
    if ws.class != WorkspaceClass::UserPrimary {
        bail!("UNSUPPORTED: only the User Primary Workspace (`{PRIMARY_WORKSPACE_ID}`) can be recovered");
    }
    if !primary_workspace_path(repo_root).join(".git").exists() {
        bail!(
            "workspace `{workspace_id}` has no directory at {}; nothing to recover",
            ws.path
        );
    }
    let target = as_ref
        .map(str::to_string)
        .or_else(|| ws.bound_ref.clone())
        .unwrap_or_else(|| format!("recovered-{workspace_id}"));
    if ws.bound_ref.as_deref() != Some(target.as_str()) && store.get_ref_id(&target)?.is_some() {
        bail!(
            "REF_EXISTS: `{target}` already exists and is not the workspace's line (`{}`); recovering into it would mix lines of work. Pass a new name with --as",
            ws.bound_ref.as_deref().unwrap_or("detached")
        );
    }
    if ws.bound_delta_id.is_none() {
        bail!("workspace `{workspace_id}` has no recorded Delta; move its files out by hand");
    }
    if needs_recovery(&ws) && ws.bound_ref.as_deref() == Some(target.as_str()) {
        bail!(
            "QUARANTINED: workspace `{workspace_id}` is {}{}; its contents may conflict with `{target}` or mix two views, so they can only be recovered into a new ref: pass --as <new-ref>",
            ws.state.as_str(),
            interrupted_transition_note(repo_root)
        );
    }
    let out = transition(
        repo_root,
        store,
        DestSpec::Ref {
            name: target.clone(),
            create: false,
        },
        Some(&target),
        None,
        true,
    )?;
    Ok(RecoverResult {
        ref_name: target,
        delta_id: out.dest.id.0,
        captured_ops: out.captured_ops,
    })
}

fn seed_workspace_from_base(repo_root: &Path, ws_dir: &Path, base_oid: &str) -> Result<()> {
    // A linked worktree on a detached HEAD at `base_oid`: `git status` and `git diff` work natively
    // inside the workspace without touching the host HEAD.
    let status = Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["worktree", "add", "--detach", "--force"])
        .arg(ws_dir)
        .arg(base_oid)
        .output()
        .context("creating managed User Primary Workspace")?;
    if !status.status.success() {
        bail!(
            "failed to seed primary workspace: {}",
            String::from_utf8_lossy(&status.stderr)
        );
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn git(dir: &Path, args: &[&str]) -> String {
        let o = Command::new("git")
            .arg("-C")
            .arg(dir)
            .args(args)
            .output()
            .unwrap();
        assert!(
            o.status.success(),
            "git {args:?}: {}",
            String::from_utf8_lossy(&o.stderr)
        );
        String::from_utf8_lossy(&o.stdout).trim().to_string()
    }

    fn exited_pid() -> u32 {
        let mut child = Command::new("true").spawn().unwrap();
        let pid = child.id();
        child.wait().unwrap();
        pid
    }

    /// Review blocker 3: main's `vepo switch` recorded its own pid as owner and never reset the
    /// previous line's files, so a workspace it left can be "bound to B" while holding A's edits.
    /// Such a record must not be captured into B; only `recover --as <new-ref>` may proceed.
    #[test]
    fn legacy_record_with_owner_pid_is_not_saved_into_its_line() {
        let tmp = tempfile::TempDir::new().unwrap();
        let repo = fs::canonicalize(tmp.path()).unwrap();
        git(&repo, &["init", "-q", "-b", "main"]);
        git(&repo, &["config", "user.email", "t@example.invalid"]);
        git(&repo, &["config", "user.name", "t"]);
        fs::write(repo.join("a.txt"), "a base\n").unwrap();
        git(&repo, &["add", "."]);
        git(&repo, &["commit", "-q", "-m", "init"]);
        let head = git(&repo, &["rev-parse", "HEAD"]);
        let store = VepoStore::init(&repo).unwrap();
        let base = vepo_core::BaseRef {
            repo_root: repo.display().to_string(),
            git_oid: head,
        };
        let a = store
            .create_delta(
                Some("A"),
                vec![],
                base.clone(),
                vec![],
                Provenance::new("t", "A"),
            )
            .unwrap();
        let b = store
            .create_delta(Some("B"), vec![], base, vec![], Provenance::new("t", "B"))
            .unwrap();
        switch_primary_workspace(&repo, &store, Some("A"), None, false, None).unwrap();

        // The shape main left behind: A's edit on disk, record bound to B, `active`, owner = the
        // exited `vepo switch` process.
        let ws_dir = primary_workspace_path(&repo);
        fs::write(ws_dir.join("a.txt"), "A's leftover edit\n").unwrap();
        let mut rec = store.get_workspace(PRIMARY_WORKSPACE_ID).unwrap().unwrap();
        rec.state = WorkspaceState::Active;
        rec.owner_pid = Some(exited_pid());
        rec.bound_ref = Some("B".into());
        rec.bound_delta_id = Some(b.id.0.clone());
        store.upsert_workspace(&rec).unwrap();

        let err = switch_primary_workspace(&repo, &store, Some("A"), None, false, None)
            .unwrap_err()
            .to_string();
        assert!(
            err.contains("QUARANTINED") && err.contains("older"),
            "{err}"
        );
        assert_eq!(
            store.get_ref_id("B").unwrap(),
            Some(b.id.clone()),
            "B was written"
        );
        assert_eq!(store.get_ref_id("A").unwrap(), Some(a.id.clone()));
        assert_eq!(
            fs::read_to_string(ws_dir.join("a.txt")).unwrap(),
            "A's leftover edit\n"
        );

        let listed = refresh_workspace_states(&repo, &store).unwrap();
        assert_eq!(listed[0].state, WorkspaceState::CrashedDirty);
        assert!(recover_workspace(&repo, &store, PRIMARY_WORKSPACE_ID, Some("B")).is_err());
        let r = recover_workspace(&repo, &store, PRIMARY_WORKSPACE_ID, Some("rescued")).unwrap();
        assert_eq!(r.ref_name, "rescued");
        assert_eq!(store.get_ref_id("B").unwrap(), Some(b.id.clone()));
        let rescued = store.resolve_ref_delta("rescued").unwrap().unwrap();
        let view = VirtualView::for_delta(&repo, &rescued, store.cas());
        assert_eq!(
            view.read_file("a.txt").unwrap().unwrap().0,
            b"A's leftover edit\n".to_vec()
        );
        // Recovered and clean: switching works again.
        switch_primary_workspace(&repo, &store, Some("A"), None, false, None).unwrap();
        assert_eq!(
            fs::read_to_string(ws_dir.join("a.txt")).unwrap(),
            "a base\n"
        );
    }
}

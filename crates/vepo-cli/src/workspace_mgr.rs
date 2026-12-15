//! User Primary Workspace (`vepo switch`) and workspace lifecycle management (`vepo workspace`).
//! Implements §3.3 & §9 #1 of `docs/INTERFACE_SPEC.md`.

use anyhow::{bail, Context, Result};
use std::collections::BTreeSet;
use std::fs::{self, OpenOptions};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Instant;
use vepo_core::{
    compose_deltas_with_lca, Delta, DeltaOp, DiskAccounting, ExecutionMeta, ExecutionPhasesMs,
    Provenance, SwitchResult, VepoConfig, VepoStore, WorkerTier, WorkspaceClass, WorkspaceInfo,
    WorkspaceState, SCHEMA_VERSION,
};
use vepo_direct::VirtualView;

pub const PRIMARY_WORKSPACE_ID: &str = "user-primary";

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

/// Reclassify any `active` workspaces whose `owner_pid` is dead as `crashed_dirty` (§9 #1).
pub fn refresh_workspace_states(store: &VepoStore) -> Result<Vec<WorkspaceInfo>> {
    let mut list = store.list_workspaces()?;
    for ws in &mut list {
        if ws.state == WorkspaceState::Active {
            if let Some(pid) = ws.owner_pid {
                if !pid_is_alive(pid) {
                    ws.state = WorkspaceState::CrashedDirty;
                    ws.reuse_eligible = false;
                    ws.pending_writes = true;
                    let _ = store.upsert_workspace(ws);
                }
            }
        }
    }
    Ok(list)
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
                    "staged-only Git index changes present in: {}",
                    files.into_iter().take(5).collect::<Vec<_>>().join(", ")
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
                        "{count} uncaptured private commit(s) ahead of base {base_oid}"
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

/// Write a file while guaranteeing strictly monotonic `mtime` if bytes changed,
/// and preserving `mtime` verbatim if bytes are identical (§3.3 & §9 #3).
fn write_file_monotonic(dst: &Path, bytes: &[u8], executable: bool) -> Result<bool> {
    let unchanged = dst.is_file()
        && fs::read(dst)
            .map(|existing| existing == bytes)
            .unwrap_or(false);
    if !unchanged {
        let prev_mtime = fs::metadata(dst).ok().and_then(|m| m.modified().ok());
        if dst.exists() || dst.symlink_metadata().is_ok() {
            let _ = fs::remove_file(dst);
        }
        if let Some(parent) = dst.parent() {
            fs::create_dir_all(parent)?;
        }
        fs::write(dst, bytes)?;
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
            let _ = fs::set_permissions(dst, fs::Permissions::from_mode(mode));
        }
    }
    #[cfg(not(unix))]
    let _ = executable;
    Ok(!unchanged)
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

    let ws_dir = primary_workspace_path(repo_root);
    let existed = ws_dir.is_dir();

    // Resolve destination Delta
    let (dest_ref_name, dest_delta, detached) = if let Some(did) = detached_id {
        let d = store
            .resolve_ref_delta(did)?
            .ok_or_else(|| anyhow::anyhow!("UNKNOWN_REF: delta `{did}` not found"))?;
        (None, d, true)
    } else if let Some(rname) = target_ref {
        let d = match store.get_ref_id(rname)? {
            Some(id) => store.get_delta(&id)?,
            None if create_if_missing => {
                let head = vepo_git::resolve_commit(repo_root, "HEAD")
                    .context("resolving HEAD for --create")?;
                store.create_delta(
                    Some(rname),
                    vec![],
                    vepo_core::BaseRef {
                        repo_root: repo_root.display().to_string(),
                        git_oid: head,
                    },
                    vec![],
                    Provenance::new("human", format!("vepo switch --create {rname}")),
                )?
            }
            None => bail!("UNKNOWN_REF: ref `{rname}` not found (pass --create to create it)"),
        };
        (Some(rname.to_string()), d, false)
    } else {
        bail!("TARGET_REQUIRED: specify `<ref>` or `--detached <delta_id>`");
    };

    let prev_ws = store.get_workspace(PRIMARY_WORKSPACE_ID)?;
    let previous_ref = prev_ws.as_ref().and_then(|w| w.bound_ref.clone());
    let previous_delta_id = prev_ws.as_ref().and_then(|w| w.bound_delta_id.clone());

    // Capture outgoing edits if workspace already existed
    let cap_t0 = Instant::now();
    let mut captured_ops = 0usize;
    if existed {
        if let Some(ref prev) = prev_ws {
            if let Some(ref prev_did) = prev.bound_delta_id {
                if let Ok(prev_delta) = store.get_delta(&vepo_core::HashId(prev_did.clone())) {
                    if let Some(git_issue) =
                        check_workspace_staged_or_commits(&ws_dir, &prev_delta.base.git_oid)
                    {
                        bail!("DIRTY_WORKSPACE: cannot switch away from primary workspace: {git_issue}");
                    }
                    let prev_view = VirtualView::for_delta(repo_root, &prev_delta, store.cas());
                    let disk_ops =
                        collect_dirty_disk_ops(repo_root, &ws_dir, &prev_delta, &prev_view, store)?;
                    if !disk_ops.is_empty() {
                        captured_ops = disk_ops.len();
                        let save_target = prev
                            .bound_ref
                            .as_deref()
                            .or(save_as_ref)
                            .ok_or_else(|| {
                                anyhow::anyhow!(
                                    "DIRTY_WORKSPACE: detached primary workspace has {} uncaptured edit(s); pass --save-as <ref> to preserve them",
                                    disk_ops.len()
                                )
                            })?;
                        let disk_delta = Delta::new(
                            vec![prev_delta.id.clone()],
                            prev_delta.base.clone(),
                            disk_ops,
                            vec![],
                            Provenance::new("human", "capture before vepo switch"),
                        );
                        // 3-way semantic reconciliation if save_target advanced concurrently
                        if let Some(cur_ref_id) = store.get_ref_id(save_target)? {
                            if cur_ref_id != prev_delta.id {
                                let cur_ref_delta = store.get_delta(&cur_ref_id)?;
                                let composed = compose_deltas_with_lca(
                                    &[&cur_ref_delta, &disk_delta],
                                    Some(&prev_delta),
                                );
                                if !composed.is_clean() {
                                    let mut q = prev.clone();
                                    q.state = WorkspaceState::QuarantinedDirty;
                                    q.pending_writes = true;
                                    q.reuse_eligible = false;
                                    let _ = store.upsert_workspace(&q);
                                    bail!("CONFLICT: 3-way capture conflict while switching away from `{save_target}`; workspace quarantined at {}", ws_dir.display());
                                }
                                let merged = Delta::new(
                                    vec![cur_ref_delta.id.clone(), disk_delta.id.clone()],
                                    prev_delta.base.clone(),
                                    composed.ops,
                                    vec![],
                                    Provenance::new("human", "3-way capture before vepo switch"),
                                );
                                store.put_delta_and_cas_ref(&merged, save_target, &cur_ref_id)?;
                            } else {
                                store.put_delta_and_cas_ref(
                                    &disk_delta,
                                    save_target,
                                    &prev_delta.id,
                                )?;
                            }
                        } else {
                            store.put_delta_and_set_ref(&disk_delta, save_target)?;
                        }
                    }
                }
            }
        }
    }
    let capture_ms = cap_t0.elapsed().as_millis() as u64;

    // Project destination Delta onto User Primary Workspace
    let proj_t0 = Instant::now();
    if !existed {
        fs::create_dir_all(&ws_dir)?;
        // Seed tracked files from destination base_oid via `git archive` (fast, clean, private)
        seed_workspace_from_base(repo_root, &ws_dir, &dest_delta.base.git_oid)?;
    }

    let mut changed_paths_count = 0usize;
    let dest_view = VirtualView::for_delta(repo_root, &dest_delta, store.cas());
    let mut paths_to_sync: BTreeSet<String> = dest_view.touched_paths().into_iter().collect();
    // Also restore any paths touched by the previous Delta that are not touched by dest_delta
    if let Some(ref prev_did) = previous_delta_id {
        if let Ok(prev_d) = store.get_delta(&vepo_core::HashId(prev_did.clone())) {
            for op in &prev_d.ops {
                paths_to_sync.insert(op.path.clone());
            }
        }
    }

    for rel in &paths_to_sync {
        let dst = ws_dir.join(rel);
        if let Some((bytes, executable)) = dest_view.read_file(rel)? {
            if write_file_monotonic(&dst, &bytes, executable)? {
                changed_paths_count += 1;
            }
        } else if dst.exists() || dst.symlink_metadata().is_ok() {
            let _ = fs::remove_file(&dst);
            changed_paths_count += 1;
        }
    }

    // Write `.vepo-slot-meta` binding (excluded from Git status and capture)
    let meta = serde_json::json!({
        "repo_root": repo_root.display().to_string(),
        "workspace_id": PRIMARY_WORKSPACE_ID,
        "class": "user_primary",
        "delta": dest_ref_name.as_deref().unwrap_or(dest_delta.id.as_str()),
        "delta_id": dest_delta.id.as_str(),
        "base_oid": dest_delta.base.git_oid,
        "detached": detached,
    });
    fs::write(
        ws_dir.join(".vepo-slot-meta"),
        serde_json::to_string_pretty(&meta)?,
    )?;
    let project_ms = proj_t0.elapsed().as_millis() as u64;

    // Record WorkspaceInfo in store
    let cfg = VepoConfig::load(repo_root);
    let deps_fp = cfg.compute_deps_fingerprint(&std::collections::BTreeMap::new());
    let ws_info = WorkspaceInfo {
        workspace_id: PRIMARY_WORKSPACE_ID.to_string(),
        class: WorkspaceClass::UserPrimary,
        state: WorkspaceState::Active,
        path: ws_dir.display().to_string(),
        bound_ref: dest_ref_name.clone(),
        bound_delta_id: Some(dest_delta.id.0.clone()),
        owner_pid: Some(std::process::id()),
        deps_fingerprint: Some(deps_fp),
        readiness: if existed {
            WorkerTier::Live
        } else {
            WorkerTier::Cold
        },
        last_used_at: chrono::Utc::now().to_rfc3339(),
        idle_sec: 0,
        pending_writes: false,
        reuse_eligible: false,
        rss_mb: 0,
        disk: DiskAccounting {
            logical_mb: 0.0,
            physical_mb: 0.0,
            shared_mb: 0.0,
            unknown: true,
        },
    };
    store.upsert_workspace(&ws_info)?;

    let total_ms = total_t0.elapsed().as_millis() as u64;
    Ok(SwitchResult {
        schema_version: SCHEMA_VERSION,
        path: ws_dir.display().to_string(),
        previous_ref,
        ref_name: dest_ref_name,
        delta_id: dest_delta.id.0,
        detached,
        captured_ops,
        execution: ExecutionMeta {
            worker_tier: if existed {
                WorkerTier::Live
            } else {
                WorkerTier::Cold
            },
            previous_delta_id,
            changed_paths_count,
            reuse_reason: if existed {
                "user_primary_in_place".to_string()
            } else {
                "user_primary_created".to_string()
            },
            deps_synced: false,
            total_ms,
            phases_ms: ExecutionPhasesMs {
                acquire: acquire_ms,
                project: project_ms,
                deps: 0,
                exec: 0,
                capture: capture_ms,
                cleanup: 0,
            },
        },
    })
}

fn seed_workspace_from_base(repo_root: &Path, ws_dir: &Path, base_oid: &str) -> Result<()> {
    // Use `git worktree add --detach` or archive into ws_dir; here we initialize a private
    // gitdir-backed checkout with `base_oid` checked out so `git status` and `git diff` work natively
    // without touching host HEAD.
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

fn collect_dirty_disk_ops(
    repo_root: &Path,
    ws_dir: &Path,
    prev_delta: &Delta,
    prev_view: &VirtualView<'_>,
    store: &VepoStore,
) -> Result<Vec<DeltaOp>> {
    let mut dirty_paths: BTreeSet<String> = BTreeSet::new();
    for op in &prev_delta.ops {
        dirty_paths.insert(op.path.clone());
    }
    if let Ok(out) = Command::new("git")
        .arg("-C")
        .arg(ws_dir)
        .args(["status", "--porcelain", "-z"])
        .output()
    {
        if out.status.success() {
            for entry in out.stdout.split(|b| *b == 0) {
                if entry.len() > 3 {
                    let p = String::from_utf8_lossy(&entry[3..]).to_string();
                    if !vepo_core::is_slot_marker_path(&p) && !p.starts_with(".vepo/") {
                        dirty_paths.insert(p);
                    }
                }
            }
        }
    }

    let mut ops = Vec::new();
    for rel in dirty_paths {
        let full = ws_dir.join(&rel);
        let expected = prev_view.read_file(&rel)?;
        if full.is_file() {
            let disk_bytes = fs::read(&full)?;
            #[cfg(unix)]
            let exec = {
                use std::os::unix::fs::PermissionsExt;
                fs::metadata(&full)
                    .map(|m| m.permissions().mode() & 0o111 != 0)
                    .unwrap_or(false)
            };
            #[cfg(not(unix))]
            let exec = false;
            if expected.as_ref().map(|(b, e)| (b.as_slice(), *e))
                != Some((disk_bytes.as_slice(), exec))
            {
                let blob = store.put_blob(&disk_bytes)?;
                ops.push(DeltaOp {
                    path: rel,
                    tier: vepo_core::OpTier::Blob,
                    key: "file:*".to_string(),
                    op: vepo_core::OpKind::PutBlob {
                        blob,
                        executable: exec,
                        base_hash: None,
                    },
                });
            }
        } else if expected.is_some() {
            ops.push(DeltaOp {
                path: rel,
                tier: vepo_core::OpTier::Blob,
                key: "file:*".to_string(),
                op: vepo_core::OpKind::DeleteFile,
            });
        }
    }
    let _ = repo_root;
    Ok(ops)
}

pub mod ancestry;
pub mod publish;
pub mod read_target;

use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};
use tempfile::NamedTempFile;
use thiserror::Error;
use vepo_direct::{DirectError, VirtualView};

#[derive(Debug, Error)]
pub enum GitError {
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
    #[error("direct view error: {0}")]
    Direct(#[from] DirectError),
    #[error("git command failed: {0}")]
    GitCmd(String),
}

fn run_git(repo_root: &Path, args: &[&str], env: &[(&str, &str)]) -> Result<String, GitError> {
    let mut cmd = Command::new("git");
    cmd.arg("-C").arg(repo_root).args(args);
    for (k, v) in env {
        cmd.env(k, v);
    }
    let out = cmd.output()?;
    if !out.status.success() {
        return Err(GitError::GitCmd(
            String::from_utf8_lossy(&out.stderr).trim().to_string(),
        ));
    }
    Ok(String::from_utf8_lossy(&out.stdout).trim().to_string())
}

fn is_hex_oid(s: &str) -> bool {
    (s.len() == 40 || s.len() == 64) && s.bytes().all(|b| b.is_ascii_hexdigit())
}

fn resolve_git_dirs(repo_root: &Path) -> Option<(std::path::PathBuf, std::path::PathBuf)> {
    let dot_git = repo_root.join(".git");
    if dot_git.is_dir() {
        return Some((dot_git.clone(), dot_git));
    }
    if dot_git.is_file() {
        let raw = std::fs::read_to_string(&dot_git).ok()?;
        let line = raw.lines().next()?.trim();
        let rest = line.strip_prefix("gitdir:")?.trim();
        if rest.is_empty() {
            return None;
        }
        let gd = Path::new(rest);
        let git_dir = if gd.is_absolute() {
            gd.to_path_buf()
        } else {
            repo_root.join(gd)
        };
        let common_dir = std::fs::read_to_string(git_dir.join("commondir"))
            .ok()
            .and_then(|s| {
                let c = s.trim();
                if c.is_empty() {
                    return None;
                }
                let cp = Path::new(c);
                Some(if cp.is_absolute() {
                    cp.to_path_buf()
                } else {
                    git_dir.join(cp)
                })
            })
            .unwrap_or_else(|| git_dir.clone());
        return Some((git_dir, common_dir));
    }
    None
}

fn lookup_packed_ref(common_dir: &Path, ref_name: &str) -> Option<String> {
    let raw = std::fs::read_to_string(common_dir.join("packed-refs")).ok()?;
    for line in raw.lines() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') || line.starts_with('^') {
            continue;
        }
        if let Some((oid, name)) = line.split_once(' ') {
            if name.trim() == ref_name && is_hex_oid(oid) {
                return Some(oid.to_string());
            }
        }
    }
    None
}

fn current_head_pure_rust(repo_root: &Path) -> Option<String> {
    let (git_dir, common_dir) = resolve_git_dirs(repo_root)?;
    let mut cur = std::fs::read_to_string(git_dir.join("HEAD")).ok()?;
    for _ in 0..8 {
        let trimmed = cur.trim();
        if is_hex_oid(trimmed) {
            return Some(trimmed.to_string());
        }
        let ref_name = trimmed.strip_prefix("ref:")?.trim();
        if ref_name.is_empty() {
            return None;
        }
        // Check loose ref in git_dir first (worktree-local refs), then common_dir
        let loose = std::fs::read_to_string(git_dir.join(ref_name))
            .or_else(|_| std::fs::read_to_string(common_dir.join(ref_name)));
        if let Ok(next) = loose {
            cur = next;
            continue;
        }
        if let Some(oid) = lookup_packed_ref(&common_dir, ref_name) {
            return Some(oid);
        }
        return None;
    }
    None
}

/// Return current HEAD commit OID (or "UNBORN" only if the repo genuinely has no commits yet).
pub fn current_head(repo_root: &Path) -> Result<String, GitError> {
    if let Some(oid) = current_head_pure_rust(repo_root) {
        return Ok(oid);
    }
    let out = Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["rev-parse", "--verify", "HEAD"])
        .output()?;
    if out.status.success() {
        return Ok(String::from_utf8_lossy(&out.stdout).trim().to_string());
    }
    let stderr = String::from_utf8_lossy(&out.stderr);
    if stderr.contains("Needed a single revision") || stderr.contains("unknown revision") {
        // Distinguish unborn branch in a valid git repo from a non-git directory
        let in_repo = Command::new("git")
            .arg("-C")
            .arg(repo_root)
            .args(["rev-parse", "--is-inside-work-tree"])
            .output()?;
        if in_repo.status.success() {
            return Ok("UNBORN".to_string());
        }
    }
    Err(GitError::GitCmd(stderr.trim().to_string()))
}

/// Export a `VirtualView` (`Base(git_oid) ⊕ Δ`) to a real Git branch using a temporary `GIT_INDEX_FILE`
/// and Git plumbing (`hash-object`, `update-index`, `write-tree`, `commit-tree`, `update-ref`).
///
/// Refuses to overwrite an existing branch whose tip is not `base_oid` unless `force` is true.
/// **Never touches the user's working tree or `.git/index`!**
pub fn export_to_branch(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
) -> Result<String, GitError> {
    export_to_branch_opts(
        repo_root,
        view,
        base_oid,
        branch_name,
        commit_message,
        force,
        false,
    )
}

// Export a `VirtualView` to a real Git branch with optional `--append` mode.
pub fn export_to_branch_opts(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
    append: bool,
) -> Result<String, GitError> {
    export_to_branch_with_lineage(
        repo_root,
        view,
        base_oid,
        branch_name,
        commit_message,
        force,
        append,
        None,
        false,
    )
}

#[allow(clippy::too_many_arguments)]
pub fn export_to_branch_with_lineage(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
    append: bool,
    delta_id: Option<&str>,
    is_descendant_of_prev: bool,
) -> Result<String, GitError> {
    export_to_branch_with_parents(
        repo_root,
        view,
        base_oid,
        branch_name,
        commit_message,
        force,
        append,
        delta_id,
        is_descendant_of_prev,
        &[],
    )
}

#[allow(clippy::too_many_arguments)]
pub fn export_to_branch_with_parents(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
    append: bool,
    delta_id: Option<&str>,
    is_descendant_of_prev: bool,
    extra_parents: &[String],
) -> Result<String, GitError> {
    let mut resolved_extra_parents: Vec<String> = Vec::with_capacity(extra_parents.len());
    for rev in extra_parents {
        let oid = resolve_commit(repo_root, rev)?;
        if !resolved_extra_parents.contains(&oid) {
            resolved_extra_parents.push(oid);
        }
    }
    let ref_name = format!("refs/heads/{branch_name}");
    // Spec §3.6 & §9 #5: refuse overwriting a branch checked out in host or any linked worktree,
    // even when `--force` is passed.
    if let Ok(wt_out) = run_git(repo_root, &["worktree", "list", "--porcelain"], &[]) {
        let needle = format!("branch {ref_name}");
        if wt_out.lines().any(|l| l.trim() == needle) {
            return Err(GitError::GitCmd(format!(
                "refusing to export onto checked-out branch `{branch_name}` (checked out in host or linked worktree; would desync working tree/index); use `vepo land` instead"
            )));
        }
    }
    // Check if branch already exists and moved past base_oid
    let existing_ref = run_git(repo_root, &["rev-parse", "--verify", &ref_name], &[]).ok();
    if let Some(ref existing_oid) = existing_ref {
        if !force && !append && existing_oid != base_oid {
            return Err(GitError::GitCmd(format!(
                "refusing to overwrite existing branch `{branch_name}` at {} (expected base {base_oid}); pass --append for a fast-forward follow-up commit or --force to override",
                &existing_oid[..existing_oid.len().min(12)]
            )));
        }
    }

    let prev_export = read_export_marker(repo_root, branch_name);
    let self_supersede = append
        && is_descendant_of_prev
        && existing_ref.as_deref().is_some_and(|tip| {
            prev_export
                .as_ref()
                .is_some_and(|(prev_c, prev_b, _)| prev_c == tip && prev_b == base_oid)
        });

    let base_is_merge_parent = resolved_extra_parents.iter().any(|p| p == base_oid);
    let touched_paths: Vec<String> = view.touched_paths().into_iter().collect();
    if append && base_is_merge_parent && !self_supersede {
        if let Some(tip) = existing_ref.as_deref().filter(|tip| *tip != base_oid) {
            let diff_out = Command::new("git")
                .arg("-C")
                .arg(repo_root)
                .args(["diff", "--name-only", "-z", base_oid, tip])
                .output()?;
            if !diff_out.status.success() {
                return Err(GitError::GitCmd(
                    String::from_utf8_lossy(&diff_out.stderr).trim().to_string(),
                ));
            }
            let touched_set: std::collections::HashSet<&str> =
                touched_paths.iter().map(|s| s.as_str()).collect();
            let omitted: Vec<String> = diff_out
                .stdout
                .split(|&b| b == 0)
                .filter(|s| !s.is_empty())
                .map(|s| String::from_utf8_lossy(s).into_owned())
                .filter(|p| !touched_set.contains(p.as_str()))
                .collect();
            if !omitted.is_empty() {
                let sample: Vec<&str> = omitted.iter().take(5).map(|s| s.as_str()).collect();
                let suffix = if omitted.len() > 5 {
                    format!(" (and {} more)", omitted.len() - 5)
                } else {
                    String::new()
                };
                return Err(GitError::GitCmd(format!(
                    "refusing `--append --merge-parent {}` on branch `{branch_name}`: seeding from base would omit {} first-parent file(s) from tip {} not present in this delta ({}{}); rebase or integrate the branch tip onto the base first",
                    &base_oid[..base_oid.len().min(12)],
                    omitted.len(),
                    &tip[..tip.len().min(12)],
                    sample.join(", "),
                    suffix,
                )));
            }
        }
    }

    let tmp_index = NamedTempFile::new()?;
    let idx_path = tmp_index.path().to_string_lossy().to_string();
    std::fs::remove_file(tmp_index.path())?;
    let env = [("GIT_INDEX_FILE", idx_path.as_str())];

    let seed_tree = if append && !self_supersede && !base_is_merge_parent {
        existing_ref.as_deref().unwrap_or(base_oid)
    } else {
        base_oid
    };
    run_git(repo_root, &["read-tree", seed_tree], &env)?;

    let gix_repo = gix::open(repo_root).ok();
    let mut index_info_payload: Vec<u8> = Vec::new();
    let mut has_updates = false;

    let diverged_tip = if append && !self_supersede && !base_is_merge_parent {
        existing_ref.as_deref().filter(|tip| *tip != base_oid)
    } else {
        None
    };
    // If external commits were pushed AFTER our own previous export on this branch,
    // use that previous export commit as the 3-way merge base instead of the older `base_oid`.
    let merge_base_oid: &str =
        if let (Some(tip), Some((prev_c, prev_b, _))) = (diverged_tip, prev_export.as_ref()) {
            if is_descendant_of_prev
                && prev_b == base_oid
                && Command::new("git")
                    .arg("-C")
                    .arg(repo_root)
                    .args(["merge-base", "--is-ancestor", prev_c, tip])
                    .status()
                    .map(|s| s.success())
                    .unwrap_or(false)
            {
                prev_c.as_str()
            } else {
                base_oid
            }
        } else {
            base_oid
        };

    for rel_path in touched_paths {
        has_updates = true;
        if let Some(sym_target) = view.projected_link(&rel_path)? {
            let bytes = sym_target.as_os_str().as_encoded_bytes();
            let blob_oid = if let Some(ref repo) = gix_repo {
                match repo.write_blob(bytes) {
                    Ok(id) => id.to_string(),
                    Err(_) => hash_object_subprocess(repo_root, bytes)?,
                }
            } else {
                hash_object_subprocess(repo_root, bytes)?
            };
            index_info_payload.extend_from_slice(b"120000 ");
            index_info_payload.extend_from_slice(blob_oid.as_bytes());
            index_info_payload.push(b'\t');
            index_info_payload.extend_from_slice(rel_path.as_bytes());
            index_info_payload.push(0);
            continue;
        }
        match view.read_file(&rel_path)? {
            None => {
                if let Some(tip_oid) = diverged_tip {
                    let base_entry =
                        vepo_direct::read_file_from_git_oid(repo_root, merge_base_oid, &rel_path)?;
                    let tip_entry =
                        vepo_direct::read_file_from_git_oid(repo_root, tip_oid, &rel_path)?;
                    if tip_entry.is_some() && tip_entry != base_entry {
                        return Err(GitError::GitCmd(format!(
                            "append conflict on `{rel_path}`: deleted by Delta but modified on target branch tip"
                        )));
                    }
                }
                index_info_payload
                    .extend_from_slice(b"0 0000000000000000000000000000000000000000\t");
                index_info_payload.extend_from_slice(rel_path.as_bytes());
                index_info_payload.push(0);
            }
            Some((mut bytes, mut executable)) => {
                if let Some(tip_oid) = diverged_tip {
                    let base_entry =
                        vepo_direct::read_file_from_git_oid(repo_root, merge_base_oid, &rel_path)?;
                    let tip_entry =
                        vepo_direct::read_file_from_git_oid(repo_root, tip_oid, &rel_path)?;
                    if tip_entry != base_entry {
                        match (&base_entry, &tip_entry) {
                            (Some((b_bytes, _)), Some((t_bytes, t_exec))) => {
                                if t_bytes != &bytes {
                                    let f_base = NamedTempFile::new()?;
                                    let f_tip = NamedTempFile::new()?;
                                    let f_delta = NamedTempFile::new()?;
                                    std::fs::write(f_base.path(), b_bytes)?;
                                    std::fs::write(f_tip.path(), t_bytes)?;
                                    std::fs::write(f_delta.path(), &bytes)?;
                                    let gm = Command::new("git")
                                        .args(["merge-file", "-p"])
                                        .arg(f_tip.path())
                                        .arg(f_base.path())
                                        .arg(f_delta.path())
                                        .output()?;
                                    if !gm.status.success() {
                                        return Err(GitError::GitCmd(format!(
                                            "append conflict on `{rel_path}`: diverged branch tip and Delta both modified overlapping lines"
                                        )));
                                    }
                                    bytes = gm.stdout;
                                    executable = executable || *t_exec;
                                }
                            }
                            (None, Some((t_bytes, _))) if t_bytes != &bytes => {
                                return Err(GitError::GitCmd(format!(
                                    "append conflict on `{rel_path}`: added differently on both branch tip and Delta"
                                )));
                            }
                            (Some(_), None) => {
                                return Err(GitError::GitCmd(format!(
                                    "append conflict on `{rel_path}`: deleted on branch tip but modified by Delta"
                                )));
                            }
                            _ => {}
                        }
                    }
                }
                let blob_oid = if let Some(ref repo) = gix_repo {
                    match repo.write_blob(&bytes) {
                        Ok(id) => id.to_string(),
                        Err(_) => hash_object_subprocess(repo_root, &bytes)?,
                    }
                } else {
                    hash_object_subprocess(repo_root, &bytes)?
                };
                let mode = if executable { "100755" } else { "100644" };
                index_info_payload.extend_from_slice(mode.as_bytes());
                index_info_payload.push(b' ');
                index_info_payload.extend_from_slice(blob_oid.as_bytes());
                index_info_payload.push(b'\t');
                index_info_payload.extend_from_slice(rel_path.as_bytes());
                index_info_payload.push(0);
            }
        }
    }

    if has_updates {
        let mut child = Command::new("git")
            .arg("-C")
            .arg(repo_root)
            .args(["update-index", "-z", "--index-info"])
            .env("GIT_INDEX_FILE", idx_path.as_str())
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()?;
        if let Some(mut stdin) = child.stdin.take() {
            stdin.write_all(&index_info_payload)?;
        }
        let out = child.wait_with_output()?;
        if !out.status.success() {
            return Err(GitError::GitCmd(
                String::from_utf8_lossy(&out.stderr).trim().to_string(),
            ));
        }
    }

    let tree_oid = run_git(repo_root, &["write-tree"], &env)?;
    let parent_oid = if append {
        existing_ref.as_deref().unwrap_or(base_oid)
    } else {
        base_oid
    };
    let mut commit_args: Vec<&str> = vec!["commit-tree", &tree_oid, "-p", parent_oid];
    for ep in &resolved_extra_parents {
        if ep.as_str() != parent_oid {
            commit_args.push("-p");
            commit_args.push(ep.as_str());
        }
    }
    commit_args.push("-m");
    commit_args.push(commit_message);
    let commit_oid = run_git(repo_root, &commit_args, &env)?;

    // Atomic compare-and-swap update-ref when not forcing
    if !force {
        let old_val = existing_ref
            .as_deref()
            .unwrap_or("0000000000000000000000000000000000000000");
        run_git(
            repo_root,
            &["update-ref", &ref_name, &commit_oid, old_val],
            &[],
        )?;
    } else {
        run_git(repo_root, &["update-ref", &ref_name, &commit_oid], &[])?;
    }

    write_export_marker(repo_root, branch_name, &commit_oid, base_oid, delta_id);
    let _ = std::fs::remove_file(&idx_path);
    Ok(commit_oid)
}

fn export_marker_path(repo_root: &Path, branch_name: &str) -> std::path::PathBuf {
    let key = blake3::hash(branch_name.as_bytes()).to_hex();
    repo_root
        .join(".vepo")
        .join("exports")
        .join(format!("{}.state", &key[..24]))
}

/// Triple-pinned publication target `(repo_identity, symbolic_branch_ref, head_oid)` (§3.6 & §9 #4).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PublishTargetPin {
    pub repo_identity: String,
    pub symbolic_branch_ref: Option<String>,
    pub head_oid: String,
}

#[derive(Debug, thiserror::Error)]
pub enum PublishCasError {
    #[error("branch switched concurrently (expected {expected:?}, found {actual:?})")]
    BranchMoved {
        expected: Option<String>,
        actual: Option<String>,
    },
    #[error("HEAD moved concurrently (expected {expected}, found {actual})")]
    HeadMoved { expected: String, actual: String },
    #[error("host working tree has dirty tracked files or colliding untracked paths: {0}")]
    DirtyHost(String),
    #[error("ref `{branch}` advanced to {commit_oid} but host checkout sync failed: {reason} (recover with `git reset --hard HEAD` or `vepo doctor`)")]
    SyncIncomplete {
        branch: String,
        commit_oid: String,
        reason: String,
    },
    #[error("git error: {0}")]
    Git(#[from] GitError),
}

/// Capture the triple-pinned host publication identity: `(repo_identity, symbolic_branch_ref, head_oid)`.
pub fn pin_host_head(repo_root: &Path) -> Result<PublishTargetPin, GitError> {
    let canon = std::fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let head_oid = resolve_commit(repo_root, "HEAD")?;
    let symbolic_branch_ref = run_git(repo_root, &["symbolic-ref", "-q", "HEAD"], &[])
        .ok()
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    Ok(PublishTargetPin {
        repo_identity: canon.display().to_string(),
        symbolic_branch_ref,
        head_oid,
    })
}

/// Atomically publish `commit_oid` onto the host repository's pinned `HEAD` (§3.6 & §9 #4):
/// 1. Refuses if host has any dirty tracked files or untracked/ignored collisions with `touched_paths`.
/// 2. Re-checks `(symbolic_branch_ref, head_oid)` before CAS `git update-ref` so a concurrent
///    branch switch at the same commit OID is rejected with `BranchMoved`.
/// 3. Synchronizes the clean host index and working tree; returns `SyncIncomplete` if ref update
///    succeeded but checkout sync failed.
pub fn publish_commit_onto_head_cas(
    repo_root: &Path,
    pin: &PublishTargetPin,
    commit_oid: &str,
    touched_paths: &[String],
) -> Result<String, PublishCasError> {
    // 1. Verify no dirty tracked files in host checkout
    let tracked_status = run_git(
        repo_root,
        &["status", "--porcelain", "--untracked-files=no"],
        &[],
    )?;
    if !tracked_status.trim().is_empty() {
        return Err(PublishCasError::DirtyHost(
            tracked_status
                .lines()
                .take(5)
                .collect::<Vec<_>>()
                .join(", "),
        ));
    }

    // 2. Verify no untracked/ignored file collisions on touched paths that are not tracked at HEAD
    for rel in touched_paths {
        let host_path = repo_root.join(rel);
        if host_path.exists() {
            let tracked =
                run_git(repo_root, &["ls-files", "--error-unmatch", "--", rel], &[]).is_ok();
            if !tracked {
                return Err(PublishCasError::DirtyHost(format!(
                    "untracked/ignored file `{rel}` would be overwritten"
                )));
            }
        }
    }

    // 3. Re-verify symbolic branch and HEAD OID (prevents advancing wrong branch at same OID)
    let now_pin = pin_host_head(repo_root)?;
    if now_pin.symbolic_branch_ref != pin.symbolic_branch_ref {
        return Err(PublishCasError::BranchMoved {
            expected: pin.symbolic_branch_ref.clone(),
            actual: now_pin.symbolic_branch_ref,
        });
    }
    if now_pin.head_oid != pin.head_oid {
        return Err(PublishCasError::HeadMoved {
            expected: pin.head_oid.clone(),
            actual: now_pin.head_oid,
        });
    }

    // 4. Phase 1: atomic CAS ref update
    let target_ref = pin.symbolic_branch_ref.as_deref().unwrap_or("HEAD");
    if let Err(e) = run_git(
        repo_root,
        &["update-ref", target_ref, commit_oid, &pin.head_oid],
        &[],
    ) {
        let after = pin_host_head(repo_root).ok();
        if let Some(a) = after {
            if a.head_oid != pin.head_oid {
                return Err(PublishCasError::HeadMoved {
                    expected: pin.head_oid.clone(),
                    actual: a.head_oid,
                });
            }
        }
        return Err(PublishCasError::Git(e));
    }

    // 5. Phase 2: synchronize clean host index and working tree
    if let Err(e) = run_git(repo_root, &["read-tree", "-u", "--reset", commit_oid], &[]) {
        return Err(PublishCasError::SyncIncomplete {
            branch: target_ref.to_string(),
            commit_oid: commit_oid.to_string(),
            reason: e.to_string(),
        });
    }

    Ok(commit_oid.to_string())
}

/// Mirror a vepo ref as a read-only Git ref under `refs/vepo/<ref_name>` (§1.1, §4.1, §7).
/// Best-effort: returns `Ok(())` if `repo_root` is not a Git repository.
pub fn sync_vepo_ref_mirror(
    repo_root: &Path,
    ref_name: &str,
    commit_oid: &str,
) -> Result<(), GitError> {
    if !repo_root.join(".git").exists() {
        return Ok(());
    }
    let full_ref = format!("refs/vepo/{ref_name}");
    run_git(repo_root, &["update-ref", &full_ref, commit_oid], &[])?;
    Ok(())
}

/// Delete a mirrored read-only Git ref under `refs/vepo/<ref_name>`.
pub fn delete_vepo_ref_mirror(repo_root: &Path, ref_name: &str) {
    if !repo_root.join(".git").exists() {
        return;
    }
    let full_ref = format!("refs/vepo/{ref_name}");
    let _ = run_git(repo_root, &["update-ref", "-d", &full_ref], &[]);
}

pub fn read_export_marker(
    repo_root: &Path,
    branch_name: &str,
) -> Option<(String, String, Option<String>)> {
    let raw = std::fs::read_to_string(export_marker_path(repo_root, branch_name)).ok()?;
    let mut lines = raw.lines();
    let commit = lines.next()?.trim().to_string();
    let base = lines.next()?.trim().to_string();
    let delta_id = lines
        .next()
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty());
    if commit.is_empty() || base.is_empty() {
        return None;
    }
    Some((commit, base, delta_id))
}

fn write_export_marker(
    repo_root: &Path,
    branch_name: &str,
    commit_oid: &str,
    base_oid: &str,
    delta_id: Option<&str>,
) {
    let vepo_dir = repo_root.join(".vepo");
    if !vepo_dir.is_dir() {
        return;
    }
    let p = export_marker_path(repo_root, branch_name);
    if let Some(parent) = p.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let did = delta_id.unwrap_or("");
    let _ = std::fs::write(
        &p,
        format!(
            "{commit_oid}
{base_oid}
{did}
"
        ),
    );
}

// Resolve any Git revision (branch, remote ref like `origin/master`, tag, or SHA) to its 40-char commit OID.
pub fn resolve_commit(repo_root: &Path, rev: &str) -> Result<String, GitError> {
    let spec = format!("{rev}^{{commit}}");
    run_git(repo_root, &["rev-parse", "--verify", &spec], &[])
}

fn hash_object_subprocess(repo_root: &Path, bytes: &[u8]) -> Result<String, GitError> {
    let mut child = Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["hash-object", "-w", "--stdin"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()?;
    if let Some(mut stdin) = child.stdin.take() {
        stdin.write_all(bytes)?;
    }
    let out = child.wait_with_output()?;
    if !out.status.success() {
        return Err(GitError::GitCmd(
            String::from_utf8_lossy(&out.stderr).trim().to_string(),
        ));
    }
    Ok(String::from_utf8_lossy(&out.stdout).trim().to_string())
}

/// Write a single-parent commit for `view` on top of `base_oid` entirely in-process (gitoxide),
/// without touching any ref, index or working tree. Returns the new commit's hex OID.
///
/// This is the fast path for `vepo land`: it replaces a `git fast-import` subprocess, so landing
/// costs one `git merge --ff-only` spawn, the same as landing a branch with plain Git.
pub fn write_commit_in_process(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    author_name: &str,
    author_email: &str,
    unix_seconds: i64,
    message: &str,
) -> Result<String, GitError> {
    use gix::object::tree::EntryKind;
    let err = |e: &dyn std::fmt::Display| GitError::GitCmd(format!("in-process commit: {e}"));
    let repo = gix::open(repo_root).map_err(|e| err(&e))?;
    let base = gix::ObjectId::from_hex(base_oid.as_bytes()).map_err(|e| err(&e))?;
    let base_commit = repo.find_commit(base).map_err(|e| err(&e))?;
    let base_tree = base_commit.tree_id().map_err(|e| err(&e))?;
    let mut editor = repo.edit_tree(base_tree).map_err(|e| err(&e))?;
    for rel_path in view.touched_paths() {
        if let Some(target) = view.projected_link(&rel_path)? {
            let id = repo
                .write_blob(target.as_os_str().as_encoded_bytes())
                .map_err(|e| err(&e))?;
            editor
                .upsert(rel_path.as_str(), EntryKind::Link, id)
                .map_err(|e| err(&e))?;
            continue;
        }
        match view.read_file(&rel_path)? {
            None => {
                editor.remove(rel_path.as_str()).map_err(|e| err(&e))?;
            }
            Some((bytes, executable)) => {
                let id = repo.write_blob(&bytes).map_err(|e| err(&e))?;
                let kind = if executable {
                    EntryKind::BlobExecutable
                } else {
                    EntryKind::Blob
                };
                editor
                    .upsert(rel_path.as_str(), kind, id)
                    .map_err(|e| err(&e))?;
            }
        }
    }
    let tree = editor.write().map_err(|e| err(&e))?.detach();
    let sig = gix::actor::Signature {
        name: author_name.into(),
        email: author_email.into(),
        time: gix::date::Time {
            seconds: unix_seconds,
            offset: 0,
            sign: gix::date::time::Sign::Plus,
        },
    };
    // Byte-identical to the `git fast-import` path: the message is stored exactly as given.
    let msg = message.to_string();
    let commit = gix::objs::Commit {
        tree,
        parents: std::iter::once(base).collect(),
        author: sig.clone(),
        committer: sig,
        encoding: None,
        message: msg.into(),
        extra_headers: Vec::new(),
    };
    let id = repo.write_object(&commit).map_err(|e| err(&e))?;
    Ok(id.to_string())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;
    use tempfile::TempDir;
    use vepo_core::{BaseRef, Provenance, VepoStore};

    #[test]
    fn exports_delta_to_real_git_branch_without_touching_working_tree() {
        let dir = TempDir::new().unwrap();
        let root = dir.path();

        run_git(root, &["init", "-b", "main"], &[]).unwrap();
        run_git(root, &["config", "user.email", "vepo@test.local"], &[]).unwrap();
        run_git(root, &["config", "user.name", "vepo"], &[]).unwrap();

        fs::write(root.join("lib.ts"), "export function one() { return 1; }\n").unwrap();
        run_git(root, &["add", "lib.ts"], &[]).unwrap();
        run_git(root, &["commit", "-m", "initial"], &[]).unwrap();
        let head = current_head(root).unwrap();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("feat"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: head.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();

        let d1 = VirtualView::edit_file(
            &store,
            root,
            &d0,
            Some("feat"),
            "lib.ts",
            Some(b"export function one() { return 1; }\n\nexport function two() { return 2; }\n"),
            None,
            "agent",
            "add two()",
        )
        .unwrap();

        // Bug #4 regression: dirty uncommitted secret in working tree MUST NOT leak into export!
        fs::write(
            root.join("lib.ts"),
            "// SECRET LOCAL WIP\nexport function one() { return 1; }\n",
        )
        .unwrap();

        let view = VirtualView::for_delta(root, &d1, store.cas());
        let commit_oid =
            export_to_branch(root, &view, &head, "vepo/feat", "Add two()", false).unwrap();
        assert_eq!(commit_oid.len(), 40);

        // Exported branch has two() AND does NOT contain SECRET LOCAL WIP!
        let exported = run_git(root, &["show", "vepo/feat:lib.ts"], &[]).unwrap();
        assert!(exported.contains("export function two()"));
        assert!(!exported.contains("SECRET LOCAL WIP"));
    }

    fn init_test_repo() -> (TempDir, String) {
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        run_git(root, &["init", "-b", "main"], &[]).unwrap();
        run_git(root, &["config", "user.email", "vepo@test.local"], &[]).unwrap();
        run_git(root, &["config", "user.name", "vepo"], &[]).unwrap();
        fs::write(root.join("base.txt"), "base v1\n").unwrap();
        run_git(root, &["add", "base.txt"], &[]).unwrap();
        run_git(root, &["commit", "-m", "initial"], &[]).unwrap();
        let base_oid = current_head(root).unwrap();
        (dir, base_oid)
    }

    fn commit_parents(root: &Path, oid: &str) -> Vec<String> {
        let out = run_git(root, &["rev-list", "--parents", "-n", "1", oid], &[]).unwrap();
        out.split_whitespace()
            .skip(1)
            .map(ToString::to_string)
            .collect()
    }

    #[test]
    fn append_merge_parent_base_rejects_omitted_tip_files_and_preserves_ref() {
        let (dir, base_oid) = init_test_repo();
        let root = dir.path();

        // Independently advance target branch with a disjoint file.
        run_git(root, &["checkout", "-b", "vepo/feat"], &[]).unwrap();
        fs::write(root.join("tip_only.txt"), "from branch tip\n").unwrap();
        run_git(root, &["add", "tip_only.txt"], &[]).unwrap();
        run_git(root, &["commit", "-m", "tip commit"], &[]).unwrap();
        let tip_oid = current_head(root).unwrap();
        run_git(root, &["checkout", "main"], &[]).unwrap();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("feat"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: base_oid.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let d1 = VirtualView::edit_file(
            &store,
            root,
            &d0,
            Some("feat"),
            "delta_only.txt",
            Some(b"from delta\n"),
            None,
            "agent",
            "add delta_only.txt",
        )
        .unwrap();

        let view = VirtualView::for_delta(root, &d1, store.cas());
        let err = export_to_branch_with_parents(
            root,
            &view,
            &base_oid,
            "vepo/feat",
            "append with base merge parent",
            false,
            true,
            Some(d1.id.as_str()),
            false,
            std::slice::from_ref(&base_oid),
        )
        .expect_err(
            "must reject ambiguous --append --merge-parent <base_oid> that would drop tip_only.txt",
        );

        let msg = err.to_string();
        assert!(
            msg.contains("--append --merge-parent") && msg.contains("tip_only.txt"),
            "unexpected error message: {msg}"
        );

        // Branch ref must remain untouched at tip_oid.
        let ref_after = run_git(root, &["rev-parse", "refs/heads/vepo/feat"], &[]).unwrap();
        assert_eq!(ref_after, tip_oid);
    }

    #[test]
    fn append_merge_parent_base_allows_covered_tip_diff_and_self_supersede() {
        let (dir, base_oid) = init_test_repo();
        let root = dir.path();

        // Case 1: tip only modifies base.txt, which is also touched by the delta.
        run_git(root, &["checkout", "-b", "vepo/covered"], &[]).unwrap();
        fs::write(root.join("base.txt"), "tip version\n").unwrap();
        run_git(root, &["add", "base.txt"], &[]).unwrap();
        run_git(root, &["commit", "-m", "tip modifies base.txt"], &[]).unwrap();
        let tip_oid = current_head(root).unwrap();
        run_git(root, &["checkout", "main"], &[]).unwrap();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("covered"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: base_oid.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let d1 = VirtualView::edit_file(
            &store,
            root,
            &d0,
            Some("covered"),
            "base.txt",
            Some(b"delta version\n"),
            None,
            "agent",
            "update base.txt",
        )
        .unwrap();

        let view1 = VirtualView::for_delta(root, &d1, store.cas());
        let c1 = export_to_branch_with_parents(
            root,
            &view1,
            &base_oid,
            "vepo/covered",
            "covered append merge",
            false,
            true,
            Some(d1.id.as_str()),
            false,
            std::slice::from_ref(&base_oid),
        )
        .unwrap();
        assert_eq!(commit_parents(root, &c1), vec![tip_oid, base_oid.clone()]);
        assert_eq!(
            run_git(root, &["show", "vepo/covered:base.txt"], &[]).unwrap(),
            "delta version"
        );

        // Case 2: self_supersede (exporting descendant delta on same base with export marker).
        let d2 = VirtualView::edit_file(
            &store,
            root,
            &d1,
            Some("covered"),
            "extra.txt",
            Some(b"second delta\n"),
            None,
            "agent",
            "add extra.txt",
        )
        .unwrap();
        let view2 = VirtualView::for_delta(root, &d2, store.cas());
        let c2 = export_to_branch_with_parents(
            root,
            &view2,
            &base_oid,
            "vepo/covered",
            "self supersede append merge",
            false,
            true,
            Some(d2.id.as_str()),
            true,
            std::slice::from_ref(&base_oid),
        )
        .unwrap();
        assert_eq!(commit_parents(root, &c2), vec![c1, base_oid]);
        assert_eq!(
            run_git(root, &["show", "vepo/covered:extra.txt"], &[]).unwrap(),
            "second delta"
        );
    }

    #[test]
    fn duplicate_merge_parent_matching_first_parent_is_deduplicated() {
        let (dir, base_oid) = init_test_repo();
        let root = dir.path();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("dedup"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: base_oid.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let d1 = VirtualView::edit_file(
            &store,
            root,
            &d0,
            Some("dedup"),
            "file.txt",
            Some(b"hello\n"),
            None,
            "agent",
            "add file.txt",
        )
        .unwrap();

        let view = VirtualView::for_delta(root, &d1, store.cas());
        let c1 = export_to_branch_with_parents(
            root,
            &view,
            &base_oid,
            "vepo/dedup",
            "dedup first parent",
            false,
            false,
            Some(d1.id.as_str()),
            false,
            &[base_oid.clone(), base_oid.clone()],
        )
        .unwrap();

        assert_eq!(commit_parents(root, &c1), vec![base_oid]);
    }

    #[test]
    fn non_append_merge_parent_records_exact_parent_order_and_preserves_delta_tree() {
        let (dir, base_oid) = init_test_repo();
        let root = dir.path();

        // Create an unrelated side commit to use as --merge-parent.
        run_git(root, &["checkout", "-b", "side"], &[]).unwrap();
        fs::write(root.join("side.txt"), "from side\n").unwrap();
        run_git(root, &["add", "side.txt"], &[]).unwrap();
        run_git(root, &["commit", "-m", "side commit"], &[]).unwrap();
        let other_oid = current_head(root).unwrap();
        run_git(root, &["checkout", "main"], &[]).unwrap();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("merge-order"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: base_oid.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let d1 = VirtualView::edit_file(
            &store,
            root,
            &d0,
            Some("merge-order"),
            "delta.txt",
            Some(b"delta content\n"),
            None,
            "agent",
            "add delta.txt",
        )
        .unwrap();

        let view = VirtualView::for_delta(root, &d1, store.cas());
        let commit_oid = export_to_branch_with_parents(
            root,
            &view,
            &base_oid,
            "vepo/merge-order",
            "non-append merge parent",
            false,
            false,
            Some(d1.id.as_str()),
            false,
            std::slice::from_ref(&other_oid),
        )
        .unwrap();

        assert_eq!(commit_parents(root, &commit_oid), vec![base_oid, other_oid]);
        assert_eq!(
            run_git(root, &["show", "vepo/merge-order:delta.txt"], &[]).unwrap(),
            "delta content"
        );
        assert_eq!(
            run_git(root, &["show", "vepo/merge-order:base.txt"], &[]).unwrap(),
            "base v1"
        );
        assert!(
            run_git(root, &["show", "vepo/merge-order:side.txt"], &[]).is_err(),
            "non-append export should preserve delta tree (base ⊕ delta), not pull side.txt"
        );
    }

    #[test]
    fn ordinary_append_on_diverged_branch_preserves_disjoint_first_parent_files() {
        let (dir, base_oid) = init_test_repo();
        let root = dir.path();

        run_git(root, &["checkout", "-b", "vepo/append"], &[]).unwrap();
        fs::write(root.join("tip_only.txt"), "keep me\n").unwrap();
        run_git(root, &["add", "tip_only.txt"], &[]).unwrap();
        run_git(root, &["commit", "-m", "independent tip commit"], &[]).unwrap();
        let tip_oid = current_head(root).unwrap();
        run_git(root, &["checkout", "main"], &[]).unwrap();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("append"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: base_oid.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let d1 = VirtualView::edit_file(
            &store,
            root,
            &d0,
            Some("append"),
            "delta_only.txt",
            Some(b"from delta\n"),
            None,
            "agent",
            "add delta_only.txt",
        )
        .unwrap();

        let view = VirtualView::for_delta(root, &d1, store.cas());
        let commit_oid = export_to_branch_with_parents(
            root,
            &view,
            &base_oid,
            "vepo/append",
            "ordinary append on diverged branch",
            false,
            true,
            Some(d1.id.as_str()),
            false,
            &[],
        )
        .unwrap();

        assert_eq!(commit_parents(root, &commit_oid), vec![tip_oid]);
        assert_eq!(
            run_git(root, &["show", "vepo/append:tip_only.txt"], &[]).unwrap(),
            "keep me"
        );
        assert_eq!(
            run_git(root, &["show", "vepo/append:delta_only.txt"], &[]).unwrap(),
            "from delta"
        );
    }

    #[test]
    fn publish_cas_rejects_branch_switch_at_same_oid_and_dirty_host() {
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        run_git(root, &["init", "-b", "main"], &[]).unwrap();
        run_git(root, &["config", "user.email", "t@e.com"], &[]).unwrap();
        run_git(root, &["config", "user.name", "Test"], &[]).unwrap();
        std::fs::write(root.join("a.txt"), "hello\n").unwrap();
        run_git(root, &["add", "."], &[]).unwrap();
        run_git(root, &["commit", "-m", "init"], &[]).unwrap();

        let pin = pin_host_head(root).unwrap();
        assert_eq!(pin.symbolic_branch_ref.as_deref(), Some("refs/heads/main"));

        // Switch to a different branch at the EXACT SAME commit OID
        run_git(root, &["checkout", "-b", "other"], &[]).unwrap();
        let err = publish_commit_onto_head_cas(root, &pin, &pin.head_oid, &[]).unwrap_err();
        assert!(
            matches!(err, PublishCasError::BranchMoved { .. }),
            "expected BranchMoved, got {err:?}"
        );

        // Switch back to main and dirty a tracked file
        run_git(root, &["checkout", "main"], &[]).unwrap();
        std::fs::write(root.join("a.txt"), "dirty\n").unwrap();
        let err = publish_commit_onto_head_cas(root, &pin, &pin.head_oid, &[]).unwrap_err();
        assert!(
            matches!(err, PublishCasError::DirtyHost(_)),
            "expected DirtyHost, got {err:?}"
        );
    }

    #[test]
    fn export_force_refuses_checked_out_branch() {
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        run_git(root, &["init", "-b", "main"], &[]).unwrap();
        run_git(root, &["config", "user.email", "t@e.com"], &[]).unwrap();
        run_git(root, &["config", "user.name", "Test"], &[]).unwrap();
        std::fs::write(root.join("a.txt"), "hello\n").unwrap();
        run_git(root, &["add", "."], &[]).unwrap();
        run_git(root, &["commit", "-m", "init"], &[]).unwrap();
        let base_oid = resolve_commit(root, "HEAD").unwrap();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("x"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: base_oid.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view = VirtualView::for_delta(root, &d0, store.cas());
        let err = export_to_branch_with_parents(
            root,
            &view,
            &base_oid,
            "main",
            "should fail",
            true,
            false,
            Some(d0.id.as_str()),
            false,
            &[],
        )
        .unwrap_err();
        assert!(err.to_string().contains("checked-out branch"));
    }
}

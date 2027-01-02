mod compat;
mod head_transaction;
pub use compat::{
    export_to_branch, export_to_branch_opts, export_to_branch_with_lineage,
    export_to_branch_with_parents, read_export_marker,
};
pub mod advance;
pub mod ancestry;
pub mod publish;
pub mod read_target;
pub mod status;
mod tree;

use std::path::Path;
use std::process::Command;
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

fn run_git(repo_root: &Path, args: &[&str]) -> Result<String, GitError> {
    let mut cmd = Command::new("git");
    cmd.arg("-C").arg(repo_root).args(args);
    let out = cmd.output()?;
    if !out.status.success() {
        return Err(GitError::GitCmd(
            String::from_utf8_lossy(&out.stderr).trim().to_string(),
        ));
    }
    Ok(String::from_utf8_lossy(&out.stdout).trim().to_string())
}

// Git replacement refs are local overlays. Even an empty Delta must start
// from the raw pinned tree, where there are no leaf reads to catch a mismatch.
fn publication_repo(root: &Path) -> Result<gix::Repository, GitError> {
    let mut repo = gix::open(root).map_err(tree::error)?;
    repo.objects.ignore_replacements = true;
    Ok(repo)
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
        if line.is_empty() || line.starts_with('#') || line.starts_with('^') {
            continue;
        }
        if let Some((oid, name)) = line.split_once(' ') {
            if name == ref_name && is_hex_oid(oid) {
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
        // Git ref names may end in Unicode whitespace.
        let trimmed = cur.trim_ascii();
        if is_hex_oid(trimmed) {
            return Some(trimmed.to_string());
        }
        let ref_name = trimmed.strip_prefix("ref:")?.trim_ascii();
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

#[allow(clippy::too_many_arguments)]
fn export_with_prior(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
    append: bool,
    delta_id: Option<&str>,
    prior: Option<ExportMarker>,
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
    if let Ok(wt_out) = run_git(repo_root, &["worktree", "list", "--porcelain"]) {
        let needle = format!("branch {ref_name}");
        if wt_out.lines().any(|l| l.trim() == needle) {
            return Err(GitError::GitCmd(format!(
                "refusing to export onto checked-out branch `{branch_name}` (checked out in host or linked worktree; would desync working tree/index); use `vepo land` instead"
            )));
        }
    }
    // Check if branch already exists and moved past base_oid
    let existing_ref = run_git(repo_root, &["rev-parse", "--verify", &ref_name]).ok();
    if let Some(ref existing_oid) = existing_ref {
        if !force && !append && existing_oid != base_oid {
            return Err(GitError::GitCmd(format!(
                "refusing to overwrite existing branch `{branch_name}` at {} (expected base {base_oid}); pass --append for a fast-forward follow-up commit or --force to override",
                &existing_oid[..existing_oid.len().min(12)]
            )));
        }
    }

    // Only a previous tree built entirely from this Delta lineage can
    // supersede the branch. A merged export may contain independent work.
    let prior = prior.filter(|m| append && m.base == base_oid && m.source == Source::Delta);
    let self_supersede = prior
        .as_ref()
        .is_some_and(|m| Some(&m.commit) == existing_ref.as_ref());

    let basis = match existing_ref.as_deref() {
        Some(tip) if append && !self_supersede && tip != base_oid => {
            if resolved_extra_parents.iter().any(|p| p == base_oid) {
                tree::Basis::Integrated {
                    base: base_oid,
                    tip,
                }
            } else {
                // Outside commits after a previous pure export are relative to it.
                let base = prior
                    .as_ref()
                    .filter(|m| {
                        Command::new("git")
                            .arg("-C")
                            .arg(repo_root)
                            .args(["merge-base", "--is-ancestor", &m.commit, tip])
                            .status()
                            .is_ok_and(|s| s.success())
                    })
                    .map_or(base_oid, |m| m.commit.as_str());
                tree::Basis::Append { base, tip }
            }
        }
        _ => tree::Basis::Delta(base_oid),
    };
    let repo = publication_repo(repo_root)?;
    let tree_oid = tree::build(&repo, view, basis)?.to_string();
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
    let commit_oid = run_git(repo_root, &commit_args)?;

    // Atomic compare-and-swap update-ref when not forcing
    if !force {
        let old_val = existing_ref
            .as_deref()
            .unwrap_or("0000000000000000000000000000000000000000");
        run_git(repo_root, &["update-ref", &ref_name, &commit_oid, old_val])?;
    } else {
        run_git(repo_root, &["update-ref", &ref_name, &commit_oid])?;
    }

    let source = if matches!(basis, tree::Basis::Append { .. }) {
        Source::Merged
    } else {
        Source::Delta
    };
    write_export_marker(
        repo_root,
        branch_name,
        &commit_oid,
        base_oid,
        delta_id,
        source,
    );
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
    #[error("SYNC_INCOMPLETE: ref `{branch}` advanced to {commit_oid} but host checkout sync failed: {reason}. Inspect `git status` and preserve local changes before recovery.")]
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
    let head_oid = head_transaction::host_head(repo_root)?;
    let branch = head_transaction::host_git(repo_root)
        .args(["symbolic-ref", "-q", "HEAD"])
        .output()?;
    let symbolic_branch_ref = match branch.status.code() {
        Some(0) => {
            let name = std::str::from_utf8(&branch.stdout)
                .map_err(|_| GitError::GitCmd("HEAD branch is not valid UTF-8".into()))?
                .trim_end_matches(['\n', '\r']);
            if !name.starts_with("refs/heads/") {
                return Err(GitError::GitCmd("HEAD must point to a local branch".into()));
            }
            Some(name.to_owned())
        }
        Some(1) => None, // detached HEAD
        _ => {
            return Err(GitError::GitCmd(
                String::from_utf8_lossy(&branch.stderr).into_owned(),
            ))
        }
    };
    Ok(PublishTargetPin {
        repo_identity: canon.display().to_string(),
        symbolic_branch_ref,
        head_oid,
    })
}

/// Atomically publish `commit_oid` onto the host repository's pinned `HEAD` (§3.6 & §9 #4):
/// 1. Refuses if host has any dirty tracked files or untracked/ignored collisions with `touched_paths`.
/// 2. Re-checks the pinned branch under Git’s prepared HEAD transaction, including
///    branch switches that preserve the OID. Holds the index lock through checkout.
/// 3. Synchronizes the clean host index and working tree; returns `SyncIncomplete` if ref update
///    succeeded but checkout sync failed.
pub fn publish_commit_onto_head_cas(
    repo_root: &Path,
    pin: &PublishTargetPin,
    commit_oid: &str,
    touched_paths: &[String],
) -> Result<String, PublishCasError> {
    head_transaction::publish(repo_root, pin, commit_oid, touched_paths, Checkout::Strict)
}

/// Ordinary land still pins HEAD, but may carry disjoint local edits forward.
pub fn publish_ordinary_onto_head_cas(
    repo_root: &Path,
    pin: &PublishTargetPin,
    commit_oid: &str,
    touched_paths: &[String],
) -> Result<String, PublishCasError> {
    head_transaction::publish(
        repo_root,
        pin,
        commit_oid,
        touched_paths,
        Checkout::Ordinary,
    )
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Checkout {
    Strict,
    Ordinary,
}

fn require_clean<'a>(
    repo_root: &Path,
    touched_paths: &'a [String],
    mode: Checkout,
) -> Result<Vec<&'a str>, PublishCasError> {
    let check_tracked = |paths: &[String]| -> Result<(), PublishCasError> {
        let mut args = vec![
            "--literal-pathspecs",
            "--no-optional-locks",
            "status",
            "--porcelain",
            "--untracked-files=no",
            "--",
        ];
        args.extend(paths.iter().map(String::as_str));
        let tracked_status = head_transaction::run_host_git(repo_root, &args)?;
        if !tracked_status.is_empty() {
            return Err(PublishCasError::DirtyHost(format!(
                "local changes: {}",
                tracked_status
                    .lines()
                    .take(5)
                    .collect::<Vec<_>>()
                    .join(", ")
            )));
        }
        Ok(())
    };
    match mode {
        Checkout::Strict => check_tracked(&[])?,
        Checkout::Ordinary => {
            // Bound the command line for large changes and long literal names.
            for paths in touched_paths.chunks(32) {
                check_tracked(paths)?;
            }
        }
    }

    // A directory pathspec can absorb a child pathspec, so query actual
    // directories separately. Never grant this exception to a symlink.
    let mut directories = Vec::new();
    let mut existing = Vec::with_capacity(32);
    for path in touched_paths {
        match repo_root.join(path).symlink_metadata() {
            Ok(meta) if meta.is_dir() => {
                require_tracked(repo_root, &[path.as_str()], true)?;
                require_directory_clear(repo_root, path)
                    .map_err(|e| PublishCasError::DirtyHost(e.to_string()))?;
                directories.push(path.as_str());
            }
            Ok(_) => {
                existing.push(path.as_str());
                if existing.len() == 32 {
                    require_tracked(repo_root, &existing, false)?;
                    existing.clear();
                }
            }
            // A tracked file can be replaced by a directory with new children.
            Err(e)
                if matches!(
                    e.kind(),
                    std::io::ErrorKind::NotFound | std::io::ErrorKind::NotADirectory
                ) => {}
            Err(e) => return Err(GitError::Io(e).into()),
        }
    }
    if !existing.is_empty() {
        require_tracked(repo_root, &existing, false)?;
    }
    Ok(directories)
}

// read-tree can replace a tracked directory even if it contains ignored
// children. Omit --exclude-standard deliberately and include empty dirs.
fn require_directory_clear(root: &Path, path: &str) -> Result<(), GitError> {
    if !root.join(path).symlink_metadata()?.is_dir() {
        return Err(GitError::GitCmd(format!("directory changed: {path}")));
    }
    let out = head_transaction::host_git(root)
        .args([
            "--literal-pathspecs",
            "ls-files",
            "--others",
            "--directory",
            "-z",
            "--",
            path,
        ])
        .output()?;
    if !out.status.success() || !out.stderr.is_empty() {
        return Err(GitError::GitCmd(format!(
            "cannot inspect directory: {path}"
        )));
    }
    if !out.stdout.is_empty() {
        return Err(GitError::GitCmd(format!(
            "untracked or ignored entries under {path} would be overwritten"
        )));
    }
    Ok(())
}

fn require_tracked(root: &Path, paths: &[&str], directory: bool) -> Result<(), PublishCasError> {
    let out = head_transaction::host_git(root)
        .args([
            "--literal-pathspecs",
            "ls-files",
            "--error-unmatch",
            "-z",
            "--",
        ])
        .args(paths)
        .output()
        .map_err(GitError::from)?;
    // Match bytes, including newlines and leading or trailing whitespace.
    // Git can consider a pathspec matched by descendants. A tracked child
    // only authorizes a directory transition, never an existing file.
    let mut records = out.stdout.split(|&byte| byte == 0);
    let _ = records.next_back(); // Only accept complete NUL-terminated records.
    let tracked: std::collections::HashSet<_> = records.collect();
    for path in paths {
        let name = path.as_bytes();
        if tracked.contains(name)
            || (directory
                && tracked.iter().any(|entry| {
                    entry
                        .strip_prefix(name)
                        .is_some_and(|suffix| suffix.starts_with(b"/"))
                }))
        {
            continue;
        }
        return Err(PublishCasError::DirtyHost(format!(
            "untracked/ignored file `{path}` would be overwritten"
        )));
    }
    if !out.status.success() {
        return Err(GitError::GitCmd(String::from_utf8_lossy(&out.stderr).trim().into()).into());
    }
    Ok(())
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
    run_git(repo_root, &["update-ref", &full_ref, commit_oid])?;
    Ok(())
}

/// Delete a mirrored read-only Git ref under `refs/vepo/<ref_name>`.
pub fn delete_vepo_ref_mirror(repo_root: &Path, ref_name: &str) {
    if !repo_root.join(".git").exists() {
        return;
    }
    let full_ref = format!("refs/vepo/{ref_name}");
    let _ = run_git(repo_root, &["update-ref", "-d", &full_ref]);
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Source {
    Delta,
    Merged,
    Legacy,
}

struct ExportMarker {
    commit: String,
    base: String,
    delta: Option<String>,
    source: Source,
}

fn export_marker(repo_root: &Path, branch_name: &str) -> Option<ExportMarker> {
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
    // Keep the first three lines readable by older clients. An earlier
    // writer's marker can establish lineage, never candidate validation.
    let source = match lines.next() {
        Some("checked-delta-v1") => Source::Delta,
        Some("checked-merge-v1") => Source::Merged,
        _ => Source::Legacy,
    };
    Some(ExportMarker {
        commit,
        base,
        delta: delta_id,
        source,
    })
}

fn write_export_marker(
    repo_root: &Path,
    branch_name: &str,
    commit_oid: &str,
    base_oid: &str,
    delta_id: Option<&str>,
    source: Source,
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
    let tag = match source {
        Source::Delta => "checked-delta-v1",
        Source::Merged => "checked-merge-v1",
        Source::Legacy => return,
    };
    let _ = std::fs::write(&p, format!("{commit_oid}\n{base_oid}\n{did}\n{tag}\n"));
}

// Resolve any Git revision (branch, remote ref like `origin/master`, tag, or SHA) to its 40-char commit OID.
pub fn resolve_commit(repo_root: &Path, rev: &str) -> Result<String, GitError> {
    let spec = format!("{rev}^{{commit}}");
    run_git(repo_root, &["rev-parse", "--verify", &spec])
}

/// Project the exact Git tree for a pinned view. This can write blobs and trees
/// to the object database, but never creates a commit or updates a ref.
pub fn delta_tree_id(view: &VirtualView<'_>) -> Result<String, GitError> {
    let base = view
        .base_oid()
        .ok_or_else(|| GitError::GitCmd("tree projection requires a pinned base".into()))?;
    let repo = publication_repo(view.repo_root())?;
    Ok(tree::build(&repo, view, tree::Basis::Delta(base))?.to_string())
}

/// Read a full commit OID's tree without following local replacement refs.
pub fn commit_tree_id(repo_root: &Path, commit_oid: &str) -> Result<String, GitError> {
    let repo = publication_repo(repo_root)?;
    let id = gix::ObjectId::from_hex(commit_oid.as_bytes()).map_err(tree::error)?;
    let commit = repo.find_commit(id).map_err(tree::error)?;
    Ok(commit.tree_id().map_err(tree::error)?.detach().to_string())
}

/// Require a strict path from the pinned tip back to the pinned base.
/// Read actual parent headers, ignoring replacement refs and Git grafts.
/// Stop on missing objects or an inconclusive bounded search.
pub fn require_commit_descendant(repo_root: &Path, base: &str, tip: &str) -> Result<(), GitError> {
    use std::collections::{HashSet, VecDeque};

    let base = gix::ObjectId::from_hex(base.as_bytes()).map_err(tree::error)?;
    let tip = gix::ObjectId::from_hex(tip.as_bytes()).map_err(tree::error)?;
    if tip == base {
        return Err(GitError::GitCmd("tip equals the pinned base".into()));
    }
    let repo = publication_repo(repo_root)?;
    repo.find_commit(base).map_err(tree::error)?;

    // Count edges so even a very wide merge cannot grow the queue without bound.
    let mut remaining = 16_384;
    let mut seen = HashSet::from([tip]);
    let mut pending = VecDeque::from([tip]);
    while let Some(id) = pending.pop_front() {
        let commit = repo.find_commit(id).map_err(tree::error)?;
        for parent in commit.parent_ids() {
            if remaining == 0 {
                return Err(GitError::GitCmd(
                    "commit ancestry search limit reached".into(),
                ));
            }
            remaining -= 1;
            let parent = parent.detach();
            if parent == base {
                return Ok(());
            }
            if seen.insert(parent) {
                pending.push_back(parent);
            }
        }
    }
    Err(GitError::GitCmd(
        "tip does not descend from the pinned base".into(),
    ))
}

/// Write a single-parent commit for `view` on top of `base_oid` entirely in-process (gitoxide),
/// without touching any ref, index or working tree. Returns the new commit's hex OID.
pub fn write_commit_in_process(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    author_name: &str,
    author_email: &str,
    unix_seconds: i64,
    message: &str,
) -> Result<String, GitError> {
    let repo = publication_repo(repo_root)?;
    let base = gix::ObjectId::from_hex(base_oid.as_bytes()).map_err(tree::error)?;
    let tree = tree::build(&repo, view, tree::Basis::Delta(base_oid))?;
    let sig = gix::actor::Signature {
        name: author_name.into(),
        email: author_email.into(),
        time: gix::date::Time {
            seconds: unix_seconds,
            offset: 0,
            sign: gix::date::time::Sign::Plus,
        },
    };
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
    let id = repo.write_object(&commit).map_err(tree::error)?;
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

        run_git(root, &["init", "-b", "main"]).unwrap();
        run_git(root, &["config", "user.email", "vepo@test.local"]).unwrap();
        run_git(root, &["config", "user.name", "vepo"]).unwrap();

        fs::write(root.join("lib.ts"), "export function one() { return 1; }\n").unwrap();
        run_git(root, &["add", "lib.ts"]).unwrap();
        run_git(root, &["commit", "-m", "initial"]).unwrap();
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
        let before = run_git(root, &["show-ref"]).unwrap();
        let projected = delta_tree_id(&view).unwrap();
        assert_ne!(projected, commit_tree_id(root, &head).unwrap());
        assert_eq!(before, run_git(root, &["show-ref"]).unwrap());
        assert!(delta_tree_id(&VirtualView::new(root, &[], store.cas())).is_err());
        assert!(commit_tree_id(root, &projected).is_err());

        let commit_oid =
            export_to_branch(root, &view, &head, "vepo/feat", "Add two()", false).unwrap();
        assert_eq!(commit_oid.len(), 40);
        assert_eq!(projected, commit_tree_id(root, &commit_oid).unwrap());
        assert_eq!(
            projected,
            run_git(root, &["rev-parse", "vepo/feat^{tree}"]).unwrap()
        );

        // Exported branch has two() AND does NOT contain SECRET LOCAL WIP!
        let exported = run_git(root, &["show", "vepo/feat:lib.ts"]).unwrap();
        assert!(exported.contains("export function two()"));
        assert!(!exported.contains("SECRET LOCAL WIP"));
    }

    fn init_test_repo() -> (TempDir, String) {
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        run_git(root, &["init", "-b", "main"]).unwrap();
        run_git(root, &["config", "user.email", "vepo@test.local"]).unwrap();
        run_git(root, &["config", "user.name", "vepo"]).unwrap();
        fs::write(root.join("base.txt"), "base v1\n").unwrap();
        run_git(root, &["add", "base.txt"]).unwrap();
        run_git(root, &["commit", "-m", "initial"]).unwrap();
        let base_oid = current_head(root).unwrap();
        (dir, base_oid)
    }

    #[test]
    fn strict_ancestry_follows_raw_merge_parents_only() {
        let (dir, base) = init_test_repo();
        let root = dir.path();
        let tree = commit_tree_id(root, &base).unwrap();
        let other = run_git(root, &["commit-tree", &tree, "-m", "other root"]).unwrap();
        let child = run_git(root, &["commit-tree", &tree, "-p", &base, "-m", "child"]).unwrap();
        let merge = run_git(
            root,
            &[
                "commit-tree",
                &tree,
                "-p",
                &other,
                "-p",
                &child,
                "-m",
                "merge",
            ],
        )
        .unwrap();

        require_commit_descendant(root, &base, &merge).unwrap();
        assert!(require_commit_descendant(root, &merge, &base).is_err());
        assert!(require_commit_descendant(root, &base, &base).is_err());
        assert!(require_commit_descendant(root, &base[..8], &merge).is_err());
        assert!(require_commit_descendant(root, &base, &tree).is_err());
        run_git(root, &["replace", &other, &child]).unwrap();
        assert!(require_commit_descendant(root, &base, &other).is_err());
    }

    fn commit_parents(root: &Path, oid: &str) -> Vec<String> {
        let out = run_git(root, &["rev-list", "--parents", "-n", "1", oid]).unwrap();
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
        run_git(root, &["checkout", "-b", "vepo/feat"]).unwrap();
        fs::write(root.join("tip_only.txt"), "from branch tip\n").unwrap();
        run_git(root, &["add", "tip_only.txt"]).unwrap();
        run_git(root, &["commit", "-m", "tip commit"]).unwrap();
        let tip_oid = current_head(root).unwrap();
        run_git(root, &["checkout", "main"]).unwrap();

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
        let ref_after = run_git(root, &["rev-parse", "refs/heads/vepo/feat"]).unwrap();
        assert_eq!(ref_after, tip_oid);
    }

    #[test]
    fn append_merge_parent_base_allows_covered_tip_diff_and_self_supersede() {
        let (dir, base_oid) = init_test_repo();
        let root = dir.path();

        // Case 1: tip only modifies base.txt, which is also touched by the delta.
        run_git(root, &["checkout", "-b", "vepo/covered"]).unwrap();
        fs::write(root.join("base.txt"), "tip version\n").unwrap();
        run_git(root, &["add", "base.txt"]).unwrap();
        run_git(root, &["commit", "-m", "tip modifies base.txt"]).unwrap();
        let tip_oid = current_head(root).unwrap();
        run_git(root, &["checkout", "main"]).unwrap();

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
            run_git(root, &["show", "vepo/covered:base.txt"]).unwrap(),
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
            run_git(root, &["show", "vepo/covered:extra.txt"]).unwrap(),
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
        run_git(root, &["checkout", "-b", "side"]).unwrap();
        fs::write(root.join("side.txt"), "from side\n").unwrap();
        run_git(root, &["add", "side.txt"]).unwrap();
        run_git(root, &["commit", "-m", "side commit"]).unwrap();
        let other_oid = current_head(root).unwrap();
        run_git(root, &["checkout", "main"]).unwrap();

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
            run_git(root, &["show", "vepo/merge-order:delta.txt"]).unwrap(),
            "delta content"
        );
        assert_eq!(
            run_git(root, &["show", "vepo/merge-order:base.txt"]).unwrap(),
            "base v1"
        );
        assert!(
            run_git(root, &["show", "vepo/merge-order:side.txt"]).is_err(),
            "non-append export should preserve delta tree (base ⊕ delta), not pull side.txt"
        );
    }

    #[test]
    fn ordinary_append_on_diverged_branch_preserves_disjoint_first_parent_files() {
        let (dir, base_oid) = init_test_repo();
        let root = dir.path();

        run_git(root, &["checkout", "-b", "vepo/append"]).unwrap();
        fs::write(root.join("tip_only.txt"), "keep me\n").unwrap();
        run_git(root, &["add", "tip_only.txt"]).unwrap();
        run_git(root, &["commit", "-m", "independent tip commit"]).unwrap();
        let tip_oid = current_head(root).unwrap();
        run_git(root, &["checkout", "main"]).unwrap();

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
            run_git(root, &["show", "vepo/append:tip_only.txt"]).unwrap(),
            "keep me"
        );
        assert_eq!(
            run_git(root, &["show", "vepo/append:delta_only.txt"]).unwrap(),
            "from delta"
        );
    }

    #[cfg(unix)]
    #[test]
    fn land_batch_checks_every_existing_literal_path_and_preserves_directory_transitions() {
        use std::os::unix::fs::symlink;
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        run_git(root, &["init", "-b", "main"]).unwrap();
        run_git(root, &["config", "user.email", "vepo@test.local"]).unwrap();
        run_git(root, &["config", "user.name", "vepo"]).unwrap();
        fs::write(root.join(".gitignore"), "ignored*\n").unwrap();
        fs::create_dir(root.join("old-dir")).unwrap();
        let mut names: Vec<_> = (0..70).map(|i| format!("file-{i}")).collect();
        names.extend(
            [
                "old-dir/child",
                "one\ntwo",
                " leading and trailing ",
                "-z",
                ":(exclude)*",
                "[abc]",
            ]
            .map(String::from),
        );
        for name in &names {
            fs::write(root.join(name), "initial").unwrap();
        }
        symlink("file-0", root.join("link")).unwrap();
        names.extend(["link".into(), "old-dir".into(), "file-1/new-child".into()]);
        run_git(root, &["add", "."]).unwrap();
        run_git(root, &["commit", "-m", "base"]).unwrap();

        run_git(root, &["check-ignore", "ignored"]).unwrap();
        for mode in [Checkout::Strict, Checkout::Ordinary] {
            let directories = require_clean(root, &names, mode).unwrap();
            assert_eq!(directories, ["old-dir"]);
            let local = root.join("old-dir/ignored");
            fs::write(&local, "local").unwrap();
            // A child can arrive after preflight and before checkout.
            assert!(require_directory_clear(root, directories[0]).is_err());
            assert!(matches!(
                require_clean(root, &names, mode),
                Err(PublishCasError::DirtyHost(_))
            ));
            require_clean(root, &["old-dir/child".into()], mode).unwrap();
            fs::remove_file(&local).unwrap();
            symlink("missing", &local).unwrap();
            assert!(require_directory_clear(root, "old-dir").is_err());
            fs::remove_file(&local).unwrap();
            fs::create_dir(&local).unwrap();
            assert!(require_directory_clear(root, "old-dir").is_err());
            fs::remove_dir(&local).unwrap();
            for (idx, collision) in [(0, "ignored"), (40, "one"), (69, "file-*")] {
                fs::write(root.join(collision), "local").unwrap();
                names.insert(idx, collision.to_owned());
                let err = require_clean(root, &names, mode).unwrap_err();
                assert!(
                    matches!(err, PublishCasError::DirtyHost(ref path) if path.contains(collision)),
                    "{err}"
                );
                names.remove(idx);
                fs::remove_file(root.join(collision)).unwrap();
            }
        }

        run_git(root, &["update-index", "--chmod=+x", "file-50"]).unwrap();
        assert!(matches!(
            require_clean(root, &names, Checkout::Ordinary),
            Err(PublishCasError::DirtyHost(_))
        ));
        run_git(root, &["restore", "--staged", "file-50"]).unwrap();
        fs::remove_file(root.join("link")).unwrap();
        symlink("file-10", root.join("link")).unwrap();
        assert!(matches!(
            require_clean(root, &names, Checkout::Ordinary),
            Err(PublishCasError::DirtyHost(_))
        ));
    }

    #[cfg(unix)]
    fn assert_checkout_pin(name: &std::ffi::OsStr) {
        let dir = TempDir::new().unwrap();
        let root = dir.path().join(name);
        fs::create_dir(&root).unwrap();
        run_git(&root, &["init", "-b", "main"]).unwrap();
        assert!(pin_host_head(&root).is_err(), "unborn HEAD");

        run_git(&root, &["config", "user.email", "vepo@test.local"]).unwrap();
        run_git(&root, &["config", "user.name", "vepo"]).unwrap();
        run_git(&root, &["commit", "--allow-empty", "-m", "initial"]).unwrap();
        let mut expected = PublishTargetPin {
            repo_identity: root.canonicalize().unwrap().display().to_string(),
            symbolic_branch_ref: Some("refs/heads/main".into()),
            head_oid: run_git(&root, &["rev-parse", "--verify", "HEAD^{commit}"]).unwrap(),
        };
        assert_eq!(pin_host_head(&root).unwrap(), expected);
        let sub = root.join("nested");
        fs::create_dir(&sub).unwrap();
        assert!(pin_host_head(&sub).is_err(), "not the checkout root");

        run_git(&root, &["checkout", "--detach"]).unwrap();
        expected.symbolic_branch_ref = None;
        assert_eq!(pin_host_head(&root).unwrap(), expected);
    }

    #[cfg(unix)]
    #[test]
    fn pin_host_head_preserves_embedded_and_trailing_newlines_in_checkout_path() {
        assert_checkout_pin(std::ffi::OsStr::new("checkout\nwith newline\n"));
    }

    // macOS filesystems can reject non-UTF-8 names before Git sees them.
    #[cfg(target_os = "linux")]
    #[test]
    fn pin_host_head_checks_checkout_path_before_lossy_display_conversion() {
        use std::os::unix::ffi::OsStrExt;
        assert_checkout_pin(std::ffi::OsStr::from_bytes(b"checkout-\xff"));
    }

    #[test]
    fn publish_cas_rejects_branch_switch_at_same_oid_and_dirty_host() {
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        run_git(root, &["init", "-b", "main"]).unwrap();
        run_git(root, &["config", "user.email", "t@e.com"]).unwrap();
        run_git(root, &["config", "user.name", "Test"]).unwrap();
        std::fs::write(root.join("a.txt"), "hello\n").unwrap();
        run_git(root, &["add", "."]).unwrap();
        run_git(root, &["commit", "-m", "init"]).unwrap();

        let pin = pin_host_head(root).unwrap();
        assert_eq!(pin.symbolic_branch_ref.as_deref(), Some("refs/heads/main"));

        // Switch to a different branch at the EXACT SAME commit OID
        run_git(root, &["checkout", "-b", "other"]).unwrap();
        let err = publish_commit_onto_head_cas(root, &pin, &pin.head_oid, &[]).unwrap_err();
        assert!(
            matches!(err, PublishCasError::BranchMoved { .. }),
            "expected BranchMoved, got {err:?}"
        );

        // Switch back to main and dirty a tracked file
        run_git(root, &["checkout", "main"]).unwrap();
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
        run_git(root, &["init", "-b", "main"]).unwrap();
        run_git(root, &["config", "user.email", "t@e.com"]).unwrap();
        run_git(root, &["config", "user.name", "Test"]).unwrap();
        std::fs::write(root.join("a.txt"), "hello\n").unwrap();
        run_git(root, &["add", "."]).unwrap();
        run_git(root, &["commit", "-m", "init"]).unwrap();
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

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

/// Return current HEAD commit OID (or "UNBORN" only if the repo genuinely has no commits yet).
pub fn current_head(repo_root: &Path) -> Result<String, GitError> {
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
    let ref_name = format!("refs/heads/{branch_name}");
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

    let tmp_index = NamedTempFile::new()?;
    let idx_path = tmp_index.path().to_string_lossy().to_string();
    std::fs::remove_file(tmp_index.path())?;
    let env = [("GIT_INDEX_FILE", idx_path.as_str())];

    let seed_tree = if append {
        existing_ref.as_deref().unwrap_or(base_oid)
    } else {
        base_oid
    };
    run_git(repo_root, &["read-tree", seed_tree], &env)?;

    let gix_repo = gix::open(repo_root).ok();
    let mut index_info_payload: Vec<u8> = Vec::new();
    let mut has_updates = false;

    let diverged_tip = if append {
        existing_ref.as_deref().filter(|tip| *tip != base_oid)
    } else {
        None
    };

    for rel_path in view.touched_paths() {
        has_updates = true;
        if let Some(sym_target) = view.symlink_target(&rel_path) {
            let bytes = sym_target.as_bytes();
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
                        vepo_direct::read_file_from_git_oid(repo_root, base_oid, &rel_path)?;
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
                        vepo_direct::read_file_from_git_oid(repo_root, base_oid, &rel_path)?;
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
    let commit_oid = run_git(
        repo_root,
        &[
            "commit-tree",
            &tree_oid,
            "-p",
            parent_oid,
            "-m",
            commit_message,
        ],
        &env,
    )?;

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

    let _ = std::fs::remove_file(&idx_path);
    Ok(commit_oid)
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
}

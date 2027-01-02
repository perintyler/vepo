//! Keep Git's index lock throughout guarded publication. A competing checkout
//! can rewrite files before discovering HEAD.lock. Conversely, index.lock alone
//! does not exclude symbolic-ref or a concurrent direct ref update.
use super::{
    is_hex_oid, pin_host_head, require_clean, Checkout, GitError, PublishCasError, PublishTargetPin,
};
use std::fs::File;
use std::io::{BufRead, BufReader, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempPath;

// Do not let a caller's checkout or index override redirect publication
// away from the repository used to construct and verify the candidate.
pub(super) fn host_git(root: &Path) -> Command {
    let mut git = Command::new("git");
    git.arg("-C").arg(root).env("GIT_NO_REPLACE_OBJECTS", "1");
    git
}

pub(super) fn run_host_git(root: &Path, args: &[&str]) -> Result<String, GitError> {
    let out = host_git(root).args(args).output()?;
    if !out.status.success() {
        return Err(GitError::GitCmd(
            String::from_utf8_lossy(&out.stderr).trim().into(),
        ));
    }
    Ok(String::from_utf8_lossy(&out.stdout).trim().into())
}

fn host_probe(root: &Path) -> Result<Command, GitError> {
    for key in [
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_COMMON_DIR",
        "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_NAMESPACE",
    ] {
        if std::env::var_os(key).is_some() {
            return Err(GitError::GitCmd(format!(
                "refusing host publication with {key} set"
            )));
        }
    }
    let mut cmd = host_git(root);
    cmd.args(["rev-parse", "--show-toplevel"]);
    Ok(cmd)
}

fn check_root(root: &Path, top: &[u8]) -> Result<(), GitError> {
    if git_path(top)?.canonicalize()? != root.canonicalize()? {
        return Err(GitError::GitCmd(
            "publication must use the requested host checkout".into(),
        ));
    }
    Ok(())
}

fn require_host(root: &Path) -> Result<(), GitError> {
    let out = host_probe(root)?.output()?;
    if !out.status.success() {
        return Err(GitError::GitCmd(
            "publication must use the requested host checkout".into(),
        ));
    }
    check_root(root, &out.stdout)
}

pub(super) fn host_head(root: &Path) -> Result<String, GitError> {
    let out = host_probe(root)?
        .args(["--verify", "HEAD^{commit}"])
        .output()?;
    if !out.status.success() {
        return Err(GitError::GitCmd(
            String::from_utf8_lossy(&out.stderr).trim().into(),
        ));
    }
    // Only the final line is an OID. Keep the checkout path byte-for-byte,
    // including Git's LF delimiter, for the same validation as the index.
    let invalid = || GitError::GitCmd("expected checkout path and full HEAD object ID".into());
    let bytes = out.stdout.strip_suffix(b"\n").ok_or_else(invalid)?;
    let sep = bytes
        .iter()
        .rposition(|&b| b == b'\n')
        .ok_or_else(invalid)?;
    check_root(root, &bytes[..=sep])?;
    let oid = std::str::from_utf8(&bytes[sep + 1..]).map_err(|_| invalid())?;
    if !is_hex_oid(oid) {
        return Err(invalid());
    }
    Ok(oid.to_owned())
}

fn check_pin(root: &Path, expected: &PublishTargetPin) -> Result<(), PublishCasError> {
    let actual = pin_host_head(root)?;
    if actual.repo_identity != expected.repo_identity {
        return Err(GitError::GitCmd("publication repository changed".into()).into());
    }
    if actual.symbolic_branch_ref != expected.symbolic_branch_ref {
        return Err(PublishCasError::BranchMoved {
            expected: expected.symbolic_branch_ref.clone(),
            actual: actual.symbolic_branch_ref,
        });
    }
    if actual.head_oid != expected.head_oid {
        return Err(PublishCasError::HeadMoved {
            expected: expected.head_oid.clone(),
            actual: actual.head_oid,
        });
    }
    Ok(())
}

// Git dereferences HEAD while preparing the transaction and locks HEAD and
// its referent. Checking the symbolic name *after* prepare closes the equal-OID
// race. A separate symref-verify and branch update in one transaction would
// produce two updates for HEAD, which Git rejects.
fn prepared(
    root: &Path,
    expected: &PublishTargetPin,
    update: Option<(&str, Checkout)>,
    action: impl FnOnce() -> Result<(), GitError>,
) -> Result<(), PublishCasError> {
    if !is_hex_oid(&expected.head_oid) || update.is_some_and(|(id, _)| !is_hex_oid(id)) {
        return Err(GitError::GitCmd("expected full Git object IDs".into()).into());
    }
    // The CLI restores SIGPIPE to its default disposition. UnixStream
    // suppresses SIGPIPE per socket, even if Git exits during a write.
    #[cfg(unix)]
    let (mut input, stdin) = {
        use std::os::{fd::OwnedFd, unix::net::UnixStream};
        let (writer, reader) = UnixStream::pair().map_err(GitError::from)?;
        // Darwin does not use MSG_NOSIGNAL for UnixStream::pair writes.
        #[cfg(target_vendor = "apple")]
        {
            use std::os::fd::AsRawFd;
            let on: libc::c_int = 1;
            // SAFETY: writer owns a live socket and the integer option
            // remains valid for the duration of setsockopt.
            let result = unsafe {
                libc::setsockopt(
                    writer.as_raw_fd(),
                    libc::SOL_SOCKET,
                    libc::SO_NOSIGPIPE,
                    std::ptr::from_ref(&on).cast(),
                    std::mem::size_of_val(&on) as libc::socklen_t,
                )
            };
            if result != 0 {
                return Err(GitError::Io(std::io::Error::last_os_error()).into());
            }
        }
        (writer, Stdio::from(OwnedFd::from(reader)))
    };
    #[cfg(not(unix))]
    let stdin = Stdio::piped();
    let mut cmd = host_git(root);
    cmd.arg("update-ref");
    if let Some((oid, Checkout::Ordinary)) = update {
        cmd.args(["-m", &format!("merge {oid}: Fast-forward")]);
    }
    let mut child = cmd
        .arg("--stdin")
        .stdin(stdin)
        .stdout(Stdio::piped())
        .spawn()
        .map_err(GitError::from)?;
    #[cfg(not(unix))]
    let mut input = child.stdin.take().unwrap();
    let mut output = BufReader::new(child.stdout.take().unwrap());
    let mut prepare = || -> Result<(), GitError> {
        writeln!(input, "start")?;
        match update {
            Some((oid, mode)) => {
                writeln!(input, "update HEAD {oid} {}", expected.head_oid)?;
                // These two operation markers can live only in the ref
                // database (e.g. reftable). Require absence at CAS too.
                let absent = "0".repeat(expected.head_oid.len());
                for state in ["CHERRY_PICK_HEAD", "REVERT_HEAD"] {
                    writeln!(input, "option no-deref")?;
                    writeln!(input, "verify {state} {absent}")?;
                }
                if mode == Checkout::Ordinary {
                    // Match fast-forward bookkeeping in the same transaction.
                    // Never follow ORIG_HEAD into an unrelated branch.
                    writeln!(input, "option no-deref")?;
                    writeln!(input, "update ORIG_HEAD {}", expected.head_oid)?;
                }
            }
            None => writeln!(input, "verify HEAD {}", expected.head_oid)?,
        }
        writeln!(input, "prepare")?;
        for ack in ["start: ok", "prepare: ok"] {
            let mut line = String::new();
            output.read_line(&mut line)?;
            if line.trim_end() != ack {
                return Err(GitError::GitCmd(
                    "git update-ref transaction preparation failed".into(),
                ));
            }
        }
        Ok(())
    };
    let ready = prepare();
    let result = check_pin(root, expected)
        .and_then(|()| ready.map_err(Into::into))
        .and_then(|()| action().map_err(Into::into));
    // Always close stdin and reap the child. EOF aborts an explicit transaction
    // even if an error interrupts the protocol before the final command.
    let sent = result.is_ok().then(|| writeln!(input, "commit"));
    drop(input);
    let mut response = String::new();
    let received = output.read_line(&mut response);
    let exit = child.wait();
    result?;
    // Once commit was sent, losing the pipe or the child does not prove
    // that Git left the branch untouched. Preserve the proposed OID for
    // reconciliation and do not run checkout or report a clean refusal.
    if !matches!(sent, Some(Ok(())))
        || received.is_err()
        || response.trim_end() != "commit: ok"
        || !exit.is_ok_and(|status| status.success())
    {
        if let Some((oid, _)) = update {
            let branch = expected.symbolic_branch_ref.as_deref().unwrap_or("HEAD");
            return Err(GitError::GitCmd(format!(
                "publication of {oid} onto {branch} unconfirmed; inspect the ref and checkout before retrying"
            )).into());
        }
        return Err(GitError::GitCmd("git update-ref verification did not complete".into()).into());
    }
    Ok(())
}

// rev-parse emits a path followed by one LF. Git paths can themselves
// contain whitespace, newlines and (on Unix) arbitrary non-UTF-8 bytes.
fn git_path(stdout: &[u8]) -> Result<&Path, GitError> {
    let bytes = stdout
        .strip_suffix(b"\n")
        .filter(|s| !s.is_empty())
        .ok_or_else(|| GitError::GitCmd("cannot resolve Git path".into()))?;
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStrExt;
        Ok(Path::new(std::ffi::OsStr::from_bytes(bytes)))
    }
    #[cfg(not(unix))]
    {
        std::str::from_utf8(bytes)
            .map(Path::new)
            .map_err(|_| GitError::GitCmd("invalid Git path".into()))
    }
}

struct LockedIndex {
    index: PathBuf,
    lock: TempPath,
}

impl LockedIndex {
    fn acquire(root: &Path) -> Result<Self, GitError> {
        // rev-parse resolves the per-worktree Git directory and any GIT_INDEX_FILE.
        let out = host_git(root)
            .args(["rev-parse", "--git-path", "index"])
            .output()?;
        if !out.status.success() {
            return Err(GitError::GitCmd(
                String::from_utf8_lossy(&out.stderr).into_owned(),
            ));
        }
        let index = root.canonicalize()?.join(git_path(&out.stdout)?);
        let mut lock = index.as_os_str().to_owned();
        lock.push(".lock");
        let mut file = File::create_new(&lock)
            .map_err(|e| GitError::GitCmd(format!("cannot lock host index: {e}")))?;
        let lock = TempPath::try_from_path(lock)?;
        match index.symlink_metadata() {
            Ok(meta) if meta.is_file() => {
                std::io::copy(&mut File::open(&index)?, &mut file)?;
            }
            Ok(_) => return Err(GitError::GitCmd("host index must be a regular file".into())),
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
                // A checkout of the empty tree can have no index.
                drop(file);
                let out = host_git(root)
                    .env("GIT_INDEX_FILE", &*lock)
                    .args(["read-tree", "--empty"])
                    .output()?;
                if !out.status.success() {
                    return Err(GitError::GitCmd(
                        String::from_utf8_lossy(&out.stderr).into_owned(),
                    ));
                }
            }
            Err(e) => return Err(e.into()),
        }
        Ok(Self { index, lock })
    }

    fn checkout(&self, root: &Path, old: &str, new: &str, dry_run: bool) -> Result<(), GitError> {
        // A two-tree transition refuses late changes that --reset would discard.
        let mut cmd = host_git(root);
        cmd.env("GIT_INDEX_FILE", &*self.lock)
            .args(["read-tree", "-m", "-u"]);
        if dry_run {
            cmd.arg("--dry-run");
        }
        let out = cmd.args([old, new]).output()?;
        if !out.status.success() {
            return Err(GitError::GitCmd(
                String::from_utf8_lossy(&out.stderr).into_owned(),
            ));
        }
        Ok(())
    }
}

pub(super) fn publish(
    root: &Path,
    pin: &PublishTargetPin,
    commit: &str,
    paths: &[String],
    mode: Checkout,
) -> Result<String, PublishCasError> {
    require_host(root)?;
    let index = LockedIndex::acquire(root)?;
    check_pin(root, pin)?;
    // A sequencer or paused rebase can have a perfectly clean index.
    // Check the worktree-specific Git directory in both publication modes.
    for state in [
        "MERGE_HEAD",
        "CHERRY_PICK_HEAD",
        "REVERT_HEAD",
        "rebase-merge",
        "rebase-apply",
        "sequencer",
    ] {
        match index.index.with_file_name(state).symlink_metadata() {
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => {}
            Err(e) => return Err(GitError::from(e).into()),
            Ok(_) => {
                return Err(PublishCasError::DirtyHost(format!(
                    "unfinished Git operation ({state})"
                )))
            }
        }
    }
    let directories = require_clean(root, paths, mode)?;
    // Status with --no-optional-locks can verify a clean file without saving
    // its new stat data (e.g. after an identical replacement). Refresh only
    // the locked copy used by both read-tree checks. Ordinary publication
    // permits unrelated edits, so -q leaves dirty entries alone.
    let refresh = host_git(root)
        .env("GIT_INDEX_FILE", &*index.lock)
        .args(["update-index", "-q", "--refresh"])
        .output()
        .map_err(GitError::from)?;
    if !refresh.status.success() {
        return Err(
            GitError::GitCmd(String::from_utf8_lossy(&refresh.stderr).trim().into()).into(),
        );
    }
    prepared(root, pin, Some((commit, mode)), || {
        index.checkout(root, &pin.head_oid, commit, true)
    })?;
    // A direct symbolic-ref can change HEAD in the gap after CAS. Never
    // synchronize a checkout until we have locked and checked the new pin.
    let next = PublishTargetPin {
        head_oid: commit.to_owned(),
        ..pin.clone()
    };
    prepared(root, &next, None, || {
        // Recheck directory replacements after the ref transaction.
        for path in &directories {
            super::require_directory_clear(root, path)?;
        }
        index.checkout(root, &pin.head_oid, commit, false)
    })
    // Do not release index.lock while Git still holds HEAD.lock. A checkout
    // could otherwise update the index and files, then fail to move HEAD.
    .and_then(|()| {
        index
            .lock
            .persist(index.index)
            .map_err(|e| PublishCasError::Git(GitError::Io(e.error)))
    })
    .map_err(|e| PublishCasError::SyncIncomplete {
        branch: pin
            .symbolic_branch_ref
            .clone()
            .unwrap_or_else(|| "HEAD".into()),
        commit_oid: commit.to_owned(),
        reason: e.to_string(),
    })?;
    Ok(commit.to_owned())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::run_git;
    use std::fs;

    #[cfg(unix)]
    #[test]
    fn index_path_preserves_raw_bytes_and_all_but_the_separator() {
        use std::os::unix::ffi::OsStrExt;
        let path = git_path(b"  .git/\xffindex \n\n").unwrap();
        assert_eq!(path.as_os_str().as_bytes(), b"  .git/\xffindex \n");
        assert!(git_path(b"\n").is_err());
        assert!(git_path(b"unterminated").is_err());
    }

    fn fixture() -> (tempfile::TempDir, PublishTargetPin, String) {
        let dir = tempfile::tempdir().unwrap();
        let root = dir.path();
        for args in [
            &["init", "-b", "main"][..],
            &["config", "user.name", "Test"],
            &["config", "user.email", "test@example.com"],
        ] {
            run_git(root, args).unwrap();
        }
        fs::write(root.join("file"), "before").unwrap();
        run_git(root, &["add", "file"]).unwrap();
        run_git(root, &["commit", "-m", "base"]).unwrap();
        let pin = pin_host_head(root).unwrap();
        run_git(root, &["checkout", "-b", "other"]).unwrap();
        fs::write(root.join("file"), "after").unwrap();
        fs::write(root.join("new"), "added").unwrap();
        run_git(root, &["add", "file", "new"]).unwrap();
        run_git(root, &["commit", "-m", "incoming"]).unwrap();
        let commit = pin_host_head(root).unwrap().head_oid;
        run_git(root, &["checkout", "main"]).unwrap();
        (dir, pin, commit)
    }

    #[test]
    fn both_modes_distinguish_stale_index_stat_from_dirty_content() {
        for mode in [Checkout::Ordinary, Checkout::Strict] {
            let (dir, pin, new) = fixture();
            let root = dir.path();
            let file = root.join("file");
            let git = root.join(".git");
            let paths = ["file".into(), "new".into()];
            let index = fs::read(git.join("index")).unwrap();
            let saved = tempfile::tempdir().unwrap();

            // Retain the indexed inode outside the worktree so neither rewrite can reuse it.
            fs::rename(&file, saved.path().join("original")).unwrap();
            fs::write(&file, b"edited").unwrap();
            assert!(matches!(
                publish(root, &pin, &new, &paths, mode),
                Err(PublishCasError::DirtyHost(_))
            ));
            assert_eq!(pin_host_head(root).unwrap(), pin);
            assert_eq!(fs::read(&file).unwrap(), b"edited");
            assert!(!root.join("new").exists());
            assert_eq!(fs::read(git.join("index")).unwrap(), index);
            assert!(!git.join("index.lock").exists());
            assert!(!git.join("HEAD.lock").exists());

            // Restore the original bytes without running Git to refresh the stat cache.
            fs::write(&file, fs::read(saved.path().join("original")).unwrap()).unwrap();
            assert_eq!(publish(root, &pin, &new, &paths, mode).unwrap(), new);
            assert_eq!(
                pin_host_head(root).unwrap(),
                PublishTargetPin {
                    head_oid: new,
                    ..pin
                }
            );
            assert_eq!(fs::read(&file).unwrap(), b"after");
            assert_eq!(fs::read(root.join("new")).unwrap(), b"added");
            assert!(!git.join("index.lock").exists());
            assert!(!git.join("HEAD.lock").exists());
            run_git(root, &["diff-index", "--cached", "--quiet", "HEAD", "--"]).unwrap();
        }
    }

    #[test]
    fn refresh_keeps_disjoint_staged_and_unstaged_versions_separate() {
        let (dir, pin, new) = fixture();
        let root = dir.path();
        let other = root.join("other");
        fs::write(&other, b"staged").unwrap();
        run_git(root, &["add", "other"]).unwrap();
        fs::write(&other, b"unstaged").unwrap();
        let index = fs::read(root.join(".git/index")).unwrap();
        let paths = ["file".into(), "new".into()];

        assert!(matches!(
            publish(root, &pin, &new, &paths, Checkout::Strict),
            Err(PublishCasError::DirtyHost(_))
        ));
        assert_eq!(pin_host_head(root).unwrap(), pin);
        assert_eq!(fs::read(root.join(".git/index")).unwrap(), index);
        assert_eq!(fs::read(&other).unwrap(), b"unstaged");

        assert_eq!(
            publish(root, &pin, &new, &paths, Checkout::Ordinary).unwrap(),
            new
        );
        assert_eq!(run_git(root, &["show", ":other"]).unwrap(), "staged");
        assert_eq!(fs::read(&other).unwrap(), b"unstaged");
        assert!(!root.join(".git/index.lock").exists());
    }

    #[test]
    fn both_modes_refuse_unfinished_git_operations_with_a_clean_index() {
        let (dir, pin, new) = fixture();
        let root = dir.path();
        let git = root.join(".git");
        let index = fs::read(git.join("index")).unwrap();
        for state in [
            "MERGE_HEAD",
            "CHERRY_PICK_HEAD",
            "REVERT_HEAD",
            "rebase-merge",
            "rebase-apply",
            "sequencer",
        ] {
            let marker = git.join(state);
            if state.ends_with("_HEAD") {
                fs::write(&marker, format!("{new}\n")).unwrap();
            } else {
                fs::create_dir(&marker).unwrap();
            }
            for mode in [Checkout::Ordinary, Checkout::Strict] {
                let result = publish(root, &pin, &new, &[], mode);
                assert!(
                    matches!(result, Err(PublishCasError::DirtyHost(ref why)) if why.contains(state)),
                    "{state}: {result:?}"
                );
                assert_eq!(pin_host_head(root).unwrap(), pin);
                assert_eq!(fs::read(git.join("index")).unwrap(), index);
                assert_eq!(fs::read(root.join("file")).unwrap(), b"before");
                assert!(!root.join("new").exists());
                assert!(!git.join("index.lock").exists());
            }
            if state.ends_with("_HEAD") {
                fs::remove_file(marker).unwrap();
            } else {
                fs::remove_dir(marker).unwrap();
            }
        }
    }

    #[test]
    fn prepare_rejects_operation_refs_created_after_preflight() {
        let (dir, pin, new) = fixture();
        let root = dir.path();
        for state in ["CHERRY_PICK_HEAD", "REVERT_HEAD"] {
            run_git(root, &["update-ref", state, &new]).unwrap();
            for mode in [Checkout::Ordinary, Checkout::Strict] {
                let result = prepared(root, &pin, Some((&new, mode)), || {
                    panic!("must refuse {state} before checkout")
                });
                assert!(result.is_err(), "{state}");
                assert_eq!(pin_host_head(root).unwrap(), pin);
                assert_eq!(run_git(root, &["rev-parse", state]).unwrap(), new);
            }
            run_git(root, &["update-ref", "-d", state]).unwrap();
        }
    }

    #[test]
    fn prepared_head_cannot_switch_or_modify_checkout_and_aborts_cleanly() {
        let (dir, pin, new) = fixture();
        let root = dir.path();
        let lock = LockedIndex::acquire(root).unwrap();
        let err = prepared(root, &pin, Some((&new, Checkout::Strict)), || {
            assert!(run_git(root, &["checkout", "other"]).is_err());
            assert!(run_git(root, &["symbolic-ref", "HEAD", "refs/heads/other"]).is_err());
            Err(GitError::GitCmd("stop here".into()))
        })
        .unwrap_err();
        assert!(err.to_string().contains("stop here"));
        drop(lock);
        assert_eq!(pin_host_head(root).unwrap(), pin);
        assert_eq!(fs::read(root.join("file")).unwrap(), b"before");
        assert!(!root.join("new").exists());
        assert!(run_git(root, &["status", "--porcelain"])
            .unwrap()
            .is_empty());
        publish(root, &pin, &new, &[], Checkout::Strict).unwrap();
        assert_eq!(pin_host_head(root).unwrap().head_oid, new);
        assert_eq!(fs::read(root.join("file")).unwrap(), b"after");
        assert!(run_git(root, &["status", "--porcelain"])
            .unwrap()
            .is_empty());
    }

    #[test]
    fn detached_head_and_same_oid_branch_do_not_authorize_each_other() {
        let (dir, pin, new) = fixture();
        let root = dir.path();
        run_git(root, &["checkout", "--detach"]).unwrap();
        let detached = pin_host_head(root).unwrap();
        assert!(matches!(
            publish(root, &pin, &new, &[], Checkout::Strict),
            Err(PublishCasError::BranchMoved { .. })
        ));
        run_git(root, &["checkout", "main"]).unwrap();
        assert!(matches!(
            publish(root, &detached, &new, &[], Checkout::Strict),
            Err(PublishCasError::BranchMoved { .. })
        ));
        assert_eq!(pin_host_head(root).unwrap(), pin);
        run_git(root, &["checkout", "--detach"]).unwrap();
        publish(root, &detached, &new, &[], Checkout::Strict).unwrap();
        assert_eq!(run_git(root, &["rev-parse", "main"]).unwrap(), pin.head_oid);
        assert_eq!(pin_host_head(root).unwrap().symbolic_branch_ref, None);
        assert_eq!(fs::read(root.join("file")).unwrap(), b"after");
    }

    #[test]
    fn other_index_lock_or_untracked_collision_is_preserved() {
        let (dir, pin, new) = fixture();
        let root = dir.path();
        let path = root.join(".git/index.lock");
        fs::write(&path, b"another writer").unwrap();
        assert!(publish(root, &pin, &new, &[], Checkout::Strict).is_err());
        assert_eq!(fs::read(&path).unwrap(), b"another writer");
        fs::remove_file(path).unwrap();
        fs::write(root.join("new"), b"local file").unwrap();
        assert!(matches!(
            publish(root, &pin, &new, &["new".into()], Checkout::Strict),
            Err(PublishCasError::DirtyHost(_))
        ));
        // The two-tree dry run also catches additions missing from the caller's touched list.
        assert!(publish(root, &pin, &new, &[], Checkout::Strict).is_err());
        assert_eq!(pin_host_head(root).unwrap(), pin);
        assert_eq!(fs::read(root.join("new")).unwrap(), b"local file");
    }

    #[test]
    fn recheck_after_cas_refuses_a_switched_branch_even_at_new_oid() {
        let (dir, pin, new) = fixture();
        let root = dir.path();
        let locked = LockedIndex::acquire(root).unwrap();
        prepared(root, &pin, Some((&new, Checkout::Strict)), || Ok(())).unwrap();
        run_git(root, &["symbolic-ref", "HEAD", "refs/heads/other"]).unwrap();
        let expected = PublishTargetPin {
            head_oid: new.clone(),
            ..pin.clone()
        };
        let result = prepared(root, &expected, None, || {
            locked.checkout(root, &pin.head_oid, &new, false)
        });
        assert!(matches!(result, Err(PublishCasError::BranchMoved { .. })));
        assert_eq!(fs::read(root.join("file")).unwrap(), b"before");
        assert!(!root.join("new").exists());
    }
}

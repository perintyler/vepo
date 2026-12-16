//! Guard against saving a Slot whose Git `HEAD` has moved away from its Delta's base.
//!
//! A Slot starts with `HEAD` at the Delta's base commit, and vepo saves the Slot's files as
//! edits against that base. If a tool inside the Slot runs `git checkout`, `git pull`,
//! `git reset` or similar, the files now belong to another commit, and saving them would
//! record the whole difference between the two commits as edits. Commits made inside the
//! Slot are fine: the files are still the Delta's own work on top of its base.

use std::collections::BTreeSet;
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

/// Why a Slot's `HEAD` no longer matches the Delta's base.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct HeadMoved {
    pub base_oid: String,
    pub head_oid: String,
    /// The first reflog entry that moved `HEAD` other than by a commit, when known
    /// (e.g. `checkout: moving from main to feature`).
    pub reason: Option<String>,
}

impl HeadMoved {
    pub fn message(&self, slot_dir: &Path, delta: &str) -> String {
        let short = |s: &str| s.chars().take(12).collect::<String>();
        if self.head_oid.is_empty() || self.head_oid == self.base_oid {
            return format!(
                "Cannot safely save Slot {} to `{delta}` ({}). Check Git status before retrying.",
                slot_dir.display(),
                self.reason.as_deref().unwrap_or("unknown HEAD")
            );
        }
        let how = self
            .reason
            .as_deref()
            .map(|r| format!(" ({r})"))
            .unwrap_or_default();
        format!(
            "Git HEAD in the Slot at {} moved from the Delta's base {} to {}{how}. \
             vepo did not save the Slot's files to `{delta}`, because the difference between the two commits \
             would be recorded as edits. To keep this Delta, switch the Slot back with \
             `git switch --detach {}`. To work on the other commit, start a Delta there with \
             `vepo new <name> --base {}`.",
            slot_dir.display(),
            short(&self.base_oid),
            short(&self.head_oid),
            short(&self.base_oid),
            short(&self.head_oid),
        )
    }
}

/// Git invoked by Vepo must use the directory it was given, even in a hook
/// or shell that exports the caller's repository and staging area.
pub fn git_command() -> Command {
    let mut cmd = Command::new("git");
    for key in [
        "GIT_INDEX_FILE",
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_COMMON_DIR",
        "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    ] {
        cmd.env_remove(key);
    }
    cmd
}

fn git(slot_dir: &Path, args: &[&str]) -> Option<String> {
    let out = git_command()
        .arg("-C")
        .arg(slot_dir)
        .args(args)
        .env("GIT_OPTIONAL_LOCKS", "0")
        .output()
        .ok()?;
    if !out.status.success() {
        return None;
    }
    Some(String::from_utf8_lossy(&out.stdout).trim().to_string())
}

/// The Slot's Git directory: `.git` itself, or the directory a `.git` gitdir file points to.
pub fn slot_git_dir(slot_dir: &Path) -> Option<PathBuf> {
    let dot_git = slot_dir.join(".git");
    if dot_git.is_dir() {
        return Some(dot_git);
    }
    let raw = fs::read_to_string(&dot_git).ok()?;
    let rest = raw.lines().next()?.trim().strip_prefix("gitdir:")?.trim();
    let p = Path::new(rest);
    Some(if p.is_absolute() {
        p.to_path_buf()
    } else {
        slot_dir.join(p)
    })
}

/// Classification of a native Slot's private Git index relative to `HEAD` and the working tree.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum SlotIndexState {
    /// Index matches `HEAD` (excluding intent-to-add placeholders). Nothing to unstage.
    Clean,
    /// Staged entries differ from `HEAD`, and every staged path matches the working tree on disk
    /// (so capturing the working tree into the Delta preserves the staged content).
    StagedMatchesWorktree(Vec<String>),
    /// At least one staged entry differs from the working tree (e.g. partial `git add -p`,
    /// edited after `git add`, `git rm --cached`, or unmerged conflict stages).
    StagedDiffersFromWorktree(Vec<String>),
}

fn index_refuse(slot: &Path, reason: &str) -> crate::ProjectError {
    crate::ProjectError::Backend(format!(
        "Cannot release or reuse Slot {}: {reason}. Inspect `git status` and `git diff --cached` in the Slot. Preserve staged changes before unstaging them, then retry.",
        slot.display()
    ))
}

fn index_busy(git_dir: &Path) -> bool {
    ["index.lock", "HEAD.lock"]
        .iter()
        .any(|name| git_dir.join(name).try_exists().unwrap_or(true))
}

fn verify_index_ready(
    slot: &Path,
    detached: Option<&Path>,
) -> Result<PathBuf, crate::ProjectError> {
    let git_dir = detached
        .map(Path::to_path_buf)
        .or_else(|| slot_git_dir(slot))
        .ok_or_else(|| index_refuse(slot, "missing Git directory"))?;
    if index_busy(&git_dir) {
        return Err(index_refuse(slot, "Git update in progress"));
    }
    if !git_dir.symlink_metadata().is_ok_and(|m| m.is_dir())
        || !git_dir
            .join("index")
            .symlink_metadata()
            .is_ok_and(|m| m.is_file())
    {
        return Err(index_refuse(slot, "missing or invalid Git index"));
    }
    Ok(git_dir)
}

/// Check the native Slot's private index. A Delta can represent the working
/// files, but cannot also preserve an independently staged version of them.
/// Compare to the Slot's HEAD so a completed local commit is still capturable.
/// Intent-to-add entries are projection metadata and contribute no staged blob.
pub fn check_slot_index(slot: &Path) -> Result<(), crate::ProjectError> {
    check_index_at(slot, None)
}

/// The checkout can have moved while its private Git directory still holds
/// staged content. A cached diff needs only HEAD and the index.
pub(crate) fn check_detached_index(git_dir: &Path) -> Result<(), crate::ProjectError> {
    check_index_at(git_dir, Some(git_dir))
}

fn check_index_at(slot: &Path, detached: Option<&Path>) -> Result<(), crate::ProjectError> {
    let git_dir = verify_index_ready(slot, detached)?;
    let result = git_command()
        .current_dir(slot)
        .env("GIT_OPTIONAL_LOCKS", "0")
        // Resolve the gitfile or directory from the child's working directory.
        .arg(if detached.is_some() {
            "--git-dir=."
        } else {
            "--git-dir=.git"
        })
        .args([
            "--work-tree=.",
            "diff",
            "--cached",
            "--quiet",
            "--no-ext-diff",
            "--no-textconv",
            "--ignore-submodules=none",
            "--ita-invisible-in-index",
            "HEAD",
            "--",
        ])
        .output()
        .map_err(|_| index_refuse(slot, "could not run Git"))?;
    match result.status.code() {
        Some(0) if !index_busy(&git_dir) => Ok(()),
        Some(1) => Err(index_refuse(
            slot,
            "staged changes are private to this Slot",
        )),
        _ => Err(index_refuse(slot, "could not verify the Git index")),
    }
}

/// Classify a native Slot's private Git index against `HEAD` and the working tree.
pub fn inspect_slot_index(slot: &Path) -> Result<SlotIndexState, crate::ProjectError> {
    let git_dir = verify_index_ready(slot, None)?;
    let staged_out = git_command()
        .current_dir(slot)
        .env("GIT_OPTIONAL_LOCKS", "0")
        .args([
            "--git-dir=.git",
            "--work-tree=.",
            "diff",
            "--cached",
            "--raw",
            "-z",
            "--no-renames",
            "--no-ext-diff",
            "--no-textconv",
            "--ignore-submodules=none",
            "--ita-invisible-in-index",
            "HEAD",
            "--",
        ])
        .output()
        .map_err(|_| index_refuse(slot, "could not run Git"))?;
    if !staged_out.status.success() {
        return Err(index_refuse(slot, "could not verify the Git index"));
    }
    if index_busy(&git_dir) {
        return Err(index_refuse(slot, "Git update in progress"));
    }
    if staged_out.stdout.is_empty() {
        return Ok(SlotIndexState::Clean);
    }

    let trimmed = staged_out
        .stdout
        .strip_suffix(&[0])
        .unwrap_or(&staged_out.stdout);
    let fields: Vec<&[u8]> = trimmed.split(|b| *b == 0).collect();
    let (pairs, rem) = fields.as_chunks::<2>();
    if !rem.is_empty() {
        return Err(index_refuse(slot, "could not verify the Git index"));
    }
    // Each `--raw -z --no-renames` record is `:<old_mode> <new_mode> <old_oid> <new_oid> <status>\0<path>\0`.
    let mut staged: Vec<(String, String, String, String)> = Vec::with_capacity(pairs.len());
    for [raw_meta, raw_path] in pairs {
        let meta = std::str::from_utf8(raw_meta)
            .map_err(|_| index_refuse(slot, "could not verify the Git index"))?;
        let path = std::str::from_utf8(raw_path)
            .map_err(|_| index_refuse(slot, "could not verify the Git index"))?;
        let mut parts = meta
            .strip_prefix(':')
            .ok_or_else(|| index_refuse(slot, "could not verify the Git index"))?
            .split_whitespace();
        let (Some(old_mode), Some(new_mode), Some(_old_oid), Some(_new_oid), Some(status)) = (
            parts.next(),
            parts.next(),
            parts.next(),
            parts.next(),
            parts.next(),
        ) else {
            return Err(index_refuse(slot, "could not verify the Git index"));
        };
        staged.push((
            old_mode.to_owned(),
            new_mode.to_owned(),
            status.to_owned(),
            path.to_owned(),
        ));
    }

    let wt_out = git_command()
        .current_dir(slot)
        .env("GIT_OPTIONAL_LOCKS", "0")
        .args([
            "--git-dir=.git",
            "--work-tree=.",
            "diff",
            "--name-only",
            "-z",
            "--no-ext-diff",
            "--no-textconv",
            "--ignore-submodules=none",
            "--",
        ])
        .output()
        .map_err(|_| index_refuse(slot, "could not run Git"))?;
    if !wt_out.status.success() {
        return Err(index_refuse(slot, "could not verify the Git index"));
    }
    if index_busy(&git_dir) {
        return Err(index_refuse(slot, "Git update in progress"));
    }
    let mut wt_dirty: BTreeSet<String> = BTreeSet::new();
    for raw in wt_out.stdout.split(|b| *b == 0).filter(|s| !s.is_empty()) {
        let path = std::str::from_utf8(raw)
            .map_err(|_| index_refuse(slot, "could not verify the Git index"))?;
        wt_dirty.insert(path.to_owned());
    }

    let mut all_staged: Vec<String> = Vec::with_capacity(staged.len());
    let mut differing: Vec<String> = Vec::new();
    for (old_mode, new_mode, status, path) in staged {
        all_staged.push(path.clone());
        // Submodule / gitlink entries (`160000`) and unmerged conflict stages (`U*`) cannot be
        // represented as ordinary working-tree files in a Delta.
        if old_mode == "160000" || new_mode == "160000" || status.starts_with('U') {
            differing.push(path);
        } else if status == "D" {
            // `git diff` only compares tracked index entries against disk, so a staged
            // deletion (`git rm --cached`) whose file still exists on disk would not
            // appear in `wt_dirty`.
            let gone = matches!(
                fs::symlink_metadata(slot.join(&path)),
                Err(e) if e.kind() == std::io::ErrorKind::NotFound
            );
            if !gone {
                differing.push(path);
            }
        } else if wt_dirty.contains(&path)
            || fs::symlink_metadata(slot.join(&path)).is_ok_and(|m| m.file_type().is_dir())
        {
            differing.push(path);
        }
    }

    if differing.is_empty() {
        Ok(SlotIndexState::StagedMatchesWorktree(all_staged))
    } else {
        Ok(SlotIndexState::StagedDiffersFromWorktree(differing))
    }
}

/// Check whether a native Slot's private Git index allows releasing the Slot.
///
/// - `allow_matching_worktree`: true when the release will capture working-tree files into the
///   Delta, so staged entries that already match the working tree can be safely unstaged during
///   teardown without losing content.
/// - `discard_staged`: true when the caller explicitly requested discarding staged index state
///   (`--discard-staged`). Index locks and missing/corrupt indexes are still refused.
pub fn check_slot_index_for_release(
    slot: &Path,
    allow_matching_worktree: bool,
    discard_staged: bool,
) -> Result<SlotIndexState, crate::ProjectError> {
    let state = inspect_slot_index(slot)?;
    match (&state, allow_matching_worktree, discard_staged) {
        (SlotIndexState::Clean, _, _) | (_, _, true) => Ok(state),
        (SlotIndexState::StagedMatchesWorktree(_), true, false) => Ok(state),
        (SlotIndexState::StagedMatchesWorktree(_), false, false) => {
            Err(crate::ProjectError::Backend(format!(
                "Cannot release or reuse Slot {}: staged changes are private to this Slot and `--no-capture` skips saving working files. Inspect `git status` and `git diff --cached` in the Slot. Remove `--no-capture` to save them into the Delta, unstage them, or pass `--discard-staged` to discard staged index state, then retry.",
                slot.display()
            )))
        }
        (SlotIndexState::StagedDiffersFromWorktree(paths), _, false) => {
            let mut preview: Vec<&str> = paths.iter().take(5).map(String::as_str).collect();
            if paths.len() > 5 {
                preview.push("...");
            }
            Err(crate::ProjectError::Backend(format!(
                "Cannot release or reuse Slot {}: staged changes differ from the working tree ({}). Inspect `git status` and `git diff --cached` in the Slot. Preserve staged-only changes before unstaging them, or pass `--discard-staged` to discard staged index state, then retry.",
                slot.display(),
                preview.join(", ")
            )))
        }
    }
}

/// Reset any staged entries in a native Slot's private Git index back to `HEAD` without
/// modifying the working tree or `HEAD` reflog, then verify the index is clean.
pub fn unstage_slot_index(slot: &Path) -> Result<(), crate::ProjectError> {
    let git_dir = verify_index_ready(slot, None)?;
    let staged_out = git_command()
        .current_dir(slot)
        .env("GIT_OPTIONAL_LOCKS", "0")
        .args([
            "--git-dir=.git",
            "--work-tree=.",
            "diff",
            "--cached",
            "--name-only",
            "-z",
            "--no-renames",
            "--no-ext-diff",
            "--no-textconv",
            "--ignore-submodules=none",
            "--ita-invisible-in-index",
            "HEAD",
            "--",
        ])
        .output()
        .map_err(|_| index_refuse(slot, "could not run Git"))?;
    if !staged_out.status.success() {
        return Err(index_refuse(slot, "could not verify the Git index"));
    }
    if staged_out.stdout.is_empty() {
        return check_slot_index(slot);
    }

    let mut child = git_command()
        .current_dir(slot)
        .args([
            "--literal-pathspecs",
            "--git-dir=.git",
            "--work-tree=.",
            "reset",
            "-q",
            "HEAD",
            "--pathspec-from-file=-",
            "--pathspec-file-nul",
        ])
        .stdin(Stdio::piped())
        .stdout(Stdio::null())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|_| index_refuse(slot, "could not run Git"))?;
    if let Some(mut stdin) = child.stdin.take() {
        stdin
            .write_all(&staged_out.stdout)
            .map_err(|_| index_refuse(slot, "could not reset the Slot Git index"))?;
    }
    let reset_out = child
        .wait_with_output()
        .map_err(|_| index_refuse(slot, "could not reset the Slot Git index"))?;
    if !reset_out.status.success() || index_busy(&git_dir) {
        return Err(index_refuse(slot, "could not reset the Slot Git index"));
    }
    check_slot_index(slot)
}

/// The Slot's current `HEAD` commit, or `None` when the Slot has no Git directory.
pub fn slot_head_oid(slot_dir: &Path) -> Option<String> {
    slot_git_dir(slot_dir)?;
    crate::mac_skeleton::current_git_head_oid(slot_dir)
        .or_else(|| git(slot_dir, &["rev-parse", "--verify", "-q", "HEAD"]))
}

fn is_commit(msg: &str) -> bool {
    ["commit:", "commit (amend):", "commit (initial):"]
        .iter()
        .any(|prefix| msg.starts_with(prefix))
}

/// Walk backwards from the observed tip. Ancestry alone cannot distinguish a
/// local checkout from new work. Require a continuous log of Slot commits.
pub fn check_slot_head(slot_dir: &Path, base_oid: &str) -> Result<(), HeadMoved> {
    if !slot_dir.join(".git").try_exists().unwrap_or(true) {
        return Ok(());
    }
    let head = slot_head_oid(slot_dir).unwrap_or_default();
    let refused = |reason: &str| HeadMoved {
        base_oid: base_oid.to_owned(),
        head_oid: head.clone(),
        reason: Some(reason.to_owned()),
    };
    let git_dir = slot_git_dir(slot_dir).ok_or_else(|| refused("invalid Git directory"))?;
    if head.is_empty() {
        return Err(refused("unborn or unreadable HEAD"));
    }
    // Checkout writes files before updating HEAD. Check the lock both before
    // capture and after reading files, before publishing any captured bytes.
    if ["index.lock", "HEAD.lock"]
        .iter()
        .any(|name| git_dir.join(name).try_exists().unwrap_or(true))
    {
        return Err(refused("Git update in progress"));
    }
    let log = match fs::read_to_string(git_dir.join("logs/HEAD")) {
        Ok(log) => log,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound && head == base_oid => return Ok(()),
        Err(_) => return Err(refused("no readable HEAD reflog")),
    };
    let mut tip = head.as_str();
    for line in log.lines().rev() {
        let (meta, msg) = line.split_once('\t').unwrap_or((line, ""));
        let mut fields = meta.split_whitespace();
        let old = fields.next().unwrap_or_default();
        let new = fields.next().unwrap_or_default();
        if new != tip {
            return Err(refused("incomplete HEAD reflog"));
        }
        if tip == base_oid {
            // A soft or mixed reset back to base leaves the other tree on disk.
            if old != new
                && msg.starts_with("reset:")
                && git(
                    slot_dir,
                    &["status", "--porcelain", "--untracked-files=normal"],
                )
                .is_none_or(|status| !status.is_empty())
            {
                return Err(refused("reset left a different working tree"));
            }
            return Ok(());
        }
        if !is_commit(msg) {
            return Err(refused(msg));
        }
        tip = old;
    }
    if tip == base_oid {
        Ok(())
    } else {
        Err(refused("no continuous record of Slot commits"))
    }
}

/// Overlay Slots (Linux `vepo run`) mount the repository itself as the lower layer, so Git
/// in the Slot starts at the host's `HEAD` and every Git write lands in the upper layer.
/// Judge only what changed during the session: reflog lines appended in the upper layer,
/// or, without a reflog, an upper-layer `HEAD` that differs from the host's.
fn check_overlay_head(upper: &Path, lower_git: &Path, base_oid: &str) -> Result<(), HeadMoved> {
    let upper_git = upper.join(".git");
    if !upper_git.is_dir() {
        return Ok(());
    }
    if let Ok(up) = fs::read_to_string(upper_git.join("logs/HEAD")) {
        let low = fs::read_to_string(lower_git.join("logs/HEAD")).unwrap_or_default();
        let low_lines: Vec<&str> = low.lines().collect();
        let up_lines: Vec<&str> = up.lines().collect();
        let common = up_lines
            .iter()
            .zip(low_lines.iter())
            .take_while(|(a, b)| a == b)
            .count();
        for line in &up_lines[common..] {
            let (meta, msg) = line.split_once('\t').unwrap_or((line, ""));
            let new = meta
                .split_whitespace()
                .nth(1)
                .unwrap_or_default()
                .to_string();
            if !is_commit(msg) {
                return Err(HeadMoved {
                    base_oid: base_oid.to_string(),
                    head_oid: new,
                    reason: Some(msg.to_string()),
                });
            }
        }
        return Ok(());
    }
    let up_head = fs::read_to_string(upper_git.join("HEAD")).ok();
    let low_head = fs::read_to_string(lower_git.join("HEAD")).ok();
    // A reset on a symbolic branch can change only the branch ref.
    if let Some(branch) = low_head
        .as_deref()
        .and_then(|s| s.trim().strip_prefix("ref: "))
    {
        if let Ok(oid) = fs::read_to_string(upper_git.join(branch)) {
            return Err(HeadMoved {
                base_oid: base_oid.to_owned(),
                head_oid: oid.trim().to_owned(),
                reason: Some("branch updated without a reflog".into()),
            });
        }
    }
    match up_head {
        Some(h) if Some(&h) != low_head.as_ref() => Err(HeadMoved {
            base_oid: base_oid.to_string(),
            head_oid: h.trim().trim_start_matches("ref:").trim().to_string(),
            reason: None,
        }),
        _ => Ok(()),
    }
}

/// Check a mounted checkout before saving its files as edits against `base_oid`: overlay
/// Slots by what changed in their upper layer, directory Slots with [`check_slot_head`].
pub fn check_checkout_head(
    checkout: &crate::MountedCheckout,
    base_oid: &str,
) -> Result<(), HeadMoved> {
    match &checkout.upper_dir {
        Some(upper) => check_overlay_head(upper, &checkout.mount_path.join(".git"), base_oid),
        // The skeleton projector also supports source-only trees with a
        // synthetic base. Only Git-backed Slots require Git metadata.
        None if checkout.slot_lock.is_some()
            && crate::mac_skeleton::is_full_git_oid(base_oid)
            && !checkout.mount_path.join(".git").exists() =>
        {
            Err(HeadMoved {
                base_oid: base_oid.to_owned(),
                head_oid: String::new(),
                reason: Some("Slot Git metadata is missing".into()),
            })
        }
        None => check_slot_head(&checkout.mount_path, base_oid),
    }
}

/// Detect even a checkout and return to base between the two HEAD checks.
/// Git replaces the index on checkout, including when reflogs are disabled.
#[derive(PartialEq, Eq)]
pub struct CaptureStamp {
    index: Option<std::time::SystemTime>,
    log_len: Option<u64>,
}

impl CaptureStamp {
    fn read(root: &Path) -> Self {
        let dir = slot_git_dir(root).unwrap_or_else(|| root.join(".git"));
        Self {
            index: fs::metadata(dir.join("index"))
                .and_then(|m| m.modified())
                .ok(),
            log_len: fs::metadata(dir.join("logs/HEAD")).ok().map(|m| m.len()),
        }
    }

    pub fn begin(checkout: &crate::MountedCheckout, base: &str) -> Result<Self, HeadMoved> {
        let stamp = Self::read(checkout.upper_dir.as_ref().unwrap_or(&checkout.mount_path));
        check_checkout_head(checkout, base)?;
        Ok(stamp)
    }

    pub fn verify(&self, checkout: &crate::MountedCheckout, base: &str) -> Result<(), HeadMoved> {
        let after = Self::begin(checkout, base)?;
        if *self != after {
            return Err(HeadMoved {
                base_oid: base.to_owned(),
                head_oid: base.to_owned(),
                reason: Some("Git index or HEAD changed during capture".into()),
            });
        }
        Ok(())
    }
}

/// Move a refused interactive checkout out of the numbered pool while
/// holding its lock. Keep the whole tree, including untracked files.
pub fn preserve_slot(checkout: &crate::MountedCheckout) -> std::io::Result<PathBuf> {
    // The skeleton sweeper removes *all* non-slot directories within a
    // repository pool. A sibling without a repo marker is outside its scope.
    let cache_base = checkout
        .mount_path
        .parent()
        .and_then(Path::parent)
        .ok_or_else(|| std::io::Error::other("missing Slot pool"))?;
    let dir = tempfile::Builder::new()
        .prefix(".recovery-")
        .tempdir_in(cache_base)?;
    let dst = dir.path().join("worktree");
    fs::rename(&checkout.mount_path, &dst)?;
    let _ = dir.keep();
    Ok(dst)
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    fn run(dir: &Path, args: &[&str]) -> String {
        let out = git_command()
            .current_dir(dir)
            .args(args)
            .env("GIT_CONFIG_GLOBAL", "/dev/null")
            .env("GIT_AUTHOR_NAME", "t")
            .env("GIT_AUTHOR_EMAIL", "t@t")
            .env("GIT_COMMITTER_NAME", "t")
            .env("GIT_COMMITTER_EMAIL", "t@t")
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "git {args:?}: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).trim().to_string()
    }

    fn repo() -> (TempDir, String, String) {
        let d = TempDir::new().unwrap();
        let p = d.path();
        run(p, &["init", "-q", "-b", "main"]);
        fs::write(p.join("a.txt"), "1\n").unwrap();
        run(p, &["add", "."]);
        run(p, &["commit", "-qm", "base"]);
        let base = run(p, &["rev-parse", "HEAD"]);
        run(p, &["switch", "-qc", "other"]);
        fs::write(p.join("b.txt"), "2\n").unwrap();
        run(p, &["add", "."]);
        run(p, &["commit", "-qm", "other"]);
        let other = run(p, &["rev-parse", "HEAD"]);
        run(p, &["switch", "-q", "main"]);
        (d, base, other)
    }

    #[test]
    fn index_check_resolves_relative_slot_once() {
        let (d, _, _) = repo();
        let cwd = std::env::current_dir().unwrap();
        let mut rel = PathBuf::new();
        for _ in cwd.components().skip(1) {
            rel.push("..");
        }
        rel.extend(d.path().components().skip(1));
        check_slot_index(&rel).unwrap();
        fs::write(d.path().join("a.txt"), "private").unwrap();
        run(d.path(), &["add", "a.txt"]);
        assert!(check_slot_index(&rel).is_err());
    }

    #[test]
    fn inspect_and_unstage_distinguishes_matching_vs_differing_staged_entries() {
        let (d, _, _) = repo();
        let p = d.path();
        assert_eq!(inspect_slot_index(p).unwrap(), SlotIndexState::Clean);

        // Staged edit matching working tree + unrelated unstaged file.
        fs::write(p.join("a.txt"), "staged-and-disk\n").unwrap();
        run(p, &["add", "a.txt"]);
        fs::write(p.join("untracked.txt"), "u\n").unwrap();
        assert_eq!(
            inspect_slot_index(p).unwrap(),
            SlotIndexState::StagedMatchesWorktree(vec!["a.txt".into()])
        );
        check_slot_index_for_release(p, true, false).unwrap();
        assert!(check_slot_index_for_release(p, false, false).is_err());
        check_slot_index_for_release(p, false, true).unwrap();

        // Editing after `git add` makes staged content differ from working tree.
        fs::write(p.join("a.txt"), "only-on-disk\n").unwrap();
        assert_eq!(
            inspect_slot_index(p).unwrap(),
            SlotIndexState::StagedDiffersFromWorktree(vec!["a.txt".into()])
        );
        assert!(check_slot_index_for_release(p, true, false).is_err());
        check_slot_index_for_release(p, true, true).unwrap();

        // Unstaging clears the index without modifying working tree or HEAD reflog.
        let log_before = fs::read_to_string(p.join(".git/logs/HEAD")).unwrap();
        unstage_slot_index(p).unwrap();
        assert_eq!(inspect_slot_index(p).unwrap(), SlotIndexState::Clean);
        assert_eq!(
            fs::read_to_string(p.join("a.txt")).unwrap(),
            "only-on-disk\n"
        );
        assert_eq!(
            fs::read_to_string(p.join(".git/logs/HEAD")).unwrap(),
            log_before
        );

        // `git rm --cached` leaves the file on disk and counts as differing.
        fs::write(p.join("a.txt"), "1\n").unwrap();
        run(p, &["rm", "--cached", "a.txt"]);
        assert_eq!(
            inspect_slot_index(p).unwrap(),
            SlotIndexState::StagedDiffersFromWorktree(vec!["a.txt".into()])
        );
        // Removing from disk aligns deletion with working tree.
        fs::remove_file(p.join("a.txt")).unwrap();
        assert_eq!(
            inspect_slot_index(p).unwrap(),
            SlotIndexState::StagedMatchesWorktree(vec!["a.txt".into()])
        );
        unstage_slot_index(p).unwrap();
        assert_eq!(inspect_slot_index(p).unwrap(), SlotIndexState::Clean);
        assert!(!p.join("a.txt").exists());

        // Filenames with glob metacharacters and leading `:` are unstaged literally.
        let literal_name = ":[a]*.txt";
        fs::write(p.join(literal_name), "literal\n").unwrap();
        run(p, &["--literal-pathspecs", "add", literal_name]);
        assert_eq!(
            inspect_slot_index(p).unwrap(),
            SlotIndexState::StagedMatchesWorktree(vec![literal_name.into()])
        );
        unstage_slot_index(p).unwrap();
        assert_eq!(inspect_slot_index(p).unwrap(), SlotIndexState::Clean);
        fs::remove_file(p.join(literal_name)).unwrap();

        // Staged 160000 gitlink is classified as non-capturable (StagedDiffersFromWorktree).
        let head_oid = run(p, &["rev-parse", "HEAD"]);
        run(
            p,
            &[
                "update-index",
                "--add",
                "--cacheinfo",
                &format!("160000,{head_oid},submod"),
            ],
        );
        assert_eq!(
            inspect_slot_index(p).unwrap(),
            SlotIndexState::StagedDiffersFromWorktree(vec!["submod".into()])
        );
        assert!(check_slot_index_for_release(p, true, false).is_err());
        unstage_slot_index(p).unwrap();
        assert_eq!(inspect_slot_index(p).unwrap(), SlotIndexState::Clean);
    }

    #[test]
    fn head_at_base_is_allowed() {
        let (d, base, _) = repo();
        assert_eq!(check_slot_head(d.path(), &base), Ok(()));
    }

    #[test]
    fn local_commit_is_allowed() {
        let (d, base, _) = repo();
        fs::write(d.path().join("a.txt"), "changed\n").unwrap();
        run(d.path(), &["commit", "-qam", "work"]);
        assert_eq!(check_slot_head(d.path(), &base), Ok(()));
    }

    #[test]
    fn checkout_of_another_commit_is_refused() {
        let (d, base, other) = repo();
        run(d.path(), &["switch", "-q", "other"]);
        let err = check_slot_head(d.path(), &base).unwrap_err();
        assert_eq!(err.head_oid, other);
        assert!(err.reason.unwrap().starts_with("checkout:"));
    }

    #[test]
    fn checkout_then_commit_is_refused() {
        let (d, base, _) = repo();
        run(d.path(), &["switch", "-q", "other"]);
        fs::write(d.path().join("a.txt"), "changed\n").unwrap();
        run(d.path(), &["commit", "-qam", "work"]);
        assert!(check_slot_head(d.path(), &base).is_err());
    }

    #[test]
    fn without_reflog_a_non_descendant_is_refused() {
        let (d, base, _) = repo();
        run(d.path(), &["switch", "-q", "other"]);
        fs::remove_file(d.path().join(".git/logs/HEAD")).unwrap();
        // `other` descends from base, so make HEAD a commit that does not.
        run(d.path(), &["switch", "-q", "--orphan", "lonely"]);
        fs::write(d.path().join("c.txt"), "3\n").unwrap();
        run(d.path(), &["add", "c.txt"]);
        run(d.path(), &["commit", "-qm", "lonely"]);
        let _ = fs::remove_file(d.path().join(".git/logs/HEAD"));
        assert!(check_slot_head(d.path(), &base).is_err());
    }

    #[test]
    fn unborn_and_locked_head_are_unsafe() {
        let (d, base, _) = repo();
        let lock = d.path().join(".git/index.lock");
        fs::write(&lock, "").unwrap();
        assert!(check_slot_head(d.path(), &base).is_err());
        fs::remove_file(lock).unwrap();
        run(d.path(), &["switch", "--orphan", "empty"]);
        assert!(check_slot_head(d.path(), &base).is_err());
    }

    #[test]
    fn local_descendant_requires_continuous_reflog() {
        let (d, base, other) = repo();
        run(d.path(), &["checkout", "--detach", &other]);
        let log = d.path().join(".git/logs/HEAD");
        fs::remove_file(&log).unwrap();
        assert!(check_slot_head(d.path(), &base).is_err());
        fs::write(log, format!("{base} {base} t <t> 1 +0000\tcommit: stale\n")).unwrap();
        assert!(check_slot_head(d.path(), &base).is_err());
    }

    #[test]
    fn reset_back_to_base_must_not_leave_foreign_files() {
        for mode in ["--soft", "--mixed"] {
            let (d, base, other) = repo();
            run(d.path(), &["checkout", "--detach", &other]);
            run(d.path(), &["reset", mode, &base]);
            assert!(check_slot_head(d.path(), &base).is_err());
        }
    }

    #[test]
    fn switching_back_to_base_resumes_capture() {
        let (d, base, other) = repo();
        let before = CaptureStamp::read(d.path());
        run(d.path(), &["checkout", "--detach", &other]);
        run(d.path(), &["switch", "--detach", &base]);
        assert!(before != CaptureStamp::read(d.path()));
        fs::write(d.path().join("a.txt"), "work").unwrap();
        assert_eq!(check_slot_head(d.path(), &base), Ok(()));
    }

    #[test]
    fn no_git_dir_is_allowed() {
        let d = TempDir::new().unwrap();
        assert_eq!(
            check_slot_head(d.path(), "0000000000000000000000000000000000000000"),
            Ok(())
        );
    }

    #[test]
    fn overlay_checkout_in_upper_layer_is_refused_and_commit_allowed() {
        let lower = TempDir::new().unwrap();
        let upper = TempDir::new().unwrap();
        let lg = lower.path().join(".git");
        fs::create_dir_all(lg.join("logs")).unwrap();
        let host_log = "0000 aaaa t <t> 1 +0000\tcommit (initial): init\n";
        fs::write(lg.join("logs/HEAD"), host_log).unwrap();
        fs::write(lg.join("HEAD"), "ref: refs/heads/main\n").unwrap();
        // Untouched upper layer.
        assert_eq!(check_overlay_head(upper.path(), &lg, "aaaa"), Ok(()));
        let ug = upper.path().join(".git");
        fs::create_dir_all(ug.join("logs")).unwrap();
        // A commit in the Slot.
        fs::write(
            ug.join("logs/HEAD"),
            format!("{host_log}aaaa bbbb t <t> 2 +0000\tcommit: work\n"),
        )
        .unwrap();
        assert_eq!(check_overlay_head(upper.path(), &lg, "aaaa"), Ok(()));
        // A checkout in the Slot.
        fs::write(
            ug.join("logs/HEAD"),
            format!("{host_log}aaaa cccc t <t> 2 +0000\tcheckout: moving from main to cccc\n"),
        )
        .unwrap();
        let err = check_overlay_head(upper.path(), &lg, "aaaa").unwrap_err();
        assert_eq!(err.head_oid, "cccc");
        // The host appending to its own reflog after copy-up does not count.
        fs::write(
            lg.join("logs/HEAD"),
            format!("{host_log}aaaa dddd t <t> 3 +0000\tcommit: host\n"),
        )
        .unwrap();
        fs::write(
            ug.join("logs/HEAD"),
            format!("{host_log}aaaa bbbb t <t> 2 +0000\tcommit: work\n"),
        )
        .unwrap();
        assert_eq!(check_overlay_head(upper.path(), &lg, "aaaa"), Ok(()));
    }
}

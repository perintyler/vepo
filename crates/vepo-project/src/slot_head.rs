//! Guard against saving a Slot whose Git `HEAD` has moved away from its Delta's base.
//!
//! A Slot starts with `HEAD` at the Delta's base commit, and vepo saves the Slot's files as
//! edits against that base. If a tool inside the Slot runs `git checkout`, `git pull`,
//! `git reset` or similar, the files now belong to another commit, and saving them would
//! record the whole difference between the two commits as edits. Commits made inside the
//! Slot are fine: the files are still the Delta's own work on top of its base.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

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
        let short = |s: &str| s[..s.len().min(12)].to_string();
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

fn git(slot_dir: &Path, args: &[&str]) -> Option<String> {
    let out = Command::new("git")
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

fn slot_git_dir(slot_dir: &Path) -> Option<PathBuf> {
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

/// The Slot's current `HEAD` commit, or `None` when the Slot has no Git directory.
pub fn slot_head_oid(slot_dir: &Path) -> Option<String> {
    slot_git_dir(slot_dir)?;
    crate::mac_skeleton::current_git_head_oid(slot_dir)
        .or_else(|| git(slot_dir, &["rev-parse", "--verify", "-q", "HEAD"]))
}

/// Classify how `HEAD` got from `base_oid` to where it is now, using the reflog.
///
/// Returns `Some(None)` when every move since `HEAD` was last at the base is a commit
/// (allowed), `Some(Some(reason))` for the first move that is not a commit, and `None` when
/// the reflog does not record `HEAD` at the base.
fn reflog_moves_since_base(git_dir: &Path, base_oid: &str) -> Option<Option<String>> {
    let log = fs::read_to_string(git_dir.join("logs/HEAD")).ok()?;
    let entries: Vec<(&str, &str)> = log
        .lines()
        .filter_map(|line| {
            let (meta, msg) = line.split_once('\t').unwrap_or((line, ""));
            let mut it = meta.split_whitespace();
            let _old = it.next()?;
            let new = it.next()?;
            Some((new, msg))
        })
        .collect();
    let start = entries.iter().rposition(|(new, _)| *new == base_oid);
    let after = match start {
        Some(i) => &entries[i + 1..],
        None => {
            // The reflog may begin after the base was written by vepo (no entry for it):
            // then every entry is a move away from the base.
            let first_old = log.lines().next()?.split_whitespace().next()?;
            if first_old != base_oid {
                return None;
            }
            &entries[..]
        }
    };
    for (_, msg) in after {
        let is_commit = msg.starts_with("commit:")
            || msg.starts_with("commit (amend):")
            || msg.starts_with("commit (initial):");
        if !is_commit {
            return Some(Some(msg.to_string()));
        }
    }
    Some(None)
}

/// Check that saving `slot_dir` as edits against `base_oid` is safe.
///
/// Allowed: `HEAD` still at the base, or moved only by commits made in the Slot. Refused:
/// any other move (checkout, pull, merge, reset, rebase), or, without a reflog, a `HEAD`
/// that does not descend from the base or includes commits that exist on remote branches
/// or tags. Slots without a Git directory, or whose `HEAD` cannot be read, are allowed.
pub fn check_slot_head(slot_dir: &Path, base_oid: &str) -> Result<(), HeadMoved> {
    let Some(head) = slot_head_oid(slot_dir) else {
        return Ok(());
    };
    if head == base_oid {
        return Ok(());
    }
    let moved = |reason: Option<String>| HeadMoved {
        base_oid: base_oid.to_string(),
        head_oid: head.clone(),
        reason,
    };
    if let Some(git_dir) = slot_git_dir(slot_dir) {
        match reflog_moves_since_base(&git_dir, base_oid) {
            Some(None) => return Ok(()),
            Some(Some(reason)) => return Err(moved(Some(reason))),
            None => {}
        }
    }
    // No usable reflog: allow only commits that descend from the base and exist nowhere else.
    let is_ancestor = Command::new("git")
        .arg("-C")
        .arg(slot_dir)
        .args(["merge-base", "--is-ancestor", base_oid, &head])
        .env("GIT_OPTIONAL_LOCKS", "0")
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false);
    if !is_ancestor {
        return Err(moved(None));
    }
    let range = format!("{base_oid}..{head}");
    let total = git(slot_dir, &["rev-list", "--count", &range]);
    let local = git(
        slot_dir,
        &[
            "rev-list",
            "--count",
            &range,
            "--not",
            "--remotes",
            "--tags",
        ],
    );
    match (total, local) {
        (Some(t), Some(l)) if t == l => Ok(()),
        _ => Err(moved(None)),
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
            let is_commit = msg.starts_with("commit:")
                || msg.starts_with("commit (amend):")
                || msg.starts_with("commit (initial):");
            if !is_commit {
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
        None => check_slot_head(&checkout.mount_path, base_oid),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    fn run(dir: &Path, args: &[&str]) -> String {
        let out = Command::new("git")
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

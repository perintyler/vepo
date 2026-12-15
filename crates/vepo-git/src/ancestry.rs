//! How a Delta's base commit relates to another commit (usually `HEAD`), by Git ancestry.
//!
//! `vepo status`, `vepo rebase`, `vepo land` and `vepo top` use this instead of comparing
//! oids: a base that differs from `HEAD` may be behind it (rebase is meaningful), ahead of it
//! (the Delta already contains `HEAD`; rebasing would drop the base's own commits), diverged,
//! from an unrelated history, or not present in the repository at all.

use std::path::Path;
use std::process::Command;

/// Relation of a base commit to a target commit.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum BaseRelation {
    /// Base and target are the same commit.
    Same,
    /// Base is a strict ancestor of target: target has `behind` commits the base lacks.
    Behind { behind: usize },
    /// Target is a strict ancestor of base: the base has `ahead` commits the target lacks.
    Ahead { ahead: usize },
    /// Both sides have commits the other lacks.
    Diverged { ahead: usize, behind: usize },
    /// Both commits exist but share no history.
    Unrelated,
    /// The relation could not be determined (base or target missing, or Git failed).
    Unknown { reason: String },
}

impl BaseRelation {
    /// Stable machine-readable label (`status --json` `base_relation`).
    pub fn label(&self) -> &'static str {
        match self {
            BaseRelation::Same => "same",
            BaseRelation::Behind { .. } => "behind",
            BaseRelation::Ahead { .. } => "ahead",
            BaseRelation::Diverged { .. } => "diverged",
            BaseRelation::Unrelated => "unrelated",
            BaseRelation::Unknown { .. } => "unknown",
        }
    }

    /// Commits in the base that the target lacks, when known.
    pub fn ahead_count(&self) -> Option<usize> {
        match self {
            BaseRelation::Same | BaseRelation::Behind { .. } => Some(0),
            BaseRelation::Ahead { ahead } | BaseRelation::Diverged { ahead, .. } => Some(*ahead),
            BaseRelation::Unrelated | BaseRelation::Unknown { .. } => None,
        }
    }

    /// Commits in the target that the base lacks, when known.
    pub fn behind_count(&self) -> Option<usize> {
        match self {
            BaseRelation::Same | BaseRelation::Ahead { .. } => Some(0),
            BaseRelation::Behind { behind } | BaseRelation::Diverged { behind, .. } => {
                Some(*behind)
            }
            BaseRelation::Unrelated | BaseRelation::Unknown { .. } => None,
        }
    }

    /// True only when the base is strictly behind the target, the one case where re-anchoring
    /// a Delta onto the target keeps everything the Delta was built on.
    pub fn is_behind(&self) -> bool {
        matches!(self, BaseRelation::Behind { .. })
    }

    /// Short human description relative to `target_name` (e.g. "HEAD").
    pub fn describe(&self, target_name: &str) -> String {
        fn commits(n: usize) -> String {
            if n == 1 {
                "1 commit".to_string()
            } else {
                format!("{n} commits")
            }
        }
        match self {
            BaseRelation::Same => format!("base is {target_name}"),
            BaseRelation::Behind { behind } => {
                format!("base {} behind {target_name}", commits(*behind))
            }
            BaseRelation::Ahead { ahead } => {
                format!("base {} ahead of {target_name}", commits(*ahead))
            }
            BaseRelation::Diverged { ahead, behind } => format!(
                "base diverged from {target_name}: {} ahead, {} behind",
                commits(*ahead),
                commits(*behind)
            ),
            BaseRelation::Unrelated => format!("base shares no history with {target_name}"),
            BaseRelation::Unknown { reason } => {
                format!("base relation to {target_name} unknown ({reason})")
            }
        }
    }
}

fn git(repo_root: &Path, args: &[&str]) -> std::io::Result<std::process::Output> {
    Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .env("GIT_OPTIONAL_LOCKS", "0")
        .args(args)
        .output()
}

fn is_commit(repo_root: &Path, rev: &str) -> bool {
    let spec = format!("{rev}^{{commit}}");
    git(repo_root, &["rev-parse", "--verify", "--quiet", &spec])
        .map(|o| o.status.success())
        .unwrap_or(false)
}

/// Classify `base` relative to `target` (both commit oids or revisions) by Git ancestry.
pub fn base_relation(repo_root: &Path, base: &str, target: &str) -> BaseRelation {
    if base == target && !base.is_empty() {
        return BaseRelation::Same;
    }
    if base.is_empty() || !is_commit(repo_root, base) {
        return BaseRelation::Unknown {
            reason: format!(
                "base {} is not a commit in this repository",
                &base[..base.len().min(12)]
            ),
        };
    }
    if target.is_empty() || !is_commit(repo_root, target) {
        return BaseRelation::Unknown {
            reason: format!(
                "{} is not a commit in this repository",
                &target[..target.len().min(12)]
            ),
        };
    }
    // `git merge-base` exits 1 with no output when the histories are unrelated.
    match git(repo_root, &["merge-base", base, target]) {
        Ok(o) if o.status.success() => {}
        Ok(o) if o.status.code() == Some(1) && o.stdout.is_empty() && o.stderr.is_empty() => {
            return BaseRelation::Unrelated;
        }
        Ok(o) => {
            return BaseRelation::Unknown {
                reason: format!(
                    "git merge-base failed: {}",
                    String::from_utf8_lossy(&o.stderr).trim()
                ),
            }
        }
        Err(e) => {
            return BaseRelation::Unknown {
                reason: format!("git merge-base failed: {e}"),
            }
        }
    }
    let range = format!("{base}...{target}");
    let out = match git(repo_root, &["rev-list", "--left-right", "--count", &range]) {
        Ok(o) if o.status.success() => o,
        Ok(o) => {
            return BaseRelation::Unknown {
                reason: format!(
                    "git rev-list failed: {}",
                    String::from_utf8_lossy(&o.stderr).trim()
                ),
            }
        }
        Err(e) => {
            return BaseRelation::Unknown {
                reason: format!("git rev-list failed: {e}"),
            }
        }
    };
    let text = String::from_utf8_lossy(&out.stdout);
    let mut it = text.split_whitespace().map(str::parse::<usize>);
    let (Some(Ok(ahead)), Some(Ok(behind))) = (it.next(), it.next()) else {
        return BaseRelation::Unknown {
            reason: format!("unexpected git rev-list output `{}`", text.trim()),
        };
    };
    match (ahead, behind) {
        (0, 0) => BaseRelation::Same,
        (0, behind) => BaseRelation::Behind { behind },
        (ahead, 0) => BaseRelation::Ahead { ahead },
        (ahead, behind) => BaseRelation::Diverged { ahead, behind },
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn run(dir: &Path, args: &[&str]) -> String {
        let out = Command::new("git")
            .arg("-C")
            .arg(dir)
            .args(args)
            .env("GIT_AUTHOR_NAME", "t")
            .env("GIT_AUTHOR_EMAIL", "t@example.invalid")
            .env("GIT_COMMITTER_NAME", "t")
            .env("GIT_COMMITTER_EMAIL", "t@example.invalid")
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "git {args:?}: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).trim().to_string()
    }

    fn commit(dir: &Path, file: &str, body: &str) -> String {
        std::fs::write(dir.join(file), body).unwrap();
        run(dir, &["add", file]);
        run(dir, &["commit", "-q", "-m", file]);
        run(dir, &["rev-parse", "HEAD"])
    }

    #[test]
    fn classifies_same_behind_ahead_diverged_unrelated_unknown() {
        let tmp = tempfile::TempDir::new().unwrap();
        let d = tmp.path();
        run(d, &["init", "-q", "-b", "main"]);
        let c0 = commit(d, "a.txt", "0");
        let c1 = commit(d, "a.txt", "1");
        let c2 = commit(d, "a.txt", "2");
        run(d, &["checkout", "-q", "-b", "side", &c0]);
        let s1 = commit(d, "b.txt", "s1");
        run(d, &["checkout", "-q", "--orphan", "other"]);
        run(d, &["rm", "-rf", "-q", "."]);
        let o1 = commit(d, "o.txt", "o");

        assert_eq!(base_relation(d, &c2, &c2), BaseRelation::Same);
        assert_eq!(
            base_relation(d, &c0, &c2),
            BaseRelation::Behind { behind: 2 }
        );
        assert_eq!(base_relation(d, &c2, &c1), BaseRelation::Ahead { ahead: 1 });
        assert_eq!(
            base_relation(d, &s1, &c2),
            BaseRelation::Diverged {
                ahead: 1,
                behind: 2
            }
        );
        assert_eq!(base_relation(d, &o1, &c2), BaseRelation::Unrelated);
        let missing = "0123456789abcdef0123456789abcdef01234567";
        let rel = base_relation(d, missing, &c2);
        assert_eq!(rel.label(), "unknown");
        assert!(!rel.is_behind());
        assert_eq!(rel.ahead_count(), None);
        assert_eq!(
            BaseRelation::Diverged {
                ahead: 1,
                behind: 2
            }
            .describe("HEAD"),
            "base diverged from HEAD: 1 commit ahead, 2 commits behind"
        );
    }
}

//! How a Delta's base commit relates to another commit (usually `HEAD`), by Git ancestry.
//!
//! `vepo status`, `vepo rebase`, `vepo land` and `vepo top` use this instead of comparing
//! oids: a base that differs from `HEAD` may be behind it (rebase is meaningful), ahead of it
//! (the Delta already contains `HEAD`; rebasing would drop the base's own commits), diverged,
//! from an unrelated history, or not present in the repository at all.

use std::collections::{BTreeMap, HashSet};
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

pub(super) fn git(repo_root: &Path, args: &[&str]) -> std::io::Result<std::process::Output> {
    Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .env("GIT_OPTIONAL_LOCKS", "0")
        .env("GIT_NO_LAZY_FETCH", "1")
        .args(args)
        .output()
}

fn is_commit(repo_root: &Path, rev: &str) -> bool {
    let spec = format!("{rev}^{{commit}}");
    git(repo_root, &["rev-parse", "--verify", "--quiet", &spec])
        .map(|o| o.status.success())
        .unwrap_or(false)
}

/// Reason given when a shallow clone hides the history between two commits.
pub const SHALLOW_REASON: &str =
    "shallow repository: the history connecting them is not fetched; run `git fetch --unshallow`";

/// True when `repo_root` is a shallow clone (`git rev-parse --is-shallow-repository`).
pub fn is_shallow(repo_root: &Path) -> bool {
    git(repo_root, &["rev-parse", "--is-shallow-repository"])
        .map(|o| o.status.success() && String::from_utf8_lossy(&o.stdout).trim() == "true")
        .unwrap_or(false)
}

/// Per-report answers for one pinned target. Many bases near the tip can
/// share one bounded Git walk. Keep the ordinary one-off query for small sets.
#[derive(Default)]
pub(super) struct RelationCache {
    by_base: BTreeMap<String, BaseRelation>,
}

impl RelationCache {
    pub(super) fn relation(&mut self, root: &Path, base: &str, target: &str) -> BaseRelation {
        if base == target && !base.is_empty() {
            return BaseRelation::Same;
        }
        if let Some(known) = self.by_base.get(base) {
            return known.clone();
        }
        // This miss always grows the map, even if the walk fails, so try it once.
        if self.by_base.len() == 4 && super::is_hex_oid(target) && super::is_hex_oid(base) {
            if let Some(prefix) = linear_ancestors(root, target) {
                for (n, oid) in prefix.into_iter().enumerate() {
                    self.by_base
                        .entry(oid)
                        .or_insert(BaseRelation::Behind { behind: n + 1 });
                }
            }
        }
        self.by_base
            .entry(base.to_owned())
            .or_insert_with(|| base_relation(root, base, target))
            .clone()
    }
}

fn linear_ancestors(root: &Path, target: &str) -> Option<Vec<String>> {
    let commit = format!("{target}^{{commit}}");
    let out = git(
        root,
        &["rev-list", "--parents", "--max-count=257", &commit, "--"],
    )
    .ok()?;
    if !out.status.success() || !out.stderr.is_empty() {
        return None;
    }
    linear_prefix(target, std::str::from_utf8(&out.stdout).ok()?)
}

// Along single-parent edges, every step removes exactly one reachable commit.
// The first merge itself is countable but its parents are not. A shallow root
// has no visible parents. Never infer a result from an unvisited parent ID.
fn linear_prefix(target: &str, text: &str) -> Option<Vec<String>> {
    let mut expected = target;
    let mut seen = HashSet::new();
    let mut chain = Vec::new();
    for line in text.lines() {
        let mut fields = line.split(' ');
        let oid = fields.next()?;
        if oid != expected || !seen.insert(oid) {
            return None;
        }
        if oid != target {
            chain.push(oid.to_owned());
        }
        let Some(parent) = fields.next() else { break };
        if parent.len() != target.len() || !super::is_hex_oid(parent) || seen.contains(parent) {
            return None;
        }
        if fields.next().is_some() {
            break;
        }
        expected = parent;
    }
    Some(chain)
}

fn parse_counts(text: &str) -> Option<(usize, usize)> {
    let mut words = text.split_whitespace();
    let ahead = words.next()?.parse().ok()?;
    let behind = words.next()?.parse().ok()?;
    words.next().is_none().then_some((ahead, behind))
}

// Require both inputs to peel to commits. A bare symmetric range may silently
// ignore a tree or blob. Keep revision expressions on the diagnostic path.
fn pinned_counts(root: &Path, base: &str, target: &str) -> Option<(usize, usize)> {
    if !super::is_hex_oid(base) || !super::is_hex_oid(target) {
        return None;
    }
    let range = format!("{base}^{{commit}}...{target}^{{commit}}");
    let out = git(root, &["rev-list", "--left-right", "--count", &range, "--"]).ok()?;
    if !out.status.success() || !out.stderr.is_empty() {
        return None;
    }
    parse_counts(std::str::from_utf8(&out.stdout).ok()?)
}

/// Classify `base` relative to `target` (both commit oids or revisions) by Git ancestry.
pub fn base_relation(repo_root: &Path, base: &str, target: &str) -> BaseRelation {
    if base == target && !base.is_empty() {
        return BaseRelation::Same;
    }
    // A zero side proves reachability, including in a shallow repository.
    // Two positive counts can also mean disconnected or truncated histories.
    let diverged = match pinned_counts(repo_root, base, target) {
        Some((0, 0)) => return BaseRelation::Same,
        Some((0, behind)) => return BaseRelation::Behind { behind },
        Some((ahead, 0)) => return BaseRelation::Ahead { ahead },
        Some((ahead, behind)) => Some(BaseRelation::Diverged { ahead, behind }),
        None => None,
    };
    let shallow_note = |r: String| {
        if is_shallow(repo_root) {
            format!("{r}; {SHALLOW_REASON}")
        } else {
            r
        }
    };
    if diverged.is_none() && (base.is_empty() || !is_commit(repo_root, base)) {
        return BaseRelation::Unknown {
            reason: shallow_note(format!(
                "base {} is not a commit in this repository",
                base.chars().take(12).collect::<String>()
            )),
        };
    }
    if diverged.is_none() && (target.is_empty() || !is_commit(repo_root, target)) {
        return BaseRelation::Unknown {
            reason: shallow_note(format!(
                "{} is not a commit in this repository",
                target.chars().take(12).collect::<String>()
            )),
        };
    }
    // `git merge-base` exits 1 with no output when the histories are unrelated, and also when
    // a shallow clone has cut the history that connects them: then the relation is unknown.
    match git(repo_root, &["merge-base", base, target]) {
        Ok(o) if o.status.success() => {}
        Ok(o) if o.status.code() == Some(1) && o.stdout.is_empty() && o.stderr.is_empty() => {
            if is_shallow(repo_root) {
                return BaseRelation::Unknown {
                    reason: SHALLOW_REASON.to_string(),
                };
            }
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
    if let Some(relation) = diverged {
        return relation;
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
    let Some((ahead, behind)) = parse_counts(&text) else {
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
    fn linear_prefix_rejects_gaps_cycles_and_malformed_ids() {
        let a = "a".repeat(40);
        let b = "b".repeat(40);
        let c = "c".repeat(40);
        assert_eq!(
            linear_prefix(&a, &format!("{a} {b}\n{b} {c}\n")),
            Some(vec![b.clone()])
        );
        assert_eq!(linear_prefix(&a, &format!("{a} {b}\n{c}\n")), None);
        assert_eq!(linear_prefix(&a, &format!("{a} {b}\n{b} {a}\n")), None);
        assert_eq!(linear_prefix(&a, &format!("{a} {b}\n{b} bad\n")), None);
    }

    #[test]
    fn linear_status_stops_at_merge_and_counts_both_histories_before_it() {
        let tmp = tempfile::TempDir::new().unwrap();
        let d = tmp.path();
        run(d, &["init", "-q", "-b", "main"]);
        let root = commit(d, "file", "root");
        run(d, &["checkout", "-q", "-b", "side"]);
        let side = commit(d, "side", "branch");
        run(d, &["checkout", "-q", "main"]);
        let main = commit(d, "file", "main");
        run(d, &["merge", "-q", "--no-ff", "-m", "merge", "side"]);
        let merge = run(d, &["rev-parse", "HEAD"]);
        let history: Vec<_> = (0..7).map(|i| commit(d, "file", &i.to_string())).collect();
        let tip = &history[6];
        let mut cache = RelationCache::default();
        for oid in &history[..4] {
            assert_eq!(cache.relation(d, oid, tip), base_relation(d, oid, tip));
        }
        assert_eq!(cache.by_base.len(), 4);
        assert_eq!(
            cache.relation(d, &history[4], tip),
            BaseRelation::Behind { behind: 2 }
        );
        assert_eq!(
            cache.by_base.get(&merge),
            Some(&BaseRelation::Behind { behind: 7 })
        );
        for parent in [main, side] {
            assert!(!cache.by_base.contains_key(&parent));
            assert_eq!(
                cache.relation(d, &parent, tip),
                BaseRelation::Behind { behind: 9 }
            );
        }
        assert_eq!(
            cache.relation(d, &root, tip),
            BaseRelation::Behind { behind: 10 }
        );
    }

    #[test]
    fn pinned_counts_require_commit_endpoints_and_preserve_diagnostics() {
        let tmp = tempfile::TempDir::new().unwrap();
        let d = tmp.path();
        run(d, &["init", "-q", "-b", "main"]);
        let first = commit(d, "file", "one");
        let last = commit(d, "file", "two");
        assert_eq!(pinned_counts(d, &first, &last), Some((0, 1)));
        assert_eq!(pinned_counts(d, &last, &first), Some((1, 0)));
        assert_eq!(pinned_counts(d, "main~1", "main"), None);
        assert_eq!(
            base_relation(d, "main~1", "main"),
            BaseRelation::Behind { behind: 1 }
        );
        for invalid in [
            run(d, &["rev-parse", "HEAD^{tree}"]),
            run(d, &["rev-parse", "HEAD:file"]),
            "0".repeat(first.len()),
            "missing-名名名".to_owned(),
        ] {
            assert_eq!(pinned_counts(d, &invalid, &last), None);
            assert_eq!(pinned_counts(d, &first, &invalid), None);
            let short = invalid.chars().take(12).collect::<String>();
            assert_eq!(
                base_relation(d, &invalid, &last),
                BaseRelation::Unknown {
                    reason: format!("base {short} is not a commit in this repository"),
                }
            );
            assert_eq!(
                base_relation(d, &first, &invalid),
                BaseRelation::Unknown {
                    reason: format!("{short} is not a commit in this repository"),
                }
            );
        }
    }

    #[test]
    fn shallow_history_gap_is_unknown_not_unrelated() {
        let tmp = tempfile::TempDir::new().unwrap();
        let up = tmp.path().join("up");
        std::fs::create_dir_all(&up).unwrap();
        run(&up, &["init", "-q", "-b", "main"]);
        commit(&up, "a.txt", "0");
        let c1 = commit(&up, "a.txt", "1");
        let url = format!("file://{}", up.display());
        run(tmp.path(), &["clone", "-q", "--depth", "1", &url, "clone"]);
        let clone = tmp.path().join("clone");
        let c2 = commit(&up, "a.txt", "2");
        run(&clone, &["fetch", "-q", "--depth", "1", "origin", "main"]);
        assert!(is_shallow(&clone));
        assert_eq!(pinned_counts(&clone, &c1, &c2), Some((1, 1)));
        let local = commit(&clone, "local.txt", "three");
        assert_eq!(
            base_relation(&clone, &c1, &local),
            BaseRelation::Behind { behind: 1 }
        );
        assert_eq!(linear_ancestors(&clone, &local), Some(vec![c1.clone()]));
        let rel = base_relation(&clone, &c1, &c2);
        assert_eq!(
            rel,
            BaseRelation::Unknown {
                reason: SHALLOW_REASON.to_string()
            }
        );
        run(&clone, &["fetch", "-q", "--unshallow", "origin"]);
        assert_eq!(
            base_relation(&clone, &c1, &c2),
            BaseRelation::Behind { behind: 1 }
        );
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

//! How a Delta's base commit relates to another commit (usually `HEAD`), by Git ancestry.
//!
//! `vepo status`, `vepo rebase`, `vepo land` and `vepo top` use this instead of comparing
//! oids: a base that differs from `HEAD` may be behind it (rebase is meaningful), ahead of it
//! (the Delta already contains `HEAD`; rebasing would drop the base's own commits), diverged,
//! from an unrelated history, or not present in the repository at all.

use std::collections::{BTreeMap, HashMap, HashSet};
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
    walked: bool,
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
            self.fill_recent(root, target);
        }
        self.by_base
            .entry(base.to_owned())
            .or_insert_with(|| base_relation(root, base, target))
            .clone()
    }

    fn fill_recent(&mut self, root: &Path, target: &str) {
        if self.walked {
            return;
        }
        self.walked = true;
        if let Some(prefix) = recent_ancestors(root, target) {
            for (oid, behind) in prefix {
                self.by_base
                    .entry(oid)
                    .or_insert(BaseRelation::Behind { behind });
            }
        }
    }

    /// Only a read-only report supplies the saved bases up front. Keep one-off
    /// and destructive queries on the existing lazy path.
    pub(super) fn prefetch<'a>(
        &mut self,
        root: &Path,
        target: &str,
        bases: impl Iterator<Item = &'a str>,
    ) {
        if !super::is_hex_oid(target) {
            return;
        }
        let mut seen = HashSet::new();
        let mut bases: Vec<_> = bases
            .filter(|&b| {
                b != target && b.len() == target.len() && super::is_hex_oid(b) && seen.insert(b)
            })
            .take(MAX_COMMITS)
            .collect();
        if bases.len() <= 4 {
            return;
        }
        self.fill_recent(root, target);
        bases.retain(|b| !self.by_base.contains_key(*b));
        if bases.len() > 4 {
            if let Some(counts) = ahead_counts(root, target, &bases) {
                for (oid, ahead) in counts {
                    self.by_base.insert(oid, BaseRelation::Ahead { ahead });
                }
            }
        }
    }
}

const MAX_COMMITS: usize = 1024;

fn recent_ancestors(root: &Path, target: &str) -> Option<Vec<(String, usize)>> {
    let commit = format!("{target}^{{commit}}");
    let out = git(
        root,
        &[
            "rev-list",
            "--parents",
            &format!("--max-count={MAX_COMMITS}"),
            &commit,
            "--",
        ],
    )
    .ok()?;
    if !out.status.success() || !out.stderr.is_empty() {
        return None;
    }
    let text = std::str::from_utf8(&out.stdout).ok()?;
    let linear = linear_prefix(target, text)?;
    if text.lines().count() > linear.len() + 1 {
        if let Some(counts) = merge_counts(target, text) {
            return Some(counts);
        }
    }
    Some(
        linear
            .into_iter()
            .enumerate()
            .map(|(i, id)| (id, i + 1))
            .collect(),
    )
}

// Ask Git for exactly the union of saved histories minus target's history.
// A merged side commit may be in this difference without containing target.
// Only infer Ahead when a visible path reaches target itself. Every ancestor
// outside the completed difference is already reachable from target, so it
// cannot lead back into the difference.
fn ahead_counts(root: &Path, target: &str, bases: &[&str]) -> Option<Vec<(String, usize)>> {
    let limit = format!("--max-count={}", MAX_COMMITS + 1);
    let exclude = format!("^{target}^{{commit}}");
    let mut args = vec!["rev-list", "--parents", &limit, &exclude];
    args.extend_from_slice(bases);
    args.push("--");
    let out = git(root, &args).ok()?;
    if !out.status.success() || !out.stderr.is_empty() {
        return None;
    }
    // Read one extra commit so hitting the limit cannot hide a side parent.
    let walk = bounded_walk(target.len(), std::str::from_utf8(&out.stdout).ok()?)?;
    let n = walk.ids.len();
    let boundary = *walk.index.get(target)?;
    if boundary < n {
        return None;
    }
    let mut counts = Vec::new();
    for &base in bases {
        if let Some(seen) = walk.index.get(base).and_then(|&i| walk.reach.get(i)) {
            if seen[boundary] {
                counts.push((base.to_owned(), seen[..n].iter().filter(|&&v| v).count()));
            }
        }
    }
    Some(counts)
}

struct Walk<'a> {
    ids: Vec<&'a str>,
    index: HashMap<&'a str, usize>,
    reach: Vec<Vec<bool>>,
}

fn bounded_walk(oid_len: usize, text: &str) -> Option<Walk<'_>> {
    let mut index = HashMap::new();
    let mut rows = Vec::new();
    for line in text.lines() {
        let mut fields = line.split(' ');
        let id = fields.next()?;
        if rows.len() == MAX_COMMITS
            || id.len() != oid_len
            || !super::is_hex_oid(id)
            || index.insert(id, rows.len()).is_some()
        {
            return None;
        }
        rows.push((id, fields));
    }

    // Index all visible rows first, then their distinct unseen parents.
    let n = rows.len();
    let mut edges = vec![Vec::new(); n];
    let mut budget = 4 * MAX_COMMITS;
    for (i, (_, fields)) in rows.iter().enumerate() {
        for parent in fields.clone() {
            budget = budget.checked_sub(1)?;
            if parent.len() != oid_len || !super::is_hex_oid(parent) {
                return None;
            }
            let next = index.len();
            edges[i].push(*index.entry(parent).or_insert(next));
        }
    }
    // Each row marks its visible ancestors and the first unseen parents.
    // Limit both dimensions even for octopus merges. Fall back on cycles.
    let mut reach: Vec<Vec<bool>> = Vec::with_capacity(n);
    let mut stack = Vec::new();
    for i in 0..n {
        let mut seen = vec![false; index.len()];
        stack.push(i);
        while let Some(j) = stack.pop() {
            if !seen[j] {
                seen[j] = true;
                if j < n {
                    if edges[j].contains(&i) {
                        return None;
                    }
                    stack.extend_from_slice(&edges[j]);
                }
            }
        }
        reach.push(seen);
    }

    Some(Walk {
        ids: rows.into_iter().map(|(id, _)| id).collect(),
        index,
        reach,
    })
}

// Git's ordinary walk need not be topological. A parent outside the prefix
// may lead back to a visible commit via a path we cannot see. Avoid asking
// Git to sort an arbitrarily deep history just to exclude this case.
fn merge_counts(target: &str, text: &str) -> Option<Vec<(String, usize)>> {
    let Walk { ids, reach, .. } = bounded_walk(target.len(), text)?;
    if ids.first()? != &target || reach[0].contains(&false) {
        return None;
    }
    let n = ids.len();
    // A candidate must reach the entire frontier, hence every unseen commit.
    // Also require it to reach any visible node that misses a frontier parent.
    // Every remaining visible node reaches every frontier parent, so no unseen
    // path can return to it without a cycle. Those nodes are exactly base..tip.
    let required: Vec<_> = (0..n).filter(|&i| reach[i][n..].contains(&false)).collect();
    let mut counts = Vec::new();
    for i in 1..n {
        let seen = &reach[i];
        if !seen[n..].contains(&false) && required.iter().all(|&j| seen[j]) {
            let behind = seen[..n].iter().filter(|&&v| !v).count();
            counts.push((ids[i].to_owned(), behind));
        }
    }
    Some(counts)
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
    fn linear_status_counts_both_histories_across_a_merge() {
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
            assert_eq!(
                cache.by_base.get(&parent),
                Some(&BaseRelation::Behind { behind: 9 })
            );
            assert_eq!(
                cache.relation(d, &parent, tip),
                base_relation(d, &parent, tip)
            );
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
    fn bounded_merge_counts_require_a_closed_frontier() {
        let [m, a, b, p, f, g] = ["a", "b", "c", "d", "e", "f"].map(|s| s.repeat(40));
        // Commit dates can put the common parent before one of its children.
        let text = format!("{m} {a} {b}\n{a} {p}\n{p} {f} {g}\n{b} {p}");
        assert_eq!(
            merge_counts(&m, &text),
            Some(vec![(a.clone(), 2), (p.clone(), 3), (b.clone(), 2)])
        );
        // a reaches both boundaries, but f could have b as an unseen parent.
        // The behind count for a could therefore be one or two.
        let open = format!("{m} {a} {b}\n{a} {f} {g}\n{b} {g}");
        assert_eq!(merge_counts(&m, &open), Some(vec![]));
        // A visible root can also be re-entered through an unseen edge.
        assert_eq!(
            merge_counts(&m, &format!("{m} {a} {b}\n{a} {f}\n{b}")),
            Some(vec![])
        );
        for bad in [
            format!("{m} {a} {b}\n{a} {m}\n{b}"),
            format!("{m} {a} {b}\n{a} {b}\n{b} {a}"),
            format!("{m} {a} {b}\n{a} bad\n{b}"),
            format!("{m} {a} {b}\n{a}\n{a}"),
            format!("{m} {a} {b}\n{a}\n{g}"),
        ] {
            assert_eq!(merge_counts(&m, &bad), None);
        }
    }

    #[test]
    fn cached_relations_match_git_across_overlapping_merges_and_side_branches() {
        let tmp = tempfile::TempDir::new().unwrap();
        let d = tmp.path();
        run(d, &["init", "-q", "-b", "main"]);
        let root = commit(d, "file", "root");
        let tree = run(d, &["rev-parse", "HEAD^{tree}"]);
        let node = |name: &str, parents: &[&str]| {
            let mut args = vec!["commit-tree", &tree, "-m", name];
            for &parent in parents {
                args.extend(["-p", parent]);
            }
            run(d, &args)
        };

        // Two independent merges share both parents. Their descendants merge
        // again, so neither first-parent distance nor summed path counts suffice.
        let left = node("left", &[&root]);
        let right = node("right", &[&root]);
        let lr = node("left merge", &[&left, &right]);
        let rl = node("right merge", &[&right, &left]);
        let a = node("a", &[&lr]);
        let b = node("b", &[&rl]);
        let target = node("join", &[&a, &b]);
        let ahead = node("ahead", &[&target]);
        let side = node("side", &[&lr]);
        let diverged = node("diverged", &[&side]);
        let unrelated = node("unrelated", &[]);

        let mut cache = RelationCache::default();
        let mut check = |base: &str, expected: BaseRelation| {
            let direct = base_relation(d, base, &target);
            assert_eq!(direct, expected, "fixture base {base}");
            assert_eq!(cache.relation(d, base, &target), direct, "base {base}");
        };
        use BaseRelation::*;
        check(&target, Same);
        check(&ahead, Ahead { ahead: 1 });
        check(&unrelated, Unrelated);
        check(
            &side,
            Diverged {
                ahead: 1,
                behind: 4,
            },
        );
        check(
            &diverged,
            Diverged {
                ahead: 2,
                behind: 4,
            },
        );
        for (base, behind) in [
            (&a, 3),
            (&right, 6),
            (&lr, 4),
            (&root, 7),
            (&b, 3),
            (&rl, 4),
            (&left, 6),
            (&a, 3),
        ] {
            check(base, Behind { behind });
        }
        check(
            &diverged,
            Diverged {
                ahead: 2,
                behind: 4,
            },
        );
        check(&unrelated, Unrelated);
    }

    #[test]
    fn ahead_walk_rejects_the_extra_row_signaling_truncation() {
        let text: String = (0..=MAX_COMMITS).map(|i| format!("{i:040x}\n")).collect();
        assert!(bounded_walk(40, &text).is_none());
    }

    #[test]
    fn saved_ahead_counts_include_merged_side_commits_without_classifying_them_as_ahead() {
        let tmp = tempfile::TempDir::new().unwrap();
        let d = tmp.path();
        run(d, &["init", "-q", "-b", "main"]);
        let root = commit(d, "file", "root");
        let target = commit(d, "file", "tip");
        let first = commit(d, "file", "first");
        run(d, &["checkout", "-q", "-b", "side", &root]);
        let side = commit(d, "side", "diverged");
        run(d, &["checkout", "-q", "main"]);
        run(d, &["merge", "-q", "--no-ff", "-m", "merge", "side"]);
        let merge = run(d, &["rev-parse", "HEAD"]);
        let fourth = commit(d, "file", "fourth");
        let fifth = commit(d, "file", "fifth");
        let mut cache = RelationCache::default();
        let bases = [&first, &side, &merge, &fourth, &fifth, &root];
        cache.prefetch(d, &target, bases.iter().map(|s| s.as_str()));
        assert!(!cache.by_base.contains_key(&side));
        for (id, ahead) in [(&first, 1), (&merge, 3), (&fourth, 4), (&fifth, 5)] {
            assert_eq!(cache.by_base.get(id), Some(&BaseRelation::Ahead { ahead }));
        }
        for id in bases {
            assert_eq!(
                cache.relation(d, id, &target),
                base_relation(d, id, &target)
            );
        }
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
        assert_eq!(
            recent_ancestors(&clone, &local),
            Some(vec![(c1.clone(), 1)])
        );
        assert_eq!(
            ahead_counts(&clone, &c1, &[&local, &c2]),
            Some(vec![(local, 1)])
        );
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
    fn pruning_rechecks_ancestry_when_a_fetch_shortens_history() {
        use crate::status::HeadStatus;
        use vepo_core::{BaseRef, DeltaOp, OpKind, OpTier, Provenance, VepoStore};
        let tmp = tempfile::TempDir::new().unwrap();
        let up = tmp.path().join("source");
        std::fs::create_dir_all(&up).unwrap();
        run(&up, &["init", "-q", "-b", "main"]);
        let history: Vec<_> = (0..8)
            .map(|i| commit(&up, "file", &i.to_string()))
            .collect();
        let url = format!("file://{}", up.display());
        run(tmp.path(), &["clone", "-q", "--depth", "8", &url, "local"]);
        let root = tmp.path().join("local");
        let store = VepoStore::init(&root).unwrap();
        let head = &history[7];
        let mut gc = HeadStatus::new(&root, &store, head);
        let make = |base: &str| {
            vepo_core::Delta::new(
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: base.to_owned(),
                },
                vec![DeltaOp {
                    path: "gone".into(),
                    key: "file:*".into(),
                    tier: OpTier::Blob,
                    op: OpKind::DeleteFile,
                }],
                vec![],
                Provenance::new("test", "delete"),
            )
        };
        for base in &history[1..6] {
            assert!(gc.classify(&make(base)).landed);
        }
        run(&root, &["fetch", "-q", "--depth", "1", "origin", "main"]);
        assert!(is_shallow(&root));
        assert!(!gc.classify(&make(&history[0])).landed);
        let mut report = HeadStatus::for_report(&root, &store, head);
        assert!(!report.classify(&make(&history[0])).landed);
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

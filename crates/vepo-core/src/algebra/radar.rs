//! Conflict-only pair queries for status. Keep the full algebra's ordering and IDs.
use super::{compose_deltas_with_lca, compose_paths, for_each_line_hunk, hunks_overlap, RadarKeys};
use crate::{Conflict, Delta, DeltaOp, OpKind};
use std::collections::{BTreeMap, HashMap, HashSet};
use std::sync::OnceLock;

type LineHunk = (usize, usize, String);

struct PathOps<'a> {
    ops: Vec<&'a DeltaOp>,
    declarations: Declarations<'a>,
}

// Single replacements keep their hunk cache inline. Multi-op paths get
// one sorted index per input, independent of the number of peers.
enum Declarations<'a> {
    One(Declaration<'a>),
    Many(Box<[Declaration<'a>]>),
    Unsupported,
}

struct Declaration<'a> {
    op: &'a DeltaOp,
    hunks: OnceLock<Vec<LineHunk>>,
}

impl<'a> PathOps<'a> {
    fn declarations(&self) -> Option<&[Declaration<'a>]> {
        match &self.declarations {
            Declarations::One(op) => Some(std::slice::from_ref(op)),
            Declarations::Many(ops) => Some(ops),
            Declarations::Unsupported => None,
        }
    }
}

impl<'a> Declaration<'a> {
    fn new(op: &'a DeltaOp) -> Self {
        Self {
            op,
            hunks: OnceLock::new(),
        }
    }

    fn declaration_hunks(&self, base: &str, text: &str) -> &[LineHunk] {
        self.hunks.get_or_init(|| {
            let diff = similar::TextDiff::from_lines(base, text);
            let mut hunks = Vec::new();
            for_each_line_hunk(&diff, |start, end, replacement| {
                hunks.push((start, end, replacement));
            });
            hunks
        })
    }

    fn declaration_conflict(&self, other: &Self) -> Option<bool> {
        let (a, b) = (self.op, other.op);
        if a == b {
            return Some(false);
        }
        if a.tier != crate::OpTier::Structural
            || b.tier != crate::OpTier::Structural
            || a.key != b.key
        {
            return None;
        }
        let (
            OpKind::ReplaceDecl {
                symbol: sa,
                base_hash: ha,
                base_text: Some(ba),
                text: ta,
            },
            OpKind::ReplaceDecl {
                symbol: sb,
                base_hash: hb,
                base_text: Some(bb),
                text: tb,
            },
        ) = (&a.op, &b.op)
        else {
            return None;
        };
        if sa != sb || ha != hb || ba != bb {
            return None;
        }
        let left = self.declaration_hunks(ba, ta);
        let right = other.declaration_hunks(bb, tb);
        // diff3 retains the first copy of each identical hunk. Any hunk
        // already on the left therefore cannot also conflict from the right.
        Some(right.iter().any(|r| {
            !left.contains(r) && left.iter().any(|l| hunks_overlap((l.0, l.1), (r.0, r.1)))
        }))
    }
}

// Both heads have changed this path differently. Mirror compose_paths' LCA
// reduction on borrowed operations before cloning any payloads. A revert
// conflict is ordered before ordinary path conflicts, so leave that entire
// path to the composer. Non-structural paths only check for a full revert.
fn resolved_keys<'p>(
    prior: &[&'p DeltaOp],
    left: &[&DeltaOp],
    right: &[&DeltaOp],
) -> Option<HashSet<&'p str>> {
    if left.is_empty() || right.is_empty() {
        return None;
    }
    let mut resolved = HashSet::new();
    if prior
        .iter()
        .chain(left)
        .chain(right)
        .all(|op| op.tier == crate::OpTier::Structural)
    {
        for &old in prior {
            // The composer looks up the first operation for each key, then
            // removes every entry for a resolved key, including duplicates.
            let a = left.iter().copied().find(|op| op.key == old.key);
            let b = right.iter().copied().find(|op| op.key == old.key);
            if a == b || a == Some(old) || b == Some(old) {
                resolved.insert(old.key.as_str());
            } else if a.is_none() || b.is_none() {
                return None;
            }
        }
    }
    Some(resolved)
}

/// Group borrowed operations once per head. Reuse their original sequence on each path.
pub struct RadarInput<'a> {
    delta: &'a Delta,
    paths: HashMap<&'a str, PathOps<'a>>,
    routed: bool,
}

impl<'a> RadarInput<'a> {
    pub fn new(delta: &'a Delta) -> Self {
        let mut paths = HashMap::<&str, PathOps>::new();
        let mut routed = false;
        for op in &delta.ops {
            routed |= matches!(op.op, OpKind::RenameFile { .. });
            let entry = paths.entry(&op.path).or_insert_with(|| PathOps {
                ops: Vec::new(),
                declarations: Declarations::One(Declaration::new(op)),
            });
            entry.ops.push(op);
        }
        // Keep borrowed operations outside OnceLock so RadarInput stays
        // covariant in the lifetime of the input Delta.
        if paths.len() < delta.ops.len() {
            for entry in paths.values_mut().filter(|entry| entry.ops.len() > 1) {
                if routed
                    || delta.has_conflicts()
                    || !entry.ops.iter().any(|op| {
                        matches!(
                            op.op,
                            OpKind::ReplaceDecl {
                                base_text: Some(_),
                                ..
                            }
                        )
                    })
                {
                    entry.declarations = Declarations::Unsupported;
                    continue;
                }
                let mut sorted: Vec<_> = entry.ops.iter().copied().map(Declaration::new).collect();
                sorted.sort_unstable_by(|a, b| a.op.key.cmp(&b.op.key));
                entry.declarations = if sorted
                    .windows(2)
                    .any(|pair| pair[0].op.key == pair[1].op.key)
                {
                    Declarations::Unsupported
                } else {
                    Declarations::Many(sorted.into_boxed_slice())
                };
            }
        }
        Self {
            delta,
            paths,
            routed,
        }
    }

    // The full composer may also encounter a matching pair on a path
    // ineligible for the all-declarations shortcut. Only reuse an unchanged
    // operation with a unique key in the original immutable input.
    fn declaration(&self, op: &DeltaOp) -> Option<&Declaration<'a>> {
        let items = self.paths.get(op.path.as_str())?.declarations()?;
        let i = items
            .binary_search_by(|item| item.op.key.cmp(&op.key))
            .ok()?;
        (items[i].op == op).then_some(&items[i])
    }

    pub(super) fn cached_conflict(
        &self,
        other: &Self,
        distinct: &[(crate::DeltaId, DeltaOp)],
    ) -> Option<bool> {
        let [(left, a), (right, b)] = distinct else {
            return None;
        };
        if left != &self.delta.id
            || right != &other.delta.id
            || !matches!(a.op, OpKind::ReplaceDecl { .. })
        {
            return None;
        }
        self.declaration(a)?
            .declaration_conflict(other.declaration(b)?)
    }

    fn ops(&self, path: &str) -> &[&DeltaOp] {
        self.paths
            .get(path)
            .map(|entry| entry.ops.as_slice())
            .unwrap_or_default()
    }

    /// Can this head conflict with a disjoint peer that reverted an
    /// inherited path? An absent or unchanged sequence cannot do so.
    /// For moves, conservatively include either end of the routing.
    pub fn may_conflict_with_revert(&self, ancestor: &RadarInput<'_>) -> bool {
        self.paths.iter().any(|(path, entry)| {
            let prior = ancestor.ops(path);
            !prior.is_empty() && (self.routed || entry.ops.as_slice() != prior)
        }) || (self.routed
            && self.delta.ops.iter().any(|op| {
                matches!(&op.op, OpKind::RenameFile { from } if ancestor.paths.contains_key(from.as_str()))
            }))
    }

    /// For two single edits on one path with no inherited operations,
    /// the only possible warning here is the left operation's path and key.
    /// Return None whenever the general conflict query is required.
    pub fn single_declaration_conflict(
        &self,
        other: &Self,
        ancestor: Option<&Self>,
    ) -> Option<bool> {
        let ([a], [b]) = (self.delta.ops.as_slice(), other.delta.ops.as_slice()) else {
            return None;
        };
        if a.path != b.path
            || self.routed
            || other.routed
            || self.delta.id == other.delta.id
            || self.delta.has_conflicts()
            || other.delta.has_conflicts()
            || ancestor.is_some_and(|base| !base.paths.is_empty() || base.delta.has_conflicts())
        {
            return None;
        }
        let (Declarations::One(left), Declarations::One(right)) = (
            &self.paths.values().next()?.declarations,
            &other.paths.values().next()?.declarations,
        ) else {
            return None;
        };
        left.declaration_conflict(right)
    }

    /// Status warnings only. Do not construct merged text or conflict IDs
    /// when a pair has only independent declaration comparisons.
    pub fn new_conflict_keys(&self, other: &Self, ancestor: Option<&Self>) -> Vec<String> {
        if let Some(keys) = self.declaration_keys(other, ancestor) {
            return keys;
        }
        let existing: std::collections::HashSet<_> = self
            .delta
            .conflicts
            .iter()
            .chain(&other.delta.conflicts)
            .map(|c| c.id.as_str())
            .collect();
        let mut keys = Vec::new();
        let remaining = self.pair_conflicts(other, ancestor, Some(&mut keys));
        keys.extend(
            remaining
                .into_iter()
                .filter(|c| !existing.contains(c.id.as_str()))
                .map(|c| format!("{}::{}", c.path, c.key)),
        );
        keys
    }

    fn declaration_keys(&self, other: &Self, ancestor: Option<&Self>) -> Option<Vec<String>> {
        if self.routed
            || other.routed
            || self.delta.id == other.delta.id
            || self.delta.has_conflicts()
            || other.delta.has_conflicts()
            || ancestor.is_some_and(|a| a.routed || a.delta.has_conflicts())
        {
            return None;
        }
        if let Some(base) = ancestor {
            // An inherited path is clean if the heads agree or either side
            // is unchanged. Any other case needs the full LCA reduction.
            for (&path, prior) in &base.paths {
                let left = self.ops(path);
                let right = other.ops(path);
                if left != right && left != prior.ops.as_slice() && right != prior.ops.as_slice() {
                    return None;
                }
            }
        }
        let mut keys = Vec::new();
        for (&path, left) in &self.paths {
            if ancestor.is_some_and(|a| a.paths.contains_key(path)) {
                continue;
            }
            // Without inherited edits a single writer always wins.
            let Some(right) = other.paths.get(path) else {
                continue;
            };
            let (left, right) = (left.declarations()?, right.declarations()?);
            if let ([a], [b]) = (left, right) {
                if a.op.tier == crate::OpTier::Blob || b.op.tier == crate::OpTier::Blob {
                    if a.op != b.op {
                        keys.push((path, "file:*"));
                    }
                } else if a.declaration_conflict(b)? {
                    keys.push((path, a.op.key.as_str()));
                }
                continue;
            }
            // A container replacement can conflict with a member under a
            // different key. Leave mixed top-level/member paths to compose.
            let mut member = None;
            for decl in left.iter().chain(right) {
                let OpKind::ReplaceDecl {
                    symbol,
                    base_text: Some(_),
                    ..
                } = &decl.op.op
                else {
                    return None;
                };
                let is_member = symbol.contains("::");
                if decl.op.tier != crate::OpTier::Structural
                    || member
                        .replace(is_member)
                        .is_some_and(|prev| prev != is_member)
                {
                    return None;
                }
            }
            let mut peers = right.iter().peekable();
            for a in left {
                while peers.next_if(|b| b.op.key < a.op.key).is_some() {}
                if let Some(b) = peers.next_if(|b| b.op.key == a.op.key) {
                    if a.declaration_conflict(b)? {
                        keys.push((path, a.op.key.as_str()));
                    }
                }
            }
        }
        keys.sort_unstable();
        Some(
            keys.into_iter()
                .map(|(path, key)| format!("{path}::{key}"))
                .collect(),
        )
    }

    /// Identical to composing these two heads and discarding the merged operations.
    /// This result cannot authorize publication or produce a merged Delta.
    pub fn conflicts(&self, other: &Self, ancestor: Option<&RadarInput<'_>>) -> Vec<Conflict> {
        self.pair_conflicts(other, ancestor, None)
    }

    fn pair_conflicts(
        &self,
        other: &Self,
        ancestor: Option<&RadarInput<'_>>,
        key_prefix: Option<&mut Vec<String>>,
    ) -> Vec<Conflict> {
        let heads = [self.delta, other.delta];
        // Renames can reroute edits across paths. Prior conflicts can suppress
        // the single-writer shortcut or acquire new sides. Preserve both cases.
        if self.routed
            || other.routed
            || ancestor.is_some_and(|a| a.routed)
            || self.delta.id == other.delta.id
            || heads.iter().any(|d| d.has_conflicts())
        {
            return compose_deltas_with_lca(&heads, ancestor.map(|a| a.delta)).conflicts;
        }

        let mut by_path = BTreeMap::new();
        let mut inherited = BTreeMap::new();
        let empty = HashSet::new();
        let mut include =
            |path: &str, left: &[&DeltaOp], right: &[&DeltaOp], skip: &HashSet<&str>| {
                let mut entries = Vec::with_capacity(left.len() + right.len());
                for (head, ops) in [(self.delta, left), (other.delta, right)] {
                    entries.extend(
                        ops.iter()
                            .filter(|op| skip.is_empty() || !skip.contains(op.key.as_str()))
                            .map(|op| (head.id.clone(), (*op).clone())),
                    );
                }
                if !entries.is_empty() {
                    by_path.insert(path.to_owned(), entries);
                }
            };
        if let Some(base) = ancestor {
            // A sequence equal to its ancestor yields to the other head. Two
            // agreeing heads are also clean. Empty sequences matter here:
            // reverting an inherited file can conflict with editing it.
            for (&path, PathOps { ops: prior, .. }) in &base.paths {
                let left = self.ops(path);
                let right = other.ops(path);
                if left == right || left == prior.as_slice() || right == prior.as_slice() {
                    continue;
                }
                if let Some(resolved) = resolved_keys(prior, left, right) {
                    include(path, left, right, &resolved);
                } else {
                    include(path, left, right, &empty);
                    inherited.insert(path.to_owned(), prior.iter().copied().cloned().collect());
                }
            }
        }
        // Outside the ancestor, the full composer accepts every single-writer
        // path verbatim. Keep both writers even for equal multi-op sequences:
        // cross-key checks can still report conflicts.
        for (&path, PathOps { ops: left, .. }) in &self.paths {
            if ancestor.is_some_and(|a| a.paths.contains_key(path)) {
                continue;
            }
            if let Some(PathOps { ops: right, .. }) = other.paths.get(path) {
                if left.len() == 1 && left == right {
                    continue;
                }
                include(path, left, right, &empty);
            }
        }
        if by_path.is_empty() {
            return Vec::new();
        }
        compose_paths(
            &heads,
            Vec::new(),
            by_path,
            inherited,
            key_prefix.map(|prefix| RadarKeys {
                heads: [self, other],
                prefix,
            }),
        )
        .conflicts
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{BaseRef, HashId, OpTier, Provenance};

    fn put(path: &str, value: &str) -> DeltaOp {
        DeltaOp {
            path: path.into(),
            tier: OpTier::Blob,
            key: "file:*".into(),
            op: OpKind::PutBlob {
                blob: HashId::from_bytes(value.as_bytes()),
                executable: false,
                base_hash: None,
            },
        }
    }

    fn make(ops: Vec<DeltaOp>, parent: Option<&Delta>) -> Delta {
        Delta::new(
            parent.iter().map(|p| p.id.clone()).collect(),
            BaseRef {
                repo_root: "fixture".into(),
                git_oid: "abc".into(),
            },
            ops,
            vec![],
            Provenance::new("test", "radar"),
        )
    }

    #[test]
    fn fallback_reuses_each_declarations_own_hunks() {
        let edit = |name: &str, text: &str| DeltaOp {
            path: "src.rs".into(),
            key: format!("decl:{name}#body"),
            tier: OpTier::Structural,
            op: OpKind::ReplaceDecl {
                symbol: name.into(),
                base_text: Some("a\rb\rc\rd\re\r".into()),
                base_hash: "base".into(),
                text: text.into(),
            },
        };
        let a = make(
            vec![
                edit("x", "A\rb\rc\rd\re\r"),
                edit("y::inner", "a\rb\rc\rd\rE\r"),
            ],
            None,
        );
        let left = RadarInput::new(&a);
        for text in ["X\rb\rc\rd\re\r", "a\rb\rc\rd\rY\r"] {
            let b = make(vec![edit("x", text), edit("y::inner", text)], None);
            let expected: Vec<_> = compose_deltas_with_lca(&[&a, &b], None)
                .conflicts
                .into_iter()
                .map(|c| format!("{}::{}", c.path, c.key))
                .collect();
            assert_eq!(left.new_conflict_keys(&RadarInput::new(&b), None), expected);
        }
        for op in &a.ops {
            assert!(left.declaration(op).unwrap().hunks.get().is_some());
        }
    }

    #[test]
    fn radar_inherited_revert_precedes_conflict_on_separate_shared_path() {
        let parent = make(vec![put("z", "inherited"), put("keep", "common")], None);
        let left = make(vec![put("a", "left"), put("keep", "common")], Some(&parent));
        let right = make(
            vec![
                put("z", "changed"),
                put("a", "right"),
                put("keep", "common"),
            ],
            Some(&parent),
        );
        for (a, b) in [(&left, &right), (&right, &left)] {
            let expected = compose_deltas_with_lca(&[a, b], Some(&parent)).conflicts;
            assert_eq!(
                expected.iter().map(|c| c.path.as_str()).collect::<Vec<_>>(),
                ["z", "a"]
            );
            assert_eq!(
                RadarInput::new(a).conflicts(&RadarInput::new(b), Some(&RadarInput::new(&parent))),
                expected
            );
        }
    }

    #[test]
    fn radar_matches_inherited_keys_reverts_and_whole_file_order() {
        let set = |key: &str, value: &str| DeltaOp {
            path: "config".into(),
            key: key.into(),
            tier: OpTier::Structural,
            op: OpKind::SetKey {
                key_path: format!("/{key}"),
                value_json: value.into(),
                base_value_json: None,
                after_key: None,
            },
        };
        let parent = make(vec![set("a", "0"), set("b", "0"), put("z", "base")], None);
        let duplicate = make(
            vec![
                set("a", "0"),
                set("a", "1"),
                set("b", "0"),
                put("z", "base"),
            ],
            None,
        );
        let repeated = RadarInput::new(&duplicate);
        let variants = [
            vec![],
            vec![set("a", "1"), set("b", "0")],
            vec![set("a", "0"), set("b", "1")],
            vec![set("a", "1"), set("b", "2")],
            vec![set("a", "2"), set("a", "0"), set("b", "2")],
            vec![set("b", "1")],
            vec![put("config", "whole")],
            vec![set("a", "1"), put("config", "mixed")],
        ];
        for (i, left) in variants.iter().enumerate() {
            for (j, right) in variants.iter().enumerate() {
                let mut a = left.clone();
                a.extend([put("first", "left"), put("z", "left")]);
                let mut b = right.clone();
                b.push(put("first", "right"));
                if j % 2 == 0 {
                    b.push(put("z", "right"));
                }
                let a = make(a, Some(&parent));
                let b = make(b, Some(&parent));
                let x = RadarInput::new(&a);
                let y = RadarInput::new(&b);
                let base = RadarInput::new(&parent);
                for prior in [Some(&base), Some(&repeated), None] {
                    let expected =
                        compose_deltas_with_lca(&[&a, &b], prior.map(|p| p.delta)).conflicts;
                    assert_eq!(x.conflicts(&y, prior), expected, "{i} {j}");
                    assert_eq!(
                        x.new_conflict_keys(&y, prior),
                        expected
                            .iter()
                            .map(|c| format!("{}::{}", c.path, c.key))
                            .collect::<Vec<_>>(),
                        "{i} {j}"
                    );
                }
            }
        }
    }

    #[test]
    fn radar_matches_full_composition_across_empty_equal_and_distinct_sequences() {
        let ops = [
            vec![],
            vec![put("p", "a")],
            vec![put("p", "b")],
            vec![put("p", "a"), put("p", "b")],
        ];
        for prior in &ops {
            let parent = make(prior.clone(), None);
            for a in &ops {
                for b in &ops {
                    let left = make(a.clone(), Some(&parent));
                    let right = make(b.clone(), Some(&parent));
                    let expected =
                        compose_deltas_with_lca(&[&left, &right], Some(&parent)).conflicts;
                    assert_eq!(
                        RadarInput::new(&left)
                            .conflicts(&RadarInput::new(&right), Some(&RadarInput::new(&parent))),
                        expected
                    );
                }
            }
        }
    }
}

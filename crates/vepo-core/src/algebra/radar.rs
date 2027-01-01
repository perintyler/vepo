//! Conflict-only pair queries for status. Keep the full algebra's ordering and IDs.
use super::{compose_deltas_with_lca, compose_paths};
use crate::{Conflict, Delta, DeltaOp, OpKind};
use std::collections::{BTreeMap, HashMap};

/// Group borrowed operations once per head. Reuse their original sequence on each path.
pub struct RadarInput<'a> {
    delta: &'a Delta,
    paths: HashMap<&'a str, Vec<&'a DeltaOp>>,
    routed: bool,
}

impl<'a> RadarInput<'a> {
    pub fn new(delta: &'a Delta) -> Self {
        let mut paths = HashMap::<&str, Vec<&DeltaOp>>::new();
        let mut routed = false;
        for op in &delta.ops {
            routed |= matches!(op.op, OpKind::RenameFile { .. });
            paths.entry(&op.path).or_default().push(op);
        }
        Self {
            delta,
            paths,
            routed,
        }
    }

    fn ops(&self, path: &str) -> &[&DeltaOp] {
        self.paths.get(path).map(Vec::as_slice).unwrap_or_default()
    }

    /// Can this head conflict with a disjoint peer that reverted an
    /// inherited path? An absent or unchanged sequence cannot do so.
    /// For moves, conservatively include either end of the routing.
    pub fn may_conflict_with_revert(&self, ancestor: &RadarInput<'_>) -> bool {
        self.paths.iter().any(|(path, ops)| {
            let prior = ancestor.ops(path);
            !prior.is_empty() && (self.routed || ops.as_slice() != prior)
        }) || (self.routed
            && self.delta.ops.iter().any(|op| {
                matches!(&op.op, OpKind::RenameFile { from } if ancestor.paths.contains_key(from.as_str()))
            }))
    }

    /// Identical to composing these two heads and discarding the merged operations.
    /// This result cannot authorize publication or produce a merged Delta.
    pub fn conflicts(&self, other: &Self, ancestor: Option<&RadarInput<'_>>) -> Vec<Conflict> {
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
        let mut include = |path: &str, left: &[&DeltaOp], right: &[&DeltaOp]| {
            let mut entries = Vec::with_capacity(left.len() + right.len());
            for (head, ops) in [(self.delta, left), (other.delta, right)] {
                entries.extend(ops.iter().map(|op| (head.id.clone(), (*op).clone())));
            }
            by_path.insert(path.to_owned(), entries);
        };
        if let Some(base) = ancestor {
            // A sequence equal to its ancestor yields to the other head. Two
            // agreeing heads are also clean. Empty sequences matter here:
            // reverting an inherited file can conflict with editing it.
            for (&path, prior) in &base.paths {
                let left = self.ops(path);
                let right = other.ops(path);
                if left == right || left == prior.as_slice() || right == prior.as_slice() {
                    continue;
                }
                include(path, left, right);
                inherited.insert(path.to_owned(), prior.iter().copied().cloned().collect());
            }
        }
        // Outside the ancestor, the full composer accepts every single-writer
        // path verbatim. Keep both writers even for equal multi-op sequences:
        // cross-key checks can still report conflicts.
        for (&path, left) in &self.paths {
            if ancestor.is_some_and(|a| a.paths.contains_key(path)) {
                continue;
            }
            if let Some(right) = other.paths.get(path) {
                if left.len() == 1 && left == right {
                    continue;
                }
                include(path, left, right);
            }
        }
        if by_path.is_empty() {
            return Vec::new();
        }
        compose_paths(&heads, Vec::new(), by_path, inherited).conflicts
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

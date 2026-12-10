use crate::types::{ComposeResult, Conflict, ConflictSide, Delta, DeltaId, DeltaOp, OpKind, OpTier};
use std::collections::BTreeMap;

/// Algebraically compose `N` Deltas into a single merged operation set + first-class Conflicts.
///
/// Properties:
/// - Disjoint paths always commute cleanly.
/// - Disjoint Tier-1 structural keys within the same file (e.g., `import:./a.js:foo` vs `import:./b.js:bar`,
///   `decl:helperA#body` vs `decl:helperB#body`, `decl:foo#doc` vs `decl:foo#body`,
///   `json:scripts.lint` vs `json:scripts.test`) commute with ZERO conflicts.
/// - Identical ops from multiple deltas deduplicate cleanly (idempotent).
/// - Incompatible ops on the same `(path, key)` OR Tier-3 whole-file collisions emit a
///   first-class `Conflict` object without corrupting any files.
pub fn compose_deltas(deltas: &[&Delta]) -> ComposeResult {
    // Group operations by path first so we can check file-level (Tier 3) vs fine-grained (Tier 1/2) collisions.
    let mut by_path: BTreeMap<String, Vec<(DeltaId, DeltaOp)>> = BTreeMap::new();
    for d in deltas {
        for op in &d.ops {
            by_path
                .entry(op.path.clone())
                .or_default()
                .push((d.id.clone(), op.clone()));
        }
    }

    let mut merged_ops: Vec<DeltaOp> = Vec::new();
    let mut conflicts: Vec<Conflict> = Vec::new();

    for (path, entries) in by_path {
        let has_tier3 = entries.iter().any(|(_, op)| op.tier == OpTier::Blob);
        if has_tier3 {
            // Check if all ops for this path are identical (idempotent) or from a single delta.
            let first = &entries[0].1;
            let all_same = entries.iter().all(|(_, op)| op == first);
            if all_same {
                merged_ops.push(first.clone());
            } else {
                // Check if only one unique delta touched this path (e.g. sequential ops inside one delta)
                let unique_deltas: std::collections::BTreeSet<&DeltaId> =
                    entries.iter().map(|(id, _)| id).collect();
                if unique_deltas.len() == 1 {
                    for (_, op) in entries {
                        merged_ops.push(op);
                    }
                } else {
                    let sides = entries
                        .into_iter()
                        .map(|(delta_id, op)| ConflictSide { delta_id, op })
                        .collect();
                    conflicts.push(Conflict::new(
                        path,
                        "file:*",
                        "Incompatible whole-file (Tier 3) modifications across deltas",
                        sides,
                    ));
                }
            }
            continue;
        }

        // All ops for this path are Tier 1 or Tier 2: group by semantic key.
        let mut by_key: BTreeMap<String, Vec<(DeltaId, DeltaOp)>> = BTreeMap::new();
        for (delta_id, op) in entries {
            by_key.entry(op.key.clone()).or_default().push((delta_id, op));
        }

        for (key, key_entries) in by_key {
            // Deduplicate identical operations
            let mut distinct: Vec<(DeltaId, DeltaOp)> = Vec::new();
            for (did, op) in key_entries {
                if !distinct.iter().any(|(_, existing)| existing == &op) {
                    distinct.push((did, op));
                }
            }

            if distinct.len() == 1 {
                merged_ops.push(distinct.into_iter().next().unwrap().1);
            } else {
                // Special case: AddImport + AddImport with different formatting? Already keyed by (module, symbol).
                // Any remaining mismatch on the exact same (path, key) is a true semantic conflict!
                let reason = match (&distinct[0].1.op, &distinct[1].1.op) {
                    (OpKind::ReplaceDecl { symbol, .. }, OpKind::ReplaceDecl { .. }) => {
                        format!("Concurrent edits to declaration `{symbol}`")
                    }
                    (OpKind::ReplaceDecl { symbol, .. }, OpKind::RemoveDecl { .. })
                    | (OpKind::RemoveDecl { symbol, .. }, OpKind::ReplaceDecl { .. }) => {
                        format!("Edit vs. delete conflict on declaration `{symbol}`")
                    }
                    (OpKind::SetKey { key_path, .. }, _) => {
                        format!("Concurrent edits to config key `{key_path}`")
                    }
                    _ => format!("Incompatible concurrent operations on `{key}`"),
                };
                let sides = distinct
                    .into_iter()
                    .map(|(delta_id, op)| ConflictSide { delta_id, op })
                    .collect();
                conflicts.push(Conflict::new(path.clone(), key, reason, sides));
            }
        }
    }

    ComposeResult {
        ops: merged_ops,
        conflicts,
    }
}

/// Resolve a conflict in a composed Delta by choosing a replacement `DeltaOp` (or dropping it).
pub fn resolve_conflict(
    delta: &Delta,
    conflict_id: &str,
    chosen_op: Option<DeltaOp>,
    provenance: crate::types::Provenance,
) -> Option<Delta> {
    let idx = delta
        .conflicts
        .iter()
        .position(|c| c.id.as_str() == conflict_id || c.id.short() == conflict_id)?;

    let mut new_conflicts = delta.conflicts.clone();
    new_conflicts.remove(idx);

    let mut new_ops = delta.ops.clone();
    if let Some(op) = chosen_op {
        new_ops.push(op);
    }

    Some(Delta::new(
        vec![delta.id.clone()],
        delta.base.clone(),
        new_ops,
        new_conflicts,
        provenance,
    ))
}

use crate::types::{
    ComposeResult, Conflict, ConflictSide, Delta, DeltaId, DeltaOp, OpKind, OpTier,
};
use std::collections::{BTreeMap, BTreeSet};

/// Extract the symbol name if an op targets a declaration (`#body` or `#doc`).
fn decl_symbol_of(op: &OpKind) -> Option<&str> {
    match op {
        OpKind::AddDecl { symbol, .. }
        | OpKind::RemoveDecl { symbol, .. }
        | OpKind::ReplaceDecl { symbol, .. }
        | OpKind::ReplaceDoc { symbol, .. } => Some(symbol.as_str()),
        _ => None,
    }
}

/// Parse a Tier-2 hunk key (`hunk:<start>..<end>`) into `(start, end)`.
fn parse_hunk_range(key: &str) -> Option<(usize, usize)> {
    let rest = key.strip_prefix("hunk:")?;
    let (s, e) = rest.split_once("..")?;
    Some((s.parse().ok()?, e.parse().ok()?))
}

fn hunks_overlap(a: (usize, usize), b: (usize, usize)) -> bool {
    if a.0 == a.1 && b.0 == b.1 {
        a.0 == b.0
    } else if a.0 == a.1 {
        a.0 >= b.0 && a.0 <= b.1
    } else if b.0 == b.1 {
        b.0 >= a.0 && b.0 <= a.1
    } else {
        a.0 < b.1 && b.0 < a.1
    }
}

/// Algebraically compose `N` Deltas into a single merged operation set + first-class Conflicts.
///
/// Safety invariants:
/// - Disjoint paths always commute cleanly.
/// - Disjoint Tier-1 structural keys within the same file commute with ZERO conflicts, **EXCEPT**:
///   1. If one delta emits `RemoveDecl(sym)` and another touches `sym` under ANY key (`#doc` or `#body`),
///      a first-class `Conflict` is emitted (preventing overlapping byte-range corruption!).
///   2. If two different deltas both edit imports for the same module (remove+add), a `Conflict` is emitted
///      instead of silently duplicating imports.
/// - Identical ops from multiple deltas deduplicate cleanly (idempotent).
/// - Incompatible ops on the same `(path, key)` OR Tier-3 whole-file collisions emit a
///   first-class `Conflict` object without corrupting any files.
pub fn compose_deltas(deltas: &[&Delta]) -> ComposeResult {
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
            let first = &entries[0].1;
            let all_same = entries.iter().all(|(_, op)| op == first);
            if all_same {
                merged_ops.push(first.clone());
            } else {
                let unique_deltas: BTreeSet<&DeltaId> = entries.iter().map(|(id, _)| id).collect();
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

        // --- Cross-key safety check 1: RemoveDecl(sym) vs ANY other op on `sym` (#doc or #body) ---
        let mut removed_symbols: BTreeSet<String> = BTreeSet::new();
        for (_, op) in &entries {
            if let OpKind::RemoveDecl { symbol, .. } = &op.op {
                removed_symbols.insert(symbol.clone());
            }
        }

        let mut conflicted_symbols: BTreeSet<String> = BTreeSet::new();
        for sym in &removed_symbols {
            let sym_entries: Vec<&(DeltaId, DeltaOp)> = entries
                .iter()
                .filter(|(_, op)| decl_symbol_of(&op.op) == Some(sym.as_str()))
                .collect();
            let unique_ops: Vec<&DeltaOp> = {
                let mut v: Vec<&DeltaOp> = Vec::new();
                for (_, op) in &sym_entries {
                    if !v.contains(&op) {
                        v.push(op);
                    }
                }
                v
            };
            if unique_ops.len() > 1 {
                conflicted_symbols.insert(sym.clone());
                let sides = sym_entries
                    .into_iter()
                    .map(|(delta_id, op)| ConflictSide {
                        delta_id: delta_id.clone(),
                        op: op.clone(),
                    })
                    .collect();
                conflicts.push(Conflict::new(
                    path.clone(),
                    format!("decl:{sym}"),
                    format!("Remove vs. modify conflict on declaration `{sym}`"),
                    sides,
                ));
            }
        }

        // --- Cross-key safety check 2: multiple deltas editing imports for the same module ---
        let mut import_deltas_by_module: BTreeMap<String, BTreeSet<DeltaId>> = BTreeMap::new();
        for (did, op) in &entries {
            match &op.op {
                OpKind::AddImport { module, .. } | OpKind::RemoveImport { module, .. } => {
                    import_deltas_by_module
                        .entry(module.clone())
                        .or_default()
                        .insert(did.clone());
                }
                _ => {}
            }
        }
        let mut conflicted_import_modules: BTreeSet<String> = BTreeSet::new();
        for (module, dids) in &import_deltas_by_module {
            if dids.len() > 1 {
                let mod_entries: Vec<&(DeltaId, DeltaOp)> = entries
                    .iter()
                    .filter(|(_, op)| match &op.op {
                        OpKind::AddImport { module: m, .. }
                        | OpKind::RemoveImport { module: m, .. } => m == module,
                        _ => false,
                    })
                    .collect();
                // If all deltas made the exact same import change, allow deduplication; otherwise conflict!
                let first_op = &mod_entries[0].1;
                let all_identical = mod_entries.iter().all(|(_, op)| op == first_op);
                if !all_identical {
                    conflicted_import_modules.insert(module.clone());
                    let sides = mod_entries
                        .into_iter()
                        .map(|(delta_id, op)| ConflictSide {
                            delta_id: delta_id.clone(),
                            op: op.clone(),
                        })
                        .collect();
                    conflicts.push(Conflict::new(
                        path.clone(),
                        format!("import:{module}"),
                        format!("Concurrent modifications to imports from module `{module}`"),
                        sides,
                    ));
                }
            }
        }

        // --- Cross-key safety check 3: overlapping Tier-2 hunk line ranges across different deltas ---
        let hunk_entries: Vec<&(DeltaId, DeltaOp)> = entries
            .iter()
            .filter(|(_, op)| op.tier == OpTier::Anchored && parse_hunk_range(&op.key).is_some())
            .collect();
        let mut conflicted_hunk_keys: BTreeSet<String> = BTreeSet::new();
        for i in 0..hunk_entries.len() {
            for j in (i + 1)..hunk_entries.len() {
                let (da, oa) = hunk_entries[i];
                let (db, ob) = hunk_entries[j];
                if da == db || oa == ob {
                    continue;
                }
                if let (Some(ra), Some(rb)) = (parse_hunk_range(&oa.key), parse_hunk_range(&ob.key))
                {
                    if hunks_overlap(ra, rb) && oa.key != ob.key {
                        conflicted_hunk_keys.insert(oa.key.clone());
                        conflicted_hunk_keys.insert(ob.key.clone());
                        conflicts.push(Conflict::new(
                            path.clone(),
                            format!("hunk:{}..{}", ra.0.min(rb.0), ra.1.max(rb.1)),
                            "Overlapping anchored hunk edits across deltas",
                            vec![
                                ConflictSide {
                                    delta_id: da.clone(),
                                    op: oa.clone(),
                                },
                                ConflictSide {
                                    delta_id: db.clone(),
                                    op: ob.clone(),
                                },
                            ],
                        ));
                    }
                }
            }
        }

        // Remaining Tier-1/Tier-2 ops: group by semantic key.
        let mut by_key: BTreeMap<String, Vec<(DeltaId, DeltaOp)>> = BTreeMap::new();
        for (delta_id, op) in entries {
            if conflicted_hunk_keys.contains(&op.key) {
                continue;
            }
            if let Some(sym) = decl_symbol_of(&op.op) {
                if conflicted_symbols.contains(sym) {
                    continue;
                }
            }
            match &op.op {
                OpKind::AddImport { module, .. } | OpKind::RemoveImport { module, .. }
                    if conflicted_import_modules.contains(module) =>
                {
                    continue;
                }
                _ => {}
            }
            by_key
                .entry(op.key.clone())
                .or_default()
                .push((delta_id, op));
        }

        for (key, key_entries) in by_key {
            let mut distinct: Vec<(DeltaId, DeltaOp)> = Vec::new();
            for (did, op) in key_entries {
                if !distinct.iter().any(|(_, existing)| existing == &op) {
                    distinct.push((did, op));
                }
            }

            if distinct.len() == 1 {
                merged_ops.push(distinct.into_iter().next().unwrap().1);
            } else {
                let reason = match (&distinct[0].1.op, &distinct[1].1.op) {
                    (OpKind::ReplaceDecl { symbol, .. }, OpKind::ReplaceDecl { .. }) => {
                        format!("Concurrent edits to declaration `{symbol}`")
                    }
                    (OpKind::ReplaceDoc { symbol, .. }, OpKind::ReplaceDoc { .. }) => {
                        format!("Concurrent edits to doc comment on `{symbol}`")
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

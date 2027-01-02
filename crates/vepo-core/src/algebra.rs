mod radar;
use crate::types::{
    ComposeResult, Conflict, ConflictSide, Delta, DeltaId, DeltaOp, OpKind, OpTier,
};
pub use radar::RadarInput;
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

/// Extract leaf imported symbol identifiers from Rust `use ...` or Python `from ... import ...` statements.
fn extract_non_js_import_idents(stmt: &str) -> Vec<String> {
    let trimmed = stmt.trim().trim_end_matches(';').trim();
    let mut out = Vec::new();
    if let Some(rest) = trimmed
        .strip_prefix("use ")
        .or_else(|| trimmed.strip_prefix("pub use "))
    {
        if let (Some(l), Some(r)) = (rest.find('{'), rest.rfind('}')) {
            if l < r {
                for part in rest[l + 1..r].split(',') {
                    let p = part.trim();
                    if p.is_empty() || p == "self" {
                        continue;
                    }
                    let leaf = p
                        .split(" as ")
                        .last()
                        .unwrap_or(p)
                        .rsplit("::")
                        .next()
                        .unwrap_or("")
                        .trim();
                    if !leaf.is_empty() && leaf != "*" {
                        out.push(leaf.to_string());
                    }
                }
            }
        } else {
            let leaf = rest
                .split(" as ")
                .last()
                .unwrap_or(rest)
                .rsplit("::")
                .next()
                .unwrap_or("")
                .trim();
            if !leaf.is_empty() && leaf != "*" {
                out.push(leaf.to_string());
            }
        }
    } else if let Some(idx) = trimmed.find(" import ") {
        let rhs = trimmed[idx + 8..]
            .trim()
            .trim_matches(|c| c == '(' || c == ')');
        for part in rhs.split(',') {
            let leaf = part.trim().split(" as ").last().unwrap_or("").trim();
            if !leaf.is_empty() && leaf != "*" {
                out.push(leaf.to_string());
            }
        }
    }
    out
}

// Share the exact same grouping and line boundaries with conflict-only queries.
fn for_each_line_hunk(
    diff: &similar::TextDiff<'_, '_, '_, str>,
    mut emit: impl FnMut(usize, usize, String),
) {
    let base_lines = diff.old_slices();
    let new_lines: &[&str] = diff.new_slices();
    for group in diff.grouped_ops(0) {
        let mut old_start = usize::MAX;
        let mut old_end = 0usize;
        let mut new_buf = String::new();
        let mut has_change = false;
        for dop in group {
            match dop {
                similar::DiffOp::Equal { old_index, len, .. } => {
                    old_start = old_start.min(old_index);
                    old_end = old_end.max(old_index + len);
                    for line in &base_lines[old_index..old_index + len] {
                        new_buf.push_str(line);
                    }
                }
                similar::DiffOp::Delete {
                    old_index, old_len, ..
                } => {
                    has_change = true;
                    old_start = old_start.min(old_index);
                    old_end = old_end.max(old_index + old_len);
                }
                similar::DiffOp::Insert {
                    old_index,
                    new_index,
                    new_len,
                } => {
                    has_change = true;
                    old_start = old_start.min(old_index);
                    old_end = old_end.max(old_index);
                    for line in &new_lines[new_index..new_index + new_len] {
                        new_buf.push_str(line);
                    }
                }
                similar::DiffOp::Replace {
                    old_index,
                    old_len,
                    new_index,
                    new_len,
                } => {
                    has_change = true;
                    old_start = old_start.min(old_index);
                    old_end = old_end.max(old_index + old_len);
                    for line in &new_lines[new_index..new_index + new_len] {
                        new_buf.push_str(line);
                    }
                }
            }
        }
        if has_change && old_start != usize::MAX {
            emit(old_start, old_end, new_buf);
        }
    }
}

/// Commutative, associative N-way line diff3 merge for UTF-8 texts sharing one `base_text`.
/// Returns `Some(merged_text)` if every pair of line hunks from different sides is strictly
/// non-overlapping and non-adjacent (matching `git merge-file`), else `None`.
pub fn diff3_merge_nway(base_text: &str, side_texts: &[&str]) -> Option<String> {
    if side_texts.len() < 2 {
        return side_texts.first().map(|s| (*s).to_string());
    }
    let diffs: Vec<_> = side_texts
        .iter()
        .map(|stext| similar::TextDiff::from_lines(base_text, stext))
        .collect();
    // Index with the diff's own line slices: `similar` also ends a line at a lone `\r`,
    // so splitting on `\n` here would disagree with the indices in its ops.
    let base_lines: &[&str] = diffs[0].old_slices();
    // Collect `(side_idx, old_start, old_end, replacement_string)` hunks per side.
    let mut all_hunks: Vec<(usize, usize, usize, String)> = Vec::new();
    for (side_idx, diff) in diffs.iter().enumerate() {
        for_each_line_hunk(diff, |start, end, replacement| {
            all_hunks.push((side_idx, start, end, replacement));
        });
    }

    // Deduplicate identical hunks from multiple sides (idempotent)
    let mut unique_hunks: Vec<(usize, usize, usize, String)> = Vec::new();
    for h in all_hunks {
        if !unique_hunks
            .iter()
            .any(|u| u.1 == h.1 && u.2 == h.2 && u.3 == h.3)
        {
            unique_hunks.push(h);
        }
    }

    // Check pairwise overlap/adjacency across different sides (commutative & associative!)
    for i in 0..unique_hunks.len() {
        for j in (i + 1)..unique_hunks.len() {
            if unique_hunks[i].0 != unique_hunks[j].0
                && hunks_overlap(
                    (unique_hunks[i].1, unique_hunks[i].2),
                    (unique_hunks[j].1, unique_hunks[j].2),
                )
            {
                return None;
            }
        }
    }

    // Apply all surviving hunks in descending `old_start` order onto `base_lines`
    unique_hunks.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| b.2.cmp(&a.2)));
    let mut out_lines: Vec<String> = base_lines.iter().map(|s| (*s).to_string()).collect();
    for (_, s, e, rep) in unique_hunks {
        out_lines.splice(s..e, [rep]);
    }
    Some(out_lines.concat())
}

/// Commutative, associative N-way line diff3 merge for same-key `ReplaceDecl` ops sharing one `base_text`.
/// Returns `Some(merged_op)` if every pair of edits from different sides is strictly non-overlapping and
/// non-adjacent (matching `git merge-file`), else `None` to emit a first-class conflict.
fn try_merge_replace_decls_nway(distinct: &[(DeltaId, DeltaOp)]) -> Option<DeltaOp> {
    if distinct.len() < 2 {
        return None;
    }
    let first = &distinct[0].1;
    let (symbol, base_hash, base_text) = match &first.op {
        OpKind::ReplaceDecl {
            symbol,
            base_hash,
            base_text: Some(bt),
            ..
        } => (symbol.clone(), base_hash.clone(), bt.clone()),
        _ => return None,
    };
    let mut side_texts: Vec<&str> = Vec::with_capacity(distinct.len());
    for (_, op) in distinct {
        match &op.op {
            OpKind::ReplaceDecl {
                symbol: s,
                base_hash: bh,
                text,
                base_text: Some(bt),
            } if s == &symbol && bh == &base_hash && bt == &base_text => {
                side_texts.push(text.as_str());
            }
            _ => return None,
        }
    }

    let merged_text = diff3_merge_nway(base_text.as_str(), &side_texts)?;
    Some(DeltaOp {
        path: first.path.clone(),
        tier: OpTier::Structural,
        key: first.key.clone(),
        op: OpKind::ReplaceDecl {
            symbol,
            base_hash,
            text: merged_text,
            base_text: Some(base_text),
        },
    })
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
        // Adjacent-line edits (`a.1 == b.0` or `b.1 == a.0`) conflict, matching `git merge-file`.
        a.0 <= b.1 && b.0 <= a.1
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
    compose_deltas_with_lca(deltas, None)
}

// LCA-aware 3-way algebraic composition of `N` sibling Deltas that share a common ancestor `lca`.
// When `lca` is `Some` and non-empty, each sibling's contribution is evaluated relative to `lca`.

pub fn compose_deltas_with_lca(deltas: &[&Delta], lca: Option<&Delta>) -> ComposeResult {
    let mut conflicts: Vec<Conflict> = Vec::new();
    let mut seen_conflict_ids: BTreeSet<String> = BTreeSet::new();
    // Preserve any unresolved conflicts already present on input deltas!
    for d in deltas {
        for c in &d.conflicts {
            if seen_conflict_ids.insert(c.id.0.clone()) {
                conflicts.push(c.clone());
            }
        }
    }

    // --- Pre-pass: Rename/Move Tracking (`RenameFile { from }` on path `to`) ---
    // If Agent A renames `from -> to` and Agent B edits `from`, Agent B's ops automatically
    // follow the rename onto `to`! If two deltas rename `from` to DIFFERENT destinations, conflict.
    let mut renames: BTreeMap<String, Vec<(DeltaId, String, DeltaOp)>> = BTreeMap::new();
    for d in deltas {
        for op in &d.ops {
            if let OpKind::RenameFile { from } = &op.op {
                renames.entry(from.clone()).or_default().push((
                    d.id.clone(),
                    op.path.clone(),
                    op.clone(),
                ));
            }
        }
    }

    let mut active_rename_map: BTreeMap<String, String> = BTreeMap::new();
    let mut conflicted_renames: BTreeSet<String> = BTreeSet::new();
    for (from, targets) in &renames {
        let unique_dests: BTreeSet<&str> = targets.iter().map(|(_, to, _)| to.as_str()).collect();
        if unique_dests.len() > 1 {
            conflicted_renames.insert(from.clone());
            let sides = targets
                .iter()
                .map(|(did, _, op)| ConflictSide {
                    delta_id: did.clone(),
                    op: op.clone(),
                })
                .collect();
            conflicts.push(Conflict::new(
                from.clone(),
                "file:rename",
                format!("Conflicting concurrent renames of `{from}`"),
                sides,
            ));
        } else if let Some((_, to, _)) = targets.first() {
            active_rename_map.insert(from.clone(), to.clone());
        }
    }

    // Also enforce at most ONE source per destination (`one.txt -> winner.txt` vs `two.txt -> winner.txt`) [RB-1]
    let mut by_dest: BTreeMap<String, Vec<(DeltaId, String, DeltaOp)>> = BTreeMap::new();
    for (from, targets) in &renames {
        if conflicted_renames.contains(from) {
            continue;
        }
        for (did, to, op) in targets {
            by_dest
                .entry(to.clone())
                .or_default()
                .push((did.clone(), from.clone(), op.clone()));
        }
    }
    let mut conflicted_rename_dests: BTreeSet<String> = BTreeSet::new();
    for (to, entries) in &by_dest {
        let unique_sources: BTreeSet<&str> =
            entries.iter().map(|(_, from, _)| from.as_str()).collect();
        if unique_sources.len() > 1 {
            conflicted_rename_dests.insert(to.clone());
            for (_, from, _) in entries {
                active_rename_map.remove(from);
                conflicted_renames.insert(from.clone());
            }
            let sides = entries
                .iter()
                .map(|(did, _, op)| ConflictSide {
                    delta_id: did.clone(),
                    op: op.clone(),
                })
                .collect();
            conflicts.push(Conflict::new(
                to.clone(),
                "file:rename:dest",
                format!("Conflicting concurrent renames onto destination `{to}`"),
                sides,
            ));
        }
    }

    // Within a Delta carrying a move, edits to the old name describe an
    // independent recreation. Only edits from a side without that move
    // follow the original file. Apply the same rule to an inherited move.
    fn moved_sources(delta: &Delta) -> BTreeSet<&str> {
        delta
            .ops
            .iter()
            .filter_map(|op| match &op.op {
                OpKind::RenameFile { from } => Some(from.as_str()),
                _ => None,
            })
            .collect()
    }
    let route = |local: &BTreeSet<&str>, op: &DeltaOp| {
        if matches!(op.op, OpKind::DeleteFile) || local.contains(op.path.as_str()) {
            return None;
        }
        active_rename_map.get(&op.path)
    };

    let mut by_path: BTreeMap<String, Vec<(DeltaId, DeltaOp)>> = BTreeMap::new();
    for d in deltas {
        let local = moved_sources(d);
        for op in &d.ops {
            // Skip conflicting rename ops and their paired source deletes (already recorded as Conflict)
            if let OpKind::RenameFile { from } = &op.op {
                if conflicted_renames.contains(from) || conflicted_rename_dests.contains(&op.path) {
                    continue;
                }
            }
            if matches!(op.op, OpKind::DeleteFile) && conflicted_renames.contains(&op.path) {
                continue;
            }
            let mut routed = op.clone();
            if let Some(new_path) = route(&local, op) {
                routed.path.clone_from(new_path);
            }
            by_path
                .entry(routed.path.clone())
                .or_default()
                .push((d.id.clone(), routed));
        }
    }

    let mut lca_by_path: BTreeMap<String, Vec<DeltaOp>> = BTreeMap::new();
    if let Some(ancestor) = lca.filter(|a| !a.ops.is_empty()) {
        let local = moved_sources(ancestor);
        for op in &ancestor.ops {
            let mut routed = op.clone();
            if let Some(new_path) = route(&local, op) {
                routed.path.clone_from(new_path);
            }
            lca_by_path
                .entry(routed.path.clone())
                .or_default()
                .push(routed);
        }
    }
    compose_paths(deltas, conflicts, by_path, lca_by_path, None)
}

struct RadarKeys<'a, 'd> {
    heads: [&'a RadarInput<'d>; 2],
    prefix: &'a mut Vec<String>,
}

fn compose_paths(
    deltas: &[&Delta],
    mut conflicts: Vec<Conflict>,
    mut by_path: BTreeMap<String, Vec<(DeltaId, DeltaOp)>>,
    lca_by_path: BTreeMap<String, Vec<DeltaOp>>,
    mut radar: Option<RadarKeys<'_, '_>>,
) -> ComposeResult {
    let mut merged_ops: Vec<DeltaOp> = Vec::new();

    // --- LCA-aware 3-way reduction for paths inherited from a shared ancestor ---
    if !lca_by_path.is_empty() {
        for (path, mut lca_ops) in lca_by_path {
            let path_entries = by_path.get(&path).map(Vec::as_slice).unwrap_or_default();
            let all_structural = lca_ops.iter().all(|o| o.tier == OpTier::Structural)
                && path_entries.iter().all(|(_, o)| {
                    o.tier == OpTier::Structural || matches!(o.op, OpKind::RenameFile { .. })
                });

            // Operation order can determine source order (e.g. two declarations
            // inserted at one anchor). Only merge by key when siblings actually
            // disagree. Compare content at its routed path, leaving moves separate.
            lca_ops.retain(|op| !matches!(op.op, OpKind::RenameFile { .. }));
            let mut changed = Vec::new();
            let mut unchanged_ids = BTreeSet::new();
            for d in deltas {
                let ops: Vec<_> = path_entries
                    .iter()
                    .filter(|(did, o)| did == &d.id && !matches!(o.op, OpKind::RenameFile { .. }))
                    .map(|(_, o)| o.clone())
                    .collect();
                if ops == lca_ops {
                    unchanged_ids.insert(d.id.clone());
                } else {
                    changed.push((d.id.clone(), ops));
                }
            }
            if changed.windows(2).all(|pair| pair[0].1 == pair[1].1) {
                // No changes inherit the ancestor. One agreed sequence wins
                // verbatim, including an empty sequence reverting to Git.
                merged_ops.extend(changed.pop().map_or(lca_ops, |(_, ops)| ops));
                if let Some(entries) = by_path.get_mut(&path) {
                    entries.retain(|(_, o)| matches!(o.op, OpKind::RenameFile { .. }));
                    if entries.is_empty() {
                        by_path.remove(&path);
                    }
                }
                continue;
            }

            if all_structural {
                let mut resolved_keys: BTreeSet<String> = BTreeSet::new();
                let mut drop_unchanged_for_key: BTreeMap<String, BTreeSet<DeltaId>> =
                    BTreeMap::new();

                for lca_op in &lca_ops {
                    let k = &lca_op.key;
                    let mut changed: Vec<(DeltaId, Option<DeltaOp>)> = Vec::new();
                    let mut unchanged_ids: BTreeSet<DeltaId> = BTreeSet::new();
                    for d in deltas {
                        let d_op = path_entries
                            .iter()
                            .find(|(did, o)| did == &d.id && &o.key == k)
                            .map(|(_, o)| o.clone());
                        if d_op.as_ref() == Some(lca_op) {
                            unchanged_ids.insert(d.id.clone());
                        } else {
                            changed.push((d.id.clone(), d_op));
                        }
                    }

                    if changed.is_empty() {
                        merged_ops.push(lca_op.clone());
                        resolved_keys.insert(k.clone());
                    } else {
                        let first_state = &changed[0].1;
                        if changed.iter().all(|(_, st)| st == first_state) {
                            if let Some(new_op) = first_state {
                                merged_ops.push(new_op.clone());
                            }
                            // If `first_state` is None, all changed siblings reverted `k` to base -> omit!
                            resolved_keys.insert(k.clone());
                        } else {
                            let has_revert = changed.iter().any(|(_, st)| st.is_none());
                            if has_revert {
                                let mut sides: Vec<ConflictSide> = changed
                                    .into_iter()
                                    .filter_map(|(did, st)| {
                                        st.map(|op| ConflictSide { delta_id: did, op })
                                    })
                                    .collect();
                                sides.sort_by(|a, b| a.delta_id.0.cmp(&b.delta_id.0));
                                conflicts.push(Conflict::new(
                                    path.clone(),
                                    k.clone(),
                                    format!(
                                        "Concurrent revert and modification of `{k}` relative to shared ancestor"
                                    ),
                                    sides,
                                ));
                                resolved_keys.insert(k.clone());
                            } else {
                                drop_unchanged_for_key.insert(k.clone(), unchanged_ids);
                            }
                        }
                    }
                }

                if let Some(entries) = by_path.get_mut(&path) {
                    entries.retain(|(did, op)| {
                        if resolved_keys.contains(&op.key) {
                            return false;
                        }
                        if let Some(un_ids) = drop_unchanged_for_key.get(&op.key) {
                            if un_ids.contains(did) {
                                return false;
                            }
                        }
                        true
                    });
                    if entries.is_empty() {
                        by_path.remove(&path);
                    }
                }
            } else if changed.iter().any(|(_, ops)| ops.is_empty()) {
                let mut sides: Vec<ConflictSide> = changed
                    .into_iter()
                    .flat_map(|(did, ops)| {
                        ops.into_iter().map(move |op| ConflictSide {
                            delta_id: did.clone(),
                            op,
                        })
                    })
                    .collect();
                sides.sort_by(|a, b| {
                    a.delta_id
                        .0
                        .cmp(&b.delta_id.0)
                        .then_with(|| a.op.key.cmp(&b.op.key))
                });
                conflicts.push(Conflict::new(
                            path.clone(),
                            "file:*",
                            format!(
                                "Concurrent revert and modification of `{path}` relative to shared ancestor"
                            ),
                            sides,
                        ));
                if let Some(entries) = by_path.get_mut(&path) {
                    entries.retain(|(_, o)| matches!(o.op, OpKind::RenameFile { .. }));
                    if entries.is_empty() {
                        by_path.remove(&path);
                    }
                }
            } else if let Some(entries) = by_path.get_mut(&path) {
                // Multiple siblings modified `path` differently relative to LCA: drop stale LCA copies.
                entries.retain(|(did, o)| {
                    matches!(o.op, OpKind::RenameFile { .. }) || !unchanged_ids.contains(did)
                });
            }
        }
    }

    for (path, entries) in by_path {
        // A single writer already supplied a checked sequence. Regrouping
        // by semantic key can reorder dependent edits in that sequence.
        if !conflicts.iter().any(|c| c.path == path)
            && entries.first().is_some_and(|(writer, _)| {
                entries
                    .iter()
                    .all(|(id, op)| id == writer && !matches!(op.op, OpKind::RenameFile { .. }))
            })
        {
            merged_ops.extend(entries.into_iter().map(|(_, op)| op));
            continue;
        }
        // Pull out any `RenameFile` ops on `path` first — they coexist cleanly with Tier-1/Tier-2 edits!
        let mut rename_ops: Vec<DeltaOp> = Vec::new();
        let mut non_rename_entries: Vec<(DeltaId, DeltaOp)> = Vec::new();
        for (did, op) in entries {
            if matches!(op.op, OpKind::RenameFile { .. }) {
                if !rename_ops.contains(&op) {
                    rename_ops.push(op);
                }
            } else {
                non_rename_entries.push((did, op));
            }
        }
        merged_ops.extend(rename_ops);
        if non_rename_entries.is_empty() {
            continue;
        }
        let entries = non_rename_entries;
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

        let mut container_ops_syms: BTreeSet<String> = BTreeSet::new();
        for (_, op) in &entries {
            if let OpKind::ReplaceDecl { symbol, .. } | OpKind::RemoveDecl { symbol, .. } = &op.op {
                if !symbol.contains("::") {
                    container_ops_syms.insert(symbol.clone());
                }
            }
        }
        let mut conflicted_symbols: BTreeSet<String> = BTreeSet::new();
        for csym in &container_ops_syms {
            let prefix = format!("{csym}::");
            let has_member = entries.iter().any(|(_, op)| {
                decl_symbol_of(&op.op)
                    .map(|s| s.starts_with(&prefix))
                    .unwrap_or(false)
            });
            if has_member {
                let involved: Vec<&(DeltaId, DeltaOp)> = entries
                    .iter()
                    .filter(|(_, op)| {
                        decl_symbol_of(&op.op)
                            .map(|s| s == csym.as_str() || s.starts_with(&prefix))
                            .unwrap_or(false)
                    })
                    .collect();
                let dids: BTreeSet<&DeltaId> = involved.iter().map(|(d, _)| d).collect();
                if dids.len() > 1 {
                    conflicted_symbols.insert(csym.clone());
                    for (_, op) in &involved {
                        if let Some(s) = decl_symbol_of(&op.op) {
                            conflicted_symbols.insert(s.to_string());
                        }
                    }
                    let sides = involved
                        .into_iter()
                        .map(|(delta_id, op)| ConflictSide {
                            delta_id: delta_id.clone(),
                            op: op.clone(),
                        })
                        .collect();
                    conflicts.push(Conflict::new(
                        path.clone(),
                        format!("decl:{csym}"),
                        format!("Container `{csym}` edit conflicts with concurrent member edit"),
                        sides,
                    ));
                }
            }
        }
        for sym in &removed_symbols {
            if conflicted_symbols.contains(sym) {
                continue;
            }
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

        // --- Cross-key safety check 2: whole-statement same-module imports AND competing local import names ---
        let mut import_deltas_by_module: BTreeMap<String, BTreeSet<DeltaId>> = BTreeMap::new();
        let mut import_adds_by_local: BTreeMap<String, Vec<(DeltaId, DeltaOp)>> = BTreeMap::new();
        for (did, op) in &entries {
            match &op.op {
                OpKind::AddImport {
                    module,
                    symbol: None,
                    text,
                    ..
                } => {
                    import_deltas_by_module
                        .entry(module.clone())
                        .or_default()
                        .insert(did.clone());
                    for ident in extract_non_js_import_idents(text) {
                        import_adds_by_local
                            .entry(ident)
                            .or_default()
                            .push((did.clone(), op.clone()));
                    }
                }
                OpKind::RemoveImport {
                    module,
                    symbol: None,
                    ..
                } => {
                    import_deltas_by_module
                        .entry(module.clone())
                        .or_default()
                        .insert(did.clone());
                }
                OpKind::AddImport {
                    symbol: Some(local),
                    ..
                } => {
                    import_adds_by_local
                        .entry(local.clone())
                        .or_default()
                        .push((did.clone(), op.clone()));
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
                        OpKind::AddImport {
                            module: m,
                            symbol: None,
                            ..
                        }
                        | OpKind::RemoveImport {
                            module: m,
                            symbol: None,
                            ..
                        } => m == module,
                        _ => false,
                    })
                    .collect();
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
        let mut conflicted_import_locals: BTreeSet<String> = BTreeSet::new();
        for (local, ops_for_local) in &import_adds_by_local {
            let unique_deltas: BTreeSet<&DeltaId> = ops_for_local.iter().map(|(d, _)| d).collect();
            if unique_deltas.len() > 1 {
                let first_op = &ops_for_local[0].1;
                let all_identical = ops_for_local.iter().all(|(_, o)| o == first_op);
                if !all_identical {
                    conflicted_import_locals.insert(local.clone());
                    let sides = ops_for_local
                        .iter()
                        .map(|(delta_id, op)| ConflictSide {
                            delta_id: delta_id.clone(),
                            op: op.clone(),
                        })
                        .collect();
                    conflicts.push(Conflict::new(
                        path.clone(),
                        format!("import:local:{local}"),
                        format!("Competing concurrent import bindings for local name `{local}`"),
                        sides,
                    ));
                }
            }
        }

        // --- Cross-key safety check 3: overlapping Tier-2 hunk line ranges across different deltas ---
        // Sort hunks by start line so the inner loop breaks immediately once `rb.0 > ra.1`,
        // avoiding O(N^2) comparisons across disjoint hunks while preserving exact conflict ordering.
        let mut hunk_entries: Vec<_> = entries
            .iter()
            .filter(|(_, op)| op.tier == OpTier::Anchored)
            .filter_map(|e| parse_hunk_range(&e.1.key).map(|r| (r, e)))
            .enumerate()
            .map(|(orig_idx, (r, e))| (orig_idx, r, e))
            .collect();
        hunk_entries.sort_by_key(|(orig_idx, r, _)| (r.0, r.1, *orig_idx));

        let mut conflicted_hunk_keys: BTreeSet<String> = BTreeSet::new();
        let mut hunk_conflicts: Vec<(usize, usize, Conflict)> = Vec::new();
        for i in 0..hunk_entries.len() {
            let (orig_i, ra, entry_i) = hunk_entries[i];
            for &(orig_j, rb, entry_j) in &hunk_entries[(i + 1)..] {
                if rb.0 > ra.1 {
                    break;
                }
                let (first_idx, second_idx, (da, oa), (db, ob)) = if orig_i < orig_j {
                    (orig_i, orig_j, entry_i, entry_j)
                } else {
                    (orig_j, orig_i, entry_j, entry_i)
                };
                if da == db || oa == ob {
                    continue;
                }
                if hunks_overlap(ra, rb) && oa.key != ob.key {
                    conflicted_hunk_keys.insert(oa.key.clone());
                    conflicted_hunk_keys.insert(ob.key.clone());
                    hunk_conflicts.push((
                        first_idx,
                        second_idx,
                        Conflict::new(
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
                        ),
                    ));
                }
            }
        }
        hunk_conflicts.sort_by_key(|(a, b, _)| (*a, *b));
        conflicts.extend(hunk_conflicts.into_iter().map(|(_, _, c)| c));

        // --- Cross-key safety check 4: overlapping JSON Pointer prefixes (e.g. DeleteKey("/group") vs SetKey("/group/flag")) ---
        let mut conflicted_json_keys: BTreeSet<String> = BTreeSet::new();
        let json_deletes: Vec<(&DeltaId, &DeltaOp, &str)> = entries
            .iter()
            .filter_map(|(did, op)| match &op.op {
                OpKind::DeleteKey { key_path, .. } => Some((did, op, key_path.as_str())),
                _ => None,
            })
            .collect();
        for (del_did, del_op, del_ptr) in &json_deletes {
            let prefix = format!("{del_ptr}/");
            for (other_did, other_op) in &entries {
                if other_did == *del_did {
                    continue;
                }
                let other_ptr = match &other_op.op {
                    OpKind::SetKey { key_path, .. } | OpKind::DeleteKey { key_path, .. } => {
                        Some(key_path.as_str())
                    }
                    _ => None,
                };
                if let Some(optr) = other_ptr {
                    if optr.starts_with(&prefix) {
                        conflicted_json_keys.insert(del_op.key.clone());
                        conflicted_json_keys.insert(other_op.key.clone());
                        conflicts.push(Conflict::new(
                            path.clone(),
                            format!("key:{del_ptr}"),
                            format!(
                                "Parent/child JSON conflict: `{del_ptr}` deleted while `{optr}` was modified"
                            ),
                            vec![
                                ConflictSide {
                                    delta_id: (*del_did).clone(),
                                    op: (*del_op).clone(),
                                },
                                ConflictSide {
                                    delta_id: other_did.clone(),
                                    op: other_op.clone(),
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
            if conflicted_hunk_keys.contains(&op.key) || conflicted_json_keys.contains(&op.key) {
                continue;
            }
            if let Some(sym) = decl_symbol_of(&op.op) {
                if conflicted_symbols.contains(sym) {
                    continue;
                }
            }
            match &op.op {
                OpKind::AddImport {
                    module,
                    symbol: None,
                    ..
                }
                | OpKind::RemoveImport {
                    module,
                    symbol: None,
                    ..
                } if conflicted_import_modules.contains(module) => {
                    continue;
                }
                OpKind::AddImport {
                    symbol: Some(local),
                    ..
                } if conflicted_import_locals.contains(local) => {
                    continue;
                }
                OpKind::AddImport {
                    symbol: None, text, ..
                } if extract_non_js_import_idents(text)
                    .iter()
                    .any(|id| conflicted_import_locals.contains(id)) =>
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

            if let Some(pos) = conflicts
                .iter()
                .position(|c| c.path == *path && c.key == key)
            {
                let mut existing = conflicts.remove(pos);
                let mut sides = existing.sides;
                for (did, op) in distinct {
                    if !sides.iter().any(|s| s.op == op) {
                        sides.push(ConflictSide { delta_id: did, op });
                    }
                }
                existing = Conflict::new(existing.path, existing.key, existing.reason, sides);
                conflicts.push(existing);
                continue;
            }
            if distinct.len() == 1 {
                merged_ops.push(distinct.into_iter().next().unwrap().1);
            } else {
                // N-way base-relative diff3 fallback inside same-key `ReplaceDecl` (commutative & associative!):
                // If all distinct ops are `ReplaceDecl` against the same `base_hash` + `base_text`,
                // merge disjoint, non-adjacent line hunks cleanly (matching/beating `git merge`).
                // Only a keys-only radar query can discard a clean merge here.
                // No later conflict decision reads merged_ops.
                match radar.as_ref().and_then(|query| {
                    let [a, b] = query.heads;
                    a.cached_conflict(b, &distinct)
                }) {
                    Some(false) => continue,
                    Some(true) => {}
                    None => {
                        if let Some(merged_decl) = try_merge_replace_decls_nway(&distinct) {
                            merged_ops.push(merged_decl);
                            continue;
                        }
                    }
                }
                // This (path, key) is final: each group is visited once.
                // Emit a prefix only. Earlier full conflicts can still gain
                // sides and move to the end, so preserve that order below.
                if conflicts.is_empty() {
                    if let Some(query) = &mut radar {
                        query.prefix.push(format!("{path}::{key}"));
                        continue;
                    }
                }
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

/// Resolve a conflict by selecting a side index and keeping ALL ops from that side's
/// `delta_id` in the conflict (whole-delta grouping, 20-N10).
pub fn resolve_conflict_side(
    delta: &Delta,
    conflict_id: &str,
    side_index: usize,
    provenance: crate::types::Provenance,
) -> Option<Delta> {
    let idx = delta
        .conflicts
        .iter()
        .position(|c| c.id.as_str() == conflict_id || c.id.short() == conflict_id)?;
    let conflict = &delta.conflicts[idx];
    let chosen = conflict.sides.get(side_index)?;
    let chosen_delta_id = &chosen.delta_id;

    let mut new_conflicts = delta.conflicts.clone();
    new_conflicts.remove(idx);

    let mut new_ops = delta.ops.clone();
    for s in &conflict.sides {
        if &s.delta_id == chosen_delta_id {
            new_ops.push(s.op.clone());
        }
    }

    Some(Delta::new(
        vec![delta.id.clone()],
        delta.base.clone(),
        new_ops,
        new_conflicts,
        provenance,
    ))
}

#[test]
fn unrelated_edits_keep_the_writers_operation_order() {
    use crate::{BaseRef, Provenance};
    let make = |path: &str| {
        Delta::new(
            vec![],
            BaseRef {
                repo_root: "/tmp".into(),
                git_oid: "abcd".into(),
            },
            ["z", "a"]
                .into_iter()
                .map(|name| DeltaOp {
                    path: path.into(),
                    tier: OpTier::Structural,
                    key: format!("decl:{name}#body"),
                    op: OpKind::ReplaceDecl {
                        symbol: name.into(),
                        base_hash: "123".into(),
                        text: format!("fn {name}() {{}}"),
                        base_text: None,
                    },
                })
                .collect(),
            vec![],
            Provenance::new(path, "disjoint"),
        )
    };
    let (a, b) = (make("a.rs"), make("b.rs"));
    for inputs in [[&a, &b], [&b, &a]] {
        let combined = compose_deltas(&inputs);
        assert!(combined.conflicts.is_empty());
        for d in inputs {
            let part: Vec<_> = combined
                .ops
                .iter()
                .filter(|op| op.path == d.ops[0].path)
                .cloned()
                .collect();
            assert_eq!(part, d.ops);
        }
    }

    let parent = make("parent.rs");
    let child = |extra: &Delta, inherited: &[DeltaOp]| {
        Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            inherited.iter().chain(&extra.ops).cloned().collect(),
            vec![],
            Provenance::new("author", "child"),
        )
    };
    let left = child(&a, &parent.ops);
    let mut reversed = parent.ops.clone();
    reversed.reverse();
    for expected in [&parent.ops[..], &reversed, &parent.ops[..1], &[]] {
        let right = child(&b, expected);
        for inputs in [[&left, &right], [&right, &left]] {
            let combined = compose_deltas_with_lca(&inputs, Some(&parent));
            assert!(combined.conflicts.is_empty());
            for (path, ops) in [
                ("a.rs", a.ops.as_slice()),
                ("b.rs", b.ops.as_slice()),
                ("parent.rs", expected),
            ] {
                assert!(combined.ops.iter().filter(|op| op.path == path).eq(ops));
            }
        }
    }
}

#[cfg(test)]
mod diff3_tests {
    use super::diff3_merge_nway;

    #[test]
    fn merges_disjoint_line_edits() {
        assert_eq!(
            diff3_merge_nway("a\nb\nc\nd\ne\n", &["A\nb\nc\nd\ne\n", "a\nb\nc\nd\nE\n"]).as_deref(),
            Some("A\nb\nc\nd\nE\n")
        );
        assert_eq!(diff3_merge_nway("a\n", &["x\n", "y\n"]), None);
    }

    #[test]
    fn lone_carriage_returns_do_not_panic_or_corrupt() {
        // `similar` treats a bare `\r` as a line end; the merge must index the same lines.
        assert_eq!(diff3_merge_nway("a\rb\n", &["a\rB\n", "A\rb\n"]), None);
        assert_eq!(
            diff3_merge_nway(
                "a\rb\nc\nd\ne\rf\n",
                &["a\rB\nc\nd\ne\rf\n", "a\rb\nc\nd\ne\rF\n"]
            )
            .as_deref(),
            Some("a\rB\nc\nd\ne\rF\n")
        );
    }
}

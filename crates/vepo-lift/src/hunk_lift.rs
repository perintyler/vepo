use similar::{DiffTag, TextDiff};
use vepo_core::{DeltaOp, OpKind, OpTier};

/// Lift differences between two UTF-8 text files (Markdown, TOML, YAML, SQL, CSS, shell, etc.)
/// into Tier-2 content-addressed anchored hunks (`OpKind::ReplaceAnchor`).
/// Returns `None` if either side is not valid UTF-8 or if no unique anchors can be formed.
pub fn lift_hunks(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base_str = std::str::from_utf8(base).ok()?;
    let edit_str = std::str::from_utf8(edited).ok()?;
    if base_str == edit_str {
        return Some(Vec::new());
    }

    let base_lines: Vec<&str> = base_str.split_inclusive('\n').collect();
    let edit_lines: Vec<&str> = edit_str.split_inclusive('\n').collect();
    let diff = TextDiff::from_slices(&base_lines, &edit_lines);

    let mut ops = Vec::new();
    for group in diff.grouped_ops(2) {
        let mut anchor_before = String::new();
        let mut target = String::new();
        let mut replacement = String::new();
        let mut anchor_after = String::new();

        let mut seen_change = false;
        let mut change_start = usize::MAX;
        let mut change_end = 0usize;

        for op in &group {
            match op.tag() {
                DiffTag::Equal => {
                    let text: String = base_lines[op.old_range()].concat();
                    if !seen_change {
                        anchor_before.push_str(&text);
                    } else {
                        anchor_after.push_str(&text);
                    }
                }
                DiffTag::Delete | DiffTag::Insert | DiffTag::Replace => {
                    if !seen_change {
                        change_start = op.old_range().start;
                    }
                    seen_change = true;
                    change_end = change_end.max(op.old_range().end);
                    // If we already collected some `anchor_after` between two closely adjacent changes in the same group,
                    // fold it into both `target` and `replacement` so the hunk stays contiguous.
                    if !anchor_after.is_empty() {
                        target.push_str(&anchor_after);
                        replacement.push_str(&anchor_after);
                        anchor_after.clear();
                    }
                    target.push_str(&base_lines[op.old_range()].concat());
                    replacement.push_str(&edit_lines[op.new_range()].concat());
                }
            }
        }

        if !seen_change {
            continue;
        }

        let mut ctx_before_start = group
            .first()
            .map(|op| op.old_range().start)
            .unwrap_or(change_start);
        let mut ctx_after_end = group
            .last()
            .map(|op| op.old_range().end)
            .unwrap_or(change_end);

        // Verify the combined context+target appears uniquely in `base_str` so projection is unambiguous.
        // If 2 lines of context are non-unique (e.g., EOF ending in `    }\n}\n`), dynamically expand
        // context up to 16 extra lines until unique.
        let mut needle = format!("{anchor_before}{target}{anchor_after}");
        let mut expanded = 0usize;
        while (needle.is_empty() || base_str.matches(&needle).count() != 1) && expanded < 16 {
            let mut grew = false;
            if ctx_before_start > 0 {
                ctx_before_start -= 1;
                anchor_before.insert_str(0, base_lines[ctx_before_start]);
                grew = true;
            }
            if ctx_after_end < base_lines.len() {
                anchor_after.push_str(base_lines[ctx_after_end]);
                ctx_after_end += 1;
                grew = true;
            }
            if !grew {
                break;
            }
            expanded += 1;
            needle = format!("{anchor_before}{target}{anchor_after}");
        }
        if needle.is_empty() || base_str.matches(&needle).count() != 1 {
            return None;
        }

        ops.push(DeltaOp {
            path: path.to_string(),
            tier: OpTier::Anchored,
            key: format!("hunk:{change_start}..{change_end}"),
            op: OpKind::ReplaceAnchor {
                anchor_before,
                target,
                anchor_after,
                replacement,
            },
        });
    }

    if ops.is_empty() {
        None
    } else {
        Some(ops)
    }
}

/// Project Tier-2 `ReplaceAnchor` ops onto `base` bytes.
/// Fails closed (`None`) if any anchor is missing, ambiguous, or overlaps another hunk.
pub fn project_hunks(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let base_str = std::str::from_utf8(base).ok()?;
    let mut edits: Vec<(usize, usize, String)> = Vec::new();

    for op in ops {
        let OpKind::ReplaceAnchor {
            anchor_before,
            target,
            anchor_after,
            replacement,
        } = &op.op
        else {
            return None;
        };

        let needle = format!("{anchor_before}{target}{anchor_after}");
        if needle.is_empty() || base_str.matches(&needle).count() != 1 {
            return None;
        }
        let pos = base_str.find(&needle)?;
        // Splice ONLY the `target` sub-span (leaving `anchor_before` and `anchor_after` untouched so adjacent hunks don't collide!)
        let start = pos + anchor_before.len();
        let end = start + target.len();
        edits.push((start, end, replacement.clone()));
    }

    // Sort descending and fail closed on any overlapping byte ranges!
    edits.sort_by(|a, b| b.0.cmp(&a.0).then_with(|| b.1.cmp(&a.1)));
    for pair in edits.windows(2) {
        let (hi_s, _, _) = &pair[0];
        let (_, lo_e, _) = &pair[1];
        if lo_e > hi_s {
            return None;
        }
    }

    let mut out = base_str.as_bytes().to_vec();
    for (s, e, rep) in edits {
        out.splice(s..e, rep.into_bytes());
    }
    Some(out)
}

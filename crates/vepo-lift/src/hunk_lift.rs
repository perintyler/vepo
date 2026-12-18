use memchr::memmem::Finder;
use similar::{DiffTag, TextDiff};
use vepo_core::{DeltaOp, OpKind, OpTier};

#[derive(Clone, Copy)]
pub(super) enum AnchorPolicy {
    /// Preserve `str::matches` semantics for operations already saved on this base.
    Historical,
    /// New anchors and replay onto changed bytes require exactly one possible start.
    UniqueStart,
}

fn unique_offset(base: &str, needle: &str, policy: AnchorPolicy) -> Option<usize> {
    if needle.is_empty() {
        return None;
    }
    let bytes = base.as_bytes();
    let finder = Finder::new(needle.as_bytes());
    let first = finder.find(bytes)?;
    // The suffix can begin inside a UTF-8 character. Searching bytes is safe
    // because a nonempty UTF-8 needle can only match at a character boundary.
    let next = first
        + match policy {
            AnchorPolicy::Historical => needle.len(),
            AnchorPolicy::UniqueStart => 1,
        };
    finder.find(&bytes[next..]).is_none().then_some(first)
}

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

        // Expand context by up to 16 lines on either side before falling back.
        let mut needle = format!("{anchor_before}{target}{anchor_after}");
        let mut expanded = 0usize;
        while unique_offset(base_str, &needle, AnchorPolicy::UniqueStart).is_none() {
            if expanded == 16 || (ctx_before_start == 0 && ctx_after_end == base_lines.len()) {
                return None;
            }
            if ctx_before_start > 0 {
                ctx_before_start -= 1;
                anchor_before.insert_str(0, base_lines[ctx_before_start]);
            }
            if ctx_after_end < base_lines.len() {
                anchor_after.push_str(base_lines[ctx_after_end]);
                ctx_after_end += 1;
            }
            expanded += 1;
            needle = format!("{anchor_before}{target}{anchor_after}");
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

/// Reconstruct Tier-2 operations on their original base. Older Deltas may
/// rely on ignoring a second occurrence overlapping the first.
pub fn project_hunks(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    project_with_policy(base, ops, AnchorPolicy::Historical)
}

pub(super) fn project_with_policy(
    base: &[u8],
    ops: &[DeltaOp],
    policy: AnchorPolicy,
) -> Option<Vec<u8>> {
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
        let pos = unique_offset(base_str, &needle, policy)?;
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

#[cfg(test)]
mod tests {
    use super::*;

    fn anchor(before: &str, target: &str, after: &str, replacement: &str) -> DeltaOp {
        DeltaOp {
            path: "f.txt".into(),
            tier: OpTier::Anchored,
            key: "hunk:0..1".into(),
            op: OpKind::ReplaceAnchor {
                anchor_before: before.into(),
                target: target.into(),
                anchor_after: after.into(),
                replacement: replacement.into(),
            },
        }
    }

    #[test]
    fn publication_anchor_historical_self_overlap_still_reads() {
        // An old lift of the first line had only two lines of trailing context.
        let old = [anchor("", "same\n", "same\nsame\n", "changed\n")];
        let base = b"same\nsame\nsame\nsame\n";
        assert_eq!(
            project_hunks(base, &old).unwrap(),
            b"changed\nsame\nsame\nsame\n"
        );
        assert!(
            project_with_policy(&b"same\n".repeat(5), &old, AnchorPolicy::UniqueStart).is_none()
        );
        assert!(project_hunks(&b"same\n".repeat(6), &old).is_none());
    }

    #[test]
    fn publication_anchor_lift_expands_until_unique_or_falls_back() {
        let base = b"same\nsame\nsame\nsame\n";
        let edited = b"changed\nsame\nsame\nsame\n";
        let ops = lift_hunks("f.txt", base, edited).unwrap();
        assert_eq!(project_hunks(base, &ops).unwrap(), edited);
        assert_eq!(
            project_with_policy(base, &ops, AnchorPolicy::UniqueStart).unwrap(),
            edited
        );
        assert!(
            project_with_policy(&b"same\n".repeat(5), &ops, AnchorPolicy::UniqueStart).is_none()
        );

        let repeated = b"same\n".repeat(50);
        let mut changed = repeated.clone();
        changed[0] = b'S';
        assert!(lift_hunks("f.txt", &repeated, &changed).is_none());
    }

    #[test]
    fn publication_anchor_position_matches_byte_windows_and_legacy_search() {
        for base in ["", "aaaaa", "αλαλα", "λλλ", "ababa", "ababaaba", "🦀λ\r\n"] {
            for needle in ["", "a", "aaa", "αλα", "λλ", "aba", "λ", "🦀", "\r\n"] {
                let legacy = if !needle.is_empty() && base.matches(needle).count() == 1 {
                    base.find(needle)
                } else {
                    None
                };
                let strict = if needle.is_empty() {
                    None
                } else {
                    let mut positions = base
                        .as_bytes()
                        .windows(needle.len())
                        .enumerate()
                        .filter_map(|(i, bytes)| (bytes == needle.as_bytes()).then_some(i));
                    positions.next().filter(|_| positions.next().is_none())
                };
                assert_eq!(
                    unique_offset(base, needle, AnchorPolicy::Historical),
                    legacy
                );
                assert_eq!(
                    unique_offset(base, needle, AnchorPolicy::UniqueStart),
                    strict
                );
            }
        }
    }

    #[test]
    fn publication_anchor_adjacent_targets_can_share_context() {
        let adjacent = [anchor("", "a", "b", "🦀"), anchor("a", "b", "c", "")];
        let overlap = [anchor("", "ab", "", "x"), anchor("", "bc", "", "y")];
        for policy in [AnchorPolicy::Historical, AnchorPolicy::UniqueStart] {
            assert_eq!(
                project_with_policy(b"abc", &adjacent, policy).unwrap(),
                "🦀c".as_bytes()
            );
            assert!(project_with_policy(b"abc", &overlap, policy).is_none());
        }
    }
}

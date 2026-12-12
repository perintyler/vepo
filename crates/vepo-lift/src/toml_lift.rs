use serde_json::Value as JsonValue;
use vepo_core::{DeltaOp, OpKind, OpTier};

/// Lossless TOML lifter backed by `toml_edit::DocumentMut`.
/// Preserves comments, table/key ordering, whitespace, and RFC3339 datetimes while
/// commuting disjoint key edits (e.g. parallel `[dependencies]` additions).
pub fn lift_toml(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base_str = std::str::from_utf8(base).ok()?;
    let edit_str = std::str::from_utf8(edited).ok()?;
    let base_doc: toml_edit::DocumentMut = base_str.parse().ok()?;
    let edit_doc: toml_edit::DocumentMut = edit_str.parse().ok()?;

    let mut b_leaves = std::collections::BTreeMap::new();
    let mut e_leaves = std::collections::BTreeMap::new();
    collect_leaves(base_doc.as_table(), "", &mut b_leaves);
    collect_leaves(edit_doc.as_table(), "", &mut e_leaves);

    let mut ops = Vec::new();
    for (ptr, e_repr) in &e_leaves {
        match b_leaves.get(ptr) {
            None => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("key:{ptr}"),
                    op: OpKind::SetKey {
                        key_path: ptr.clone(),
                        value_json: serde_json::to_string(e_repr).ok()?,
                        base_value_json: None,
                        after_key: None,
                    },
                });
            }
            Some(b_repr) if b_repr != e_repr => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("key:{ptr}"),
                    op: OpKind::SetKey {
                        key_path: ptr.clone(),
                        value_json: serde_json::to_string(e_repr).ok()?,
                        base_value_json: Some(serde_json::to_string(b_repr).ok()?),
                        after_key: None,
                    },
                });
            }
            _ => {}
        }
    }
    for (ptr, b_repr) in &b_leaves {
        if !e_leaves.contains_key(ptr) {
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: format!("key:{ptr}"),
                op: OpKind::DeleteKey {
                    key_path: ptr.clone(),
                    base_value_json: Some(serde_json::to_string(b_repr).ok()?),
                },
            });
        }
    }
    Some(ops)
}

fn parse_toml_value(raw_json: &str) -> Option<toml_edit::Value> {
    let repr: String = serde_json::from_str::<JsonValue>(raw_json)
        .ok()?
        .as_str()?
        .to_string();
    repr.parse::<toml_edit::Value>().ok()
}

/// Replay structured TOML ops directly onto a `toml_edit::DocumentMut` in-place,
/// preserving comments, table/key order, and datetimes byte-for-byte.
pub fn project_toml(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let base_str = std::str::from_utf8(base).ok()?;
    let mut doc: toml_edit::DocumentMut = base_str.parse().ok()?;

    for op in ops {
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
                base_value_json,
                ..
            } => {
                let segs = parse_ptr(key_path)?;
                if segs.is_empty() {
                    return None;
                }
                let mut cur = doc.as_table_mut();
                for seg in &segs[..segs.len() - 1] {
                    if !cur.contains_key(seg) {
                        let mut t = toml_edit::Table::new();
                        t.set_implicit(false);
                        cur.insert(seg, toml_edit::Item::Table(t));
                    }
                    cur = cur.get_mut(seg)?.as_table_mut()?;
                }
                let leaf = segs.last()?;
                let actual_repr = cur.get(leaf).and_then(item_to_toml_repr);
                match base_value_json {
                    Some(expected_json) => {
                        let expected_repr = serde_json::from_str::<JsonValue>(expected_json)
                            .ok()?
                            .as_str()?
                            .to_string();
                        if actual_repr.as_deref() != Some(expected_repr.as_str()) {
                            return None;
                        }
                    }
                    None => {
                        // Add/add guard: key must not already exist in base
                        if actual_repr.is_some() {
                            return None;
                        }
                    }
                }
                let val = parse_toml_value(value_json)?;
                if let Some(existing) = cur.get_mut(leaf).and_then(|item| item.as_value_mut()) {
                    let decor = existing.decor().clone();
                    let mut new_val = val;
                    *new_val.decor_mut() = decor;
                    *existing = new_val;
                } else {
                    cur.insert(leaf, toml_edit::value(val));
                }
            }
            OpKind::DeleteKey {
                key_path,
                base_value_json,
            } => {
                let segs = parse_ptr(key_path)?;
                if segs.is_empty() {
                    return None;
                }
                let mut cur = doc.as_table_mut();
                for seg in &segs[..segs.len() - 1] {
                    cur = cur.get_mut(seg)?.as_table_mut()?;
                }
                let leaf = segs.last()?;
                if let Some(expected_json) = base_value_json {
                    let expected_repr = serde_json::from_str::<JsonValue>(expected_json)
                        .ok()?
                        .as_str()?
                        .to_string();
                    let actual_repr = cur.get(leaf).and_then(item_to_toml_repr);
                    if actual_repr.as_deref() != Some(expected_repr.as_str()) {
                        return None;
                    }
                }
                cur.remove(leaf);
            }
            _ => return None,
        }
    }

    Some(doc.to_string().into_bytes())
}

fn unescape_ptr(seg: &str) -> String {
    seg.replace("~1", "/").replace("~0", "~")
}

fn parse_ptr(ptr: &str) -> Option<Vec<String>> {
    let trimmed = ptr.strip_prefix('/')?;
    if trimmed.is_empty() {
        return Some(Vec::new());
    }
    Some(trimmed.split('/').map(unescape_ptr).collect())
}

fn item_to_toml_repr(item: &toml_edit::Item) -> Option<String> {
    item.as_value().map(|v| v.to_string().trim().to_string())
}

fn escape_ptr(seg: &str) -> String {
    seg.replace('~', "~0").replace('/', "~1")
}

fn collect_leaves(
    table: &toml_edit::Table,
    prefix: &str,
    out: &mut std::collections::BTreeMap<String, String>,
) {
    for (k, item) in table.iter() {
        let ptr = format!("{prefix}/{}", escape_ptr(k));
        if let Some(sub) = item.as_table() {
            collect_leaves(sub, &ptr, out);
        } else if let Some(repr) = item_to_toml_repr(item) {
            out.insert(ptr, repr);
        }
    }
}

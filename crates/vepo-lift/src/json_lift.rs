use serde_json::Value;
use vepo_core::{DeltaOp, OpKind, OpTier};

/// Escape a single JSON object key according to RFC 6901 JSON Pointer (`~` -> `~0`, `/` -> `~1`).
/// Preserves dots literally (e.g. `"lodash.merge"` stays `"lodash.merge"`).
fn escape_pointer_token(token: &str) -> String {
    token.replace('~', "~0").replace('/', "~1")
}

/// Unescape a single RFC 6901 JSON Pointer token.
fn unescape_pointer_token(token: &str) -> String {
    token.replace("~1", "/").replace("~0", "~")
}

/// Parse an RFC 6901 JSON Pointer (e.g. `/dependencies/lodash.merge`) into unescaped key tokens.
fn parse_pointer(ptr: &str) -> Option<Vec<String>> {
    let stripped = ptr.strip_prefix('/')?;
    if stripped.is_empty() {
        return None;
    }
    Some(stripped.split('/').map(unescape_pointer_token).collect())
}

/// Lift differences between two JSON objects into commutative RFC 6901 JSON Pointer `SetKey` / `DeleteKey` ops.
/// Returns `None` if either side is not a valid JSON object (caller falls back to Tier 2/3).
pub fn lift_json(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base_val: Value = serde_json::from_slice(base).ok()?;
    let edit_val: Value = serde_json::from_slice(edited).ok()?;
    if !base_val.is_object() || !edit_val.is_object() {
        return None;
    }
    // Preserve custom/compact JSON formatting: only use Tier-1 JSON re-serialization when the
    // base file already matches `serde_json::to_string_pretty`; otherwise return `None` so
    // Tier-2 anchored hunks preserve untouched lines byte-for-byte.
    let base_str = std::str::from_utf8(base).ok()?;
    let canonical_pretty = serde_json::to_string_pretty(&base_val).ok()?;
    if base_str.contains('\n') && base_str.trim() != canonical_pretty.trim() {
        return None;
    }
    let mut ops = Vec::new();
    diff_json_object(path, "", &base_val, &edit_val, &mut ops);
    // Preserve exact key ordering for sorted manifests (e.g. `workspace-entries.json`):
    // if replaying Tier-1 ops would append a newly-inserted key at the end instead of its
    // edited position, fall back to Tier-2 anchored hunks for byte-exact output.
    if base_str.contains('\n') && !ops.is_empty() {
        if let Some(replayed) = project_json(base, &ops) {
            let rep_str = std::str::from_utf8(&replayed).unwrap_or("");
            let edit_str = std::str::from_utf8(edited).unwrap_or("");
            if rep_str.trim() != edit_str.trim() {
                return None;
            }
        }
    }
    Some(ops)
}

fn diff_json_object(path: &str, prefix: &str, base: &Value, edit: &Value, ops: &mut Vec<DeltaOp>) {
    let (Some(b_map), Some(e_map)) = (base.as_object(), edit.as_object()) else {
        return;
    };

    for (k, ev) in e_map {
        let escaped = escape_pointer_token(k);
        let key_path = format!("{prefix}/{escaped}");
        match b_map.get(k) {
            None => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("json:{key_path}"),
                    op: OpKind::SetKey {
                        key_path,
                        value_json: serde_json::to_string(ev).unwrap_or_default(),
                        base_value_json: None,
                    },
                });
            }
            Some(bv) if bv == ev => {}
            Some(bv) if bv.is_object() && ev.is_object() => {
                diff_json_object(path, &key_path, bv, ev, ops);
            }
            Some(bv) => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("json:{key_path}"),
                    op: OpKind::SetKey {
                        key_path,
                        value_json: serde_json::to_string(ev).unwrap_or_default(),
                        base_value_json: Some(serde_json::to_string(bv).unwrap_or_default()),
                    },
                });
            }
        }
    }

    for (k, bv) in b_map {
        if !e_map.contains_key(k) {
            let escaped = escape_pointer_token(k);
            let key_path = format!("{prefix}/{escaped}");
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: format!("json:{key_path}"),
                op: OpKind::DeleteKey {
                    key_path,
                    base_value_json: Some(serde_json::to_string(bv).unwrap_or_default()),
                },
            });
        }
    }
}

/// Apply JSON `SetKey` / `DeleteKey` ops onto a base JSON document (preserving original key order via `preserve_order`).
pub fn project_json(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let mut root: Value = serde_json::from_slice(base).ok()?;
    for op in ops {
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
                base_value_json,
            } => {
                match base_value_json {
                    Some(exp_str) => {
                        let exp_val: Value = serde_json::from_str(exp_str).ok()?;
                        let cur_val = get_pointer(&root, key_path);
                        if cur_val != Some(&exp_val) {
                            return None;
                        }
                    }
                    None => {
                        if get_pointer(&root, key_path).is_some() {
                            return None;
                        }
                    }
                }
                let val: Value = serde_json::from_str(value_json).ok()?;
                set_pointer(&mut root, key_path, val)?;
            }
            OpKind::DeleteKey {
                key_path,
                base_value_json,
            } => {
                if let Some(exp_str) = base_value_json {
                    let exp_val: Value = serde_json::from_str(exp_str).ok()?;
                    let cur_val = get_pointer(&root, key_path);
                    if cur_val != Some(&exp_val) {
                        return None;
                    }
                }
                delete_pointer(&mut root, key_path);
            }
            _ => {}
        }
    }
    let mut out = serde_json::to_string_pretty(&root).ok()?;
    out.push('\n');
    Some(out.into_bytes())
}

fn get_pointer<'a>(root: &'a Value, key_path: &str) -> Option<&'a Value> {
    let parts = parse_pointer(key_path)?;
    let mut cur = root;
    for part in &parts {
        cur = cur.as_object()?.get(part)?;
    }
    Some(cur)
}

fn set_pointer(root: &mut Value, key_path: &str, val: Value) -> Option<()> {
    let parts = parse_pointer(key_path)?;
    let mut cur = root;
    for part in &parts[..parts.len() - 1] {
        let map = cur.as_object_mut()?;
        cur = map
            .entry(part.clone())
            .or_insert_with(|| Value::Object(serde_json::Map::new()));
    }
    cur.as_object_mut()?
        .insert(parts[parts.len() - 1].clone(), val);
    Some(())
}

fn delete_pointer(root: &mut Value, key_path: &str) {
    let Some(parts) = parse_pointer(key_path) else {
        return;
    };
    let mut cur = root;
    for part in &parts[..parts.len() - 1] {
        let Some(next) = cur.as_object_mut().and_then(|m| m.get_mut(part)) else {
            return;
        };
        cur = next;
    }
    if let Some(map) = cur.as_object_mut() {
        map.remove(&parts[parts.len() - 1]);
    }
}

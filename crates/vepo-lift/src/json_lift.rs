use serde_json::Value;
use vepo_core::{DeltaOp, OpKind, OpTier};

/// Lift differences between two JSON objects into commutative dotted-path `SetKey` / `DeleteKey` ops.
/// Returns `None` if either side is not a valid JSON object (caller falls back to Tier 2/3).
pub fn lift_json(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base_val: Value = serde_json::from_slice(base).ok()?;
    let edit_val: Value = serde_json::from_slice(edited).ok()?;
    if !base_val.is_object() || !edit_val.is_object() {
        return None;
    }
    let mut ops = Vec::new();
    diff_json_object(path, "", &base_val, &edit_val, &mut ops);
    Some(ops)
}

fn diff_json_object(
    path: &str,
    prefix: &str,
    base: &Value,
    edit: &Value,
    ops: &mut Vec<DeltaOp>,
) {
    let (Some(b_map), Some(e_map)) = (base.as_object(), edit.as_object()) else {
        return;
    };

    for (k, ev) in e_map {
        let key_path = if prefix.is_empty() {
            k.clone()
        } else {
            format!("{prefix}.{k}")
        };
        match b_map.get(k) {
            None => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("json:{key_path}"),
                    op: OpKind::SetKey {
                        key_path,
                        value_json: serde_json::to_string(ev).unwrap_or_default(),
                    },
                });
            }
            Some(bv) if bv == ev => {}
            Some(bv) if bv.is_object() && ev.is_object() => {
                diff_json_object(path, &key_path, bv, ev, ops);
            }
            Some(_) => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("json:{key_path}"),
                    op: OpKind::SetKey {
                        key_path,
                        value_json: serde_json::to_string(ev).unwrap_or_default(),
                    },
                });
            }
        }
    }

    for k in b_map.keys() {
        if !e_map.contains_key(k) {
            let key_path = if prefix.is_empty() {
                k.clone()
            } else {
                format!("{prefix}.{k}")
            };
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: format!("json:{key_path}"),
                op: OpKind::DeleteKey { key_path },
            });
        }
    }
}

/// Apply JSON `SetKey` / `DeleteKey` ops onto a base JSON document.
pub fn project_json(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let mut root: Value = serde_json::from_slice(base).ok()?;
    for op in ops {
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
            } => {
                let val: Value = serde_json::from_str(value_json).ok()?;
                set_dotted(&mut root, key_path, val)?;
            }
            OpKind::DeleteKey { key_path } => {
                delete_dotted(&mut root, key_path);
            }
            _ => {}
        }
    }
    let mut out = serde_json::to_string_pretty(&root).ok()?;
    out.push('\n');
    Some(out.into_bytes())
}

fn set_dotted(root: &mut Value, key_path: &str, val: Value) -> Option<()> {
    let parts: Vec<&str> = key_path.split('.').collect();
    let mut cur = root;
    for part in &parts[..parts.len() - 1] {
        let map = cur.as_object_mut()?;
        cur = map
            .entry((*part).to_string())
            .or_insert_with(|| Value::Object(serde_json::Map::new()));
    }
    cur.as_object_mut()?
        .insert(parts[parts.len() - 1].to_string(), val);
    Some(())
}

fn delete_dotted(root: &mut Value, key_path: &str) {
    let parts: Vec<&str> = key_path.split('.').collect();
    let mut cur = root;
    for part in &parts[..parts.len() - 1] {
        let Some(next) = cur.as_object_mut().and_then(|m| m.get_mut(*part)) else {
            return;
        };
        cur = next;
    }
    if let Some(map) = cur.as_object_mut() {
        map.remove(parts[parts.len() - 1]);
    }
}

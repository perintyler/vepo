use serde_json::Value;
use std::collections::BTreeMap;
use vepo_core::{DeltaOp, OpKind, OpTier};

/// Cell-ID-keyed Jupyter Notebook (`.ipynb`) lifter.
/// Two ML/data agents editing different cells in the same notebook commute with 0 conflicts!
pub fn lift_ipynb(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base_val: Value = serde_json::from_slice(base).ok()?;
    let edit_val: Value = serde_json::from_slice(edited).ok()?;
    let base_cells = base_val.get("cells")?.as_array()?;
    let edit_cells = edit_val.get("cells")?.as_array()?;

    // Verify nbformat metadata didn't change outside cells
    let mut b_meta = base_val.clone();
    let mut e_meta = edit_val.clone();
    if let Some(m) = b_meta.as_object_mut() {
        m.remove("cells");
    }
    if let Some(m) = e_meta.as_object_mut() {
        m.remove("cells");
    }
    if b_meta != e_meta {
        return None;
    }

    fn index_cells(cells: &[Value]) -> Option<BTreeMap<String, &Value>> {
        let mut map = BTreeMap::new();
        for (idx, cell) in cells.iter().enumerate() {
            let id = cell
                .get("id")
                .and_then(|v| v.as_str())
                .map(str::to_string)
                .unwrap_or_else(|| format!("idx_{idx}"));
            if map.contains_key(&id) {
                return None;
            }
            map.insert(id, cell);
        }
        Some(map)
    }

    let b_map = index_cells(base_cells)?;
    let e_map = index_cells(edit_cells)?;

    let mut ops = Vec::new();
    for (id, e_cell) in &e_map {
        match b_map.get(id) {
            None => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("ipynb:cell:{id}"),
                    op: OpKind::SetKey {
                        key_path: format!("/cells/{id}"),
                        value_json: serde_json::to_string(e_cell).ok()?,
                        base_value_json: None,
                        after_key: None,
                    },
                });
            }
            Some(b_cell) if b_cell != e_cell => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("ipynb:cell:{id}"),
                    op: OpKind::SetKey {
                        key_path: format!("/cells/{id}"),
                        value_json: serde_json::to_string(e_cell).ok()?,
                        base_value_json: serde_json::to_string(b_cell).ok(),
                        after_key: None,
                    },
                });
            }
            _ => {}
        }
    }

    for id in b_map.keys() {
        if !e_map.contains_key(id) {
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: format!("ipynb:cell:{id}"),
                op: OpKind::DeleteKey {
                    key_path: format!("/cells/{id}"),
                    base_value_json: b_map.get(id).and_then(|v| serde_json::to_string(v).ok()),
                },
            });
        }
    }

    if ops.is_empty() {
        None
    } else {
        Some(ops)
    }
}

/// Replay cell-ID-keyed `.ipynb` ops onto a base notebook.
pub fn project_ipynb(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let mut root: Value = serde_json::from_slice(base).ok()?;
    let cells = root.get_mut("cells")?.as_array_mut()?;

    for op in ops {
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
                ..
            } => {
                let cell_id = key_path.strip_prefix("/cells/")?;
                let new_cell: Value = serde_json::from_str(value_json).ok()?;
                if let Some(pos) = cells.iter().enumerate().position(|(idx, c)| {
                    c.get("id")
                        .and_then(|v| v.as_str())
                        .map(|s| s == cell_id)
                        .unwrap_or_else(|| format!("idx_{idx}") == cell_id)
                }) {
                    cells[pos] = new_cell;
                } else {
                    cells.push(new_cell);
                }
            }
            OpKind::DeleteKey { key_path, .. } => {
                let cell_id = key_path.strip_prefix("/cells/")?;
                cells.retain(|c| {
                    c.get("id")
                        .and_then(|v| v.as_str())
                        .map(|s| s != cell_id)
                        .unwrap_or(true)
                });
            }
            _ => return None,
        }
    }

    let mut out = serde_json::to_string_pretty(&root).ok()?;
    out.push('\n');
    Some(out.into_bytes())
}

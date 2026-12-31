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
///
/// Fails closed (returns `None`) when the base has drifted from what an op recorded, exactly like
/// the JSON and TOML projectors: a `SetKey` with `base_value_json` requires the cell to still be
/// that value, a `SetKey` without one is an add and requires the cell to be absent, and a
/// `DeleteKey` with `base_value_json` requires the cell to still be that value. Guards are checked
/// against the running state, so a chain of ops on one cell replays in order.
pub fn project_ipynb(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let mut root: Value = serde_json::from_slice(base).ok()?;
    let cells = root.get_mut("cells")?.as_array_mut()?;

    // Key every cell once, up front, the same way `lift_ipynb` does (`id`, else its base index), so
    // an id-less `idx_N` key keeps naming the same cell after an earlier op removed one above it.
    let mut keyed: Vec<(String, Value)> = std::mem::take(cells)
        .into_iter()
        .enumerate()
        .map(|(idx, cell)| {
            let key = cell
                .get("id")
                .and_then(|v| v.as_str())
                .map(str::to_string)
                .unwrap_or_else(|| format!("idx_{idx}"));
            (key, cell)
        })
        .collect();

    for op in ops {
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
                base_value_json,
                ..
            } => {
                let cell_id = key_path.strip_prefix("/cells/")?;
                let new_cell: Value = serde_json::from_str(value_json).ok()?;
                let pos = keyed.iter().position(|(key, _)| key == cell_id);
                match (base_value_json, pos) {
                    (Some(expected_json), Some(pos)) => {
                        let expected: Value = serde_json::from_str(expected_json).ok()?;
                        if keyed[pos].1 != expected {
                            return None;
                        }
                        keyed[pos].1 = new_cell;
                    }
                    // Modify of a cell the base no longer has, or add of a cell it already has.
                    (Some(_), None) | (None, Some(_)) => return None,
                    (None, None) => keyed.push((cell_id.to_string(), new_cell)),
                }
            }
            OpKind::DeleteKey {
                key_path,
                base_value_json,
            } => {
                let cell_id = key_path.strip_prefix("/cells/")?;
                let pos = keyed.iter().position(|(key, _)| key == cell_id);
                match (base_value_json, pos) {
                    (Some(expected_json), Some(pos)) => {
                        let expected: Value = serde_json::from_str(expected_json).ok()?;
                        if keyed[pos].1 != expected {
                            return None;
                        }
                        keyed.remove(pos);
                    }
                    (Some(_), None) => return None,
                    (None, Some(pos)) => {
                        keyed.remove(pos);
                    }
                    (None, None) => {}
                }
            }
            _ => return None,
        }
    }

    *root.get_mut("cells")?.as_array_mut()? = keyed.into_iter().map(|(_, cell)| cell).collect();
    let mut out = serde_json::to_string_pretty(&root).ok()?;
    out.push('\n');
    Some(out.into_bytes())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn notebook(cells: &[(&str, &str)]) -> Vec<u8> {
        let cells: Vec<Value> = cells
            .iter()
            .map(|(id, src)| serde_json::json!({"id": id, "cell_type": "code", "source": [src]}))
            .collect();
        let mut out = serde_json::to_string_pretty(&serde_json::json!({
            "nbformat": 4, "nbformat_minor": 5, "metadata": {}, "cells": cells
        }))
        .unwrap();
        out.push('\n');
        out.into_bytes()
    }

    #[test]
    fn project_ipynb_replays_onto_recorded_base_and_unrelated_drift() {
        let base = notebook(&[("c1", "x = 1"), ("c2", "y = 2"), ("c3", "z = 3")]);
        let edited = notebook(&[("c1", "x = 100"), ("c3", "z = 3"), ("c4", "w = 4")]);
        let ops = lift_ipynb("n.ipynb", &base, &edited).unwrap();
        assert_eq!(project_ipynb(&base, &ops).unwrap(), edited);

        // Drift in a cell no op touches is safe and survives.
        let drifted = notebook(&[("c1", "x = 1"), ("c2", "y = 2"), ("c3", "z = 33")]);
        assert_eq!(
            project_ipynb(&drifted, &ops).unwrap(),
            notebook(&[("c1", "x = 100"), ("c3", "z = 33"), ("c4", "w = 4")])
        );
    }

    #[test]
    fn project_ipynb_fails_closed_when_modified_cell_drifted() {
        let base = notebook(&[("c1", "x = 1"), ("c2", "y = 2")]);
        let ops = lift_ipynb(
            "n.ipynb",
            &base,
            &notebook(&[("c1", "x = 100"), ("c2", "y = 2")]),
        )
        .unwrap();
        let drifted = notebook(&[("c1", "x = 999"), ("c2", "y = 2")]);
        assert_eq!(
            project_ipynb(&drifted, &ops),
            None,
            "drifted cell overwritten"
        );
        let removed = notebook(&[("c2", "y = 2")]);
        assert_eq!(
            project_ipynb(&removed, &ops),
            None,
            "removed cell resurrected"
        );
    }

    #[test]
    fn project_ipynb_fails_closed_when_deleted_cell_drifted() {
        let base = notebook(&[("c1", "x = 1"), ("c2", "y = 2")]);
        let ops = lift_ipynb("n.ipynb", &base, &notebook(&[("c1", "x = 1")])).unwrap();
        let drifted = notebook(&[("c1", "x = 1"), ("c2", "y = 999")]);
        assert_eq!(project_ipynb(&drifted, &ops), None, "drifted cell deleted");
    }

    #[test]
    fn project_ipynb_fails_closed_when_added_cell_already_exists() {
        let base = notebook(&[("c1", "x = 1")]);
        let ops = lift_ipynb(
            "n.ipynb",
            &base,
            &notebook(&[("c1", "x = 1"), ("c2", "y = 2")]),
        )
        .unwrap();
        let drifted = notebook(&[("c1", "x = 1"), ("c2", "y = 999")]);
        assert_eq!(
            project_ipynb(&drifted, &ops),
            None,
            "add/add overwrote a cell"
        );
    }

    #[test]
    fn project_ipynb_deletes_id_less_cells_by_base_index() {
        let base = br#"{"nbformat":4,"metadata":{},"cells":[{"source":["a"]},{"source":["b"]},{"source":["c"]}]}"#;
        let edited = br#"{"nbformat":4,"metadata":{},"cells":[{"source":["a"]},{"source":["C"]}]}"#;
        let ops = lift_ipynb("n.ipynb", base, edited).unwrap();
        let out: Value = serde_json::from_slice(&project_ipynb(base, &ops).unwrap()).unwrap();
        // idx_1 ("b") became "C" and idx_2 ("c") was deleted.
        assert_eq!(
            out["cells"],
            serde_json::json!([{"source": ["a"]}, {"source": ["C"]}])
        );
    }
}

use serde_json::Value as JsonValue;
use vepo_core::DeltaOp;

/// Structured TOML lifter (for `Cargo.toml`, `pyproject.toml`, `vepo.toml`, etc.).
/// Converts TOML tables to JSON-Pointer key paths via `json_lift` so parallel edits to
/// `[dependencies]` or `[tool.*]` commute with 0 conflicts!
pub fn lift_toml(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base_str = std::str::from_utf8(base).ok()?;
    let edit_str = std::str::from_utf8(edited).ok()?;
    let base_toml: toml::Value = toml::from_str(base_str).ok()?;
    let edit_toml: toml::Value = toml::from_str(edit_str).ok()?;
    let base_json = serde_json::to_vec(&base_toml).ok()?;
    let edit_json = serde_json::to_vec(&edit_toml).ok()?;
    crate::json_lift::lift_json(path, &base_json, &edit_json)
}

/// Replay structured TOML key-path ops onto a base TOML document.
pub fn project_toml(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let base_str = std::str::from_utf8(base).ok()?;
    let base_toml: toml::Value = toml::from_str(base_str).ok()?;
    let base_json = serde_json::to_vec(&base_toml).ok()?;
    let proj_json = crate::json_lift::project_json(&base_json, ops)?;
    let val: JsonValue = serde_json::from_slice(&proj_json).ok()?;
    let toml_str = toml::to_string_pretty(&val).ok()?;
    Some(toml_str.into_bytes())
}

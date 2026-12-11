use serde_json::Value;
use std::collections::BTreeMap;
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
    let mut ops = Vec::new();
    diff_json_object(path, "", &base_val, &edit_val, &mut ops);
    Some(ops)
}

fn diff_json_object(path: &str, prefix: &str, base: &Value, edit: &Value, ops: &mut Vec<DeltaOp>) {
    let (Some(b_map), Some(e_map)) = (base.as_object(), edit.as_object()) else {
        return;
    };

    let e_keys: Vec<&String> = e_map.keys().collect();
    for (idx, (k, ev)) in e_map.iter().enumerate() {
        let escaped = escape_pointer_token(k);
        let key_path = format!("{prefix}/{escaped}");
        match b_map.get(k) {
            None => {
                // Anchor to immediately preceding key that exists in `base` (or `Some("")` if before first base key).
                let prev_base_key = e_keys[..idx]
                    .iter()
                    .rev()
                    .find(|pk| b_map.contains_key(pk.as_str()))
                    .map(|pk| (*pk).clone());
                let after_key = match prev_base_key {
                    Some(pk) => Some(pk),
                    None if !b_map.is_empty() => Some(String::new()),
                    None => None,
                };
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("json:{key_path}"),
                    op: OpKind::SetKey {
                        key_path,
                        value_json: serde_json::to_string(ev).unwrap_or_default(),
                        base_value_json: None,
                        after_key,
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
                        after_key: None,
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

/// Apply JSON `SetKey` / `DeleteKey` ops onto a base JSON document, preserving original key order
/// and formatting via span-preserving in-place patching (with `serde_json` fallback).
pub fn project_json(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    // 1. Validate all `base_value_json` guards up front (fail-closed on drifted base).
    let base_root: Value = serde_json::from_slice(base).ok()?;
    for op in ops {
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
                base_value_json,
                ..
            } => {
                match base_value_json {
                    Some(exp_str) => {
                        let exp_val: Value = serde_json::from_str(exp_str).ok()?;
                        if get_pointer(&base_root, key_path) != Some(&exp_val) {
                            return None;
                        }
                    }
                    None => {
                        if get_pointer(&base_root, key_path).is_some() {
                            return None;
                        }
                    }
                }
                let _: Value = serde_json::from_str(value_json).ok()?;
            }
            OpKind::DeleteKey {
                key_path,
                base_value_json: Some(exp_str),
            } => {
                let exp_val: Value = serde_json::from_str(exp_str).ok()?;
                if get_pointer(&base_root, key_path) != Some(&exp_val) {
                    return None;
                }
            }
            _ => {}
        }
    }

    // 2. Try span-preserving in-place patching so untouched keys, indentation, and formatting survive byte-for-byte.
    if let Some(patched) = project_json_in_place(base, ops) {
        if serde_json::from_slice::<Value>(&patched).is_ok() {
            return Some(patched);
        }
    }

    // 3. Fallback: apply on `serde_json::Value` (with `after_key` order preservation) and pretty-print.
    let mut root = base_root;
    let mut last_inserted: BTreeMap<(Vec<String>, Option<String>), String> = BTreeMap::new();
    for op in ops {
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
                after_key,
                ..
            } => {
                let val: Value = serde_json::from_str(value_json).ok()?;
                let parts = parse_pointer(key_path)?;
                let parent = parts[..parts.len() - 1].to_vec();
                let leaf = parts[parts.len() - 1].clone();
                let eff_after = last_inserted
                    .get(&(parent.clone(), after_key.clone()))
                    .cloned()
                    .or_else(|| after_key.clone());
                set_pointer_anchored(&mut root, &parts, val, eff_after.as_deref())?;
                if after_key.is_some() {
                    last_inserted.insert((parent, after_key.clone()), leaf);
                }
            }
            OpKind::DeleteKey { key_path, .. } => {
                delete_pointer(&mut root, key_path);
            }
            _ => {}
        }
    }
    let mut out = serde_json::to_string_pretty(&root).ok()?;
    if base.ends_with(b"\n") {
        out.push('\n');
    }
    Some(out.into_bytes())
}

// --- Lightweight exact JSON span parser & in-place patcher ---

#[derive(Debug, Clone)]
enum JsonSpanKind {
    Object {
        open_brace: usize,
        close_brace: usize,
        entries: Vec<JsonEntrySpan>,
    },
    Other,
}

#[derive(Debug, Clone)]
struct JsonSpan {
    #[allow(dead_code)]
    start: usize,
    end: usize,
    kind: JsonSpanKind,
}

#[derive(Debug, Clone)]
struct JsonEntrySpan {
    key: String,
    key_start: usize,
    val_start: usize,
    val_end: usize,
    val: JsonSpan,
}

fn skip_ws(b: &[u8], mut i: usize) -> usize {
    while i < b.len() && matches!(b[i], b' ' | b'\t' | b'\n' | b'\r') {
        i += 1;
    }
    i
}

fn parse_json_string_span(b: &[u8], start: usize) -> Option<(usize, String)> {
    if b.get(start) != Some(&b'"') {
        return None;
    }
    let mut i = start + 1;
    while i < b.len() {
        match b[i] {
            b'\\' => {
                i += 2;
            }
            b'"' => {
                let end = i + 1;
                let s: String = serde_json::from_slice(&b[start..end]).ok()?;
                return Some((end, s));
            }
            _ => i += 1,
        }
    }
    None
}

fn parse_json_span(b: &[u8], pos: usize) -> Option<JsonSpan> {
    let start = skip_ws(b, pos);
    let ch = *b.get(start)?;
    match ch {
        b'{' => {
            let open_brace = start;
            let mut i = skip_ws(b, start + 1);
            let mut entries = Vec::new();
            if b.get(i) == Some(&b'}') {
                return Some(JsonSpan {
                    start,
                    end: i + 1,
                    kind: JsonSpanKind::Object {
                        open_brace,
                        close_brace: i,
                        entries,
                    },
                });
            }
            loop {
                i = skip_ws(b, i);
                let key_start = i;
                let (key_end, key) = parse_json_string_span(b, i)?;
                i = skip_ws(b, key_end);
                if b.get(i) != Some(&b':') {
                    return None;
                }
                i = skip_ws(b, i + 1);
                let val_start = i;
                let val = parse_json_span(b, i)?;
                let val_end = val.end;
                entries.push(JsonEntrySpan {
                    key,
                    key_start,
                    val_start,
                    val_end,
                    val,
                });
                i = skip_ws(b, val_end);
                match b.get(i) {
                    Some(&b',') => {
                        i += 1;
                    }
                    Some(&b'}') => {
                        return Some(JsonSpan {
                            start,
                            end: i + 1,
                            kind: JsonSpanKind::Object {
                                open_brace,
                                close_brace: i,
                                entries,
                            },
                        });
                    }
                    _ => return None,
                }
            }
        }
        b'[' => {
            let mut i = skip_ws(b, start + 1);
            if b.get(i) == Some(&b']') {
                return Some(JsonSpan {
                    start,
                    end: i + 1,
                    kind: JsonSpanKind::Other,
                });
            }
            loop {
                let elem = parse_json_span(b, i)?;
                i = skip_ws(b, elem.end);
                match b.get(i) {
                    Some(&b',') => i += 1,
                    Some(&b']') => {
                        return Some(JsonSpan {
                            start,
                            end: i + 1,
                            kind: JsonSpanKind::Other,
                        });
                    }
                    _ => return None,
                }
            }
        }
        b'"' => {
            let (end, _) = parse_json_string_span(b, start)?;
            Some(JsonSpan {
                start,
                end,
                kind: JsonSpanKind::Other,
            })
        }
        _ => {
            let mut i = start;
            while i < b.len() && !matches!(b[i], b' ' | b'\t' | b'\n' | b'\r' | b',' | b'}' | b']')
            {
                i += 1;
            }
            if i == start {
                return None;
            }
            Some(JsonSpan {
                start,
                end: i,
                kind: JsonSpanKind::Other,
            })
        }
    }
}

fn find_object_span<'a>(
    root: &'a JsonSpan,
    parent_parts: &[String],
) -> Option<(usize, usize, &'a [JsonEntrySpan])> {
    let mut cur = root;
    for part in parent_parts {
        let JsonSpanKind::Object { entries, .. } = &cur.kind else {
            return None;
        };
        let entry = entries.iter().find(|e| &e.key == part)?;
        cur = &entry.val;
    }
    match &cur.kind {
        JsonSpanKind::Object {
            open_brace,
            close_brace,
            entries,
        } => Some((*open_brace, *close_brace, entries.as_slice())),
        JsonSpanKind::Other => None,
    }
}

fn detect_indent_unit(src: &str) -> String {
    for line in src.lines().skip(1) {
        let trimmed = line.trim_start();
        if !trimmed.is_empty() && !trimmed.starts_with('}') && !trimmed.starts_with(']') {
            let ws_len = line.len() - trimmed.len();
            if ws_len > 0 {
                return line[..ws_len].to_string();
            }
        }
    }
    "  ".to_string()
}

fn line_indent_at(b: &[u8], pos: usize) -> String {
    let line_start = b[..pos]
        .iter()
        .rposition(|&c| c == b'\n')
        .map(|p| p + 1)
        .unwrap_or(0);
    std::str::from_utf8(&b[line_start..pos])
        .unwrap_or("")
        .to_string()
}

fn format_json_value_indented(val: &Value, indent_unit: &str, base_indent: &str) -> Option<String> {
    let pretty = serde_json::to_string_pretty(val).ok()?;
    if !pretty.contains('\n') {
        return Some(pretty);
    }
    let mut out = String::new();
    for (idx, line) in pretty.lines().enumerate() {
        if idx > 0 {
            out.push('\n');
            out.push_str(base_indent);
        }
        // `serde_json::to_string_pretty` uses 2-space indentation; remap to `indent_unit` if different.
        if indent_unit == "  " {
            out.push_str(line);
        } else {
            let leading_spaces = line.bytes().take_while(|&c| c == b' ').count();
            let levels = leading_spaces / 2;
            let rem = leading_spaces % 2;
            for _ in 0..levels {
                out.push_str(indent_unit);
            }
            for _ in 0..rem {
                out.push(' ');
            }
            out.push_str(&line[leading_spaces..]);
        }
    }
    Some(out)
}

fn project_json_in_place(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let base_str = std::str::from_utf8(base).ok()?;
    if !base_str.contains('\n') {
        return None;
    }
    let indent_unit = detect_indent_unit(base_str);
    let mut cur = base.to_vec();
    let mut last_inserted: BTreeMap<(Vec<String>, Option<String>), String> = BTreeMap::new();

    for op in ops {
        let root_span = parse_json_span(&cur, 0)?;
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
                after_key,
                ..
            } => {
                let parts = parse_pointer(key_path)?;
                let parent_parts = &parts[..parts.len() - 1];
                let leaf = &parts[parts.len() - 1];
                let val: Value = serde_json::from_str(value_json).ok()?;
                let (open_brace, close_brace, entries) =
                    find_object_span(&root_span, parent_parts)?;

                if let Some(existing) = entries.iter().find(|e| &e.key == leaf) {
                    let entry_indent = line_indent_at(&cur, existing.key_start);
                    let formatted = format_json_value_indented(&val, &indent_unit, &entry_indent)?;
                    cur.splice(existing.val_start..existing.val_end, formatted.into_bytes());
                } else {
                    // Brand-new key insertion
                    let key_json = serde_json::to_string(leaf).ok()?;
                    let parent_vec = parent_parts.to_vec();
                    let eff_after = last_inserted
                        .get(&(parent_vec.clone(), after_key.clone()))
                        .cloned()
                        .or_else(|| after_key.clone());

                    if entries.is_empty() {
                        let parent_indent = line_indent_at(&cur, open_brace);
                        let entry_indent = format!("{parent_indent}{indent_unit}");
                        let formatted =
                            format_json_value_indented(&val, &indent_unit, &entry_indent)?;
                        let rep =
                            format!("{{\n{entry_indent}{key_json}: {formatted}\n{parent_indent}}}");
                        cur.splice(open_brace..=close_brace, rep.into_bytes());
                    } else {
                        // Only handle multi-line objects in-place
                        if !cur[open_brace..close_brace].contains(&b'\n') {
                            return None;
                        }
                        let entry_indent = line_indent_at(&cur, entries[0].key_start);
                        let formatted =
                            format_json_value_indented(&val, &indent_unit, &entry_indent)?;
                        let entry_line = format!("{entry_indent}{key_json}: {formatted}");

                        let ins_idx = match eff_after.as_deref() {
                            Some("") => 0,
                            Some(prev_k) => entries
                                .iter()
                                .position(|e| e.key == prev_k)
                                .map(|p| p + 1)
                                .unwrap_or(entries.len()),
                            None => entries.len(),
                        };

                        if ins_idx == 0 {
                            let line_start = cur[..entries[0].key_start]
                                .iter()
                                .rposition(|&c| c == b'\n')
                                .map(|p| p + 1)
                                .unwrap_or(entries[0].key_start);
                            let rep = format!("{entry_line},\n");
                            cur.splice(line_start..line_start, rep.into_bytes());
                        } else {
                            let prev = &entries[ins_idx - 1];
                            let rep = format!(",\n{entry_line}");
                            cur.splice(prev.val_end..prev.val_end, rep.into_bytes());
                        }
                    }

                    if after_key.is_some() {
                        last_inserted.insert((parent_vec, after_key.clone()), leaf.clone());
                    }
                }
            }
            OpKind::DeleteKey { key_path, .. } => {
                let parts = parse_pointer(key_path)?;
                let parent_parts = &parts[..parts.len() - 1];
                let leaf = &parts[parts.len() - 1];
                let (open_brace, close_brace, entries) =
                    find_object_span(&root_span, parent_parts)?;
                let idx = entries.iter().position(|e| &e.key == leaf)?;
                if entries.len() == 1 {
                    cur.splice(open_brace..=close_brace, b"{}".to_vec());
                } else if idx + 1 < entries.len() {
                    let line_start = cur[..entries[idx].key_start]
                        .iter()
                        .rposition(|&c| c == b'\n')
                        .map(|p| p + 1)
                        .unwrap_or(entries[idx].key_start);
                    let next_line_start = cur[..entries[idx + 1].key_start]
                        .iter()
                        .rposition(|&c| c == b'\n')
                        .map(|p| p + 1)
                        .unwrap_or(entries[idx + 1].key_start);
                    cur.splice(line_start..next_line_start, Vec::new());
                } else {
                    let prev_end = entries[idx - 1].val_end;
                    let cur_end = entries[idx].val_end;
                    cur.splice(prev_end..cur_end, Vec::new());
                }
            }
            _ => {}
        }
    }

    Some(cur)
}

fn get_pointer<'a>(root: &'a Value, key_path: &str) -> Option<&'a Value> {
    let parts = parse_pointer(key_path)?;
    let mut cur = root;
    for part in &parts {
        cur = cur.as_object()?.get(part)?;
    }
    Some(cur)
}

fn set_pointer_anchored(
    root: &mut Value,
    parts: &[String],
    val: Value,
    after_key: Option<&str>,
) -> Option<()> {
    let mut cur = root;
    for part in &parts[..parts.len() - 1] {
        let map = cur.as_object_mut()?;
        cur = map
            .entry(part.clone())
            .or_insert_with(|| Value::Object(serde_json::Map::new()));
    }
    let map = cur.as_object_mut()?;
    let leaf = &parts[parts.len() - 1];
    if map.contains_key(leaf) || after_key.is_none() {
        map.insert(leaf.clone(), val);
        return Some(());
    }
    let mut new_map = serde_json::Map::new();
    let mut inserted = false;
    if after_key == Some("") {
        new_map.insert(leaf.clone(), val.clone());
        inserted = true;
    }
    for (k, v) in std::mem::take(map) {
        let is_anchor = after_key == Some(k.as_str());
        new_map.insert(k, v);
        if is_anchor && !inserted {
            new_map.insert(leaf.clone(), val.clone());
            inserted = true;
        }
    }
    if !inserted {
        new_map.insert(leaf.clone(), val);
    }
    *map = new_map;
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

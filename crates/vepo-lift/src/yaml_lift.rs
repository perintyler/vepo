use serde_json::Value as JsonValue;
use std::collections::BTreeMap;
use vepo_core::{DeltaOp, OpKind, OpTier};

/// Lossless, comment-preserving top-level YAML block lifter for `.yml` / `.yaml` files.
/// Commutes parallel edits to disjoint top-level YAML sections (e.g. `services`, `volumes`,
/// `networks`, CI workflow keys, Rails/Helm config blocks) while preserving formatting,
/// comments, and key ordering byte-for-byte.
#[derive(Debug, Clone)]
struct YamlBlock {
    key: String,
    raw: String,
}

#[derive(Debug, Clone)]
struct ParsedYaml {
    preamble: String,
    blocks: Vec<YamlBlock>,
}

fn is_top_level_key_line(line: &str) -> Option<String> {
    if line.is_empty()
        || line.starts_with(' ')
        || line.starts_with('\t')
        || line.starts_with('#')
        || line.starts_with('-')
        || line.starts_with("---")
        || line.starts_with("...")
    {
        return None;
    }
    let colon = line.find(':')?;
    let key = line[..colon].trim();
    if key.is_empty()
        || key.contains(' ')
        || key.contains('/')
        || !key
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, '_' | '-' | '.'))
    {
        return None;
    }
    let after = &line[colon + 1..];
    if !after.is_empty()
        && !after.starts_with(' ')
        && !after.starts_with('\t')
        && !after.starts_with('\n')
        && !after.starts_with('\r')
    {
        return None;
    }
    Some(key.to_string())
}

fn parse_top_level_yaml(src: &str) -> Option<ParsedYaml> {
    // Reject multi-document streams (`---` mid-file) so they fall back safely.
    let mut lines: Vec<&str> = Vec::new();
    let mut pos = 0usize;
    for (idx, b) in src.bytes().enumerate() {
        if b == b'\n' {
            lines.push(&src[pos..=idx]);
            pos = idx + 1;
        }
    }
    if pos < src.len() {
        lines.push(&src[pos..]);
    }
    if lines.is_empty() {
        return None;
    }

    let mut preamble = String::new();
    let mut blocks: Vec<YamlBlock> = Vec::new();
    let mut seen_keys = std::collections::HashSet::new();
    let mut cur_key: Option<String> = None;
    let mut cur_buf = String::new();

    for (line_idx, line) in lines.iter().enumerate() {
        let trimmed = line.trim();
        if line_idx > 0 && (trimmed == "---" || trimmed == "...") {
            return None;
        }
        if let Some(k) = is_top_level_key_line(line) {
            if !seen_keys.insert(k.clone()) {
                return None; // duplicate top-level key -> fall back
            }
            if let Some(prev_key) = cur_key.take() {
                blocks.push(YamlBlock {
                    key: prev_key,
                    raw: std::mem::take(&mut cur_buf),
                });
            }
            cur_key = Some(k);
            cur_buf.push_str(line);
        } else if cur_key.is_some() {
            cur_buf.push_str(line);
        } else {
            preamble.push_str(line);
        }
    }
    if let Some(prev_key) = cur_key.take() {
        blocks.push(YamlBlock {
            key: prev_key,
            raw: cur_buf,
        });
    }
    if blocks.is_empty() {
        return None;
    }
    Some(ParsedYaml { preamble, blocks })
}

pub fn lift_yaml(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base_str = std::str::from_utf8(base).ok()?;
    let edit_str = std::str::from_utf8(edited).ok()?;
    let b_doc = parse_top_level_yaml(base_str)?;
    let e_doc = parse_top_level_yaml(edit_str)?;
    if b_doc.preamble != e_doc.preamble {
        return None;
    }

    let b_map: BTreeMap<&str, &str> = b_doc
        .blocks
        .iter()
        .map(|b| (b.key.as_str(), b.raw.as_str()))
        .collect();
    let e_map: BTreeMap<&str, &str> = e_doc
        .blocks
        .iter()
        .map(|b| (b.key.as_str(), b.raw.as_str()))
        .collect();

    let mut ops = Vec::new();
    for (idx, eb) in e_doc.blocks.iter().enumerate() {
        let ptr = format!("/{}", eb.key);
        let after_key = if idx == 0 {
            Some(String::new())
        } else {
            Some(e_doc.blocks[idx - 1].key.clone())
        };
        match b_map.get(eb.key.as_str()) {
            None => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("key:{ptr}"),
                    op: OpKind::SetKey {
                        key_path: ptr,
                        value_json: serde_json::to_string(&eb.raw).ok()?,
                        base_value_json: None,
                        after_key,
                    },
                });
            }
            Some(&b_raw) if b_raw != eb.raw.as_str() => {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("key:{ptr}"),
                    op: OpKind::SetKey {
                        key_path: ptr,
                        value_json: serde_json::to_string(&eb.raw).ok()?,
                        base_value_json: Some(serde_json::to_string(b_raw).ok()?),
                        after_key: None,
                    },
                });
            }
            _ => {}
        }
    }
    for bb in &b_doc.blocks {
        if !e_map.contains_key(bb.key.as_str()) {
            let ptr = format!("/{}", bb.key);
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: format!("key:{ptr}"),
                op: OpKind::DeleteKey {
                    key_path: ptr,
                    base_value_json: Some(serde_json::to_string(&bb.raw).ok()?),
                },
            });
        }
    }
    Some(ops)
}

pub fn project_yaml(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let base_str = std::str::from_utf8(base).ok()?;
    let mut doc = parse_top_level_yaml(base_str)?;

    for op in ops {
        match &op.op {
            OpKind::SetKey {
                key_path,
                value_json,
                base_value_json,
                after_key,
            } => {
                let key = key_path.strip_prefix('/')?;
                if key.is_empty() || key.contains('/') {
                    return None;
                }
                let raw_block: String = serde_json::from_str::<JsonValue>(value_json)
                    .ok()?
                    .as_str()?
                    .to_string();
                if let Some(existing) = doc.blocks.iter_mut().find(|b| b.key == key) {
                    if let Some(expected_base_json) = base_value_json {
                        let expected_base: String =
                            serde_json::from_str::<JsonValue>(expected_base_json)
                                .ok()?
                                .as_str()?
                                .to_string();
                        if existing.raw != expected_base {
                            return None;
                        }
                    }
                    existing.raw = raw_block;
                } else {
                    let new_block = YamlBlock {
                        key: key.to_string(),
                        raw: raw_block,
                    };
                    if let Some(after) = after_key {
                        if after.is_empty() {
                            doc.blocks.insert(0, new_block);
                        } else if let Some(pos) = doc.blocks.iter().position(|b| b.key == *after) {
                            doc.blocks.insert(pos + 1, new_block);
                        } else {
                            doc.blocks.push(new_block);
                        }
                    } else {
                        doc.blocks.push(new_block);
                    }
                }
            }
            OpKind::DeleteKey {
                key_path,
                base_value_json,
            } => {
                let key = key_path.strip_prefix('/')?;
                let pos = doc.blocks.iter().position(|b| b.key == key)?;
                if let Some(expected_base_json) = base_value_json {
                    let expected_base: String =
                        serde_json::from_str::<JsonValue>(expected_base_json)
                            .ok()?
                            .as_str()?
                            .to_string();
                    if doc.blocks[pos].raw != expected_base {
                        return None;
                    }
                }
                doc.blocks.remove(pos);
            }
            _ => return None,
        }
    }

    let mut out = doc.preamble;
    for b in doc.blocks {
        out.push_str(&b.raw);
    }
    Some(out.into_bytes())
}

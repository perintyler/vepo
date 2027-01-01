use serde_json::Value as JsonValue;
use std::collections::{BTreeMap, HashSet};
use vepo_core::{DeltaOp, OpKind, OpTier};

/// Lossless, comment-preserving 2-level YAML block lifter for `.yml` / `.yaml` files.
/// Commutes parallel edits to:
/// 1. Disjoint top-level YAML sections (e.g. `services` vs `volumes`), AND
/// 2. Disjoint 2nd-level mapping entries inside a top-level section (e.g. parallel workspace PRs
///    adding different packages under `importers:`, `packages:`, or `snapshots:` in `pnpm-lock.yaml`,
///    or parallel services under `services:` in `docker-compose.yml`, or jobs in GitHub Actions)
///
/// Preserves comments, formatting, and key ordering byte-for-byte.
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

#[derive(Debug, Clone)]
struct ParsedNestedBlock {
    header: String,
    children: Vec<YamlBlock>,
}

fn escape_ptr_seg(seg: &str) -> String {
    seg.replace('~', "~0").replace('/', "~1")
}

fn unescape_ptr_seg(seg: &str) -> String {
    seg.replace("~1", "/").replace("~0", "~")
}

fn split_lines_keep_ending(src: &str) -> Vec<&str> {
    let mut lines = Vec::new();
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
    lines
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
    extract_mapping_key(line)
}

/// Extract a YAML mapping key from a line already stripped of its level's exact indentation.
/// Supports both unquoted keys (`adapters/apps/macos:`) and quoted keys (`'@scope/pkg@1.0.0':`).
fn extract_mapping_key(s: &str) -> Option<String> {
    if s.is_empty()
        || s.starts_with(' ')
        || s.starts_with('\t')
        || s.starts_with('#')
        || s.starts_with('-')
    {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'\'' || bytes[0] == b'"' {
        let q = bytes[0];
        let mut i = 1usize;
        while i < bytes.len() {
            if q == b'"' && bytes[i] == b'\\' {
                i += 2;
                continue;
            }
            if bytes[i] == q {
                if bytes.get(i + 1) == Some(&b':') {
                    let after = &s[i + 2..];
                    if after.is_empty()
                        || after.starts_with(' ')
                        || after.starts_with('\t')
                        || after.starts_with('\n')
                        || after.starts_with('\r')
                    {
                        return Some(s[..=i].to_string());
                    }
                }
                return None;
            }
            i += 1;
        }
        return None;
    }
    let colon = s.find(':')?;
    let key = s[..colon].trim();
    if key.is_empty() || key.contains(' ') || key.contains('\t') {
        return None;
    }
    let after = &s[colon + 1..];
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
    let lines = split_lines_keep_ending(src);
    if lines.is_empty() {
        return None;
    }

    let mut preamble = String::new();
    let mut blocks: Vec<YamlBlock> = Vec::new();
    let mut seen_keys = HashSet::new();
    let mut cur_key: Option<String> = None;
    let mut cur_buf = String::new();

    for (line_idx, line) in lines.iter().enumerate() {
        let trimmed = line.trim();
        if line_idx > 0 && (trimmed == "---" || trimmed == "...") {
            return None;
        }
        if let Some(k) = is_top_level_key_line(line) {
            if !seen_keys.insert(k.clone()) {
                return None;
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

/// Split a top-level YAML mapping block (e.g. `importers:\n  pkg-a:\n    ...`) into its header
/// line plus 2-space-indented child mapping blocks. Returns `None` if the block is a scalar,
/// sequence, or uses non-2-space child indentation.
fn parse_nested_mapping_block(block_raw: &str) -> Option<ParsedNestedBlock> {
    let lines = split_lines_keep_ending(block_raw);
    if lines.len() < 2 {
        return None;
    }
    // Header line must be `<key>:` with no inline value (only optional whitespace/comment).
    let header_line = lines[0];
    let colon = header_line.find(':')?;
    let after_colon = header_line[colon + 1..].trim();
    if !after_colon.is_empty() && !after_colon.starts_with('#') {
        return None;
    }

    let mut header = header_line.to_string();
    let mut children: Vec<YamlBlock> = Vec::new();
    let mut seen = HashSet::new();
    let mut cur_key: Option<String> = None;
    let mut cur_buf = String::new();

    for &line in &lines[1..] {
        if let Some(rest) = line.strip_prefix("  ") {
            if !rest.starts_with(' ') && !rest.starts_with('\t') {
                if let Some(ck) = extract_mapping_key(rest) {
                    if !seen.insert(ck.clone()) {
                        return None;
                    }
                    if let Some(prev) = cur_key.take() {
                        children.push(YamlBlock {
                            key: prev,
                            raw: std::mem::take(&mut cur_buf),
                        });
                    }
                    cur_key = Some(ck);
                    cur_buf.push_str(line);
                    continue;
                }
            }
        }
        if cur_key.is_some() {
            cur_buf.push_str(line);
        } else {
            // Comments or blank lines between `importers:` and first child
            if line.trim().is_empty() || line.trim().starts_with('#') {
                header.push_str(line);
            } else {
                return None;
            }
        }
    }
    if let Some(prev) = cur_key.take() {
        children.push(YamlBlock {
            key: prev,
            raw: cur_buf,
        });
    }
    if children.is_empty() {
        return None;
    }
    Some(ParsedNestedBlock { header, children })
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
        let top_seg = escape_ptr_seg(&eb.key);
        let ptr = format!("/{top_seg}");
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
                // Attempt fine-grained 2nd-level lifting (e.g. `pnpm-lock.yaml` importers/packages/snapshots)
                if let (Some(bn), Some(en)) = (
                    parse_nested_mapping_block(b_raw),
                    parse_nested_mapping_block(&eb.raw),
                ) {
                    if bn.header == en.header {
                        let bc_map: BTreeMap<&str, &str> = bn
                            .children
                            .iter()
                            .map(|c| (c.key.as_str(), c.raw.as_str()))
                            .collect();
                        let ec_map: BTreeMap<&str, &str> = en
                            .children
                            .iter()
                            .map(|c| (c.key.as_str(), c.raw.as_str()))
                            .collect();
                        for (cidx, ec) in en.children.iter().enumerate() {
                            let cptr = format!("/{top_seg}/{}", escape_ptr_seg(&ec.key));
                            let c_after = if cidx == 0 {
                                Some(String::new())
                            } else {
                                Some(en.children[cidx - 1].key.clone())
                            };
                            match bc_map.get(ec.key.as_str()) {
                                None => {
                                    ops.push(DeltaOp {
                                        path: path.to_string(),
                                        tier: OpTier::Structural,
                                        key: format!("key:{cptr}"),
                                        op: OpKind::SetKey {
                                            key_path: cptr,
                                            value_json: serde_json::to_string(&ec.raw).ok()?,
                                            base_value_json: None,
                                            after_key: c_after,
                                        },
                                    });
                                }
                                Some(&bc_raw) if bc_raw != ec.raw.as_str() => {
                                    ops.push(DeltaOp {
                                        path: path.to_string(),
                                        tier: OpTier::Structural,
                                        key: format!("key:{cptr}"),
                                        op: OpKind::SetKey {
                                            key_path: cptr,
                                            value_json: serde_json::to_string(&ec.raw).ok()?,
                                            base_value_json: Some(
                                                serde_json::to_string(bc_raw).ok()?,
                                            ),
                                            after_key: None,
                                        },
                                    });
                                }
                                _ => {}
                            }
                        }
                        for bc in &bn.children {
                            if !ec_map.contains_key(bc.key.as_str()) {
                                let cptr = format!("/{top_seg}/{}", escape_ptr_seg(&bc.key));
                                ops.push(DeltaOp {
                                    path: path.to_string(),
                                    tier: OpTier::Structural,
                                    key: format!("key:{cptr}"),
                                    op: OpKind::DeleteKey {
                                        key_path: cptr,
                                        base_value_json: Some(serde_json::to_string(&bc.raw).ok()?),
                                    },
                                });
                            }
                        }
                        continue;
                    }
                }

                // Fallback to whole top-level block replacement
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
            let ptr = format!("/{}", escape_ptr_seg(&bb.key));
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

fn apply_block_set(
    blocks: &mut Vec<YamlBlock>,
    key: &str,
    raw_block: String,
    base_value_json: &Option<String>,
    after_key: &Option<String>,
) -> Option<()> {
    if let Some(existing) = blocks.iter_mut().find(|b| b.key == key) {
        // An add-op (`base_value_json == None`) must not silently overwrite a key that already
        // exists on the target base (add/add conflict).
        let expected_base_json = base_value_json.as_ref()?;
        let expected_base: String = serde_json::from_str::<JsonValue>(expected_base_json)
            .ok()?
            .as_str()?
            .to_string();
        if existing.raw != expected_base {
            return None;
        }
        existing.raw = raw_block;
    } else {
        // A modify-op (`base_value_json == Some(..)`) must not silently resurrect a key deleted
        // upstream (modify/delete conflict).
        if base_value_json.is_some() {
            return None;
        }
        let new_block = YamlBlock {
            key: key.to_string(),
            raw: raw_block,
        };
        if let Some(after) = after_key {
            if after.is_empty() {
                blocks.insert(0, new_block);
            } else if let Some(pos) = blocks.iter().position(|b| b.key == *after) {
                blocks.insert(pos + 1, new_block);
            } else {
                blocks.push(new_block);
            }
        } else {
            blocks.push(new_block);
        }
    }
    Some(())
}

fn apply_block_delete(
    blocks: &mut Vec<YamlBlock>,
    key: &str,
    base_value_json: &Option<String>,
) -> Option<()> {
    let pos = blocks.iter().position(|b| b.key == key)?;
    if let Some(expected_base_json) = base_value_json {
        let expected_base: String = serde_json::from_str::<JsonValue>(expected_base_json)
            .ok()?
            .as_str()?
            .to_string();
        if blocks[pos].raw != expected_base {
            return None;
        }
    }
    blocks.remove(pos);
    Some(())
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
                let rest = key_path.strip_prefix('/')?;
                let segs: Vec<&str> = rest.split('/').collect();
                let raw_block: String = serde_json::from_str::<JsonValue>(value_json)
                    .ok()?
                    .as_str()?
                    .to_string();
                match segs.as_slice() {
                    [top] if !top.is_empty() => {
                        let top_key = unescape_ptr_seg(top);
                        apply_block_set(
                            &mut doc.blocks,
                            &top_key,
                            raw_block,
                            base_value_json,
                            after_key,
                        )?;
                    }
                    [top, child] if !top.is_empty() && !child.is_empty() => {
                        let top_key = unescape_ptr_seg(top);
                        let child_key = unescape_ptr_seg(child);
                        let parent = doc.blocks.iter_mut().find(|b| b.key == top_key)?;
                        let mut nested = parse_nested_mapping_block(&parent.raw)?;
                        apply_block_set(
                            &mut nested.children,
                            &child_key,
                            raw_block,
                            base_value_json,
                            after_key,
                        )?;
                        let mut rebuilt = nested.header;
                        for c in nested.children {
                            rebuilt.push_str(&c.raw);
                        }
                        parent.raw = rebuilt;
                    }
                    _ => return None,
                }
            }
            OpKind::DeleteKey {
                key_path,
                base_value_json,
            } => {
                let rest = key_path.strip_prefix('/')?;
                let segs: Vec<&str> = rest.split('/').collect();
                match segs.as_slice() {
                    [top] if !top.is_empty() => {
                        let top_key = unescape_ptr_seg(top);
                        apply_block_delete(&mut doc.blocks, &top_key, base_value_json)?;
                    }
                    [top, child] if !top.is_empty() && !child.is_empty() => {
                        let top_key = unescape_ptr_seg(top);
                        let child_key = unescape_ptr_seg(child);
                        let parent = doc.blocks.iter_mut().find(|b| b.key == top_key)?;
                        let mut nested = parse_nested_mapping_block(&parent.raw)?;
                        apply_block_delete(&mut nested.children, &child_key, base_value_json)?;
                        let mut rebuilt = nested.header;
                        for c in nested.children {
                            rebuilt.push_str(&c.raw);
                        }
                        parent.raw = rebuilt;
                    }
                    _ => return None,
                }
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

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{lift_file, project_file};
    use tempfile::TempDir;
    use vepo_core::CasStore;

    #[test]
    fn pnpm_lock_parallel_importers_and_packages_commute_cleanly() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = b"lockfileVersion: '9.0'\n\nimporters:\n  .:\n    dependencies: {}\n  adapters/apps/macos:\n    dependencies:\n      zod:\n        specifier: ^3.0.0\n        version: 3.23.0\npackages:\n  'zod@3.23.0':\n    resolution: {integrity: sha512-aaa}\n";

        let pr_a = b"lockfileVersion: '9.0'\n\nimporters:\n  .:\n    dependencies: {}\n  adapters/apps/macos:\n    dependencies:\n      zod:\n        specifier: ^3.0.0\n        version: 3.23.0\n  adapters/codex:\n    dependencies:\n      ws:\n        specifier: ^8.0.0\n        version: 8.18.0\npackages:\n  'zod@3.23.0':\n    resolution: {integrity: sha512-aaa}\n  'ws@8.18.0':\n    resolution: {integrity: sha512-bbb}\n";

        let pr_b = b"lockfileVersion: '9.0'\n\nimporters:\n  .:\n    dependencies: {}\n  adapters/apps/macos:\n    dependencies:\n      zod:\n        specifier: ^3.0.0\n        version: 3.23.0\n  adapters/cursor:\n    dependencies:\n      undici:\n        specifier: ^6.0.0\n        version: 6.19.0\npackages:\n  'zod@3.23.0':\n    resolution: {integrity: sha512-aaa}\n  'undici@6.19.0':\n    resolution: {integrity: sha512-ccc}\n";

        let ops_a = lift_file("pnpm-lock.yaml", Some(base), Some(pr_a), false, &cas).unwrap();
        let ops_b = lift_file("pnpm-lock.yaml", Some(base), Some(pr_b), false, &cas).unwrap();
        assert_eq!(ops_a.len(), 2);
        assert_eq!(ops_b.len(), 2);
        assert!(ops_a.iter().all(|o| o.tier == OpTier::Structural));
        assert!(ops_b.iter().all(|o| o.tier == OpTier::Structural));

        let mut combined = ops_a;
        combined.extend(ops_b);
        let (merged, _) = project_file("pnpm-lock.yaml", Some(base), false, &combined, &cas)
            .unwrap()
            .unwrap();
        let merged_str = String::from_utf8(merged).unwrap();
        assert!(merged_str.contains("adapters/codex:"), "got:\n{merged_str}");
        assert!(
            merged_str.contains("adapters/cursor:"),
            "got:\n{merged_str}"
        );
        assert!(merged_str.contains("'ws@8.18.0':"), "got:\n{merged_str}");
        assert!(
            merged_str.contains("'undici@6.19.0':"),
            "got:\n{merged_str}"
        );
    }

    #[test]
    fn yaml_rebase_rejects_add_add_and_modify_of_deleted() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = b"services:\n  web:\n    image: nginx:1\n";
        let added = b"services:\n  web:\n    image: nginx:1\n  db:\n    image: postgres:16\n";
        let edited = b"services:\n  web:\n    image: nginx:2\n";

        // 1. Add/add drift: delta adds `db`, upstream also added `db` with different value.
        let add_ops = lift_file("compose.yml", Some(base), Some(added), false, &cas).unwrap();
        assert_eq!(add_ops.len(), 1);
        let upstream_added =
            b"services:\n  web:\n    image: nginx:1\n  db:\n    image: postgres:17\n";
        assert!(
            project_yaml(upstream_added, &add_ops).is_none(),
            "add/add must fail closed instead of silently overwriting upstream key"
        );

        // 2. Modify-of-deleted drift: delta edits `web`, upstream deleted `web`.
        let edit_ops = lift_file("compose.yml", Some(base), Some(edited), false, &cas).unwrap();
        assert_eq!(edit_ops.len(), 1);
        let upstream_deleted = b"services:\n  cache:\n    image: redis:7\n";
        assert!(
            project_yaml(upstream_deleted, &edit_ops).is_none(),
            "modify-of-deleted must fail closed instead of silently resurrecting key"
        );

        // 3. Disjoint upstream addition still rebases cleanly.
        let upstream_disjoint =
            b"services:\n  web:\n    image: nginx:1\n  cache:\n    image: redis:7\n";
        let rebased = project_yaml(upstream_disjoint, &edit_ops).unwrap();
        let rebased_str = String::from_utf8(rebased).unwrap();
        assert!(rebased_str.contains("image: nginx:2"), "{rebased_str}");
        assert!(rebased_str.contains("image: redis:7"), "{rebased_str}");
    }
}

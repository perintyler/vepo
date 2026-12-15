//! Only standalone Ruby locals have stable identities here. The caller checks
//! exact replay so changes to markup or the set/order of tags fall back.
use std::{collections::BTreeMap, ops::Range};
use vepo_core::{DeltaOp, HashId, OpKind, OpTier};

fn locals(src: &str) -> Option<BTreeMap<String, Range<usize>>> {
    let mut parser = tree_sitter::Parser::new();
    parser
        .set_language(&tree_sitter_ruby::LANGUAGE.into())
        .ok()?;
    let mut out = BTreeMap::new();
    let mut offset = 0;
    while let Some(i) = src[offset..].find("<%") {
        let start = offset + i + 2;
        let end = start + src[start..].find("%>")?;
        offset = end + 2;
        let tag = &src[start..end];
        if tag.starts_with('%') || tag.contains("<%") || tag.ends_with('-') || tag.starts_with('-')
        {
            return None;
        }
        if tag.starts_with('#') {
            continue;
        }
        let expression = tag.starts_with('=');
        let code = tag.strip_prefix('=').unwrap_or(tag);
        let tree = parser.parse(code, None)?;
        let root = tree.root_node();
        if root.has_error() || root.named_child_count() != 1 {
            return None;
        }
        let node = root.named_child(0)?;
        if expression && node.kind() != "assignment" {
            continue;
        }
        if expression || node.kind() != "assignment" {
            return None;
        }
        let left = node.child_by_field_name("left")?;
        if left.kind() != "identifier" {
            return None;
        }
        let name = left.utf8_text(code.as_bytes()).ok()?;
        if out
            .insert(format!("erb:local:{name}"), start..end)
            .is_some()
        {
            return None;
        }
    }
    Some(out)
}

pub(super) fn lift(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base = std::str::from_utf8(base).ok()?;
    let edited = std::str::from_utf8(edited).ok()?;
    let next = locals(edited)?;
    let mut ops = Vec::new();
    for (symbol, range) in locals(base)? {
        let old = &base[range];
        let new = &edited[next.get(&symbol)?.clone()];
        if old != new {
            ops.push(DeltaOp {
                path: path.to_owned(),
                tier: OpTier::Structural,
                key: format!("decl:{symbol}#body"),
                op: OpKind::ReplaceDecl {
                    symbol,
                    base_hash: HashId::from_bytes(old.as_bytes()).short().to_owned(),
                    base_text: Some(old.to_owned()),
                    text: new.to_owned(),
                },
            });
        }
    }
    (!ops.is_empty()).then_some(ops)
}

pub(super) fn project(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    let base = std::str::from_utf8(base).ok()?;
    let mut spans = locals(base)?;
    let mut edits = Vec::new();
    for op in ops {
        let OpKind::ReplaceDecl {
            symbol,
            base_hash,
            base_text: Some(original),
            text,
        } = &op.op
        else {
            return None;
        };
        let span = spans.remove(symbol)?;
        let old = &base[span.clone()];
        if original != old
            || HashId::from_bytes(old.as_bytes()).short() != base_hash.as_str()
            || text.contains("%>")
            || text.contains("<%")
            || !locals(&format!("<%{text}%>"))?.contains_key(symbol)
        {
            return None;
        }
        edits.push((span, text));
    }
    edits.sort_by_key(|(span, _)| std::cmp::Reverse(span.start));
    let mut result = base.to_owned();
    for (span, text) in edits {
        result.replace_range(span, text);
    }
    Some(result.into_bytes())
}

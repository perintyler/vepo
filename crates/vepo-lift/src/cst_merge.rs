use crate::ts_lift::LangKind;
use tree_sitter::{Node, Parser};

/// Lossless, deterministic, commutative 3-way Tree-sitter CST node merge.
///
/// Merges two edited versions (`left`, `right`) of a source file relative to `base`
/// by walking corresponding CST nodes in lockstep:
/// - If only one side changed a subtree (or both made the identical edit), that edit wins.
/// - If both sides changed a node of the same kind with the same child structure (count and
///   kinds), recursively merges each child and every inter-child trivia gap.
/// - Otherwise returns `None` (true conflict — never guesses or silently drops edits).
/// - Verifies that the merged output parses cleanly with Tree-sitter (`!has_error()`).
pub fn try_cst_merge_3way(path: &str, base: &str, left: &str, right: &str) -> Option<String> {
    let lang = LangKind::from_path(path)?;
    let ts_lang = lang.ts_language();

    let mut parser = Parser::new();
    parser.set_language(&ts_lang).ok()?;

    let b_tree = parser.parse(base.as_bytes(), None)?;
    let l_tree = parser.parse(left.as_bytes(), None)?;
    let r_tree = parser.parse(right.as_bytes(), None)?;

    if b_tree.root_node().has_error()
        || l_tree.root_node().has_error()
        || r_tree.root_node().has_error()
    {
        return None;
    }

    let mut out = String::with_capacity(base.len().max(left.len()).max(right.len()));
    merge_node(
        b_tree.root_node(),
        l_tree.root_node(),
        r_tree.root_node(),
        base,
        left,
        right,
        &mut out,
    )?;

    // Verify merged output parses without syntax errors.
    let merged_tree = parser.parse(out.as_bytes(), None)?;
    if merged_tree.root_node().has_error() {
        return None;
    }

    Some(out)
}

fn merge_gap<'a>(b: &'a str, l: &'a str, r: &'a str) -> Option<&'a str> {
    if l == b {
        Some(r)
    } else if r == b || l == r {
        Some(l)
    } else {
        None
    }
}

fn merge_node(
    b: Node<'_>,
    l: Node<'_>,
    r: Node<'_>,
    base: &str,
    left: &str,
    right: &str,
    out: &mut String,
) -> Option<()> {
    let b_text = base.get(b.start_byte()..b.end_byte())?;
    let l_text = left.get(l.start_byte()..l.end_byte())?;
    let r_text = right.get(r.start_byte()..r.end_byte())?;

    if l_text == b_text {
        out.push_str(r_text);
        return Some(());
    }
    if r_text == b_text || l_text == r_text {
        out.push_str(l_text);
        return Some(());
    }

    // Both sides changed this node differently. Only recurse if node kind and child
    // structure (count and every child's kind) match across all three trees.
    if b.kind() != l.kind() || b.kind() != r.kind() {
        return None;
    }
    let count = b.child_count();
    if count == 0 || l.child_count() != count || r.child_count() != count {
        return None;
    }

    let mut b_cursor = b.walk();
    let mut l_cursor = l.walk();
    let mut r_cursor = r.walk();
    let b_children: Vec<Node<'_>> = b.children(&mut b_cursor).collect();
    let l_children: Vec<Node<'_>> = l.children(&mut l_cursor).collect();
    let r_children: Vec<Node<'_>> = r.children(&mut r_cursor).collect();

    for i in 0..count {
        if b_children[i].kind() != l_children[i].kind()
            || b_children[i].kind() != r_children[i].kind()
        {
            return None;
        }
    }

    let mut prev_b = b.start_byte();
    let mut prev_l = l.start_byte();
    let mut prev_r = r.start_byte();

    for i in 0..count {
        let bc = b_children[i];
        let lc = l_children[i];
        let rc = r_children[i];

        let b_gap = base.get(prev_b..bc.start_byte())?;
        let l_gap = left.get(prev_l..lc.start_byte())?;
        let r_gap = right.get(prev_r..rc.start_byte())?;
        out.push_str(merge_gap(b_gap, l_gap, r_gap)?);

        merge_node(bc, lc, rc, base, left, right, out)?;

        prev_b = bc.end_byte();
        prev_l = lc.end_byte();
        prev_r = rc.end_byte();
    }

    let b_tail = base.get(prev_b..b.end_byte())?;
    let l_tail = left.get(prev_l..l.end_byte())?;
    let r_tail = right.get(prev_r..r.end_byte())?;
    out.push_str(merge_gap(b_tail, l_tail, r_tail)?);

    Some(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cst_merge_handles_rename_signature_object_body_and_preserves_conflicts() {
        // 1. Rename function + edit body
        let base = "export function a(){return 1;}\nexport function b(){return 2;}\n";
        let left = "export function alpha(){return 1;}\nexport function b(){return 2;}\n";
        let right = "export function a(){return 3;}\nexport function b(){return 2;}\n";
        let expected = "export function alpha(){return 3;}\nexport function b(){return 2;}\n";
        assert_eq!(
            try_cst_merge_3way("rename.ts", base, left, right).as_deref(),
            Some(expected)
        );
        assert_eq!(
            try_cst_merge_3way("rename.ts", base, right, left).as_deref(),
            Some(expected)
        );

        // 2. Change signature + edit body
        let left_sig = "export function a(x=1){return 1;}\nexport function b(){return 2;}\n";
        let expected_sig = "export function a(x=1){return 3;}\nexport function b(){return 2;}\n";
        assert_eq!(
            try_cst_merge_3way("signature.ts", base, left_sig, right).as_deref(),
            Some(expected_sig)
        );
        assert_eq!(
            try_cst_merge_3way("signature.ts", base, right, left_sig).as_deref(),
            Some(expected_sig)
        );

        // 3. Edit different object properties on same line
        let obj_base = "const o={x:1,y:2};\n";
        let obj_l = "const o={x:3,y:2};\n";
        let obj_r = "const o={x:1,y:4};\n";
        let obj_exp = "const o={x:3,y:4};\n";
        assert_eq!(
            try_cst_merge_3way("object.ts", obj_base, obj_l, obj_r).as_deref(),
            Some(obj_exp)
        );
        assert_eq!(
            try_cst_merge_3way("object.ts", obj_base, obj_r, obj_l).as_deref(),
            Some(obj_exp)
        );

        // 4. Edit separate statements on same line
        let body_base = "function f(){let a=1;let b=2;return a+b;}\n";
        let body_l = "function f(){let a=3;let b=2;return a+b;}\n";
        let body_r = "function f(){let a=1;let b=4;return a+b;}\n";
        let body_exp = "function f(){let a=3;let b=4;return a+b;}\n";
        assert_eq!(
            try_cst_merge_3way("body.ts", body_base, body_l, body_r).as_deref(),
            Some(body_exp)
        );

        // 5. True conflict: edit same expression differently -> None
        let same_l = "export function a(){return 3;}\nexport function b(){return 2;}\n";
        let same_r = "export function a(){return 4;}\nexport function b(){return 2;}\n";
        assert_eq!(try_cst_merge_3way("same.ts", base, same_l, same_r), None);

        // 6. True conflict: delete function vs edit body -> None
        let del_l = "export function b(){return 2;}\n";
        assert_eq!(try_cst_merge_3way("delete.ts", base, del_l, right), None);

        // 7. Python adjacent assignments (e.g. requests/__version__.py)
        let py_base = "__version__ = '2.19.0'\n__build__ = 0x021900\n";
        let py_l = "__version__ = '2.20.0'\n__build__ = 0x021900\n";
        let py_r = "__version__ = '2.19.0'\n__build__ = 0x022000\n";
        let py_exp = "__version__ = '2.20.0'\n__build__ = 0x022000\n";
        assert_eq!(
            try_cst_merge_3way("__version__.py", py_base, py_l, py_r).as_deref(),
            Some(py_exp)
        );
    }
}

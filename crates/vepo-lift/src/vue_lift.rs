use crate::ts_lift::{self, LangKind, SourceLiftOutcome};
use vepo_core::DeltaOp;

const SETUP_KEY_PREFIX: &str = "vue:setup:";
const SCRIPT_KEY_PREFIX: &str = "vue:script:";

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct VueScriptBlock {
    pub tag_start: usize,
    pub content_start: usize,
    pub content_end: usize,
    pub tag_end: usize,
    pub lang: LangKind,
    pub is_setup: bool,
}

fn find_bytes(haystack: &[u8], needle: &[u8]) -> Option<usize> {
    if needle.is_empty() {
        return Some(0);
    }
    haystack.windows(needle.len()).position(|w| w == needle)
}

fn is_tag_name_delim(b: u8) -> bool {
    matches!(b, b' ' | b'\t' | b'\n' | b'\r' | b'\x0c' | b'/' | b'>')
}

fn is_close_tag_delim(b: u8) -> bool {
    matches!(b, b' ' | b'\t' | b'\n' | b'\r' | b'\x0c' | b'>')
}

fn starts_with_tag_ci(src: &[u8], pos: usize, tag: &[u8]) -> bool {
    let end = pos + 1 + tag.len();
    if end >= src.len() || src[pos] != b'<' {
        return false;
    }
    src[pos + 1..end].eq_ignore_ascii_case(tag) && is_tag_name_delim(src[end])
}

fn starts_with_close_tag_ci(src: &[u8], pos: usize, tag: &[u8]) -> bool {
    let end = pos + 2 + tag.len();
    if end >= src.len() || src[pos] != b'<' || src[pos + 1] != b'/' {
        return false;
    }
    src[pos + 2..end].eq_ignore_ascii_case(tag) && is_close_tag_delim(src[end])
}

fn is_html_tag_start(src: &[u8], pos: usize) -> bool {
    if pos + 1 >= src.len() || src[pos] != b'<' {
        return false;
    }
    let next = src[pos + 1];
    if next.is_ascii_alphabetic() {
        return true;
    }
    next == b'/' && pos + 2 < src.len() && src[pos + 2].is_ascii_alphabetic()
}

/// Scan an HTML opening (or generic) tag starting at `tag_open_pos` (`'<'`) to its closing `'>'`,
/// respecting single- and double-quoted attribute values.
/// Returns `(gt_pos, is_self_closing)`.
fn find_tag_end(src: &[u8], tag_open_pos: usize) -> Option<(usize, bool)> {
    let mut i = tag_open_pos + 1;
    let mut quote: Option<u8> = None;
    while i < src.len() {
        let b = src[i];
        if let Some(q) = quote {
            if b == q {
                quote = None;
            }
        } else {
            match b {
                b'"' | b'\'' => quote = Some(b),
                b'>' => {
                    let mut j = i;
                    while j > tag_open_pos + 1 && src[j - 1].is_ascii_whitespace() {
                        j -= 1;
                    }
                    let self_closing = j > tag_open_pos + 1 && src[j - 1] == b'/';
                    return Some((i, self_closing));
                }
                _ => {}
            }
        }
        i += 1;
    }
    None
}

fn find_close_tag_end(src: &[u8], close_tag_pos: usize, tag_len: usize) -> Option<usize> {
    let mut i = close_tag_pos + 2 + tag_len;
    while i < src.len() && src[i].is_ascii_whitespace() {
        i += 1;
    }
    if i < src.len() && src[i] == b'>' {
        Some(i)
    } else {
        None
    }
}

fn parse_script_attrs(attrs: &[u8]) -> (LangKind, bool) {
    let mut lang = LangKind::JavaScript;
    let mut is_setup = false;
    let mut i = 0;

    while i < attrs.len() {
        while i < attrs.len() && (attrs[i].is_ascii_whitespace() || attrs[i] == b'/') {
            i += 1;
        }
        if i >= attrs.len() {
            break;
        }
        let name_start = i;
        while i < attrs.len()
            && !attrs[i].is_ascii_whitespace()
            && !matches!(attrs[i], b'=' | b'/' | b'>')
        {
            i += 1;
        }
        let name = &attrs[name_start..i];
        if name.is_empty() {
            i += 1;
            continue;
        }

        while i < attrs.len() && attrs[i].is_ascii_whitespace() {
            i += 1;
        }

        let value = if i < attrs.len() && attrs[i] == b'=' {
            i += 1;
            while i < attrs.len() && attrs[i].is_ascii_whitespace() {
                i += 1;
            }
            if i < attrs.len() && (attrs[i] == b'"' || attrs[i] == b'\'') {
                let q = attrs[i];
                i += 1;
                let val_start = i;
                while i < attrs.len() && attrs[i] != q {
                    i += 1;
                }
                let val = &attrs[val_start..i];
                if i < attrs.len() {
                    i += 1;
                }
                Some(val)
            } else {
                let val_start = i;
                while i < attrs.len()
                    && !attrs[i].is_ascii_whitespace()
                    && !matches!(attrs[i], b'/' | b'>')
                {
                    i += 1;
                }
                Some(&attrs[val_start..i])
            }
        } else {
            None
        };

        if name.eq_ignore_ascii_case(b"setup") {
            is_setup = true;
        } else if name.eq_ignore_ascii_case(b"lang") {
            if let Some(val) = value {
                if val.eq_ignore_ascii_case(b"ts") {
                    lang = LangKind::TypeScript;
                } else if val.eq_ignore_ascii_case(b"tsx") {
                    lang = LangKind::Tsx;
                } else {
                    lang = LangKind::JavaScript;
                }
            }
        }
    }

    (lang, is_setup)
}

/// Find the closing `</script>` tag starting from `content_start`, skipping JS/TS comments
/// and string/template literals so `</script>` inside comments or strings is never misparsed.
fn find_script_close(src: &[u8], content_start: usize) -> Option<(usize, usize)> {
    let mut i = content_start;
    while i < src.len() {
        let b = src[i];
        if b == b'/' && i + 1 < src.len() {
            if src[i + 1] == b'/' {
                i += 2;
                while i < src.len() && src[i] != b'\n' {
                    i += 1;
                }
                continue;
            } else if src[i + 1] == b'*' {
                i += 2;
                if let Some(rel) = find_bytes(&src[i..], b"*/") {
                    i += rel + 2;
                    continue;
                } else {
                    return None;
                }
            }
        } else if b == b'\'' || b == b'"' {
            // Single-line JS string literal: stops at matching quote or unescaped newline.
            let q = b;
            i += 1;
            while i < src.len() {
                if src[i] == b'\\' {
                    i += 2;
                    continue;
                }
                if src[i] == q {
                    i += 1;
                    break;
                }
                if src[i] == b'\n' {
                    break;
                }
                i += 1;
            }
            continue;
        } else if b == b'`' {
            i += 1;
            while i < src.len() {
                if src[i] == b'\\' {
                    i += 2;
                    continue;
                }
                if src[i] == b'`' {
                    i += 1;
                    break;
                }
                i += 1;
            }
            continue;
        } else if b == b'<' && starts_with_close_tag_ci(src, i, b"script") {
            if let Some(gt_pos) = find_close_tag_end(src, i, 6) {
                return Some((i, gt_pos + 1));
            }
        }
        i += 1;
    }
    None
}

/// Find the closing `</style>` tag starting from `content_start`, skipping CSS comments and strings.
fn find_style_close(src: &[u8], content_start: usize) -> Option<usize> {
    let mut i = content_start;
    while i < src.len() {
        let b = src[i];
        if b == b'/' && i + 1 < src.len() && src[i + 1] == b'*' {
            i += 2;
            if let Some(rel) = find_bytes(&src[i..], b"*/") {
                i += rel + 2;
                continue;
            } else {
                return None;
            }
        } else if b == b'\'' || b == b'"' {
            let q = b;
            i += 1;
            while i < src.len() {
                if src[i] == b'\\' {
                    i += 2;
                    continue;
                }
                if src[i] == q {
                    i += 1;
                    break;
                }
                if src[i] == b'\n' {
                    break;
                }
                i += 1;
            }
            continue;
        } else if b == b'<' && starts_with_close_tag_ci(src, i, b"style") {
            if let Some(gt_pos) = find_close_tag_end(src, i, 5) {
                return Some(gt_pos + 1);
            }
        }
        i += 1;
    }
    None
}

/// Byte-exact top-level Vue SFC scanner that extracts `<script>` and `<script setup>` blocks.
/// Skips HTML comments (`<!-- ... -->`), `<style>` blocks, and tracks `<template>` nesting depth
/// so `<script>` inside `<template>` or HTML comments is never misparsed.
pub fn extract_vue_script_blocks(src: &[u8]) -> Vec<VueScriptBlock> {
    let mut blocks = Vec::new();
    let mut i = 0;
    let mut template_depth: usize = 0;

    while i < src.len() {
        if src[i..].starts_with(b"<!--") {
            if let Some(rel) = find_bytes(&src[i + 4..], b"-->") {
                i = i + 4 + rel + 3;
                continue;
            } else {
                break;
            }
        }

        if src[i] == b'<' {
            if starts_with_close_tag_ci(src, i, b"template") {
                if let Some(gt_pos) = find_close_tag_end(src, i, 8) {
                    template_depth = template_depth.saturating_sub(1);
                    i = gt_pos + 1;
                    continue;
                }
            } else if starts_with_tag_ci(src, i, b"template") {
                if let Some((gt_pos, self_closing)) = find_tag_end(src, i) {
                    if !self_closing {
                        template_depth += 1;
                    }
                    i = gt_pos + 1;
                    continue;
                } else {
                    break;
                }
            } else if template_depth == 0 && starts_with_tag_ci(src, i, b"script") {
                if let Some((gt_pos, self_closing)) = find_tag_end(src, i) {
                    if self_closing {
                        i = gt_pos + 1;
                        continue;
                    }
                    let content_start = gt_pos + 1;
                    let (lang, is_setup) = parse_script_attrs(&src[i + 7..gt_pos]);
                    if let Some((content_end, tag_end)) = find_script_close(src, content_start) {
                        blocks.push(VueScriptBlock {
                            tag_start: i,
                            content_start,
                            content_end,
                            tag_end,
                            lang,
                            is_setup,
                        });
                        i = tag_end;
                        continue;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            } else if template_depth == 0 && starts_with_tag_ci(src, i, b"style") {
                if let Some((gt_pos, self_closing)) = find_tag_end(src, i) {
                    if self_closing {
                        i = gt_pos + 1;
                        continue;
                    }
                    if let Some(tag_end) = find_style_close(src, gt_pos + 1) {
                        i = tag_end;
                        continue;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            } else if is_html_tag_start(src, i) {
                if let Some((gt_pos, _)) = find_tag_end(src, i) {
                    i = gt_pos + 1;
                    continue;
                }
            }
        }

        i += 1;
    }

    blocks
}

fn has_unique_block_kinds(blocks: &[VueScriptBlock]) -> bool {
    let setup_count = blocks.iter().filter(|b| b.is_setup).count();
    let script_count = blocks.iter().filter(|b| !b.is_setup).count();
    setup_count <= 1 && script_count <= 1
}

/// Lift edits inside a single `<script>` or `<script setup>` block of a `.vue` SFC into Tier-1
/// commutative AST `DeltaOp`s. Returns `None` if anything outside the script block changed (e.g.
/// `<template>`, `<style>`, or `<script>` tag attributes), if multiple script blocks changed, or
/// if Tier-1 AST lifting does not round-trip cleanly.
pub fn lift_vue(path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let base_blocks = extract_vue_script_blocks(base);
    let edit_blocks = extract_vue_script_blocks(edited);

    if base_blocks.is_empty()
        || base_blocks.len() != edit_blocks.len()
        || !has_unique_block_kinds(&base_blocks)
    {
        return None;
    }

    // Ensure matching block structure and byte-exact equality for everything outside script bodies.
    let mut b_pos = 0usize;
    let mut e_pos = 0usize;
    let mut changed_idx: Option<usize> = None;

    for (idx, (b, e)) in base_blocks.iter().zip(edit_blocks.iter()).enumerate() {
        if b.is_setup != e.is_setup || b.lang != e.lang {
            return None;
        }
        if base[b_pos..b.content_start] != edited[e_pos..e.content_start] {
            return None;
        }
        if base[b.content_start..b.content_end] != edited[e.content_start..e.content_end] {
            if changed_idx.is_some() {
                // Multiple script blocks changed in a single edit: defer to Tier-2.
                return None;
            }
            changed_idx = Some(idx);
        }
        b_pos = b.content_end;
        e_pos = e.content_end;
    }

    if base[b_pos..] != edited[e_pos..] {
        return None;
    }

    let idx = changed_idx?;
    let b = &base_blocks[idx];
    let e = &edit_blocks[idx];
    let base_slice = &base[b.content_start..b.content_end];
    let edit_slice = &edited[e.content_start..e.content_end];

    match ts_lift::lift_and_verify_source(b.lang, path, base_slice, edit_slice) {
        SourceLiftOutcome::ExactTier1(mut ops) if !ops.is_empty() => {
            let prefix = if b.is_setup {
                SETUP_KEY_PREFIX
            } else {
                SCRIPT_KEY_PREFIX
            };
            for op in &mut ops {
                op.key = format!("{prefix}{}", op.key);
            }
            Some(ops)
        }
        _ => None,
    }
}

/// Replay Tier-1 Vue script `DeltaOp`s onto the matching `<script>` / `<script setup>` block(s)
/// of `base` and splice the projected script bytes back into `base` byte-for-byte.
pub fn project_vue(base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    if ops.is_empty() {
        return Some(base.to_vec());
    }

    let blocks = extract_vue_script_blocks(base);
    if blocks.is_empty() || !has_unique_block_kinds(&blocks) {
        return None;
    }

    let mut setup_ops: Vec<DeltaOp> = Vec::new();
    let mut script_ops: Vec<DeltaOp> = Vec::new();

    for op in ops {
        if let Some(rest) = op.key.strip_prefix(SETUP_KEY_PREFIX) {
            let mut stripped = op.clone();
            stripped.key = rest.to_string();
            setup_ops.push(stripped);
        } else if let Some(rest) = op.key.strip_prefix(SCRIPT_KEY_PREFIX) {
            let mut stripped = op.clone();
            stripped.key = rest.to_string();
            script_ops.push(stripped);
        } else if blocks.len() == 1 {
            if blocks[0].is_setup {
                setup_ops.push(op.clone());
            } else {
                script_ops.push(op.clone());
            }
        } else {
            return None;
        }
    }

    let mut replacements: Vec<(usize, usize, Vec<u8>)> = Vec::new();

    if !setup_ops.is_empty() {
        let block = blocks.iter().find(|b| b.is_setup)?;
        let projected = ts_lift::project_source(
            block.lang,
            &base[block.content_start..block.content_end],
            &setup_ops,
        )?;
        replacements.push((block.content_start, block.content_end, projected));
    }

    if !script_ops.is_empty() {
        let block = blocks.iter().find(|b| !b.is_setup)?;
        let projected = ts_lift::project_source(
            block.lang,
            &base[block.content_start..block.content_end],
            &script_ops,
        )?;
        replacements.push((block.content_start, block.content_end, projected));
    }

    // Splice in descending byte-offset order so earlier offsets stay valid.
    replacements.sort_by(|a, b| b.0.cmp(&a.0));
    let mut out = base.to_vec();
    for (start, end, projected) in replacements {
        out.splice(start..end, projected);
    }

    Some(out)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{lift_file, project_file};
    use tempfile::TempDir;
    use vepo_core::{compose_deltas, BaseRef, CasStore, Delta, OpTier, Provenance};

    fn make_delta(ops: Vec<DeltaOp>, author: &str) -> Delta {
        Delta::new(
            vec![],
            BaseRef {
                repo_root: "/tmp/r".into(),
                git_oid: "abc".into(),
            },
            ops,
            vec![],
            Provenance::new(author, "test"),
        )
    }

    #[test]
    fn extract_script_setup_ts_and_dual_scripts() {
        let sfc = br#"<template>
  <div>
    <template v-if="show">
      <code><script>console.log("fake")</script></code>
    </template>
    <p title="</template><script>evil()</script>">Hello</p>
  </div>
</template>

<!--
<script lang="ts">
const commentedOut = 1;
</script>
-->

<script lang="ts">
export interface Props {
  title: string;
}
</script>

<script setup lang='tsx'>
const count = ref(0);
const tag = "</script>";
</script>

<style scoped>
.x::after { content: "<script>not a script</script>"; }
</style>
"#;

        let blocks = extract_vue_script_blocks(sfc);
        assert_eq!(
            blocks.len(),
            2,
            "expected exactly 2 top-level script blocks"
        );

        assert!(!blocks[0].is_setup);
        assert_eq!(blocks[0].lang, LangKind::TypeScript);
        assert_eq!(
            &sfc[blocks[0].tag_start..blocks[0].tag_end],
            b"<script lang=\"ts\">\nexport interface Props {\n  title: string;\n}\n</script>"
        );
        assert_eq!(
            &sfc[blocks[0].content_start..blocks[0].content_end],
            b"\nexport interface Props {\n  title: string;\n}\n"
        );

        assert!(blocks[1].is_setup);
        assert_eq!(blocks[1].lang, LangKind::Tsx);
        assert_eq!(
            &sfc[blocks[1].content_start..blocks[1].content_end],
            b"\nconst count = ref(0);\nconst tag = \"</script>\";\n"
        );
    }

    #[test]
    fn extract_default_js_and_generic_attr_with_angle_brackets() {
        let sfc = br#"<script setup lang="ts" generic="T extends Record<string, unknown>">
const x = 1;
</script>
<script>
export default { name: 'Demo' };
</script>
"#;
        let blocks = extract_vue_script_blocks(sfc);
        assert_eq!(blocks.len(), 2);
        assert!(blocks[0].is_setup);
        assert_eq!(blocks[0].lang, LangKind::TypeScript);
        assert_eq!(
            &sfc[blocks[0].content_start..blocks[0].content_end],
            b"\nconst x = 1;\n"
        );

        assert!(!blocks[1].is_setup);
        assert_eq!(blocks[1].lang, LangKind::JavaScript);
        assert_eq!(
            &sfc[blocks[1].content_start..blocks[1].content_end],
            b"\nexport default { name: 'Demo' };\n"
        );
    }

    #[test]
    fn parallel_commuting_tier1_edits_inside_script_setup_ts() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = br#"<template>
  <button @click="increment">{{ label }}: {{ count }}</button>
</template>

<script setup lang="ts">
import { ref } from 'vue';

const count = ref(0);
const label = 'Clicks';

function increment(): void {
  count.value += 1;
}

function reset(): void {
  count.value = 0;
}
</script>

<style scoped>
button { color: blue; }
</style>
"#;

        // Agent A edits `label` and `increment`
        let edit_a = br#"<template>
  <button @click="increment">{{ label }}: {{ count }}</button>
</template>

<script setup lang="ts">
import { ref } from 'vue';

const count = ref(0);
const label = 'Total clicks';

function increment(): void {
  count.value += 2;
}

function reset(): void {
  count.value = 0;
}
</script>

<style scoped>
button { color: blue; }
</style>
"#;

        // Agent B edits `reset` and adds a new helper `doubleCount`
        let edit_b = br#"<template>
  <button @click="increment">{{ label }}: {{ count }}</button>
</template>

<script setup lang="ts">
import { ref } from 'vue';

const count = ref(0);
const label = 'Clicks';

function increment(): void {
  count.value += 1;
}

function reset(): void {
  count.value = -1;
}

function doubleCount(): number {
  return count.value * 2;
}
</script>

<style scoped>
button { color: blue; }
</style>
"#;

        let ops_a = lift_file("src/Counter.vue", Some(base), Some(edit_a), false, &cas).unwrap();
        let ops_b = lift_file("src/Counter.vue", Some(base), Some(edit_b), false, &cas).unwrap();

        assert!(
            ops_a.iter().all(|o| o.tier == OpTier::Structural),
            "expected Tier-1 structural ops for edit_a, got {ops_a:?}"
        );
        assert!(
            ops_b.iter().all(|o| o.tier == OpTier::Structural),
            "expected Tier-1 structural ops for edit_b, got {ops_b:?}"
        );

        let da = make_delta(ops_a, "agent-a");
        let db = make_delta(ops_b, "agent-b");

        let ab = compose_deltas(&[&da, &db]);
        let ba = compose_deltas(&[&db, &da]);
        assert!(
            ab.is_clean(),
            "expected commuting Vue script setup edits, got {:?}",
            ab.conflicts
        );
        assert!(ba.is_clean());

        let (proj_ab, _) = project_file("src/Counter.vue", Some(base), false, &ab.ops, &cas)
            .unwrap()
            .unwrap();
        let (proj_ba, _) = project_file("src/Counter.vue", Some(base), false, &ba.ops, &cas)
            .unwrap()
            .unwrap();

        let expected = br#"<template>
  <button @click="increment">{{ label }}: {{ count }}</button>
</template>

<script setup lang="ts">
import { ref } from 'vue';

const count = ref(0);
const label = 'Total clicks';

function increment(): void {
  count.value += 2;
}

function reset(): void {
  count.value = -1;
}

function doubleCount(): number {
  return count.value * 2;
}
</script>

<style scoped>
button { color: blue; }
</style>
"#;

        assert_eq!(proj_ab, expected);
        assert_eq!(proj_ba, expected);
    }

    #[test]
    fn template_and_script_both_changed_falls_back_to_tier2_exact() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = br#"<template>
  <div>Hello</div>
</template>

<script setup lang="ts">
const count = 1;
</script>
"#;
        let edited = br#"<template>
  <div>World</div>
</template>

<script setup lang="ts">
const count = 2;
</script>
"#;

        assert!(
            lift_vue("src/App.vue", base, edited).is_none(),
            "simultaneous template + script edit must return None from lift_vue"
        );

        let ops = lift_file("src/App.vue", Some(base), Some(edited), false, &cas).unwrap();
        assert!(
            ops.iter().all(|o| o.tier == OpTier::Anchored),
            "expected Tier-2 hunk fallback, got {ops:?}"
        );
        let (proj, _) = project_file("src/App.vue", Some(base), false, &ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(proj, edited);
    }

    #[test]
    fn dual_script_and_script_setup_commute_across_blocks() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = br#"<script lang="ts">
export const VERSION = 1;
</script>

<script setup lang="ts">
const count = 10;
</script>

<template>
  <div>{{ count }}</div>
</template>
"#;
        let edit_a = br#"<script lang="ts">
export const VERSION = 2;
</script>

<script setup lang="ts">
const count = 10;
</script>

<template>
  <div>{{ count }}</div>
</template>
"#;
        let edit_b = br#"<script lang="ts">
export const VERSION = 1;
</script>

<script setup lang="ts">
const count = 20;
</script>

<template>
  <div>{{ count }}</div>
</template>
"#;

        let ops_a = lift_file("src/Dual.vue", Some(base), Some(edit_a), false, &cas).unwrap();
        let ops_b = lift_file("src/Dual.vue", Some(base), Some(edit_b), false, &cas).unwrap();
        assert!(ops_a.iter().all(|o| o.tier == OpTier::Structural));
        assert!(ops_b.iter().all(|o| o.tier == OpTier::Structural));

        let da = make_delta(ops_a, "a");
        let db = make_delta(ops_b, "b");
        let comp = compose_deltas(&[&da, &db]);
        assert!(
            comp.is_clean(),
            "expected clean compose: {:?}",
            comp.conflicts
        );

        let (proj, _) = project_file("src/Dual.vue", Some(base), false, &comp.ops, &cas)
            .unwrap()
            .unwrap();
        let expected = br#"<script lang="ts">
export const VERSION = 2;
</script>

<script setup lang="ts">
const count = 20;
</script>

<template>
  <div>{{ count }}</div>
</template>
"#;
        assert_eq!(proj, expected);
    }
}

use std::collections::{BTreeMap, BTreeSet};
use std::rc::Rc;
use tree_sitter::{Language, Node, Parser};
use vepo_core::{DeltaOp, HashId, OpKind, OpTier};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum LangKind {
    TypeScript,
    Tsx,
    JavaScript,
    Rust,
    Python,
    Go,
    Ruby,
    Swift,
}

impl LangKind {
    pub fn from_path(path: &str) -> Option<Self> {
        let ext = path.rsplit('.').next()?.to_ascii_lowercase();
        match ext.as_str() {
            "ts" | "mts" | "cts" => Some(Self::TypeScript),
            "tsx" => Some(Self::Tsx),
            "js" | "mjs" | "cjs" | "jsx" => Some(Self::JavaScript),
            "rs" => Some(Self::Rust),
            "py" => Some(Self::Python),
            "go" => Some(Self::Go),
            "rb" | "rake" | "gemspec" => Some(Self::Ruby),
            "swift" => Some(Self::Swift),
            _ => None,
        }
    }

    pub fn ts_language(self) -> Language {
        match self {
            Self::TypeScript => tree_sitter_typescript::LANGUAGE_TYPESCRIPT.into(),
            Self::Tsx => tree_sitter_typescript::LANGUAGE_TSX.into(),
            Self::JavaScript => tree_sitter_javascript::LANGUAGE.into(),
            Self::Rust => tree_sitter_rust::LANGUAGE.into(),
            Self::Python => tree_sitter_python::LANGUAGE.into(),
            Self::Go => tree_sitter_go::LANGUAGE.into(),
            Self::Ruby => tree_sitter_ruby::LANGUAGE.into(),
            Self::Swift => tree_sitter_swift::LANGUAGE.into(),
        }
    }
}

// Extract top-level declaration spans `(symbol_name -> Span)` using a declarative Tree-sitter
// `.scm` query (`@decl` and `@decl.name` captures). Gated on byte-exact round-trip verification.
pub fn extract_decls_by_query(
    language: &tree_sitter::Language,
    query_scm: &str,
    src: &[u8],
) -> Option<BTreeMap<String, Span>> {
    let mut parser = Parser::new();
    parser.set_language(language).ok()?;
    let tree = parser.parse(src, None)?;
    if tree.root_node().has_error() {
        return None;
    }
    let query = tree_sitter::Query::new(language, query_scm).ok()?;
    let decl_idx = query.capture_index_for_name("decl")?;
    let name_idx = query.capture_index_for_name("decl.name")?;
    let mut cursor = tree_sitter::QueryCursor::new();
    let mut out = BTreeMap::new();
    use tree_sitter::StreamingIterator;
    let mut matches = cursor.matches(&query, tree.root_node(), src);
    while let Some(m) = matches.next() {
        let mut decl_node = None;
        let mut name_node = None;
        for cap in m.captures {
            if cap.index == decl_idx {
                decl_node = Some(cap.node);
            } else if cap.index == name_idx {
                name_node = Some(cap.node);
            }
        }
        if let (Some(dn), Some(nn)) = (decl_node, name_node) {
            if let (Ok(sym), Ok(txt)) = (
                std::str::from_utf8(&src[nn.start_byte()..nn.end_byte()]),
                std::str::from_utf8(&src[dn.start_byte()..dn.end_byte()]),
            ) {
                out.insert(
                    sym.to_string(),
                    Span {
                        start: dn.start_byte(),
                        end: dn.end_byte(),
                        text: txt.to_string(),
                    },
                );
            }
        }
    }
    Some(out)
}

/// Declarative Tree-sitter `.scm` query specification for adding new Tier-1 languages
/// without writing custom AST walkers. Captures `@decl` + `@decl.name`.
#[derive(Debug, Clone, Copy)]
pub struct QueryLangSpec {
    pub name: &'static str,
    pub query_scm: &'static str,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize)]
pub struct Span {
    pub start: usize,
    pub end: usize,
    pub text: String,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize)]
pub struct ExtractedMember {
    pub name: String,
    pub doc: Option<Span>,
    pub body: Span,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize)]
pub struct ExtractedDecl {
    pub symbol: String,
    pub doc: Option<Span>,
    pub body: Span,
    /// Optional header text before the class/impl body block (used to verify header didn't change).
    pub container_header: Option<String>,
    /// Byte offset inside the file where new methods should be inserted (just before closing `}` or at end of Python/Ruby block).
    pub container_insert_byte: Option<usize>,
    /// Extracted methods/members inside a TS/JS/Python/Ruby class/module or Rust `impl` block.
    pub members: BTreeMap<String, ExtractedMember>,
    /// True if all non-comment children of the class/impl body were cleanly mapped to `members`
    /// (or, for Ruby, into `members` + `non_member_skeleton` with no duplicate member names).
    pub members_complete: bool,
    /// For Ruby containers: ordered non-member statements/headers/comments inside the container
    /// (e.g. `include`, `has_many`, `validates`, `private`, nested class/module headers).
    pub non_member_skeleton: Vec<String>,
    /// For Ruby nested containers: maps relative scope prefix (e.g. `""`, `"Invoice"`) to its
    /// `body.end_byte()` insertion offset.
    pub nested_inserts: BTreeMap<String, usize>,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize)]
pub struct ExtractedFile {
    /// Keyed by canonical import key: `import:<module>:<hash_or_symbol>`
    pub imports: BTreeMap<String, (String, Span)>,
    /// Keyed by symbol name (e.g. "mergeBounds")
    pub decls: BTreeMap<String, ExtractedDecl>,
    /// Any top-level non-import, non-declaration, non-attached-comment nodes
    pub others: Vec<Span>,
}

fn is_comment_kind(kind: &str) -> bool {
    matches!(kind, "comment" | "line_comment" | "block_comment")
}

fn is_import_kind(lang: LangKind, kind: &str) -> bool {
    match lang {
        LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript => kind == "import_statement",
        LangKind::Rust => kind == "use_declaration",
        LangKind::Python => matches!(kind, "import_statement" | "import_from_statement"),
        LangKind::Go => kind == "import_declaration",
        LangKind::Ruby => false,
        LangKind::Swift => kind == "import_declaration",
    }
}

fn extract_decl_name(lang: LangKind, node: Node<'_>, src: &[u8]) -> Option<String> {
    let slice = |n: Node<'_>| {
        std::str::from_utf8(&src[n.start_byte()..n.end_byte()])
            .ok()
            .map(str::to_string)
    };

    match lang {
        LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript => {
            if node.kind() == "export_statement" {
                let raw = std::str::from_utf8(&src[node.start_byte()..node.end_byte()]).ok()?;
                if let Some(target) = node.child_by_field_name("declaration") {
                    let named = match target.kind() {
                        "function_declaration"
                        | "class_declaration"
                        | "abstract_class_declaration"
                        | "interface_declaration"
                        | "type_alias_declaration"
                        | "enum_declaration"
                        | "internal_module"
                        | "module" => target.child_by_field_name("name").and_then(slice),
                        "lexical_declaration" | "variable_declaration" => {
                            let mut found = None;
                            let mut cursor = target.walk();
                            for child in target.children(&mut cursor) {
                                if child.kind() == "variable_declarator" {
                                    if let Some(name) = child.child_by_field_name("name") {
                                        found = slice(name);
                                        break;
                                    }
                                }
                            }
                            found
                        }
                        _ => None,
                    };
                    if named.is_some() {
                        return named;
                    }
                    // Anonymous `export default function() {}` or `export default class {}`
                    if raw.starts_with("export default") {
                        return Some("export:default".to_string());
                    }
                    return None;
                }
                // `export default <expr>;`
                if raw.starts_with("export default") {
                    return Some("export:default".to_string());
                }
                // `export * from '...'`, `export * as ns from '...'`, `export { ... } from '...'`
                if let Some(source) = node.child_by_field_name("source") {
                    let src_mod = slice(source)?
                        .trim_matches(|c| c == '"' || c == '\'')
                        .to_string();
                    let trimmed = raw.trim_start();
                    let is_star = {
                        let mut c = node.walk();
                        let res = node
                            .children(&mut c)
                            .any(|ch| ch.kind() == "*" || ch.kind() == "namespace_export");
                        res
                    };
                    if is_star {
                        let mut c = node.walk();
                        if let Some(ns) = node
                            .children(&mut c)
                            .find(|ch| ch.kind() == "namespace_export")
                        {
                            if let Some(ns_txt) = slice(ns) {
                                return Some(format!("export:{ns_txt}:{src_mod}"));
                            }
                        }
                        return Some(format!("export:*:{src_mod}"));
                    }
                    if trimmed.starts_with("export type ") || trimmed.starts_with("export type{") {
                        return Some(format!("export:type-reexport:{src_mod}"));
                    }
                    return Some(format!("export:reexport:{src_mod}"));
                }
                // Local `export { a, b };` or `export type { A };`
                let mut c = node.walk();
                if node.children(&mut c).any(|ch| ch.kind() == "export_clause") {
                    let trimmed = raw.trim_start();
                    if trimmed.starts_with("export type ") || trimmed.starts_with("export type{") {
                        return Some("export:type-clause".to_string());
                    }
                    return Some("export:clause".to_string());
                }
                return None;
            }

            if node.kind() == "ambient_declaration" {
                let mut cursor = node.walk();
                for child in node.named_children(&mut cursor) {
                    if let Some(name) = extract_decl_name(lang, child, src) {
                        return Some(format!("declare:{name}"));
                    }
                    if matches!(
                        child.kind(),
                        "module" | "internal_module" | "function_signature"
                    ) {
                        if let Some(n) = child.child_by_field_name("name").and_then(slice) {
                            return Some(format!("declare:{n}"));
                        }
                    }
                }
                return None;
            }

            if node.kind() == "expression_statement" {
                let mut cursor = node.walk();
                let mut first_child = None;
                for ch in node.named_children(&mut cursor) {
                    if ch.kind() == "call_expression" || ch.kind() == "assignment_expression" {
                        first_child = Some(ch);
                        break;
                    }
                }
                if let Some(assign) = first_child.filter(|c| c.kind() == "assignment_expression") {
                    if let Some(lhs_node) = assign.child_by_field_name("left") {
                        if let Some(lhs) = slice(lhs_node) {
                            if (lhs.starts_with("exports.") || lhs.starts_with("module.exports."))
                                && !lhs.contains('\n')
                            {
                                return Some(format!("cjs:{lhs}"));
                            }
                        }
                    }
                    return None;
                }
                if let Some(call) = first_child.filter(|c| c.kind() == "call_expression") {
                    let func = call.child_by_field_name("function")?;
                    let callee = slice(func)?;
                    let base_callee = callee.split('.').next().unwrap_or("");
                    if matches!(
                        callee.as_str(),
                        "beforeAll" | "afterAll" | "beforeEach" | "afterEach"
                    ) {
                        return Some(format!("test:{callee}"));
                    }
                    if matches!(base_callee, "describe" | "it" | "test") {
                        let args = call.child_by_field_name("arguments")?;
                        let mut ac = args.walk();
                        let first_arg = args.named_children(&mut ac).next()?;
                        let raw_arg = slice(first_arg)?;
                        let title = match first_arg.kind() {
                            "string" => raw_arg.trim_matches(|c| c == '\'' || c == '"').to_string(),
                            "template_string" if !raw_arg.contains("${") => {
                                raw_arg.trim_matches('`').to_string()
                            }
                            _ => return None,
                        };
                        if !title.is_empty() && !title.contains('\n') {
                            return Some(format!("test:{callee}:{title}"));
                        }
                    }
                }
                return None;
            }

            match node.kind() {
                "function_declaration"
                | "class_declaration"
                | "abstract_class_declaration"
                | "interface_declaration"
                | "type_alias_declaration"
                | "enum_declaration"
                | "internal_module"
                | "module" => node.child_by_field_name("name").and_then(slice),
                "lexical_declaration" | "variable_declaration" => {
                    let mut cursor = node.walk();
                    for child in node.children(&mut cursor) {
                        if child.kind() == "variable_declarator" {
                            if let Some(name) = child.child_by_field_name("name") {
                                return slice(name);
                            }
                        }
                    }
                    None
                }
                _ => None,
            }
        }
        LangKind::Rust => match node.kind() {
            "function_item" | "struct_item" | "enum_item" | "trait_item" | "type_item"
            | "const_item" | "static_item" | "mod_item" => {
                node.child_by_field_name("name").and_then(slice)
            }
            "impl_item" => {
                let ty = node.child_by_field_name("type").and_then(slice)?;
                if let Some(tr) = node.child_by_field_name("trait").and_then(slice) {
                    Some(format!("impl:{tr}:for:{ty}"))
                } else {
                    Some(format!("impl:{ty}"))
                }
            }
            _ => None,
        },
        LangKind::Python => {
            let target = if node.kind() == "decorated_definition" {
                node.child_by_field_name("definition")?
            } else {
                node
            };
            match target.kind() {
                "function_definition" | "class_definition" => {
                    target.child_by_field_name("name").and_then(slice)
                }
                _ => None,
            }
        }
        LangKind::Go => match node.kind() {
            "function_declaration" => node.child_by_field_name("name").and_then(slice),
            "method_declaration" => {
                let recv = node
                    .child_by_field_name("receiver")
                    .and_then(slice)
                    .unwrap_or_default();
                let name = node.child_by_field_name("name").and_then(slice)?;
                Some(format!("{recv}.{name}"))
            }
            "type_declaration" => {
                let mut cursor = node.walk();
                for child in node.children(&mut cursor) {
                    if child.kind() == "type_spec" {
                        if let Some(name) = child.child_by_field_name("name") {
                            return slice(name);
                        }
                    }
                }
                None
            }
            _ => None,
        },
        LangKind::Ruby => match node.kind() {
            "assignment" => node
                .child_by_field_name("left")
                .filter(|n| n.kind() == "constant")
                .and_then(slice)
                .map(|n| format!("const:{n}")),
            "method" | "class" | "module" => node.child_by_field_name("name").and_then(slice),
            "singleton_method" => {
                let obj = node
                    .child_by_field_name("object")
                    .and_then(slice)
                    .unwrap_or_else(|| "self".to_string());
                let name = node.child_by_field_name("name").and_then(slice)?;
                Some(format!("{obj}.{name}"))
            }
            _ => None,
        },
        LangKind::Swift => match node.kind() {
            "function_declaration"
            | "class_declaration"
            | "protocol_declaration"
            | "typealias_declaration" => node.child_by_field_name("name").and_then(slice),
            _ => None,
        },
    }
}

fn extract_import_module(lang: LangKind, node: Node<'_>, src: &[u8]) -> String {
    let raw = std::str::from_utf8(&src[node.start_byte()..node.end_byte()]).unwrap_or("");
    match lang {
        LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript => {
            if let Some(s) = node.child_by_field_name("source") {
                if let Ok(t) = std::str::from_utf8(&src[s.start_byte()..s.end_byte()]) {
                    return t.trim_matches(|c| c == '"' || c == '\'').to_string();
                }
            }
            HashId::from_bytes(raw.as_bytes()).short().to_string()
        }
        _ => HashId::from_bytes(raw.as_bytes()).short().to_string(),
    }
}

fn member_scope_prefix(member_name: &str) -> &str {
    member_name.rsplit_once("::").map(|(p, _)| p).unwrap_or("")
}

fn resolve_decl_or_member<'a>(
    extracted: &'a ExtractedFile,
    symbol: &str,
) -> Option<(&'a ExtractedDecl, Option<&'a ExtractedMember>)> {
    if let Some(d) = extracted.decls.get(symbol) {
        return Some((d, None));
    }
    let mut search = symbol;
    while let Some(pos) = search.rfind("::") {
        let container = &symbol[..pos];
        let member = &symbol[pos + 2..];
        if let Some(c) = extracted.decls.get(container) {
            if let Some(m) = c.members.get(member) {
                return Some((c, Some(m)));
            }
        }
        search = container;
    }
    None
}

fn resolve_container_for_add<'a>(
    extracted: &'a ExtractedFile,
    symbol: &'a str,
) -> Option<(&'a str, &'a str, &'a ExtractedDecl)> {
    let mut search = symbol;
    while let Some(pos) = search.rfind("::") {
        let container = &symbol[..pos];
        let member = &symbol[pos + 2..];
        if let Some(c) = extracted.decls.get(container) {
            return Some((container, member, c));
        }
        search = container;
    }
    None
}

fn extract_ruby_body_recursive(
    body: Node<'_>,
    src: &[u8],
    prefix: &str,
    members: &mut BTreeMap<String, ExtractedMember>,
    skeleton: &mut Vec<String>,
    nested_inserts: &mut BTreeMap<String, usize>,
    complete: &mut bool,
) {
    nested_inserts.insert(prefix.to_string(), body.end_byte());
    let mut pending_comments: Vec<(usize, usize)> = Vec::new();

    let flush_comments_to_skeleton = |pending: &mut Vec<(usize, usize)>, skel: &mut Vec<String>| {
        for (cs, ce) in pending.drain(..) {
            if let Ok(t) = std::str::from_utf8(&src[cs..ce]) {
                skel.push(format!("{prefix}@comment:{t}"));
            }
        }
    };

    let mut cursor = body.walk();
    for child in body.children(&mut cursor) {
        let kind = child.kind();
        let s = child.start_byte();
        let e = child.end_byte();

        if kind == ";" {
            continue;
        }

        if is_comment_kind(kind) {
            if let Some(&(_, prev_end)) = pending_comments.last() {
                let newlines = src[prev_end..s].iter().filter(|&&b| b == b'\n').count();
                if newlines > 1 {
                    flush_comments_to_skeleton(&mut pending_comments, skeleton);
                }
            }
            pending_comments.push((s, e));
            continue;
        }

        if matches!(kind, "class" | "module" | "singleton_class") {
            flush_comments_to_skeleton(&mut pending_comments, skeleton);
            let nested_name = match kind {
                "class" | "module" => child
                    .child_by_field_name("name")
                    .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                    .map(str::to_string),
                "singleton_class" => Some("class<<self".to_string()),
                _ => None,
            };
            if let (Some(nname), Some(nested_body)) =
                (nested_name, child.child_by_field_name("body"))
            {
                let sub_prefix = if prefix.is_empty() {
                    nname
                } else {
                    format!("{prefix}::{nname}")
                };
                if let Ok(hdr) = std::str::from_utf8(&src[s..nested_body.start_byte()]) {
                    skeleton.push(format!("{sub_prefix}@hdr:{hdr}"));
                }
                extract_ruby_body_recursive(
                    nested_body,
                    src,
                    &sub_prefix,
                    members,
                    skeleton,
                    nested_inserts,
                    complete,
                );
                if let Ok(tail) = std::str::from_utf8(&src[nested_body.end_byte()..e]) {
                    skeleton.push(format!("{sub_prefix}@tail:{tail}"));
                }
            } else if let Ok(text) = std::str::from_utf8(&src[s..e]) {
                skeleton.push(format!("{prefix}@node:{text}"));
            }
            continue;
        }

        let local_name = match kind {
            "assignment" => child
                .child_by_field_name("left")
                .filter(|n| n.kind() == "constant")
                .and_then(|n| n.utf8_text(src).ok())
                .map(|n| format!("const:{n}")),
            "method" => child
                .child_by_field_name("name")
                .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                .map(str::to_string),
            "singleton_method" => {
                let obj = child
                    .child_by_field_name("object")
                    .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                    .unwrap_or("self");
                child
                    .child_by_field_name("name")
                    .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                    .map(|m| format!("{obj}.{m}"))
            }
            _ => None,
        };

        if let Some(lname) = local_name {
            let qual_name = if prefix.is_empty() {
                lname
            } else {
                format!("{prefix}::{lname}")
            };
            let doc = if let Some(&(first_s, _)) = pending_comments.first() {
                let last_e = pending_comments.last().unwrap().1;
                let newlines = src[last_e..s].iter().filter(|&&b| b == b'\n').count();
                if newlines <= 1 {
                    pending_comments.clear();
                    std::str::from_utf8(&src[first_s..last_e])
                        .ok()
                        .map(|t| Span {
                            start: first_s,
                            end: last_e,
                            text: t.to_string(),
                        })
                } else {
                    flush_comments_to_skeleton(&mut pending_comments, skeleton);
                    None
                }
            } else {
                None
            };

            if members.contains_key(&qual_name) {
                *complete = false;
                continue;
            }
            if let Ok(text) = std::str::from_utf8(&src[s..e]) {
                members.insert(
                    qual_name.clone(),
                    ExtractedMember {
                        name: qual_name,
                        doc,
                        body: Span {
                            start: s,
                            end: e,
                            text: text.to_string(),
                        },
                    },
                );
            }
        } else {
            flush_comments_to_skeleton(&mut pending_comments, skeleton);
            if let Ok(text) = std::str::from_utf8(&src[s..e]) {
                skeleton.push(format!("{prefix}@node:{text}"));
            }
        }
    }

    flush_comments_to_skeleton(&mut pending_comments, skeleton);
}

struct ContainerExtraction {
    header: Option<String>,
    insert_byte: Option<usize>,
    members: BTreeMap<String, ExtractedMember>,
    complete: bool,
    non_member_skeleton: Vec<String>,
    nested_inserts: BTreeMap<String, usize>,
}

fn extract_container_members(lang: LangKind, node: Node<'_>, src: &[u8]) -> ContainerExtraction {
    let empty = || ContainerExtraction {
        header: None,
        insert_byte: None,
        members: BTreeMap::new(),
        complete: false,
        non_member_skeleton: Vec::new(),
        nested_inserts: BTreeMap::new(),
    };

    let target = if matches!(
        lang,
        LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript
    ) && node.kind() == "export_statement"
    {
        match node.child_by_field_name("declaration") {
            Some(d) => d,
            None => return empty(),
        }
    } else {
        node
    };

    let body_node = match (lang, target.kind()) {
        (LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript, "class_declaration") => {
            target.child_by_field_name("body")
        }
        (LangKind::Rust, "impl_item" | "mod_item") => target.child_by_field_name("body"),
        (LangKind::Python, "class_definition") => target.child_by_field_name("body"),
        (LangKind::Ruby, "class" | "module") => target.child_by_field_name("body"),
        (LangKind::Swift, "class_declaration" | "protocol_declaration") => {
            target.child_by_field_name("body")
        }
        _ => None,
    };

    let Some(body) = body_node else {
        return empty();
    };

    let header = std::str::from_utf8(&src[node.start_byte()..body.start_byte()])
        .ok()
        .map(str::to_string);
    let insert_byte = match lang {
        LangKind::Python | LangKind::Ruby => Some(body.end_byte()),
        _ => {
            // Right before the closing `}` of class_body / declaration_list
            if body.end_byte() > body.start_byte() && src[body.end_byte() - 1] == b'}' {
                Some(body.end_byte() - 1)
            } else {
                None
            }
        }
    };

    if lang == LangKind::Ruby {
        let mut members = BTreeMap::new();
        let mut skeleton = Vec::new();
        let mut nested_inserts = BTreeMap::new();
        let mut complete = true;
        extract_ruby_body_recursive(
            body,
            src,
            "",
            &mut members,
            &mut skeleton,
            &mut nested_inserts,
            &mut complete,
        );
        return ContainerExtraction {
            header,
            insert_byte,
            members,
            complete,
            non_member_skeleton: skeleton,
            nested_inserts,
        };
    }

    let mut members = BTreeMap::new();
    let mut pending_comments: Vec<(usize, usize)> = Vec::new();
    let mut pending_attrs: Vec<(usize, usize)> = Vec::new();
    let mut complete = true;

    let mut cursor = body.walk();
    for child in body.children(&mut cursor) {
        let kind = child.kind();
        let s = child.start_byte();
        let e = child.end_byte();

        if matches!(kind, "{" | "}" | ";") {
            continue;
        }
        if lang == LangKind::Rust && kind == "attribute_item" {
            pending_attrs.push((s, e));
            continue;
        }
        if is_comment_kind(kind) {
            if !pending_attrs.is_empty() {
                pending_attrs.clear();
                complete = false;
            }
            if let Some(&(_, prev_end)) = pending_comments.last() {
                let newlines = src[prev_end..s].iter().filter(|&&b| b == b'\n').count();
                if newlines > 1 {
                    pending_comments.clear();
                    complete = false;
                }
            }
            pending_comments.push((s, e));
            continue;
        }

        let member_name = match (lang, kind) {
            (
                LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript,
                "method_definition" | "public_field_definition" | "field_definition",
            ) => child
                .child_by_field_name("name")
                .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                .map(str::to_string),
            (
                LangKind::Rust,
                "function_item" | "const_item" | "type_item" | "struct_item" | "enum_item",
            ) => child
                .child_by_field_name("name")
                .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                .map(str::to_string),
            (LangKind::Python, "function_definition") => child
                .child_by_field_name("name")
                .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                .map(str::to_string),
            (LangKind::Python, "decorated_definition") => child
                .child_by_field_name("definition")
                .and_then(|d| d.child_by_field_name("name"))
                .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                .map(str::to_string),
            (
                LangKind::Swift,
                "function_declaration" | "class_declaration" | "typealias_declaration",
            ) => child
                .child_by_field_name("name")
                .and_then(|n| std::str::from_utf8(&src[n.start_byte()..n.end_byte()]).ok())
                .map(str::to_string),
            _ => None,
        };

        if let Some(name) = member_name {
            let eff_s = pending_attrs.first().map(|&(a_s, _)| a_s).unwrap_or(s);
            pending_attrs.clear();
            let doc = if let Some(&(first_s, _)) = pending_comments.first() {
                let last_e = pending_comments.last().unwrap().1;
                let newlines = src[last_e..eff_s].iter().filter(|&&b| b == b'\n').count();
                if newlines <= 1 {
                    pending_comments.clear();
                    std::str::from_utf8(&src[first_s..last_e])
                        .ok()
                        .map(|t| Span {
                            start: first_s,
                            end: last_e,
                            text: t.to_string(),
                        })
                } else {
                    pending_comments.clear();
                    complete = false;
                    None
                }
            } else {
                None
            };

            if members.contains_key(&name) {
                complete = false;
                continue;
            }
            if let Ok(text) = std::str::from_utf8(&src[eff_s..e]) {
                members.insert(
                    name.clone(),
                    ExtractedMember {
                        name,
                        doc,
                        body: Span {
                            start: eff_s,
                            end: e,
                            text: text.to_string(),
                        },
                    },
                );
            }
        } else {
            pending_comments.clear();
            pending_attrs.clear();
            complete = false;
        }
    }

    if !pending_comments.is_empty() {
        complete = false;
    }

    ContainerExtraction {
        header,
        insert_byte,
        members,
        complete,
        non_member_skeleton: Vec::new(),
        nested_inserts: BTreeMap::new(),
    }
}

fn parse_with_cached_parser(lang: LangKind, src: &[u8]) -> Option<tree_sitter::Tree> {
    parse_with(lang, |p| p.parse(src, None))
}

fn parse_with(
    lang: LangKind,
    parse: impl FnOnce(&mut Parser) -> Option<tree_sitter::Tree>,
) -> Option<tree_sitter::Tree> {
    use std::cell::RefCell;
    thread_local! {
        static PARSERS: RefCell<[(Option<Parser>, bool); 8]> = const {
            RefCell::new([
                (None, false),
                (None, false),
                (None, false),
                (None, false),
                (None, false),
                (None, false),
                (None, false),
                (None, false),
            ])
        };
    }
    let idx = match lang {
        LangKind::TypeScript => 0,
        LangKind::Tsx => 1,
        LangKind::JavaScript => 2,
        LangKind::Rust => 3,
        LangKind::Python => 4,
        LangKind::Go => 5,
        LangKind::Ruby => 6,
        LangKind::Swift => 7,
    };
    PARSERS.with(|cell| {
        let mut slots = cell.borrow_mut();
        if slots[idx].0.is_none() {
            let mut p = Parser::new();
            p.set_language(&lang.ts_language()).ok()?;
            slots[idx] = (Some(p), true);
        }
        parse(slots[idx].0.as_mut()?)
    })
}

pub fn extract_file(lang: LangKind, src: &[u8]) -> Option<ExtractedFile> {
    let tree = parse_with_cached_parser(lang, src)?;
    extract_root(lang, src, tree.root_node())
}

fn extract_root(lang: LangKind, src: &[u8], root: Node<'_>) -> Option<ExtractedFile> {
    if root.has_error() {
        return None;
    }

    let mut imports = BTreeMap::new();
    let mut decls = BTreeMap::new();
    let mut others = Vec::new();

    // Buffer contiguous leading comments (`#doc`) and Rust `#[...]` attributes (`attribute_item`).
    let mut pending_comments: Vec<(usize, usize)> = Vec::new();
    let mut pending_attrs: Vec<(usize, usize)> = Vec::new();

    let flush_comments = |pending: &mut Vec<(usize, usize)>, others: &mut Vec<Span>| {
        for (s, e) in pending.drain(..) {
            if let Ok(text) = std::str::from_utf8(&src[s..e]) {
                others.push(Span {
                    start: s,
                    end: e,
                    text: text.to_string(),
                });
            }
        }
    };

    // Pre-scan top-level declaration names so duplicate names (e.g. TS overloads or
    // repeated `beforeEach`/`describe` titles) are safely routed to `others` instead of
    // aborting Tier-1 extraction for the whole file.
    let mut name_counts: BTreeMap<String, usize> = BTreeMap::new();
    {
        let mut scan_cursor = root.walk();
        for child in root.children(&mut scan_cursor) {
            if let Some(sym) = extract_decl_name(lang, child, src) {
                *name_counts.entry(sym).or_insert(0) += 1;
            }
        }
    }

    let mut cursor = root.walk();
    for child in root.children(&mut cursor) {
        let kind = child.kind();
        let s = child.start_byte();
        let e = child.end_byte();

        if lang == LangKind::Rust && kind == "attribute_item" {
            pending_attrs.push((s, e));
            continue;
        }

        if is_comment_kind(kind) {
            if !pending_attrs.is_empty() {
                flush_comments(&mut pending_attrs, &mut others);
            }
            // Check if separated by a blank line from previous pending comment
            if let Some(&(_, prev_end)) = pending_comments.last() {
                let between = &src[prev_end..s];
                let newlines = between.iter().filter(|&&b| b == b'\n').count();
                if newlines > 1 {
                    flush_comments(&mut pending_comments, &mut others);
                }
            }
            pending_comments.push((s, e));
            continue;
        }

        if is_import_kind(lang, kind) {
            flush_comments(&mut pending_comments, &mut others);
            flush_comments(&mut pending_attrs, &mut others);
            let text = std::str::from_utf8(&src[s..e]).ok()?.to_string();
            let module = extract_import_module(lang, child, src);
            let h = HashId::from_bytes(text.as_bytes());
            let key = format!("import:{module}:{}", h.short());
            imports.insert(
                key,
                (
                    module,
                    Span {
                        start: s,
                        end: e,
                        text,
                    },
                ),
            );
            continue;
        }

        if let Some(symbol) = extract_decl_name(lang, child, src) {
            if name_counts.get(&symbol).copied().unwrap_or(0) == 1 {
                let eff_s = pending_attrs.first().map(|&(a_s, _)| a_s).unwrap_or(s);
                pending_attrs.clear();
                // Bind pending comments if contiguous (<= 1 newline before declaration / attributes)
                let doc = if let Some(&(first_s, _)) = pending_comments.first() {
                    let last_e = pending_comments.last().unwrap().1;
                    let between = &src[last_e..eff_s];
                    let newlines = between.iter().filter(|&&b| b == b'\n').count();
                    if newlines <= 1 {
                        pending_comments.clear();
                        let text = std::str::from_utf8(&src[first_s..last_e]).ok()?.to_string();
                        Some(Span {
                            start: first_s,
                            end: last_e,
                            text,
                        })
                    } else {
                        flush_comments(&mut pending_comments, &mut others);
                        None
                    }
                } else {
                    None
                };

                let text = std::str::from_utf8(&src[eff_s..e]).ok()?.to_string();
                let container = extract_container_members(lang, child, src);
                decls.insert(
                    symbol.clone(),
                    ExtractedDecl {
                        symbol,
                        doc,
                        body: Span {
                            start: eff_s,
                            end: e,
                            text,
                        },
                        container_header: container.header,
                        container_insert_byte: container.insert_byte,
                        members: container.members,
                        members_complete: container.complete,
                        non_member_skeleton: container.non_member_skeleton,
                        nested_inserts: container.nested_inserts,
                    },
                );
                continue;
            }
        }

        flush_comments(&mut pending_comments, &mut others);
        if let Ok(text) = std::str::from_utf8(&src[s..e]) {
            others.push(Span {
                start: s,
                end: e,
                text: text.to_string(),
            });
        }
    }

    flush_comments(&mut pending_comments, &mut others);

    Some(ExtractedFile {
        imports,
        decls,
        others,
    })
}

#[derive(Debug, Clone)]
struct JsNamedImportInfo {
    is_type_only: bool,
    quote: char,
    specs: Vec<(String, String)>,
    semi: &'static str,
    multiline: bool,
    indent: String,
    trailing_comma: bool,
    space_in_braces: bool,
}

fn render_js_named_import(
    module: &str,
    info: &JsNamedImportInfo,
    specs: &[(String, String)],
    is_existing: bool,
) -> String {
    let all_type = !specs.is_empty() && specs.iter().all(|(_, t)| t.starts_with("type "));
    let use_import_type = if is_existing {
        info.is_type_only && all_type
    } else {
        all_type
    };
    let type_kw = if use_import_type { "type " } else { "" };
    let rendered_specs: Vec<&str> = specs
        .iter()
        .map(|(_, t)| {
            if use_import_type {
                t.strip_prefix("type ").unwrap_or(t).trim()
            } else {
                t.as_str()
            }
        })
        .collect();

    if info.multiline {
        let mut out = format!("import {type_kw}{{\n");
        for (idx, sp) in rendered_specs.iter().enumerate() {
            out.push_str(&info.indent);
            out.push_str(sp);
            if idx + 1 < rendered_specs.len() || info.trailing_comma {
                out.push(',');
            }
            out.push('\n');
        }
        out.push_str(&format!(
            "}} from {quote}{module}{quote}{semi}",
            quote = info.quote,
            semi = info.semi
        ));
        out
    } else {
        let joined = rendered_specs.join(", ");
        let trail = if info.trailing_comma && !rendered_specs.is_empty() {
            ","
        } else {
            ""
        };
        let (lp, rp) = if info.space_in_braces {
            (" ", " ")
        } else {
            ("", "")
        };
        format!(
            "import {type_kw}{{{lp}{joined}{trail}{rp}}} from {quote}{module}{quote}{semi}",
            quote = info.quote,
            semi = info.semi
        )
    }
}

fn parse_js_named_import(text: &str) -> Option<JsNamedImportInfo> {
    let trimmed = text.trim();
    let rest = trimmed.strip_prefix("import ")?.trim_start();
    let (is_type_only, after_type) = if let Some(r) = rest.strip_prefix("type ") {
        (true, r.trim_start())
    } else {
        (false, rest)
    };
    if !after_type.starts_with('{') {
        return None;
    }
    let close_brace = after_type.find('}')?;
    let inner = &after_type[1..close_brace];
    // Preserve inline comments inside import braces by falling back to whole-statement import
    if inner.contains("//") || inner.contains("/*") {
        return None;
    }
    let after_brace = after_type[(close_brace + 1)..].trim_start();
    let after_from = after_brace.strip_prefix("from")?.trim_start();
    let quote = after_from.chars().next()?;
    if quote != '\'' && quote != '"' {
        return None;
    }
    let semi = if trimmed.ends_with(';') { ";" } else { "" };
    let multiline = inner.contains('\n');
    let indent = if multiline {
        inner
            .lines()
            .skip(1)
            .find(|l| !l.trim().is_empty())
            .map(|l| {
                let ws_len = l.len() - l.trim_start().len();
                l[..ws_len].to_string()
            })
            .unwrap_or_else(|| "  ".to_string())
    } else {
        String::new()
    };
    let trailing_comma = inner.trim_end().ends_with(',');
    let space_in_braces = if multiline {
        true
    } else {
        inner.starts_with(' ') || inner.ends_with(' ')
    };

    let mut specs = Vec::new();
    for part in inner.split(',') {
        let item = part.trim();
        if item.is_empty() {
            continue;
        }
        let (spec_is_type, body) = if let Some(b) = item.strip_prefix("type ") {
            (true, b.trim())
        } else {
            (is_type_only, item)
        };
        let local = if let Some((_, alias)) = body.split_once(" as ") {
            alias.trim().to_string()
        } else {
            body.trim().to_string()
        };
        if local.is_empty() {
            return None;
        }
        let norm_text = if spec_is_type {
            format!("type {body}")
        } else {
            body.to_string()
        };
        specs.push((local, norm_text));
    }
    Some(JsNamedImportInfo {
        is_type_only,
        quote,
        specs,
        semi,
        multiline,
        indent,
        trailing_comma,
        space_in_braces,
    })
}

/// Extract the `<module>` segment from a canonical import key `import:<module>:<hash>`.
fn module_from_import_key(key: &str) -> Option<&str> {
    let rest = key.strip_prefix("import:")?;
    let (module, _) = rest.rsplit_once(':')?;
    if module.is_empty() {
        None
    } else {
        Some(module)
    }
}

/// Outcome of single-pass Tier-1 tree-sitter lifting + base-CST round-trip verification.
pub enum SourceLiftOutcome {
    /// Pure Tier-1 structural ops, already verified byte-exact against `edited`.
    ExactTier1(Vec<DeltaOp>),
    /// Partial Tier-1 ops + intermediate projected bytes (when unattached `others` also changed),
    /// ready for hybrid Tier-1 + Tier-2 hunk lifting without re-parsing `base`.
    PartialTier1 {
        ops: Vec<DeltaOp>,
        mid_bytes: Vec<u8>,
    },
    /// Both `base` and `edited` parsed cleanly, but no Tier-1 ops matched or verified exact.
    ValidSyntaxNoTier1,
    /// Either `base` or `edited` had a syntax error.
    SyntaxError { base_valid: bool, edit_valid: bool },
}

/// Lift differences between `base` and `edited` source files into Tier-1 commutative structural ops.
/// Returns `None` if syntax errors exist or unattached top-level statements changed (caller falls back to Tier 2/3).
pub fn lift_source(lang: LangKind, path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let b = extract_file(lang, base)?;
    let e = extract_file(lang, edited)?;
    lift_source_from_extracted(lang, path, &b, &e, edited, false)
}

/// Lift Tier-1 structural ops for changed imports and declarations even when unattached `others`
/// (e.g. file-header comments) also changed, enabling hybrid Tier-1 + Tier-2 projection.
pub fn lift_source_partial(
    lang: LangKind,
    path: &str,
    base: &[u8],
    edited: &[u8],
) -> Option<Vec<DeltaOp>> {
    let b = extract_file(lang, base)?;
    let e = extract_file(lang, edited)?;
    lift_source_from_extracted(lang, path, &b, &e, edited, true)
}

/// Parse `base` and `edited` at most once each, lift Tier-1 ops, and verify byte-exact
/// round-trip projection by reusing the already-extracted `base` CST (avoiding a 3rd parse).
pub fn lift_and_verify_source(
    lang: LangKind,
    path: &str,
    base: &[u8],
    edited: &[u8],
) -> SourceLiftOutcome {
    lift_and_verify_source_cached(lang, path, base, edited, None)
}

/// Like [`lift_and_verify_source`], with an optional on-disk cache of extracted base files.
///
/// With a cached base extraction, an edit confined to the inside of one top-level declaration
/// re-parses only that declaration's text instead of the whole edited file (see
/// [`extract_edited_single_decl`]). Ops are built and verified byte-exact exactly as on the full
/// path, and anything the fast path cannot vouch for falls back to a full parse.
pub fn lift_and_verify_source_cached(
    lang: LangKind,
    path: &str,
    base: &[u8],
    edited: &[u8],
    cache_dir: Option<&std::path::Path>,
) -> SourceLiftOutcome {
    // On a cold append the base parse is already paid for. Keep its tree
    // only until we have parsed the edited file, never in the disk cache.
    let mut append_tree = None;
    let mut extract = || {
        let tree = parse_with_cached_parser(lang, base)?;
        let b = extract_root(lang, base, tree.root_node())?;
        if edited.len() > base.len()
            && edited.starts_with(base)
            && tree.root_node().end_byte() == base.len()
        {
            append_tree = Some(tree);
        }
        Some(b)
    };
    let b = match cache_dir {
        Some(dir) => load_or_extract_base(lang, base, dir, extract),
        None => extract().map(Rc::new),
    };
    if cache_dir.is_some() && append_tree.is_none() {
        if let Some(b) = &b {
            if let Some(e) = extract_edited_single_decl(lang, base, edited, b) {
                let fast = lift_from_extracted_pair(lang, path, base, edited, b, &e);
                if matches!(fast, SourceLiftOutcome::ExactTier1(_)) {
                    return fast;
                }
            }
        }
    }
    let e = append_tree
        .and_then(|mut tree| {
            let start = tree.root_node().end_position();
            let mut end = start;
            // Tree-sitter columns count bytes. Only LF advances the row.
            for &byte in &edited[base.len()..] {
                if byte == b'\n' {
                    end.row += 1;
                    end.column = 0;
                } else {
                    end.column += 1;
                }
            }
            tree.edit(&tree_sitter::InputEdit {
                start_byte: base.len(),
                old_end_byte: base.len(),
                new_end_byte: edited.len(),
                start_position: start,
                old_end_position: start,
                new_end_position: end,
            });
            let parsed = parse_with(lang, |parser| parser.parse(edited, Some(&tree)))?;
            extract_root(lang, edited, parsed.root_node())
        })
        .or_else(|| extract_file(lang, edited));
    let (base_valid, edit_valid) = (b.is_some(), e.is_some());
    let (Some(b), Some(e)) = (b, e) else {
        return SourceLiftOutcome::SyntaxError {
            base_valid,
            edit_valid,
        };
    };
    lift_from_extracted_pair(lang, path, base, edited, &b, &e)
}

fn lift_from_extracted_pair(
    lang: LangKind,
    path: &str,
    base: &[u8],
    edited: &[u8],
    b: &ExtractedFile,
    e: &ExtractedFile,
) -> SourceLiftOutcome {
    if let Some(ops) = lift_source_from_extracted(lang, path, b, e, edited, false) {
        if !ops.is_empty()
            && project_source_with_base(lang, base, b, &ops).as_deref() == Some(edited)
        {
            return SourceLiftOutcome::ExactTier1(ops);
        }
    }

    if let Some(t1_ops) = lift_source_from_extracted(lang, path, b, e, edited, true) {
        if !t1_ops.is_empty() {
            if let Some(mid_bytes) = project_source_with_base(lang, base, b, &t1_ops) {
                if mid_bytes == edited {
                    return SourceLiftOutcome::ExactTier1(t1_ops);
                }
                return SourceLiftOutcome::PartialTier1 {
                    ops: t1_ops,
                    mid_bytes,
                };
            }
        }
    }

    SourceLiftOutcome::ValidSyntaxNoTier1
}

const EXTRACT_CACHE_VERSION: &str = "x1";

fn lang_tag(lang: LangKind) -> &'static str {
    match lang {
        LangKind::TypeScript => "ts",
        LangKind::Tsx => "tsx",
        LangKind::JavaScript => "js",
        LangKind::Rust => "rs",
        LangKind::Python => "py",
        LangKind::Go => "go",
        LangKind::Ruby => "rb-constants-v2",
        LangKind::Swift => "swift",
    }
}

// Each extraction owns spans, symbols, and maps as well as the source key.
// Bound aggregate source independently of entry count and skip oversized bases.
const VARIANT_CACHE_BYTES: usize = 256 * 1024;
const VARIANT_CACHE_FILES: usize = 4;

struct CachedBase {
    lang: LangKind,
    source: Box<[u8]>,
    file: Rc<ExtractedFile>,
}

enum BaseCache {
    Disk,
    Local(Vec<CachedBase>),
}

thread_local! {
    static BASE_CACHE: std::cell::RefCell<BaseCache> = const { std::cell::RefCell::new(BaseCache::Disk) };
}

/// During retained variant preparation, share the first fitting base
/// extractions on this thread. Nested batches get their own independent cache.
pub fn with_variant_cache<T>(run: impl FnOnce() -> T) -> T {
    struct Restore(BaseCache);
    impl Drop for Restore {
        fn drop(&mut self) {
            BASE_CACHE.replace(std::mem::replace(&mut self.0, BaseCache::Disk));
        }
    }
    let _restore = Restore(BASE_CACHE.replace(BaseCache::Local(Vec::new())));
    run()
}

/// Extract `base`, reusing a cached extraction keyed by (extractor version, language, content).
fn load_or_extract_base(
    lang: LangKind,
    base: &[u8],
    dir: &std::path::Path,
    extract: impl FnOnce() -> Option<ExtractedFile>,
) -> Option<Rc<ExtractedFile>> {
    // Keep the first fitting bases for the whole batch. Cycling over one
    // more file than fits should use disk for that file, not reparse them all.
    let fits = |entries: &[CachedBase]| {
        entries.len() < VARIANT_CACHE_FILES
            && base.len()
                <= VARIANT_CACHE_BYTES - entries.iter().map(|e| e.source.len()).sum::<usize>()
    };
    let matches = |entry: &CachedBase| entry.lang == lang && entry.source.as_ref() == base;
    let local = BASE_CACHE.with_borrow(|cache| {
        let BaseCache::Local(entries) = cache else {
            return None;
        };
        if let Some(entry) = entries.iter().find(|e| matches(e)) {
            return Some(Some(Rc::clone(&entry.file)));
        }
        fits(entries).then_some(None)
    });
    if let Some(hit) = local {
        return hit.or_else(|| {
            let file = Rc::new(extract()?);
            BASE_CACHE.with_borrow_mut(|cache| {
                let BaseCache::Local(entries) = cache else {
                    return;
                };
                // A reentrant extraction may have populated the cache.
                if fits(entries) && !entries.iter().any(matches) {
                    entries.push(CachedBase {
                        lang,
                        source: base.into(),
                        file: Rc::clone(&file),
                    });
                }
            });
            Some(file)
        });
    }
    let mut h = blake3::Hasher::new();
    h.update(EXTRACT_CACHE_VERSION.as_bytes());
    h.update(lang_tag(lang).as_bytes());
    h.update(base);
    let key = h.finalize().to_hex();
    let file = dir.join(&key[..32]);
    if let Ok(raw) = std::fs::read(&file) {
        if let Ok(b) = serde_json::from_slice::<ExtractedFile>(&raw) {
            return Some(Rc::new(b));
        }
    }
    let b = extract()?;
    // Only write into an existing store (`.vepo/`); never create one as a side effect.
    if dir.parent().is_some_and(|p| p.is_dir()) && std::fs::create_dir_all(dir).is_ok() {
        if let Ok(raw) = serde_json::to_vec(&b) {
            let tmp = dir.join(format!("{}.{}.tmp", &key[..32], std::process::id()));
            if std::fs::write(&tmp, raw).is_ok() {
                let _ = std::fs::rename(&tmp, &file);
            }
        }
    }
    Some(Rc::new(b))
}

fn shift_span(s: &mut Span, delta: isize) {
    s.start = (s.start as isize + delta) as usize;
    s.end = (s.end as isize + delta) as usize;
}

fn shift_decl(d: &mut ExtractedDecl, delta: isize) {
    if let Some(doc) = d.doc.as_mut() {
        shift_span(doc, delta);
    }
    shift_span(&mut d.body, delta);
    if let Some(ib) = d.container_insert_byte.as_mut() {
        *ib = (*ib as isize + delta) as usize;
    }
    for m in d.members.values_mut() {
        if let Some(doc) = m.doc.as_mut() {
            shift_span(doc, delta);
        }
        shift_span(&mut m.body, delta);
    }
    for v in d.nested_inserts.values_mut() {
        *v = (*v as isize + delta) as usize;
    }
}

/// Build the extraction of `edited` from the extraction of `base` when the edit lies strictly
/// inside one top-level declaration body: re-extract only that declaration's new text (a small
/// parse) and shift every later span. Returns `None` whenever that shape does not hold, so the
/// caller parses `edited` in full.
pub fn extract_edited_single_decl(
    lang: LangKind,
    base: &[u8],
    edited: &[u8],
    b: &ExtractedFile,
) -> Option<ExtractedFile> {
    if base == edited {
        return None;
    }
    let p = base.iter().zip(edited).take_while(|(x, y)| x == y).count();
    let max_s = base.len().min(edited.len()) - p;
    let s = base[p..]
        .iter()
        .rev()
        .zip(edited[p..].iter().rev())
        .take(max_s)
        .take_while(|(x, y)| x == y)
        .count();
    let base_change_end = base.len() - s;
    let delta = edited.len() as isize - base.len() as isize;

    let (sym, decl) = b
        .decls
        .iter()
        .find(|(_, d)| d.body.start < p && base_change_end < d.body.end)?;
    // The change must not touch the declaration's attached doc comment, and no other extracted
    // declaration may overlap this one (its spans would go stale).
    if decl.doc.as_ref().is_some_and(|doc| p < doc.end) {
        return None;
    }
    if b.decls
        .iter()
        .any(|(k, d)| k != sym && d.body.end > decl.body.start && d.body.start < decl.body.end)
    {
        return None;
    }
    let new_end = (decl.body.end as isize + delta) as usize;
    let snippet = edited.get(decl.body.start..new_end)?;
    let ex = extract_file(lang, snippet)?;
    if !ex.imports.is_empty() || !ex.others.is_empty() || ex.decls.len() != 1 {
        return None;
    }
    let (snip_sym, mut snip_decl) = ex.decls.into_iter().next()?;
    if snip_sym != *sym
        || snip_decl.doc.is_some()
        || snip_decl.body.start != 0
        || snip_decl.body.end != snippet.len()
    {
        return None;
    }
    shift_decl(&mut snip_decl, decl.body.start as isize);
    snip_decl.doc = decl.doc.clone();

    let after = decl.body.end;
    let mut e = b.clone();
    for (_, span) in e.imports.values_mut() {
        if span.start >= after {
            shift_span(span, delta);
        }
    }
    for span in e.others.iter_mut() {
        if span.start >= after {
            shift_span(span, delta);
        }
    }
    for (k, d) in e.decls.iter_mut() {
        if k != sym && d.body.start >= after {
            shift_decl(d, delta);
        }
    }
    e.decls.insert(sym.clone(), snip_decl);
    Some(e)
}

fn lift_source_from_extracted(
    lang: LangKind,
    path: &str,
    b: &ExtractedFile,
    e: &ExtractedFile,
    edited: &[u8],
    allow_others_change: bool,
) -> Option<Vec<DeltaOp>> {
    // If unattached top-level statements changed, bail out for pure Tier-1 (hybrid mode handles them via Tier-2).
    if !allow_others_change {
        let b_oth: Vec<&str> = b.others.iter().map(|s| s.text.as_str()).collect();
        let e_oth: Vec<&str> = e.others.iter().map(|s| s.text.as_str()).collect();
        if b_oth != e_oth {
            return None;
        }
    }

    let mut ops = Vec::new();

    // 1. Imports (per-specifier commutative lifting for JS/TS named imports; statement-level otherwise)
    let is_js_ts = matches!(
        lang,
        LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript
    );
    let mut b_named_by_mod: BTreeMap<String, Vec<(&String, &Span)>> = BTreeMap::new();
    let mut e_named_by_mod: BTreeMap<String, Vec<(&String, &Span)>> = BTreeMap::new();
    if is_js_ts {
        for (k, (m, sp)) in &b.imports {
            if parse_js_named_import(&sp.text).is_some() {
                b_named_by_mod.entry(m.clone()).or_default().push((k, sp));
            }
        }
        for (k, (m, sp)) in &e.imports {
            if parse_js_named_import(&sp.text).is_some() {
                e_named_by_mod.entry(m.clone()).or_default().push((k, sp));
            }
        }
    }

    // Sort edited imports by source byte offset for accurate anchoring and source-order preservation.
    let mut e_imports_sorted: Vec<(&String, &String, &Span)> =
        e.imports.iter().map(|(k, (m, sp))| (k, m, sp)).collect();
    e_imports_sorted.sort_by_key(|(_, _, sp)| sp.start);

    let base_import_key_for = |k: &str, m: &str| -> Option<String> {
        if b.imports.contains_key(k) {
            return Some(k.to_string());
        }
        if is_js_ts {
            if let Some(v) = b_named_by_mod.get(m) {
                if v.len() == 1 {
                    return Some(v[0].0.clone());
                }
            }
        }
        None
    };

    let compute_import_anchor = |span_start: usize| -> (Option<String>, Option<usize>) {
        // Chain consecutive new imports via `prev_any` so compose's alphabetical op sorting
        // never scrambles the relative order of multiple imports added by the same Delta.
        let prev_any = e_imports_sorted
            .iter()
            .rfind(|(_, _, sp)| sp.end <= span_start);
        let prev_any_end = prev_any.map(|(_, _, sp)| sp.end);
        let anchor = match prev_any {
            Some((ok, om, _)) => Some(base_import_key_for(ok, om).unwrap_or_else(|| (*ok).clone())),
            None if !b.imports.is_empty() => Some(String::new()),
            None => None,
        };
        (anchor, prev_any_end)
    };

    let default_quote = b
        .imports
        .values()
        .find_map(|(_, sp)| parse_js_named_import(&sp.text).map(|info| info.quote))
        .unwrap_or('\'');

    let mut handled_import_keys: BTreeSet<String> = BTreeSet::new();
    if is_js_ts {
        let all_mods: BTreeSet<String> = b_named_by_mod
            .keys()
            .chain(e_named_by_mod.keys())
            .cloned()
            .collect();
        for module in all_mods {
            let b_list = b_named_by_mod.get(&module);
            let e_list = e_named_by_mod.get(&module);
            if b_list.map(|v| v.len()).unwrap_or(0) <= 1
                && e_list.map(|v| v.len()).unwrap_or(0) <= 1
            {
                // For brand-new JS/TS named imports, only use per-specifier ops when the statement
                // matches standard single-line rendering (no blank-line prefix, no multiline, standard quote/semi).
                // Otherwise let whole-statement AddImport handle it for 100% byte-exact round-trip.
                if b_list.is_none() {
                    if let Some(v) = e_list {
                        if let Some((_, sp)) = v.first() {
                            if let Some(info) = parse_js_named_import(&sp.text) {
                                let (_, prev_any_end) = compute_import_anchor(sp.start);
                                let has_blank_gap = prev_any_end
                                    .and_then(|pe| edited.get(pe..sp.start))
                                    .map(|g| g.iter().filter(|&&c| c == b'\n').count() > 1)
                                    .unwrap_or(false);
                                let standard_single_line = !info.multiline
                                    && !info.trailing_comma
                                    && info.space_in_braces
                                    && info.semi == ";"
                                    && info.quote == default_quote
                                    && !has_blank_gap
                                    && (!info.is_type_only
                                        || info.specs.iter().all(|(_, t)| t.starts_with("type ")));
                                if !standard_single_line {
                                    continue;
                                }
                            }
                        }
                    }
                }

                let mut b_specs: BTreeMap<String, String> = BTreeMap::new();
                let mut e_specs: BTreeMap<String, String> = BTreeMap::new();
                let mut e_specs_ordered: Vec<(String, String)> = Vec::new();
                let mut e_stmt_anchor: Option<String> = None;

                if let Some(v) = b_list {
                    if let Some((k, sp)) = v.first() {
                        handled_import_keys.insert((*k).clone());
                        if let Some(info) = parse_js_named_import(&sp.text) {
                            for (loc, txt) in info.specs {
                                b_specs.insert(loc, txt);
                            }
                        }
                    }
                }
                if let Some(v) = e_list {
                    if let Some((k, sp)) = v.first() {
                        handled_import_keys.insert((*k).clone());
                        if b_list.is_none() {
                            e_stmt_anchor = compute_import_anchor(sp.start).0;
                        }
                        if let Some(info) = parse_js_named_import(&sp.text) {
                            for (loc, txt) in info.specs {
                                e_specs.insert(loc.clone(), txt.clone());
                                e_specs_ordered.push((loc, txt));
                            }
                        }
                    }
                }
                for (idx, (loc, txt)) in e_specs_ordered.iter().enumerate() {
                    if b_specs.get(loc) != Some(txt) {
                        let after_import = if b_list.is_some() {
                            // Preceding base specifier in this import statement (or Some("") if before first)
                            let prev_base_spec = e_specs_ordered[..idx]
                                .iter()
                                .rev()
                                .find(|(prev_loc, _)| b_specs.contains_key(prev_loc))
                                .map(|(prev_loc, _)| prev_loc.clone());
                            match prev_base_spec {
                                Some(p) => Some(p),
                                None if !b_specs.is_empty() => Some(String::new()),
                                None => None,
                            }
                        } else {
                            e_stmt_anchor.clone()
                        };
                        ops.push(DeltaOp {
                            path: path.to_string(),
                            tier: OpTier::Structural,
                            key: format!("import:{module}::{loc}"),
                            op: OpKind::AddImport {
                                module: module.clone(),
                                symbol: Some(loc.clone()),
                                text: txt.clone(),
                                after_import,
                            },
                        });
                    }
                }
                for (loc, txt) in &b_specs {
                    if !e_specs.contains_key(loc) {
                        ops.push(DeltaOp {
                            path: path.to_string(),
                            tier: OpTier::Structural,
                            key: format!("import:{module}::{loc}"),
                            op: OpKind::RemoveImport {
                                module: module.clone(),
                                symbol: Some(loc.clone()),
                                base_hash: Some(
                                    HashId::from_bytes(txt.as_bytes()).short().to_string(),
                                ),
                            },
                        });
                    }
                }
            }
        }
    }

    // Whole-statement import additions in exact `edited` source order with `after_import` anchoring
    for (k, module, span) in &e_imports_sorted {
        if !handled_import_keys.contains(*k) && !b.imports.contains_key(*k) {
            let (after_import, prev_any_end) = compute_import_anchor(span.start);
            let text = if let Some(pe) = prev_any_end {
                let gap = edited.get(pe..span.start).unwrap_or(b"\n");
                if gap.iter().all(|&c| c == b'\n' || c == b'\r')
                    && gap.iter().filter(|&&c| c == b'\n').count() > 1
                {
                    format!("{}{}", String::from_utf8_lossy(gap), span.text)
                } else {
                    span.text.clone()
                }
            } else {
                span.text.clone()
            };
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: (*k).clone(),
                op: OpKind::AddImport {
                    module: (*module).clone(),
                    symbol: None,
                    text,
                    after_import,
                },
            });
        }
    }
    for (k, (module, span)) in &b.imports {
        if !handled_import_keys.contains(k) && !e.imports.contains_key(k) {
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: k.clone(),
                op: OpKind::RemoveImport {
                    module: module.clone(),
                    symbol: None,
                    base_hash: Some(HashId::from_bytes(span.text.as_bytes()).short().to_string()),
                },
            });
        }
    }

    // 2. Declarations (symbol-keyed, with separate `#doc` and `#body` keys!)
    // Collect newly added declarations and sort by `edited` source offset so consecutive
    // new decls sharing the same `after_symbol` anchor preserve their exact source order.
    let mut new_decl_entries: Vec<(&String, &ExtractedDecl)> = e
        .decls
        .iter()
        .filter(|(sym, _)| !b.decls.contains_key(*sym))
        .collect();
    new_decl_entries.sort_by_key(|(_, edecl)| edecl.body.start);

    for (sym, edecl) in new_decl_entries {
        let decl_start = edecl
            .doc
            .as_ref()
            .map(|d| d.start)
            .unwrap_or(edecl.body.start);
        let prev_any_decl = e
            .decls
            .iter()
            .filter(|(other_sym, other_decl)| {
                *other_sym != sym && other_decl.body.end <= decl_start
            })
            .max_by_key(|(_, other_decl)| other_decl.body.end);
        // Chain consecutive new declarations via `prev_any_decl` so that compose's
        // alphabetical op sorting never scrambles the relative order of multiple
        // declarations added by the same Delta.
        let after_symbol = match prev_any_decl {
            Some((other_sym, _)) => Some(other_sym.clone()),
            None if !b.decls.is_empty() => Some(String::new()),
            None => None,
        };
        let raw_full = match &edecl.doc {
            Some(d) => format!("{}\n{}", d.text.trim_end_matches('\n'), edecl.body.text),
            None => edecl.body.text.clone(),
        };
        let full = if let Some((_, prev_decl)) = prev_any_decl {
            let gap = edited
                .get(prev_decl.body.end..decl_start)
                .unwrap_or(b"\n\n");
            if !gap.is_empty() && gap.iter().all(|&c| c == b'\n' || c == b'\r') {
                format!("{}{}", String::from_utf8_lossy(gap), raw_full)
            } else {
                raw_full
            }
        } else {
            raw_full
        };
        ops.push(DeltaOp {
            path: path.to_string(),
            tier: OpTier::Structural,
            key: format!("decl:{sym}#body"),
            op: OpKind::AddDecl {
                symbol: sym.clone(),
                text: full,
                after_symbol,
            },
        });
    }

    for (sym, edecl) in &e.decls {
        if let Some(bdecl) = b.decls.get(sym) {
            // Docstring / leading comment diff (commutes with body!)
            let b_doc = bdecl.doc.as_ref().map(|d| d.text.as_str());
            let e_doc = edecl.doc.as_ref().map(|d| d.text.as_str());
            if b_doc != e_doc {
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("decl:{sym}#doc"),
                    op: OpKind::ReplaceDoc {
                        symbol: sym.clone(),
                        base_hash: b_doc
                            .map(|t| HashId::from_bytes(t.as_bytes()).short().to_string()),
                        text: e_doc.unwrap_or("").to_string(),
                    },
                });
            }
            // Body diff: try member-level lifting for classes / Rust impl blocks / Ruby modules first!
            if bdecl.body.text != edecl.body.text {
                if bdecl.members_complete
                    && edecl.members_complete
                    && bdecl.container_header.is_some()
                    && bdecl.container_header == edecl.container_header
                    && bdecl.non_member_skeleton == edecl.non_member_skeleton
                    && (!bdecl.members.is_empty() || !edecl.members.is_empty())
                {
                    let mut member_ops = Vec::new();
                    let mut new_member_entries: Vec<(&String, &ExtractedMember)> = edecl
                        .members
                        .iter()
                        .filter(|(mname, _)| !bdecl.members.contains_key(*mname))
                        .collect();
                    new_member_entries.sort_by_key(|(_, em)| em.body.start);

                    for (mname, em) in new_member_entries {
                        let qual = format!("{sym}::{mname}");
                        if lang == LangKind::Ruby {
                            let m_start = em.doc.as_ref().map(|d| d.start).unwrap_or(em.body.start);
                            let raw_full = std::str::from_utf8(&edited[m_start..em.body.end])
                                .unwrap_or(&em.body.text)
                                .to_string();
                            let scope = member_scope_prefix(mname);
                            let prev_sibling = edecl
                                .members
                                .iter()
                                .filter(|(other_m, other_em)| {
                                    *other_m != mname
                                        && member_scope_prefix(other_m) == scope
                                        && other_em.body.end <= m_start
                                })
                                .max_by_key(|(_, other_em)| other_em.body.end);
                            let (after_symbol, full) = if let Some((prev_m, prev_em)) = prev_sibling
                            {
                                let gap = edited.get(prev_em.body.end..m_start).unwrap_or(b"");
                                if !gap.is_empty() && gap.iter().all(|b| b.is_ascii_whitespace()) {
                                    (
                                        Some(format!("{sym}::{prev_m}")),
                                        format!("{}{}", String::from_utf8_lossy(gap), raw_full),
                                    )
                                } else {
                                    let mut ws_start = m_start;
                                    while ws_start > 0 && edited[ws_start - 1].is_ascii_whitespace()
                                    {
                                        ws_start -= 1;
                                    }
                                    let gap = &edited[ws_start..m_start];
                                    (
                                        None,
                                        format!("{}{}", String::from_utf8_lossy(gap), raw_full),
                                    )
                                }
                            } else {
                                let mut ws_start = m_start;
                                while ws_start > 0 && edited[ws_start - 1].is_ascii_whitespace() {
                                    ws_start -= 1;
                                }
                                let gap = &edited[ws_start..m_start];
                                (
                                    None,
                                    format!("{}{}", String::from_utf8_lossy(gap), raw_full),
                                )
                            };
                            member_ops.push(DeltaOp {
                                path: path.to_string(),
                                tier: OpTier::Structural,
                                key: format!("decl:{qual}#body"),
                                op: OpKind::AddDecl {
                                    symbol: qual,
                                    text: full,
                                    after_symbol,
                                },
                            });
                        } else {
                            let full = match &em.doc {
                                Some(d) => {
                                    format!("{}\n  {}", d.text.trim_end_matches('\n'), em.body.text)
                                }
                                None => em.body.text.clone(),
                            };
                            member_ops.push(DeltaOp {
                                path: path.to_string(),
                                tier: OpTier::Structural,
                                key: format!("decl:{qual}#body"),
                                op: OpKind::AddDecl {
                                    symbol: qual,
                                    text: full,
                                    after_symbol: None,
                                },
                            });
                        }
                    }

                    for (mname, em) in &edecl.members {
                        let qual = format!("{sym}::{mname}");
                        if let Some(bm) = bdecl.members.get(mname) {
                            let b_mdoc = bm.doc.as_ref().map(|d| d.text.as_str());
                            let e_mdoc = em.doc.as_ref().map(|d| d.text.as_str());
                            if b_mdoc != e_mdoc {
                                member_ops.push(DeltaOp {
                                    path: path.to_string(),
                                    tier: OpTier::Structural,
                                    key: format!("decl:{qual}#doc"),
                                    op: OpKind::ReplaceDoc {
                                        symbol: qual.clone(),
                                        base_hash: b_mdoc.map(|t| {
                                            HashId::from_bytes(t.as_bytes()).short().to_string()
                                        }),
                                        text: e_mdoc.unwrap_or("").to_string(),
                                    },
                                });
                            }
                            if bm.body.text != em.body.text {
                                member_ops.push(DeltaOp {
                                    path: path.to_string(),
                                    tier: OpTier::Structural,
                                    key: format!("decl:{qual}#body"),
                                    op: OpKind::ReplaceDecl {
                                        symbol: qual,
                                        base_hash: HashId::from_bytes(bm.body.text.as_bytes())
                                            .short()
                                            .to_string(),
                                        text: em.body.text.clone(),
                                        base_text: Some(bm.body.text.clone()),
                                    },
                                });
                            }
                        }
                    }
                    for (mname, bm) in &bdecl.members {
                        if !edecl.members.contains_key(mname) {
                            let qual = format!("{sym}::{mname}");
                            member_ops.push(DeltaOp {
                                path: path.to_string(),
                                tier: OpTier::Structural,
                                key: format!("decl:{qual}#body"),
                                op: OpKind::RemoveDecl {
                                    symbol: qual,
                                    base_hash: HashId::from_bytes(bm.body.text.as_bytes())
                                        .short()
                                        .to_string(),
                                },
                            });
                        }
                    }
                    if !member_ops.is_empty() {
                        ops.extend(member_ops);
                        continue;
                    }
                }

                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("decl:{sym}#body"),
                    op: OpKind::ReplaceDecl {
                        symbol: sym.clone(),
                        base_hash: HashId::from_bytes(bdecl.body.text.as_bytes())
                            .short()
                            .to_string(),
                        text: edecl.body.text.clone(),
                        base_text: Some(bdecl.body.text.clone()),
                    },
                });
            }
        }
    }

    for (sym, bdecl) in &b.decls {
        if !e.decls.contains_key(sym) {
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: format!("decl:{sym}#body"),
                op: OpKind::RemoveDecl {
                    symbol: sym.clone(),
                    base_hash: HashId::from_bytes(bdecl.body.text.as_bytes())
                        .short()
                        .to_string(),
                },
            });
        }
    }

    Some(ops)
}

/// Replay Tier-1 structural ops onto `base` bytes (works even when `base` has drifted!).
pub fn project_source(lang: LangKind, base: &[u8], ops: &[DeltaOp]) -> Option<Vec<u8>> {
    project_source_cached(lang, base, ops, None)
}

/// [`project_source`] with an optional on-disk cache of extracted base files.
pub fn project_source_cached(
    lang: LangKind,
    base: &[u8],
    ops: &[DeltaOp],
    cache_dir: Option<&std::path::Path>,
) -> Option<Vec<u8>> {
    let extracted = match cache_dir {
        Some(dir) => load_or_extract_base(lang, base, dir, || extract_file(lang, base))?,
        None => Rc::new(extract_file(lang, base)?),
    };
    project_source_with_base(lang, base, &extracted, ops)
}

/// Replay Tier-1 structural ops onto `base` bytes reusing an already-extracted `base` CST.
pub fn project_source_with_base(
    lang: LangKind,
    base: &[u8],
    extracted: &ExtractedFile,
    ops: &[DeltaOp],
) -> Option<Vec<u8>> {
    // Collect byte-range edits (start, end, replacement) to apply in reverse byte order.
    let mut edits: Vec<(usize, usize, Vec<u8>)> = Vec::new();
    let mut new_imports: Vec<(Option<String>, String)> = Vec::new();
    let mut spec_adds_by_mod: BTreeMap<String, Vec<(String, String, Option<String>)>> =
        BTreeMap::new();
    let mut spec_removes_by_mod: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    let mut new_decls: Vec<(Option<String>, String)> = Vec::new();
    // Member additions: (full_symbol, container_symbol, member_name, after_symbol, text)
    let mut new_members: Vec<(String, String, String, Option<String>, String)> = Vec::new();
    let mut removed_top_decls: BTreeSet<String> = BTreeSet::new();
    for op in ops {
        if let OpKind::RemoveDecl { symbol, .. } = &op.op {
            if extracted.decls.contains_key(symbol) {
                removed_top_decls.insert(symbol.clone());
            }
        }
    }

    for op in ops {
        match &op.op {
            OpKind::ReplaceDecl {
                symbol,
                base_hash,
                text,
                ..
            } => {
                let (d, m_opt) = resolve_decl_or_member(extracted, symbol)?;
                let body = match m_opt {
                    Some(m) => &m.body,
                    None => &d.body,
                };
                let actual_hash = HashId::from_bytes(body.text.as_bytes());
                if actual_hash.short() != base_hash.as_str() {
                    return None;
                }
                edits.push((body.start, body.end, text.as_bytes().to_vec()));
            }
            OpKind::ReplaceDoc {
                symbol,
                base_hash,
                text,
            } => {
                let (d, m_opt) = resolve_decl_or_member(extracted, symbol)?;
                let (doc_opt, body_start) = match m_opt {
                    Some(m) => (&m.doc, m.body.start),
                    None => (&d.doc, d.body.start),
                };
                let actual_doc_hash = doc_opt
                    .as_ref()
                    .map(|doc| HashId::from_bytes(doc.text.as_bytes()).short().to_string());
                if &actual_doc_hash != base_hash {
                    return None;
                }
                if let Some(doc) = doc_opt {
                    if text.is_empty() {
                        edits.push((doc.start, body_start, Vec::new()));
                    } else {
                        edits.push((doc.start, doc.end, text.as_bytes().to_vec()));
                    }
                } else if !text.is_empty() {
                    let mut rep = text.as_bytes().to_vec();
                    rep.push(b'\n');
                    // Preserve leading horizontal indentation of `body_start`'s line for indented members
                    let mut line_start = body_start;
                    while line_start > 0 && base[line_start - 1] != b'\n' {
                        line_start -= 1;
                    }
                    if base[line_start..body_start]
                        .iter()
                        .all(|&b| b == b' ' || b == b'\t')
                    {
                        rep.extend_from_slice(&base[line_start..body_start]);
                    }
                    edits.push((body_start, body_start, rep));
                }
            }
            OpKind::RemoveDecl { symbol, base_hash } => {
                let (d, m_opt) = resolve_decl_or_member(extracted, symbol)?;
                if let Some(m) = m_opt {
                    let actual_hash = HashId::from_bytes(m.body.text.as_bytes());
                    if actual_hash.short() != base_hash.as_str() {
                        return None;
                    }
                    let mut start = m.doc.as_ref().map(|x| x.start).unwrap_or(m.body.start);
                    let mut end = m.body.end;
                    if base.get(end) == Some(&b'\n') {
                        end += 1;
                    }
                    if lang == LangKind::Ruby {
                        let mut line_start = start;
                        while line_start > 0 && base[line_start - 1] != b'\n' {
                            line_start -= 1;
                        }
                        if base[line_start..start]
                            .iter()
                            .all(|&b| b == b' ' || b == b'\t')
                        {
                            start = line_start;
                        }
                        if base.get(end) == Some(&b'\n') {
                            end += 1;
                        } else if start >= 2 && base[start - 1] == b'\n' && base[start - 2] == b'\n'
                        {
                            start -= 1;
                        }
                    }
                    edits.push((start, end, Vec::new()));
                } else {
                    let actual_hash = HashId::from_bytes(d.body.text.as_bytes());
                    if actual_hash.short() != base_hash.as_str() {
                        return None;
                    }
                    let mut start = d.doc.as_ref().map(|x| x.start).unwrap_or(d.body.start);
                    let mut end = d.body.end;
                    if base.get(end) == Some(&b'\n') {
                        end += 1;
                        // Consume blank separator line after removed declaration when not the only decl
                        if extracted.decls.len() > 1 && base.get(end) == Some(&b'\n') {
                            end += 1;
                        }
                    }
                    // If removing the trailing declaration at EOF, consume one orphan leading blank line
                    // only when the immediately preceding declaration is not also being removed.
                    if extracted.decls.len() > 1
                        && base[end..].iter().all(|b| b.is_ascii_whitespace())
                        && start >= 2
                        && base[start - 1] == b'\n'
                        && base[start - 2] == b'\n'
                    {
                        let prev_removed = extracted
                            .decls
                            .iter()
                            .filter(|(s, od)| *s != symbol && od.body.end <= start)
                            .max_by_key(|(_, od)| od.body.end)
                            .map(|(s, _)| removed_top_decls.contains(s))
                            .unwrap_or(false);
                        if !prev_removed {
                            start -= 1;
                        }
                    }
                    edits.push((start, end, Vec::new()));
                }
            }
            OpKind::RemoveImport { module, symbol, .. } => {
                if let Some(loc) = symbol {
                    spec_removes_by_mod
                        .entry(module.clone())
                        .or_default()
                        .insert(loc.clone());
                } else if let Some((_, span)) = extracted.imports.get(&op.key) {
                    let mut end = span.end;
                    if base.get(end) == Some(&b'\n') {
                        end += 1;
                    }
                    edits.push((span.start, end, Vec::new()));
                }
            }
            OpKind::AddImport {
                module,
                symbol,
                text,
                after_import,
            } => {
                if let Some(loc) = symbol {
                    spec_adds_by_mod.entry(module.clone()).or_default().push((
                        loc.clone(),
                        text.clone(),
                        after_import.clone(),
                    ));
                } else {
                    new_imports.push((after_import.clone(), text.clone()));
                }
            }
            OpKind::AddDecl {
                symbol,
                text,
                after_symbol,
            } => {
                if let Some((container, member, c)) = resolve_container_for_add(extracted, symbol) {
                    if c.members.contains_key(member) {
                        return None;
                    }
                    new_members.push((
                        symbol.clone(),
                        container.to_string(),
                        member.to_string(),
                        after_symbol.clone(),
                        text.clone(),
                    ));
                } else {
                    if extracted.decls.contains_key(symbol) {
                        return None;
                    }
                    new_decls.push((after_symbol.clone(), text.clone()));
                }
            }
            _ => {}
        }
    }

    // Project per-specifier JS/TS import additions & removals onto existing or new named import statements.
    let touched_spec_mods: BTreeSet<String> = spec_adds_by_mod
        .keys()
        .chain(spec_removes_by_mod.keys())
        .cloned()
        .collect();
    for module in touched_spec_mods {
        let existing = extracted
            .imports
            .values()
            .find(|(m, sp)| m == &module && parse_js_named_import(&sp.text).is_some());
        let (info, mut specs) = if let Some((_, sp)) = existing {
            let parsed = parse_js_named_import(&sp.text)?;
            let s = parsed.specs.clone();
            (parsed, s)
        } else {
            let default_q = extracted
                .imports
                .values()
                .find_map(|(_, sp)| parse_js_named_import(&sp.text).map(|i| i.quote))
                .unwrap_or('\'');
            (
                JsNamedImportInfo {
                    is_type_only: false,
                    quote: default_q,
                    specs: Vec::new(),
                    semi: ";",
                    multiline: false,
                    indent: String::new(),
                    trailing_comma: false,
                    space_in_braces: true,
                },
                Vec::new(),
            )
        };
        if let Some(rems) = spec_removes_by_mod.get(&module) {
            specs.retain(|(loc, _)| !rems.contains(loc));
        }
        let mut new_mod_anchor: Option<String> = None;
        if let Some(adds) = spec_adds_by_mod.get(&module) {
            if existing.is_none() {
                new_mod_anchor = adds.iter().find_map(|(_, _, a)| a.clone());
            }
            // Track insertion offset per anchor so consecutive new specs sharing the same anchor stay in order
            let mut anchor_counts: BTreeMap<String, usize> = BTreeMap::new();
            for (loc, txt, after_spec) in adds {
                if let Some(slot) = specs.iter_mut().find(|(l, _)| l == loc) {
                    slot.1 = txt.clone();
                } else if existing.is_some() {
                    match after_spec.as_deref() {
                        Some("") => {
                            let cnt = anchor_counts.entry(String::new()).or_insert(0);
                            let idx = (*cnt).min(specs.len());
                            specs.insert(idx, (loc.clone(), txt.clone()));
                            *cnt += 1;
                        }
                        Some(prev_loc) => {
                            if let Some(pos) = specs.iter().position(|(l, _)| l == prev_loc) {
                                let cnt = anchor_counts.entry(prev_loc.to_string()).or_insert(0);
                                let idx = (pos + 1 + *cnt).min(specs.len());
                                specs.insert(idx, (loc.clone(), txt.clone()));
                                *cnt += 1;
                            } else {
                                specs.push((loc.clone(), txt.clone()));
                            }
                        }
                        None => {
                            specs.push((loc.clone(), txt.clone()));
                        }
                    }
                } else {
                    specs.push((loc.clone(), txt.clone()));
                }
            }
        }
        if let Some((_, sp)) = existing {
            if specs.is_empty() {
                let mut end = sp.end;
                if base.get(end) == Some(&b'\n') {
                    end += 1;
                }
                edits.push((sp.start, end, Vec::new()));
            } else {
                let rendered = render_js_named_import(&module, &info, &specs, true);
                edits.push((sp.start, sp.end, rendered.into_bytes()));
            }
        } else if !specs.is_empty() {
            new_imports.push((
                new_mod_anchor,
                render_js_named_import(&module, &info, &specs, false),
            ));
        }
    }

    // Queue member additions (anchored sibling insertions in topological order, or container end).
    if !new_members.is_empty() {
        let new_sym_set: BTreeSet<&str> = new_members.iter().map(|(s, ..)| s.as_str()).collect();
        let mut children_by_anchor: BTreeMap<&str, Vec<usize>> = BTreeMap::new();
        let mut root_inserts: Vec<(usize, usize, bool)> = Vec::new(); // (ins_pos, idx, exact_raw)

        for (idx, (_sym, container, member, after_symbol, text)) in new_members.iter().enumerate() {
            if let Some(anchor) = after_symbol.as_deref() {
                if let Some((_, Some(prev_m))) = resolve_decl_or_member(extracted, anchor) {
                    root_inserts.push((prev_m.body.end, idx, true));
                    continue;
                }
                if new_sym_set.contains(anchor) {
                    children_by_anchor.entry(anchor).or_default().push(idx);
                    continue;
                }
            }
            let c = extracted.decls.get(container)?;
            let ins_pos = if lang == LangKind::Ruby {
                c.nested_inserts
                    .get(member_scope_prefix(member))
                    .copied()
                    .or(c.container_insert_byte)?
            } else {
                c.container_insert_byte?
            };
            let exact_raw =
                lang == LangKind::Ruby && (text.starts_with('\n') || text.starts_with('\r'));
            root_inserts.push((ins_pos, idx, exact_raw));
        }

        let indent = if matches!(lang, LangKind::Python) {
            "    "
        } else {
            "  "
        };

        let mut inserts_by_pos: BTreeMap<usize, String> = BTreeMap::new();
        for (ins_pos, root_idx, exact_raw) in root_inserts {
            let block = inserts_by_pos.entry(ins_pos).or_default();
            let mut stack = vec![(root_idx, exact_raw)];
            while let Some((cur_idx, cur_exact)) = stack.pop() {
                let (cur_sym, _, _, _, cur_text) = &new_members[cur_idx];
                if cur_exact {
                    block.push_str(cur_text);
                } else {
                    block.push('\n');
                    if !cur_text.starts_with(' ') && !cur_text.starts_with('\t') {
                        block.push_str(indent);
                    }
                    block.push_str(cur_text);
                    block.push('\n');
                }
                if let Some(kids) = children_by_anchor.get(cur_sym.as_str()) {
                    for &k in kids.iter().rev() {
                        stack.push((k, true));
                    }
                }
            }
        }

        for (ins_pos, block) in inserts_by_pos {
            edits.push((ins_pos, ins_pos, block.into_bytes()));
        }
    }

    // Sort descending by start offset, and FAIL CLOSED if any two byte ranges overlap!
    edits.sort_by(|a, b| b.0.cmp(&a.0).then_with(|| b.1.cmp(&a.1)));
    for pair in edits.windows(2) {
        let (hi_s, _hi_e, _) = &pair[0];
        let (_lo_s, lo_e, _) = &pair[1];
        if lo_e > hi_s {
            return None;
        }
    }
    let mut out = base.to_vec();
    for (s, e, rep) in edits {
        out.splice(s..e, rep);
    }

    // Insert new imports at their anchored `after_import` position (preserving source order within each anchor).
    if !new_imports.is_empty() {
        // Group consecutive/same-anchor imports while preserving order of first appearance.
        let mut group_order: Vec<Option<String>> = Vec::new();
        let mut groups: BTreeMap<Option<String>, Vec<String>> = BTreeMap::new();
        for (anchor, imp) in new_imports {
            if !groups.contains_key(&anchor) {
                group_order.push(anchor.clone());
            }
            groups.entry(anchor).or_default().push(imp);
        }

        // Insert anchored imports in topological order so chained new imports preserve
        // exact source order regardless of alphabetical op sorting in compose().
        let mut pending = group_order;
        loop {
            let mut progress = false;
            let mut deferred: Vec<Option<String>> = Vec::new();
            for anchor in pending {
                let ex_now = extract_file(lang, &out);
                let mut inserted = false;
                match anchor.as_deref() {
                    Some("") => {
                        let imps = groups.remove(&anchor).unwrap_or_default();
                        let ins_pos = ex_now
                            .as_ref()
                            .and_then(|ex| ex.imports.values().map(|(_, sp)| sp.start).min())
                            .unwrap_or(0);
                        let mut block = String::new();
                        for imp in &imps {
                            block.push_str(imp.trim_start_matches(['\n', '\r']));
                            block.push('\n');
                        }
                        out.splice(ins_pos..ins_pos, block.into_bytes());
                        inserted = true;
                    }
                    Some(key) => {
                        let anchor_end = ex_now.as_ref().and_then(|ex| {
                            ex.imports.get(key).map(|(_, sp)| sp.end).or_else(|| {
                                let target_mod = module_from_import_key(key)?;
                                ex.imports
                                    .values()
                                    .find(|(m, _)| m == target_mod)
                                    .map(|(_, sp)| sp.end)
                            })
                        });
                        if let Some(ins_pos) = anchor_end {
                            let imps = groups.remove(&anchor).unwrap_or_default();
                            let mut block = String::new();
                            for imp in &imps {
                                if ins_pos > 0 {
                                    if imp.starts_with('\n') || imp.starts_with('\r') {
                                        block.push_str(imp);
                                    } else {
                                        block.push('\n');
                                        block.push_str(imp);
                                    }
                                } else {
                                    block.push_str(imp.trim_start_matches(['\n', '\r']));
                                    block.push('\n');
                                }
                            }
                            out.splice(ins_pos..ins_pos, block.into_bytes());
                            inserted = true;
                        }
                    }
                    None => {}
                }
                if inserted {
                    progress = true;
                } else {
                    deferred.push(anchor);
                }
            }
            pending = deferred;
            if !progress || pending.is_empty() {
                break;
            }
        }
        // Fallback for unanchored (`None`) or removed-anchor imports: insert after last existing import.
        for anchor in pending {
            let imps = groups.remove(&anchor).unwrap_or_default();
            if imps.is_empty() {
                continue;
            }
            let ex_now = extract_file(lang, &out);
            let ins_pos = ex_now
                .as_ref()
                .and_then(|ex| ex.imports.values().map(|(_, sp)| sp.end).max())
                .unwrap_or(0);
            let mut block = String::new();
            for imp in &imps {
                if ins_pos > 0 {
                    if imp.starts_with('\n') || imp.starts_with('\r') {
                        block.push_str(imp);
                    } else {
                        block.push('\n');
                        block.push_str(imp);
                    }
                } else {
                    block.push_str(imp.trim_start_matches(['\n', '\r']));
                    block.push('\n');
                }
            }
            if ins_pos == 0 && !out.is_empty() && !out.starts_with(b"\n") {
                block.push('\n');
            }
            out.splice(ins_pos..ins_pos, block.into_bytes());
        }
    }

    // Insert new declarations at their anchored sibling position (`after_symbol`),
    // grouping by anchor so consecutive new declarations preserve their exact source order!
    if !new_decls.is_empty() {
        let mut group_order: Vec<Option<String>> = Vec::new();
        let mut groups: BTreeMap<Option<String>, Vec<String>> = BTreeMap::new();
        for (anchor, decl) in new_decls {
            if !groups.contains_key(&anchor) {
                group_order.push(anchor.clone());
            }
            groups.entry(anchor).or_default().push(decl);
        }

        let mut eof_decls: Vec<String> = Vec::new();
        let mut pending = group_order;
        loop {
            let mut progress = false;
            let mut deferred: Vec<Option<String>> = Vec::new();
            for anchor in pending {
                let mut inserted = false;
                match anchor.as_deref() {
                    Some("") => {
                        if let Some(ex_now) = extract_file(lang, &out) {
                            if let Some(first_start) = ex_now
                                .decls
                                .values()
                                .map(|d| d.doc.as_ref().map(|x| x.start).unwrap_or(d.body.start))
                                .min()
                            {
                                let decls = groups.remove(&anchor).unwrap_or_default();
                                let mut combined = String::new();
                                for (idx, decl) in decls.iter().enumerate() {
                                    if idx == 0 {
                                        combined.push_str(decl.trim_start_matches(['\n', '\r']));
                                    } else if decl.starts_with('\n') || decl.starts_with('\r') {
                                        combined.push_str(decl);
                                    } else {
                                        combined.push_str("\n\n");
                                        combined.push_str(decl);
                                    }
                                }
                                combined.push_str("\n\n");
                                out.splice(first_start..first_start, combined.into_bytes());
                                inserted = true;
                            }
                        }
                    }
                    Some(after_sym) => {
                        if let Some(ex_now) = extract_file(lang, &out) {
                            if let Some(prev_decl) = ex_now.decls.get(after_sym) {
                                let decls = groups.remove(&anchor).unwrap_or_default();
                                let ins = prev_decl.body.end;
                                let mut combined = String::new();
                                for decl in &decls {
                                    if decl.starts_with('\n') || decl.starts_with('\r') {
                                        combined.push_str(decl);
                                    } else {
                                        combined.push_str("\n\n");
                                        combined.push_str(decl);
                                    }
                                }
                                out.splice(ins..ins, combined.into_bytes());
                                inserted = true;
                            }
                        }
                    }
                    None => {}
                }
                if inserted {
                    progress = true;
                } else {
                    deferred.push(anchor);
                }
            }
            pending = deferred;
            if !progress || pending.is_empty() {
                break;
            }
        }
        for anchor in pending {
            eof_decls.extend(groups.remove(&anchor).unwrap_or_default());
        }
        if !eof_decls.is_empty() {
            while out.ends_with(b"\n") {
                out.pop();
            }
            for decl in &eof_decls {
                if decl.starts_with('\n') || decl.starts_with('\r') {
                    out.extend_from_slice(decl.as_bytes());
                } else {
                    out.extend_from_slice(b"\n\n");
                    out.extend_from_slice(decl.as_bytes());
                }
            }
            out.push(b'\n');
        }
    }

    Some(out)
}

#[derive(Debug, Clone, serde::Serialize, PartialEq, Eq)]
pub struct SyntaxIssue {
    pub line: usize,
    pub byte_column: usize,
    pub message: String,
}

/// Tree-sitter consumes arbitrary byte windows. Report the first recovery
/// site, including inserted (missing) tokens, without claiming type safety.
pub fn syntax_issue(
    lang: LangKind,
    file: &vepo_core::store::drafts::FrozenText,
) -> Result<Option<SyntaxIssue>, &'static str> {
    let tree = parse_with(lang, |parser| {
        parser.parse_with_options(&mut |offset, _| file.chunk_at(offset), None, None)
    })
    .ok_or("Tree-sitter could not parse the input")?;
    let mut node = tree.root_node();
    if !node.has_error() {
        return Ok(None);
    }
    while !node.is_error() && !node.is_missing() {
        let mut cursor = node.walk();
        let child = node
            .children(&mut cursor)
            .find(|c| c.has_error() || c.is_missing());
        let Some(child) = child else { break };
        node = child;
    }
    let pos = node.start_position();
    Ok(Some(SyntaxIssue {
        line: pos.row + 1,
        byte_column: pos.column + 1,
        message: if node.is_missing() {
            format!("missing {}", node.kind())
        } else {
            "unexpected syntax".into()
        },
    }))
}

pub fn has_valid_syntax(lang: LangKind, src: &[u8]) -> bool {
    parse_with_cached_parser(lang, src)
        .map(|t| !t.root_node().has_error())
        .unwrap_or(false)
}

#[cfg(test)]
mod fast_lift_tests {
    use super::*;

    #[test]
    fn variant_cache_parses_five_alternating_bases_once_each() {
        let tmp = tempfile::tempdir().unwrap();
        let dir = tmp.path().join("cache");
        let mut parses = [0; 5];
        with_variant_cache(|| {
            for _ in 0..3 {
                for (i, count) in parses.iter_mut().enumerate() {
                    let base = format!("const x = {i};");
                    let lang = LangKind::TypeScript;
                    load_or_extract_base(lang, base.as_bytes(), &dir, || {
                        *count += 1;
                        extract_file(lang, base.as_bytes())
                    })
                    .unwrap();
                }
            }
        });
        assert_eq!(parses, [1; 5]);
        assert_eq!(dir.read_dir().unwrap().count(), 1);
    }

    #[test]
    fn variant_cache_limits_total_source_and_uses_disk_for_oversize_bases() {
        let tmp = tempfile::tempdir().unwrap();
        let dir = tmp.path().join("cache");
        let load = |lang, base: &[u8]| {
            load_or_extract_base(lang, base, &dir, || extract_file(lang, base)).unwrap()
        };
        let bytes = vec![b' '; VARIANT_CACHE_BYTES + 1];
        let ts = LangKind::TypeScript;
        let small = b"const x = 1;";
        with_variant_cache(|| {
            let first = load(ts, small);
            let other = load(LangKind::Tsx, small);
            assert!(!Rc::ptr_eq(&first, &other));
            let remaining = &bytes[1 + 2 * small.len()..];
            let fill = load(ts, remaining);
            assert!(!dir.exists());
            let overflow = &bytes[1..];
            load(ts, overflow);
            assert!(load_or_extract_base(ts, overflow, &dir, || {
                panic!("overflow should be available on disk")
            })
            .is_some());
            assert!(Rc::ptr_eq(&first, &load(ts, small)));
            assert!(Rc::ptr_eq(&fill, &load(ts, remaining)));
        });
        with_variant_cache(|| {
            load(ts, &bytes);
            assert!(load_or_extract_base(ts, &bytes, &dir, || None).is_some());
        });
        assert_eq!(dir.read_dir().unwrap().count(), 2);
    }

    #[test]
    fn variant_cache_ignores_disk_and_restores_outer_cache_on_unwind() {
        let tmp = tempfile::tempdir().unwrap();
        let dir = tmp.path().join("cache");
        let lang = LangKind::Rust;
        let base = b"fn f() {}";
        let load = || load_or_extract_base(lang, base, &dir, || extract_file(lang, base)).unwrap();
        load();
        with_variant_cache(|| {
            assert!(load_or_extract_base(lang, base, &dir, || None).is_none());
            let first = load();
            let nested = std::panic::catch_unwind(|| {
                with_variant_cache(|| {
                    load();
                    panic!("abort nested batch");
                })
            });
            assert!(nested.is_err());
            assert!(Rc::ptr_eq(&first, &load()));
        });
        assert!(load_or_extract_base(lang, base, &dir, || None).is_some());
    }

    fn ops_of(o: SourceLiftOutcome) -> Option<Vec<DeltaOp>> {
        match o {
            SourceLiftOutcome::ExactTier1(ops) => Some(ops),
            _ => None,
        }
    }

    /// For every single-token edit inside a declaration, the cached single-declaration path must
    /// produce exactly the ops of the full two-parse path.
    #[test]
    fn single_decl_fast_path_matches_full_lift() {
        type Case<'a> = (LangKind, &'a str, &'a str, Vec<(&'a str, &'a str)>);
        let cases: Vec<Case> = vec![
            (
                LangKind::Python,
                "m.py",
                "import os\n\n\ndef a(x):\n    \"\"\"Doc.\"\"\"\n    return x + 1\n\n\nclass C:\n    def m(self):\n        return 2\n\n    def n(self):\n        return 3\n\n\ndef b():\n    return os.sep\n",
                vec![("return x + 1", "return x + 2"), ("return 2", "return 20"), ("return os.sep", "return os.sep * 2"), ("return 3", "return 3  # n")],
            ),
            (
                LangKind::TypeScript,
                "m.ts",
                "import { z } from './z';\n\nexport function a(x: number): number {\n  return x + 1;\n}\n\nexport class C {\n  m(): number {\n    return 2;\n  }\n}\n\nconst k = 3;\n\nexport function b(): string {\n  return z;\n}\n",
                vec![("return x + 1;", "return x + 2;"), ("return 2;", "return 22;"), ("return z;", "return z + z;")],
            ),
            (
                LangKind::Rust,
                "m.rs",
                "use std::fmt;\n\n/// Doc.\npub fn a(x: u32) -> u32 {\n    x + 1\n}\n\nimpl Foo {\n    fn m(&self) -> u32 {\n        2\n    }\n}\n\nfn b() -> &'static str {\n    \"b\"\n}\n",
                vec![("x + 1", "x + 2"), ("        2", "        20"), ("\"b\"", "\"bb\"")],
            ),
            (
                LangKind::Go,
                "m.go",
                "package m\n\nimport \"fmt\"\n\nfunc A(x int) int {\n\treturn x + 1\n}\n\nfunc B() string {\n\treturn fmt.Sprint(1)\n}\n",
                vec![("return x + 1", "return x + 2"), ("fmt.Sprint(1)", "fmt.Sprint(2)")],
            ),
        ];
        let dir = tempfile::tempdir().unwrap();
        let mut fast_hits = 0;
        for (lang, path, base, edits) in cases {
            for (old, new) in edits {
                assert_eq!(base.matches(old).count(), 1, "{path}: {old}");
                let edited = base.replace(old, new);
                let full = ops_of(lift_and_verify_source(
                    lang,
                    path,
                    base.as_bytes(),
                    edited.as_bytes(),
                ));
                // First call populates the cache, the second uses it.
                let _ = lift_and_verify_source_cached(
                    lang,
                    path,
                    base.as_bytes(),
                    edited.as_bytes(),
                    Some(dir.path()),
                );
                let cached = ops_of(lift_and_verify_source_cached(
                    lang,
                    path,
                    base.as_bytes(),
                    edited.as_bytes(),
                    Some(dir.path()),
                ));
                assert_eq!(
                    format!("{full:?}"),
                    format!("{cached:?}"),
                    "{path}: fast path diverged for {old:?} -> {new:?}"
                );
                let b = extract_file(lang, base.as_bytes()).unwrap();
                if extract_edited_single_decl(lang, base.as_bytes(), edited.as_bytes(), &b)
                    .is_some()
                {
                    fast_hits += 1;
                }
            }
        }
        assert!(
            fast_hits >= 6,
            "fast path should apply to most body edits, applied {fast_hits}"
        );
    }
}

#[cfg(test)]
mod append_tests {
    use super::*;
    use SourceLiftOutcome::*;

    fn check_append(path: &str, base: &str, suffix: &str, require_valid: bool) {
        let lang = LangKind::from_path(path).unwrap();
        let edited = format!("{base}{suffix}");
        let (base, edited) = (base.as_bytes(), edited.as_bytes());
        // Build the oracle from two independent parses, never a reused base tree.
        let expected = match (extract_file(lang, base), extract_file(lang, edited)) {
            (Some(b), Some(e)) => lift_from_extracted_pair(lang, path, base, edited, &b, &e),
            (b, e) => SyntaxError {
                base_valid: b.is_some(),
                edit_valid: e.is_some(),
            },
        };
        if require_valid {
            assert!(!matches!(expected, SyntaxError { .. }), "{path}");
            let tree = parse_with_cached_parser(lang, base).unwrap();
            assert_eq!(tree.root_node().end_byte(), base.len(), "{path}");
        }
        let dir = tempfile::tempdir().unwrap();
        for cache in [None, Some(dir.path())] {
            let actual = lift_and_verify_source_cached(lang, path, base, edited, cache);
            let case = format!("{path} + {suffix:?}, cache={cache:?}");
            match (&expected, actual) {
                (ExactTier1(want), ExactTier1(got)) => {
                    assert_eq!(want, &got, "{case}");
                    assert_eq!(
                        project_source(lang, base, &got).as_deref(),
                        Some(edited),
                        "{case}"
                    );
                }
                (
                    PartialTier1 { ops, mid_bytes },
                    PartialTier1 {
                        ops: got,
                        mid_bytes: mid,
                    },
                ) => {
                    assert_eq!(ops, &got, "{case}");
                    assert_eq!(mid_bytes, &mid, "{case}");
                }
                (
                    SyntaxError {
                        base_valid,
                        edit_valid,
                    },
                    SyntaxError {
                        base_valid: b,
                        edit_valid: e,
                    },
                ) => {
                    assert_eq!((*base_valid, *edit_valid), (b, e), "{case}");
                }
                (ValidSyntaxNoTier1, ValidSyntaxNoTier1) => {}
                _ => panic!("lift outcome differed from fresh extraction: {case}"),
            }
        }
    }

    #[test]
    fn cold_eof_appends_match_fresh_extraction_in_every_language() {
        for (path, base, suffix) in [
            ("m.ts", "function f(): void {}", "\nfunction g(): void {}"),
            ("m.tsx", "const x = <div />;", "\nconst y = <span />;"),
            ("m.js", "function f() {}", "\nfunction g() {}"),
            ("m.rs", "fn f() {}", "\nfn g() {}"),
            ("m.py", "def f():\n    pass", "\n\ndef g():\n    pass\n"),
            ("m.go", "package m\n\nfunc f() {}\n", "\nfunc g() {}\n"),
            ("m.rb", "def f\n  1\nend", "\ndef g\n  2\nend"),
            ("m.swift", "func f() {}", "\nfunc g() {}"),
        ] {
            check_append(path, base, suffix, true);
        }
    }

    #[test]
    fn cold_python_eof_appends_match_fresh_full_extractions() {
        let prefix = (0..128)
            .map(|n| format!("def prior_{n}():\n    return {n}\n\n"))
            .collect::<String>();
        for (tail, suffix) in [
            ("def f():\n    return 1\n", "\ndef g():\n    return 2\n"),
            ("def f():\n    return 1", "0  # extended token\n"),
            (
                "def f():\n    return 'π🦀'",
                "\n\ndef café():\n    return '茶'",
            ),
            ("# trailing comment", " continued\n\ndef g():\n    pass\n"),
            (
                "def f():\n    pass\n",
                "\n# docs\ndef g():\n    pass\n# end\n",
            ),
            (
                "class C:\n    pass\n",
                "    def method(self):\n        return 1\n",
            ),
            ("def f():\n    pass\n", "\ndef broken(:\n"),
            ("def f(", "x):\n    return x\n"),
            ("def f(", "bad(\n"),
        ] {
            for newline in ["\n", "\r\n"] {
                let base = format!("{prefix}{tail}").replace('\n', newline);
                check_append("m.py", &base, &suffix.replace('\n', newline), false);
            }
        }
    }
}

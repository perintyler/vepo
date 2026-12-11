use std::collections::{BTreeMap, BTreeSet};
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

#[derive(Debug, Clone)]
pub struct Span {
    pub start: usize,
    pub end: usize,
    pub text: String,
}

#[derive(Debug, Clone)]
pub struct ExtractedMember {
    pub name: String,
    pub doc: Option<Span>,
    pub body: Span,
}

#[derive(Debug, Clone)]
pub struct ExtractedDecl {
    pub symbol: String,
    pub doc: Option<Span>,
    pub body: Span,
    /// Optional header text before the class/impl body block (used to verify header didn't change).
    pub container_header: Option<String>,
    /// Byte offset inside the file where new methods should be inserted (just before closing `}` or at end of Python block).
    pub container_insert_byte: Option<usize>,
    /// Extracted methods/members inside a TS/JS/Python class or Rust `impl` block.
    pub members: BTreeMap<String, ExtractedMember>,
    /// True if all non-comment children of the class/impl body were cleanly mapped to `members`.
    pub members_complete: bool,
}

#[derive(Debug, Clone)]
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
            let target = if node.kind() == "export_statement" {
                node.child_by_field_name("declaration")?
            } else {
                node
            };
            match target.kind() {
                "function_declaration"
                | "class_declaration"
                | "interface_declaration"
                | "type_alias_declaration"
                | "enum_declaration" => target.child_by_field_name("name").and_then(slice),
                "lexical_declaration" | "variable_declaration" => {
                    let mut cursor = target.walk();
                    for child in target.children(&mut cursor) {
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

fn extract_container_members(
    lang: LangKind,
    node: Node<'_>,
    src: &[u8],
) -> (
    Option<String>,
    Option<usize>,
    BTreeMap<String, ExtractedMember>,
    bool,
) {
    let target = if matches!(
        lang,
        LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript
    ) && node.kind() == "export_statement"
    {
        match node.child_by_field_name("declaration") {
            Some(d) => d,
            None => return (None, None, BTreeMap::new(), false),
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
        _ => None,
    };

    let Some(body) = body_node else {
        return (None, None, BTreeMap::new(), false);
    };

    let header = std::str::from_utf8(&src[node.start_byte()..body.start_byte()])
        .ok()
        .map(str::to_string);
    let insert_byte = match lang {
        LangKind::Python => Some(body.end_byte()),
        _ => {
            // Right before the closing `}` of class_body / declaration_list
            if body.end_byte() > body.start_byte() && src[body.end_byte() - 1] == b'}' {
                Some(body.end_byte() - 1)
            } else {
                None
            }
        }
    };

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

    (header, insert_byte, members, complete)
}

/// and unattached top-level nodes. Returns `None` if the CST has any syntax errors.
fn parse_with_cached_parser(lang: LangKind, src: &[u8]) -> Option<tree_sitter::Tree> {
    use std::cell::RefCell;
    thread_local! {
        static PARSERS: RefCell<[(Option<Parser>, bool); 5]> = const {
            RefCell::new([(None, false), (None, false), (None, false), (None, false), (None, false)])
        };
    }
    let idx = match lang {
        LangKind::TypeScript => 0,
        LangKind::Tsx => 1,
        LangKind::JavaScript => 2,
        LangKind::Rust => 3,
        LangKind::Python => 4,
        LangKind::Go => {
            let mut p = Parser::new();
            p.set_language(&lang.ts_language()).ok()?;
            return p.parse(src, None);
        }
    };
    PARSERS.with(|cell| {
        let mut slots = cell.borrow_mut();
        if slots[idx].0.is_none() {
            let mut p = Parser::new();
            p.set_language(&lang.ts_language()).ok()?;
            slots[idx] = (Some(p), true);
        }
        slots[idx].0.as_mut()?.parse(src, None)
    })
}

pub fn extract_file(lang: LangKind, src: &[u8]) -> Option<ExtractedFile> {
    let tree = parse_with_cached_parser(lang, src)?;
    let root = tree.root_node();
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
            // Handle duplicate symbol names (e.g. TS overload signatures) safely by skipping Tier-1 collapse if duplicate
            if decls.contains_key(&symbol) {
                return None;
            }
            let (container_header, container_insert_byte, members, members_complete) =
                extract_container_members(lang, child, src);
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
                    container_header,
                    container_insert_byte,
                    members,
                    members_complete,
                },
            );
            continue;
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

fn render_js_named_import(
    module: &str,
    quote: char,
    semi: &str,
    specs: &[(String, String)],
) -> String {
    let all_type = !specs.is_empty() && specs.iter().all(|(_, t)| t.starts_with("type "));
    if all_type {
        let joined = specs
            .iter()
            .map(|(_, t)| t.strip_prefix("type ").unwrap_or(t).trim())
            .collect::<Vec<_>>()
            .join(", ");
        format!("import type {{ {joined} }} from {quote}{module}{quote}{semi}")
    } else {
        let joined = specs
            .iter()
            .map(|(_, t)| t.as_str())
            .collect::<Vec<_>>()
            .join(", ");
        format!("import {{ {joined} }} from {quote}{module}{quote}{semi}")
    }
}

fn parse_js_named_import(text: &str) -> Option<ParsedJsNamedImport> {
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
    let after_brace = after_type[(close_brace + 1)..].trim_start();
    let after_from = after_brace.strip_prefix("from")?.trim_start();
    let quote = after_from.chars().next()?;
    if quote != '\'' && quote != '"' {
        return None;
    }
    let semi = if trimmed.ends_with(';') { ";" } else { "" };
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
    Some((is_type_only, quote, specs, semi))
}

// Parse a pure named JS/TS import (`import [type] { a, b as c, type T } from './mod';`)
// into `(is_type_only, quote, Vec<(local_name, specifier_text)>, semi)`.
type ParsedJsNamedImport = (bool, char, Vec<(String, String)>, &'static str);

/// Lift differences between `base` and `edited` source files into Tier-1 commutative structural ops.
/// Returns `None` if syntax errors exist or unattached top-level statements changed (caller falls back to Tier 2/3).
pub fn lift_source(lang: LangKind, path: &str, base: &[u8], edited: &[u8]) -> Option<Vec<DeltaOp>> {
    let b = extract_file(lang, base)?;
    let e = extract_file(lang, edited)?;

    // If unattached top-level statements changed, don't silently drop them—fall back cleanly!
    let b_oth: Vec<&str> = b.others.iter().map(|s| s.text.as_str()).collect();
    let e_oth: Vec<&str> = e.others.iter().map(|s| s.text.as_str()).collect();
    if b_oth != e_oth {
        return None;
    }

    let mut ops = Vec::new();

    // 1. Imports (per-specifier commutative lifting for JS/TS named imports; statement-level otherwise)
    let is_js_ts = matches!(
        lang,
        LangKind::TypeScript | LangKind::Tsx | LangKind::JavaScript
    );
    let mut handled_import_keys: BTreeSet<String> = BTreeSet::new();
    if is_js_ts {
        let mut b_named_by_mod: BTreeMap<String, Vec<(&String, &Span)>> = BTreeMap::new();
        let mut e_named_by_mod: BTreeMap<String, Vec<(&String, &Span)>> = BTreeMap::new();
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
                let mut b_specs: BTreeMap<String, String> = BTreeMap::new();
                let mut e_specs: BTreeMap<String, String> = BTreeMap::new();
                let mut e_specs_ordered: Vec<(String, String)> = Vec::new();
                if let Some(v) = b_list {
                    if let Some((k, sp)) = v.first() {
                        handled_import_keys.insert((*k).clone());
                        if let Some((_, _, specs, _)) = parse_js_named_import(&sp.text) {
                            for (loc, txt) in specs {
                                b_specs.insert(loc, txt);
                            }
                        }
                    }
                }
                if let Some(v) = e_list {
                    if let Some((k, sp)) = v.first() {
                        handled_import_keys.insert((*k).clone());
                        if let Some((_, _, specs, _)) = parse_js_named_import(&sp.text) {
                            for (loc, txt) in specs {
                                e_specs.insert(loc.clone(), txt.clone());
                                e_specs_ordered.push((loc, txt));
                            }
                        }
                    }
                }
                for (loc, txt) in &e_specs_ordered {
                    if b_specs.get(loc) != Some(txt) {
                        ops.push(DeltaOp {
                            path: path.to_string(),
                            tier: OpTier::Structural,
                            key: format!("import:{module}::{loc}"),
                            op: OpKind::AddImport {
                                module: module.clone(),
                                symbol: Some(loc.clone()),
                                text: txt.clone(),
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
    for (k, (module, span)) in &e.imports {
        if !handled_import_keys.contains(k) && !b.imports.contains_key(k) {
            ops.push(DeltaOp {
                path: path.to_string(),
                tier: OpTier::Structural,
                key: k.clone(),
                op: OpKind::AddImport {
                    module: module.clone(),
                    symbol: None,
                    text: span.text.clone(),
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
    for (sym, edecl) in &e.decls {
        match b.decls.get(sym) {
            None => {
                let decl_start = edecl
                    .doc
                    .as_ref()
                    .map(|d| d.start)
                    .unwrap_or(edecl.body.start);
                let prev_anchor = e
                    .decls
                    .iter()
                    .filter(|(other_sym, other_decl)| {
                        *other_sym != sym
                            && b.decls.contains_key(*other_sym)
                            && other_decl.body.end <= decl_start
                    })
                    .max_by_key(|(_, other_decl)| other_decl.body.end);
                let after_symbol = prev_anchor.map(|(other_sym, _)| other_sym.clone());
                let raw_full = match &edecl.doc {
                    Some(d) => format!("{}\n{}", d.text.trim_end_matches('\n'), edecl.body.text),
                    None => edecl.body.text.clone(),
                };
                let full = if let Some((_, prev_decl)) = prev_anchor {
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
            Some(bdecl) => {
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
                // Body diff: try member-level lifting for classes / Rust impl blocks first!
                if bdecl.body.text != edecl.body.text {
                    if bdecl.members_complete
                        && edecl.members_complete
                        && bdecl.container_header.is_some()
                        && bdecl.container_header == edecl.container_header
                        && (!bdecl.members.is_empty() || !edecl.members.is_empty())
                    {
                        let mut member_ops = Vec::new();
                        for (mname, em) in &edecl.members {
                            let qual = format!("{sym}::{mname}");
                            match bdecl.members.get(mname) {
                                None => {
                                    let full = match &em.doc {
                                        Some(d) => format!(
                                            "{}\n  {}",
                                            d.text.trim_end_matches('\n'),
                                            em.body.text
                                        ),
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
                                Some(bm) => {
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
                                                    HashId::from_bytes(t.as_bytes())
                                                        .short()
                                                        .to_string()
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
                                                base_hash: HashId::from_bytes(
                                                    bm.body.text.as_bytes(),
                                                )
                                                .short()
                                                .to_string(),
                                                text: em.body.text.clone(),
                                                base_text: Some(bm.body.text.clone()),
                                            },
                                        });
                                    }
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
    let extracted = extract_file(lang, base)?;

    // Collect byte-range edits (start, end, replacement) to apply in reverse byte order.
    let mut edits: Vec<(usize, usize, Vec<u8>)> = Vec::new();
    let mut new_imports: Vec<String> = Vec::new();
    let mut spec_adds_by_mod: BTreeMap<String, Vec<(String, String)>> = BTreeMap::new();
    let mut spec_removes_by_mod: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    let mut new_decls: Vec<(Option<String>, String)> = Vec::new();
    // Member additions grouped by container symbol (e.g. "UserService" -> [method texts])
    let mut new_members: BTreeMap<String, Vec<String>> = BTreeMap::new();

    for op in ops {
        match &op.op {
            OpKind::ReplaceDecl {
                symbol,
                base_hash,
                text,
                ..
            } => {
                if let Some((container, member)) = symbol.split_once("::") {
                    let c = extracted.decls.get(container)?;
                    let m = c.members.get(member)?;
                    let actual_hash = HashId::from_bytes(m.body.text.as_bytes());
                    if actual_hash.short() != base_hash.as_str() {
                        return None;
                    }
                    edits.push((m.body.start, m.body.end, text.as_bytes().to_vec()));
                } else {
                    let d = extracted.decls.get(symbol)?;
                    let actual_hash = HashId::from_bytes(d.body.text.as_bytes());
                    if actual_hash.short() != base_hash.as_str() {
                        return None;
                    }
                    edits.push((d.body.start, d.body.end, text.as_bytes().to_vec()));
                }
            }
            OpKind::ReplaceDoc {
                symbol,
                base_hash,
                text,
            } => {
                let (doc_opt, body_start) =
                    if let Some((container, member)) = symbol.split_once("::") {
                        let c = extracted.decls.get(container)?;
                        let m = c.members.get(member)?;
                        (&m.doc, m.body.start)
                    } else {
                        let d = extracted.decls.get(symbol)?;
                        (&d.doc, d.body.start)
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
                    edits.push((body_start, body_start, rep));
                }
            }
            OpKind::RemoveDecl { symbol, base_hash } => {
                if let Some((container, member)) = symbol.split_once("::") {
                    let c = extracted.decls.get(container)?;
                    let m = c.members.get(member)?;
                    let actual_hash = HashId::from_bytes(m.body.text.as_bytes());
                    if actual_hash.short() != base_hash.as_str() {
                        return None;
                    }
                    let start = m.doc.as_ref().map(|x| x.start).unwrap_or(m.body.start);
                    let mut end = m.body.end;
                    if base.get(end) == Some(&b'\n') {
                        end += 1;
                    }
                    edits.push((start, end, Vec::new()));
                } else {
                    let d = extracted.decls.get(symbol)?;
                    let actual_hash = HashId::from_bytes(d.body.text.as_bytes());
                    if actual_hash.short() != base_hash.as_str() {
                        return None;
                    }
                    let start = d.doc.as_ref().map(|x| x.start).unwrap_or(d.body.start);
                    let mut end = d.body.end;
                    if base.get(end) == Some(&b'\n') {
                        end += 1;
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
            } => {
                if let Some(loc) = symbol {
                    spec_adds_by_mod
                        .entry(module.clone())
                        .or_default()
                        .push((loc.clone(), text.clone()));
                } else {
                    new_imports.push(text.clone());
                }
            }
            OpKind::AddDecl {
                symbol,
                text,
                after_symbol,
            } => {
                if let Some((container, member)) = symbol.split_once("::") {
                    if let Some(c) = extracted.decls.get(container) {
                        if c.members.contains_key(member) {
                            return None;
                        }
                    }
                    new_members
                        .entry(container.to_string())
                        .or_default()
                        .push(text.clone());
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
        let (quote, semi, mut specs) = if let Some((_, sp)) = existing {
            let (_, q, s, sm) = parse_js_named_import(&sp.text)?;
            (q, sm, s)
        } else {
            let default_q = extracted
                .imports
                .values()
                .find_map(|(_, sp)| parse_js_named_import(&sp.text).map(|(_, q, _, _)| q))
                .unwrap_or('\'');
            (default_q, ";", Vec::new())
        };
        if let Some(rems) = spec_removes_by_mod.get(&module) {
            specs.retain(|(loc, _)| !rems.contains(loc));
        }
        if let Some(adds) = spec_adds_by_mod.get(&module) {
            for (loc, txt) in adds {
                if let Some(slot) = specs.iter_mut().find(|(l, _)| l == loc) {
                    slot.1 = txt.clone();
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
                let rendered = render_js_named_import(&module, quote, semi, &specs);
                edits.push((sp.start, sp.end, rendered.into_bytes()));
            }
        } else if !specs.is_empty() {
            new_imports.push(render_js_named_import(&module, quote, semi, &specs));
        }
    }

    // Queue member additions at each container's insert_byte (just before closing `}`)
    for (container, texts) in new_members {
        let c = extracted.decls.get(&container)?;
        let ins_pos = c.container_insert_byte?;
        let indent = if matches!(lang, LangKind::Python) {
            "    "
        } else {
            "  "
        };
        let mut block = String::new();
        for t in texts {
            block.push('\n');
            if !t.starts_with(' ') && !t.starts_with('\t') {
                block.push_str(indent);
            }
            block.push_str(&t);
            block.push('\n');
        }
        edits.push((ins_pos, ins_pos, block.into_bytes()));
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

    // Insert new imports after the last existing import in the updated file
    if !new_imports.is_empty() {
        let ins_pos = extract_file(lang, &out)
            .and_then(|ex| ex.imports.values().map(|(_, sp)| sp.end).max())
            .unwrap_or(0);
        let mut block = String::new();
        if ins_pos > 0 {
            block.push('\n');
        }
        for imp in &new_imports {
            block.push_str(imp);
            block.push('\n');
        }
        let mut insert_bytes = block.into_bytes();
        if ins_pos > 0 && insert_bytes.ends_with(b"\n") {
            insert_bytes.pop();
        }
        out.splice(ins_pos..ins_pos, insert_bytes);
    }

    // Insert new declarations at their anchored sibling position (`after_symbol`),
    // falling back to EOF only when unanchored or when the anchor was removed.
    if !new_decls.is_empty() {
        let mut eof_decls: Vec<String> = Vec::new();
        for (anchor, decl) in new_decls {
            let mut inserted = false;
            if let Some(ref after_sym) = anchor {
                if let Some(ex_now) = extract_file(lang, &out) {
                    if let Some(prev_decl) = ex_now.decls.get(after_sym) {
                        let ins = prev_decl.body.end;
                        let snippet = if decl.starts_with('\n') || decl.starts_with('\r') {
                            decl.clone()
                        } else {
                            format!("\n\n{decl}")
                        };
                        out.splice(ins..ins, snippet.into_bytes());
                        inserted = true;
                    }
                }
            }
            if !inserted {
                eof_decls.push(decl);
            }
        }
        if !eof_decls.is_empty() {
            while out.ends_with(b"\n") {
                out.pop();
            }
            for decl in &eof_decls {
                out.extend_from_slice(b"\n\n");
                out.extend_from_slice(decl.as_bytes());
            }
            out.push(b'\n');
        }
    }

    Some(out)
}

pub fn has_valid_syntax(lang: LangKind, src: &[u8]) -> bool {
    parse_with_cached_parser(lang, src)
        .map(|t| !t.root_node().has_error())
        .unwrap_or(false)
}

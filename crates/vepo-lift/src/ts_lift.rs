use std::collections::BTreeMap;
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

#[derive(Debug, Clone)]
pub struct Span {
    pub start: usize,
    pub end: usize,
    pub text: String,
}

#[derive(Debug, Clone)]
pub struct ExtractedDecl {
    pub symbol: String,
    pub doc: Option<Span>,
    pub body: Span,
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

/// Extract top-level imports, symbol-keyed declarations (with contiguous leading doc comments bound!),
/// and unattached top-level nodes. Returns `None` if the CST has any syntax errors.
pub fn extract_file(lang: LangKind, src: &[u8]) -> Option<ExtractedFile> {
    let mut parser = Parser::new();
    parser.set_language(&lang.ts_language()).ok()?;
    let tree = parser.parse(src, None)?;
    let root = tree.root_node();
    if root.has_error() {
        return None;
    }

    let mut imports = BTreeMap::new();
    let mut decls = BTreeMap::new();
    let mut others = Vec::new();

    // Buffer contiguous leading comments to bind them as `#doc` on the immediately following declaration.
    let mut pending_comments: Vec<(usize, usize)> = Vec::new();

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

        if is_comment_kind(kind) {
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
            // Bind pending comments if contiguous (<= 1 newline before declaration)
            let doc = if let Some(&(first_s, _)) = pending_comments.first() {
                let last_e = pending_comments.last().unwrap().1;
                let between = &src[last_e..s];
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

            let text = std::str::from_utf8(&src[s..e]).ok()?.to_string();
            // Handle duplicate symbol names (e.g. TS overload signatures) safely by skipping Tier-1 collapse if duplicate
            if decls.contains_key(&symbol) {
                return None;
            }
            decls.insert(
                symbol.clone(),
                ExtractedDecl {
                    symbol,
                    doc,
                    body: Span {
                        start: s,
                        end: e,
                        text,
                    },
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

    // 1. Imports (commutative set semantics)
    for (k, (module, span)) in &e.imports {
        if !b.imports.contains_key(k) {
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
        if !e.imports.contains_key(k) {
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
                let full = match &edecl.doc {
                    Some(d) => format!("{}\n{}", d.text, edecl.body.text),
                    None => edecl.body.text.clone(),
                };
                ops.push(DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Structural,
                    key: format!("decl:{sym}#body"),
                    op: OpKind::AddDecl {
                        symbol: sym.clone(),
                        text: full,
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
                // Body diff
                if bdecl.body.text != edecl.body.text {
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
    let mut new_decls: Vec<String> = Vec::new();

    for op in ops {
        match &op.op {
            OpKind::ReplaceDecl {
                symbol,
                base_hash,
                text,
            } => {
                let d = extracted.decls.get(symbol)?;
                // Verify base_hash so a drifted base modification to the SAME symbol is never silently clobbered!
                let actual_hash = HashId::from_bytes(d.body.text.as_bytes());
                if actual_hash.short() != base_hash.as_str() {
                    return None;
                }
                edits.push((d.body.start, d.body.end, text.as_bytes().to_vec()));
            }
            OpKind::ReplaceDoc {
                symbol,
                base_hash,
                text,
            } => {
                let d = extracted.decls.get(symbol)?;
                let actual_doc_hash = d
                    .doc
                    .as_ref()
                    .map(|doc| HashId::from_bytes(doc.text.as_bytes()).short().to_string());
                if &actual_doc_hash != base_hash {
                    return None;
                }
                if let Some(doc) = &d.doc {
                    if text.is_empty() {
                        edits.push((doc.start, d.body.start, Vec::new()));
                    } else {
                        edits.push((doc.start, doc.end, text.as_bytes().to_vec()));
                    }
                } else if !text.is_empty() {
                    let mut rep = text.as_bytes().to_vec();
                    rep.push(b'\n');
                    edits.push((d.body.start, d.body.start, rep));
                }
            }
            OpKind::RemoveDecl { symbol, base_hash } => {
                let d = extracted.decls.get(symbol)?;
                let actual_hash = HashId::from_bytes(d.body.text.as_bytes());
                if actual_hash.short() != base_hash.as_str() {
                    return None;
                }
                let start = d.doc.as_ref().map(|x| x.start).unwrap_or(d.body.start);
                edits.push((start, d.body.end, Vec::new()));
            }
            OpKind::RemoveImport { .. } => {
                if let Some((_, span)) = extracted.imports.get(&op.key) {
                    edits.push((span.start, span.end, Vec::new()));
                }
            }
            OpKind::AddImport { text, .. } => {
                new_imports.push(text.clone());
            }
            OpKind::AddDecl { text, .. } => {
                new_decls.push(text.clone());
            }
            _ => {}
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

    // Append new declarations cleanly at EOF
    if !new_decls.is_empty() {
        while out.ends_with(b"\n") {
            out.pop();
        }
        for decl in &new_decls {
            out.extend_from_slice(b"\n\n");
            out.extend_from_slice(decl.as_bytes());
        }
        out.push(b'\n');
    }

    Some(out)
}

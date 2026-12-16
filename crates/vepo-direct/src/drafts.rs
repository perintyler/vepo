//! Checked edits against one immutable source revision. Byte and line
//! coordinates always refer to the input, even for repeated paths.
use super::edit::invalid;
use super::*;
use vepo_core::store::drafts::{Buffer, Buffers, Change, Document, DraftHead, Updates};

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Splice {
    pub path: String,
    pub content: String,
    pub start_byte: Option<usize>,
    pub end_byte: Option<usize>,
    pub start_line: Option<usize>,
    pub end_line: Option<usize>,
}

#[derive(Debug, Deserialize)]
#[serde(tag = "action", rename_all = "snake_case", deny_unknown_fields)]
pub enum Request {
    List,
    Start {
        name: String,
        from: String,
    },
    Read {
        name: String,
        path: String,
        start_line: Option<usize>,
        end_line: Option<usize>,
    },
    Edit {
        name: String,
        token: String,
        edits: Vec<Splice>,
    },
    Fork {
        name: String,
        token: String,
        child: String,
    },
    Publish {
        name: String,
        token: String,
        target: String,
    },
    Undo {
        name: String,
        token: String,
    },
    Drop {
        name: String,
        token: String,
    },
}

#[derive(Serialize)]
pub struct Span {
    pub path: String,
    pub start_byte: usize,
    pub end_byte: usize,
    pub total_lines: usize,
    pub content: String,
    pub executable: bool,
}

#[derive(Serialize)]
pub struct Response {
    pub heads: Vec<DraftHead>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub file: Option<Span>,
}

fn checked_base(root: &Path, delta: &Delta) -> Result<(), DirectError> {
    if !delta.conflicts.is_empty() {
        return Err(invalid("resolve conflicts before editing ranges"));
    }
    let commit = gix::ObjectId::from_hex(delta.base.git_oid.as_bytes())
        .map_err(|_| invalid("a committed Git base is required"))?;
    let repo = open_cached_gix_repo(root).ok_or_else(|| invalid("cannot open Git repository"))?;
    let c = repo
        .find_commit(commit)
        .map_err(|_| invalid("missing Git base"))?;
    c.tree().map_err(|_| invalid("missing Git tree"))?;
    Ok(())
}

fn regular(view: &VirtualView<'_>, path: &str) -> Result<Document<'static>, DirectError> {
    if vepo_core::is_slot_marker_path(path) || view.projected_link(path)?.is_some() {
        return Err(invalid(format!("expected regular file at {path}")));
    }
    let (data, executable) = view
        .read_file(path)?
        .ok_or_else(|| invalid(format!("missing file {path}")))?;
    Ok(Document::flat(Buffer { data, executable })?)
}

fn groups(edits: Vec<Splice>) -> Result<BTreeMap<String, Vec<Splice>>, DirectError> {
    if edits.is_empty() {
        return Err(invalid("provide at least one splice"));
    }
    let mut groups: BTreeMap<String, Vec<Splice>> = BTreeMap::new();
    for e in edits {
        groups
            .entry(validate_rel_path(&e.path)?)
            .or_default()
            .push(e);
    }
    Ok(groups)
}

fn spans(
    doc: &Document<'_>,
    group: Vec<Splice>,
) -> Result<Vec<(usize, usize, String)>, DirectError> {
    let mut spans = Vec::new();
    for e in group {
        let (lo, hi) = match (e.start_byte, e.end_byte, e.start_line, e.end_line) {
            (Some(a), Some(b), None, None) => (a, b),
            (None, None, Some(a), Some(b)) => doc.line_span(a, b)?,
            _ => return Err(invalid("use one complete byte or line pair")),
        };
        spans.push((lo, hi, e.content));
    }
    spans.sort_by_key(|s| s.0);
    Ok(spans)
}

fn lift(
    store: &VepoStore,
    root: &Path,
    base: &Delta,
    files: &Buffers,
    target: Option<&str>,
) -> Result<Delta, DirectError> {
    VirtualView::edit_files(
        store,
        root,
        base,
        target,
        files.iter().map(|(path, file)| FileEdit {
            path,
            bytes: Some(&file.data),
            executable: Some(file.executable),
        }),
        Provenance::new("vepo", "checked text edits"),
    )
}

/// Immediate publication to an existing ref. Unlike a draft this returns a
/// canonical Delta and pays the normal lift and projection cost immediately.
pub fn splice(
    store: &VepoStore,
    root: &Path,
    target: &str,
    expected: &str,
    edits: Vec<Splice>,
) -> Result<Delta, DirectError> {
    let _pin = store.acquire_pub_lock()?;
    let base = store.resolve(target)?;
    if base.id.as_str() != expected {
        return Err(invalid("STALE_READ: Delta moved"));
    }
    checked_base(root, &base)?;
    let view = VirtualView::for_delta(root, &base, store.cas());
    let mut files = Buffers::new();
    for (path, group) in groups(edits)? {
        let doc = regular(&view, &path)?;
        files.insert(path, doc.replace(&spans(&doc, group)?)?);
    }
    lift(store, root, &base, &files, Some(target))
}

pub fn run(root: &Path, request: Request) -> Result<Response, DirectError> {
    let store = VepoStore::open_drafts(root)?;
    let _pin = store.acquire_pub_lock()?;
    let fork = matches!(request, Request::Fork { .. });
    let mut file = None;
    let heads = match request {
        Request::List => store.list_drafts()?,
        Request::Start { name, from } => {
            let base = store.resolve(&from)?;
            checked_base(root, &base)?;
            vec![store.start_draft(&name, &base.id)?]
        }
        Request::Drop { name, token } => store.change_draft(&name, &token, Change::Drop)?,
        Request::Undo { name, token } => store.change_draft(&name, &token, Change::Undo)?,
        Request::Read {
            name,
            path,
            start_line,
            end_line,
        } => {
            let path = validate_rel_path(&path)?;
            let reader = store.draft_reader(&name)?;
            let doc = if let Some(file) = reader.file(&path)? {
                file
            } else {
                let base = store.get_delta(&reader.head.base)?;
                checked_base(root, &base)?;
                regular(&VirtualView::for_delta(root, &base, store.cas()), &path)?
            };
            let total_lines = doc.lines();
            let (start_byte, end_byte) = if start_line.is_none() && end_line.is_none() {
                (0, doc.size())
            } else {
                doc.line_span(start_line.unwrap_or(1), end_line.unwrap_or(total_lines))?
            };
            let content = String::from_utf8(doc.range(start_byte, end_byte)?)
                .map_err(|_| invalid("invalid draft text"))?;
            file = Some(Span {
                executable: doc.executable,
                path,
                start_byte,
                end_byte,
                total_lines,
                content,
            });
            vec![reader.head]
        }
        Request::Edit { name, token, edits } => {
            let reader = store.draft_reader(&name)?;
            if reader.head.token != token {
                return Err(invalid("STALE_READ: draft moved"));
            }
            let base = store.get_delta(&reader.head.base)?;
            checked_base(root, &base)?;
            let view = VirtualView::for_delta(root, &base, store.cas());
            let mut changed = Updates::new();
            for (path, group) in groups(edits)? {
                let doc = match reader.file(&path)? {
                    Some(file) => file,
                    None => regular(&view, &path)?,
                };
                let update = doc.edit(&spans(&doc, group)?)?;
                changed.insert(path, update);
            }
            drop(reader);
            store.change_draft(&name, &token, Change::Edit(&changed))?
        }
        Request::Fork {
            name,
            token,
            child: destination,
        }
        | Request::Publish {
            name,
            token,
            target: destination,
        } => {
            let (head, files) = store.draft_snapshot(&name)?;
            if head.token != token {
                return Err(invalid("STALE_READ: draft moved"));
            }
            let base = store.get_delta(&head.base)?;
            checked_base(root, &base)?;
            // Both sides of a fork must share the *edited* ancestor so that
            // reverting an inherited change remains meaningful at composition.
            let checkpoint = if files.is_empty() {
                base
            } else {
                lift(&store, root, &base, &files, None)?
            };
            let change = if fork {
                Change::Fork {
                    child: &destination,
                    checkpoint: &checkpoint.id,
                }
            } else {
                Change::Publish {
                    target: &destination,
                    checkpoint: &checkpoint.id,
                }
            };
            store.change_draft(&name, &token, change)?
        }
    };
    Ok(Response { heads, file })
}

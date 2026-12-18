//! A syntax diagnostic has a closed input list. There is no command, path
//! discovery, implicit checkout, checkpoint, or verification record.
use crate::ProjectError;
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::path::Path;
use std::sync::{Arc, OnceLock};
use vepo_core::store::drafts::FrozenText;
use vepo_core::{HashId, VepoStore};
use vepo_direct::{drafts::document, VirtualView};
use vepo_lift::ts_lift::{syntax_issue, LangKind, SyntaxIssue};

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Draft {
    pub name: String,
    pub token: String,
}

impl std::str::FromStr for Draft {
    type Err = String;
    fn from_str(s: &str) -> Result<Self, Self::Err> {
        let (name, token) = s.rsplit_once('=').ok_or("expected NAME=TOKEN")?;
        Ok(Self {
            name: name.into(),
            token: token.into(),
        })
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Request {
    #[serde(default)]
    pub deltas: Vec<String>,
    #[serde(default)]
    pub drafts: Vec<Draft>,
    pub paths: Vec<String>,
}

#[derive(Debug, Serialize)]
pub struct Report {
    pub tool: &'static str,
    pub results: Vec<Outcome>,
}

#[derive(Debug, Serialize)]
#[serde(tag = "status", rename_all = "snake_case")]
pub enum Outcome {
    Unavailable {
        delta_id: Option<String>,
        draft: Option<Draft>,
        error: String,
    },
    Clean(Checked),
    ParseError(Checked),
}

#[derive(Debug, Serialize)]
pub struct Checked {
    pub delta_id: String,
    pub draft: Option<Draft>,
    pub files: Vec<Diagnostic>,
}

#[derive(Debug, Serialize)]
pub struct Diagnostic {
    pub path: String,
    pub language: String,
    pub digest: String,
    pub executable: bool,
    pub issue: Option<SyntaxIssue>,
}

// The full input for this action is exactly these files. After binding,
// even a late read has no database, repository or mutable name to consult.
struct Input {
    delta_id: String,
    draft: Option<Draft>,
    files: Vec<File>,
}

struct File {
    path: String,
    executable: bool,
    parse: Arc<Parse>,
}

type ParseResult = Result<Option<SyntaxIssue>, &'static str>;

// The bundled parser sees only the grammar and byte stream. Metadata
// belongs to each occurrence, even when multiple occurrences share a parse.
struct Parse {
    language: LangKind,
    text: FrozenText,
    result: OnceLock<ParseResult>,
}

impl File {
    fn new(path: String, language: LangKind, text: FrozenText) -> Self {
        Self {
            path,
            executable: text.executable,
            parse: Arc::new(Parse {
                language,
                text,
                result: OnceLock::new(),
            }),
        }
    }
}

// A digest match is a candidate. Compare the actual bytes even when a
// draft splits them into different extents than the saved file.
fn same_bytes(left: &FrozenText, right: &FrozenText) -> bool {
    let mut offset = 0;
    loop {
        let a = left.chunk_at(offset);
        let b = right.chunk_at(offset);
        let n = a.len().min(b.len());
        if n == 0 {
            return a.is_empty() && b.is_empty();
        }
        if a[..n] != b[..n] {
            return false;
        }
        offset += n;
    }
}

fn refuse(message: impl Into<String>) -> ProjectError {
    ProjectError::Backend(message.into())
}

enum Target {
    Saved(String),
    Draft(Draft),
}

fn bind(
    root: &Path,
    store: &VepoStore,
    repo: &gix::Repository,
    paths: &[(String, LangKind)],
    target: &Target,
) -> Result<Input, ProjectError> {
    let (id, draft, reader) = match target {
        Target::Saved(id) => (HashId(id.clone()), None, None),
        Target::Draft(d) => {
            let reader = store.draft_reader(&d.name)?;
            if reader.head.token != d.token {
                return Err(refuse("draft token is stale"));
            }
            (reader.head.base.clone(), Some(d), Some(reader))
        }
    };
    // The store is authoritative for the exact ID. Incremental rows can
    // regroup operations by path, so reserializing a hydrated Delta isn't
    // an integrity check. Validate the selected objects as we read them.
    let delta = store.get_delta(&id)?;
    if delta.has_conflicts() {
        return Err(refuse("unresolved conflicts"));
    }
    vepo_direct::source::open_tree(repo, &delta.base.git_oid)?;
    vepo_direct::validate_namespace(root, &delta)?;
    let view = VirtualView::for_delta(root, &delta, store.cas());
    let mut files = Vec::with_capacity(paths.len());
    for (path, lang) in paths {
        let doc = document(path, reader.as_ref(), || view.leaf(path))?;
        if doc.size() > u32::MAX as usize {
            return Err(refuse("file exceeds Tree-sitter byte range"));
        }
        files.push(File::new(path.clone(), *lang, doc.freeze()?));
    }
    Ok(Input {
        delta_id: id.0,
        draft: draft.cloned(),
        files,
    })
}

impl Input {
    fn check(self, parser: &impl Fn(LangKind, &FrozenText) -> ParseResult) -> Outcome {
        let mut files = Vec::with_capacity(self.files.len());
        for File {
            path,
            executable,
            parse,
        } in self.files
        {
            let language = parse.language;
            let issue = match parse.result.get_or_init(|| parser(language, &parse.text)) {
                Ok(issue) => issue,
                Err(message) => {
                    return Outcome::Unavailable {
                        delta_id: Some(self.delta_id),
                        draft: self.draft,
                        error: format!("{path}: {message}"),
                    }
                }
            };
            files.push(Diagnostic {
                path,
                language: format!("{language:?}"),
                digest: parse.text.digest.to_hex().to_string(),
                executable,
                issue: issue.clone(),
            });
        }
        let result = Checked {
            delta_id: self.delta_id,
            draft: self.draft,
            files,
        };
        if result.files.iter().any(|f| f.issue.is_some()) {
            Outcome::ParseError(result)
        } else {
            Outcome::Clean(result)
        }
    }
}

fn check_batch(
    mut inputs: Vec<Result<Input, Outcome>>,
    parser: impl Fn(LangKind, &FrozenText) -> ParseResult + Sync,
) -> Result<Vec<Outcome>, String> {
    // Bind every input independently before sharing. Missing objects,
    // stale drafts and other acquisition errors never acquire a cache hit.
    let mut shared = HashMap::new();
    for input in inputs.iter_mut().flatten() {
        for file in &mut input.files {
            let parse = &mut file.parse;
            let key = (std::mem::discriminant(&parse.language), parse.text.digest);
            let candidate = shared.entry(key).or_insert_with(|| Arc::clone(parse));
            if !Arc::ptr_eq(candidate, parse) && same_bytes(&candidate.text, &parse.text) {
                *parse = Arc::clone(candidate);
            }
        }
    }
    drop(shared);
    // Two workers at most. Each parse is lazy so a parser failure still
    // short-circuits subsequent paths in that variant, in request order.
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(inputs.len().min(2))
        .build()
        .map_err(|e| e.to_string())?;
    Ok(pool.install(|| {
        inputs
            .into_par_iter()
            .map(|input| input.map_or_else(|e| e, |input| input.check(&parser)))
            .collect()
    }))
}

pub fn run(root: &Path, request: Request) -> Result<Report, String> {
    if request.paths.is_empty() || (request.deltas.is_empty() && request.drafts.is_empty()) {
        return Err("supply a saved Delta ID or guarded draft and at least one path".into());
    }
    let full = |s: &str| {
        s.len() == 64
            && s.bytes()
                .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
    };
    if request.deltas.iter().any(|id| !full(id))
        || request
            .drafts
            .iter()
            .any(|d| d.name.is_empty() || !full(&d.token))
    {
        return Err("expected full lowercase 64-hex Delta IDs or NAME=TOKEN drafts".into());
    }
    let mut paths = Vec::new();
    for path in request.paths {
        if vepo_core::validate_rel_path(&path).as_deref() != Ok(path.as_str())
            || vepo_core::is_slot_marker_path(&path)
        {
            return Err(format!("invalid source path: {path:?}"));
        }
        let lang = LangKind::from_path(&path)
            .ok_or_else(|| format!("unsupported syntax language: {path}"))?;
        paths.push((path, lang));
    }
    let inputs = {
        let store = VepoStore::open_readonly(root.join(".vepo")).map_err(|e| e.to_string())?;
        let _guard = store.acquire_pub_lock().map_err(|e| e.to_string())?;
        let repo =
            gix::open_opts(root, gix::open::Options::isolated()).map_err(|e| e.to_string())?;
        request
            .deltas
            .into_iter()
            .map(Target::Saved)
            .chain(request.drafts.into_iter().map(Target::Draft))
            .map(|target| {
                bind(root, &store, &repo, &paths, &target).map_err(|e| {
                    let (delta_id, draft) = match target {
                        Target::Saved(id) => (Some(id), None),
                        Target::Draft(d) => (None, Some(d)),
                    };
                    Outcome::Unavailable {
                        delta_id,
                        draft,
                        error: e.to_string(),
                    }
                })
            })
            .collect::<Vec<_>>()
    };
    Ok(Report {
        tool: "tree-sitter",
        results: check_batch(inputs, syntax_issue)?,
    })
}

#[cfg(test)]
mod tests;

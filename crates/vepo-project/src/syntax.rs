//! A syntax diagnostic has a closed input list. There is no command, path
//! discovery, implicit checkout, checkpoint, or verification record.
use crate::ProjectError;
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::{HashMap, VecDeque};
use std::path::Path;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, OnceLock};
use vepo_core::store::drafts::FrozenText;
use vepo_core::{HashId, VepoStore};
use vepo_direct::{drafts::document, PinnedRepo};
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
    /// Without `files` the entire input could not be opened. With `files`
    /// only the listed paths failed, and `error` names each of them.
    Unavailable {
        delta_id: Option<String>,
        draft: Option<Draft>,
        error: String,
        #[serde(skip_serializing_if = "Option::is_none")]
        files: Option<Vec<Entry>>,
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

/// One requested path of a partly unavailable input, in request order.
#[derive(Debug, Serialize)]
#[serde(untagged)]
pub enum Entry {
    Checked(Diagnostic),
    Unavailable { path: String, error: String },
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
    files: Vec<Result<File, Lost>>,
}

// A path whose own source could not be acquired. It has no bytes, so it
// can neither share a parse nor reach the session cache.
struct Lost {
    path: String,
    error: String,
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

fn freeze(doc: vepo_core::store::drafts::Document<'_>) -> Result<FrozenText, ProjectError> {
    if doc.size() > u32::MAX as usize {
        return Err(refuse("file exceeds Tree-sitter byte range"));
    }
    Ok(doc.freeze()?)
}

struct DraftFiles {
    base: HashId,
    // Only absence permits fallback. A bad draft block remains a per-path error.
    edits: Vec<Result<Option<FrozenText>, ProjectError>>,
}

fn freeze_draft(
    store: &VepoStore,
    paths: &[(String, LangKind)],
    draft: &Draft,
) -> Result<DraftFiles, ProjectError> {
    let reader = store.draft_reader(&draft.name)?;
    if reader.head.token != draft.token {
        return Err(refuse("draft token is stale"));
    }
    // Keep one snapshot for all manifests and their lazy blocks. Release it
    // before any Git or CAS lookup. The caller's publication guard protects
    // the immutable base even if someone removes the draft in the meantime.
    let edits = paths
        .iter()
        .map(|(path, _)| {
            reader
                .file(path)
                .map_err(vepo_direct::DirectError::from)?
                .map(freeze)
                .transpose()
        })
        .collect();
    Ok(DraftFiles {
        base: reader.head.base,
        edits,
    })
}

fn bind(
    store: &VepoStore,
    repo: &PinnedRepo<'_>,
    paths: &[(String, LangKind)],
    target: &Target,
) -> Result<Input, ProjectError> {
    let (id, draft, edits) = match target {
        Target::Saved(id) => (HashId(id.clone()), None, Vec::new()),
        Target::Draft(d) => {
            let frozen = freeze_draft(store, paths, d)?;
            (frozen.base, Some(d), frozen.edits)
        }
    };
    let mut edits = edits.into_iter();
    // The store is authoritative for the exact ID. Incremental rows can
    // regroup operations by path, so reserializing a hydrated Delta isn't
    // an integrity check. Validate the selected objects as we read them.
    let delta = store.get_delta(&id)?;
    if delta.has_conflicts() {
        return Err(refuse("unresolved conflicts"));
    }
    let mut view = repo.view(&delta, store.cas())?;
    // From here on a failure concerns one path. Its siblings stay readable.
    let mut read = |path: &String, lang: LangKind| -> Result<File, ProjectError> {
        let text = match edits.next() {
            Some(Ok(Some(text))) => text,
            Some(Err(e)) => return Err(e),
            Some(Ok(None)) | None => freeze(document(path, None, || view.leaf(path))?)?,
        };
        Ok(File::new(path.clone(), lang, text))
    };
    let files = paths
        .iter()
        .map(|(path, lang)| {
            read(path, *lang).map_err(|e| Lost {
                path: path.clone(),
                error: e.to_string(),
            })
        })
        .collect();
    Ok(Input {
        delta_id: id.0,
        draft: draft.cloned(),
        files,
    })
}

impl Input {
    fn check(self, parser: &impl Fn(LangKind, &FrozenText) -> ParseResult) -> Outcome {
        let mut entries = Vec::with_capacity(self.files.len());
        for file in self.files {
            let lost = |path, error| Entry::Unavailable { path, error };
            let File {
                path,
                executable,
                parse,
            } = match file {
                Ok(file) => file,
                Err(Lost { path, error }) => {
                    entries.push(lost(path, error));
                    continue;
                }
            };
            let language = parse.language;
            entries.push(
                match parse.result.get_or_init(|| parser(language, &parse.text)) {
                    Ok(issue) => Entry::Checked(Diagnostic {
                        path,
                        language: format!("{language:?}"),
                        digest: parse.text.digest.to_hex().to_string(),
                        executable,
                        issue: issue.clone(),
                    }),
                    Err(message) => lost(path, (*message).into()),
                },
            );
        }
        let errors: Vec<_> = entries
            .iter()
            .filter_map(|entry| match entry {
                Entry::Unavailable { path, error } => Some(format!("{path}: {error}")),
                Entry::Checked(_) => None,
            })
            .collect();
        if !errors.is_empty() {
            return Outcome::Unavailable {
                delta_id: Some(self.delta_id),
                draft: self.draft,
                error: errors.join("; "),
                files: Some(entries),
            };
        }
        let result = Checked {
            delta_id: self.delta_id,
            draft: self.draft,
            files: entries
                .into_iter()
                .filter_map(|entry| match entry {
                    Entry::Checked(file) => Some(file),
                    Entry::Unavailable { .. } => None,
                })
                .collect(),
        };
        if result.files.iter().any(|f| f.issue.is_some()) {
            Outcome::ParseError(result)
        } else {
            Outcome::Clean(result)
        }
    }
}

// Retain compact copies, never a draft's backing blocks. The entry
// limit also bounds metadata for very small and empty files.
const MAX_ENTRIES: usize = 256;
const MAX_BYTES: usize = 16 * 1024 * 1024;

struct Cached {
    language: LangKind,
    digest: blake3::Hash,
    bytes: Box<[u8]>,
    issue: Option<SyntaxIssue>,
}

impl Cached {
    fn matches(&self, parse: &Parse) -> bool {
        if self.language != parse.language || self.digest != parse.text.digest {
            return false;
        }
        let mut offset = 0;
        loop {
            let chunk = parse.text.chunk_at(offset);
            if chunk.is_empty() {
                return offset == self.bytes.len();
            }
            if !self.bytes[offset..].starts_with(chunk) {
                return false;
            }
            offset += chunk.len();
        }
    }
}

/// Reuses only completed parser diagnostics. Each request must still
/// authenticate all its sources, including previously checked revisions.
#[derive(Default)]
pub struct Session {
    entries: VecDeque<Cached>,
    bytes: usize,
    pool: Option<rayon::ThreadPool>,
    created_pool: bool,
}

impl Session {
    /// Number of worker pools created by the most recent request.
    pub fn pools_created(&self) -> usize {
        usize::from(self.created_pool)
    }

    /// Returns the ordinary report and the number of actual parser calls.
    pub fn run(&mut self, root: &Path, request: Request) -> Result<(Report, usize), String> {
        self.created_pool = false;
        let calls = AtomicUsize::new(0);
        let results = check_batch(bind_request(root, request)?, Some(self), |lang, text| {
            calls.fetch_add(1, Ordering::Relaxed);
            syntax_issue(lang, text)
        })?;
        Ok((
            Report {
                tool: "tree-sitter",
                results,
            },
            calls.into_inner(),
        ))
    }

    fn remember(&mut self, parse: &Parse) {
        // Never retain parser failures. Unread paths have no parse at all.
        let Some(Ok(issue)) = parse.result.get() else {
            return;
        };
        if !parse.text.chunk_at(MAX_BYTES).is_empty() {
            return;
        }
        let mut bytes = Vec::new();
        loop {
            let chunk = parse.text.chunk_at(bytes.len());
            if chunk.is_empty() {
                break;
            }
            bytes.extend_from_slice(chunk);
        }
        while self.entries.len() >= MAX_ENTRIES || self.bytes + bytes.len() > MAX_BYTES {
            self.bytes -= self.entries.pop_front().unwrap().bytes.len();
        }
        self.bytes += bytes.len();
        self.entries.push_back(Cached {
            language: parse.language,
            digest: parse.text.digest,
            bytes: bytes.into_boxed_slice(),
            issue: issue.clone(),
        });
    }
}

fn check_batch(
    mut inputs: Vec<Result<Input, Outcome>>,
    mut session: Option<&mut Session>,
    parser: impl Fn(LangKind, &FrozenText) -> ParseResult + Sync,
) -> Result<Vec<Outcome>, String> {
    // Bind every input independently before sharing. Missing objects,
    // stale drafts and other acquisition errors never acquire a cache hit,
    // whether they cost an entire input or one of its paths.
    let mut shared = HashMap::new();
    let mut misses = Vec::new();
    for input in inputs.iter_mut().flatten() {
        for file in input.files.iter_mut().flatten() {
            let parse = &mut file.parse;
            let key = (std::mem::discriminant(&parse.language), parse.text.digest);
            let candidate = shared.entry(key).or_insert_with(|| {
                if let Some(cache) = session.as_deref() {
                    if let Some(hit) = cache.entries.iter().find(|entry| entry.matches(parse)) {
                        parse
                            .result
                            .set(Ok(hit.issue.clone()))
                            .expect("freshly bound parse");
                    } else {
                        misses.push(Arc::clone(parse));
                    }
                }
                Arc::clone(parse)
            });
            if !Arc::ptr_eq(candidate, parse) && same_bytes(&candidate.text, &parse.text) {
                *parse = Arc::clone(candidate);
            }
        }
    }
    drop(shared);
    // Two workers at most. Each parse is lazy and shared, so a parser
    // failure costs only the paths with those bytes.
    let check =
        |input: Result<Input, Outcome>| input.map_or_else(|e| e, |input| input.check(&parser));
    // An all-hit session request needs no worker handoff.
    let results = if inputs.len() <= 1 || (session.is_some() && misses.is_empty()) {
        inputs.into_iter().map(check).collect()
    } else {
        let build = || {
            rayon::ThreadPoolBuilder::new()
                .num_threads(2)
                .build()
                .map_err(|e| e.to_string())
        };
        let parallel = || inputs.into_par_iter().map(check).collect();
        if let Some(cache) = session.as_deref_mut() {
            let pool = match &mut cache.pool {
                Some(pool) => pool,
                slot @ None => {
                    let pool = slot.insert(build()?);
                    cache.created_pool = true;
                    pool
                }
            };
            pool.install(parallel)
        } else {
            build()?.install(parallel)
        }
    };
    if let Some(cache) = session {
        for parse in misses {
            cache.remember(&parse);
        }
    }
    Ok(results)
}

pub fn run(root: &Path, request: Request) -> Result<Report, String> {
    Ok(Report {
        tool: "tree-sitter",
        results: check_batch(bind_request(root, request)?, None, syntax_issue)?,
    })
}

fn bind_request(root: &Path, request: Request) -> Result<Vec<Result<Input, Outcome>>, String> {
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
        let repo = PinnedRepo::open(root).map_err(|e| e.to_string())?;
        request
            .deltas
            .into_iter()
            .map(Target::Saved)
            .chain(request.drafts.into_iter().map(Target::Draft))
            .map(|target| {
                bind(&store, &repo, &paths, &target).map_err(|e| {
                    let (delta_id, draft) = match target {
                        Target::Saved(id) => (Some(id), None),
                        Target::Draft(d) => (None, Some(d)),
                    };
                    Outcome::Unavailable {
                        delta_id,
                        draft,
                        error: e.to_string(),
                        files: None,
                    }
                })
            })
            .collect::<Vec<_>>()
    };
    Ok(inputs)
}

#[test]
fn draft_snapshot_ends_before_saved_files_are_resolved() {
    use vepo_core::store::drafts::{Buffer, Change, Document, Updates};
    use vepo_core::{BaseRef, Provenance};

    let dir = tempfile::tempdir().unwrap();
    let store = VepoStore::init(dir.path()).unwrap();
    let base = store
        .create_root_delta(
            "seed",
            BaseRef {
                repo_root: dir.path().display().to_string(),
                git_oid: "fixture".into(),
            },
            vec![],
            Provenance::new("test", "base"),
            false,
        )
        .unwrap();
    let store = VepoStore::open_drafts(dir.path()).unwrap();
    let head = store.start_draft("task", &base.id).unwrap();
    let update = Document::flat(Buffer {
        data: b"fn old() {}".to_vec(),
        executable: true,
    })
    .unwrap()
    .edit(&[(3, 6, "new".into())])
    .unwrap();
    let updates = Updates::from([("edited.rs".into(), update)]);
    let changed = store
        .change_draft("task", &head.token, Change::Edit(&updates))
        .unwrap();
    let draft = Draft {
        name: head.name,
        token: changed[0].token.clone(),
    };
    let paths = [
        ("saved.rs".into(), LangKind::Rust),
        ("edited.rs".into(), LangKind::Rust),
    ];
    let frozen = freeze_draft(&store, &paths, &draft).unwrap();
    // Another transaction on this very connection must succeed while the
    // captured bytes are still in use. No Git repository is available yet.
    store
        .change_draft("task", &draft.token, Change::Undo)
        .unwrap();
    assert!(
        matches!(freeze_draft(&store, &paths, &draft), Err(ProjectError::Backend(msg)) if msg == "draft token is stale")
    );
    assert_eq!(frozen.base, base.id);
    assert!(matches!(frozen.edits[0], Ok(None)));
    let text = frozen.edits[1].as_ref().unwrap().as_ref().unwrap();
    assert!(text.executable);
    assert_eq!(
        text.digest.to_hex().as_str(),
        HashId::from_bytes(b"fn new() {}").as_str()
    );
}

#[cfg(test)]
mod tests;

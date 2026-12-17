//! A syntax diagnostic has a closed input list. There is no command, path
//! discovery, implicit checkout, checkpoint, or verification record.
use crate::reconcile::source::{project_from, Leaf};
use crate::ProjectError;
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::path::Path;
use vepo_core::store::drafts::{Buffer, Document, FrozenText};
use vepo_core::{HashId, VepoStore};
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
    files: Vec<(String, LangKind, FrozenText)>,
}

fn refuse(message: impl Into<String>) -> ProjectError {
    ProjectError::Backend(message.into())
}

// A successful Git object decode alone does not establish object identity.
// Verify every edge on a selected path including the commit and parent trees.
fn object(repo: &gix::Repository, oid: gix::ObjectId) -> Result<gix::Object<'_>, ProjectError> {
    let obj = repo.find_object(oid).map_err(|e| refuse(e.to_string()))?;
    if gix::objs::compute_hash(oid.kind(), obj.kind, &obj.data) != oid {
        return Err(refuse(format!("Git object integrity failure: {oid}")));
    }
    Ok(obj)
}

fn read(repo: &gix::Repository, mut tree: gix::ObjectId, path: &str) -> Result<Leaf, ProjectError> {
    let mut names = path.split('/').peekable();
    while let Some(name) = names.next() {
        let dir = object(repo, tree)?
            .try_into_tree()
            .map_err(|e| refuse(e.to_string()))?;
        let Some(entry) = dir
            .lookup_entry([name])
            .map_err(|e| refuse(e.to_string()))?
        else {
            return Ok(Leaf::Absent);
        };
        let mode = entry.mode();
        if names.peek().is_some() {
            // A Delta can delete a parent leaf and add a child in its place.
            if !mode.is_tree() {
                return Ok(Leaf::Absent);
            }
            tree = entry.object_id();
            continue;
        }
        if mode.is_tree() {
            return Ok(Leaf::Absent);
        }
        if !mode.is_blob() && !mode.is_link() {
            return Err(refuse(format!("unsupported Git entry at {path}")));
        }
        let blob = object(repo, entry.object_id())?
            .try_into_blob()
            .map_err(|e| refuse(e.to_string()))?;
        return Ok(if mode.is_link() {
            Leaf::Link(blob.data.to_vec())
        } else {
            Leaf::File(blob.data.to_vec(), mode.is_executable())
        });
    }
    Err(refuse("missing file name"))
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
    let oid = gix::ObjectId::from_hex(delta.base.git_oid.as_bytes())
        .map_err(|_| refuse("expected a pinned Git commit"))?;
    let commit = object(repo, oid)?
        .try_into_commit()
        .map_err(|e| refuse(e.to_string()))?;
    let tree = commit
        .tree_id()
        .map_err(|e| refuse(e.to_string()))?
        .detach();
    vepo_direct::validate_namespace(root, &delta)?;
    let mut files = Vec::with_capacity(paths.len());
    for (path, lang) in paths {
        let edited = reader.as_ref().map(|r| r.file(path)).transpose()?.flatten();
        let doc = if let Some(doc) = edited {
            doc
        } else {
            let ops: Vec<_> = delta
                .ops
                .iter()
                .filter(|op| op.path == *path)
                .cloned()
                .collect();
            match project_from(path, &ops, store.cas(), |source| read(repo, tree, source))? {
                Leaf::File(data, executable) => Document::flat(Buffer { data, executable })?,
                Leaf::Link(_) => {
                    return Err(refuse(format!("symlink is not a source file: {path}")))
                }
                Leaf::Absent => return Err(refuse(format!("file not found: {path}"))),
            }
        };
        if doc.size() > u32::MAX as usize {
            return Err(refuse("file exceeds Tree-sitter byte range"));
        }
        files.push((path.clone(), *lang, doc.freeze()?));
    }
    Ok(Input {
        delta_id: id.0,
        draft: draft.cloned(),
        files,
    })
}

impl Input {
    fn check(self) -> Outcome {
        let mut files = Vec::new();
        for (path, language, file) in self.files {
            let issue = match syntax_issue(language, &file) {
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
                digest: file.digest.to_hex().to_string(),
                executable: file.executable,
                issue,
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
    // At most two variants run at once. Ordered collection preserves input identity.
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(inputs.len().min(2))
        .build()
        .map_err(|e| e.to_string())?;
    let results = pool.install(|| {
        inputs
            .into_par_iter()
            .map(|input| input.map_or_else(|e| e, Input::check))
            .collect()
    });
    Ok(Report {
        tool: "tree-sitter",
        results,
    })
}

#[cfg(test)]
mod tests;

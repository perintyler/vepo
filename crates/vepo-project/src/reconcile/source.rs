//! Typed Git and Delta projection shared by rebase and native checkouts.
//! Read only pinned objects. No working tree or index fallback.
use super::{valid_path, Entry};
use crate::ProjectError;

type Result<T> = std::result::Result<T, ProjectError>;
fn refuse(s: impl Into<String>) -> ProjectError {
    ProjectError::Backend(s.into())
}

#[derive(Debug, PartialEq, Eq)]
pub enum Leaf {
    Absent,
    File(Vec<u8>, bool),
    Link(Vec<u8>),
}

impl Leaf {
    pub fn entry(&self) -> Entry {
        match self {
            Leaf::Absent => Entry::Absent,
            Leaf::File(bytes, executable) => Entry::File {
                content: blake3::hash(bytes),
                executable: *executable,
            },
            Leaf::Link(target) => Entry::Symlink {
                target: blake3::hash(target),
            },
        }
    }

    /// Lift the actual file type and mode relative to the pinned Git leaf.
    /// Link -> regular file needs a whole blob even for identical bytes.
    pub fn lift_from(
        self,
        path: &str,
        original: &Self,
        store: &vepo_core::VepoStore,
    ) -> Result<Vec<vepo_core::DeltaOp>> {
        use vepo_core::{DeltaOp, HashId, OpKind, OpTier};
        if &self == original {
            return Ok(Vec::new());
        }
        let whole = |op| {
            vec![DeltaOp {
                path: path.to_owned(),
                tier: OpTier::Blob,
                key: "file:*".into(),
                op,
            }]
        };
        let (edited, executable) = match self {
            Leaf::Link(raw) => {
                let target = String::from_utf8(raw)
                    .map_err(|_| refuse(format!("non-UTF-8 link at {path}")))?;
                return Ok(whole(OpKind::PutSymlink { target }));
            }
            Leaf::File(bytes, exec) => (Some(bytes), exec),
            Leaf::Absent => (None, false),
        };
        let (base, mode) = match original {
            Leaf::Absent => (None, false),
            Leaf::File(bytes, exec) => (Some(bytes.as_slice()), *exec),
            Leaf::Link(raw) => {
                if let Some(bytes) = &edited {
                    return Ok(whole(OpKind::PutBlob {
                        blob: store.put_blob(bytes)?,
                        executable,
                        base_hash: Some(HashId::from_bytes(raw).0),
                    }));
                }
                (Some(raw.as_slice()), false)
            }
        };
        Ok(vepo_lift::lift_file_with_mode(
            path,
            base,
            edited.as_deref(),
            mode,
            executable,
            store.cas(),
        )?)
    }

    fn link(target: Vec<u8>, path: &str) -> Result<Self> {
        if target.is_empty() || target.contains(&0) {
            return Err(refuse(format!("invalid symlink target at {path}")));
        }
        Ok(Leaf::Link(target))
    }
}

pub(crate) fn open_tree<'a>(repo: &'a gix::Repository, oid: &str) -> Result<gix::Tree<'a>> {
    gix::ObjectId::from_hex(oid.as_bytes())
        .ok()
        .and_then(|oid| repo.find_object(oid).ok())
        .and_then(|object| object.try_into_commit().ok())
        .and_then(|commit| commit.tree().ok())
        .ok_or_else(|| refuse("unable to open base tree for projection"))
}

pub(crate) fn read_leaf(tree: &gix::Tree<'_>, path: &str) -> Result<Leaf> {
    if !valid_path(path) {
        return Err(refuse(format!("invalid source path {path:?}")));
    }
    let Some(entry) = tree
        .lookup_entry_by_path(path)
        .map_err(|e| refuse(e.to_string()))?
    else {
        return Ok(Leaf::Absent);
    };
    let mode = entry.mode();
    if !mode.is_blob() && !mode.is_link() {
        return Err(refuse(format!("unsupported Git entry {path}")));
    }
    let blob = entry.object().map_err(|e| refuse(e.to_string()))?;
    if mode.is_link() {
        Leaf::link(blob.data.to_vec(), path)
    } else {
        Ok(Leaf::File(blob.data.to_vec(), mode.is_executable()))
    }
}

/// An authoritative Git base, including file type. A missing object or
/// unreadable tree must never masquerade as a deletion.
pub struct Base<'a> {
    tree: gix::Tree<'a>,
    cas: &'a vepo_core::CasStore,
}

impl<'a> Base<'a> {
    pub fn open(
        repo: &'a gix::Repository,
        oid: &str,
        cas: &'a vepo_core::CasStore,
    ) -> Result<Self> {
        let tree = open_tree(repo, oid)?;
        Ok(Self { tree, cas })
    }

    /// An absent leaf under an upstream link or file is not an available path.
    /// gix returns None for both a missing and a non-directory ancestor.
    pub fn check_parents(&self, path: &str) -> Result<()> {
        for (i, _) in path.match_indices('/') {
            let parent = &path[..i];
            match self
                .tree
                .lookup_entry_by_path(parent)
                .map_err(|e| refuse(e.to_string()))?
            {
                None => break,
                Some(entry) if entry.mode().is_tree() => (),
                Some(_) => {
                    return Err(refuse(format!(
                        "cannot project {path} under non-directory {parent}"
                    )))
                }
            }
        }
        Ok(())
    }

    pub fn project(&self, path: &str, ops: &[vepo_core::DeltaOp]) -> Result<Leaf> {
        project_from(path, ops, self.cas, |source| read_leaf(&self.tree, source))
    }
}

pub(crate) fn project_from(
    path: &str,
    ops: &[vepo_core::DeltaOp],
    cas: &vepo_core::CasStore,
    read: impl FnOnce(&str) -> Result<Leaf>,
) -> Result<Leaf> {
    use vepo_core::OpKind;
    let mut rename = None;
    let mut edits = Vec::new();
    for op in ops {
        if let OpKind::RenameFile { from } = &op.op {
            if rename.replace(from.as_str()).is_some() {
                return Err(refuse(format!("ambiguous rename at {path}")));
            }
        } else {
            edits.push(op.clone());
        }
    }
    let source = rename.unwrap_or(path);
    if !valid_path(source) || !valid_path(path) {
        return Err(refuse(format!("invalid source path {path:?}")));
    }
    let base = read(source)?;
    if edits.is_empty() {
        if rename.is_some() && base == Leaf::Absent {
            return Err(refuse(format!("missing rename source {source}")));
        }
        return Ok(base);
    }
    let (bytes, exec, link) = match base {
        Leaf::Absent => (None, false, false),
        Leaf::Link(bytes) => (Some(bytes), false, true),
        Leaf::File(bytes, exec) => (Some(bytes), exec, false),
    };
    // Link replacements are whole leaves. Never send them through a
    // byte-only file projection or combine them with partial edits.
    if let [edit] = edits.as_slice() {
        if let OpKind::PutSymlink { target } = &edit.op {
            return Leaf::link(target.as_bytes().to_vec(), path);
        }
    }
    if edits
        .iter()
        .any(|op| matches!(op.op, OpKind::PutSymlink { .. }))
        || (link
            && (edits.len() != 1
                || !matches!(edits[0].op, OpKind::DeleteFile | OpKind::PutBlob { .. })))
    {
        return Err(refuse(format!("ambiguous symlink edit at {path}")));
    }
    Ok(
        match vepo_lift::project_file(path, bytes.as_deref(), exec, &edits, cas)? {
            None => Leaf::Absent,
            Some((bytes, exec)) => Leaf::File(bytes, exec),
        },
    )
}

pub use gix::open as open_repo;

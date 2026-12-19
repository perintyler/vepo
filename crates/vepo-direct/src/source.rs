//! One typed projection of a path at a pinned revision. Ownership of a live
//! directory, its index and the lifetime of retained input bytes belong to callers.
use crate::{edit::invalid as refuse, open_cached_gix_repo, DirectError};
use std::{collections::HashMap, fs, path::Path};
use vepo_core::{validate_rel_path, DeltaOp, OpKind};

type Result<T> = std::result::Result<T, DirectError>;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Kind {
    Absent,
    Directory,
    File(bool),
    Link,
    Submodule,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Leaf {
    Absent,
    File(Vec<u8>, bool),
    Link(Vec<u8>),
}

impl Leaf {
    /// Legacy byte reads, including literal link targets. Never dereference a link.
    pub fn into_file(self) -> Option<(Vec<u8>, bool)> {
        match self {
            Self::Absent => None,
            Self::File(data, x) => Some((data, x)),
            Self::Link(target) => Some((target, false)),
        }
    }

    pub fn into_link(self) -> Result<Option<std::path::PathBuf>> {
        let Self::Link(target) = self else {
            return Ok(None);
        };
        #[cfg(unix)]
        {
            use std::os::unix::ffi::OsStringExt;
            Ok(Some(std::ffi::OsString::from_vec(target).into()))
        }
        #[cfg(not(unix))]
        {
            Ok(Some(
                String::from_utf8(target)
                    .map_err(|_| refuse("unsupported link encoding"))?
                    .into(),
            ))
        }
    }
    /// Lift the actual file type and mode relative to the pinned Git leaf.
    /// Link -> regular file needs a whole blob even for identical bytes.
    pub fn lift_from(
        &self,
        path: &str,
        original: &Self,
        store: &vepo_core::VepoStore,
    ) -> Result<Vec<vepo_core::DeltaOp>> {
        use vepo_core::{DeltaOp, HashId, OpKind, OpTier};
        if self == original {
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
                let target = String::from_utf8(raw.clone())
                    .map_err(|_| refuse(format!("non-UTF-8 link at {path}")))?;
                return Ok(whole(OpKind::PutSymlink { target }));
            }
            Leaf::File(bytes, exec) => (Some(bytes.as_slice()), *exec),
            Leaf::Absent => (None, false),
        };
        let (base, mode) = match original {
            Leaf::Absent => (None, false),
            Leaf::File(bytes, exec) => (Some(bytes.as_slice()), *exec),
            Leaf::Link(raw) => {
                if let Some(bytes) = edited {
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
            edited,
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

fn valid_path(path: &str) -> bool {
    validate_rel_path(path).as_deref() == Ok(path)
}

pub fn rename<'a>(ops: &'a [DeltaOp], path: &str) -> Result<Option<(&'a DeltaOp, &'a str)>> {
    let mut rename = None;
    for op in ops {
        if op.path != path {
            return Err(refuse(format!("operation for {} at {path}", op.path)));
        }
        if let OpKind::RenameFile { from } = &op.op {
            if !valid_path(from) || from == path || rename.replace((op, from.as_str())).is_some() {
                return Err(refuse(format!("ambiguous rename at {path}")));
            }
        }
    }
    Ok(rename)
}

/// Read and authenticate an object before using its contents.
pub fn object(repo: &gix::Repository, oid: gix::ObjectId) -> Result<gix::Object<'_>> {
    let obj = repo
        .find_object(oid)
        .map_err(|e| refuse(format!("missing Git object {oid}: {e}")))?;
    if gix::objs::compute_hash(oid.kind(), obj.kind, &obj.data) != oid {
        return Err(refuse(format!("Git object integrity failure: {oid}")));
    }
    Ok(obj)
}

/// Read an authenticated Git tree by object ID.
pub fn tree(repo: &gix::Repository, oid: gix::ObjectId) -> Result<gix::Tree<'_>> {
    object(repo, oid)?
        .try_into_tree()
        .map_err(|_| refuse(format!("expected Git tree {oid}")))
}

pub fn open_tree<'a>(repo: &'a gix::Repository, oid: &str) -> Result<gix::Tree<'a>> {
    let oid = gix::ObjectId::from_hex(oid.as_bytes())
        .map_err(|_| refuse("expected a pinned Git commit"))?;
    let commit = object(repo, oid)?
        .try_into_commit()
        .map_err(|_| refuse(format!("expected Git commit {oid}")))?;
    tree(
        repo,
        commit
            .tree_id()
            .map_err(|e| refuse(e.to_string()))?
            .detach(),
    )
}

const DESCENDANT_TREE_LIMIT: usize = 128;
const DESCENDANT_TREE_BYTES: usize = 4 * 1024 * 1024;

/// Authenticated root and bounded descendant trees for a single pinned input.
pub(crate) struct PinnedTree<'repo> {
    root: gix::Tree<'repo>,
    descendants: DescendantTrees<'repo>,
}

impl<'repo> PinnedTree<'repo> {
    pub(crate) fn new(root: gix::Tree<'repo>) -> Self {
        Self {
            root,
            descendants: DescendantTrees::default(),
        }
    }

    pub(crate) fn read_leaf(&mut self, path: &str) -> Result<Leaf> {
        read_leaf_from(&self.root, path, Some(&mut self.descendants))
    }

    #[cfg(test)]
    pub(crate) fn cached_descendants(&self) -> usize {
        self.descendants.trees.len()
    }
}

#[derive(Default)]
struct DescendantTrees<'repo> {
    trees: HashMap<gix::ObjectId, gix::Tree<'repo>>,
    bytes: usize,
}

type TreeEntry = (gix::objs::tree::EntryMode, gix::ObjectId);

fn entry(tree: &gix::Tree<'_>, name: &str) -> Result<Option<TreeEntry>> {
    tree.lookup_entry([name])
        .map(|entry| entry.map(|entry| (entry.mode(), entry.object_id())))
        .map_err(|e| refuse(e.to_string()))
}

impl<'repo> DescendantTrees<'repo> {
    fn entry(
        &mut self,
        repo: &'repo gix::Repository,
        id: gix::ObjectId,
        name: &str,
    ) -> Result<Option<TreeEntry>> {
        if let Some(cached) = self.trees.get(&id) {
            return entry(cached, name);
        }
        let tree = tree(repo, id)?;
        let found = entry(&tree, name)?;
        let bytes = tree.data.capacity();
        if self.trees.len() < DESCENDANT_TREE_LIMIT && bytes <= DESCENDANT_TREE_BYTES - self.bytes {
            self.bytes += bytes;
            self.trees.insert(id, tree);
        }
        Ok(found)
    }
}

// Walk the exact components. Verify tree edges even for metadata-only reads.
// A prefix leaf means no child in this base. The namespace check separately
// requires deleting that leaf before introducing a child.
fn lookup<'repo, T>(
    root: &gix::Tree<'repo>,
    path: &str,
    mut descendants: Option<&mut DescendantTrees<'repo>>,
    select: impl FnOnce(&gix::Repository, Kind, Option<gix::ObjectId>) -> Result<T>,
) -> Result<T> {
    if !valid_path(path) {
        return Err(refuse(format!("invalid source path {path:?}")));
    }
    let mut descendant = None;
    let mut remaining = path;
    loop {
        let (name, tail) = remaining.split_once('/').unwrap_or((remaining, ""));
        let found = match (descendant, descendants.as_deref_mut()) {
            (None, _) => entry(root, name)?,
            (Some(id), Some(cache)) => cache.entry(root.repo, id, name)?,
            (Some(id), None) => entry(&tree(root.repo, id)?, name)?,
        };
        let Some((mode, id)) = found else {
            return select(root.repo, Kind::Absent, None);
        };
        if tail.is_empty() {
            let kind = if mode.is_tree() {
                Kind::Directory
            } else if mode.is_link() {
                Kind::Link
            } else if mode.is_commit() {
                Kind::Submodule
            } else if mode.is_blob() {
                Kind::File(mode.is_executable())
            } else {
                return Err(refuse(format!("unsupported Git mode at {path}")));
            };
            return select(root.repo, kind, Some(id));
        }
        if mode.is_commit() {
            let prefix = &path[..path.len() - tail.len() - 1];
            let modules = root.repo.git_dir().join("modules").join(prefix);
            for candidate in root
                .repo
                .work_dir()
                .map(|d| d.join(prefix))
                .into_iter()
                .chain([modules])
            {
                if let Ok(sub) = gix::open_opts(candidate, gix::open::Options::isolated()) {
                    if let Ok(subtree) = open_tree(&sub, &id.to_string()) {
                        return lookup(&subtree, tail, None, select);
                    }
                }
            }
            return Err(refuse(format!("missing pinned submodule {prefix} at {id}")));
        }
        if !mode.is_tree() {
            return select(root.repo, Kind::Absent, None);
        }
        descendant = Some(id);
        remaining = tail;
    }
}

pub fn kind_at(tree: &gix::Tree<'_>, path: &str) -> Result<Kind> {
    lookup(tree, path, None, |_, kind, _| Ok(kind))
}

/// A directory has no leaf bytes. Callers constructing source trees must
/// validate the complete namespace before displacing any directory.
pub fn read_leaf(root: &gix::Tree<'_>, path: &str) -> Result<Leaf> {
    read_leaf_from(root, path, None)
}

fn read_leaf_from<'repo>(
    root: &gix::Tree<'repo>,
    path: &str,
    descendants: Option<&mut DescendantTrees<'repo>>,
) -> Result<Leaf> {
    lookup(root, path, descendants, |repo, kind, id| {
        let bytes = || {
            let blob = object(repo, id.ok_or_else(|| refuse("missing Git blob ID"))?)?
                .try_into_blob()
                .map_err(|_| refuse(format!("expected Git blob at {path}")))?;
            Ok::<_, DirectError>(blob.data.to_vec())
        };
        match kind {
            Kind::Absent | Kind::Directory => Ok(Leaf::Absent),
            Kind::Submodule => Err(refuse(format!("unsupported Git entry at {path}"))),
            Kind::Link => Leaf::link(bytes()?, path),
            Kind::File(exec) => Ok(Leaf::File(bytes()?, exec)),
        }
    })
}

/// Resolve a whole batch against one pin, preserving order. A missing object
/// or unsupported entry must fail the entire read before a caller restores paths.
pub fn read_leaves(root: &Path, oid: &str, paths: &[String]) -> Result<Vec<Leaf>> {
    read_batch(root, oid, paths, read_leaf)
}

pub(crate) fn read_batch<T: Send>(
    root: &Path,
    oid: &str,
    paths: &[String],
    resolve: impl Fn(&gix::Tree<'_>, &str) -> Result<T> + Sync,
) -> Result<Vec<T>> {
    use rayon::prelude::*;
    let repo = repo(root)?.into_sync();
    let chunks: Result<Vec<Vec<T>>> = paths
        .par_chunks(64)
        .map_init(
            || repo.to_thread_local(),
            |local, paths| {
                let tree = open_tree(local, oid)?;
                paths.iter().map(|path| resolve(&tree, path)).collect()
            },
        )
        .collect();
    Ok(chunks?.into_iter().flatten().collect())
}

pub fn read_base_with_repo(repo: &gix::Repository, oid: &str, path: &str) -> Result<Leaf> {
    read_leaf(&open_tree(repo, oid)?, path)
}

pub fn base_kind_with_repo(repo: &gix::Repository, oid: &str, path: &str) -> Result<Kind> {
    kind_at(&open_tree(repo, oid)?, path)
}

pub(crate) fn pinned(oid: Option<&str>) -> Option<&str> {
    oid.filter(|s| !matches!(*s, "" | "0000" | "UNBORN"))
}

pub(crate) fn require_repo(root: &Path) -> Result<()> {
    if !root.join(".git").exists() {
        return Err(refuse("missing repository for pinned Git base"));
    }
    Ok(())
}

pub(crate) fn repo(root: &Path) -> Result<gix::Repository> {
    require_repo(root)?;
    open_cached_gix_repo(root).ok_or_else(|| refuse("cannot open Git repository"))
}

pub fn base_kind(root: &Path, oid: Option<&str>, path: &str) -> Result<Kind> {
    if let Some(oid) = pinned(oid) {
        return base_kind_with_repo(&repo(root)?, oid, path);
    }
    if !valid_path(path) {
        return Err(refuse(format!("invalid source path {path:?}")));
    }
    // Only explicit live or unborn inputs have filesystem semantics.
    let mut file = root.to_path_buf();
    let mut names = path.split('/').peekable();
    while let Some(name) = names.next() {
        file.push(name);
        let m = match fs::symlink_metadata(&file) {
            Ok(m) => m,
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(Kind::Absent),
            Err(e) => return Err(e.into()),
        };
        if names.peek().is_some() {
            if !m.is_dir() {
                return Ok(Kind::Absent);
            }
        } else if m.is_dir() {
            return Ok(Kind::Directory);
        } else if m.is_symlink() {
            return Ok(Kind::Link);
        } else if m.is_file() {
            return Ok(Kind::File(crate::is_executable(&file)));
        } else {
            return Err(refuse(format!("unsupported entry at {path}")));
        }
    }
    Err(refuse("missing path"))
}

pub fn read_base(root: &Path, oid: Option<&str>, path: &str) -> Result<Leaf> {
    if let Some(oid) = pinned(oid) {
        return read_base_with_repo(&repo(root)?, oid, path);
    }
    match base_kind(root, None, path)? {
        Kind::File(x) => Ok(Leaf::File(fs::read(root.join(path))?, x)),
        Kind::Link => Leaf::link(
            fs::read_link(root.join(path))?
                .as_os_str()
                .as_encoded_bytes()
                .to_vec(),
            path,
        ),
        Kind::Absent | Kind::Directory => Ok(Leaf::Absent),
        Kind::Submodule => Err(refuse("unsupported live submodule")),
    }
}

pub fn project_from(
    path: &str,
    ops: &[DeltaOp],
    cas: &vepo_core::CasStore,
    read: impl FnOnce(&str) -> Result<Leaf>,
) -> Result<Leaf> {
    let rename = rename(ops, path)?;
    let source = rename.map(|(_, from)| from).unwrap_or(path);
    if !valid_path(path) {
        return Err(refuse(format!("invalid source path {path:?}")));
    }
    let filtered;
    let edits = if rename.is_some() {
        filtered = ops
            .iter()
            .filter(|op| !matches!(op.op, OpKind::RenameFile { .. }))
            .cloned()
            .collect::<Vec<_>>();
        filtered.as_slice()
    } else {
        ops
    };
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
    if let [edit] = edits {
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
        match vepo_lift::project_file(path, bytes.as_deref(), exec, edits, cas)? {
            None => Leaf::Absent,
            Some((bytes, exec)) => Leaf::File(bytes, exec),
        },
    )
}

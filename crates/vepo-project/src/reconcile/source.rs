//! Typed Git and Delta projection shared by rebase and native checkouts.
//! Read only pinned objects. No working tree or index fallback.
use super::{valid_path, Entry};
use crate::ProjectError;

type Result<T> = std::result::Result<T, ProjectError>;
fn refuse(s: impl Into<String>) -> ProjectError {
    ProjectError::Backend(s.into())
}

pub use vepo_direct::source::Leaf;
use vepo_direct::source::{self, Kind};

/// Disk observation and reconciliation use the same typed leaf, with
/// project-local fingerprints for comparisons and journals.
pub trait LeafEntry {
    fn entry(&self) -> Entry;
}
impl LeafEntry for Leaf {
    fn entry(&self) -> Entry {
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
}

pub(crate) fn open_tree<'a>(repo: &'a gix::Repository, oid: &str) -> Result<gix::Tree<'a>> {
    Ok(source::open_tree(repo, oid)?)
}

pub(crate) fn read_leaf(tree: &gix::Tree<'_>, path: &str) -> Result<Leaf> {
    if !valid_path(path) {
        return Err(refuse(format!("invalid source path {path:?}")));
    }
    Ok(source::read_leaf(tree, path)?)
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
            match source::kind_at(&self.tree, parent)? {
                Kind::Absent => break,
                Kind::Directory => (),
                _ => {
                    return Err(refuse(format!(
                        "cannot project {path} under non-directory {parent}"
                    )))
                }
            }
        }
        Ok(())
    }

    pub fn project(&self, path: &str, ops: &[vepo_core::DeltaOp]) -> Result<Leaf> {
        if !valid_path(path) {
            return Err(refuse(format!("invalid source path {path:?}")));
        }
        Ok(source::project_from(path, ops, self.cas, |name| {
            if !valid_path(name) {
                return Err(vepo_direct::DirectError::InvalidEdit(format!(
                    "invalid source path {name:?}"
                )));
            }
            source::read_leaf(&self.tree, name)
        })?)
    }
}

pub use gix::open as open_repo;

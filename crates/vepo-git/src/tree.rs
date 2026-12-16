//! The only translation from a virtual view to a publishable Git tree.
//! The editor can silently displace another leaf. Check the actual tree diff
//! against the resolved edits before returning its ID to any commit writer.
use crate::{GitError, VirtualView};
use gix::{object::tree::EntryKind as Kind, objs::TreeRefIter, ObjectId, Repository, Tree};
use std::{collections::BTreeMap, process::Command};
use tempfile::NamedTempFile;

pub(super) fn error(e: impl std::fmt::Display) -> GitError {
    GitError::GitCmd(format!("building Git candidate: {e}"))
}

#[derive(Clone, Copy, PartialEq, Eq)]
struct Leaf {
    kind: Kind,
    id: ObjectId,
}

fn project(
    repo: &Repository,
    view: &VirtualView<'_>,
    path: &str,
) -> Result<Option<Leaf>, GitError> {
    let (kind, id) = if let Some(target) = view.projected_link(path)? {
        (
            Kind::Link,
            repo.write_blob(target.as_os_str().as_encoded_bytes()),
        )
    } else if let Some((bytes, executable)) = view.read_file(path)? {
        (
            if executable {
                Kind::BlobExecutable
            } else {
                Kind::Blob
            },
            repo.write_blob(bytes),
        )
    } else {
        return Ok(None);
    };
    Ok(Some(Leaf {
        kind,
        id: id.map_err(error)?.detach(),
    }))
}

// A directory has no leaf at its own path. Its children are independently
// protected by the diff, including children absent from the Delta's base.
fn leaf(tree: &Tree<'_>, path: &str) -> Result<Option<Leaf>, GitError> {
    let Some(entry) = tree.lookup_entry(path.split('/')).map_err(error)? else {
        return Ok(None);
    };
    let kind = entry.mode().kind();
    if kind == Kind::Commit {
        return Err(error(format!("unsupported gitlink at {path:?}")));
    }
    Ok((kind != Kind::Tree).then(|| Leaf {
        kind,
        id: entry.object_id(),
    }))
}

fn merge(
    repo: &Repository,
    path: &str,
    base: Option<Leaf>,
    tip: Option<Leaf>,
    proposed: Option<Leaf>,
) -> Result<Option<Leaf>, GitError> {
    if tip == base || tip == proposed {
        return Ok(proposed);
    }
    if proposed == base {
        return Ok(tip);
    }
    let conflict = || {
        GitError::GitCmd(format!(
            "append conflict on `{path}`: incompatible changes on branch tip and Delta"
        ))
    };
    let (Some(base), Some(tip), Some(delta)) = (base, tip, proposed) else {
        return Err(conflict());
    };
    if [base, tip, delta]
        .iter()
        .any(|entry| entry.kind == Kind::Link)
    {
        return Err(conflict());
    }

    // Only ordinary files have independently mergeable bytes and execute bit.
    let kind = if delta.kind == base.kind {
        tip.kind
    } else {
        delta.kind
    };
    let id = if tip.id == delta.id || tip.id == base.id {
        delta.id
    } else if delta.id == base.id {
        tip.id
    } else {
        let file = |id| -> Result<NamedTempFile, GitError> {
            let tmp = NamedTempFile::new()?;
            std::fs::write(tmp.path(), &repo.find_blob(id).map_err(error)?.data)?;
            Ok(tmp)
        };
        let (a, b, c) = (file(tip.id)?, file(base.id)?, file(delta.id)?);
        let merged = Command::new("git")
            .args(["merge-file", "-p"])
            .args([a.path(), b.path(), c.path()])
            .output()?;
        if !merged.status.success() {
            return Err(conflict());
        }
        repo.write_blob(merged.stdout).map_err(error)?.detach()
    };
    Ok(Some(Leaf { kind, id }))
}

fn commit_tree<'a>(repo: &'a Repository, oid: &str) -> Result<Tree<'a>, GitError> {
    let id = ObjectId::from_hex(oid.as_bytes()).map_err(error)?;
    repo.find_commit(id).map_err(error)?.tree().map_err(error)
}

#[derive(Clone, Copy)]
pub(super) enum Basis<'a> {
    /// The view alone determines the result.
    Delta(&'a str),
    /// Merge individual changes onto an independently advanced tip.
    Append { base: &'a str, tip: &'a str },
    /// The caller has already integrated the tip. Protect untouched entries
    /// from both parents without attempting a second merge.
    Integrated { base: &'a str, tip: &'a str },
}

pub(super) fn build(
    repo: &Repository,
    view: &VirtualView<'_>,
    basis: Basis<'_>,
) -> Result<ObjectId, GitError> {
    let (seed, base) = match basis {
        Basis::Delta(base) | Basis::Integrated { base, .. } => (commit_tree(repo, base)?, None),
        Basis::Append { base, tip } => (commit_tree(repo, tip)?, Some(commit_tree(repo, base)?)),
    };
    let mut edits = BTreeMap::new();
    for path in view.touched_paths() {
        let mut desired = project(repo, view, &path)?;
        if let Some(base) = &base {
            desired = merge(
                repo,
                &path,
                leaf(base, &path)?,
                leaf(&seed, &path)?,
                desired,
            )?;
        }
        edits.insert(path, desired);
    }

    // Apply all leaf removals before additions so a complete directory/file
    // transition works in either direction, regardless of operation order.
    let mut editor = seed.edit().map_err(error)?;
    for (path, entry) in &edits {
        if entry.is_none() && leaf(&seed, path)?.is_some() {
            editor.remove(path).map_err(error)?;
        }
    }
    for (path, entry) in &edits {
        if let Some(entry) = entry {
            editor.upsert(path, entry.kind, entry.id).map_err(error)?;
        }
    }
    let id = editor.write().map_err(error)?.detach();
    let candidate = repo.find_tree(id).map_err(error)?;
    if let Basis::Integrated { tip, .. } = basis {
        verify(repo, &commit_tree(repo, tip)?, &candidate, edits.clone())
            .map_err(|e| error(format!("refusing --append --merge-parent: {e}")))?;
    }
    verify(repo, &seed, &candidate, edits)?;
    Ok(id)
}

fn verify(
    repo: &Repository,
    seed: &Tree<'_>,
    candidate: &Tree<'_>,
    mut edits: BTreeMap<String, Option<Leaf>>,
) -> Result<(), GitError> {
    use gix::diff::tree::{recorder::Change, Recorder, State};
    let mut diff = Recorder::default();
    gix::diff::tree(
        TreeRefIter::from_bytes(&seed.data),
        TreeRefIter::from_bytes(&candidate.data),
        State::default(),
        repo,
        &mut diff,
    )
    .map_err(error)?;

    for change in diff.records {
        let (path, mode, id) = match change {
            Change::Modification {
                previous_entry_mode,
                ref path,
                ..
            } if previous_entry_mode.kind() == Kind::Commit => {
                return Err(error(format!("unsupported gitlink at {path:?}")))
            }
            Change::Deletion {
                path, entry_mode, ..
            } => (path, entry_mode, None),
            Change::Addition {
                path,
                entry_mode,
                oid,
                ..
            }
            | Change::Modification {
                path,
                entry_mode,
                oid,
                ..
            } => (path, entry_mode, Some(oid)),
        };
        if mode.is_tree() {
            continue;
        }
        if mode.kind() == Kind::Commit {
            return Err(error(format!("unsupported gitlink at {path:?}")));
        }
        let actual = id.map(|id| Leaf {
            kind: mode.kind(),
            id,
        });
        let name = std::str::from_utf8(&path).map_err(error)?;
        if edits.remove(name) != Some(actual) {
            return Err(error(format!(
                "path conflict: unexpected change to {name:?}"
            )));
        }
    }
    // A requested edit absent from the diff is valid only if already satisfied.
    for (path, expected) in edits {
        if leaf(candidate, &path)? != expected {
            return Err(error(format!(
                "path conflict: candidate cannot represent {path:?}"
            )));
        }
    }
    Ok(())
}

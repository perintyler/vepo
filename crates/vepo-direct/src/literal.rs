//! Sequential literal edits. A later item sees the bytes staged by earlier
//! items, unlike a range splice whose coordinates refer to one input.
use super::{source, DirectError, FileEdit, PinnedRepo, VirtualView};
use serde::{Deserialize, Deserializer};
use std::{collections::BTreeMap, path::Path};
use vepo_core::{validate_rel_path, Delta, HashId, Provenance, VepoStore};

// Missing optional fields use serde's default. Explicit null is not a string
// and must never turn a precondition into an unconditional write.
fn string<'de, D: Deserializer<'de>>(d: D) -> Result<Option<String>, D::Error> {
    String::deserialize(d).map(Some)
}

fn bytes<'de, D: Deserializer<'de>>(d: D) -> Result<Option<Vec<u8>>, D::Error> {
    String::deserialize(d).map(|s| Some(s.into_bytes()))
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Edit {
    pub path: String,
    #[serde(default, deserialize_with = "string")]
    pub expected_digest: Option<String>,
    #[serde(default, deserialize_with = "bytes")]
    pub content: Option<Vec<u8>>,
    #[serde(default, deserialize_with = "string")]
    pub replace: Option<String>,
    #[serde(default, deserialize_with = "string")]
    pub with: Option<String>,
    #[serde(default)]
    pub all: bool,
}

pub fn resolve(
    store: &VepoStore,
    target: &str,
    expected: Option<&str>,
) -> Result<Delta, DirectError> {
    let d = store.resolve(target)?;
    if let Some(id) = expected {
        if d.id.as_str() != id {
            return Err(DirectError::InvalidEdit(format!(
                "STALE_READ: delta `{target}` moved (expected delta_id {id}, found {})",
                d.id
            )));
        }
    }
    Ok(d)
}

pub fn check_digest(path: &str, current: Option<&[u8]>, expected: &str) -> Result<(), DirectError> {
    let actual = current
        .map(|b| HashId::from_bytes(b).0)
        .unwrap_or_else(|| "<missing>".into());
    if actual != expected {
        return Err(DirectError::InvalidEdit(format!(
            "STALE_READ: file `{path}` changed since read (expected digest {expected}, found {actual})"
        )));
    }
    Ok(())
}

fn stage(
    mut read: impl FnMut(&str) -> Result<source::Leaf, DirectError>,
    staged: &mut BTreeMap<String, Vec<u8>>,
    item: Edit,
) -> Result<(), DirectError> {
    let path = validate_rel_path(&item.path)?;
    let current = if item.expected_digest.is_some() || item.replace.is_some() {
        match staged.remove(&path) {
            Some(bytes) => Some(bytes),
            None => read(&path)?.into_file().map(|(bytes, _)| bytes),
        }
    } else {
        None
    };
    if let Some(expected) = item.expected_digest {
        check_digest(&path, current.as_deref(), &expected)?;
    }
    let bytes = match (item.content, item.replace, item.with) {
        (Some(bytes), None, None) if !item.all => bytes,
        (None, Some(needle), Some(with)) => {
            let bytes = current.ok_or_else(|| {
                DirectError::InvalidEdit(format!("file not found in delta: {path}"))
            })?;
            let text = std::str::from_utf8(&bytes).map_err(|_| {
                DirectError::InvalidEdit(format!(
                    "cannot use `replace` on a non-UTF-8 binary file `{path}`"
                ))
            })?;
            // Preserve the established non-overlapping literal match convention.
            let count = text.matches(&needle).count();
            if count == 0 {
                return Err(DirectError::InvalidEdit(format!(
                    "`replace` target text not found in {path}"
                )));
            }
            if count > 1 && !item.all {
                return Err(DirectError::InvalidEdit(format!(
                    "`replace` matched {count} times in {path}, use --all or set `all` to true"
                )));
            }
            text.replace(&needle, &with).into_bytes()
        }
        _ => {
            return Err(DirectError::InvalidEdit(format!(
                "edit for `{path}` requires either `content` alone or `replace` and `with`"
            )))
        }
    };
    staged.insert(path, bytes);
    Ok(())
}

fn stage_all(
    mut read: impl FnMut(&str) -> Result<source::Leaf, DirectError>,
    items: Vec<Edit>,
) -> Result<BTreeMap<String, Vec<u8>>, DirectError> {
    let mut staged = BTreeMap::new();
    for (index, item) in items.into_iter().enumerate() {
        stage(&mut read, &mut staged, item).map_err(|e| match e {
            DirectError::InvalidEdit(message) => {
                DirectError::InvalidEdit(format!("{message} (edit[{index}])"))
            }
            other => other,
        })?;
    }
    Ok(staged)
}

fn file_edits(staged: &BTreeMap<String, Vec<u8>>) -> impl Iterator<Item = FileEdit<'_>> {
    staged.iter().map(|(path, bytes)| FileEdit {
        path,
        bytes: Some(bytes),
        executable: None,
    })
}

/// Prepare a validated child without saving a Delta or moving a ref.
/// Lifting may write CAS blobs. Hold the store publication lock from
/// before the first variant until the entire group is committed.
pub fn prepare_variant(
    store: &VepoStore,
    repo: &Path,
    parent: &Delta,
    items: Vec<Edit>,
    provenance: Provenance,
) -> Result<Delta, DirectError> {
    let repo = variant_repo(repo, parent)?;
    let mut prepare = variant_preparer(&repo, store, parent)?;
    prepare(items, provenance)
}

pub(super) fn variant_repo<'a>(
    root: &'a Path,
    parent: &Delta,
) -> Result<PinnedRepo<'a>, DirectError> {
    if source::pinned(Some(&parent.base.git_oid)).is_none() {
        return Err(DirectError::InvalidEdit(
            "variants require a pinned Git commit".into(),
        ));
    }
    Ok(PinnedRepo {
        root,
        repo: source::repo(root)?,
    })
}

/// All children have the same authenticated Git base and parent operations.
/// Only the staged edits and resulting namespace are specific to each child.
pub(super) fn variant_preparer<'a>(
    repo: &'a PinnedRepo<'a>,
    store: &'a VepoStore,
    parent: &'a Delta,
) -> Result<impl FnMut(Vec<Edit>, Provenance) -> Result<Delta, DirectError> + 'a, DirectError> {
    let view = VirtualView::for_delta(repo.root, parent, store.cas());
    let mut tree = source::PinnedTree::new(source::open_tree(&repo.repo, &parent.base.git_oid)?);
    Ok(move |items, provenance| {
        let staged = stage_all(
            |path| {
                source::project_from(path, view.operations(path), store.cas(), |origin| {
                    tree.read_leaf(origin)
                })
            },
            items,
        )?;
        let next = view.lift_edits(store, parent, file_edits(&staged), provenance, |origin| {
            tree.read_leaf(origin)
        })?;
        super::namespace::validate_from(view.repo_root(), &next, Some(tree.root()))?;
        Ok(next)
    })
}

/// Stage first, publish once against the originally resolved parent, and
/// return the final buffers for callers that report digests.
pub fn apply(
    store: &VepoStore,
    repo: &Path,
    target: &str,
    parent: &Delta,
    items: Vec<Edit>,
    provenance: Provenance,
) -> Result<(Delta, BTreeMap<String, Vec<u8>>), DirectError> {
    let view = VirtualView::for_delta(repo, parent, store.cas());
    let staged = stage_all(|path| view.leaf(path), items)?;
    let next = VirtualView::edit_files(
        store,
        repo,
        parent,
        Some(target),
        file_edits(&staged),
        provenance,
    )?;
    Ok((next, staged))
}

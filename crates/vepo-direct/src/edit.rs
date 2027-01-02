//! The final typed file state for one edit transaction. Callers may resolve
//! sequential text replacements differently, but must lift and publish once.
use super::*;
use source::{Kind, Leaf};

pub struct FileEdit<'a> {
    pub path: &'a str,
    pub bytes: Option<&'a [u8]>,
    pub executable: Option<bool>,
}

pub(crate) fn invalid(message: impl Into<String>) -> DirectError {
    std::io::Error::new(std::io::ErrorKind::InvalidInput, message.into()).into()
}

impl VirtualView<'_> {
    pub fn edit_files<'a>(
        store: &VepoStore,
        repo: &Path,
        parent: &Delta,
        target: Option<&str>,
        edits: impl IntoIterator<Item = FileEdit<'a>>,
        provenance: Provenance,
    ) -> Result<Delta, DirectError> {
        let view = VirtualView::for_delta(repo, parent, store.cas());
        let _guard = store.acquire_pub_lock()?;
        let next = view.lift_edits(store, parent, edits, provenance, |origin| {
            source::read_base(view.repo_root(), view.base_oid(), origin)
        })?;
        publish(store, repo, parent, target, next)
    }

    /// Lift under the caller's publication lock. Validate the resulting
    /// namespace before publishing, even when staging multiple variants.
    pub(super) fn lift_edits<'a>(
        &self,
        store: &VepoStore,
        parent: &Delta,
        edits: impl IntoIterator<Item = FileEdit<'a>>,
        provenance: Provenance,
        mut read_base: impl FnMut(&str) -> Result<Leaf, DirectError>,
    ) -> Result<Delta, DirectError> {
        let mut touched = BTreeSet::new();
        let mut additions = Vec::new();
        for edit in edits {
            let path = validate_rel_path(edit.path)?;
            if vepo_core::is_slot_marker_path(&path) {
                return Err(invalid("reserved Slot marker"));
            }
            if !touched.insert(path.clone()) {
                return Err(invalid(format!("duplicate final edit at {path}")));
            }
            let start = additions.len();
            let (base, desired) = if let Some(data) = edit.bytes {
                let ops = self.operations(&path);
                let current = source::project_from(&path, ops, self.cas, &mut read_base)?;
                let current_mode = match &current {
                    Leaf::Link(_) => {
                        return Err(invalid(format!(
                            "cannot edit symlink {path} as a regular file"
                        )))
                    }
                    Leaf::File(_, exec) => *exec,
                    Leaf::Absent => false,
                };
                // With no operations the current leaf is the authenticated
                // Git base itself. Live inputs must still be read at lift time.
                let base = if ops.is_empty() && source::pinned(self.base_oid()).is_some() {
                    current
                } else {
                    drop(current);
                    let origin = match source::rename(ops, &path)? {
                        Some((op, original)) => {
                            additions.push(op.clone());
                            original
                        }
                        None => &path,
                    };
                    read_base(origin)?
                };
                (
                    base,
                    Leaf::File(data.to_vec(), edit.executable.unwrap_or(current_mode)),
                )
            } else {
                // Removing a moved leaf cancels its edge. The destination's
                // own Git entry (if any) must stay masked.
                (read_base(&path)?, Leaf::Absent)
            };
            additions.extend(desired.lift_from(&path, &base, store)?);
            let actual =
                source::project_from(&path, &additions[start..], store.cas(), |_| Ok(base))?;
            if actual != desired {
                return Err(invalid(format!("lossy edit at {path}")));
            }
        }
        if touched.is_empty() {
            return Err(invalid("empty edit transaction"));
        }
        let mut ops: Vec<_> = parent
            .ops
            .iter()
            .filter(|op| !touched.contains(&op.path))
            .cloned()
            .collect();
        ops.extend(additions);
        Ok(Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            ops,
            parent.conflicts.clone(),
            provenance,
        ))
    }

    pub(super) fn import_target(
        &self,
        path: &str,
    ) -> Result<(Option<DeltaOp>, Option<bool>), DirectError> {
        if vepo_core::is_slot_marker_path(path) {
            return Err(invalid("reserved Slot marker"));
        }
        let ops = self.operations(path);
        let edge = source::rename(ops, path)?;
        // Preserve the metadata-only path for streaming imports. No old
        // contents are required to replace an entire large regular file.
        let mut kind = source::base_kind(
            self.repo_root(),
            self.base_oid(),
            edge.map_or(path, |(_, p)| p),
        )?;
        for op in ops {
            kind = match op.op {
                OpKind::PutBlob { executable, .. } => Kind::File(executable),
                OpKind::PutSymlink { .. } => Kind::Link,
                OpKind::DeleteFile => Kind::Absent,
                _ => kind,
            };
        }
        let mode = match kind {
            Kind::File(x) => Some(x),
            Kind::Link => {
                return Err(invalid(format!(
                    "cannot edit symlink {path} as a regular file"
                )))
            }
            Kind::Submodule => return Err(invalid(format!("cannot edit submodule {path}"))),
            Kind::Absent | Kind::Directory => None,
        };
        Ok((edge.map(|(op, _)| op.clone()), mode))
    }
}

/// Regular edits, large imports and renames publish through the same check
/// and atomic conditional ref update.
pub(super) fn publish(
    store: &VepoStore,
    repo: &Path,
    parent: &Delta,
    target: Option<&str>,
    next: Delta,
) -> Result<Delta, DirectError> {
    namespace::validate(repo, &next)?;
    if let Some(name) = target {
        store.put_delta_and_cas_ref(&next, name, &parent.id)?;
    } else {
        store.put_delta(&next)?;
    }
    Ok(next)
}

/// Resolve one conflict on an existing named Delta. Never turn a read-only
/// ID or prefix into a new ref, and never advance a ref that moved meanwhile.
pub fn resolve_named_conflict(
    store: &VepoStore,
    repo: &Path,
    target: &str,
    cid: &str,
    side: Option<usize>,
    drop_it: bool,
    provenance: Provenance,
) -> Result<Delta, DirectError> {
    let _guard = store.acquire_pub_lock()?;
    let parent = store
        .resolve_ref_delta(target)?
        .ok_or_else(|| invalid("conflict resolution requires an existing named Delta"))?;
    let mut matches = parent
        .conflicts
        .iter()
        .filter(|c| c.id.as_str() == cid || c.id.short() == cid);
    let conflict = matches
        .next()
        .ok_or_else(|| invalid("conflict ID not found on delta"))?;
    if matches.next().is_some() {
        return Err(invalid("ambiguous conflict ID, specify the full ID"));
    }
    let next = match (side, drop_it) {
        (Some(index), false) => {
            vepo_core::resolve_conflict_side(&parent, conflict.id.as_str(), index, provenance)
                .ok_or_else(|| invalid("side index out of range"))?
        }
        (None, true) => {
            vepo_core::resolve_conflict(&parent, conflict.id.as_str(), None, provenance)
                .ok_or_else(|| invalid("failed to resolve conflict"))?
        }
        _ => return Err(invalid("choose exactly one side or drop the conflict")),
    };
    publish(store, repo, &parent, Some(target), next)
}

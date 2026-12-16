//! The final typed file state for one edit transaction. Callers may resolve
//! sequential text replacements differently, but must lift and publish once.
use super::*;

pub struct FileEdit<'a> {
    pub path: &'a str,
    pub bytes: Option<&'a [u8]>,
    pub executable: Option<bool>,
}

pub(crate) fn invalid(message: impl Into<String>) -> DirectError {
    std::io::Error::new(std::io::ErrorKind::InvalidInput, message.into()).into()
}

struct Target<'a> {
    path: String,
    rename: Option<&'a DeltaOp>,
    source: String,
    mode: Option<bool>,
}

impl<'a> Target<'a> {
    fn resolve(view: &'a VirtualView<'_>, path: &str, writing: bool) -> Result<Self, DirectError> {
        let path = validate_rel_path(path)?;
        if vepo_core::is_slot_marker_path(&path) {
            return Err(invalid("reserved Slot marker"));
        }
        let mut source = path.clone();
        let mut rename = None;
        let mut mode = None;
        for op in view.ops_by_path.get(&path).into_iter().flatten() {
            match &op.op {
                OpKind::RenameFile { from } => {
                    if rename.replace(op).is_some() {
                        return Err(invalid(format!("multiple rename sources for {path}")));
                    }
                    source = validate_rel_path(from)?;
                }
                OpKind::PutBlob { executable, .. } => mode = Some(*executable),
                OpKind::DeleteFile => mode = Some(false),
                _ => {}
            }
        }
        if writing
            && (view.symlink_target(&path).is_some()
                || (can_use_git_base(view.repo_root(), view.base_oid())
                    && view.projected_link(&path)?.is_some()))
        {
            return Err(invalid(format!(
                "cannot edit symlink {path} as a regular file"
            )));
        }
        Ok(Self {
            path,
            rename,
            source,
            mode,
        })
    }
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
        let mut touched = BTreeSet::new();
        let mut additions = Vec::new();
        for edit in edits {
            let t = Target::resolve(&view, edit.path, edit.bytes.is_some())?;
            if !touched.insert(t.path.clone()) {
                return Err(invalid(format!("duplicate final edit at {}", t.path)));
            }
            let base = read_base_file(repo, view.base_oid(), &t.source)?;
            let base_bytes = base.as_ref().map(|(b, _)| b.as_slice());
            let base_mode = base.as_ref().is_some_and(|(_, mode)| *mode);
            let mode = edit.executable.or(t.mode).unwrap_or(base_mode);
            if let (Some(rename), Some(_)) = (t.rename, edit.bytes) {
                additions.push(rename.clone());
            }
            // A deleted or previously replaced Git link can become a regular file
            // even when its bytes equal the old target. Keep that type change explicit.
            let was_link = t.mode.is_some()
                && base.is_some()
                && can_use_git_base(repo, view.base_oid())
                && git_link_bytes(repo, &parent.base.git_oid, &t.source)?.is_some();
            let lifted = if was_link && edit.bytes.is_some() {
                vepo_lift::lift_file_with_mode(&t.path, None, edit.bytes, false, mode, store.cas())?
            } else {
                vepo_lift::lift_file_with_mode(
                    &t.path,
                    base_bytes,
                    edit.bytes,
                    base_mode,
                    mode,
                    store.cas(),
                )?
            };
            let actual = project_file(&t.path, base_bytes, base_mode, &lifted, store.cas())?;
            if actual.as_ref().map(|(data, exec)| (data.as_slice(), *exec))
                != edit.bytes.map(|data| (data, mode))
            {
                return Err(invalid(format!("lossy edit at {}", t.path)));
            }
            additions.extend(lifted);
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
        let next = Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            ops,
            parent.conflicts.clone(),
            provenance,
        );
        publish(store, repo, parent, target, next)
    }

    pub(super) fn import_target(
        &self,
        path: &str,
    ) -> Result<(Option<DeltaOp>, Option<bool>), DirectError> {
        let t = Target::resolve(self, path, true)?;
        let mode = match t.mode {
            Some(mode) => Some(mode),
            None if can_use_git_base(self.repo_root(), self.base_oid()) => {
                // Large imports must not inflate the old blob just to preserve its mode.
                let repo = open_cached_gix_repo(self.repo_root())
                    .ok_or_else(|| invalid("cannot open Git base"))?;
                let oid = gix::ObjectId::from_hex(self.base_oid().unwrap().as_bytes())
                    .map_err(|_| invalid("invalid Git base"))?;
                let commit = repo
                    .find_commit(oid)
                    .map_err(|_| invalid("missing Git commit"))?;
                let tree = commit.tree().map_err(|_| invalid("missing Git tree"))?;
                tree.lookup_entry_by_path(&t.source)
                    .map_err(|_| invalid("cannot read source mode"))?
                    .map(|entry| entry.mode().is_executable())
            }
            None => {
                let base = self.repo_root().join(t.source);
                base.is_file().then(|| is_executable(&base))
            }
        };
        Ok((t.rename.cloned(), mode))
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

//! A move transfers the current typed leaf. The rename edge describes
//! ancestry, not a request to delete its original path again.
use super::{edit, source, *};
use source::{Kind, Leaf};

impl VirtualView<'_> {
    /// Preserve explicit rename intent for future composition and check the
    /// transition against the very same parent before advancing its ref.
    #[allow(clippy::too_many_arguments)]
    pub fn rename_file(
        store: &VepoStore,
        parent: &Delta,
        ref_to_update: Option<&str>,
        from_path: &str,
        to_path: &str,
        author: &str,
        message: &str,
    ) -> Result<Delta, DirectError> {
        let from = validate_rel_path(from_path)?;
        let to = validate_rel_path(to_path)?;
        if from == to {
            return Err(edit::invalid(format!("cannot rename `{from}` onto itself")));
        }
        if vepo_core::is_slot_marker_path(&from) || vepo_core::is_slot_marker_path(&to) {
            return Err(edit::invalid("reserved Slot marker"));
        }
        let _guard = store.acquire_pub_lock()?;
        let root = Path::new(&parent.base.repo_root);
        let view = VirtualView::for_delta(root, parent, store.cas());
        let moved = view.leaf(&from)?;
        if moved == Leaf::Absent {
            return Err(std::io::Error::new(
                std::io::ErrorKind::NotFound,
                format!("cannot rename missing source `{from}`"),
            )
            .into());
        }
        if view.leaf(&to)? != Leaf::Absent {
            return Err(edit::invalid(format!(
                "rename destination already exists: {to}"
            )));
        }

        let source_ops = view.operations(&from);
        let origin = source::rename(source_ops, &from)?.map_or(from.as_str(), |(_, path)| path);
        // Projected paths are independent groups over one fixed Git base.
        // Only replace the two endpoints. In particular, an earlier move's
        // source may since have been independently restored.
        let mut ops: Vec<_> = parent
            .ops
            .iter()
            .filter(|op| op.path != from && op.path != to)
            .cloned()
            .collect();
        // Mask any leaf under the current source name. For an intermediate
        // name absent in Git, dropping its rename already makes it absent.
        if origin == from
            || matches!(
                source::base_kind(root, view.base_oid(), &from)?,
                Kind::File(_) | Kind::Link
            )
        {
            ops.push(DeltaOp {
                path: from.clone(),
                tier: vepo_core::OpTier::Blob,
                key: "file:*".into(),
                op: OpKind::DeleteFile,
            });
        }
        if origin != to {
            if ops
                .iter()
                .any(|op| matches!(&op.op, OpKind::RenameFile {from} if from == origin))
            {
                return Err(edit::invalid(format!("ambiguous second move of {origin}")));
            }
            ops.push(DeltaOp {
                path: to.clone(),
                tier: vepo_core::OpTier::Structural,
                key: format!("file:rename:{origin}"),
                op: OpKind::RenameFile {
                    from: origin.into(),
                },
            });
        }
        // Returning to the original name cancels the rename and its
        // deletion. Keep any intervening edits, including mode changes.
        for op in source_ops {
            if !matches!(op.op, OpKind::RenameFile { .. }) {
                let mut transferred = op.clone();
                transferred.path = to.clone();
                ops.push(transferred);
            }
        }
        let next = Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            ops,
            parent.conflicts.clone(),
            Provenance::new(author, message),
        );
        let result = VirtualView::for_delta(root, &next, store.cas());
        // Equal operation groups over the same pinned base prove identical
        // unrelated leaves without reading every unrelated blob.
        let unchanged =
            |(path, _): &(&String, &Vec<DeltaOp>)| path.as_str() != from && path.as_str() != to;
        if !view
            .ops_by_path
            .iter()
            .filter(unchanged)
            .eq(result.ops_by_path.iter().filter(unchanged))
            || result.leaf(&from)? != Leaf::Absent
            || result.leaf(&to)? != moved
        {
            return Err(edit::invalid(format!("lossy rename from {from} to {to}")));
        }
        edit::publish(store, root, parent, ref_to_update, next)
    }
}

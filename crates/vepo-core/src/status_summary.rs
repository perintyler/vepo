//! Saved ref inventory shared by CLI and MCP. Never infer ancestry, publication
//! or unsaved work from counts. One SQLite listing covers the ref snapshot.
use crate::{DeltaId, StoreError, VepoStore};
use serde::Serialize;
use std::{fmt, path::Path};

#[derive(Serialize)]
pub struct StatusSummary {
    summary: bool,
    repo: String,
    head: String,
    target_ref: String,
    target_oid: Option<String>,
    deltas: Vec<SavedRef>,
    skipped: &'static [&'static str],
}

#[derive(Serialize)]
struct SavedRef {
    name: String,
    delta_id: DeltaId,
    base_oid: String,
    ops: usize,
    conflicts: usize,
}

impl StatusSummary {
    pub fn load(
        root: &Path,
        store: &VepoStore,
        head: String,
        target_ref: String,
        target_oid: Option<String>,
    ) -> Result<Self, StoreError> {
        Self::load_with_cache(root, store, head, target_ref, target_oid, None)
    }

    pub fn load_with_cache(
        root: &Path,
        store: &VepoStore,
        head: String,
        target_ref: String,
        target_oid: Option<String>,
        cache: Option<&mut crate::store::InventoryCache>,
    ) -> Result<Self, StoreError> {
        let refs = store.list_ref_summaries_with_cache(cache)?;
        let mut deltas = Vec::with_capacity(refs.len());
        for row in refs {
            let delta = row.summary?;
            deltas.push(SavedRef {
                name: row.name,
                delta_id: row.id,
                base_oid: delta.base.git_oid,
                ops: delta.ops,
                conflicts: delta.conflicts,
            });
        }
        Ok(Self {
            summary: true,
            repo: root.display().to_string(),
            head,
            target_ref,
            target_oid,
            deltas,
            skipped: &[
                "ancestry",
                "landed",
                "radar",
                "slots",
                "unsaved_changes",
                "mounts",
            ],
        })
    }
}

impl fmt::Display for StatusSummary {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        writeln!(f, "Repo:   {} (HEAD {})", self.repo, self.head)?;
        writeln!(
            f,
            "Target: {} @ {}",
            self.target_ref,
            self.target_oid.as_deref().unwrap_or("unavailable locally")
        )?;
        writeln!(f, "Saved Deltas ({})", self.deltas.len())?;
        for d in &self.deltas {
            writeln!(
                f,
                "  {:<20} {}  base {}  ({} ops, {} saved conflicts)",
                d.name,
                d.delta_id.short(),
                d.base_oid,
                d.ops,
                d.conflicts
            )?;
        }
        write!(
            f,
            "Summary only. Skipped checks: {}",
            self.skipped.join(", ")
        )
    }
}

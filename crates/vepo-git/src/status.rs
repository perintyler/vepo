//! Classify saved changes against one pinned local HEAD per request.
use crate::ancestry::{base_relation, BaseRelation};
use std::{collections::BTreeMap, path::Path};
use vepo_core::{Delta, VepoStore};
use vepo_direct::VirtualView;

pub struct HeadStatus<'a> {
    root: &'a Path,
    store: &'a VepoStore,
    head: &'a str,
    relations: BTreeMap<String, BaseRelation>,
}

pub struct SavedStatus {
    pub relation: BaseRelation,
    pub landed: bool,
    pub behind_head: bool,
    pub rebase_recommended: bool,
}

impl<'a> HeadStatus<'a> {
    pub fn new(root: &'a Path, store: &'a VepoStore, head: &'a str) -> Self {
        Self {
            root,
            store,
            head,
            relations: BTreeMap::new(),
        }
    }

    pub fn classify(&mut self, delta: &Delta) -> SavedStatus {
        let relation = self
            .relations
            .entry(delta.base.git_oid.clone())
            .or_insert_with(|| base_relation(self.root, &delta.base.git_oid, self.head))
            .clone();
        let landed = saved_matches_head(self.root, self.store, delta, self.head, &relation);
        let behind_head = relation.is_behind() && !landed;
        SavedStatus {
            relation,
            landed,
            behind_head,
            rebase_recommended: behind_head && !delta.ops.is_empty(),
        }
    }
}

/// Status and explicit GC compare only saved edits with local HEAD.
/// This cannot establish publication or account for unsaved work.
fn saved_matches_head(
    root: &Path,
    store: &VepoStore,
    d: &Delta,
    head: &str,
    relation: &BaseRelation,
) -> bool {
    use vepo_direct::source::{self, Kind, Leaf};
    if !relation.is_behind() || d.ops.is_empty() || d.has_conflicts() {
        return false;
    }
    let view = VirtualView::for_delta(root, d, store.cas());
    let touched = view.touched_paths();
    !touched.is_empty()
        && touched.iter().all(|rel| match view.leaf(rel) {
            // A directory has no leaf bytes but is not an absent path.
            Ok(Leaf::Absent) => {
                matches!(source::base_kind(root, Some(head), rel), Ok(Kind::Absent))
            }
            Ok(saved) => {
                source::read_base(root, Some(head), rel).is_ok_and(|actual| actual == saved)
            }
            Err(_) => false,
        })
}

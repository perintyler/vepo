//! Classify saved changes against one pinned local HEAD per request.
use crate::ancestry::{base_relation, BaseRelation};
use std::{collections::BTreeMap, path::Path};
use vepo_core::{Delta, DeltaId, GcGuard, StoreError, VepoStore};
use vepo_direct::VirtualView;

/// One statement pins the name-to-ID mapping. Exclude collection until the
/// last saved Delta, ancestry and blob read, even if writers move those names.
/// Release before talking to Slot owners. GC already holds an exclusive guard
/// when it calls HeadStatus directly, so it must not acquire this snapshot.
pub struct SavedRefs {
    pub entries: Vec<(String, DeltaId)>,
    _guard: Option<GcGuard>,
}

impl SavedRefs {
    pub fn load(store: &VepoStore) -> Result<Self, StoreError> {
        // A freshly initialized empty store need not have a lock file. Avoid
        // creating one on a read-only status call. If a writer raced this
        // check and published a ref, re-read the list under the shared lock.
        if !store.vepo_dir().join("gc.lock").try_exists()? && store.list_refs()?.is_empty() {
            return Ok(Self {
                entries: Vec::new(),
                _guard: None,
            });
        }
        let guard = store.acquire_pub_lock()?;
        Ok(Self {
            entries: store.list_refs()?,
            _guard: Some(guard),
        })
    }
}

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

#[cfg(all(test, unix))]
mod tests {
    use super::*;
    use std::fs;
    use std::os::unix::fs::PermissionsExt;
    use vepo_core::{BaseRef, Provenance};

    #[test]
    fn status_snapshot_excludes_collection_but_allows_ref_changes() {
        let dir = tempfile::tempdir().unwrap();
        let writer = VepoStore::init(dir.path()).unwrap();
        let reader = VepoStore::open_readonly(dir.path()).unwrap();
        let lock = writer.vepo_dir().join("gc.lock");
        let existed = lock.exists();
        assert!(SavedRefs::load(&reader).unwrap().entries.is_empty());
        assert_eq!(lock.exists(), existed);

        let delta = writer
            .create_delta(
                Some("example"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: "test".into(),
                },
                vec![],
                Provenance::new("test", "save"),
            )
            .unwrap();
        let collector = fs::File::open(&lock).unwrap();
        let permissions = fs::metadata(&lock).unwrap().permissions();
        fs::set_permissions(&lock, fs::Permissions::from_mode(0o444)).unwrap();
        let refs = SavedRefs::load(&reader).unwrap();
        fs::set_permissions(&lock, permissions).unwrap();
        assert!(writer.delete_ref("example").unwrap());
        assert!(reader.list_refs().unwrap().is_empty());
        assert_eq!(
            refs.entries,
            vec![("example".to_string(), delta.id.clone())]
        );
        assert_eq!(reader.get_delta(&refs.entries[0].1).unwrap().id, delta.id);
        assert!(matches!(
            collector.try_lock(),
            Err(fs::TryLockError::WouldBlock)
        ));
        drop(refs);
        collector.try_lock().unwrap();
    }
}

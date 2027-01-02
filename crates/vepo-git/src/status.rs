//! Classify saved changes against one pinned local HEAD per request.
use crate::ancestry::{BaseRelation, RelationCache};
use std::collections::HashMap;
use std::path::Path;
use vepo_core::{Delta, DeltaId, DeltaOp, GcGuard, StoreError, VepoStore};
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
    relations: RelationCache,
    comparisons: Option<Comparisons>,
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
            relations: RelationCache::default(),
            comparisons: None,
        }
    }

    /// Reuse exact path comparisons for one read-only report under SavedRefs.
    /// Destructive decisions (including GC) must use new for fresh comparisons.
    pub fn for_report(root: &'a Path, store: &'a VepoStore, head: &'a str) -> Self {
        Self {
            comparisons: crate::is_hex_oid(head).then(Comparisons::default),
            ..Self::new(root, store, head)
        }
    }

    /// Prime only the report snapshot. GC must keep its fresh rechecks.
    pub fn prefetch_relations<'b>(&mut self, deltas: impl Iterator<Item = &'b Delta>) {
        if self.comparisons.is_some() {
            self.relations.prefetch(
                self.root,
                self.head,
                deltas.map(|d| d.base.git_oid.as_str()),
            );
        }
    }

    pub fn classify(&mut self, delta: &Delta) -> SavedStatus {
        let mut relation = self
            .relations
            .relation(self.root, &delta.base.git_oid, self.head);
        let mut landed = saved_matches_head(
            self.root,
            self.store,
            delta,
            self.head,
            &relation,
            self.comparisons.as_mut(),
        );
        // GC excludes Delta writers, but a fetch can still change Git's
        // shallow boundary. Never prune on a speculative ancestry answer.
        if landed && self.comparisons.is_none() {
            relation = crate::ancestry::base_relation(self.root, &delta.base.git_oid, self.head);
            landed = relation.is_behind();
        }
        let behind_head = relation.is_behind() && !landed;
        SavedStatus {
            relation,
            landed,
            behind_head,
            rebase_recommended: behind_head && !delta.ops.is_empty(),
        }
    }
}

/// Compare inexpensive paths first in reports. A mismatch on any path
/// rules out a match, but a positive result still needs every projection.
/// Inserting declarations or imports can require several additional parses.
fn order_report_paths(view: &VirtualView<'_>, touched: &mut [String]) {
    use vepo_core::{OpKind, OpTier};
    touched.sort_by_cached_key(|path| {
        let mut cost = 0;
        for op in view.operations(path) {
            if op.tier == OpTier::Structural {
                cost = 1;
                if matches!(op.op, OpKind::AddDecl { .. } | OpKind::AddImport { .. }) {
                    return 2;
                }
            }
        }
        cost
    });
}

/// Status and explicit GC compare only saved edits with local HEAD.
/// This cannot establish publication or account for unsaved work.
fn saved_matches_head(
    root: &Path,
    store: &VepoStore,
    d: &Delta,
    head: &str,
    relation: &BaseRelation,
    mut comparisons: Option<&mut Comparisons>,
) -> bool {
    use vepo_direct::source::{self, Kind, Leaf};
    if !relation.is_behind() || d.ops.is_empty() || d.has_conflicts() {
        return false;
    }
    let view = VirtualView::for_delta(root, d, store.cas());
    let mut touched = view.touched_paths();
    if comparisons.is_some() && touched.len() > 1 {
        order_report_paths(&view, &mut touched);
    }
    !touched.is_empty()
        && touched.iter().all(|rel| {
            let compare = || match view.leaf(rel).ok()? {
                // A directory has no leaf bytes but is not an absent path.
                Leaf::Absent => {
                    Some(source::base_kind(root, Some(head), rel).ok()? == Kind::Absent)
                }
                saved => Some(source::read_base(root, Some(head), rel).ok()? == saved),
            };
            if let Some(cache) = comparisons.as_deref_mut() {
                if vepo_core::validate_rel_path(rel).is_ok_and(|path| path == *rel) {
                    return cache.matches(&d.base.git_oid, view.operations(rel), compare);
                }
            }
            compare().unwrap_or(false)
        })
}

/// Repository, CAS and HEAD are fixed by the owning report. Each projection
/// reads only its pinned base and the ordered operations on this path. Keep
/// full serialized keys (including paths, rename sources, modes and anchors).
#[derive(Default)]
struct Comparisons {
    entries: HashMap<Box<[u8]>, bool>,
    bytes: usize,
    scratch: Vec<u8>,
}

impl Comparisons {
    fn matches(
        &mut self,
        base: &str,
        ops: &[DeltaOp],
        compare: impl FnOnce() -> Option<bool>,
    ) -> bool {
        const KEY_LIMIT: usize = 256 * 1024;
        const TOTAL_LIMIT: usize = 8 * 1024 * 1024;
        if ops.is_empty() || !crate::is_hex_oid(base) {
            return compare().unwrap_or(false);
        }
        self.scratch.resize(KEY_LIMIT, 0);
        let mut writer = std::io::Cursor::new(self.scratch.as_mut_slice());
        if serde_json::to_writer(&mut writer, &(base, ops)).is_err() {
            return compare().unwrap_or(false);
        }
        let len = writer.position() as usize;
        let key = &self.scratch[..len];
        if let Some(result) = self.entries.get(key) {
            return *result;
        }
        let Some(result) = compare() else {
            return false;
        };
        // Keep accepting repeated edits late in a large report. Once the
        // budget fills, an eviction can only cause a fresh comparison.
        if self.bytes + len > TOTAL_LIMIT || self.entries.len() >= 4096 {
            self.entries.clear();
            self.bytes = 0;
        }
        self.entries.insert(key.into(), result);
        self.bytes += len;
        result
    }
}

#[cfg(all(test, unix))]
mod tests {
    use super::*;
    use std::fs;
    use std::os::unix::fs::PermissionsExt;
    use vepo_core::{BaseRef, Provenance};

    #[test]
    fn report_reuses_only_complete_exact_comparisons() {
        use vepo_core::{OpKind, OpTier};
        let mut cache = Comparisons::default();
        let base = "a".repeat(40);
        let mut ops = [DeltaOp {
            path: "file".into(),
            tier: OpTier::Blob,
            key: "*".into(),
            op: OpKind::DeleteFile,
        }];
        assert!(!cache.matches(&base, &ops, || None));
        assert!(cache.matches(&base, &ops, || Some(true)));
        assert!(cache.matches(&base, &ops, || unreachable!()));
        assert!(!cache.matches(&"b".repeat(40), &ops, || Some(false)));
        ops[0].path = "other".into();
        assert!(!cache.matches(&base, &ops, || Some(false)));
        ops[0].op = OpKind::PutSymlink {
            target: "file".into(),
        };
        assert!(cache.matches(&base, &ops, || Some(true)));
        ops[0].key = "x".repeat(300_000);
        assert!(cache.matches(&base, &ops, || Some(true)));
        assert!(!cache.matches(&base, &ops, || Some(false)));
        assert_eq!(cache.entries.len(), 4);
    }

    #[test]
    fn report_checks_whole_files_before_structural_edits_without_reordering_ops() {
        use vepo_core::{OpKind, OpTier};
        let dir = tempfile::tempdir().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let op = |path: &str, tier, op| DeltaOp {
            path: path.into(),
            tier,
            key: "*".into(),
            op,
        };
        let remove = OpKind::RemoveDecl {
            symbol: "old".into(),
            base_hash: "base".into(),
        };
        let ops = [
            op("a.rs", OpTier::Structural, remove.clone()),
            op("b.rs", OpTier::Structural, remove),
            op(
                "a.rs",
                OpTier::Structural,
                OpKind::AddDecl {
                    symbol: "new".into(),
                    text: "fn new() {}".into(),
                    after_symbol: None,
                },
            ),
            op("z", OpTier::Blob, OpKind::DeleteFile),
        ];
        let view = VirtualView::new(dir.path(), &ops, store.cas());
        let mut paths = view.touched_paths();
        order_report_paths(&view, &mut paths);
        assert_eq!(paths, ["z", "b.rs", "a.rs"]);
        assert_eq!(view.operations("a.rs"), &[ops[0].clone(), ops[2].clone()]);
    }

    #[test]
    fn report_cache_admits_late_repetitions_after_filling_its_budget() {
        use vepo_core::{OpKind, OpTier};
        let mut cache = Comparisons::default();
        let base = "a".repeat(40);
        let mut ops = [DeltaOp {
            path: "first".into(),
            tier: OpTier::Blob,
            key: "k".repeat(200_000),
            op: OpKind::DeleteFile,
        }];
        for i in 0..45 {
            ops[0].path = format!("file-{i}");
            assert!(cache.matches(&base, &ops, || Some(true)));
            assert!(cache.bytes <= 8 * 1024 * 1024);
        }
        assert!(cache.matches(&base, &ops, || unreachable!()));
        ops[0].path = "file-0".into();
        assert!(!cache.matches(&base, &ops, || Some(false)));
    }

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

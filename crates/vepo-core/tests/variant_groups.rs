use rusqlite::Connection;
use tempfile::TempDir;
use vepo_core::{BaseRef, Delta, DeltaOp, OpKind, OpTier, Provenance, StoreError, VepoStore};

fn setup() -> (TempDir, VepoStore, Delta) {
    let repo = TempDir::new().unwrap();
    let store = VepoStore::init(repo.path()).unwrap();
    let base = BaseRef {
        repo_root: repo.path().display().to_string(),
        git_oid: "a".repeat(40),
    };
    let parent = store
        .create_delta(
            Some("source"),
            vec![],
            base,
            vec![],
            Provenance::new("test", "source"),
        )
        .unwrap();
    (repo, store, parent)
}

fn variant(parent: &Delta, n: usize) -> (String, Delta) {
    let name = format!("choice-{n}");
    let op = DeltaOp {
        path: "lib.rs".into(),
        key: "decl:answer".into(),
        tier: OpTier::Structural,
        op: OpKind::AddDecl {
            symbol: "answer".into(),
            text: format!("fn answer() -> usize {{ {n} }}"),
            after_symbol: None,
        },
    };
    let delta = Delta::new(
        vec![parent.id.clone()],
        parent.base.clone(),
        vec![op],
        vec![],
        Provenance::new("test", &name),
    );
    (name, delta)
}

#[test]
fn group_round_trip_and_selective_promotion_across_page_boundary() {
    let (repo, store, parent) = setup();
    let (group, rows) = {
        let _guard = store.acquire_pub_lock().unwrap();
        let rows = (0..513).map(|n| variant(&parent, n)).collect::<Vec<_>>();
        let group = store
            .store_variant_group("source", &parent.id, &rows)
            .unwrap();
        assert_eq!(
            store
                .store_variant_group("source", &parent.id, &rows)
                .unwrap(),
            group
        );
        (group, rows)
    };
    drop(store);
    let store = VepoStore::open(repo.path()).unwrap();
    let _guard = store.acquire_pub_lock().unwrap();
    let pin = format!("variant-group:{group}");
    assert!(store.unpin_gc_root(&pin).is_err());
    assert!(store
        .pin_gc_root(&pin, parent.id.as_str(), "other")
        .is_err());
    let (id, loaded) = store.load_variant_group(&group).unwrap();
    assert_eq!(id, parent.id);
    assert_eq!(loaded, rows);
    assert_eq!(
        store.list_refs().unwrap(),
        [("source".to_owned(), id.clone())]
    );
    assert_eq!(store.list_op_log(2, None).unwrap().len(), 1);
    assert!(matches!(
        store.get_delta(&rows[0].1.id),
        Err(StoreError::NotFound(_))
    ));
    store.put_variants("source", &id, &loaded[511..]).unwrap();
    store.drop_variant_group(&group).unwrap();
    assert_eq!(store.list_refs().unwrap().len(), 3);
    assert_eq!(store.list_op_log(4, None).unwrap().len(), 3);
    for (name, delta) in &rows[511..] {
        assert_eq!(&store.resolve(name).unwrap(), delta);
    }
}

#[test]
fn preview_filter_can_skip_an_entire_page_without_losing_order() {
    let (_repo, store, parent) = setup();
    let _guard = store.acquire_pub_lock().unwrap();
    let rows = (0..1025).map(|n| variant(&parent, n)).collect::<Vec<_>>();
    let group = store
        .store_variant_group("source", &parent.id, &rows)
        .unwrap();
    let (id, selected) = store
        .load_variant_group_matching(&group, |name| matches!(name, "choice-1024" | "choice-3"))
        .unwrap();
    assert_eq!(id, parent.id);
    assert_eq!(selected, [rows[3].clone(), rows[1024].clone()]);
    assert!(store
        .load_variant_group_matching(&group, |_| false)
        .unwrap()
        .1
        .is_empty());
}

#[test]
fn retained_inputs_follow_request_order_without_publishing_choices() {
    let (repo, store, parent) = setup();
    let rows = (0..1025).map(|n| variant(&parent, n)).collect::<Vec<_>>();
    let group = {
        let _guard = store.acquire_pub_lock().unwrap();
        store
            .store_variant_group("source", &parent.id, &rows)
            .unwrap()
    };
    // A ref sharing a choice's name must neither supply nor receive that choice.
    store.fork("source", "choice-512").unwrap();
    let refs = store.list_refs().unwrap();
    let db = Connection::open(repo.path().join(".vepo/vepo.db")).unwrap();
    let unpublished = || {
        assert_eq!(store.list_refs().unwrap(), refs);
        assert_eq!(store.list_op_log(3, None).unwrap().len(), 2);
        let count: i64 = db
            .query_row("SELECT count(*) FROM deltas", [], |r| r.get(0))
            .unwrap();
        assert_eq!(count, 1, "only the parent should be stored");
    };
    let order = [1024, 511, 512, 0];
    let names = order.map(|i| rows[i].0.clone());
    let (inputs, pins) = store.retain_variant_inputs(&group, &names).unwrap();
    assert_eq!(inputs, order.map(|i| rows[i].1.clone()));
    unpublished();
    drop(pins);
    unpublished();
    assert_eq!(store.load_variant_group(&group).unwrap(), (parent.id, rows));
}

#[test]
fn retained_inputs_reject_invalid_selections_without_leaking_pins() {
    let (repo, store, parent) = setup();
    let group = {
        let _guard = store.acquire_pub_lock().unwrap();
        store
            .store_variant_group(
                "source",
                &parent.id,
                &[variant(&parent, 1), variant(&parent, 2)],
            )
            .unwrap()
    };
    let db = Connection::open(repo.path().join(".vepo/vepo.db")).unwrap();
    let reject = |id: &str, names: &[&str]| {
        let names = names.iter().map(|s| (*s).to_owned()).collect::<Vec<_>>();
        assert!(
            store.retain_variant_inputs(id, &names).is_err(),
            "{names:?}"
        );
        assert_eq!(
            store.list_refs().unwrap(),
            [("source".to_owned(), parent.id.clone())]
        );
        assert_eq!(store.list_op_log(2, None).unwrap().len(), 1);
        let counts = db
            .query_row(
                "SELECT (SELECT count(*) FROM pinned_gc_roots), (SELECT count(*) FROM deltas)",
                [],
                |r| Ok((r.get::<_, i64>(0)?, r.get::<_, i64>(1)?)),
            )
            .unwrap();
        assert_eq!(counts, (1, 1));
    };
    reject(&group, &[]);
    reject(&group, &["choice-1", ""]);
    reject(&group, &["choice-1", "source"]);
    reject(&group, &["choice-1", "choice-2", "choice-1"]);
    reject(&group[..12], &["choice-1"]);
    reject(&"0".repeat(64), &["choice-1"]);
    store.load_variant_group(&group).unwrap();
    assert_eq!(db.execute("UPDATE variant_groups SET frames = substr(frames,1,length(frames)-1) WHERE group_id=?1", [&group]).unwrap(), 1);
    reject(&group, &["choice-1"]);
}

#[test]
fn group_pin_survives_ref_loss_and_drop_releases_it() {
    let (repo, store, parent) = setup();
    let group = {
        let _guard = store.acquire_pub_lock().unwrap();
        store
            .store_variant_group("source", &parent.id, &[variant(&parent, 1)])
            .unwrap()
    };
    drop(store);
    let collector = VepoStore::open(repo.path()).unwrap();
    assert!(collector.delete_ref("source").unwrap());
    collector.gc_prune_unreferenced(false).unwrap();
    assert_eq!(collector.get_delta(&parent.id).unwrap(), parent);
    assert_eq!(collector.load_variant_group(&group).unwrap().0, parent.id);
    collector.drop_variant_group(&group).unwrap();
    collector.gc_prune_unreferenced(false).unwrap();
    assert!(matches!(
        collector.get_delta(&parent.id),
        Err(StoreError::NotFound(_))
    ));
    assert!(matches!(
        collector.load_variant_group(&group),
        Err(StoreError::NotFound(_))
    ));
}

#[test]
fn existing_group_cannot_bypass_source_guard() {
    let (_repo, store, parent) = setup();
    let _guard = store.acquire_pub_lock().unwrap();
    let first = variant(&parent, 1);
    let rows = [variant(&parent, 2)];
    let group = store
        .store_variant_group("source", &parent.id, &rows)
        .unwrap();
    store.put_delta_and_set_ref(&first.1, "source").unwrap();
    assert!(matches!(
        store.store_variant_group("source", &parent.id, &rows),
        Err(StoreError::ConcurrentUpdate { .. })
    ));
    let (id, loaded) = store.load_variant_group(&group).unwrap();
    assert!(matches!(
        store.put_variants("source", &id, &loaded),
        Err(StoreError::ConcurrentUpdate { .. })
    ));
    assert_eq!(
        store.list_refs().unwrap(),
        [("source".to_owned(), first.1.id)]
    );
}

#[test]
fn group_and_pin_roll_back_together_and_corrupt_frames_fail_closed() {
    let (repo, store, parent) = setup();
    let _guard = store.acquire_pub_lock().unwrap();
    let group = store
        .store_variant_group("source", &parent.id, &[variant(&parent, 1)])
        .unwrap();
    let db = Connection::open(repo.path().join(".vepo/vepo.db")).unwrap();
    let counts = || {
        db.query_row(
        "SELECT (SELECT count(*) FROM variant_groups), (SELECT count(*) FROM pinned_gc_roots WHERE reason='variant-group')",
        [], |r| Ok((r.get::<_, i64>(0)?, r.get::<_, i64>(1)?))
    ).unwrap()
    };
    assert_eq!(counts(), (1, 1));
    db.execute_batch(
        "CREATE TRIGGER reject_group AFTER INSERT ON pinned_gc_roots
        WHEN NEW.reason='variant-group' BEGIN SELECT RAISE(ABORT, 'pin refused'); END;",
    )
    .unwrap();
    assert!(store
        .store_variant_group("source", &parent.id, &[variant(&parent, 2)])
        .is_err());
    assert_eq!(counts(), (1, 1));
    db.execute_batch(
        "CREATE TRIGGER reject_unpin AFTER DELETE ON pinned_gc_roots
        WHEN OLD.reason='variant-group' BEGIN SELECT RAISE(ABORT, 'unpin refused'); END;",
    )
    .unwrap();
    assert!(store.drop_variant_group(&group).is_err());
    assert_eq!(counts(), (1, 1));
    store.load_variant_group(&group).unwrap();
    db.execute_batch("DROP TRIGGER reject_unpin; DROP TRIGGER reject_group;")
        .unwrap();
    assert_eq!(db.execute("UPDATE variant_groups SET frames = substr(frames,1,length(frames)-1) WHERE group_id=?1", [&group]).unwrap(), 1);
    assert!(store.load_variant_group(&group).is_err());
    assert_eq!(counts(), (1, 1));
}

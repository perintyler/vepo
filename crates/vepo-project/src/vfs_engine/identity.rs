use super::*;
use vepo_core::CasStore;

fn fixture() -> (tempfile::TempDir, VfsEngine) {
    let root = tempfile::tempdir().unwrap();
    let cas = CasStore::open(root.path().join(".vepo/objects")).unwrap();
    fs::create_dir(root.path().join("src")).unwrap();
    fs::write(root.path().join("src/leaf"), b"base").unwrap();
    let ops = vepo_lift::lift_file("saved", None, Some(b"OLD!"), true, &cas).unwrap();
    let view = VirtualView::new(root.path(), &ops, &cas);
    let engine = VfsEngine::new(root.path(), "test", "saved", &view, None, false, vec![]).unwrap();
    (root, engine)
}

#[test]
fn displaced_file_keeps_its_identity_and_cannot_publish_late_writes() {
    for replace in [false, true] {
        let (_root, mut e) = fixture();
        let old = e.lookup(ROOT_INO, "saved").unwrap().ino;
        if !replace {
            e.remove(ROOT_INO, "saved").unwrap();
        }
        let name = if replace { "tmp" } else { "saved" };
        let new = e.create_file(ROOT_INO, name, 0o644).unwrap().ino;
        e.write(new, 0, b"NEW!").unwrap();
        if replace {
            e.rename(ROOT_INO, "tmp", ROOT_INO, "saved").unwrap();
        }
        assert_ne!(old, new);
        assert_eq!(e.read(old, 0, 4).unwrap(), b"OLD!");
        assert_eq!(e.getattr(old).unwrap().nlink, 0);
        e.write(old, 0, b"LATE").unwrap();
        e.setattr(
            old,
            &SetAttrReq {
                size: Some(2),
                mode: Some(0o755),
                ..Default::default()
            },
        )
        .unwrap();
        assert_eq!(e.read(old, 0, 4).unwrap(), b"LA");
        assert_eq!(e.lookup(ROOT_INO, "saved").unwrap().ino, new);
        assert_eq!(e.read(new, 0, 4).unwrap(), b"NEW!");
        let got = e.capture_writes();
        assert_eq!(got.writes.len(), 1);
        assert_eq!(got.writes[0].path, "saved");
        assert!(!got.writes[0].executable);
        assert_eq!(got.writes[0].content.as_deref().unwrap(), b"NEW!");
    }
}

#[test]
fn moving_directory_rebinds_open_children_and_deletes_old_leaves() {
    let (_root, mut e) = fixture();
    let dir = e.lookup(ROOT_INO, "src").unwrap().ino;
    let child = e.lookup(dir, "leaf").unwrap().ino;
    let nested = e.mkdir(dir, "nested", 0o700).unwrap().ino;
    let new = e.create_file(nested, "other", 0o755).unwrap().ino;
    e.rename(ROOT_INO, "src", ROOT_INO, "dst").unwrap();
    assert_eq!(e.lookup(ROOT_INO, "dst").unwrap().ino, dir);
    assert_eq!(e.lookup(dir, "leaf").unwrap().ino, child);
    assert_eq!(e.lookup(dir, "nested").unwrap().ino, nested);
    assert_eq!(e.lookup(nested, "other").unwrap().ino, new);
    assert_eq!(e.getattr(nested).unwrap().mode, 0o700);
    e.write(child, 0, b"EDIT").unwrap();
    let recreated = e.mkdir(ROOT_INO, "src", 0o755).unwrap();
    assert!(matches!(
        e.lookup(recreated.ino, "leaf"),
        Err(VfsError::NotFound)
    ));
    let got = e.capture_writes();
    assert!(got
        .writes
        .iter()
        .any(|w| w.path == "dst/leaf" && w.content.as_deref() == Some(b"EDIT")));
    assert!(got
        .writes
        .iter()
        .any(|w| w.path == "src/leaf" && w.content.is_none()));
}

#[test]
fn invalid_rename_does_not_change_either_binding() {
    let (_root, mut e) = fixture();
    let dir = e.lookup(ROOT_INO, "src").unwrap().ino;
    let old = e.lookup(ROOT_INO, "saved").unwrap().ino;
    for (from, to_parent, to) in [
        ("saved", ROOT_INO, "src"),
        ("src", ROOT_INO, "saved"),
        ("src", dir, "cycle"),
    ] {
        assert!(e.rename(ROOT_INO, from, to_parent, to).is_err());
    }
    assert_eq!(e.lookup(ROOT_INO, "src").unwrap().ino, dir);
    assert_eq!(e.lookup(ROOT_INO, "saved").unwrap().ino, old);
    assert!(e.capture_writes().writes.is_empty());
}

#[test]
fn ignore_changes_cannot_hide_saved_content() {
    let (root, mut e) = fixture();
    let f = e.lookup(ROOT_INO, "saved").unwrap();
    e.write(f.ino, 0, b"EDIT").unwrap();
    fs::write(root.path().join(".gitignore"), b"/saved\n").unwrap();
    assert!(e.capture_writes().writes.iter().any(|w| w.path == "saved"));
}

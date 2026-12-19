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

#[test]
fn failed_switch_is_atomic_even_when_discarding_writes() {
    let (root, mut e) = fixture();
    let saved = e.lookup(ROOT_INO, "saved").unwrap().ino;
    let pending = e.create_file(ROOT_INO, "pending", 0o644).unwrap().ino;
    e.write(pending, 0, b"local").unwrap();
    let before = e.readdir(ROOT_INO, 0, 0).unwrap();
    let cas = CasStore::open(root.path().join(".vepo/objects")).unwrap();
    let mut ops = vepo_lift::lift_file("a/new", None, Some(b"new"), false, &cas).unwrap();
    let mut bad = ops[0].clone();
    bad.path = "z/../invalid".into();
    ops.push(bad);
    let broken = VirtualView::new(root.path(), &ops, &cas);
    assert_eq!(broken.touched_paths(), ["a/new", "z/../invalid"]);
    assert!(e.switch_delta("broken", &broken, None, true).is_err());
    assert_eq!(e.delta_id(), "saved");
    assert_eq!(e.generation(), 1);
    assert_eq!(e.readdir(ROOT_INO, 0, 0).unwrap(), before);
    assert_eq!(e.lookup(ROOT_INO, "saved").unwrap().ino, saved);
    assert_eq!(e.read(saved, 0, 32).unwrap(), b"OLD!");
    assert_eq!(e.read(pending, 0, 32).unwrap(), b"local");
    assert_eq!(e.changed_paths(), ["pending"]);
}

#[test]
fn rebinding_and_detaching_share_saved_bytes_until_a_write() {
    let (_root, mut e) = fixture();
    let original = e.file_body("saved").unwrap();
    let ino = e.lookup(ROOT_INO, "saved").unwrap().ino;
    e.rename(ROOT_INO, "saved", ROOT_INO, "renamed").unwrap();
    assert!(Arc::ptr_eq(&original, &e.file_body("renamed").unwrap()));
    e.remove(ROOT_INO, "renamed").unwrap();
    assert!(Arc::ptr_eq(&original, &e.detached[&ino].1));
    e.write(ino, 0, b"LATE").unwrap();
    assert_eq!(original.as_slice(), b"OLD!");
    assert_eq!(e.read(ino, 0, 4).unwrap(), b"LATE");
    assert_eq!(e.changed_paths(), ["saved"]);
}

#[test]
fn execution_uses_the_saved_tree_and_cannot_be_retargeted() {
    let (root, _) = fixture();
    let git = |args: &[&str]| {
        let out = crate::slot_head::git_command()
            .current_dir(root.path())
            .args(["-c", "user.name=test", "-c", "user.email=t@example.invalid"])
            .args(args)
            .output()
            .unwrap();
        assert!(out.status.success(), "{:?}", out.stderr);
        String::from_utf8(out.stdout).unwrap().trim().to_owned()
    };
    git(&["init", "-q"]);
    git(&["add", "src/leaf"]);
    git(&["commit", "-qm", "base"]);
    let base = git(&["rev-parse", "HEAD"]);
    fs::write(root.path().join("src/leaf"), "HEAD").unwrap();
    git(&["commit", "-qam", "advance"]);
    fs::write(root.path().join("src/leaf"), "HOST").unwrap();
    fs::write(root.path().join("untracked"), "local").unwrap();
    let cas = CasStore::open(root.path().join(".vepo/objects")).unwrap();
    let view = VirtualView::new_with_base(root.path(), Some(base.clone()), &[], &cas);
    let mut previous = None;
    for bytes in [b"one", b"two"] {
        let ops = vepo_lift::lift_file("fresh", None, Some(bytes), false, &cas).unwrap();
        let anonymous = VirtualView::new_with_base(root.path(), Some(base.clone()), &ops, &cas);
        let opts = MountOpts {
            delta_name: Some("saved".into()),
            ..Default::default()
        };
        assert!(VfsEngine::for_execution(root.path(), "test", &anonymous, &opts).is_err());
        let d = vepo_core::Delta::new(
            vec![],
            vepo_core::BaseRef {
                repo_root: root.path().display().to_string(),
                git_oid: base.clone(),
            },
            ops,
            vec![],
            vepo_core::Provenance::new("test", "retarget"),
        );
        let pinned = VirtualView::for_delta(root.path(), &d, &cas);
        let mut e = VfsEngine::for_execution(root.path(), "test", &pinned, &opts).unwrap();
        assert_eq!(e.delta_id(), d.id.as_str());
        assert_ne!(previous.as_ref(), Some(&d.id));
        previous = Some(d.id);
        let file = e.lookup(ROOT_INO, "fresh").unwrap().ino;
        assert_eq!(e.read(file, 0, 3).unwrap(), bytes);
    }
    for capture_writes in [false, true] {
        let opts = MountOpts {
            capture_writes,
            delta_name: Some("saved".into()),
            virtual_env_file: Some("V=1".into()),
            readonly_paths: vec!["src".into()],
            ..Default::default()
        };
        let mut e = VfsEngine::for_execution(root.path(), "test", &view, &opts).unwrap();
        let src = e.lookup(ROOT_INO, "src").unwrap().ino;
        let file = e.lookup(src, "leaf").unwrap().ino;
        assert_eq!(e.read(file, 0, 4).unwrap(), b"base");
        assert!(matches!(
            e.lookup(ROOT_INO, "untracked"),
            Err(VfsError::NotFound)
        ));
        assert!(matches!(
            e.write(file, 0, b"FAIL"),
            Err(VfsError::PermissionDenied)
        ));
        let env = e.lookup(ROOT_INO, ".env").unwrap().ino;
        assert_eq!(e.read(env, 0, 3).unwrap(), b"V=1");
        assert_eq!(
            e.create_file(ROOT_INO, "new", 0o644).is_ok(),
            capture_writes
        );
        assert!(matches!(
            e.switch_delta("other", &view, None, true),
            Err(VfsError::PermissionDenied)
        ));
        assert_eq!(e.delta_id(), format!("git:{base}"));
        assert_eq!(e.lookup(src, "leaf").unwrap().ino, file);
    }
}

#[test]
fn virtual_frozen_packages_deny_new_children_and_allow_sibling_outputs() {
    let (_root, mut engine) = fixture();
    engine.source = Some(crate::compute::MerkleNode::empty());
    let layer = ["node_modules", "client/node_modules"]
        .into_iter()
        .map(|root| {
            (
                format!("{root}/pkg/index.js"),
                DeltaEntry::File {
                    bytes: Arc::new(b"frozen".to_vec()),
                    executable: false,
                },
            )
        })
        .collect();
    engine
        .install_packages(Arc::new(PackageLayer::new(layer, BTreeMap::new())))
        .unwrap();
    let client = engine.lookup(ROOT_INO, "client").unwrap();
    assert_ne!(client.mode & 0o200, 0);
    let scratch = engine
        .mkdir(client.ino, "node_modules-cache", 0o755)
        .unwrap();
    engine.create_file(scratch.ino, "new", 0o644).unwrap();
    for parent in [ROOT_INO, client.ino] {
        let modules = engine.lookup(parent, "node_modules").unwrap();
        let package = engine.lookup(modules.ino, "pkg").unwrap();
        for dir in [modules, package] {
            assert!(matches!(
                engine.create_file(dir.ino, "new", 0o644),
                Err(VfsError::PermissionDenied)
            ));
            assert!(matches!(
                engine.mkdir(dir.ino, "missing", 0o755),
                Err(VfsError::PermissionDenied)
            ));
            assert!(matches!(
                engine.symlink(dir.ino, "link", "index.js"),
                Err(VfsError::PermissionDenied)
            ));
            assert!(matches!(
                engine.rename(scratch.ino, "new", dir.ino, "moved"),
                Err(VfsError::PermissionDenied)
            ));
            assert_eq!(dir.mode & 0o222, 0);
        }
    }
    engine.lookup(scratch.ino, "new").unwrap();
}

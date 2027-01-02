//! Exercise strict source derivation without depending on a sandbox launcher.
#![cfg(unix)]

use std::fs;
use std::os::unix::fs::{symlink, PermissionsExt};
use std::path::Path;
use vepo_core::{BaseRef, Delta, Provenance, VepoStore};
use vepo_project::reconcile::candidate::{check_installed, Candidate};
use vepo_project::reconcile::{source::Leaf, Entry};

fn git(root: &Path, args: &[&str]) -> String {
    let out = vepo_project::slot_head::git_command()
        .current_dir(root)
        .args([
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@example.invalid",
        ])
        .args(["-c", "core.filemode=true", "-c", "core.symlinks=true"])
        .args(args)
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "git {args:?}: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8(out.stdout).unwrap().trim().to_owned()
}

fn commit_index(root: &Path) -> String {
    let tree = git(root, &["write-tree"]);
    git(root, &["commit-tree", &tree, "-m", "fixture"])
}

#[test]
fn strict_candidate_checks_every_sibling_and_preserves_typed_changes() {
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path();
    git(root, &["init", "-q", "-b", "main"]);
    fs::create_dir_all(root.join("src/deep")).unwrap();
    let siblings: Vec<_> = (0..96)
        .map(|i| (format!("src/deep/item-{i:02}"), format!("value {i:02}\n")))
        .collect();
    for (name, bytes) in &siblings {
        fs::write(root.join(name), bytes).unwrap();
    }
    let run = root.join("run");
    fs::write(&run, b"run\n").unwrap();
    symlink("run", root.join("current")).unwrap();
    git(root, &["add", "-f", "."]);
    let base = commit_index(root);
    git(root, &["update-ref", "HEAD", &base]);

    // Generate Git's candidate independently from the Delta. Only mode and
    // link target change, leaving the entire src subtree shared with base.
    fs::set_permissions(&run, fs::Permissions::from_mode(0o755)).unwrap();
    fs::remove_file(root.join("current")).unwrap();
    symlink("src/deep/item-95", root.join("current")).unwrap();
    git(root, &["add", "run", "current"]);
    let proposed = commit_index(root);
    let last = root.join("src/deep/item-95");
    fs::write(&last, "unexpected change\n").unwrap();
    git(root, &["add", "src/deep/item-95"]);
    let wrong = commit_index(root);
    git(root, &["read-tree", &base]);
    git(root, &["checkout-index", "--force", "--all"]);

    let store = VepoStore::init(root).unwrap();
    let mut ops = Leaf::File(b"run\n".to_vec(), true)
        .lift_from("run", &Leaf::File(b"run\n".to_vec(), false), &store)
        .unwrap();
    ops.extend(
        Leaf::Link(b"src/deep/item-95".to_vec())
            .lift_from("current", &Leaf::Link(b"run".to_vec()), &store)
            .unwrap(),
    );
    let delta = Delta::new(
        vec![],
        BaseRef {
            repo_root: root.display().to_string(),
            git_oid: base,
        },
        ops,
        vec![],
        Provenance::new("test", "mode and link"),
    );
    let candidate = Candidate::prepare(root, &store, &delta, &proposed).unwrap();
    let installed = candidate.root.path();
    assert_eq!(candidate.files.len(), siblings.len() + 2);
    for (name, bytes) in &siblings {
        assert_eq!(
            candidate.files[name],
            Entry::File {
                content: blake3::hash(bytes.as_bytes()),
                executable: false,
            },
            "{name}"
        );
        assert_eq!(
            fs::read(installed.join(name)).unwrap(),
            bytes.as_bytes(),
            "{name}"
        );
    }
    assert_eq!(fs::read(installed.join("run")).unwrap(), b"run\n");
    assert_ne!(
        fs::metadata(installed.join("run"))
            .unwrap()
            .permissions()
            .mode()
            & 0o111,
        0
    );
    assert_eq!(
        fs::read_link(installed.join("current")).unwrap(),
        Path::new("src/deep/item-95")
    );
    check_installed(installed, &candidate.files).unwrap();
    candidate.recheck(root, &store, &delta, &proposed).unwrap();

    // The wrong commit differs only at a path with no Delta operation.
    assert!(Candidate::prepare(root, &store, &delta, &wrong).is_err());
    assert!(candidate.recheck(root, &store, &delta, &wrong).is_err());

    // The index and candidate remain pinned while host bytes drift. Force
    // Git to ignore the file and restore its mtime to rule out stat shortcuts.
    git(
        root,
        &["update-index", "--assume-unchanged", "src/deep/item-95"],
    );
    let mtime = fs::metadata(&last).unwrap().modified().unwrap();
    fs::write(&last, "value XX\n").unwrap();
    fs::File::options()
        .write(true)
        .open(&last)
        .unwrap()
        .set_modified(mtime)
        .unwrap();
    assert!(candidate.recheck(root, &store, &delta, &proposed).is_err());
    assert!(Candidate::prepare(root, &store, &delta, &proposed).is_err());
    fs::write(&last, "value 95\n").unwrap();
    candidate.recheck(root, &store, &delta, &proposed).unwrap();

    // The installed tree has its own checks, independent of the host.
    fs::write(installed.join("src/deep/item-47"), "value XX\n").unwrap();
    assert!(check_installed(installed, &candidate.files).is_err());
}

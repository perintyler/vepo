//! Isolate transformations of already-saved ops from any capture backend.
use super::Fixture;
use std::{
    ffi::OsStr,
    fs,
    os::unix::{ffi::OsStrExt, fs::symlink},
};
use vepo_core::{Delta, DeltaOp, HashId, OpKind, OpTier, Provenance, VepoStore};

fn link(target: &str) -> OpKind {
    OpKind::PutSymlink {
        target: target.into(),
    }
}

impl Fixture {
    fn advance(&self) {
        self.git(&["add", "-A"]);
        self.git(&["commit", "--allow-empty", "-qm", "advance"]);
    }

    fn line(&self) -> Delta {
        VepoStore::open(self.0.path().join("repo"))
            .unwrap()
            .resolve("line")
            .unwrap()
    }

    fn saved(&self, edits: &[(&str, OpKind)]) {
        self.advance();
        self.ok(&["new", "line"]);
        let d = self.line();
        let store = VepoStore::open(&d.base.repo_root).unwrap();
        let ops = edits
            .iter()
            .map(|(path, op)| DeltaOp {
                path: path.to_string(),
                tier: OpTier::Blob,
                key: "file:*".into(),
                op: op.clone(),
            })
            .collect();
        let saved = Delta::new(
            vec![d.id.clone()],
            d.base,
            ops,
            vec![],
            Provenance::new("fixture", "saved"),
        );
        store.put_delta_and_cas_ref(&saved, "line", &d.id).unwrap();
    }

    fn exported(&self, path: &str, mode: &str, contents: &str) {
        let entry = self.git(&["ls-tree", "result", "--", path]);
        assert!(entry.starts_with(&format!("{mode} blob ")), "{entry}");
        assert_eq!(self.git(&["show", &format!("result:{path}")]), contents);
    }

    fn refused_rebase(&self) {
        let before = self.line().id;
        let (rc, _, _) = self.run(env!("CARGO_BIN_EXE_vepo"), &["rebase", "line"]);
        assert_ne!(rc, 0);
        assert_eq!(self.line().id, before);
    }
}

#[test]
fn unrelated_advance_preserves_both_type_changes_and_renames() {
    let f = Fixture::new();
    let repo = f.0.path().join("repo");
    fs::write(repo.join("to-link"), "target").unwrap();
    for name in ["to-file", "to-exec", "gone", "old"] {
        symlink("target", repo.join(name)).unwrap();
    }
    // A pure rename can retain the original raw Git target without a text conversion.
    symlink(OsStr::from_bytes(b"raw-\xff"), repo.join("raw")).unwrap();
    let blob = VepoStore::open(&repo)
        .unwrap()
        .cas()
        .put(b"target")
        .unwrap();
    let regular = |executable| OpKind::PutBlob {
        blob: blob.clone(),
        executable,
        base_hash: Some(HashId::from_bytes(b"target").0),
    };
    f.saved(&[
        ("added", link("missing")),
        ("to-link", link("target")),
        ("to-file", regular(false)),
        ("to-exec", regular(true)),
        ("gone", OpKind::DeleteFile),
    ]);
    f.ok(&["mv", "line", "old", "renamed"]);
    f.ok(&["mv", "line", "raw", "raw-new"]);
    fs::write(repo.join("source"), "upstream").unwrap();
    f.advance();
    assert!(f.ok(&["rebase", "line"]).contains("0 conflicts"));
    f.ok(&["verify", "line", "--", "python3", "-I", "-B", "-c", r#"
import os, stat
for p, t in [(b'added', b'missing'), (b'to-link', b'target'), (b'renamed', b'target'), (b'raw-new', b'raw-\xff')]:
    assert stat.S_ISLNK(os.lstat(p).st_mode) and os.readlink(p) == t
for p in ['to-file', 'to-exec']:
    mode = os.lstat(p).st_mode
    assert stat.S_ISREG(mode) and bool(mode & 0o111) == (p == 'to-exec')
    assert open(p, 'rb').read() == b'target'
assert not any(map(os.path.lexists, ['old','gone','raw']))
assert open('source', 'rb').read() == b'upstream'
"#]);
    f.ok(&["export", "line", "--branch", "result"]);
    f.exported("added", "120000", "missing");
    f.exported("to-link", "120000", "target");
    f.exported("renamed", "120000", "target");
    f.exported("to-file", "100644", "target");
    f.exported("to-exec", "100755", "target");
    assert!(f
        .git(&["ls-tree", "result", "--", "gone", "old", "raw"])
        .is_empty());
    assert!(f
        .git(&["ls-tree", "result", "--", "raw-new"])
        .starts_with("120000 "));
    assert_eq!(
        f.git(&["rev-parse", "result:raw-new"]),
        f.git(&["rev-parse", "HEAD:raw"])
    );
}

#[test]
fn divergent_types_targets_and_deletions_conflict_but_convergence_drops_ops() {
    let f = Fixture::new();
    let repo = f.0.path().join("repo");
    for name in ["both", "delete", "modify", "same-delete"] {
        symlink("base", repo.join(name)).unwrap();
    }
    f.saved(&[
        ("both", link("ours")),
        ("delete", OpKind::DeleteFile),
        ("modify", link("ours")),
        ("same-delete", OpKind::DeleteFile),
        ("added", link("ours")),
        ("same", link("ours")),
    ]);
    for name in ["both", "delete", "modify", "same-delete"] {
        fs::remove_file(repo.join(name)).unwrap();
    }
    symlink("theirs", repo.join("both")).unwrap();
    fs::write(repo.join("delete"), "base").unwrap();
    fs::write(repo.join("added"), "ours").unwrap();
    symlink("ours", repo.join("same")).unwrap();
    f.advance();
    let before = f.line();
    let (status, _, _) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["queue", "line", "--auto-rebase", "--", "true"],
    );
    assert_ne!(status, 0);
    assert_eq!(f.line().id, before.id);
    f.ok(&["rebase", "line"]);
    let d = f.line();
    assert!(d.ops.is_empty(), "{:?}", d.ops);
    let paths: Vec<_> = d.conflicts.iter().map(|c| c.path.as_str()).collect();
    assert_eq!(paths, ["added", "both", "delete", "modify"]);
    for c in d.conflicts {
        assert_eq!(c.sides.len(), 1);
        assert_eq!(
            &c.sides[0].op,
            before.ops.iter().find(|op| op.path == c.path).unwrap()
        );
    }
    assert_ne!(
        f.run(
            env!("CARGO_BIN_EXE_vepo"),
            &["export", "line", "--branch", "result"]
        )
        .0,
        0
    );
}

#[test]
fn changed_rename_source_cannot_silently_retarget_a_link() {
    let f = Fixture::new();
    let path = f.0.path().join("repo/link");
    symlink("old", &path).unwrap();
    f.saved(&[]);
    f.ok(&["mv", "line", "link", "next"]);
    fs::remove_file(&path).unwrap();
    symlink("new", &path).unwrap();
    f.advance();
    f.refused_rebase();
}

#[test]
fn unrepresentable_target_leaves_ref_unchanged() {
    for target in ["", "bad\0target"] {
        let f = Fixture::new();
        f.saved(&[("bad", link(target))]);
        f.advance();
        f.refused_rebase();
    }
}

#[test]
fn queue_auto_rebase_uses_the_same_link_rules() {
    let f = Fixture::new();
    f.saved(&[("added", link("missing"))]);
    f.advance();
    f.ok(&[
        "queue",
        "line",
        "--auto-rebase",
        "--",
        "test",
        "-L",
        "added",
    ]);
    assert_eq!(f.line().base.git_oid, f.git(&["rev-parse", "HEAD"]).trim());
    f.ok(&["export", "line", "--branch", "result"]);
    f.exported("added", "120000", "missing");
}

#[test]
fn upstream_link_cannot_become_parent_of_a_new_leaf() {
    let f = Fixture::new();
    f.saved(&[("dir/added", link("missing"))]);
    symlink("elsewhere", f.0.path().join("repo/dir")).unwrap();
    f.advance();
    f.refused_rebase();
}

#[test]
fn upstream_same_byte_change_to_link_conflicts_with_regular_edit() {
    let f = Fixture::new();
    let repo = f.0.path().join("repo");
    fs::write(repo.join("name"), "base").unwrap();
    f.saved(&[]);
    f.ok(&[
        "edit",
        "line",
        "name",
        "--replace",
        "base",
        "--with",
        "changed",
    ]);
    fs::remove_file(repo.join("name")).unwrap();
    symlink("base", repo.join("name")).unwrap();
    f.advance();
    f.ok(&["rebase", "line"]);
    let d = f.line();
    assert!(d.ops.is_empty());
    assert_eq!(d.conflicts.len(), 1);
    assert_eq!(d.conflicts[0].key, "rebase:symlink");
}

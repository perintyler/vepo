//! A successful publication must retain every requested and unaffected Git leaf.
#![cfg(unix)]

use serde_json::json;
use std::{fs, os::unix::fs::symlink, process::Command};

const VEPO: &str = env!("CARGO_BIN_EXE_vepo");

struct Repo(tempfile::TempDir);

impl Repo {
    fn new() -> Self {
        let r = Self(tempfile::tempdir().unwrap());
        fs::create_dir(r.0.path().join("repo")).unwrap();
        r.git(&["init", "-qb", "main"]);
        r.write("keep", "base");
        r.write("dir/one", "first");
        r.write("dir/two", "second");
        symlink("keep", r.0.path().join("repo/link")).unwrap();
        r.git(&["add", "."]);
        r.git(&["commit", "-qm", "base"]);
        r.vepo(&["init"]);
        r.vepo(&["new", "work"]);
        r
    }

    fn write(&self, path: &str, bytes: &str) {
        let p = self.0.path().join("repo").join(path);
        fs::create_dir_all(p.parent().unwrap()).unwrap();
        fs::write(p, bytes).unwrap();
    }

    fn run(&self, bin: &str, args: &[&str], success: bool) -> String {
        let out = Command::new(bin)
            .current_dir(self.0.path().join("repo"))
            .args(args)
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", self.0.path())
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("GIT_AUTHOR_NAME", "Fixture")
            .env("GIT_AUTHOR_EMAIL", "fixture@example.invalid")
            .env("GIT_COMMITTER_NAME", "Fixture")
            .env("GIT_COMMITTER_EMAIL", "fixture@example.invalid")
            .output()
            .unwrap();
        assert_eq!(out.status.success(), success, "{args:?}: {out:?}");
        String::from_utf8(if success { out.stdout } else { out.stderr }).unwrap()
    }

    fn git(&self, args: &[&str]) -> String {
        self.run("git", args, true)
    }
    fn vepo(&self, args: &[&str]) -> String {
        self.run(VEPO, args, true)
    }

    fn add(&self, name: &str, paths: &[&str]) {
        let edits: Vec<_> = paths
            .iter()
            .map(|p| json!({"path":p, "content":p}))
            .collect();
        self.write(".git/edits", &json!(edits).to_string());
        self.vepo(&["edit", name, "--batch", ".git/edits"]);
    }

    // Old stores can contain impossible trees. Seed the original invalid
    // operations directly, bypassing today's edit-time admission checks.
    fn legacy_add(&self, paths: &[&str]) {
        use vepo_core::{DeltaOp, OpKind, OpTier, Provenance, VepoStore};
        let store = VepoStore::open(self.0.path().join("repo")).unwrap();
        let mut work = store.resolve("work").unwrap();
        for &path in paths {
            work.ops.push(DeltaOp {
                path: path.into(),
                key: "file:*".into(),
                tier: OpTier::Blob,
                op: OpKind::PutBlob {
                    blob: store.put_blob(path.as_bytes()).unwrap(),
                    executable: false,
                    base_hash: None,
                },
            });
        }
        store
            .create_root_delta(
                "work",
                work.base,
                work.ops,
                Provenance::new("fixture", "legacy edits"),
                true,
            )
            .unwrap();
    }

    fn markers(&self) -> std::collections::BTreeMap<std::ffi::OsString, Vec<u8>> {
        let dir = self.0.path().join("repo/.vepo/exports");
        if !dir.exists() {
            return Default::default();
        }
        fs::read_dir(dir)
            .unwrap()
            .map(|f| {
                let f = f.unwrap();
                (f.file_name(), fs::read(f.path()).unwrap())
            })
            .collect()
    }

    fn refuse(&self, args: &[&str], reason: &str) {
        let before = self.git(&["show-ref"]);
        let index = self.git(&["write-tree"]);
        let prior = self.markers();
        let error = self.run(VEPO, args, false);
        assert!(error.contains(reason), "{args:?}: {error}");
        assert_eq!(self.git(&["show-ref"]), before);
        assert_eq!(self.git(&["write-tree"]), index);
        assert_eq!(self.markers(), prior);
        assert!(self.git(&["diff", "--name-only"]).is_empty());
    }
}

#[test]
fn publication_tree_rejects_incompatible_leaves_on_export_and_both_land_paths() {
    let r = Repo::new();
    r.legacy_add(&["a/b", "a-", "a"]);
    let head = r.git(&["rev-parse", "HEAD"]);
    r.refuse(&["export", "work", "-b", "out"], "path conflict");
    r.refuse(&["land", "work", "--include-new"], "path conflict");
    r.refuse(
        &[
            "land",
            "work",
            "--include-new",
            "--expected-head",
            head.trim(),
        ],
        "path conflict",
    );
    for p in ["a", "a/b"] {
        assert_eq!(r.vepo(&["read", "work", p]), p);
    }
}

#[test]
fn publication_tree_requires_explicit_removal_of_displaced_entries() {
    let r = Repo::new();
    r.legacy_add(&["keep/sub"]);
    r.refuse(&["export", "work", "-b", "out"], "path conflict");
    r.vepo(&["rm", "work", "keep"]);
    r.vepo(&["rm", "work", "dir/one"]);
    r.legacy_add(&["dir"]);
    r.refuse(&["export", "work", "-b", "out"], "path conflict");
    r.vepo(&["rm", "work", "dir/two"]);
    r.add("work", &["a", "ab/b"]);
    r.vepo(&["export", "work", "-b", "out"]);
    assert_eq!(
        r.git(&["ls-tree", "-rz", "--name-only", "out"]),
        "a\0ab/b\0dir\0keep/sub\0link\0"
    );
    r.vepo(&["land", "work", "--include-new"]);
    assert_eq!(
        r.git(&["rev-parse", "HEAD^{tree}"]),
        r.git(&["rev-parse", "out^{tree}"])
    );
}

#[test]
fn publication_tree_append_checks_the_actual_tip_in_both_directions() {
    for (first, second) in [("a", "a/b"), ("a/b", "a")] {
        let r = Repo::new();
        r.vepo(&["new", "other"]);
        r.add("work", &[first]);
        r.add("other", &[second]);
        r.vepo(&["export", "work", "-b", "out"]);
        r.refuse(
            &["export", "other", "--append", "-b", "out"],
            "path conflict",
        );
    }
}

#[test]
fn publication_tree_append_compares_link_kind_even_for_identical_blob() {
    let r = Repo::new();
    r.vepo(&["mv", "work", "link", "moved"]);
    r.git(&["checkout", "-qb", "out"]);
    r.write("moved", "keep");
    r.git(&["add", "moved"]);
    r.git(&["commit", "-qm", "independent regular file"]);
    r.git(&["checkout", "-q", "main"]);
    r.refuse(
        &["export", "work", "--append", "-b", "out"],
        "append conflict",
    );
    assert!(r.git(&["ls-tree", "out", "moved"]).starts_with("100644 "));
}

#[test]
fn publication_tree_followup_preserves_an_independent_tip_addition() {
    let r = Repo::new();
    r.vepo(&["new", "other"]);
    r.add("other", &["independent"]);
    r.vepo(&["export", "other", "-b", "out"]);
    r.add("work", &["first"]);
    r.vepo(&["export", "work", "--append", "-b", "out"]);
    let merged = r.git(&["rev-parse", "out"]);
    r.vepo(&["export", "work", "--append", "-b", "out"]);
    assert_eq!(r.git(&["rev-parse", "out"]), merged);
    r.add("work", &["second"]);
    r.vepo(&["export", "work", "--append", "-b", "out"]);
    for name in ["independent", "first", "second"] {
        assert_eq!(r.git(&["show", &format!("out:{name}")]), name);
    }
}

#[test]
fn publication_tree_append_merges_mode_and_bytes_independently() {
    let r = Repo::new();
    r.add("work", &["keep"]);
    r.git(&["checkout", "-qb", "out"]);
    use std::os::unix::fs::PermissionsExt;
    fs::set_permissions(
        r.0.path().join("repo/keep"),
        fs::Permissions::from_mode(0o755),
    )
    .unwrap();
    r.git(&["add", "keep"]);
    r.git(&["commit", "-qm", "mode only"]);
    r.git(&["checkout", "-q", "main"]);
    r.vepo(&["export", "work", "--append", "-b", "out"]);
    assert!(r.git(&["ls-tree", "out", "keep"]).starts_with("100755 "));
    assert_eq!(r.git(&["show", "out:keep"]), "keep");
}

#[test]
fn publication_tree_integrated_parent_cannot_undo_half_a_rename() {
    let r = Repo::new();
    r.git(&["checkout", "-qb", "out"]);
    r.git(&["mv", "keep", "renamed"]);
    r.git(&["commit", "-qm", "outside rename"]);
    r.git(&["checkout", "-q", "main"]);
    r.add("work", &["renamed"]);
    r.refuse(
        &[
            "export",
            "work",
            "--append",
            "-b",
            "out",
            "--merge-parent",
            "HEAD",
        ],
        "--append --merge-parent",
    );
}

#[test]
fn publication_tree_legacy_marker_cannot_authorize_replacing_the_tip() {
    let r = Repo::new();
    r.vepo(&["new", "other"]);
    r.add("other", &["independent"]);
    r.vepo(&["export", "other", "-b", "out"]);
    r.add("work", &["first"]);
    r.vepo(&["export", "work", "--append", "-b", "out"]);
    let path = fs::read_dir(r.0.path().join("repo/.vepo/exports"))
        .unwrap()
        .next()
        .unwrap()
        .unwrap()
        .path();
    let old = fs::read_to_string(&path).unwrap();
    fs::write(
        &path,
        old.lines().take(3).collect::<Vec<_>>().join("\n") + "\n",
    )
    .unwrap();
    r.add("work", &["second"]);
    r.vepo(&["export", "work", "--append", "-b", "out"]);
    assert_eq!(r.git(&["show", "out:independent"]), "independent");
}

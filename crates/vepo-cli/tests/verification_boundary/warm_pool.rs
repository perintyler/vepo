//! These must run with capture. Private diagnostics cannot exercise idle reuse.
use super::Fixture;
use std::{
    fs,
    os::unix::fs::{symlink, PermissionsExt},
    path::PathBuf,
};

impl Fixture {
    fn commit_base(&self, line: &str) {
        self.git(&["add", "-A"]);
        self.git(&["commit", "-qm", line]);
        self.ok(&["new", line]);
    }

    fn warm_run(&self, line: &str) -> (PathBuf, String) {
        let out = self.ok(&[
            "run",
            line,
            "--",
            "python3",
            "-I",
            "-B",
            "-c",
            r#"
import os, subprocess
print(os.getcwd())
print(os.stat('.').st_dev, os.stat('.').st_ino)
print(subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
print(subprocess.check_output(['git','write-tree'],text=True).strip())
"#,
        ]);
        let mut lines = out.lines();
        let slot = PathBuf::from(lines.next().unwrap());
        assert!(slot.starts_with(self.0.path().canonicalize().unwrap().join("pool")));
        let id = lines.next().unwrap().to_owned();
        assert_eq!(
            lines.next().unwrap(),
            self.git(&["rev-parse", "HEAD"]).trim()
        );
        assert_eq!(
            lines.next().unwrap(),
            self.git(&["rev-parse", "HEAD^{tree}"]).trim()
        );
        (slot, id)
    }

    fn must_preserve(&self, line: &str) {
        let (rc, stdout, _) = self.run(
            env!("CARGO_BIN_EXE_vepo"),
            &["run", line, "--", "echo", "unexpected-launch"],
        );
        assert_ne!(rc, 0);
        assert!(!stdout.contains("unexpected-launch"));
    }
}

fn transition(count: usize) {
    let f = Fixture::new();
    let repo = f.0.path().join("repo");
    symlink("source", repo.join("pair")).unwrap();
    symlink("first", repo.join("retarget")).unwrap();
    for p in ["remove", "script", "plain", "to-link"] {
        fs::write(repo.join(p), "source").unwrap();
    }
    fs::set_permissions(repo.join("script"), fs::Permissions::from_mode(0o755)).unwrap();
    f.commit_base("older");
    let (slot, id) = f.warm_run("older");
    assert_eq!(
        fs::read_link(slot.join("pair")).unwrap().to_str(),
        Some("source")
    );
    let old = fs::File::open(slot.join("script")).unwrap();
    for p in ["remove", "pair", "retarget", "to-link"] {
        fs::remove_file(repo.join(p)).unwrap();
    }
    fs::write(repo.join("pair"), "regular").unwrap();
    symlink("second", repo.join("retarget")).unwrap();
    symlink("source", repo.join("to-link")).unwrap();
    fs::set_permissions(repo.join("script"), fs::Permissions::from_mode(0o644)).unwrap();
    fs::set_permissions(repo.join("plain"), fs::Permissions::from_mode(0o755)).unwrap();
    for i in 6..count {
        fs::write(repo.join(format!("f{i}")), i.to_string()).unwrap();
    }
    f.commit_base("newer");
    assert_eq!(
        f.git(&["diff", "--name-only", "--no-renames", "HEAD^", "HEAD"])
            .lines()
            .count(),
        count
    );
    assert_eq!(
        f.warm_run("newer"),
        (slot.clone(), id),
        "wrong root at {count}"
    );
    assert!(slot.join("pair").symlink_metadata().unwrap().is_file());
    assert_eq!(fs::read(slot.join("pair")).unwrap(), b"regular");
    assert_eq!(fs::read(slot.join("source")).unwrap(), b"base\n");
    assert_eq!(
        fs::read_link(slot.join("retarget")).unwrap().to_str(),
        Some("second")
    );
    assert_eq!(
        fs::read_link(slot.join("to-link")).unwrap().to_str(),
        Some("source")
    );
    assert_eq!(
        slot.join("remove").symlink_metadata().unwrap_err().kind(),
        std::io::ErrorKind::NotFound
    );
    assert_eq!(
        slot.join("script").metadata().unwrap().permissions().mode() & 0o111,
        0
    );
    assert_ne!(
        slot.join("plain").metadata().unwrap().permissions().mode() & 0o111,
        0
    );
    assert_ne!(
        old.metadata().unwrap().permissions().mode() & 0o111,
        0,
        "mutated old inode"
    );
    for i in 6..count {
        assert_eq!(
            fs::read_to_string(slot.join(format!("f{i}"))).unwrap(),
            i.to_string()
        );
    }
}

macro_rules! boundary {
    ($name:ident,$n:literal) => {
        #[test]
        fn $name() {
            transition($n);
        }
    };
}
boundary!(paths_32, 32);
boundary!(paths_33, 33);
boundary!(paths_63, 63);
boundary!(paths_64, 64);
boundary!(paths_250, 250);
boundary!(paths_251, 251);

#[test]
fn unexpected_edit_blocks_entire_batch_including_deletion() {
    let f = Fixture::new();
    let (slot, _) = f.warm_run("alpha");
    let repo = f.0.path().join("repo");
    fs::write(slot.join("source"), "late\n").unwrap();
    fs::remove_file(repo.join("source")).unwrap();
    fs::write(repo.join("marker"), "new\n").unwrap();
    f.commit_base("next");
    f.must_preserve("next");
    assert_eq!(fs::read(slot.join("source")).unwrap(), b"late\n");
    assert_eq!(fs::read(slot.join("marker")).unwrap(), b"alpha\n");
    assert!(slot.join(".vepo-slot-dirty").exists() || slot.join(".vepo-slot-quarantined").exists());
    assert_ne!(f.warm_run("next").0, slot);
}

#[test]
fn retained_overlay_is_not_permission_to_overwrite_a_late_edit() {
    for advance in [false, true] {
        let f = Fixture::new();
        let (slot, _) = f.warm_run("beta");
        assert_eq!(fs::read(slot.join("marker")).unwrap(), b"beta\n");
        fs::write(slot.join("marker"), "late\n").unwrap();
        if advance {
            fs::write(f.0.path().join("repo/marker"), "new\n").unwrap();
            f.commit_base("next");
        }
        f.must_preserve(if advance { "next" } else { "alpha" });
        assert_eq!(fs::read(slot.join("marker")).unwrap(), b"late\n");
    }
}

#[test]
fn shape_swap_preserves_unaccounted_child() {
    let f = Fixture::new();
    let repo = f.0.path().join("repo");
    fs::create_dir(repo.join("dir")).unwrap();
    fs::write(repo.join("dir/file"), "old").unwrap();
    f.commit_base("old");
    let (slot, _) = f.warm_run("old");
    fs::write(slot.join("dir/local"), "keep").unwrap();
    fs::remove_file(repo.join("dir/file")).unwrap();
    fs::remove_dir(repo.join("dir")).unwrap();
    fs::write(repo.join("dir"), "new").unwrap();
    f.commit_base("next");
    f.must_preserve("next");
    assert_eq!(fs::read(slot.join("dir/local")).unwrap(), b"keep");
    assert_eq!(fs::read(slot.join("dir/file")).unwrap(), b"old");
}

#[cfg(debug_assertions)]
#[test]
fn interrupted_batch_is_not_a_reusable_root() {
    let f = Fixture::new();
    let (slot, _) = f.warm_run("alpha");
    let repo = f.0.path().join("repo");
    for p in ["marker", "source"] {
        fs::write(repo.join(p), "new").unwrap();
    }
    f.commit_base("next");
    let (rc, stdout, _) = f.run_env(
        env!("CARGO_BIN_EXE_vepo"),
        &["run", "next", "--", "echo", "unexpected-launch"],
        &[
            ("VEPO_TEST_HOOKS", "1"),
            ("VEPO_TEST_CRASH_ROLL_AFTER", "1"),
        ],
    );
    assert_eq!(rc, 86);
    assert!(!stdout.contains("unexpected-launch"));
    assert_eq!(fs::read(slot.join("marker")).unwrap(), b"new");
    assert_eq!(fs::read(slot.join("source")).unwrap(), b"base\n");
    assert!(slot.join(".vepo-slot-dirty").is_file());
    assert_ne!(f.warm_run("next").0, slot);
    assert_eq!(fs::read(slot.join("source")).unwrap(), b"base\n");
}

#[test]
fn stale_overlay_record_cannot_authorize_recreated_root() {
    let f = Fixture::new();
    let (slot, _) = f.warm_run("beta");
    let prior = slot.with_file_name("prior");
    fs::rename(&slot, &prior).unwrap();
    fs::create_dir(&slot).unwrap();
    for entry in fs::read_dir(&prior).unwrap() {
        let entry = entry.unwrap();
        fs::rename(entry.path(), slot.join(entry.file_name())).unwrap();
    }
    f.must_preserve("alpha");
    assert_eq!(fs::read(slot.join("marker")).unwrap(), b"beta\n");
}

#[test]
fn name_alias_is_not_a_distinct_addition() {
    let f = Fixture::new();
    let (slot, _) = f.warm_run("alpha");
    let repo = f.0.path().join("repo");
    if !slot.join("SOURCE").exists() {
        return;
    }
    f.git(&["mv", "source", "temp"]);
    f.git(&["mv", "temp", "SOURCE"]);
    fs::write(repo.join("SOURCE"), "new").unwrap();
    f.commit_base("next");
    f.must_preserve("next");
    assert_eq!(fs::read(slot.join("source")).unwrap(), b"base\n");
}

#[test]
fn setup_cannot_reintroduce_a_deleted_file() {
    let f = Fixture::new();
    let repo = f.0.path().join("repo");
    fs::create_dir(repo.join("dist")).unwrap();
    let path = repo.join("dist/code");
    fs::write(&path, "tracked").unwrap();
    f.commit_base("old");
    let (slot, _) = f.warm_run("old");
    fs::remove_file(&path).unwrap();
    f.commit_base("next");
    // The host artifact importer runs after the base writer.
    fs::write(&path, "untracked").unwrap();
    let (rc, out, _) = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "run",
            "next",
            "--",
            "sh",
            "-c",
            "if test -e dist/code; then echo leaked; fi",
        ],
    );
    assert!(!out.contains("leaked"));
    if rc != 0 {
        assert!(slot.join(".vepo-slot-dirty").is_file());
    } else {
        assert!(slot.join("dist/code").symlink_metadata().is_err());
    }
    assert_eq!(fs::read(path).unwrap(), b"untracked");
}

#[test]
fn replacing_an_old_ancestor_with_a_link_refuses_before_writes() {
    let f = Fixture::new();
    let repo = f.0.path().join("repo");
    fs::create_dir(repo.join("dir")).unwrap();
    fs::write(repo.join("dir/file"), "old").unwrap();
    f.commit_base("old");
    let (slot, _) = f.warm_run("old");
    let saved = slot.join("saved");
    fs::rename(slot.join("dir"), &saved).unwrap();
    symlink("saved", slot.join("dir")).unwrap();
    fs::write(repo.join("dir/file"), "new").unwrap();
    f.commit_base("next");
    f.must_preserve("next");
    assert_eq!(fs::read(saved.join("file")).unwrap(), b"old");
}

#[test]
fn raw_link_targets_survive_advance() {
    use std::{ffi::OsStr, os::unix::ffi::OsStrExt};
    let f = Fixture::new();
    let (slot, id) = f.warm_run("alpha");
    let raw = OsStr::from_bytes(b"raw-\xff");
    symlink(raw, f.0.path().join("repo/link")).unwrap();
    f.commit_base("next");
    assert_eq!(f.warm_run("next"), (slot.clone(), id));
    assert_eq!(fs::read_link(slot.join("link")).unwrap().as_os_str(), raw);
}

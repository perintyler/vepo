//! Native one-shot runs must save exact changes or leave the original directory retrievable.
use super::Fixture;
use std::{
    fs,
    os::unix::fs::symlink,
    path::PathBuf,
    time::{Duration, Instant},
};

const VEPO: &str = env!("CARGO_BIN_EXE_vepo");

impl Fixture {
    fn input_id(&self) -> String {
        vepo_core::VepoStore::open(self.0.path().join("repo"))
            .unwrap()
            .resolve("alpha")
            .unwrap()
            .id
            .0
    }

    fn recovery(&self, result: (i32, String, String), code: i32) -> PathBuf {
        let (rc, _, error) = result;
        let slot = self
            .0
            .path()
            .canonicalize()
            .unwrap()
            .join("pool/repo/slot-0");
        eprintln!(
            "after run: source={:?}, dirty={}",
            fs::read_to_string(slot.join("source")),
            slot.join(".vepo-slot-dirty").exists()
        );
        assert_ne!(rc, 0);
        assert!(error.contains("CAPTURE_FAILED"), "{error}");
        assert!(error.contains(&format!("child exit {code}")), "{error}");
        // TMPDIR can use /var while canonical paths start with /private/var.
        // Check the directory in the recovery instruction itself.
        let reported = error
            .split_once("Slot held for recovery at ")
            .and_then(|(_, s)| s.split_once(". Inspect the working files"))
            .unwrap_or_else(|| panic!("{error}"))
            .0;
        assert_eq!(fs::canonicalize(reported).unwrap(), slot);
        assert!(slot.join(".vepo-slot-dirty").exists());
        assert!(slot.join(".vepo-slot-quarantined").is_file());
        assert_eq!(fs::read(slot.join("source")).unwrap(), b"critical\n");
        self.ok(&["gc"]);
        self.ok(&["run", "beta", "--", "grep", "-qx", "base", "source"]);
        self.ok(&["gc"]);
        assert_eq!(fs::read(slot.join("source")).unwrap(), b"critical\n");
        slot
    }
}

#[test]
fn same_bytes_replace_link_and_nonzero_child_still_saves() {
    let f = Fixture::new();
    symlink("source", f.0.path().join("repo/link")).unwrap();
    f.git(&["add", "link"]);
    f.git(&["commit", "-qm", "base link"]);
    f.ok(&["new", "save"]);
    let (code, _, _) = f.run(
        VEPO,
        &[
            "run",
            "save",
            "--",
            "sh",
            "-ec",
            "rm link; printf source > link; chmod +x marker; exit 19",
        ],
    );
    assert_eq!(code, 19);
    f.ok(&[
        "verify",
        "save",
        "--",
        "sh",
        "-ec",
        "test -x marker; test ! -L link; test \"$(cat link)\" = source",
    ]);
    f.ok(&["export", "save", "--branch", "result"]);
    assert!(f.git(&["ls-tree", "result", "link"]).starts_with("100644 "));
    assert!(f
        .git(&["ls-tree", "result", "marker"])
        .starts_with("100755 "));
    f.ok(&["run", "save", "--", "test", "!", "-L", "link"]);
}

#[test]
fn tracked_descendants_override_directory_exclusions() {
    let f = Fixture::new();
    let repo = f.0.path().join("repo");
    for dir in ["target", "src/target", "venv", "node_modules/fixture"] {
        fs::create_dir_all(repo.join(dir)).unwrap();
        fs::write(repo.join(dir).join("tracked.log"), "base\n").unwrap();
        fs::write(repo.join(dir).join("gone.log"), "delete\n").unwrap();
    }
    f.git(&["add", "-f", "target", "src/target", "venv", "node_modules"]);
    f.git(&["commit", "-qm", "tracked ignores"]);
    f.ok(&["new", "save"]);
    f.ok(&[
        "run",
        "save",
        "--",
        "sh",
        "-ec",
        r#"for dir in target src/target venv node_modules/fixture; do
      grep -qx base "$dir/tracked.log"
      printf 'edit\n' > "$dir/replace"
      mv "$dir/replace" "$dir/tracked.log"
      rm "$dir/gone.log"
    done"#,
    ]);
    f.ok(&["export", "save", "--branch", "result"]);
    for dir in ["target", "src/target", "venv", "node_modules/fixture"] {
        assert_eq!(
            f.git(&["show", &format!("result:{dir}/tracked.log")]),
            "edit\n"
        );
        assert!(f
            .git(&["ls-tree", "result", "--", &format!("{dir}/gone.log")])
            .is_empty());
    }
}

#[test]
fn chmod_only_and_atomic_replacement_preserving_mtime() {
    let f = Fixture::new();
    f.ok(&[
        "run",
        "alpha",
        "--",
        "python3",
        "-I",
        "-B",
        "-c",
        r#"
import os
from pathlib import Path
p=Path("source")
s=p.stat()
Path("fresh").write_bytes(b"edit\n")
os.utime("fresh",ns=(s.st_atime_ns,s.st_mtime_ns))
os.replace("fresh",p)
assert p.stat().st_mtime_ns == s.st_mtime_ns
Path("marker").chmod(0o755)
os.symlink("marker","added")
"#,
    ]);
    f.ok(&[
        "run",
        "alpha",
        "--",
        "sh",
        "-ec",
        "test -x marker; test -L added; rm added; ln -s source added",
    ]);
    f.ok(&[
        "verify",
        "alpha",
        "--",
        "sh",
        "-ec",
        "test -x marker; grep -qx edit source; test \"$(readlink added)\" = source",
    ]);
}

#[test]
fn unrepresentable_link_preserves_other_writes() {
    let f = Fixture::new();
    let before = f.input_id();
    let out = f.run(
        VEPO,
        &[
            "run",
            "alpha",
            "--",
            "python3",
            "-I",
            "-B",
            "-c",
            r#"
import os
open("source","w").write("critical\n")
os.symlink(b"bad-\xff","zz")
"#,
        ],
    );
    let slot = f.recovery(out, 0);
    assert_eq!(
        fs::read_link(slot.join("zz"))
            .unwrap()
            .as_os_str()
            .as_encoded_bytes(),
        b"bad-\xff"
    );
    assert_eq!(f.input_id(), before);
}

#[test]
fn incomplete_observation_preserves_all_edits() {
    let f = Fixture::new();
    let before = f.input_id();
    // Privileged runners may still enumerate mode 000. Use a special leaf
    // there so the observer must still reject an incomplete source view.
    let script = r#"
        echo critical > source
        mkdir blocked
        echo hidden > blocked/file
        chmod 000 blocked
        if test -r blocked; then mkfifo unsupported; fi
        exit 17
    "#;
    let out = f.run(VEPO, &["run", "alpha", "--", "sh", "-ec", script]);
    let blocked = f.0.path().join("pool/repo/slot-0/blocked");
    if blocked.exists() {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(&blocked, fs::Permissions::from_mode(0o700)).unwrap();
    }
    let slot = f.recovery(out, 17);
    assert_eq!(fs::read(slot.join("blocked/file")).unwrap(), b"hidden\n");
    assert_eq!(f.input_id(), before);
}

#[test]
fn database_refusal_does_not_reset_unsaved_work() {
    let f = Fixture::new();
    let before = f.input_id();
    f.run_sql("CREATE TRIGGER fail_save BEFORE UPDATE ON refs WHEN OLD.name = 'alpha' BEGIN SELECT RAISE(ABORT, 'fixture refusal'); END");
    let out = f.run(
        VEPO,
        &[
            "run",
            "alpha",
            "--",
            "sh",
            "-ec",
            "echo critical > source; echo unique > brand_new",
        ],
    );
    f.run_sql("DROP TRIGGER fail_save");
    assert!(out.2.contains("fixture refusal"));
    assert!(out.2.contains("no new Delta confirmed"));
    let slot = f.recovery(out, 0);
    assert_eq!(fs::read(slot.join("brand_new")).unwrap(), b"unique\n");
    assert_eq!(f.input_id(), before);
}

impl Fixture {
    fn run_sql(&self, sql: &str) {
        let script = "import sqlite3,sys; db=sqlite3.connect('.vepo/vepo.db'); db.execute(sys.argv[1]); db.commit()";
        let (rc, _, _) = self.run("python3", &["-I", "-B", "-c", script, sql]);
        assert_eq!(rc, 0);
    }
}

#[test]
fn concurrent_reference_wins_without_destroying_command_edits() {
    let f = Fixture::new();
    let slot = f.0.path().join("pool/repo/slot-0");
    let (out, winner) = std::thread::scope(|scope| {
        let worker = scope.spawn(|| {
            f.run(
                VEPO,
                &[
                    "run",
                    "alpha",
                    "--",
                    "python3",
                    "-I",
                    "-B",
                    "-c",
                    r#"
import time
from pathlib import Path
Path("source").write_bytes(b"critical\n")
Path("waiting").touch()
for _ in range(600):
    if Path("released").exists(): break
    time.sleep(.025)
else: raise RuntimeError("parent timeout")
"#,
                ],
            )
        });
        let until = Instant::now() + Duration::from_secs(12);
        while !slot.join("waiting").exists() {
            assert!(Instant::now() < until && !worker.is_finished());
            std::thread::sleep(Duration::from_millis(20));
        }
        f.ok(&[
            "edit",
            "alpha",
            "marker",
            "--replace",
            "alpha",
            "--with",
            "winner",
        ]);
        let id = f.input_id();
        fs::write(slot.join("released"), "").unwrap();
        (worker.join().unwrap(), id)
    });
    f.recovery(out, 0);
    assert_eq!(f.input_id(), winner);
    assert_eq!(f.ok(&["read", "alpha", "marker"]), "winner\n");
    assert_eq!(f.ok(&["read", "alpha", "source"]), "base\n");
}

#[test]
fn teardown_late_write_cannot_be_erased_by_cached_cleanup() {
    let f = Fixture::new();
    let out = f.run(
        VEPO,
        &[
            "run",
            "alpha",
            "--on-teardown",
            "echo critical > \"$VEPO_MOUNT_PATH/source\"",
            "--",
            "sh",
            "-ec",
            "echo saved > source",
        ],
    );
    assert!(
        out.2.contains(&format!("saved Delta {}", f.input_id())),
        "{}",
        out.2
    );
    f.recovery(out, 0);
    assert_eq!(f.ok(&["read", "alpha", "source"]), "saved\n");
}

#[test]
fn stored_delta_must_project_the_saved_bytes_before_ref_update() {
    let f = Fixture::new();
    let before = f.input_id();
    // Fault injection is restricted to this temporary repository's database.
    f.run_sql("CREATE TRIGGER lose_ops AFTER INSERT ON deltas BEGIN UPDATE deltas SET ops_json='[]' WHERE id=NEW.id; END");
    let out = f.run(
        VEPO,
        &["run", "alpha", "--", "sh", "-ec", "echo critical > source"],
    );
    f.run_sql("DROP TRIGGER lose_ops");
    f.recovery(out, 0);
    assert_eq!(f.input_id(), before);
}

#[test]
fn private_staged_version_and_working_bytes_survive_refusal() {
    let f = Fixture::new();
    let before = f.input_id();
    let out = f.run(
        VEPO,
        &[
            "run",
            "alpha",
            "--",
            "sh",
            "-ec",
            "echo staged > source; git add source; echo critical > source",
        ],
    );
    let slot = f.recovery(out, 0);
    assert_eq!(f.input_id(), before);
    assert_eq!(
        f.git(&["-C", slot.to_str().unwrap(), "show", ":source"]),
        "staged\n"
    );
}

use std::{fs, process::Command};

#[test]
fn unsupported_store_must_not_turn_a_delta_read_into_a_git_read() {
    let root = tempfile::tempdir().unwrap();
    let repo = root.path().join("repo");
    fs::create_dir(&repo).unwrap();
    let run = |bin: &str, args: &[&str]| {
        Command::new(bin)
            .args(args)
            .current_dir(&repo)
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", root.path())
            .env("VEPO_DATA_DIR", root.path().join("data"))
            .env("VEPO_SKELETON_DIR", root.path().join("pool"))
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .output()
            .unwrap()
    };
    let ok = |bin: &str, args: &[&str]| {
        let out = run(bin, args);
        assert!(out.status.success(), "{args:?} {out:?}");
        out.stdout
    };
    let vepo = env!("CARGO_BIN_EXE_vepo");
    ok("git", &["init", "-qb", "main"]);
    fs::write(repo.join("file"), b"git\n").unwrap();
    ok("git", &["add", "file"]);
    ok(
        "git",
        &[
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "base",
        ],
    );
    ok("git", &["branch", "shared"]);

    let read = ["read", "shared", "file"];
    assert_eq!(ok(vepo, &read), b"git\n");
    assert!(!repo.join(".vepo/vepo.db").exists());
    ok(vepo, &["init"]);
    ok(vepo, &["new", "shared"]);
    ok(
        vepo,
        &[
            "edit",
            "shared",
            "file",
            "--replace",
            "git",
            "--with",
            "delta",
        ],
    );
    assert_eq!(ok(vepo, &read), b"delta\n");

    ok(
        "python3",
        &[
            "-IB",
            "-c",
            "import sqlite3; sqlite3.connect('.vepo/vepo.db').execute('PRAGMA user_version=4')",
        ],
    );
    // Compare the logical store, including committed updates still in the WAL.
    let snapshot = || {
        ok(
            "python3",
            &[
                "-IB",
                "-c",
                r#"
import sqlite3
db = sqlite3.connect('file:.vepo/vepo.db?mode=ro', uri=True)
assert db.execute('PRAGMA user_version').fetchone() == (4,)
print(*db.iterdump(), sep='\n')
"#,
            ],
        )
    };
    let before = snapshot();
    for args in [&read[..], &["status"], &["new", "child"]] {
        let out = run(vepo, args);
        assert!(!out.status.success(), "{args:?} {out:?}");
        assert!(
            String::from_utf8_lossy(&out.stderr).contains("unsupported store schema"),
            "{args:?} {out:?}"
        );
        assert!(out.stdout.is_empty(), "{args:?} {out:?}");
        assert_eq!(snapshot(), before, "{args:?}");
    }
}

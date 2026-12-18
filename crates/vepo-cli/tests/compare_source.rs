//! An explicitly requested regression source must participate in the comparison.
#![cfg(unix)]

use serde_json::Value;
use std::{fs, process::Command};

#[test]
fn compare_requires_and_runs_the_requested_test_edits() {
    let home = tempfile::tempdir().unwrap();
    let root = home.path().join("repo");
    fs::create_dir_all(root.join("tests")).unwrap();
    let run = |program: &str, args: &[&str]| {
        Command::new(program)
            .current_dir(&root)
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", home.path())
            .env("VEPO_DATA_DIR", home.path().join("data"))
            .env("VEPO_SKELETON_DIR", home.path().join("pool"))
            .env("VEPO_NO_SHIM", "1")
            .args(args)
            .output()
            .unwrap()
    };
    fs::write(root.join("vepo.toml"), "backend = \"mac-skeleton\"\n").unwrap();
    for file in ["actual", "tests/expected"] {
        fs::write(root.join(file), "base\n").unwrap();
    }
    for args in [
        &["init", "-qb", "main"][..],
        &["add", "."],
        &[
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "base",
        ],
    ] {
        let out = run("git", args);
        assert!(out.status.success(), "{out:?}");
    }
    let vepo = |args: &[&str]| run(env!("CARGO_BIN_EXE_vepo"), args);
    let checked = |args: &[&str]| {
        let out = vepo(args);
        assert!(out.status.success(), "{args:?}: {out:?}");
        out.stdout
    };
    checked(&["init"]);
    for (name, file, replacement) in [
        ("good", "actual", "fixed"),
        ("bad", "actual", "wrong"),
        ("oracle", "tests/expected", "fixed"),
    ] {
        checked(&["new", name]);
        checked(&[
            "edit",
            name,
            file,
            "--replace",
            "base",
            "--with",
            replacement,
        ]);
    }

    // The second request has another valid test source. A nonempty matrix
    // alone would not prove that the requested source contributed any tests.
    for args in [
        &[
            "compare",
            "good",
            "bad",
            "--test-from",
            "oracle",
            "--",
            "true",
        ][..],
        &[
            "compare",
            "good",
            "oracle",
            "--cross-test",
            "--test-from",
            "bad",
            "--",
            "true",
        ],
    ] {
        let out = vepo(args);
        assert!(
            !out.status.success() && String::from_utf8_lossy(&out.stderr).contains("--test-from"),
            "{out:?}"
        );
    }

    let result: Value = serde_json::from_slice(&checked(&[
        "compare",
        "good",
        "bad",
        "--cross-test",
        "--test-from",
        "oracle",
        "--json",
        "--",
        "sh",
        "-ec",
        r#"test "$(cat actual)" = "$(cat tests/expected)""#,
    ]))
    .unwrap();
    let rows = result["matrix"].as_array().unwrap();
    assert_eq!(rows.len(), 3);
    for (name, code) in [("base", 1), ("good", 0), ("bad", 1)] {
        let row = rows.iter().find(|r| r["impl_ref"] == name).unwrap();
        assert_eq!(row["test_source_ref"], "oracle");
        assert_eq!(row["exit_code"], code, "{row}");
        assert_eq!(row["outcome"] == "pass", code == 0, "{row}");
    }
}

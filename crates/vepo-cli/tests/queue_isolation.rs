//! A queue may diagnose a smaller failure without changing what it accepts.
#![cfg(unix)]

use serde_json::{json, Value};
use std::{fs, process::Command};

fn queue(budget: &str, pair_code: u8, base_code: u8) -> Value {
    let home = tempfile::tempdir().unwrap();
    let repo = home.path().join("repo");
    fs::create_dir(&repo).unwrap();
    let run = |program: &str, args: &[&str]| {
        let out = Command::new(program)
            .current_dir(&repo)
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", home.path())
            .env("VEPO_DATA_DIR", home.path().join("data"))
            .env("VEPO_SKELETON_DIR", home.path().join("pool"))
            .env("VEPO_NO_SHIM", "1")
            .args(args)
            .output()
            .unwrap();
        assert!(out.status.success(), "{args:?}: {out:?}");
        out.stdout
    };
    let vepo = |args: &[&str]| run(env!("CARGO_BIN_EXE_vepo"), args);
    run("git", &["init", "-qb", "main"]);
    fs::write(repo.join("vepo.toml"), "backend = \"mac-skeleton\"\n").unwrap();
    fs::write(
        repo.join("check.sh"),
        format!(
            r#"flags=$(cat a b c) || exit 2
case "$flags" in
  000) exit {base_code} ;;
  1?1) exit {pair_code} ;;
  *) exit 0 ;;
esac
"#
        ),
    )
    .unwrap();
    let names = ["a", "b", "c"];
    for name in names {
        fs::write(repo.join(name), "0").unwrap();
    }
    run("git", &["add", "."]);
    run(
        "git",
        &[
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.org",
            "commit",
            "-qm",
            "base",
        ],
    );
    let head = run("git", &["rev-parse", "HEAD"]);
    vepo(&["init"]);
    for name in names {
        vepo(&["new", name]);
        vepo(&["edit", name, name, "--replace", "0", "--with", "1"]);
    }
    let store = vepo_core::VepoStore::open_readonly(&repo).unwrap();
    let ids = names.map(|name| store.resolve(name).unwrap().id.0);
    let out = vepo(&[
        "queue",
        "--isolate-budget",
        budget,
        "--json",
        "a",
        "b",
        "c",
        "--",
        "sh",
        "check.sh",
    ]);
    let report: Value = serde_json::from_slice(&out).unwrap();
    assert_eq!(report["accepted"], json!(["a", "b"]), "{report}");
    assert_eq!(report["accepted_delta_ids"], json!(&ids[..2]));
    assert_eq!(
        report["input_delta_ids"],
        json!({"a":ids[0],"b":ids[1],"c":ids[2]})
    );
    assert_eq!(report["incompatible"][0]["delta"], "c");
    assert_eq!(report["publication_eligible"], false);
    assert_eq!(run("git", &["rev-parse", "HEAD"]), head);
    let isolation = &report["isolation"];
    for (i, name) in names.iter().enumerate() {
        assert_eq!(isolation["sources"][i]["name"], *name);
        assert_eq!(isolation["sources"][i]["delta_id"], ids[i]);
    }
    isolation.clone()
}

#[test]
fn reuses_queue_checks_and_certifies_only_the_interacting_pair() {
    let result = queue("3", 1, 0);
    // Full set, three singletons and a+b already ran in the queue.
    assert_eq!(result["checks_reused"], 5, "{result}");
    assert_eq!(result["additional_checks"], 3);
    assert_eq!(result["base"], true);
    assert_eq!(result["minimal_failures"], json!([["a", "c"]]));
    assert_eq!(result["complete"], true);
}

#[test]
fn a_base_only_budget_leaves_the_pair_unknown() {
    let result = queue("1", 1, 0);
    assert_eq!(result["additional_checks"], 1);
    assert_eq!(result["base"], true);
    assert_eq!(result["minimal_failures"], json!([]));
    assert_eq!(result["complete"], false);
}

#[test]
fn non_assertion_exits_and_a_failing_base_withhold_attribution() {
    for (pair, base) in [(2, 0), (1, 1)] {
        let result = queue("3", pair, base);
        assert_eq!(result["base"], base == 0);
        assert_eq!(result["minimal_failures"], json!([]), "{result}");
        assert_eq!(result["complete"], false);
        assert_eq!(result["additional_checks"], if base == 0 { 3 } else { 1 });
    }
}

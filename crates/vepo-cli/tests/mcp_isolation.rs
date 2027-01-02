//! Verify the public MCP contract and independently count private executions.
#![cfg(unix)]
use serde_json::{json, Value};
use std::{
    fs,
    io::{BufRead, BufReader, Write},
    process::{Command, Stdio},
};

fn fixture(test: impl FnOnce(&mut dyn FnMut(Value) -> Value, &[String; 3], &std::path::Path)) {
    let home = tempfile::tempdir().unwrap();
    let repo = home.path().join("repo");
    fs::create_dir(&repo).unwrap();
    let command = |bin: &str| {
        let mut cmd = Command::new(bin);
        cmd.current_dir(&repo)
            .env_clear()
            .env("HOME", home.path())
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("VEPO_DATA_DIR", home.path().join("events"))
            .env("VEPO_SKELETON_DIR", home.path().join("pool"))
            .env("VEPO_NO_SHIM", "1");
        cmd
    };
    let run = |bin: &str, args: &[&str]| {
        let out = command(bin).args(args).output().unwrap();
        assert!(out.status.success(), "{args:?}: {out:?}");
        out.stdout
    };
    let vepo = env!("CARGO_BIN_EXE_vepo");
    run("git", &["init", "-qb", "main"]);
    fs::write(repo.join("vepo.toml"), "backend = \"mac-skeleton\"\n").unwrap();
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
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "seed",
        ],
    );
    let head = run("git", &["rev-parse", "HEAD"]);
    run(vepo, &["init"]);
    for name in names {
        run(vepo, &["new", name]);
        run(vepo, &["edit", name, name, "--replace", "0", "--with", "1"]);
    }
    run(vepo, &["new", "deps"]);
    fs::write(home.path().join("manifest"), "{}").unwrap();
    run(
        vepo,
        &["edit", "deps", "package.json", "--file", "../manifest"],
    );
    let latest = || {
        let store = vepo_core::VepoStore::open_readonly(&repo).unwrap();
        names.map(|name| store.resolve(name).unwrap().id.0)
    };
    let ids = latest();
    let mut server = command(vepo)
        .arg("mcp")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let mut replies = BufReader::new(server.stdout.take().unwrap()).lines();
    let mut id = 0;
    let mut verify = |args: Value| {
        id += 1;
        let req = json!({"jsonrpc":"2.0","id":id,"method":"tools/call","params":{"name":"vepo_verify","arguments":args}});
        writeln!(server.stdin.as_mut().unwrap(), "{req}").unwrap();
        let reply: Value = serde_json::from_str(&replies.next().unwrap().unwrap()).unwrap();
        assert_eq!(reply["id"], id, "{reply}");
        reply["result"].clone()
    };
    test(&mut verify, &ids, &home.path().join("calls"));
    assert!(server.wait().unwrap().success());
    assert_eq!(run("git", &["rev-parse", "HEAD"]), head);
    assert_eq!(latest(), ids);
}

#[test]
fn isolation_finds_both_interactions_and_runs_each_subset_once() {
    fixture(|verify, ids, calls| {
        // Only the full command's output belongs in the normal verify result.
        let script = r#"flags=$(cat a b c) || exit 2
echo "$flags" >> "$1" || exit 2
if test "$flags" = 111; then
    echo full
else
    echo subset-only
    echo subset-only >&2
fi
case "$flags" in 11?|1?1) exit 1;; *) exit 0;; esac"#;
        let args = json!({"deltas":["a","b","c"],"command":["sh","-c",script,"check",calls],"isolate_budget":256});
        let result = verify(args.clone());
        assert!(!result.to_string().contains("subset-only"));
        let report = &result["structuredContent"];
        assert_eq!(report["status"], "failed", "{result}");
        assert_eq!(report["exit_code"], 1);
        assert_eq!(report["verified"], false);
        assert_eq!(report["publication_eligible"], false);
        assert_eq!(report["stdout"].as_str().unwrap().trim(), "full");
        assert_eq!(report["pinned_delta_ids"], json!(ids));
        let isolation = &report["isolation"];
        assert_eq!(isolation["checks_reused"], 1, "{report}");
        assert_eq!(isolation["additional_checks"], 7);
        assert_eq!(isolation["complete"], true);
        assert_eq!(
            isolation["minimal_failures"],
            json!([["a", "b"], ["a", "c"]])
        );
        let trace = fs::read_to_string(calls).unwrap();
        let mut masks: Vec<_> = trace.lines().collect();
        masks.sort_unstable();
        assert_eq!(
            masks,
            ["000", "001", "010", "011", "100", "101", "110", "111"]
        );

        fs::remove_file(calls).unwrap();
        let mut limited = args;
        limited["isolate_budget"] = json!(1);
        let partial = verify(limited);
        let isolation = &partial["structuredContent"]["isolation"];
        assert_eq!(isolation["complete"], false, "{partial}");
        assert_eq!(isolation["minimal_failures"], json!([]));
        assert_eq!(fs::read_to_string(calls).unwrap(), "111\n000\n");
    });
}

#[test]
fn passing_checks_skip_search_and_invalid_requests_do_not_run() {
    fixture(|verify, ids, calls| {
        let args = json!({"deltas":["a","b"],"command":["sh","-c",r#"echo run >> "$1""#,"check",calls],"isolate_budget":1});
        for invalid in [json!(null), json!(0), json!(257), json!(1.5), json!("2")] {
            let mut req = args.clone();
            req["isolate_budget"] = invalid;
            let result = verify(req);
            assert_eq!(result["isError"], true, "{result}");
        }
        for deltas in [
            json!(["a"]),
            json!(["a", ids[0]]),
            json!(["a", "a"]),
            json!(["a", "deps"]),
        ] {
            let mut req = args.clone();
            req["deltas"] = deltas;
            let result = verify(req);
            assert_eq!(result["isError"], true, "{result}");
        }
        let result = verify(
            json!({"deltas":["a","b"],"virtual_compute":{"steps":[{"name":"check","command":["true"]}]},"isolate_budget":1}),
        );
        assert_eq!(result["isError"], true, "{result}");
        assert!(!calls.exists());
        let result = verify(args);
        let report = &result["structuredContent"];
        assert_eq!(report["status"], "passed", "{result}");
        assert!(report.get("isolation").is_none());
        assert_eq!(fs::read_to_string(calls).unwrap(), "run\n");
    });
}

#[test]
fn inconclusive_full_checks_never_start_an_isolation_search() {
    fixture(|verify, _, calls| {
        for (index, (body, status)) in [
            ("exit 2", "failed"),
            ("echo 'SyntaxError: bad' >&2; exit 1", "failed"),
            ("echo altered > a; exit 1", "mutated"),
        ]
        .iter()
        .enumerate()
        {
            let script = format!("echo run >> \"$1\"; {body}");
            let result = verify(
                json!({"deltas":["a","b"],"command":["sh","-c",script,"check",calls],"isolate_budget":3}),
            );
            let report = &result["structuredContent"];
            assert_eq!(report["status"], *status, "{result}");
            assert!(report.get("isolation").is_none());
            assert_eq!(
                fs::read_to_string(calls).unwrap().lines().count(),
                index + 1
            );
        }
    });
}

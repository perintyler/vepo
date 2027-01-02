#![cfg(unix)]
use serde_json::{json, Value};
use std::{
    fs,
    io::Write,
    os::unix::fs::PermissionsExt,
    process::{Command, Stdio},
};
use vepo_core::VepoStore;

struct Repo(tempfile::TempDir);
impl Repo {
    fn new() -> Self {
        let r = Self(tempfile::tempdir().unwrap());
        let root = r.0.path();
        r.git(&["init", "-qb", "main"]);
        fs::write(root.join("tool"), "abc\n").unwrap();
        fs::set_permissions(root.join("tool"), fs::Permissions::from_mode(0o755)).unwrap();
        fs::write(root.join("text"), "é\r\nsecond\n").unwrap();
        std::os::unix::fs::symlink("tool", root.join("link")).unwrap();
        r.git(&["add", "."]);
        r.git(&["commit", "-qm", "fixture"]);
        r.ok(&["init"]);
        r.ok(&["new", "base"]);
        r
    }
    fn run(&self, bin: &str, args: &[&str], input: &str, ok: bool) -> String {
        let mut child = Command::new(bin)
            .args(args)
            .current_dir(self.0.path())
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", self.0.path())
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("GIT_CONFIG_COUNT", "2")
            .env("GIT_CONFIG_KEY_0", "user.name")
            .env("GIT_CONFIG_VALUE_0", "Fixture")
            .env("GIT_CONFIG_KEY_1", "user.email")
            .env("GIT_CONFIG_VALUE_1", "fixture@example.invalid")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        child
            .stdin
            .take()
            .unwrap()
            .write_all(input.as_bytes())
            .unwrap();
        let out = child.wait_with_output().unwrap();
        assert_eq!(out.status.success(), ok, "{args:?}: {out:?}");
        String::from_utf8(if ok { out.stdout } else { out.stderr }).unwrap()
    }
    fn git(&self, args: &[&str]) -> String {
        self.run("git", args, "", true)
    }
    fn ok(&self, args: &[&str]) -> String {
        self.run(env!("CARGO_BIN_EXE_vepo"), args, "", true)
    }
    fn cli(&self, args: &[&str]) -> Value {
        serde_json::from_str(&self.ok(args)).unwrap()
    }
    fn call(&self, tool: &str, args: Value, ok: bool) -> Value {
        let request = json!({"id":1,"jsonrpc":"2.0","method":"tools/call","params":{"name":tool,"arguments":args}});
        let s = self.run(
            env!("CARGO_BIN_EXE_vepo"),
            &["mcp"],
            &format!("{request}\n"),
            true,
        );
        let response: Value = serde_json::from_str(&s).unwrap();
        let result = &response["result"];
        let text = result["content"][0]["text"].as_str().unwrap();
        assert_eq!(result["isError"].as_bool().unwrap_or(false), !ok, "{text}");
        if ok {
            serde_json::from_str(text).unwrap()
        } else {
            json!(text)
        }
    }
}
fn token(v: &Value) -> &str {
    v["heads"][0]["token"].as_str().unwrap()
}

#[test]
fn mcp_composition_pins_inputs_and_never_replaces_a_ref() {
    let r = Repo::new();
    let store = VepoStore::open(r.0.path()).unwrap();
    let base = store.resolve("base").unwrap().id;
    let edit = |delta: &str, content: &str| {
        r.call(
            "vepo_delta_create",
            json!({"name":delta, "from":base}),
            true,
        );
        r.call(
            "vepo_edit",
            json!({"delta":delta, "path":"tool", "content":content, "expected_delta_id":base}),
            true,
        )["delta_id"]
            .clone()
    };
    let a = edit("a", "first\n");
    let b = edit("b", "second\n");
    let conflict = r.call(
        "vepo_compose",
        json!({"deltas":["a",b],"as_ref":"pair"}),
        true,
    );
    assert_eq!(conflict["status"], "conflicts");
    assert_eq!(conflict["pinned_delta_ids"], json!([a, b]));
    assert_eq!(conflict["as_ref"], "pair");
    let pair = store.resolve("pair").unwrap();
    assert!(pair.has_conflicts());
    assert_eq!(conflict["delta_id"], json!(pair.id));
    let occupied = r.call(
        "vepo_compose",
        json!({"deltas":[a,base],"as_ref":"pair"}),
        true,
    );
    assert_eq!(occupied["status"], "ref_exists");
    assert!(occupied["as_ref"].is_null());
    assert_eq!(store.resolve("pair").unwrap().id, pair.id);

    // Legacy refs may look exactly like an immutable ID. Reject before binding
    // anything or returning a different author's bytes.
    store.create_ref(base.as_str(), &pair.id).unwrap();
    for (name, args) in [
        ("vepo_read", json!({"delta":base, "path":"tool"})),
        ("vepo_delta_create", json!({"from":base, "name":"copy"})),
        ("vepo_compose", json!({"deltas":[base,b], "as_ref":"copy"})),
    ] {
        let error = r.call(name, args, false);
        assert!(error.as_str().unwrap().contains("shadows"), "{error}");
    }
    assert!(store.get_ref_id("copy").unwrap().is_none());
}

#[test]
fn draft_edits_preserve_renamed_executable_in_both_batch_clients() {
    let r = Repo::new();
    for name in ["cli", "mcp"] {
        r.ok(&["fork", "base", name]);
        r.ok(&["mv", name, "tool", "renamed"]);
        let edits = json!([{"path":"renamed","replace":"abc","with":"first"},{"path":"renamed","replace":"first","with":"second"}]);
        if name == "mcp" {
            r.call("vepo_batch_edit", json!({"delta":name,"edits":edits}), true);
        } else {
            r.run(
                env!("CARGO_BIN_EXE_vepo"),
                &["edit", name, "--batch", "-"],
                &edits.to_string(),
                true,
            );
        }
        r.ok(&["export", name, "-b", name]);
        assert!(r.git(&["ls-tree", name, "renamed"]).starts_with("100755 "));
        assert_eq!(r.git(&["show", &format!("{name}:renamed")]), "second\n");
        assert!(r.git(&["ls-tree", name, "tool"]).is_empty());
    }
}

#[test]
fn draft_edits_immediate_ranges_are_atomic_and_checked() {
    let r = Repo::new();
    let id = r.cli(&["read", "base", "tool", "--json"])["delta_id"].clone();
    let req = |edits: Value| json!({"delta":"base","expected_delta_id":id,"edits":edits});
    let good = json!({"path":"tool","start_byte":0,"end_byte":1,"content":"XYZ"});
    for bad in [
        json!({"path":"text","start_byte":1,"end_byte":2,"content":"!"}),
        json!({"path":"link","start_byte":0,"end_byte":1,"content":"x"}),
        json!({"path":"tool","start_byte":0,"end_byte":0,"content":"?"}),
        json!({"path":"text","start_line":2,"end_line":3,"content":"x"}),
    ] {
        r.call("vepo_splice", req(json!([good, bad])), false);
    }
    let edits = json!([{"path":"tool","start_byte":2,"end_byte":3,"content":"!"},good,
        {"path":"text","start_line":2,"end_line":2,"content":"end"}]);
    r.call("vepo_splice", req(edits.clone()), true);
    assert_eq!(
        r.cli(&["read", "base", "tool", "--json"])["content"],
        "XYZb!\n"
    );
    assert_eq!(
        r.cli(&["read", "base", "text", "--json"])["content"],
        "é\r\nend"
    );
    assert!(r
        .call("vepo_splice", req(edits), false)
        .as_str()
        .unwrap()
        .contains("STALE_READ"));
}

#[test]
fn draft_edits_survive_restart_undo_fork_and_gc() {
    let r = Repo::new();
    r.ok(&["mv", "base", "tool", "renamed"]);
    let start = r.cli(&["draft", "start", "a", "--from", "base"]);
    let apply = |name: &str, t: &str, ok: bool| {
        r.call(
            "vepo_draft",
            json!({"action":"edit","name":name,"token":t,
        "edits":[{"path":"renamed","start_byte":0,"end_byte":1,"content":"A"},
                 {"path":"text","start_line":2,"end_line":2,"content":"new\n"}]}),
            ok,
        )
    };
    let first = apply("a", token(&start), true);
    assert_eq!(r.ok(&["read", "base", "renamed"]), "abc\n");
    let undo = r.cli(&["draft", "undo", "a", "--token", token(&first)]);
    apply("a", token(&start), false);
    assert_eq!(
        r.cli(&["draft", "read", "a", "renamed"])["file"]["content"],
        "abc\n"
    );
    let current = apply("a", token(&undo), true);
    let fork = r.cli(&["draft", "fork", "a", "b", "--token", token(&current)]);
    apply("b", token(&fork), false);
    r.ok(&["drop", "base"]);
    VepoStore::open(r.0.path())
        .unwrap()
        .gc_prune_unreferenced(false)
        .unwrap();
    let b = r.cli(&["draft", "read", "b", "text", "--start-line", "2"]);
    assert_eq!(b["file"]["content"], "new\n");
    assert_eq!(b["file"]["start_byte"], 4);
    let edits = json!([{"path":"renamed","start_byte":0,"end_byte":1,"content":"a"}]);
    let next = r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["draft", "edit", "a", "--token", token(&fork)],
        &edits.to_string(),
        true,
    );
    let a: Value = serde_json::from_str(&next).unwrap();
    r.ok(&["draft", "publish", "a", "left", "--token", token(&a)]);
    let b = r.call(
        "vepo_draft",
        json!({"action":"edit","name":"b","token":token(&b),
        "edits":[{"path":"text","start_line":2,"end_line":2,"content":"child\n"}]}),
        true,
    );
    let pub_b = |target: &str, ok| {
        r.call(
            "vepo_draft",
            json!({"action":"publish","name":"b","target":target,"token":token(&b)}),
            ok,
        )
    };
    pub_b("left", false);
    pub_b("right", true);
    assert_eq!(r.ok(&["read", "left", "renamed"]), "abc\n");
    assert_eq!(r.ok(&["read", "right", "renamed"]), "Abc\n");
    r.ok(&[
        "compose",
        "left",
        "right",
        "--as",
        "combined",
        "--fail-on-conflict",
    ]);
    assert_eq!(r.ok(&["read", "combined", "renamed"]), "abc\n");
    assert_eq!(
        r.cli(&["read", "combined", "text", "--json"])["content"],
        "é\r\nchild\n"
    );
    // A real change to the moved file still conflicts with a concurrent revert.
    r.ok(&["fork", "right", "divergent"]);
    r.ok(&[
        "edit",
        "divergent",
        "renamed",
        "--replace",
        "Abc",
        "--with",
        "other",
    ]);
    r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "compose",
            "left",
            "divergent",
            "--as",
            "disputed",
            "--fail-on-conflict",
        ],
        "",
        false,
    );
    assert!(!VepoStore::open(r.0.path())
        .unwrap()
        .resolve("disputed")
        .unwrap()
        .conflicts
        .is_empty());
    r.ok(&["export", "right", "-b", "saved"]);
    assert!(r
        .git(&["ls-tree", "saved", "renamed"])
        .starts_with("100755 "));
    assert_eq!(fs::read(r.0.path().join("tool")).unwrap(), b"abc\n");
}

#[test]
fn draft_edits_keep_a_pending_mode_change_after_a_cli_splice() {
    let r = Repo::new();
    let store = VepoStore::open(r.0.path()).unwrap();
    let base = store.resolve("base").unwrap();
    let changed = vepo_direct::VirtualView::edit_file(
        &store,
        r.0.path(),
        &base,
        Some("base"),
        "tool",
        Some(b"abc\n"),
        Some(false),
        "fixture",
        "remove executable mode",
    )
    .unwrap();
    let edits = json!([{"path":"tool","start_byte":3,"end_byte":3,"content":"!"}]);
    r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["splice", "base", "--expected-delta-id", changed.id.as_str()],
        &edits.to_string(),
        true,
    );
    r.ok(&["export", "base", "-b", "after"]);
    assert_eq!(r.git(&["show", "after:tool"]), "abc!\n");
    assert!(r.git(&["ls-tree", "after", "tool"]).starts_with("100644 "));
}

#[test]
fn draft_edits_slices_across_cli_mcp_fork_and_git_export() {
    let r = Repo::new();
    let start = r.cli(&["draft", "start", "large", "--from", "base"]);
    let source = format!("{}🦀\r\n{}tail", "a".repeat(32767), "line\n".repeat(10000));
    let first = r.call(
        "vepo_draft",
        json!({"name":"large","action":"edit","token":token(&start),
       "edits":[{"path":"tool","start_line":1,"end_line":1,"content":source}]}),
        true,
    );
    // Draft reads must never use the mutable checkout for old or new bytes.
    fs::write(r.0.path().join("tool"), "host\n").unwrap();
    let second = r.call(
        "vepo_draft",
        json!({"name":"large","action":"edit","token":token(&first),
       "edits":[{"path":"tool","start_line":2,"end_line":3,"content":"二\r\n"},
                {"path":"tool","start_byte":32767,"end_byte":32771,"content":"λ"}]}),
        true,
    );
    let read = r.cli(&[
        "draft",
        "read",
        "large",
        "tool",
        "--start-line",
        "2",
        "--end-line",
        "3",
    ]);
    assert_eq!(read["file"]["content"], "二\r\nline\n");
    assert_eq!(read["file"]["start_byte"], 32771);
    assert_eq!(read["file"]["total_lines"], 10001);
    assert_eq!(read["file"]["executable"], true);
    let fork = r.cli(&["draft", "fork", "large", "child", "--token", token(&second)]);
    let expected = source
        .replacen('🦀', "λ", 1)
        .replacen("line\nline\n", "二\r\n", 1);
    let result = r.call(
        "vepo_draft",
        json!({"name":"large","action":"edit","token":token(&fork),
       "edits":[{"path":"tool","start_line":10001,"end_line":10001,"content":"end"}]}),
        true,
    );
    r.ok(&[
        "draft",
        "publish",
        "large",
        "done",
        "--token",
        token(&result),
    ]);
    r.ok(&["export", "done", "-b", "checked"]);
    assert_eq!(
        r.git(&["show", "checked:tool"]),
        expected.replace("tail", "end")
    );
    assert!(r
        .git(&["ls-tree", "checked", "tool"])
        .starts_with("100755 "));
    assert_eq!(
        r.cli(&["draft", "read", "child", "tool"])["file"]["content"],
        expected
    );
    assert_eq!(
        fs::read_to_string(r.0.path().join("tool")).unwrap(),
        "host\n"
    );
}

#[test]
fn fork_variants_publishes_ordered_independent_children_of_one_pin() {
    let r = Repo::new();
    r.ok(&[
        "edit",
        "base",
        "tool",
        "--replace",
        "abc",
        "--with",
        "source",
    ]);
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let parent = store.resolve("base").unwrap().id;
    let digest = |s: &str| vepo_core::HashId::from_bytes(s.as_bytes()).0;
    let plan = json!([
        {"name":"zeta","edits":[
            {"path":"tool","content":"intermediate\n","expected_digest":digest("source\n")},
            {"path":"tool","replace":"intermediate","with":"first","expected_digest":digest("intermediate\n")},
            {"path":"text","content":"zeta only"}
        ]},
        {"name":"alpha","edits":[
            {"path":"tool","replace":"source","with":"second","expected_digest":digest("source\n")}
        ]}
    ]);
    let out = r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "fork",
            "base",
            "--expected-delta-id",
            parent.as_str(),
            "--variants",
            "-",
            "--json",
        ],
        &plan.to_string(),
        true,
    );
    let zeta = store.resolve("zeta").unwrap();
    let alpha = store.resolve("alpha").unwrap();
    assert_eq!(
        serde_json::from_str::<Value>(&out).unwrap(),
        json!({
            "from":"base", "delta_id":parent, "variants":[
                {"name":"zeta","delta_id":zeta.id},
                {"name":"alpha","delta_id":alpha.id}
            ]
        })
    );
    assert_ne!(zeta.id, alpha.id);
    for child in [&zeta, &alpha] {
        assert_eq!(child.parents.as_slice(), std::slice::from_ref(&parent));
    }
    assert_eq!(store.resolve("base").unwrap().id, parent);
    for (id, tool, text) in [
        (&parent, "source\n", "é\r\nsecond\n"),
        (&zeta.id, "first\n", "zeta only"),
        (&alpha.id, "second\n", "é\r\nsecond\n"),
    ] {
        let file = r.cli(&["read", id.as_str(), "tool", "--json"]);
        assert_eq!(file["content"], tool);
        assert_eq!(file["executable"], true);
        assert_eq!(
            r.cli(&["read", id.as_str(), "text", "--json"])["content"],
            text
        );
    }
}

#[test]
fn retained_variants_recover_a_lost_receipt_and_promote_exact_choices() {
    let r = Repo::new();
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let parent = store.resolve("base").unwrap().id;
    let pin = parent.as_str();
    let plan = json!([
        {"name":"red","edits":[{"path":"tool","replace":"abc","with":"red"}]},
        {"name":"blue","edits":[{"path":"tool","replace":"abc","with":"blue"}]}
    ]);
    // Discard the fork response. Discovery must work from a fresh process.
    let bin = env!("CARGO_BIN_EXE_vepo");
    let mut fork = vec!["fork", "base", "--expected-delta-id", pin];
    fork.extend(["--variants", "-", "--retain-group", "--json"]);
    r.run(bin, &fork, &plan.to_string(), true);
    let page = r.cli(&["variant-group", "list", "--limit", "1", "--json"]);
    let group = page["groups"][0]["group"].as_str().unwrap();
    assert_eq!(page["groups"][0]["delta_id"], pin);
    assert_eq!(page["next_after"], group);
    assert_eq!(
        r.cli(&["variant-group", "list", "--after", group, "--json"])["groups"],
        json!([])
    );
    let shown = r.cli(&["variant-group", "show", group, "--json"]);
    let blue = &shown["variants"][1];
    assert_eq!(blue["name"], "blue");

    r.ok(&["new", "blue"]);
    let preview = r.cli(&["variant-group", "read", group, "blue", "tool", "--json"]);
    assert_eq!(preview["delta_id"], blue["delta_id"]);
    assert_eq!(preview["content"], "blue\n");
    assert_eq!(
        r.ok(&["variant-group", "read", group, "red", "tool"]),
        "red\n"
    );
    assert!(store.resolve("red").is_err());
    let promote = |from: &str, args: &[&str], ok| {
        let mut cmd = vec!["variant-group", "promote", group, "--from", from];
        cmd.extend(["--expected-delta-id", pin, "--json"]);
        cmd.extend_from_slice(args);
        r.run(bin, &cmd, "", ok)
    };
    let before = store.list_refs().unwrap();
    for args in [
        &["red", "blue"][..], // second destination occupied
        &["red", "red"],
        &["red", "missing"],
        &["red", "--as", "blue"],
        &["blue", "red", "--as", "backup"],
    ] {
        promote("base", args, false);
        assert_eq!(store.list_refs().unwrap(), before, "{args:?}");
    }
    r.ok(&["edit", "base", "tool", "--replace", "abc", "--with", "x"]);
    let moved = store.list_refs().unwrap();
    promote("base", &["blue", "--as", "backup"], false);
    assert_eq!(store.list_refs().unwrap(), moved);
    let receipt: Value =
        serde_json::from_str(&promote(pin, &["blue", "--as", "backup"], true)).unwrap();
    assert_eq!(
        receipt["variants"],
        json!([{"name":"backup","delta_id":blue["delta_id"]}])
    );
    r.ok(&["variant-group", "drop", group]);
    assert_eq!(
        store.resolve("backup").unwrap().id.as_str(),
        blue["delta_id"].as_str().unwrap()
    );
    assert_eq!(r.ok(&["read", "backup", "tool"]), "blue\n");
    assert_eq!(
        r.cli(&["variant-group", "list", "--json"])["groups"],
        json!([])
    );
}

#[test]
fn fork_variants_refuses_invalid_requests_without_publishing_any_child() {
    let r = Repo::new();
    r.ok(&["fork", "base", "occupied"]);
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let stale = store.resolve("base").unwrap().id;
    r.ok(&[
        "edit",
        "base",
        "text",
        "--replace",
        "second",
        "--with",
        "new",
    ]);
    let parent = store.resolve("base").unwrap().id;
    let before = store.list_refs().unwrap();
    let edits = json!([{"path":"tool","content":"candidate"}]);
    let first = json!({"name":"first","edits":edits});
    let last = json!({"name":"last","edits":[{"path":"tool","content":"alternative"}]});
    let pin = parent.as_str();
    let reject_raw = |args: &[&str], second: &str| {
        fs::write(r.0.path().join("plan.json"), format!("[{first},{second}]")).unwrap();
        let mut cmd = vec!["fork", "base"];
        cmd.extend_from_slice(args);
        cmd.extend(["--variants", "plan.json", "--json"]);
        r.run(env!("CARGO_BIN_EXE_vepo"), &cmd, "", false);
        assert_eq!(store.list_refs().unwrap(), before, "{cmd:?} {second}");
    };
    let reject = |args: &[&str], second: &Value| reject_raw(args, &second.to_string());
    reject(&[], &last);
    reject(&["--expected-delta-id", stale.as_str()], &last);
    reject(&["--force", "--expected-delta-id", pin], &last);
    reject(&["extra", "--expected-delta-id", pin], &last);
    for invalid in [
        first.clone(),
        json!(["last", edits]),
        json!({"name":"last","edits":[["fresh","<missing>","candidate"]]}),
        json!({"name":"occupied","edits":edits}),
        json!({"name":"../bad","edits":edits}),
        json!({"name":"last","edits":edits,"unexpected":true}),
        json!({"name":"last","edits":[{"path":"tool","content":123}]}),
        json!({"name":"last","edits":[
            {"path":"new","content":"file"},
            {"path":"new/child","content":"child"}
        ]}),
        json!({"name":"last","edits":[{"path":"tool","replace":"absent","with":"x"}]}),
        json!({"name":"last","edits":[{"path":"tool","content":"x","expected_digest":"0".repeat(64)}]}),
    ] {
        reject(&["--expected-delta-id", pin], &invalid);
    }

    // Preserve duplicate keys that a JSON value would collapse before the CLI sees them.
    for duplicate in [
        r#"{"name":"other","name":"last","edits":[{"path":"tool","content":"x"}]}"#,
        r#"{"name":"last","edits":[{"path":"tool","content":"x","content":"y"}]}"#,
    ] {
        reject_raw(&["--expected-delta-id", pin], duplicate);
    }

    // Confirm the file input itself was usable and both names are still available.
    fs::write(
        r.0.path().join("plan.json"),
        json!([first, last]).to_string(),
    )
    .unwrap();
    let out = r.cli(&[
        "fork",
        "base",
        "--expected-delta-id",
        pin,
        "--variants",
        "plan.json",
        "--json",
    ]);
    assert_eq!(out["variants"][0]["name"], "first");
    assert_eq!(out["variants"][1]["name"], "last");
}

#[test]
fn fork_variants_requires_a_pinned_conflict_free_source() {
    let r = Repo::new();
    let store = VepoStore::open(r.0.path()).unwrap();
    let mut base = store.resolve("base").unwrap().base;
    base.git_oid = "UNBORN".into();
    store
        .create_root_delta(
            "unpinned",
            base,
            vec![],
            vepo_core::Provenance::new("test", "unpinned"),
            false,
        )
        .unwrap();
    for name in ["left", "right"] {
        r.ok(&["fork", "base", name]);
        r.ok(&["edit", name, "tool", "--replace", "abc", "--with", name]);
    }
    r.ok(&["compose", "left", "right", "--as", "conflicted"]);
    assert!(store.resolve("conflicted").unwrap().has_conflicts());

    // Edit an unrelated new path so no read of the conflicted file is necessary.
    let plan = r#"[{"name":"child","edits":[{"path":"fresh","content":"new"}]}]"#;
    let before = store.list_refs().unwrap();
    for source in ["unpinned", "conflicted"] {
        let id = store.resolve(source).unwrap().id;
        r.run(
            env!("CARGO_BIN_EXE_vepo"),
            &[
                "fork",
                source,
                "--expected-delta-id",
                id.as_str(),
                "--variants",
                "-",
                "--json",
            ],
            plan,
            false,
        );
        assert_eq!(store.list_refs().unwrap(), before, "{source}");
    }
}

#[test]
fn literal_batches_guard_intermediate_bytes_and_publish_once() {
    let r = Repo::new();
    let original = r.cli(&["read", "base", "tool", "--json"]);
    let id = original["delta_id"].as_str().unwrap();
    let digest = |s: &str| vepo_core::HashId::from_bytes(s.as_bytes()).0;
    for name in ["cli", "mcp"] {
        r.ok(&["fork", "base", name]);
        let apply = |items: Value, ok| {
            if name == "mcp" {
                r.call(
                    "vepo_batch_edit",
                    json!({"delta":name,"expected_delta_id":id,"edits":items}),
                    ok,
                )
            } else {
                json!(r.run(
                    env!("CARGO_BIN_EXE_vepo"),
                    &["edit", name, "--expected-delta-id", id, "--batch", "-"],
                    &items.to_string(),
                    ok
                ))
            }
        };
        let first = json!({"path":"tool","content":"é ababa","expected_digest":digest("abc\n")});
        let stale = json!({"path":"tool","content":"lost","expected_digest":digest("abc\n")});
        let error = apply(json!([first, stale]), false);
        assert!(error.as_str().unwrap().contains("STALE_READ"), "{error}");
        for invalid in [
            json!({"path":"tool","content":"x","expected_digest":123}),
            json!({"path":"tool","content":"x","expected_digest":null}),
            json!({"path":"tool","content":"x","expected_delta_id":id}),
            json!({"path":"tool","content":"x","replace":"aba","with":"?"}),
            json!({"path":"tool","replace":"aba","with":"?","all":"yes"}),
            json!({"path":"tool","content":"x","expected_digest":"<missing>"}),
        ] {
            apply(json!([first, invalid]), false);
        }
        assert_eq!(r.cli(&["read", name, "tool", "--json"]), original);
        let updated = apply(
            json!([
                first,
                {"path":"tool","replace":"aba","with":"X","expected_digest":digest("é ababa")},
                {"path":"fresh","content":"new","expected_digest":"<missing>"}
            ]),
            true,
        );
        let result = r.cli(&["read", name, "tool", "--json"]);
        assert_eq!(result["content"], "é Xba");
        assert_eq!(result["executable"], true);
        if name == "mcp" {
            assert_eq!(updated["edits_applied"], 3);
            assert_eq!(updated["digests"]["tool"], digest("é Xba"));
            assert_eq!(updated["digests"]["fresh"], digest("new"));
        }
        let store = VepoStore::open_readonly(r.0.path()).unwrap();
        let saved = store.resolve(name).unwrap();
        assert_eq!(saved.parents, vec![store.resolve("base").unwrap().id]);
    }
}

#[test]
fn read_batch_preserves_revision_and_path_order_and_shares_exact_bytes() {
    let r = Repo::new();
    let root = r.0.path();
    let binary = [0, 255, 13, 10, 128];
    fs::create_dir(root.join("data")).unwrap();
    fs::write(root.join("data/raw"), binary).unwrap();
    r.git(&["add", "data/raw"]);
    r.git(&["commit", "-qm", "binary fixture"]);
    r.ok(&["new", "matrix"]);
    let store = VepoStore::open(root).unwrap();
    let old = store.resolve("matrix").unwrap();
    vepo_direct::VirtualView::edit_file(
        &store,
        root,
        &old,
        Some("matrix"),
        "tool",
        Some(b"abc\n"),
        Some(false),
        "fixture",
        "remove executable mode",
    )
    .unwrap();
    r.ok(&[
        "edit",
        "matrix",
        "text",
        "--replace",
        "second",
        "--with",
        "changed",
    ]);
    let new = store.resolve("matrix").unwrap().id;
    // Both requested revisions must remain readable after the ref moves again.
    r.ok(&[
        "edit",
        "matrix",
        "text",
        "--replace",
        "changed",
        "--with",
        "later",
    ]);
    let actual = r.cli(&[
        "read-batch",
        "--delta",
        new.as_str(),
        "--delta",
        old.id.as_str(),
        "--delta",
        new.as_str(),
        "text",
        "tool",
        "data/raw",
        "text",
    ]);
    let digest = |bytes: &[u8]| blake3::hash(bytes).to_hex().to_string();
    let before = "é\r\nsecond\n";
    let after = "é\r\nchanged\n";
    let row = |id: &str, text: &str, executable: bool| {
        let text_file = json!({"digest":digest(text.as_bytes()),"executable":false});
        json!({"delta_id":id, "files":[
            text_file,
            {"digest":digest(b"abc\n"),"executable":executable},
            {"digest":digest(&binary),"executable":false},
            text_file
        ]})
    };
    let latest = row(new.as_str(), after, false);
    assert_eq!(
        actual,
        json!({
            "paths":["text","tool","data/raw","text"],
            "revisions":[latest,row(old.id.as_str(), before, true),latest],
            "blobs":{
                (digest(before.as_bytes())):before,
                (digest(after.as_bytes())):after,
                (digest(b"abc\n")):"abc\n",
                (digest(&binary)):binary
            }
        })
    );
}

#[test]
fn read_batch_keeps_untouched_files_scoped_to_their_git_base_and_mode() {
    let r = Repo::new();
    let root = r.0.path();
    let store = VepoStore::open(root).unwrap();
    let original = store.resolve("base").unwrap().id;
    r.ok(&["fork", "base", "sibling"]);
    r.ok(&[
        "edit",
        "base",
        "tool",
        "--replace",
        "abc",
        "--with",
        "edited",
    ]);
    let edited = store.resolve("base").unwrap().id;
    r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["edit", "sibling", "other", "--stdin"],
        "unrelated",
        true,
    );
    let sibling = store.resolve("sibling").unwrap().id;

    // Same tool bytes, different Git mode. The text changes at the same path.
    fs::write(root.join("text"), "next\n").unwrap();
    r.git(&["add", "text"]);
    r.git(&["update-index", "--chmod=-x", "tool"]);
    r.git(&["commit", "-qm", "different base"]);
    r.ok(&["new", "next"]);
    let next = store.resolve("next").unwrap().id;
    let actual = r.cli(&[
        "read-batch",
        "--delta",
        original.as_str(),
        "--delta",
        edited.as_str(),
        "--delta",
        next.as_str(),
        "--delta",
        sibling.as_str(),
        "tool",
        "text",
    ]);

    let digest = |s: &str| blake3::hash(s.as_bytes()).to_hex().to_string();
    let row = |id: &str, tool: &str, executable: bool, text: &str| {
        json!({"delta_id":id, "files":[
            {"digest":digest(tool),"executable":executable},
            {"digest":digest(text),"executable":false}
        ]})
    };
    let text = "é\r\nsecond\n";
    assert_eq!(
        actual,
        json!({
            "paths":["tool","text"],
            "revisions":[
                row(original.as_str(), "abc\n", true, text),
                row(edited.as_str(), "edited\n", true, text),
                row(next.as_str(), "abc\n", false, "next\n"),
                row(sibling.as_str(), "abc\n", true, text)
            ],
            "blobs":{
                (digest("abc\n")):"abc\n",
                (digest("edited\n")):"edited\n",
                (digest(text)):text,
                (digest("next\n")):"next\n"
            }
        })
    );
}

#[test]
fn read_batch_rejects_unpinned_revisions_and_invalid_files() {
    let r = Repo::new();
    // Track the marker so rejection cannot pass merely because the file is absent.
    fs::write(r.0.path().join(".vepo-slot-cookie"), "fixture").unwrap();
    r.git(&["add", "-f", ".vepo-slot-cookie"]);
    r.git(&["commit", "-qm", "tracked marker"]);
    r.ok(&["new", "matrix"]);
    let id = VepoStore::open(r.0.path())
        .unwrap()
        .resolve("matrix")
        .unwrap()
        .id;
    r.cli(&["read-batch", "--delta", id.as_str(), "text", "tool"]);
    let bin = env!("CARGO_BIN_EXE_vepo");
    for bad in [
        "matrix",
        &id.as_str()[..12],
        &id.as_str().to_ascii_uppercase(),
    ] {
        r.run(
            bin,
            &["read-batch", "--delta", id.as_str(), "--delta", bad, "tool"],
            "",
            false,
        );
    }
    for bad in [
        "tool/",
        "./tool",
        "../tool",
        ".vepo-slot-cookie",
        "link",
        "missing",
    ] {
        r.run(
            bin,
            &["read-batch", "--delta", id.as_str(), "text", bad],
            "",
            false,
        );
    }
}

#[test]
fn edit_json_receipts_chain_across_input_modes_and_reject_stale_guards() {
    let r = Repo::new();
    let store = VepoStore::open(r.0.path()).unwrap();
    let initial = store.resolve("base").unwrap().id;
    let mut guard = initial.clone();
    for (args, stdin, expected) in [
        (&["tool", "--file", "text"][..], "", "é\r\nsecond\n"),
        (&["tool", "--stdin"], "from stdin\n", "from stdin\n"),
        (
            &["tool", "--replace", "stdin", "--with", "replace"],
            "",
            "from replace\n",
        ),
        (
            &["--batch", "-"],
            r#"[{"path":"tool","content":"one"},{"path":"tool","replace":"one","with":"two"},{"path":"extra","content":"three"}]"#,
            "two",
        ),
    ] {
        let mut cmd = vec![
            "edit",
            "base",
            "--json",
            "--expected-delta-id",
            guard.as_str(),
        ];
        cmd.extend_from_slice(args);
        let out = r.run(env!("CARGO_BIN_EXE_vepo"), &cmd, stdin, true);
        let receipt: Value = serde_json::from_str(&out).unwrap();
        let saved = store.resolve("base").unwrap();
        assert_eq!(receipt["target"], "base");
        assert_eq!(receipt["previous_delta_id"], guard.as_str());
        assert_eq!(receipt["delta_id"], saved.id.as_str());
        assert_eq!(receipt["ops_count"], saved.ops.len());
        assert_eq!(saved.parents, [guard]);
        let id = receipt["delta_id"].as_str().unwrap();
        assert_eq!(r.cli(&["read", id, "tool", "--json"])["content"], expected);
        guard = vepo_core::HashId(id.to_owned());
    }
    assert_eq!(
        r.cli(&["read", guard.as_str(), "extra", "--json"])["content"],
        "three"
    );

    let stale = r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "edit",
            "base",
            "tool",
            "--file",
            "text",
            "--json",
            "--expected-delta-id",
            initial.as_str(),
        ],
        "",
        false,
    );
    assert!(stale.contains("STALE_READ"), "{stale}");
    assert_eq!(store.resolve("base").unwrap().id, guard);
}

#[test]
fn edit_default_output_keeps_the_short_id_and_batch_summary() {
    let r = Repo::new();
    let store = VepoStore::open(r.0.path()).unwrap();
    for (args, input, summary) in [
        (&["edit", "base", "tool", "--stdin"][..], "updated", ""),
        (
            &["edit", "base", "--batch", "-"],
            r#"[{"path":"tool","content":"again"}]"#,
            "1 batch edit(s), ",
        ),
    ] {
        let out = r.run(env!("CARGO_BIN_EXE_vepo"), args, input, true);
        let saved = store.resolve("base").unwrap();
        assert_eq!(
            out,
            format!(
                "Updated `base` -> {} ({summary}{} total ops)\n",
                saved.id.short(),
                saved.ops.len()
            )
        );
    }
}

#[test]
fn literal_single_rejects_stale_and_malformed_guards() {
    let r = Repo::new();
    let original = r.cli(&["read", "base", "tool", "--json"]);
    let id = original["delta_id"].as_str().unwrap();
    let cli = |args: &[&str]| r.run(env!("CARGO_BIN_EXE_vepo"), args, "", false);
    assert!(cli(&[
        "edit",
        "base",
        "tool",
        "--file",
        "text",
        "--expected-digest",
        "stale"
    ])
    .contains("STALE_READ"));
    assert!(cli(&[
        "edit",
        "base",
        "tool",
        "--stdin",
        "--expected-delta-id",
        "stale"
    ])
    .contains("STALE_READ"));
    cli(&[
        "edit",
        "base",
        "tool",
        "--stdin",
        "--replace",
        "abc",
        "--with",
        "x",
    ]);
    for bad in [json!(null), json!(false), json!(42), json!("stale")] {
        r.call(
            "vepo_edit",
            json!({"delta":"base","path":"tool","content":"x","expected_delta_id":bad}),
            false,
        );
        r.call(
            "vepo_batch_edit",
            json!({"delta":"base","edits":[{"path":"tool","content":"x"}],"expected_delta_id":bad}),
            false,
        );
        r.call(
            "vepo_edit",
            json!({"delta":"base","path":"tool","content":"x","expected_digest":bad}),
            false,
        );
    }
    r.call(
        "vepo_batch_edit",
        json!({"delta":"base","edits":[{"path":"tool","content":"x"}],"expected_digest":"stale"}),
        false,
    );
    assert_eq!(r.cli(&["read", "base", "tool", "--json"]), original);
    let updated = r.call(
        "vepo_edit",
        json!({"delta":"base","path":"tool","replace":"abc","with":"x","expected_delta_id":id}),
        true,
    );
    r.ok(&[
        "edit",
        "base",
        "tool",
        "--replace",
        "x",
        "--with",
        "y",
        "--expected-digest",
        updated["digest"].as_str().unwrap(),
    ]);
    assert_eq!(r.cli(&["read", "base", "tool", "--json"])["content"], "y\n");
}

#[test]
fn literal_publication_cannot_overwrite_a_concurrent_edit() {
    use vepo_direct::literal;
    let r = Repo::new();
    let store = VepoStore::open(r.0.path()).unwrap();
    let parent = literal::resolve(&store, "base", None).unwrap();
    r.ok(&[
        "edit",
        "base",
        "tool",
        "--replace",
        "abc",
        "--with",
        "winner",
    ]);
    let items = serde_json::from_value(json!([{"path":"tool","content":"stale"}])).unwrap();
    let error = literal::apply(
        &store,
        r.0.path(),
        "base",
        &parent,
        items,
        vepo_core::Provenance::new("test", "late write"),
    )
    .unwrap_err();
    assert!(
        matches!(
            error,
            vepo_direct::DirectError::Store(vepo_core::StoreError::ConcurrentUpdate { .. })
        ),
        "{error}"
    );
    assert_eq!(
        r.cli(&["read", "base", "tool", "--json"])["content"],
        "winner\n"
    );
}

#[path = "draft_edits/syntax.rs"]
mod syntax;

#[test]
fn source_view_moves_keep_independent_names_and_raw_git_modes_after_reopen() {
    let r = Repo::new();
    // Each CLI invocation and MCP call opens the store afresh. Exercise both
    // the inverse and a longer chain, including a move of a literal Git link.
    r.ok(&["mv", "base", "tool", "intermediate"]);
    r.call(
        "vepo_mv",
        json!({"delta":"base","from":"intermediate","to":"last"}),
        true,
    );
    r.ok(&["mv", "base", "last", "tool"]);
    r.ok(&["mv", "base", "link", "other-link"]);
    r.call(
        "vepo_mv",
        json!({"delta":"base","from":"other-link","to":"link"}),
        true,
    );
    assert_eq!(
        r.cli(&["read", "base", "tool", "--json"])["content"],
        "abc\n"
    );
    // A byte-identical tree is a legitimate no-op for export. Include one
    // observable move so Git publication is required to build a new tree.
    r.ok(&["mv", "base", "text", "before"]);
    r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["edit", "base", "text", "--stdin"],
        "é\r\nsecond\n",
        true,
    );
    r.ok(&["mv", "base", "before", "after"]);
    r.ok(&["export", "base", "-b", "roundtrip"]);
    for (p, original) in [
        ("tool", "tool"),
        ("link", "link"),
        ("text", "text"),
        ("after", "text"),
    ] {
        let old = r.git(&["ls-tree", "main", original]);
        let new = r.git(&["ls-tree", "roundtrip", p]);
        assert!(!new.is_empty(), "{p}");
        assert_eq!(new.split('\t').next(), old.split('\t').next(), "{p}");
    }
    assert_eq!(
        r.git(&["ls-tree", "--name-only", "roundtrip"]),
        "after\nlink\ntext\ntool\n"
    );
}

#[test]
fn source_view_refuses_occupied_move_without_advancing_ref() {
    let r = Repo::new();
    let before = r.cli(&["read", "base", "tool", "--json"]);
    for to in ["link", "text"] {
        r.call(
            "vepo_mv",
            json!({"delta":"base","from":"tool","to":to}),
            false,
        );
        assert_eq!(before, r.cli(&["read", "base", "tool", "--json"]));
    }
}

#[test]
fn mcp_guarded_edits_return_lineage_and_reject_retries() {
    let r = Repo::new();
    let read = || r.cli(&["read", "base", "tool", "--json"]);
    for name in ["vepo_edit", "vepo_batch_edit"] {
        let before = read();
        let item = json!({"path":"tool", "content": name});
        let mut request = if name == "vepo_edit" {
            item
        } else {
            json!({"edits":[item]})
        };
        request["delta"] = json!("base");
        request["submit"] = json!(true);
        let err = r.call(name, request.clone(), false);
        assert!(err.as_str().unwrap().contains("expected_delta_id"), "{err}");
        assert_eq!(read(), before);

        request["expected_delta_id"] = before["delta_id"].clone();
        for target in [Value::Null, json!(""), json!("   ")] {
            request["delta"] = target;
            let err = r.call(name, request.clone(), false);
            assert!(err.as_str().unwrap().contains("TARGET_REQUIRED"), "{err}");
        }

        request["delta"] = before["delta_id"].clone();
        let err = r.call(name, request.clone(), false);
        assert!(err.as_str().unwrap().contains("IMMUTABLE_TARGET"), "{err}");

        request["delta"] = json!("base");
        let saved = r.call(name, request.clone(), true);
        let after = read();
        // This repo has no watcher. The successful edit must survive submission failure.
        assert_eq!(saved["submission"]["status"], "error");
        assert!(saved["submission"]["error"].is_string());
        assert_eq!(saved["parent_delta_id"], before["delta_id"]);
        assert_eq!(saved["delta_id"], after["delta_id"]);
        assert_ne!(saved["delta_id"], saved["parent_delta_id"]);
        assert_eq!(after["content"], name);

        // A lost response must not turn the original request into a second edit.
        let error = r.call(name, request, false);
        assert!(error.as_str().unwrap().contains("STALE_READ"), "{error}");
        assert_eq!(read(), after);
    }
}

#[test]
fn edit_json_reports_saved_revision_when_submission_fails() {
    let r = Repo::new();
    let store = VepoStore::open(r.0.path()).unwrap();
    let before = store.resolve("base").unwrap();
    let error = r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "edit",
            "base",
            "tool",
            "--stdin",
            "--json",
            "--submit",
            "--expected-delta-id",
            before.id.as_str(),
        ],
        "saved",
        false,
    );
    let saved = store.resolve("base").unwrap();
    assert_eq!(saved.parents, [before.id]);
    assert!(
        error.contains(&format!("edit saved as {}", saved.id.as_str())),
        "{error}"
    );
    assert_eq!(r.ok(&["read", saved.id.as_str(), "tool"]), "saved");
}

#[cfg(target_os = "linux")]
#[test]
fn edit_json_includes_watcher_reply_for_the_saved_revision() {
    use std::os::unix::net::UnixListener;

    let r = Repo::new();
    let store = VepoStore::open(r.0.path()).unwrap();
    let before = store.resolve("base").unwrap();
    let socket = UnixListener::bind(store.vepo_dir().join("team.sock")).unwrap();
    let watcher = std::thread::spawn(move || {
        let (mut client, _) = socket.accept().unwrap();
        let request: Value = serde_json::from_reader(&client).unwrap();
        client.write_all(br#"{"ok":{"generation":2}}"#).unwrap();
        request
    });
    let receipt = r.cli(&[
        "edit",
        "base",
        "tool",
        "--file",
        "text",
        "--json",
        "--submit",
        "--expected-delta-id",
        before.id.as_str(),
    ]);
    let saved = store.resolve("base").unwrap();
    assert_eq!(receipt["submission"], json!({"generation":2}));
    assert_eq!(receipt["delta_id"], saved.id.as_str());
    assert_eq!(
        watcher.join().unwrap(),
        json!({"Submit":{"role":"base","id":saved.id}})
    );
}

#[test]
fn read_batch_bounds_duplicates_before_emitting_any_output() {
    let r = Repo::new();
    fs::write(r.0.path().join("large"), vec![0; 1024 * 1024]).unwrap();
    r.git(&["add", "large"]);
    r.git(&["commit", "-qm", "bounded input"]);
    r.ok(&["new", "bounded"]);
    let store = VepoStore::open(r.0.path()).unwrap();
    let id = store.resolve("bounded").unwrap().id;
    r.ok(&[
        "edit",
        "bounded",
        "text",
        "--replace",
        "second",
        "--with",
        "new",
    ]);
    let other = store.resolve("bounded").unwrap().id;
    // Two revisions each request 32 MiB of the same untouched file plus tool.
    for (file, count, reason) in [
        ("text", 2048, "4096"),
        ("large", 32, "64 MiB"),
        ("missing", 1, "regular file"),
    ] {
        let out = Command::new(env!("CARGO_BIN_EXE_vepo"))
            .current_dir(r.0.path())
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", r.0.path())
            .args([
                "read-batch",
                "--delta",
                id.as_str(),
                "--delta",
                other.as_str(),
                "tool",
            ])
            .args(vec![file; count])
            .output()
            .unwrap();
        assert!(!out.status.success());
        assert!(out.stdout.is_empty());
        let err = String::from_utf8_lossy(&out.stderr);
        assert!(err.contains(reason), "{err}");
    }
}

#[test]
fn retained_preview_shares_structural_base_without_writing_extract_cache() {
    let r = Repo::new();
    fs::write(r.0.path().join("choice.rs"), "fn value() -> i32 { 10 }\n").unwrap();
    r.git(&["add", "choice.rs"]);
    r.git(&["commit", "-qm", "structural base"]);
    r.ok(&["new", "source"]);
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let parent = store.resolve("source").unwrap().id;
    let plan = json!([
        {"name":"one","edits":[{"path":"choice.rs","replace":"10","with":"11"}]},
        {"name":"two","edits":[{"path":"choice.rs","replace":"10","with":"22"}]}
    ]);
    let mut fork = vec!["fork", "source", "--expected-delta-id", parent.as_str()];
    fork.extend(["--variants", "-", "--retain-group", "--json"]);
    let receipt: Value =
        serde_json::from_str(&r.run(env!("CARGO_BIN_EXE_vepo"), &fork, &plan.to_string(), true))
            .unwrap();
    let group = receipt["group"].as_str().unwrap();
    let (_, rows) = store.load_variant_group(group).unwrap();
    assert_eq!(rows.len(), 2);
    for (_, child) in &rows {
        assert!(!child.ops.is_empty());
        assert!(child
            .ops
            .iter()
            .all(|op| op.tier == vepo_core::OpTier::Structural));
    }
    let cache = store.cas().root().parent().unwrap().join("extract-cache");
    assert!(!cache.exists());
    let preview = r.cli(&[
        "variant-group",
        "read-batch",
        group,
        "--name",
        "two",
        "--name",
        "one",
        "choice.rs",
    ]);
    for (i, value) in [22, 11].iter().enumerate() {
        let digest = preview["revisions"][i]["files"][0]["digest"]
            .as_str()
            .unwrap();
        assert_eq!(
            preview["blobs"][digest],
            format!("fn value() -> i32 {{ {value} }}\n")
        );
    }
    assert!(!cache.exists());
}

#[test]
fn retained_read_batch_matches_promoted_revisions() {
    let r = Repo::new();
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let before = store.list_refs().unwrap();
    let parent = store.resolve("base").unwrap().id;
    let pin = parent.as_str();
    let plan = json!([
        {"name":"red","edits":[{"path":"tool","replace":"abc","with":"red"}]},
        {"name":"green","edits":[{"path":"text","replace":"second","with":"green"}]},
        {"name":"blue","edits":[{"path":"tool","replace":"abc","with":"blue"}]}
    ]);
    let bin = env!("CARGO_BIN_EXE_vepo");
    let mut fork = vec!["fork", "base", "--expected-delta-id", pin];
    fork.extend(["--variants", "-", "--retain-group", "--json"]);
    let receipt: Value = serde_json::from_str(&r.run(bin, &fork, &plan.to_string(), true)).unwrap();
    let group = receipt["group"].as_str().unwrap();
    let batch = [
        "variant-group",
        "read-batch",
        group,
        "--name",
        "blue",
        "--name",
    ];
    let preview = r.cli(&[&batch[..], &["red", "text", "tool", "text"]].concat());
    assert_eq!(preview["paths"], json!(["text", "tool", "text"]));
    assert_eq!(preview["blobs"].as_object().unwrap().len(), 3);
    for (i, content) in ["blue\n", "red\n"].iter().enumerate() {
        let files = &preview["revisions"][i]["files"];
        assert_eq!(files[0], files[2]);
        assert_eq!(files[0]["executable"], false);
        assert_eq!(files[1]["executable"], true);
        assert_eq!(
            preview["blobs"][files[1]["digest"].as_str().unwrap()],
            *content
        );
    }
    // A bad second choice or a late path error must not leak a partial response.
    let reject = |args: &[&str]| {
        let out = Command::new(bin)
            .current_dir(r.0.path())
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", r.0.path())
            .args(batch)
            .args(args)
            .output()
            .unwrap();
        assert!(!out.status.success(), "{args:?}");
        assert!(out.stdout.is_empty(), "{args:?}");
    };
    for args in [
        &["missing", "tool"][..],
        &["blue", "tool"],
        &["red", "tool", "missing"],
        &["red", "tool", "link"],
        &["red", "tool", "../text"],
    ] {
        reject(args);
    }
    let mut oversized = vec!["red"];
    oversized.extend(["text"; 2049]);
    reject(&oversized);
    assert_eq!(store.list_refs().unwrap(), before);

    // Promote in a different order. The batch rows must follow the caller's order.
    let mut promote = vec!["variant-group", "promote", group, "--from", "base"];
    promote.extend(["--expected-delta-id", pin, "red", "blue"]);
    r.ok(&promote);
    r.ok(&["variant-group", "drop", group]);
    reject(&["red", "tool"]);
    let blue = store.resolve("blue").unwrap().id;
    let red = store.resolve("red").unwrap().id;
    let mut expected = r.cli(&[
        "read-batch",
        "--delta",
        blue.as_str(),
        "--delta",
        red.as_str(),
        "text",
        "tool",
        "text",
    ]);
    expected["group"] = json!(group);
    expected["parent_delta_id"] = json!(pin);
    expected["names"] = json!(["blue", "red"]);
    assert_eq!(preview, expected);
}

fn retained_comparison(r: &Repo) -> (String, Value) {
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let parent = store.resolve("base").unwrap().id;
    let plan = json!([
        {"name":"red","edits":[{"path":"tool","replace":"abc","with":"red"}]},
        {"name":"blue","edits":[{"path":"tool","replace":"abc","with":"blue"}]},
        {"name":"other","edits":[{"path":"tool","replace":"abc","with":"other"}]}
    ]);
    let mut cmd = vec!["fork", "base", "--expected-delta-id", parent.as_str()];
    cmd.extend(["--variants", "-", "--retain-group", "--json"]);
    let receipt: Value =
        serde_json::from_str(&r.run(env!("CARGO_BIN_EXE_vepo"), &cmd, &plan.to_string(), true))
            .unwrap();
    let group = receipt["group"].as_str().unwrap().to_owned();
    let shown = r.cli(&["variant-group", "show", &group, "--json"]);
    assert_eq!(shown["delta_id"], parent.as_str());
    (group, shown)
}

#[test]
fn retained_compare_checks_only_requested_children_without_publishing_them() {
    let r = Repo::new();
    let (group, shown) = retained_comparison(&r);
    // An ordinary ref of the same name must not supply the candidate.
    r.ok(&["new", "blue"]);
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let before = store.list_refs().unwrap();
    let tmp = tempfile::tempdir().unwrap();
    let log = tmp.path().join("ran");
    let bin = env!("CARGO_BIN_EXE_vepo");
    let mut args = vec![
        "variant-group",
        "compare",
        &group,
        "--name",
        "blue",
        "--name",
    ];
    let check = [
        "--",
        "sh",
        "-ec",
        r#"echo "$VEPO_DELTA_ID" >> "$1"; test "$(cat tool)" = blue"#,
        "check",
        log.to_str().unwrap(),
    ];
    for invalid in ["blue", "missing"] {
        let mut cmd = args.clone();
        cmd.push(invalid);
        cmd.extend(check);
        r.run(bin, &cmd, "", false);
    }
    args.push("red");
    r.run(bin, &args, "", false); // explicit command required
    args.extend(check);
    let config = r.0.path().join("vepo.toml");
    fs::write(&config, "backend = [").unwrap();
    r.run(bin, &args, "", false);
    fs::write(&config, "backend = \"mac-skeleton\"\n").unwrap();
    assert!(!log.exists(), "rejected comparison launched a command");

    let report = r.cli(&args);
    assert_eq!(report["group"], group);
    assert_eq!(report["parent_delta_id"], shown["delta_id"]);
    assert_eq!(report["names"], json!(["blue", "red"]));
    assert_eq!(
        report["stats"],
        json!({
            "total_cells":2, "executed_cells":2, "deduplicated_cells":0, "conflict_cells":0
        })
    );
    let result = &report["comparison"];
    assert_eq!(result["candidates"].as_array().unwrap().len(), 2);
    assert_eq!(result["matrix"].as_array().unwrap().len(), 2);
    let ran = fs::read_to_string(&log).unwrap();
    let ids: Vec<_> = ran.lines().collect();
    assert_eq!(ids.len(), 2);
    for (i, id) in ids.into_iter().enumerate() {
        assert_eq!(id, shown["variants"][1 - i]["delta_id"].as_str().unwrap());
        assert_eq!(
            result["candidates"][i],
            json!({"ref_name":null, "delta_id":id})
        );
        let cell = &result["matrix"][i];
        assert_eq!(cell["impl_delta_id"], id);
        assert_eq!(cell["test_source_delta_id"], id);
        assert!(cell["impl_ref"].is_null() && cell["test_source_ref"].is_null());
        assert_eq!(cell["exit_code"], i);
        assert_eq!(
            cell["outcome"],
            if i == 0 { "pass" } else { "nonzero_exit" }
        );
        assert!(store.resolve(id).is_err());
        assert!(store.list_verdicts_for_delta(id).unwrap().is_empty());
    }
    assert_eq!(store.list_refs().unwrap(), before);
    assert_eq!(r.cli(&["variant-group", "show", &group, "--json"]), shown);
    assert_eq!(
        fs::read_to_string(r.0.path().join("tool")).unwrap(),
        "abc\n"
    );
}

#[test]
fn retained_compare_keeps_parent_pinned_during_group_drop_and_gc() {
    let r = Repo::new();
    let (group, shown) = retained_comparison(&r);
    r.ok(&["drop", "base"]);
    let tmp = tempfile::tempdir().unwrap();
    let mut child = Command::new(env!("CARGO_BIN_EXE_vepo"))
        .current_dir(r.0.path())
        .env_clear()
        .env("PATH", std::env::var_os("PATH").unwrap())
        .env("HOME", r.0.path())
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .args([
            "variant-group",
            "compare",
            &group,
            "--name",
            "red",
            "--name",
            "blue",
            "--",
            "sh",
            "-ec",
            r#"
                touch "$1/started"
                n=0
                while ! test -e "$1/release"; do
                    n=$((n + 1)); test "$n" -lt 300 || exit 77
                    sleep 0.05
                done
                test -x tool
            "#,
            "probe",
        ])
        .arg(tmp.path())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let deadline = std::time::Instant::now() + std::time::Duration::from_secs(30);
    while !tmp.path().join("started").exists() {
        assert!(
            child.try_wait().unwrap().is_none(),
            "compare exited before first check"
        );
        assert!(
            std::time::Instant::now() < deadline,
            "compare did not start"
        );
        std::thread::sleep(std::time::Duration::from_millis(10));
    }
    r.ok(&["variant-group", "drop", &group]);
    r.ok(&["gc", "--json"]);
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let parent = shown["delta_id"].as_str().unwrap();
    assert!(store.resolve(parent).is_ok());
    fs::write(tmp.path().join("release"), "").unwrap();
    let out = child.wait_with_output().unwrap();
    assert!(out.status.success(), "{out:?}");
    let report: Value = serde_json::from_slice(&out.stdout).unwrap();
    let cells = report["comparison"]["matrix"].as_array().unwrap();
    assert_eq!(cells.len(), 2);
    assert!(cells.iter().all(|cell| cell["outcome"] == "pass"));
    r.ok(&["gc", "--json"]);
    assert!(store.resolve(parent).is_err());
}

#[test]
fn mcp_variant_group_matches_cli_without_publishing_children() {
    let r = Repo::new();
    let (group, shown) = retained_comparison(&r);
    r.ok(&["new", "blue"]);
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let before = store.list_refs().unwrap();
    let tool = "vepo_variant_group";
    let page = r.cli(&["variant-group", "list", "--limit", "1", "--json"]);
    assert_eq!(r.call(tool, json!({"action":"list","limit":1}), true), page);
    assert_eq!(
        r.call(tool, json!({"action":"list","after":group}), true),
        r.cli(&["variant-group", "list", "--after", &group, "--json"])
    );
    let show = json!({"action":"show","group":group});
    assert_eq!(r.call(tool, show.clone(), true), shown);
    let batch = json!({"action":"read_batch","group":group,
        "names":["blue","red"],"paths":["text","tool","text"]});
    assert_eq!(
        r.call(tool, batch.clone(), true),
        r.cli(&[
            "variant-group",
            "read-batch",
            &group,
            "--name",
            "blue",
            "--name",
            "red",
            "text",
            "tool",
            "text"
        ])
    );

    for args in [
        json!({}),
        json!({"action":"list","limit":0}),
        json!({"action":"list","after":null}),
        json!({"action":"list","limit":1001}),
        json!({"action":"list","after":&group[..8]}),
        json!({"action":"show"}),
        json!({"action":"show","group":group,"limit":1}),
        json!({"action":"show","group":"base"}),
        json!({"action":"promote","group":group,"names":["red"]}),
        json!({"action":"drop","group":group}),
    ] {
        r.call(tool, args, false);
    }
    for key in ["names", "paths", "group"] {
        let mut invalid = batch.clone();
        invalid.as_object_mut().unwrap().remove(key);
        r.call(tool, invalid, false);
    }
    for (key, bad) in [
        ("names", json!([])),
        ("names", json!(["red", "red"])),
        ("names", json!(["red", "missing"])),
        ("paths", json!([])),
        ("paths", json!(["tool", "missing"])),
        ("paths", json!(["tool", "../text"])),
        ("delta", json!("base")),
    ] {
        let mut invalid = batch.clone();
        invalid[key] = bad;
        r.call(tool, invalid, false);
    }
    assert_eq!(store.list_refs().unwrap(), before);
    assert_eq!(r.cli(&["variant-group", "show", &group, "--json"]), shown);
    for child in shown["variants"].as_array().unwrap() {
        assert!(store.resolve(child["delta_id"].as_str().unwrap()).is_err());
    }
}

#[test]
fn mcp_invalid_variant_writes_do_not_initialize_a_store() {
    let r = Repo(tempfile::tempdir().unwrap());
    r.git(&["init", "-qb", "main"]);
    r.git(&["commit", "--allow-empty", "-qm", "fixture"]);
    for args in [
        json!({"action":"retain","from":"base","variants":[
            {"name":"red","edits":[{"path":"tool","content":"red"}]}
        ]}),
        json!({"action":"promote","from":"base","group":"a".repeat(64),
            "expected_delta_id":"b".repeat(64),"names":["red"],"destination":null}),
    ] {
        r.call("vepo_variant_group", args, false);
        assert!(!r.0.path().join(".vepo").exists());
    }
}

#[test]
fn mcp_variant_writes_guard_parent_and_publish_exact_choices_atomically() {
    let r = Repo::new();
    let store = VepoStore::open_readonly(r.0.path()).unwrap();
    let pin = store.resolve("base").unwrap().id;
    let tool = "vepo_variant_group";
    let retain = json!({"action":"retain","from":"base","expected_delta_id":pin,"variants":[
        {"name":"red","edits":[{"path":"tool","replace":"abc","with":"red"}]},
        {"name":"blue","edits":[{"path":"tool","replace":"abc","with":"blue"}]},
        {"name":"green","edits":[{"path":"tool","replace":"abc","with":"green"}]}
    ]});
    let before = store.list_refs().unwrap();
    let mut bad = retain.clone();
    bad["variants"][2]["edits"][0]["replace"] = json!("missing");
    r.call(tool, bad, false);
    for key in ["from", "expected_delta_id", "variants"] {
        let mut missing = retain.clone();
        missing.as_object_mut().unwrap().remove(key);
        r.call(tool, missing, false);
    }
    assert_eq!(
        r.cli(&["variant-group", "list", "--json"])["groups"],
        json!([])
    );
    let receipt = r.call(tool, retain.clone(), true);
    let group = receipt["group"].as_str().unwrap();
    assert_eq!(
        receipt,
        json!({"group":group,"from":"base","delta_id":pin,"count":3})
    );
    let shown = r.cli(&["variant-group", "show", group, "--json"]);
    let variants = &shown["variants"];
    assert_eq!(store.list_refs().unwrap(), before);
    for variant in variants.as_array().unwrap() {
        assert!(store
            .resolve(variant["delta_id"].as_str().unwrap())
            .is_err());
    }

    r.ok(&["new", "blue"]);
    let occupied = store.list_refs().unwrap();
    let mut promote = json!({"action":"promote","group":group,"from":"base",
        "expected_delta_id":pin,"names":["green","red"]});
    for key in ["from", "expected_delta_id", "names", "group"] {
        let mut missing = promote.clone();
        missing.as_object_mut().unwrap().remove(key);
        r.call(tool, missing, false);
    }
    for (key, bad) in [
        ("names", json!(["red", "blue"])),
        ("names", json!(["red", "red"])),
        ("names", json!(["red", "missing"])),
        ("destination", json!("backup")),
        ("destination", Value::Null),
        ("expected_delta_id", json!(&pin.as_str()[..8])),
    ] {
        let mut args = promote.clone();
        args[key] = bad;
        r.call(tool, args, false);
        assert_eq!(store.list_refs().unwrap(), occupied);
    }

    // Move the source without changing the text matched by the edits.
    r.ok(&[
        "edit",
        "base",
        "text",
        "--replace",
        "second",
        "--with",
        "changed",
    ]);
    let moved = store.list_refs().unwrap();
    let mut stale = retain;
    stale["variants"][0]["name"] = json!("orange");
    r.call(tool, stale, false);
    r.call(tool, promote.clone(), false);
    let mut wrong_parent = promote.clone();
    wrong_parent["expected_delta_id"] = json!(store.resolve("base").unwrap().id);
    r.call(tool, wrong_parent, false);
    assert_eq!(store.list_refs().unwrap(), moved);
    assert_eq!(
        r.cli(&["variant-group", "list", "--json"])["groups"]
            .as_array()
            .unwrap()
            .len(),
        1
    );

    promote["from"] = json!(pin);
    assert_eq!(
        r.call(tool, promote.clone(), true),
        json!({
            "group":group,"from":pin,"delta_id":pin,"variants":[variants[2],variants[0]]
        })
    );
    promote["names"] = json!(["blue"]);
    promote["destination"] = json!("backup");
    assert_eq!(
        r.call(tool, promote, true),
        json!({
            "group":group,"from":pin,"delta_id":pin,
            "variants":[{"name":"backup","delta_id":variants[1]["delta_id"]}]
        })
    );
    for (i, name) in ["red", "backup", "green"].iter().enumerate() {
        assert_eq!(
            json!(store.resolve(name).unwrap().id),
            variants[i]["delta_id"]
        );
    }
    assert_eq!(r.ok(&["read", "blue", "tool"]), "abc\n");
    assert_eq!(r.ok(&["read", "backup", "tool"]), "blue\n");
}

#[test]
fn retained_group_reads_ignore_an_unrelated_project_database() {
    let r = Repo::new();
    let (group, shown) = retained_comparison(&r);
    let unrelated = r.0.path().join("vepo.db");
    fs::write(&unrelated, b"project data").unwrap();

    let page = r.cli(&["variant-group", "list", "--json"]);
    assert_eq!(page["groups"][0]["group"], group);
    assert_eq!(r.cli(&["variant-group", "show", &group, "--json"]), shown);
    assert_eq!(
        r.ok(&["variant-group", "read", &group, "red", "tool"]),
        "red\n"
    );
    let tool = "vepo_variant_group";
    assert_eq!(r.call(tool, json!({"action":"list"}), true), page);
    assert_eq!(
        r.call(tool, json!({"action":"show","group":group}), true),
        shown
    );
    assert_eq!(fs::read(unrelated).unwrap(), b"project data");
}

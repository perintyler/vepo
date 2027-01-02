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
    let id = VepoStore::open(r.0.path())
        .unwrap()
        .resolve("bounded")
        .unwrap()
        .id;
    for (file, count, reason) in [
        ("text", 4096, "4096"),
        ("large", 64, "64 MiB"),
        ("missing", 1, "regular file"),
    ] {
        let out = Command::new(env!("CARGO_BIN_EXE_vepo"))
            .current_dir(r.0.path())
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", r.0.path())
            .args(["read-batch", "--delta", id.as_str(), "tool"])
            .args(vec![file; count])
            .output()
            .unwrap();
        assert!(!out.status.success());
        assert!(out.stdout.is_empty());
        let err = String::from_utf8_lossy(&out.stderr);
        assert!(err.contains(reason), "{err}");
    }
}

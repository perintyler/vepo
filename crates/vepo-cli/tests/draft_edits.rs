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

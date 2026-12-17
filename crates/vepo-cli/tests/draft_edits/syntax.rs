use super::*;

fn save(r: &Repo, name: &str, path: &str, content: &str) -> String {
    r.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["edit", name, path, "--stdin"],
        content,
        true,
    );
    r.cli(&["read", name, path, "--json"])["delta_id"]
        .as_str()
        .unwrap()
        .into()
}

#[test]
fn syntax_compares_saved_ids_despite_host_and_ref_drift() {
    let r = Repo::new();
    let mut ids = vec![];
    for n in 0..8 {
        let name = format!("a{n}");
        r.ok(&["fork", "base", &name]);
        let text = format!("fn alt{n}() {{}}\n");
        ids.push(save(&r, &name, "lib.rs", &text));
        save(&r, &name, "lib.rs", "fn broken(\n");
    }
    fs::write(r.0.path().join("lib.rs"), "broken {").unwrap();
    let mut args = vec!["syntax", "lib.rs", "--json"];
    for id in &ids {
        args.extend(["--delta", id]);
    }
    let report = r.cli(&args);
    assert_eq!(
        report,
        r.call(
            "vepo_syntax",
            json!({"deltas":ids,"paths":["lib.rs"]}),
            true
        )
    );
    assert_eq!(report["results"].as_array().unwrap().len(), 8);
    for (i, id) in ids.iter().enumerate() {
        let row = &report["results"][i];
        assert_eq!(row["delta_id"], *id);
        assert_eq!(row["status"], "clean");
        let text = format!("fn alt{i}() {{}}\n");
        assert_eq!(
            row["files"][0]["digest"],
            blake3::hash(text.as_bytes()).to_hex().as_str()
        );
    }
    assert_eq!(
        fs::read_to_string(r.0.path().join("lib.rs")).unwrap(),
        "broken {"
    );
}

#[test]
fn syntax_draft_slices_are_checked_without_publication() {
    let r = Repo::new();
    let content = format!("// {}\nfn fine() {{}}\n", "é".repeat(40000));
    let id = save(&r, "base", "lib.rs", &content);
    let start = r.cli(&["draft", "start", "work", "--from", "base"]);
    let edited = r.call(
        "vepo_draft",
        json!({"action":"edit","name":"work","token":token(&start),
       "edits":[{"path":"lib.rs","start_line":2,"end_line":2,"content":"fn broken(\n"}]}),
        true,
    );
    let check = |t: &str| {
        r.call(
            "vepo_syntax",
            json!({"deltas":[id],"drafts":[{"name":"work","token":t}],"paths":["lib.rs"]}),
            true,
        )
    };
    let result = check(token(&edited));
    assert_eq!(result["results"][0]["status"], "clean");
    let draft = &result["results"][1];
    assert_eq!(draft["status"], "parse_error", "{result}");
    assert_eq!(draft["draft"]["token"], token(&edited));
    assert_eq!(draft["files"][0]["issue"]["line"], 2);
    let undone = r.call(
        "vepo_draft",
        json!({"action":"undo","name":"work","token":token(&edited)}),
        true,
    );
    assert_eq!(check(token(&edited))["results"][1]["status"], "unavailable");
    assert_eq!(check(token(&start))["results"][1]["status"], "unavailable");
    let spec = format!("work={}", token(&undone));
    assert_eq!(
        r.cli(&["syntax", "--draft", &spec, "lib.rs", "--json"])["results"][0]["status"],
        "clean"
    );
    r.call(
        "vepo_draft",
        json!({"action":"drop","name":"work","token":token(&undone)}),
        true,
    );
    assert_eq!(check(token(&undone))["results"][1]["status"], "unavailable");
    assert_eq!(r.cli(&["read", "base", "lib.rs", "--json"])["delta_id"], id);
}

#[test]
fn syntax_unavailable_is_distinct_from_parse_failure() {
    let r = Repo::new();
    let bad = save(&r, "base", "broken.rs", "fn foo() { let a = 1 }");
    r.ok(&["rm", "base", "broken.rs"]);
    let gone = r.cli(&["read", "base", "text", "--json"])["delta_id"]
        .as_str()
        .unwrap()
        .to_owned();
    fs::write(r.0.path().join("broken.rs"), "fn main() {}").unwrap();
    let invoke = |ids: &[&str], code| {
        let mut c = Command::new(env!("CARGO_BIN_EXE_vepo"));
        c.env_clear()
            .env("HOME", r.0.path())
            .env("PATH", std::env::var_os("PATH").unwrap())
            .current_dir(r.0.path())
            .args(["syntax", "broken.rs", "--json"]);
        for id in ids {
            c.args(["--delta", id]);
        }
        let out = c.output().unwrap();
        assert_eq!(out.status.code(), Some(code), "{out:?}");
        out
    };
    let cli =
        |ids: &[&str], code| serde_json::from_slice::<Value>(&invoke(ids, code).stdout).unwrap();
    let invalid = invoke(&["base"], 2);
    assert!(invalid.stdout.is_empty());
    assert!(String::from_utf8_lossy(&invalid.stderr).contains("64-hex"));
    let res = cli(&[&bad], 1);
    assert_eq!(res["results"][0]["status"], "parse_error");
    let both = cli(&[&bad, &gone], 2);
    assert_eq!(both["results"][1]["status"], "unavailable");
    assert_eq!(
        both,
        r.call(
            "vepo_syntax",
            json!({"paths":["broken.rs"],"deltas":[bad,gone]}),
            true
        )
    );
    for args in [
        json!({"deltas":["base"],"paths":["broken.rs"]}),
        json!({"deltas":[bad],"paths":["../broken.rs"]}),
        json!({"deltas":[bad],"paths":["unknown.xyz"]}),
        json!({"deltas":[bad],"paths":[]}),
        json!({"deltas":[bad],"paths":["broken.rs"],"capture":true}),
        json!({"drafts":[{"name":"d"}],"paths":["broken.rs"]}),
    ] {
        r.call("vepo_syntax", args, false);
    }
}

#[test]
fn syntax_honors_leaf_to_directory_and_rejects_symlinks() {
    let r = Repo::new();
    r.ok(&["rm", "base", "tool"]);
    let id = save(&r, "base", "tool/new.rs", "fn f() {}");
    let answer = r.call(
        "vepo_syntax",
        json!({"deltas":[id],"paths":["tool/new.rs"]}),
        true,
    );
    assert_eq!(answer["results"][0]["status"], "clean");
    r.ok(&["mv", "base", "link", "alias.rs"]);
    let id = r.cli(&["read", "base", "text", "--json"])["delta_id"]
        .as_str()
        .unwrap()
        .to_owned();
    // This revision has enough edits for incremental storage. It must
    // still project ordinary paths before we test rejection of its link.
    let ordinary = r.call(
        "vepo_syntax",
        json!({"deltas":[id],"paths":["tool/new.rs"]}),
        true,
    );
    assert_eq!(ordinary["results"][0]["status"], "clean", "{ordinary}");
    let refused = r.call(
        "vepo_syntax",
        json!({"deltas":[id],"paths":["alias.rs"]}),
        true,
    );
    assert_eq!(refused["results"][0]["status"], "unavailable");
    assert!(
        refused["results"][0]["error"]
            .as_str()
            .unwrap()
            .contains("symlink"),
        "{refused}"
    );
}

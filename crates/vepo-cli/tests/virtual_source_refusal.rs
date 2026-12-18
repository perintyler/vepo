#![cfg(unix)]
use serde_json::{json, Value};
use std::{
    fs,
    io::Write,
    process::{Command, Stdio},
};

const VEPO: &str = env!("CARGO_BIN_EXE_vepo");

struct Fixture(tempfile::TempDir);
impl Fixture {
    fn new() -> Self {
        let f = Self(tempfile::tempdir().unwrap());
        fs::write(f.0.path().join("source"), "original\n").unwrap();
        for args in [
            &["init", "-qb", "main"][..],
            &["add", "source"],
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
            f.run("git", args, "", true);
        }
        f.run(VEPO, &["init"], "", true);
        f.run(VEPO, &["new", "saved"], "", true);
        f
    }
    fn run(&self, bin: &str, args: &[&str], input: &str, success: bool) -> String {
        let root = self.0.path();
        let mut child = Command::new(bin)
            .args(args)
            .current_dir(root)
            .env_clear()
            .env("HOME", root)
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("VEPO_TRACE_LOG", root.join(".trace"))
            .env("VEPO_DATA_DIR", root.join(".metrics"))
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
        assert_eq!(out.status.success(), success, "{args:?}: {out:?}");
        assert!(!root.join("escaped").exists(), "native fallback: {args:?}");
        String::from_utf8(if success { out.stdout } else { out.stderr }).unwrap()
    }
    // A successful native command would leave a visible marker outside its checkout.
    fn command(&self) -> [String; 5] {
        [
            "/bin/sh".into(),
            "-c".into(),
            "echo escaped > \"$1\"".into(),
            "sh".into(),
            self.0.path().join("escaped").to_str().unwrap().into(),
        ]
    }
    fn reject_cli(&self, target: &str, flags: &[&str], reason: &str) {
        let cmd = self.command();
        let mut args = vec!["run", target];
        args.extend_from_slice(flags);
        args.push("--");
        args.extend(cmd.iter().map(String::as_str));
        let err = self.run(VEPO, &args, "", false);
        assert!(err.contains(reason), "{flags:?}: {err}");
    }
    fn request(&self, target: &str) -> Value {
        json!({"delta":target,"command":self.command(),"virtual":true,"capture":false})
    }
    fn reject_mcp(&self, args: Value, reason: &str) {
        let req = json!({"id":1,"jsonrpc":"2.0","method":"tools/call","params":{"name":"vepo_run","arguments":args}});
        let out = self.run(VEPO, &["mcp"], &format!("{req}\n"), true);
        let resp: Value = serde_json::from_str(&out).unwrap();
        assert_eq!(resp["result"]["isError"], true, "{args}: {out}");
        let err = resp["result"]["content"][0]["text"].as_str().unwrap();
        assert!(err.contains(reason), "{args}: {err}");
    }
}

#[test]
fn virtual_source_rejects_incompatible_options() {
    let f = Fixture::new();
    f.reject_cli("saved", &["--virtual"], "capture off");
    f.reject_cli(
        "saved",
        &["--virtual", "--no-capture", "--backend", "remote"],
        "backend",
    );
    f.reject_cli(
        "saved",
        &["--no-capture", "--draft-token", "x"],
        "draft-token",
    );
    for flag in [
        "--no-sandbox",
        "--writable-deps",
        "--keep-artifacts",
        "--pty",
        "--on-mount=true",
        "--on-teardown=true",
        "--env-file=file",
        "--manifest=file",
    ] {
        f.reject_cli(
            "saved",
            &["--virtual", "--no-capture", flag],
            "cannot be used with",
        );
    }
    for (key, value, reason) in [
        ("delta", json!(false), "delta"),
        ("backend", json!("remote"), "backend"),
        ("virtual", json!("true"), "virtual"),
        ("virtual", Value::Null, "virtual"),
        ("capture", json!(true), "capture off"),
        ("capture", json!(0), "capture"),
        ("readonly_paths", json!([1]), "readonly"),
        ("command", json!(["echo", false]), "command"),
        ("installation", Value::Null, "installation"),
        ("draft_token", json!(1), "draft"),
    ] {
        let mut args = f.request("saved");
        args[key] = value;
        f.reject_mcp(args, reason);
    }
    let mut args = f.request("saved");
    args.as_object_mut().unwrap().remove("capture");
    f.reject_mcp(args, "capture off");
    let mut args = f.request("saved");
    args["virtual"] = json!(false);
    args["draft_token"] = json!("x");
    f.reject_mcp(args, "draft");
}

#[test]
fn virtual_source_sdk_never_falls_back_or_starts_a_malformed_job() {
    let f = Fixture::new();
    let mut args = f.request("saved");
    args.as_object_mut().unwrap().remove("virtual");
    for typo in ["sdk-build", "virtul", "instalation"] {
        let mut invalid = args.clone();
        invalid[typo] = json!(true);
        f.reject_mcp(invalid, "unknown run option");
    }
    let trace = fs::read_to_string(f.0.path().join(".trace")).unwrap();
    assert!(!trace.contains("echo escaped"));
    for delta in [Value::Null, json!(false), json!(""), json!("  ")] {
        let mut invalid = args.clone();
        invalid["delta"] = delta;
        f.reject_mcp(invalid, "invalid delta");
    }
    args["sdk_build"] = json!("true");
    f.reject_mcp(args.clone(), "sdk_build must be a boolean");
    args["sdk_build"] = json!(true);
    f.reject_mcp(args.clone(), "frozen installation");
    args["installation"] = json!("wrong");
    f.reject_mcp(args.clone(), "invalid installation ID");
    f.reject_cli(
        "saved",
        &["--no-capture", "--sdk-build", "--installation", "wrong"],
        "invalid installation ID",
    );

    args["installation"] = json!("a".repeat(64));
    args["capture"] = json!(true);
    f.reject_mcp(args.clone(), "--no-capture");
    args["capture"] = json!(false);
    args["draft_token"] = json!("draft");
    f.reject_mcp(args.clone(), "saved revisions");
    args.as_object_mut().unwrap().remove("draft_token");
    args["command"] = json!(["echo", "bad\0argument"]);
    f.reject_mcp(args, "invalid command");
    assert!(!f.0.path().join(".vepo/sdk-builds").exists());
}

#[test]
fn virtual_source_never_downgrades_installation() {
    let f = Fixture::new();
    for explicit in [false, true] {
        let mut flags = vec!["--installation", "wrong", "--no-capture"];
        let mut args = f.request("saved");
        args["installation"] = json!("wrong");
        if explicit {
            flags.push("--virtual");
        } else {
            args.as_object_mut().unwrap().remove("virtual");
        }
        f.reject_cli("saved", &flags, "invalid installation ID");
        f.reject_mcp(args, "invalid installation ID");
    }
}

#[test]
fn virtual_source_rejects_stale_draft_and_conflicts() {
    let f = Fixture::new();
    let initial: Value = serde_json::from_str(&f.run(
        VEPO,
        &["draft", "start", "work", "--from", "saved"],
        "",
        true,
    ))
    .unwrap();
    let token = initial["heads"][0]["token"].as_str().unwrap();
    f.run(
        VEPO,
        &["draft", "edit", "work", "--token", token],
        r#"[{"path":"source","start_byte":0,"end_byte":1,"content":"O"}]"#,
        true,
    );
    // The ordinary draft edit is a positive control for opt-in CLI tracing.
    let trace = f.0.path().join(".trace");
    let before = fs::read_to_string(&trace).unwrap();
    assert!(before.contains("draft"));
    f.reject_cli(
        "work",
        &["--virtual", "--no-capture", "--draft-token", token],
        "stale draft token",
    );
    let mut args = f.request("work");
    args["draft_token"] = json!(token);
    f.reject_mcp(args, "stale draft token");
    let after = fs::read_to_string(trace).unwrap();
    let appended = after.strip_prefix(&before).unwrap();
    assert!(!appended.contains(token) && !appended.contains("echo escaped"));
    for branch in ["left", "right"] {
        f.run(VEPO, &["fork", "saved", branch], "", true);
        f.run(VEPO, &["edit", branch, "source", "--stdin"], branch, true);
    }
    f.run(
        VEPO,
        &["compose", "left", "right", "--as", "both"],
        "",
        true,
    );
    f.reject_cli("both", &["--virtual", "--no-capture"], "conflict");
    f.reject_mcp(f.request("both"), "conflict");
}

#[test]
fn virtual_source_requires_fuse() {
    #[cfg(target_os = "linux")]
    if std::env::var("VEPO_TEST_NO_FUSE").as_deref() != Ok("1") {
        eprintln!("Linux missing-FUSE proof not requested; set VEPO_TEST_NO_FUSE=1 on a host without /dev/fuse");
        return;
    }
    #[cfg(target_os = "linux")]
    assert!(!std::path::Path::new("/dev/fuse").try_exists().unwrap());
    let f = Fixture::new();
    let saved: Value =
        serde_json::from_str(&f.run(VEPO, &["read", "saved", "source", "--json"], "", true))
            .unwrap();
    for target in ["saved", saved["delta_id"].as_str().unwrap()] {
        f.reject_cli(
            target,
            &["--virtual", "--no-capture", "--readonly", "source"],
            "FUSE",
        );
        let mut args = f.request(target);
        args["readonly_paths"] = json!(["source"]);
        f.reject_mcp(args, "FUSE");
    }
}

#[test]
fn virtual_source_refuses_configured_side_effects() {
    let f = Fixture::new();
    for config in [
        "backend = \"remote\"",
        "setup_cmd = \"true\"",
        "hooks.on_mount = \"true\"",
        "hooks.on_teardown = \"true\"",
        "services.db.mode = \"cow-file\"",
        "writable_deps = true",
        "sync_files = [\"source\"]",
        "env.SECRET = \"value\"",
    ] {
        fs::write(f.0.path().join("vepo.toml"), config).unwrap();
        f.reject_cli(
            "saved",
            &["--virtual", "--no-capture"],
            "unsupported configured",
        );
        f.reject_mcp(f.request("saved"), "unsupported configured");
    }
}

#[test]
fn virtual_source_refuses_unfinished_transitions_without_repair() {
    let f = Fixture::new();
    let marker = vepo_project::lease_client::transition_path(f.0.path(), "saved");
    fs::create_dir_all(marker.parent().unwrap()).unwrap();
    fs::write(&marker, b"in progress").unwrap();
    f.reject_cli(
        "saved",
        &["--virtual", "--no-capture"],
        "unfinished transition",
    );
    f.reject_mcp(f.request("saved"), "unfinished transition");
    assert_eq!(fs::read(marker).unwrap(), b"in progress");
}

#[test]
fn virtual_source_validates_readonly_and_frozen_inputs_before_mount() {
    let f = Fixture::new();
    f.reject_cli(
        "saved",
        &["--virtual", "--no-capture", "--readonly", "../outside"],
        "invalid readonly",
    );
    let mut args = f.request("saved");
    args["readonly_paths"] = json!(["../outside"]);
    f.reject_mcp(args, "invalid readonly");
    // A well-formed ID on this manifest-free project must force pnpm input selection.
    let id = "a".repeat(64);
    f.reject_cli(
        "saved",
        &["--virtual", "--no-capture", "--installation", &id],
        "missing package.json",
    );
    let mut args = f.request("saved");
    args["installation"] = json!(id);
    f.reject_mcp(args, "missing package.json");
}

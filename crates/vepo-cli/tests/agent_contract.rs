#![cfg(unix)]

use std::collections::BTreeMap;
use std::fs;
use std::io::Write;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempDir;

mod common;

fn vepo_bin() -> PathBuf {
    let _ = common::ensure_isolated_data_dir();
    PathBuf::from(env!("CARGO_BIN_EXE_vepo"))
}

/// Locate a real `rg` binary on the host (skipping any symlink pointing to `vepo`).
fn find_real_rg() -> Option<PathBuf> {
    if let Ok(explicit) = std::env::var("VEPO_REAL_RG") {
        let p = PathBuf::from(explicit.trim());
        if p.is_file() {
            return Some(p);
        }
    }
    if let Ok(path_var) = std::env::var("PATH") {
        for dir in std::env::split_paths(&path_var) {
            let cand = dir.join("rg");
            if cand.is_file() {
                let canon = fs::canonicalize(&cand).unwrap_or_else(|_| cand.clone());
                if canon.file_name().and_then(|n| n.to_str()) != Some("vepo") {
                    return Some(cand);
                }
            }
        }
    }
    for fallback in ["/opt/homebrew/bin/rg", "/usr/local/bin/rg", "/usr/bin/rg"] {
        let p = PathBuf::from(fallback);
        if p.is_file() {
            return Some(p);
        }
    }
    None
}

/// Recursive host tree snapshot entry: distinguishes symlinks from regular files and hashes contents.
#[derive(Debug, Clone, PartialEq, Eq)]
enum FileFingerprint {
    File([u8; 32]),
    Symlink(PathBuf),
}

/// Polyglot monorepo fixture with dirty host working tree, staged/unstaged/untracked/gitignored files,
/// isolated `HOME` / `CODEX_HOME` / `VEPO_SKELETON_DIR` / `VEPO_INDEX_DIR`, and host-immutability proofs.
struct MessyMonorepo {
    _tmp: TempDir,
    root: PathBuf,
    repo: PathBuf,
    home: PathBuf,
    codex_home: PathBuf,
    shim_dir: PathBuf,
    skeleton_dir: PathBuf,
    index_dir: PathBuf,
    c1_sha: String,
    c2_sha: String,
    host_snapshot: Option<BTreeMap<PathBuf, FileFingerprint>>,
}

impl MessyMonorepo {
    fn new() -> Self {
        let tmp = TempDir::new().expect("create temp dir");
        // Canonicalize root so macOS `/var` -> `/private/var` matches `git rev-parse --show-toplevel`.
        let root = fs::canonicalize(tmp.path()).unwrap_or_else(|_| tmp.path().to_path_buf());
        let repo = root.join("monorepo");
        let home = root.join("home");
        let codex_home = home.join(".codex");
        let shim_dir = root.join("bin");
        let skeleton_dir = root.join("skeletons");
        let index_dir = root.join("index");

        for dir in [
            repo.join("app/models"),
            repo.join("app/javascript/components"),
            repo.join("app/javascript/lib"),
            repo.join("app/javascript/routes"),
            repo.join("node_modules/fake-pkg"),
            home.clone(),
            codex_home.clone(),
            shim_dir.clone(),
            skeleton_dir.clone(),
            index_dir.clone(),
        ] {
            fs::create_dir_all(&dir).expect("create fixture dir");
        }

        // C1 on `main`: polyglot repo + `.gitignore`
        fs::write(
            repo.join(".gitignore"),
            "app/javascript/routes/\nnode_modules/\n*.log\n",
        )
        .unwrap();
        fs::write(
            repo.join("app/models/account.rb"),
            "class Account\n  def display_name\n    \"Acme Corp\"\n  end\nend\n",
        )
        .unwrap();
        fs::write(
            repo.join("app/javascript/components/BillingCard.vue"),
            "<template>\n  <div class=\"billing-card\">\n    <h2>Add a Value Prefix</h2>\n  </div>\n</template>\n",
        )
        .unwrap();
        fs::write(
            repo.join("app/javascript/lib/pricing.ts"),
            "export const BASE_PRICE_CENTS = 1000;\nexport function formatCents(c: number): string { return `$${c / 100}`; }\n",
        )
        .unwrap();
        fs::write(
            repo.join("pnpm-lock.yaml"),
            "lockfileVersion: '9.0'\nimporters:\n  .:\n    dependencies: {}\n",
        )
        .unwrap();

        let mut fixture = Self {
            _tmp: tmp,
            root,
            repo,
            home,
            codex_home,
            shim_dir,
            skeleton_dir,
            index_dir,
            c1_sha: String::new(),
            c2_sha: String::new(),
            host_snapshot: None,
        };

        fixture.git(&["init", "-q", "-b", "main"]);
        fixture.git(&["config", "user.email", "qa@vepo.dev"]);
        fixture.git(&["config", "user.name", "Vepo QA"]);
        fixture.git(&["add", "."]);
        fixture.git(&["commit", "-q", "-m", "C1: initial polyglot monorepo"]);
        fixture.c1_sha = fixture.git(&["rev-parse", "HEAD"]).trim().to_string();

        // C2 on `feature-host` (checked out on host) modifying `pricing.ts`
        fixture.git(&["checkout", "-q", "-b", "feature-host"]);
        fs::write(
            fixture.repo.join("app/javascript/lib/pricing.ts"),
            "export const BASE_PRICE_CENTS = 2500;\nexport const FEATURE_HOST_C2_SENTINEL = true;\nexport function formatCents(c: number): string { return `$${c / 100}`; }\n",
        )
        .unwrap();
        fixture.git(&["add", "app/javascript/lib/pricing.ts"]);
        fixture.git(&["commit", "-q", "-m", "C2: feature-host pricing update"]);
        fixture.c2_sha = fixture.git(&["rev-parse", "HEAD"]).trim().to_string();

        // Leave host working tree dirty:
        // 1. staged edit to `app/models/account.rb`
        fs::write(
            fixture.repo.join("app/models/account.rb"),
            "class Account\n  def display_name\n    \"Host Staged Edit\"\n  end\nend\n",
        )
        .unwrap();
        fixture.git(&["add", "app/models/account.rb"]);

        // 2. unstaged edit to `app/javascript/components/BillingCard.vue`
        fs::write(
            fixture
                .repo
                .join("app/javascript/components/BillingCard.vue"),
            "<template>\n  <div class=\"billing-card\">\n    <h2>Add a Value Prefix</h2>\n    <p>HOST_UNSTAGED_DIRTY_SENTINEL</p>\n  </div>\n</template>\n",
        )
        .unwrap();

        // 3. untracked `host_scratch.txt`
        fs::write(
            fixture.repo.join("host_scratch.txt"),
            "host untracked scratch\n",
        )
        .unwrap();

        // 4. gitignored `app/javascript/routes/index.js`
        fs::write(
            fixture.repo.join("app/javascript/routes/index.js"),
            "export const routes = ['/billing'];\n",
        )
        .unwrap();

        // 5. gitignored `node_modules/fake-pkg/index.js` containing `NM_ONLY_SENTINEL`
        fs::write(
            fixture.repo.join("node_modules/fake-pkg/index.js"),
            "module.exports = { marker: 'NM_ONLY_SENTINEL' };\n",
        )
        .unwrap();

        // Run `vepo init` on the repo
        fixture.vepo_ok(&["init"]);
        fixture
    }

    fn apply_isolated_env(&self, cmd: &mut Command) {
        let orig_path = std::env::var("PATH").unwrap_or_default();
        let vepo_dir = vepo_bin()
            .parent()
            .map(|p| p.display().to_string())
            .unwrap_or_default();
        let new_path = format!("{}:{}:{}", self.shim_dir.display(), vepo_dir, orig_path);

        cmd.env("HOME", &self.home)
            .env("CODEX_HOME", &self.codex_home)
            .env("VEPO_SKELETON_DIR", &self.skeleton_dir)
            .env("VEPO_INDEX_DIR", &self.index_dir)
            .env("VEPO_BIN", vepo_bin())
            .env("PATH", new_path)
            .env_remove("VEPO_NO_SHIM")
            .env_remove("VEPO_NO_RG_SHIM")
            .env_remove("VEPO_BASE")
            .env_remove("VEPO_TASK")
            .env_remove("VEPO_DELTA")
            .env_remove("VEPO_SLOT")
            .env_remove("VEPO_SLOT_DIR")
            .env_remove("VEPO_LEASE_SOCK")
            .env_remove("VEPO_PORT_OFFSET");
    }

    fn git(&self, args: &[&str]) -> String {
        let out = Command::new("git")
            .args(args)
            .current_dir(&self.repo)
            .stdin(Stdio::null())
            .output()
            .unwrap_or_else(|e| panic!("git {:?} failed to spawn: {e}", args));
        assert!(
            out.status.success(),
            "git {:?} failed (rc={:?})\nstdout:\n{}\nstderr:\n{}",
            args,
            out.status.code(),
            String::from_utf8_lossy(&out.stdout),
            String::from_utf8_lossy(&out.stderr),
        );
        String::from_utf8_lossy(&out.stdout).to_string()
    }

    fn vepo_ok(&self, args: &[&str]) -> String {
        let mut cmd = Command::new(vepo_bin());
        cmd.args(args).current_dir(&self.repo).stdin(Stdio::null());
        self.apply_isolated_env(&mut cmd);
        let out = cmd
            .output()
            .unwrap_or_else(|e| panic!("vepo {:?} failed to spawn: {e}", args));
        assert!(
            out.status.success(),
            "vepo {:?} failed (rc={:?})\nstdout:\n{}\nstderr:\n{}",
            args,
            out.status.code(),
            String::from_utf8_lossy(&out.stdout),
            String::from_utf8_lossy(&out.stderr),
        );
        String::from_utf8_lossy(&out.stdout).to_string()
    }

    fn snapshot_host(&mut self) {
        self.host_snapshot = Some(hash_tree(&self.repo));
    }

    fn assert_host_unchanged(&self) {
        let before = self
            .host_snapshot
            .as_ref()
            .expect("snapshot_host() must be called before assert_host_unchanged()");
        let after = hash_tree(&self.repo);
        assert_eq!(
            before,
            &after,
            "host working tree was mutated!\nmissing: {:?}\nadded/changed: {:?}",
            before
                .keys()
                .filter(|k| !after.contains_key(*k))
                .collect::<Vec<_>>(),
            after
                .iter()
                .filter(|(k, v)| before.get(*k) != Some(*v))
                .map(|(k, _)| k)
                .collect::<Vec<_>>(),
        );
    }
}

fn hash_tree(root: &Path) -> BTreeMap<PathBuf, FileFingerprint> {
    let mut out = BTreeMap::new();
    walk_tree(root, root, &mut out);
    out
}

fn walk_tree(base: &Path, dir: &Path, out: &mut BTreeMap<PathBuf, FileFingerprint>) {
    let Ok(entries) = fs::read_dir(dir) else {
        return;
    };
    for entry in entries.flatten() {
        let path = entry.path();
        let name = entry.file_name();
        if dir == base && (name == ".git" || name == ".vepo") {
            continue;
        }
        let Ok(meta) = fs::symlink_metadata(&path) else {
            continue;
        };
        let rel = path.strip_prefix(base).unwrap_or(&path).to_path_buf();
        if meta.file_type().is_symlink() {
            let target = fs::read_link(&path).unwrap_or_default();
            out.insert(rel, FileFingerprint::Symlink(target));
        } else if meta.is_dir() {
            walk_tree(base, &path, out);
        } else if meta.is_file() {
            let bytes = fs::read(&path).unwrap_or_default();
            let hash = *blake3::hash(&bytes).as_bytes();
            out.insert(rel, FileFingerprint::File(hash));
        }
    }
}

fn write_executable_script(path: &Path, content: &str) {
    fs::write(path, content).expect("write script");
    fs::set_permissions(path, fs::Permissions::from_mode(0o755)).expect("chmod +x script");
}

/// Write a Python `fake_codex` script exercising the full zero-knowledge agent contract:
/// - Session 1 (normal): verifies args, env vars, clean git status & HEAD, real `vepo mcp` stdio
///   calls with NO `delta` arg, raw disk edits + FSEvents journal visibility, and `rg` shim fast-path
///   vs fallback queries.
/// - Session 2 (`resume`): verifies Session 1's edits are present in `$VEPO_SLOT_DIR` and appends
///   a Session 2 sentinel.
/// - `BASE_CHECK` mode: verifies `VEPO_BASE=main` starts clean at `C1` without `C2`'s changes.
fn install_fake_codex(script_path: &Path) {
    let script = r#"#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import time


def die(msg):
    sys.stderr.write(f"[fake_codex FAIL] {msg}\n")
    sys.exit(1)


def run_git(cwd, *args):
    p = subprocess.run(
        ["git", *args],
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        die(f"git {args} failed: {p.stderr}")
    return p.stdout


def mcp_call(proc, req_id, tool, arguments):
    req = {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }
    proc.stdin.write(json.dumps(req) + "\n")
    proc.stdin.flush()
    line = proc.stdout.readline()
    if not line:
        stderr_tail = proc.stderr.read() if proc.stderr else ""
        die(f"vepo mcp EOF on {tool}; stderr:\n{stderr_tail}")
    resp = json.loads(line)
    if "error" in resp:
        die(f"MCP JSON-RPC error on {tool}: {resp}")
    result = resp.get("result", {})
    if result.get("isError", False):
        die(f"MCP tool {tool} returned isError=true: {result}")
    content = result.get("content", [])
    text = content[0].get("text", "") if content else ""
    return result, text


args = sys.argv[1:]
mode = os.environ.get("FAKE_CODEX_MODE", "session1")

# Verify required slot env vars are exported by the real codex shim
for key in ("VEPO_DELTA", "VEPO_SLOT", "VEPO_SLOT_DIR", "VEPO_LEASE_SOCK", "VEPO_PORT_OFFSET"):
    val = os.environ.get(key)
    if not val:
        die(f"missing required env var {key}")

slot_dir = os.environ["VEPO_SLOT_DIR"]
delta = os.environ["VEPO_DELTA"]

if mode == "resume":
    if "resume" not in args:
        die(f"expected 'resume' in argv, got {args}")
    if not any("developer_instructions=" in a for a in args):
        die(f"expected developer_instructions in resume argv, got {args}")
    card_path = os.path.join(slot_dir, "app/javascript/components/BillingCard.vue")
    if not os.path.isfile(card_path):
        die(f"BillingCard.vue missing in resumed slot: {card_path}")
    with open(card_path, "r", encoding="utf-8") as f:
        body = f.read()
    if "LIVE_MCP_EDIT_SENTINEL_1" not in body:
        die(f"Session 1 edit missing in resumed slot!\n{body}")
    with open(card_path, "a", encoding="utf-8") as f:
        f.write("<!-- RESUME_SESSION_2_SENTINEL -->\n")
    sys.exit(0)

# Non-resume invocations must receive `-C <slot_dir>` and `-c developer_instructions=...`
if "-C" not in args:
    die(f"expected -C <slot_dir> in argv, got {args}")
c_idx = args.index("-C")
if c_idx + 1 >= len(args):
    die(f"-C missing value in argv: {args}")
passed_slot = os.path.realpath(args[c_idx + 1])
if passed_slot != os.path.realpath(slot_dir):
    die(f"-C arg {passed_slot} != VEPO_SLOT_DIR {os.path.realpath(slot_dir)}")
if not any("developer_instructions=" in a for a in args):
    die(f"expected -c developer_instructions=... in argv, got {args}")

# Git status inside $SLOT must be CLEAN even though host is dirty
status = run_git(slot_dir, "status", "--porcelain")
if status.strip():
    die(f"expected clean git status in slot, got:\n{status}")

head_sha = run_git(slot_dir, "rev-parse", "HEAD").strip()
expected_sha = os.environ.get("EXPECTED_HEAD_SHA", "")
if expected_sha and head_sha != expected_sha:
    die(f"expected HEAD={expected_sha}, got {head_sha}")

if mode == "base_check":
    pricing_path = os.path.join(slot_dir, "app/javascript/lib/pricing.ts")
    with open(pricing_path, "r", encoding="utf-8") as f:
        pricing = f.read()
    if "FEATURE_HOST_C2_SENTINEL" in pricing:
        die(f"VEPO_BASE=main slot unexpectedly contains C2 change:\n{pricing}")
    if "BASE_PRICE_CENTS = 1000" not in pricing:
        die(f"VEPO_BASE=main slot missing C1 content:\n{pricing}")
    sys.exit(0)

# Record session 1 metadata for outer Rust assertions
state_file = os.environ.get("FAKE_CODEX_STATE_FILE")
if state_file:
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump({"slot_dir": slot_dir, "delta": delta, "head_sha": head_sha}, f)

# Spawn real `vepo mcp` stdio from inside `$SLOT` (inheriting env)
vepo_bin = os.environ["VEPO_BIN"]
mcp = subprocess.Popen(
    [vepo_bin, "mcp"],
    cwd=slot_dir,
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
)
try:
    # Standard MCP initialize handshake
    mcp.stdin.write(
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 0,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "fake_codex", "version": "1.0"},
                },
            }
        )
        + "\n"
    )
    mcp.stdin.flush()
    init_line = mcp.stdout.readline()
    if not init_line:
        die("vepo mcp EOF on initialize")

    # 1. vepo_grep with NO delta arg
    _, grep_text = mcp_call(mcp, 1, "vepo_grep", {"pattern": "Add a Value Prefix"})
    if "BillingCard.vue" not in grep_text:
        die(f"vepo_grep did not find BillingCard.vue: {grep_text}")

    # 2. vepo_find_files with NO delta arg
    _, find_text = mcp_call(mcp, 2, "vepo_find_files", {"query": "BillingCard"})
    if "BillingCard.vue" not in find_text:
        die(f"vepo_find_files did not find BillingCard.vue: {find_text}")

    # 3. vepo_read with NO delta arg
    _, read_text = mcp_call(
        mcp, 3, "vepo_read", {"path": "app/javascript/components/BillingCard.vue"}
    )
    if "Add a Value Prefix" not in read_text:
        die(f"vepo_read did not contain 'Add a Value Prefix': {read_text}")

    # Perform ordinary raw disk edits inside $SLOT
    card_path = os.path.join(slot_dir, "app/javascript/components/BillingCard.vue")
    with open(card_path, "a", encoding="utf-8") as f:
        f.write("<!-- LIVE_MCP_EDIT_SENTINEL_1 -->\n")

    new_helper_path = os.path.join(slot_dir, "app/javascript/lib/new_helper.ts")
    with open(new_helper_path, "w", encoding="utf-8") as f:
        f.write("export const helper = 'NEW_FILE_SENTINEL_2';\n")

    routes_dir = os.path.join(slot_dir, "app/javascript/routes")
    os.makedirs(routes_dir, exist_ok=True)
    with open(os.path.join(routes_dir, "gen.js"), "w", encoding="utf-8") as f:
        f.write("export const generated = 'GITIGNORED_ROUTE_GEN';\n")

    # Wait 250ms for FSEvents/inotify journal, then immediately verify live MCP grep visibility
    time.sleep(0.25)

    _, live_grep_1 = mcp_call(mcp, 4, "vepo_grep", {"pattern": "LIVE_MCP_EDIT_SENTINEL_1"})
    if "BillingCard.vue" not in live_grep_1:
        die(f"live vepo_grep missed LIVE_MCP_EDIT_SENTINEL_1: {live_grep_1}")

    _, live_grep_2 = mcp_call(mcp, 5, "vepo_grep", {"pattern": "NEW_FILE_SENTINEL_2"})
    if "new_helper.ts" not in live_grep_2:
        die(f"live vepo_grep missed NEW_FILE_SENTINEL_2: {live_grep_2}")
finally:
    mcp.stdin.close()
    mcp.wait(timeout=5)

# Exercise the real `rg` shim if real `rg` is available on the host
shim_rg = os.environ.get("SHIM_RG_PATH", "")
real_rg = os.environ.get("REAL_RG_PATH", "")
rg_log = os.environ.get("RG_LOG_PATH", "")
if shim_rg and real_rg and rg_log:
    rg_env = os.environ.copy()
    rg_env["VEPO_REAL_RG"] = real_rg
    rg_env["VEPO_RG_SHIM_LOG"] = rg_log

    # Ensure node_modules/fake-pkg/index.js is reachable inside $SLOT (hydrated or local)
    nm_file = os.path.join(slot_dir, "node_modules/fake-pkg/index.js")
    if not os.path.exists(nm_file):
        os.makedirs(os.path.dirname(nm_file), exist_ok=True)
        with open(nm_file, "w", encoding="utf-8") as f:
            f.write("module.exports = { marker: 'NM_ONLY_SENTINEL' };\n")

    # Query 1: indexed live edit -> fast_path
    r1 = subprocess.run(
        [shim_rg, "-n", "--no-heading", "LIVE_MCP_EDIT_SENTINEL_1"],
        cwd=slot_dir,
        env=rg_env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    if r1.returncode != 0 or "BillingCard.vue" not in r1.stdout:
        die(f"rg shim query 1 failed (rc={r1.returncode}):\nstdout={r1.stdout}\nstderr={r1.stderr}")

    # Query 2: case-insensitive regex alternation -> fast_path
    r2 = subprocess.run(
        [shim_rg, "-n", "--no-heading", "-i", "BillingCard|Value Prefix"],
        cwd=slot_dir,
        env=rg_env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    if r2.returncode != 0 or "BillingCard.vue" not in r2.stdout:
        die(f"rg shim query 2 failed (rc={r2.returncode}):\nstdout={r2.stdout}\nstderr={r2.stderr}")

    # Query 3: node_modules path -> fallback to real rg
    r3 = subprocess.run(
        [shim_rg, "-n", "--no-heading", "NM_ONLY_SENTINEL", "node_modules"],
        cwd=slot_dir,
        env=rg_env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    if r3.returncode != 0 or "NM_ONLY_SENTINEL" not in r3.stdout:
        die(f"rg shim query 3 failed (rc={r3.returncode}):\nstdout={r3.stdout}\nstderr={r3.stderr}")
"#;
    write_executable_script(script_path, script);
}

#[test]
fn codex_shim_zero_knowledge_agent_contract() {
    let mut fx = MessyMonorepo::new();
    fx.snapshot_host();

    // Install real Codex shim (`--global --shim-dir`) and `rg` shim (`--shim-dir`)
    let shim_dir_str = fx.shim_dir.to_string_lossy().to_string();
    fx.vepo_ok(&["setup", "codex", "--global", "--shim-dir", &shim_dir_str]);
    fx.vepo_ok(&["setup", "rg", "--shim-dir", &shim_dir_str]);

    let codex_shim = fx.shim_dir.join("codex");
    let rg_shim = fx.shim_dir.join("rg");
    assert!(codex_shim.is_file(), "codex shim was not installed");
    assert!(
        fs::symlink_metadata(&rg_shim).is_ok(),
        "rg shim was not installed"
    );

    // Pre-trust the host repo in `$CODEX_HOME/config.toml` so auto-trust of `$SLOT` is exercised
    let codex_cfg = fx.codex_home.join("config.toml");
    let existing_cfg = fs::read_to_string(&codex_cfg).unwrap_or_default();
    fs::write(
        &codex_cfg,
        format!(
            "{existing_cfg}\n[projects.\"{}\"]\ntrust_level = \"trusted\"\n",
            fx.repo.display()
        ),
    )
    .unwrap();

    let fake_codex = fx.root.join("fake_codex.py");
    install_fake_codex(&fake_codex);

    let state_file = fx.root.join("session1_state.json");
    let rg_log = fx.root.join("rg.jsonl");
    let real_rg = find_real_rg();

    // Session 1: run through the REAL codex shim
    let mut cmd1 = Command::new(&codex_shim);
    cmd1.arg("exec")
        .arg("add value prefix helper")
        .current_dir(&fx.repo)
        .stdin(Stdio::null());
    fx.apply_isolated_env(&mut cmd1);
    cmd1.env("VEPO_REAL_CODEX", &fake_codex)
        .env("FAKE_CODEX_MODE", "session1")
        .env("FAKE_CODEX_STATE_FILE", &state_file)
        .env("EXPECTED_HEAD_SHA", &fx.c2_sha);
    if let Some(ref rg_path) = real_rg {
        cmd1.env("SHIM_RG_PATH", &rg_shim)
            .env("REAL_RG_PATH", rg_path)
            .env("RG_LOG_PATH", &rg_log);
    }

    let out1 = cmd1.output().expect("run codex shim session 1");
    assert!(
        out1.status.success(),
        "codex shim session 1 failed (rc={:?})\nstdout:\n{}\nstderr:\n{}",
        out1.status.code(),
        String::from_utf8_lossy(&out1.stdout),
        String::from_utf8_lossy(&out1.stderr),
    );

    // Read session 1 recorded slot & delta
    let state: serde_json::Value =
        serde_json::from_str(&fs::read_to_string(&state_file).expect("read session1_state.json"))
            .expect("parse session1_state.json");
    let slot_dir = state["slot_dir"].as_str().expect("slot_dir");
    let delta = state["delta"].as_str().expect("delta");

    // Verify `$CODEX_HOME/config.toml` now has `[projects."$SLOT"]` trusted
    let updated_cfg = fs::read_to_string(&codex_cfg).expect("read updated config.toml");
    let expected_section = format!("[projects.\"{slot_dir}\"]");
    assert!(
        updated_cfg.contains(&expected_section),
        "expected auto-trusted section {expected_section} in config.toml:\n{updated_cfg}"
    );
    let parsed_cfg: toml::Value =
        toml::from_str(&updated_cfg).expect("config.toml must remain valid TOML");
    assert_eq!(
        parsed_cfg
            .get("projects")
            .and_then(|p| p.get(slot_dir))
            .and_then(|s| s.get("trust_level"))
            .and_then(|v| v.as_str()),
        Some("trusted"),
        "slot project entry must have trust_level = \"trusted\":\n{updated_cfg}"
    );

    // Verify `.vepo/codex-last-task` was written
    let last_task_path = fx.repo.join(".vepo/codex-last-task");
    assert!(
        last_task_path.is_file(),
        "expected .vepo/codex-last-task to be written"
    );
    let last_task = fs::read_to_string(&last_task_path)
        .unwrap()
        .trim()
        .to_string();
    assert_eq!(last_task, delta);

    // Verify `vepo diff <task>` contains BillingCard.vue & new_helper.ts, NOT gitignored routes/gen.js
    let diff1 = fx.vepo_ok(&["diff", delta]);
    assert!(
        diff1.contains("BillingCard.vue") && diff1.contains("LIVE_MCP_EDIT_SENTINEL_1"),
        "expected BillingCard.vue live edit in diff:\n{diff1}"
    );
    assert!(
        diff1.contains("new_helper.ts") && diff1.contains("NEW_FILE_SENTINEL_2"),
        "expected new_helper.ts in diff:\n{diff1}"
    );
    assert!(
        !diff1.contains("app/javascript/routes/gen.js") && !diff1.contains("GITIGNORED_ROUTE_GEN"),
        "gitignored routes/gen.js must NOT be captured in diff:\n{diff1}"
    );

    // Verify `VEPO_RG_SHIM_LOG` recorded fast_path for indexed queries and fallback for node_modules
    if real_rg.is_some() {
        let log_raw = fs::read_to_string(&rg_log).expect("read rg.jsonl");
        let events: Vec<serde_json::Value> = log_raw
            .lines()
            .filter(|l| !l.trim().is_empty())
            .map(|l| serde_json::from_str(l).expect("parse rg.jsonl line"))
            .collect();
        assert_eq!(
            events.len(),
            3,
            "expected 3 rg shim log entries, got:\n{log_raw}"
        );
        assert_eq!(
            events[0]["mode"].as_str(),
            Some("fast_path"),
            "query 1 (LIVE_MCP_EDIT_SENTINEL_1) must use fast_path: {}",
            events[0]
        );
        assert_eq!(
            events[1]["mode"].as_str(),
            Some("fast_path"),
            "query 2 (BillingCard|Value Prefix) must use fast_path: {}",
            events[1]
        );
        assert_eq!(
            events[2]["mode"].as_str(),
            Some("fallback"),
            "query 3 (node_modules) must use fallback: {}",
            events[2]
        );
    }

    // Session 2: `codex resume --last` through the REAL codex shim
    let mut cmd2 = Command::new(&codex_shim);
    cmd2.args(["resume", "--last"])
        .current_dir(&fx.repo)
        .stdin(Stdio::null());
    fx.apply_isolated_env(&mut cmd2);
    cmd2.env("VEPO_REAL_CODEX", &fake_codex)
        .env("FAKE_CODEX_MODE", "resume");

    let out2 = cmd2.output().expect("run codex shim resume --last");
    assert!(
        out2.status.success(),
        "codex resume --last failed (rc={:?})\nstdout:\n{}\nstderr:\n{}",
        out2.status.code(),
        String::from_utf8_lossy(&out2.stdout),
        String::from_utf8_lossy(&out2.stderr),
    );

    // Verify `vepo diff <task>` now contains BOTH Session 1 and Session 2 edits
    let diff2 = fx.vepo_ok(&["diff", delta]);
    assert!(
        diff2.contains("LIVE_MCP_EDIT_SENTINEL_1"),
        "Session 1 edit missing after resume:\n{diff2}"
    );
    assert!(
        diff2.contains("RESUME_SESSION_2_SENTINEL"),
        "Session 2 edit missing after resume:\n{diff2}"
    );
    assert!(
        diff2.contains("NEW_FILE_SENTINEL_2"),
        "Session 1 new_helper.ts missing after resume:\n{diff2}"
    );

    // 100% zero host mutations
    fx.assert_host_unchanged();
}

#[test]
fn claude_hooks_and_non_head_base_contract() {
    let mut fx = MessyMonorepo::new();
    fx.snapshot_host();

    // 1. Verify `VEPO_BASE=main` via the real codex shim gives a clean slot at C1 (without C2's pricing.ts change)
    let shim_dir_str = fx.shim_dir.to_string_lossy().to_string();
    fx.vepo_ok(&["setup", "codex", "--global", "--shim-dir", &shim_dir_str]);
    let codex_shim = fx.shim_dir.join("codex");
    let fake_codex = fx.root.join("fake_codex.py");
    install_fake_codex(&fake_codex);

    let mut base_cmd = Command::new(&codex_shim);
    base_cmd
        .args(["exec", "verify main base"])
        .current_dir(&fx.repo)
        .stdin(Stdio::null());
    fx.apply_isolated_env(&mut base_cmd);
    base_cmd
        .env("VEPO_REAL_CODEX", &fake_codex)
        .env("FAKE_CODEX_MODE", "base_check")
        .env("VEPO_BASE", "main")
        .env("EXPECTED_HEAD_SHA", &fx.c1_sha);

    let base_out = base_cmd
        .output()
        .expect("run codex shim with VEPO_BASE=main");
    assert!(
        base_out.status.success(),
        "VEPO_BASE=main check failed (rc={:?})\nstdout:\n{}\nstderr:\n{}",
        base_out.status.code(),
        String::from_utf8_lossy(&base_out.stdout),
        String::from_utf8_lossy(&base_out.stderr),
    );
    fx.assert_host_unchanged();

    // 2. Run `vepo setup claude` in the repo, read `.claude/settings.json`, and execute hooks
    fx.vepo_ok(&["setup", "claude"]);
    let settings_path = fx.repo.join(".claude/settings.json");
    assert!(
        settings_path.is_file(),
        "expected .claude/settings.json to be created"
    );
    let settings: serde_json::Value =
        serde_json::from_str(&fs::read_to_string(&settings_path).unwrap())
            .expect("parse .claude/settings.json");

    let extract_hook_cmd = |event: &str| -> String {
        settings["hooks"][event][0]["hooks"][0]["command"]
            .as_str()
            .unwrap_or_else(|| panic!("missing hooks.{event}[0].hooks[0].command in {settings}"))
            .to_string()
    };
    let create_hook_cmd = extract_hook_cmd("WorktreeCreate");
    let remove_hook_cmd = extract_hook_cmd("WorktreeRemove");

    // Re-snapshot host now that `.claude/settings.json` is installed so hooks prove 0 host mutations
    fx.snapshot_host();

    // Execute WorktreeCreate hook with `{"name":"claude-qa"}` on stdin
    let create_out = run_shell_hook(&fx, &fx.repo, &create_hook_cmd, r#"{"name":"claude-qa"}"#);
    let claude_slot = PathBuf::from(create_out.trim());
    assert!(
        claude_slot.is_dir(),
        "WorktreeCreate hook did not return a valid slot dir: {create_out}"
    );

    // Verify `$SLOT` is clean even though host is dirty
    let slot_status = Command::new("git")
        .args(["status", "--porcelain"])
        .current_dir(&claude_slot)
        .stdin(Stdio::null())
        .output()
        .expect("git status in claude slot");
    assert!(slot_status.status.success());
    let slot_status_str = String::from_utf8_lossy(&slot_status.stdout);
    assert!(
        slot_status_str.trim().is_empty(),
        "expected clean git status in Claude slot, got:\n{slot_status_str}"
    );

    // Write a file inside the Claude slot
    fs::write(
        claude_slot.join("app/javascript/lib/claude_edit.ts"),
        "export const CLAUDE_HOOK_SENTINEL = 'captured-from-worktree-remove';\n",
    )
    .expect("write file in claude slot");

    // Execute WorktreeRemove hook with `{"worktree_path":"$SLOT"}` on stdin
    let remove_payload = serde_json::json!({
        "worktree_path": claude_slot.to_string_lossy(),
    })
    .to_string();
    let _ = run_shell_hook(&fx, &claude_slot, &remove_hook_cmd, &remove_payload);

    // Verify the edit was captured in delta `claude-qa`
    let claude_diff = fx.vepo_ok(&["diff", "claude-qa"]);
    assert!(
        claude_diff.contains("app/javascript/lib/claude_edit.ts")
            && claude_diff.contains("CLAUDE_HOOK_SENTINEL"),
        "expected Claude hook edit in `vepo diff claude-qa`:\n{claude_diff}"
    );

    // Verify 0 host mutations from Claude hooks
    fx.assert_host_unchanged();
}

fn run_shell_hook(fx: &MessyMonorepo, cwd: &Path, hook_cmd: &str, stdin_json: &str) -> String {
    let mut cmd = Command::new("sh");
    cmd.args(["-c", hook_cmd])
        .current_dir(cwd)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    fx.apply_isolated_env(&mut cmd);

    let mut child = cmd
        .spawn()
        .unwrap_or_else(|e| panic!("failed to spawn hook `{hook_cmd}`: {e}"));
    if let Some(mut stdin) = child.stdin.take() {
        stdin
            .write_all(stdin_json.as_bytes())
            .expect("write hook stdin");
    }
    let out = child.wait_with_output().expect("wait for hook");
    assert!(
        out.status.success(),
        "hook `{hook_cmd}` failed (rc={:?})\nstdout:\n{}\nstderr:\n{}",
        out.status.code(),
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr),
    );
    String::from_utf8_lossy(&out.stdout).to_string()
}

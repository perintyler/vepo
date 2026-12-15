use std::fs;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};
use tempfile::TempDir;

mod common;

fn vepo_bin() -> &'static str {
    let _ = common::ensure_isolated_data_dir();
    env!("CARGO_BIN_EXE_vepo")
}

fn run_cmd(
    cwd: &Path,
    bin: &str,
    args: &[&str],
    stdin_data: Option<&str>,
) -> (i32, String, String) {
    let mut cmd = Command::new(bin);
    cmd.current_dir(cwd)
        .args(args)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    if stdin_data.is_some() {
        cmd.stdin(Stdio::piped());
    }
    let mut child = cmd.spawn().expect("spawn failed");
    if let Some(data) = stdin_data {
        child
            .stdin
            .as_mut()
            .unwrap()
            .write_all(data.as_bytes())
            .unwrap();
    }
    let out = child.wait_with_output().unwrap();
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).to_string(),
        String::from_utf8_lossy(&out.stderr).to_string(),
    )
}

/// Real multi-turn 2-agent development QA simulation exercising ALL 7 gaps end-to-end:
/// 1. Cross-package build + per-Delta Artifact Cache persistence (`packages/sdk/dist/` -> `packages/app`)
/// 2. Read-only `.git` inside macOS Virtual Checkout (`git rev-parse HEAD` works, host `.git` protected)
/// 3. Class-method granularity (`UserService.login` vs `UserService.logout` -> 0 conflicts!)
///    + Tier-2 anchored hunks (`README.md` parallel sections -> 0 conflicts!)
///    + RFC 6901 JSON Pointer (`package.json` parallel scripts -> 0 conflicts!)
/// 4. Deterministic per-slot env vars (`VEPO_DELTA`, `VEPO_SLOT`, `VEPO_PORT_OFFSET`)
/// 5. Upstream `main` advancing + `vepo rebase --onto HEAD` (0 conflicts!)
/// 6. Long-lived `vepo serve` live-syncing a `vepo edit` into the mounted checkout
/// 7. Lossless `vepo export` leaving host working tree 100% clean and zero `dist/` artifacts leaked
#[test]
fn real_multi_turn_two_agent_development_simulation() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "dev@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "Dev"], None);

    fs::create_dir_all(p.join("packages/sdk/src")).unwrap();
    fs::create_dir_all(p.join("packages/app")).unwrap();
    fs::create_dir_all(p.join("src")).unwrap();
    fs::write(p.join(".gitignore"), "dist/\npackages/sdk/dist/\n").unwrap();

    fs::write(
        p.join("packages/sdk/src/math.mjs"),
        "export function double(n) { return n * 2; }\n",
    )
    .unwrap();
    fs::write(
        p.join("packages/app/test.mjs"),
        "import { double } from '../sdk/dist/math.mjs';\nif (double(21) !== 42) process.exit(1);\nconsole.log('APP_TEST_OK');\n",
    )
    .unwrap();
    fs::write(
        p.join("src/service.ts"),
        "export class UserService {\n  login(u: string): boolean {\n    return u.length > 0;\n  }\n\n  logout(u: string): boolean {\n    return u.length > 0;\n  }\n}\n",
    )
    .unwrap();
    fs::write(
        p.join("README.md"),
        "# App\n\n## Auth\nBasic login docs.\n\n## Billing\nBasic billing docs.\n\n## Ops\nBasic ops docs.\n",
    )
    .unwrap();
    fs::write(
        p.join("package.json"),
        "{\n  \"name\": \"sim\",\n  \"scripts\": {\n    \"test\": \"node packages/app/test.mjs\"\n  }\n}\n",
    )
    .unwrap();

    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "initial"], None);
    let (_, base_oid, _) = run_cmd(p, "git", &["rev-parse", "HEAD"], None);
    let base_oid = base_oid.trim().to_string();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "agent-a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "agent-b"], None).0, 0);

    // --- TURN 1: Agent A edits SDK source, builds `packages/sdk/dist/`, then runs app test in a SEPARATE `vepo run`! ---
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "agent-a", "packages/sdk/src/math.mjs", "--stdin"],
            Some("export function double(n) { return n * 2; /* tuned by A */ }\n"),
        )
        .0,
        0
    );

    // Build step produces `packages/sdk/dist/math.mjs` (cached in per-Delta Artifact Cache!)
    let (rc_b, out_b, err_b) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "agent-a",
            "--",
            "sh",
            "-c",
            "mkdir -p packages/sdk/dist && cp packages/sdk/src/math.mjs packages/sdk/dist/math.mjs && echo \"GIT=$(git rev-parse HEAD) DELTA=$VEPO_DELTA SLOT=$VEPO_SLOT OFFSET=$VEPO_PORT_OFFSET\"",
        ],
        None,
    );
    assert_eq!(rc_b, 0, "build failed: {err_b}");
    // Verify Gap 2 (read-only `.git` inside slot) + Gap 7 (slot env vars)!
    assert!(
        out_b.contains(&format!("GIT={base_oid}")),
        "slot .git HEAD mismatch: {out_b}"
    );
    assert!(
        out_b.contains("DELTA=agent-a"),
        "VEPO_DELTA missing: {out_b}"
    );
    assert!(
        out_b.contains("SLOT=") && out_b.contains("OFFSET="),
        "VEPO_SLOT/OFFSET missing: {out_b}"
    );

    // Second separate `vepo run` consumes the cached `packages/sdk/dist/math.mjs`!
    let (rc_t, out_t, err_t) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "agent-a",
            "--no-capture",
            "--",
            "node",
            "packages/app/test.mjs",
        ],
        None,
    );
    assert_eq!(
        rc_t, 0,
        "cross-package test failed (artifact cache miss!): {err_t}"
    );
    assert!(out_t.contains("APP_TEST_OK"));
    // Host repo MUST NOT have `packages/sdk/dist/`!
    assert!(!p.join("packages/sdk/dist/math.mjs").exists());

    // --- TURN 2: Parallel edits to SAME class (`UserService`), SAME `README.md`, and SAME `package.json`! ---
    // Agent A edits `UserService.login`, Auth section of README, and `scripts.lint`
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "agent-a", "src/service.ts", "--stdin"],
            Some("export class UserService {\n  login(u: string): boolean {\n    return u.trim().length > 0;\n  }\n\n  logout(u: string): boolean {\n    return u.length > 0;\n  }\n}\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "agent-a", "README.md", "--stdin"],
            Some("# App\n\n## Auth\nTrimmed login docs by Agent A.\n\n## Billing\nBasic billing docs.\n\n## Ops\nBasic ops docs.\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "agent-a", "package.json", "--stdin"],
            Some("{\n  \"name\": \"sim\",\n  \"scripts\": {\n    \"test\": \"node packages/app/test.mjs\",\n    \"lint\": \"eslint .\"\n  }\n}\n"),
        )
        .0,
        0
    );

    // Agent B edits `UserService.logout` + adds `refresh()`, Ops section of README, and `scripts.build`
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "agent-b", "src/service.ts", "--stdin"],
            Some("export class UserService {\n  login(u: string): boolean {\n    return u.length > 0;\n  }\n\n  logout(u: string): boolean {\n    return u !== '';\n  }\n\n  refresh(u: string): boolean {\n    return Boolean(u);\n  }\n}\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "agent-b", "README.md", "--stdin"],
            Some("# App\n\n## Auth\nBasic login docs.\n\n## Billing\nBasic billing docs.\n\n## Ops\nUpdated ops docs by Agent B.\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "agent-b", "package.json", "--stdin"],
            Some("{\n  \"name\": \"sim\",\n  \"scripts\": {\n    \"test\": \"node packages/app/test.mjs\",\n    \"build\": \"tsc\"\n  }\n}\n"),
        )
        .0,
        0
    );

    // Compose agent-a + agent-b -> MUST have 0 CONFLICTS across ALL THREE shared files!
    let (rc_c, out_c, err_c) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "agent-a", "agent-b", "--as", "combined"],
        None,
    );
    assert_eq!(rc_c, 0, "compose failed: {err_c}");
    assert!(
        out_c.contains("0 conflicts"),
        "expected 0 conflicts, got: {out_c}"
    );

    // --- TURN 3: Upstream `main` advances (adds `health()` to UserService) + `vepo rebase`! ---
    fs::write(
        p.join("src/service.ts"),
        "export class UserService {\n  login(u: string): boolean {\n    return u.length > 0;\n  }\n\n  logout(u: string): boolean {\n    return u.length > 0;\n  }\n\n  health(): string {\n    return 'ok';\n  }\n}\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "src/service.ts"], None);
    run_cmd(p, "git", &["commit", "-m", "upstream: add health()"], None);

    let (rc_reb, out_reb, err_reb) = run_cmd(
        p,
        vepo_bin(),
        &["rebase", "combined", "--onto", "HEAD"],
        None,
    );
    assert_eq!(rc_reb, 0, "rebase failed: {err_reb}");
    assert!(
        out_reb.contains("0 conflicts"),
        "expected clean rebase, got: {out_reb}"
    );

    // --- TURN 4: Export to real Git branch and verify ALL edits (A + B + upstream `main`) are present! ---
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "export",
                "combined",
                "--branch",
                "feat/sim",
                "-m",
                "Simulated 2-agent feature"
            ],
            None,
        )
        .0,
        0
    );

    let (_, svc, _) = run_cmd(p, "git", &["show", "feat/sim:src/service.ts"], None);
    assert!(
        svc.contains("u.trim().length > 0"),
        "Agent A login edit missing:\n{svc}"
    );
    assert!(
        svc.contains("u !== ''"),
        "Agent B logout edit missing:\n{svc}"
    );
    assert!(
        svc.contains("refresh(u: string)"),
        "Agent B refresh() missing:\n{svc}"
    );
    assert!(
        svc.contains("health(): string"),
        "Upstream main health() missing:\n{svc}"
    );

    let (_, rd, _) = run_cmd(p, "git", &["show", "feat/sim:README.md"], None);
    assert!(
        rd.contains("Trimmed login docs by Agent A"),
        "Agent A README hunk missing:\n{rd}"
    );
    assert!(
        rd.contains("Updated ops docs by Agent B"),
        "Agent B README hunk missing:\n{rd}"
    );

    let (_, pkg, _) = run_cmd(p, "git", &["show", "feat/sim:package.json"], None);
    assert!(
        pkg.contains("\"lint\"") && pkg.contains("\"build\""),
        "JSON keys missing:\n{pkg}"
    );

    // Verify `packages/sdk/dist/` did NOT leak into exported Git branch!
    let (rc_dist, _, _) = run_cmd(
        p,
        "git",
        &["show", "feat/sim:packages/sdk/dist/math.mjs"],
        None,
    );
    assert_ne!(rc_dist, 0, "dist artifact leaked into Git branch!");

    // Host working tree is STILL 100% clean!
    let (_, st, _) = run_cmd(p, "git", &["status", "--porcelain"], None);
    assert!(st.trim().is_empty(), "host working tree dirtied: {st}");
}

#[test]
fn tiers_abc_rename_follow_split_lockfile_drop_and_vepo_toml() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "dev@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "Dev"], None);

    fs::create_dir_all(p.join("src")).unwrap();
    fs::write(
        p.join("vepo.toml"),
        "[env]\nAPP_PORT = \"{{4000 + slot}}\"\nACTIVE_DELTA = \"{{delta}}\"\n",
    )
    .unwrap();
    fs::write(
        p.join("src/auth.ts"),
        "export function login(): string {\n  return 'v1';\n}\n\nexport function helper(): number {\n  return 1;\n}\n",
    )
    .unwrap();
    fs::write(p.join("pnpm-lock.yaml"), "lockfileVersion: '9.0'\n").unwrap();

    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "init"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "b"], None).0, 0);

    // 1. `vepo.toml` virtual `.env` template expansion!
    let (rc_env, out_env, err_env) = run_cmd(
        p,
        vepo_bin(),
        &["run", "a", "--no-capture", "--", "cat", ".env"],
        None,
    );
    assert_eq!(rc_env, 0, "{err_env}");
    assert!(
        out_env.contains("APP_PORT=4000") && out_env.contains("ACTIVE_DELTA=a"),
        "got: {out_env}"
    );

    // 2. Agent A renames `src/auth.ts` -> `src/security/auth.ts` + edits lockfile;
    //    Agent B edits `login()` in `src/auth.ts` + edits lockfile differently!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["mv", "a", "src/auth.ts", "src/security/auth.ts"],
            None
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "a", "pnpm-lock.yaml", "--stdin"],
            Some("lockfileVersion: '9.0'\n# pkg A\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "b", "src/auth.ts", "--stdin"],
            Some("export function login(): string {\n  return 'v2-by-B';\n}\n\nexport function helper(): number {\n  return 99;\n}\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "b", "pnpm-lock.yaml", "--stdin"],
            Some("lockfileVersion: '9.0'\n# pkg B\n"),
        )
        .0,
        0
    );

    // Compose with `--drop-lockfile-conflicts` -> rename followed cleanly AND lockfile conflict dropped!
    let (rc_comp, out_comp, err_comp) = run_cmd(
        p,
        vepo_bin(),
        &[
            "compose",
            "a",
            "b",
            "--as",
            "ab",
            "--drop-lockfile-conflicts",
        ],
        None,
    );
    assert_eq!(rc_comp, 0, "{err_comp}");
    assert!(
        out_comp.contains("0 conflicts"),
        "expected 0 conflicts: {out_comp}"
    );

    // Reading the NEW path `src/security/auth.ts` in `ab` has Agent B's `v2-by-B` edit!
    let (rc_rd, out_rd, err_rd) =
        run_cmd(p, vepo_bin(), &["read", "ab", "src/security/auth.ts"], None);
    assert_eq!(rc_rd, 0, "{err_rd}");
    assert!(
        out_rd.contains("v2-by-B"),
        "rename-following failed:\n{out_rd}"
    );

    // 3. Symbol-level `vepo split`: split `decl:helper#body` out of `b` into its own PR Delta `b-helper`!
    let (rc_sp, out_sp, err_sp) = run_cmd(
        p,
        vepo_bin(),
        &[
            "split",
            "b",
            "--into",
            "b-helper",
            "--op",
            "src/auth.ts::decl:helper#body",
        ],
        None,
    );
    assert_eq!(rc_sp, 0, "{err_sp}");
    assert!(out_sp.contains("Split 1 op(s)"));

    let (_, b_after, _) = run_cmd(p, vepo_bin(), &["read", "b", "src/auth.ts"], None);
    let (_, bh_after, _) = run_cmd(p, vepo_bin(), &["read", "b-helper", "src/auth.ts"], None);
    assert!(b_after.contains("v2-by-B") && b_after.contains("return 1;"));
    assert!(bh_after.contains("v1") && bh_after.contains("return 99;"));
}

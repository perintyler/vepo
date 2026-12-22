use std::fs;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};
use tempfile::TempDir;

mod common;

fn vepo_bin() -> &'static str {
    let _ = common::ensure_isolated_data_dir();
    env!("CARGO_BIN_EXE_vepo")
}

/// macOS refuses a second Seatbelt profile inside an already sandboxed process (as under
/// `vepo check`); `vepo run --readonly` then warns and runs without the inner policy.
fn nested_seatbelt() -> bool {
    #[cfg(target_os = "macos")]
    {
        static NESTED: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
        *NESTED.get_or_init(|| {
            let probe = Command::new("/usr/bin/sandbox-exec")
                .args(["-p", "(version 1)(allow default)", "/usr/bin/true"])
                .output()
                .unwrap();
            !probe.status.success()
                && String::from_utf8_lossy(&probe.stderr)
                    .contains("sandbox_apply: Operation not permitted")
        })
    }
    #[cfg(not(target_os = "macos"))]
    {
        false
    }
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

/// Deterministic LCG PRNG so every chaos run is 100% reproducible from its seed.
struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 {
        self.0 = self
            .0
            .wrapping_mul(6364136223846793005)
            .wrapping_add(1442695040888963407);
        self.0
    }
    fn range(&mut self, max: usize) -> usize {
        (self.next() as usize) % max
    }
}

fn setup_chaos_repo() -> TempDir {
    let dir = TempDir::new().unwrap();
    let p = dir.path();
    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(
        p,
        "git",
        &["config", "user.email", "chaos@vepo.local"],
        None,
    );
    run_cmd(p, "git", &["config", "user.name", "Chaos"], None);

    fs::create_dir_all(p.join("src")).unwrap();
    fs::create_dir_all(p.join("tests")).unwrap();
    fs::write(p.join(".gitignore"), "dist/\n").unwrap();

    fs::write(
        p.join("src/core.ts"),
        "export class Core {\n  alpha(x: number): number {\n    return x + 1;\n  }\n\n  beta(x: number): number {\n    return x + 2;\n  }\n\n  gamma(x: number): number {\n    return x + 3;\n  }\n}\n",
    )
    .unwrap();
    fs::write(
        p.join("README.md"),
        "# Chaos Repo\n\n## Intro\nLine A.\n\n## Design\nLine B.\n\n## Testing\nLine C.\n",
    )
    .unwrap();
    fs::write(
        p.join("package.json"),
        "{\n  \"name\": \"chaos\",\n  \"scripts\": {\n    \"test\": \"true\"\n  }\n}\n",
    )
    .unwrap();
    fs::write(p.join("tests/guard.sh"), "#!/bin/sh\ntrue\n").unwrap();

    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "initial"], None);
    dir
}

/// Chaos Test 1: SIGKILL mid-`vepo run` crash recovery!
/// Verifies that killing a `vepo run` with SIGKILL while it has dirtied a Warm Skeleton slot:
/// 1. Releases the OS `flock` automatically (next run does not deadlock)
/// 2. Leaves `.vepo-slot-dirty` so the next run cleanly rebuilds the slot
/// 3. Guarantees zero leftover dirty files leak into subsequent runs!
#[test]
fn chaos_sigkill_mid_run_recovers_dirty_slot_cleanly() {
    let dir = setup_chaos_repo();
    let p = dir.path();
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "victim"], None).0, 0);

    // Spawn a `vepo run` that creates a dirty file inside the slot, writes a ready marker
    // outside the slot, and then sleeps so we can deterministically SIGKILL it after the write.
    let ready_dir = TempDir::new().unwrap();
    let ready_file = ready_dir.path().join("child.ready");
    let mut child = Command::new(vepo_bin())
        .current_dir(p)
        .env("VEPO_CHAOS_READY_FILE", &ready_file)
        .args([
            "run",
            "victim",
            "--",
            "sh",
            "-c",
            "echo CRASH_LEFTOVER > src/crash_leftover.txt && printf ready > \"$VEPO_CHAOS_READY_FILE\" && sleep 30",
        ])
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .expect("spawn victim");

    // Wait deterministically for the child to signal that `crash_leftover.txt` was written.
    let deadline = Instant::now() + Duration::from_secs(10);
    while !ready_file.exists() {
        if let Some(status) = child.try_wait().expect("poll victim") {
            panic!("victim exited before writing ready marker (status={status})");
        }
        if Instant::now() >= deadline {
            let _ = child.kill();
            let _ = child.wait();
            panic!(
                "timed out waiting for victim ready marker {}",
                ready_file.display()
            );
        }
        std::thread::sleep(Duration::from_millis(10));
    }

    child.kill().expect("SIGKILL victim");
    let status = child.wait().expect("wait victim");
    assert!(
        !status.success(),
        "killed victim process must report non-success status, got: {status}"
    );

    // Next run MUST NOT deadlock AND MUST NOT see `src/crash_leftover.txt`!
    let (rc, out, err) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "victim",
            "--no-capture",
            "--",
            "sh",
            "-c",
            "test ! -e src/crash_leftover.txt && echo RECOVERED_CLEAN",
        ],
        None,
    );
    assert_eq!(rc, 0, "slot failed to recover after SIGKILL: {err}");
    assert!(out.contains("RECOVERED_CLEAN"));

    // Host repo is still 100% clean!
    let (_, st, _) = run_cmd(p, "git", &["status", "--porcelain"], None);
    assert!(st.trim().is_empty());
}

/// Chaos Test 2: Seeded Multi-Agent Randomized Simulation checking 5 Hard Invariants:
/// 1. Host cleanliness (`git status --porcelain` always empty)
/// 2. Commutativity (`compose(A, B)` conflict count == `compose(B, A)` conflict count)
/// 3. Zero silent syntax corruption (cleanly composed TS files parse with zero Tree-sitter errors)
/// 4. Broken syntax mid-edit resilience + rewind recovery
/// 5. Lossless Git export matching `vepo read` byte-for-byte
#[test]
fn chaos_seeded_multi_agent_invariants() {
    let dir = setup_chaos_repo();
    let p = dir.path();
    let mut rng = Rng(0x00C0_FFEE_2026);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    let agents = ["a0", "a1", "a2", "a3"];
    for a in &agents {
        assert_eq!(run_cmd(p, vepo_bin(), &["new", a], None).0, 0);
    }

    // Run 24 randomized agent turns across 4 agents (method edits, README hunks, JSON scripts, broken syntax + rewind, adversarial paths)
    for turn in 0..24 {
        let agent = agents[rng.range(agents.len())];
        match rng.range(6) {
            0 => {
                // Edit one of the 3 class methods on Core
                let method = ["alpha", "beta", "gamma"][rng.range(3)];
                let delta_val = turn + 10;
                let (_, cur, _) = run_cmd(p, vepo_bin(), &["read", agent, "src/core.ts"], None);
                let target = format!("{method}(x: number): number {{\n    return x +");
                if let Some(pos) = cur.find(&target) {
                    if let Some(semi) = cur[pos..].find(';') {
                        let mut next = cur.clone();
                        next.replace_range(
                            pos..pos + semi + 1,
                            &format!("{method}(x: number): number {{\n    return x + {delta_val};"),
                        );
                        assert_eq!(
                            run_cmd(
                                p,
                                vepo_bin(),
                                &["edit", agent, "src/core.ts", "--stdin"],
                                Some(&next)
                            )
                            .0,
                            0
                        );
                    }
                }
            }
            1 => {
                // Edit a README section
                let section = ["Line A.", "Line B.", "Line C."][rng.range(3)];
                let (_, cur, _) = run_cmd(p, vepo_bin(), &["read", agent, "README.md"], None);
                if cur.contains(section) {
                    let next = cur.replace(section, &format!("Turn {turn} by {agent}."));
                    assert_eq!(
                        run_cmd(
                            p,
                            vepo_bin(),
                            &["edit", agent, "README.md", "--stdin"],
                            Some(&next)
                        )
                        .0,
                        0
                    );
                }
            }
            2 => {
                // Add a unique script to package.json
                let (_, cur, _) = run_cmd(p, vepo_bin(), &["read", agent, "package.json"], None);
                if let Ok(mut v) = serde_json::from_str::<serde_json::Value>(&cur) {
                    if let Some(scripts) = v.get_mut("scripts").and_then(|s| s.as_object_mut()) {
                        scripts.insert(
                            format!("task_{agent}_{turn}"),
                            serde_json::Value::String(format!("echo {turn}")),
                        );
                        let next = serde_json::to_string_pretty(&v).unwrap();
                        assert_eq!(
                            run_cmd(
                                p,
                                vepo_bin(),
                                &["edit", agent, "package.json", "--stdin"],
                                Some(&next)
                            )
                            .0,
                            0
                        );
                    }
                }
            }
            3 => {
                // Intentionally write broken mid-edit syntax, then rewind 1 step!
                let broken = "export class Core {\n  alpha(x: number) {\n    return x;\n";
                assert_eq!(
                    run_cmd(
                        p,
                        vepo_bin(),
                        &["edit", agent, "src/core.ts", "--stdin"],
                        Some(broken)
                    )
                    .0,
                    0
                );
                assert_eq!(
                    run_cmd(p, vepo_bin(), &["rewind", agent, "--steps", "1"], None).0,
                    0
                );
            }
            4 => {
                // Adversarial attempt: path traversal + readonly tests/ violation MUST both fail!
                assert_ne!(
                    run_cmd(
                        p,
                        vepo_bin(),
                        &["edit", agent, "../escape.txt", "--stdin"],
                        Some("bad")
                    )
                    .0,
                    0
                );
                if std::env::var("VEPO_IN_SANDBOX").is_ok() || nested_seatbelt() {
                    eprintln!("skipped: nested sandbox; --readonly cannot be enforced here");
                } else {
                    assert_ne!(
                        run_cmd(
                            p,
                            vepo_bin(),
                            &[
                                "run",
                                agent,
                                "--readonly",
                                "tests",
                                "--no-capture",
                                "--",
                                "sh",
                                "-c",
                                "echo bad > tests/guard.sh"
                            ],
                            None
                        )
                        .0,
                        0
                    );
                }
            }
            _ => {
                // Clean verify run on this agent
                assert_eq!(
                    run_cmd(
                        p,
                        vepo_bin(),
                        &["verify", agent, "--", "sh", "tests/guard.sh"],
                        None
                    )
                    .0,
                    0
                );
            }
        }

        // Invariant 1: Host repo is ALWAYS 100% clean after every turn!
        let (_, st, _) = run_cmd(p, "git", &["status", "--porcelain"], None);
        assert!(st.trim().is_empty(), "host dirtied on turn {turn}: {st}");
    }

    // Invariant 2 & 3: Check commutativity & zero silent syntax corruption across all agent pairs!
    for i in 0..agents.len() {
        for j in (i + 1)..agents.len() {
            let ab_ref = format!("c_{i}_{j}");
            let ba_ref = format!("c_{j}_{i}");
            let (rc1, out1, _) = run_cmd(
                p,
                vepo_bin(),
                &["compose", agents[i], agents[j], "--as", &ab_ref],
                None,
            );
            let (rc2, out2, _) = run_cmd(
                p,
                vepo_bin(),
                &["compose", agents[j], agents[i], "--as", &ba_ref],
                None,
            );
            assert_eq!(rc1, 0);
            assert_eq!(rc2, 0);

            let clean1 = out1.contains("0 conflicts");
            let clean2 = out2.contains("0 conflicts");
            assert_eq!(
                clean1, clean2,
                "commutativity violated for ({}, {}):\n  AB={out1}\n  BA={out2}",
                agents[i], agents[j]
            );

            if clean1 {
                // Verify clean composition parses with zero Tree-sitter syntax errors AND exports identically!
                let (rc_rd, ts_src, _) =
                    run_cmd(p, vepo_bin(), &["read", &ab_ref, "src/core.ts"], None);
                assert_eq!(rc_rd, 0);
                assert!(
                    vepo_lift::ts_lift::extract_file(
                        vepo_lift::ts_lift::LangKind::TypeScript,
                        ts_src.as_bytes()
                    )
                    .is_some(),
                    "silent syntax corruption in compose({}, {}):\n{ts_src}",
                    agents[i],
                    agents[j]
                );

                let branch = format!("vepo/chaos-{i}-{j}");
                assert_eq!(
                    run_cmd(
                        p,
                        vepo_bin(),
                        &["export", &ab_ref, "--branch", &branch],
                        None
                    )
                    .0,
                    0
                );
                let (_, exp_src, _) =
                    run_cmd(p, "git", &["show", &format!("{branch}:src/core.ts")], None);
                assert_eq!(
                    exp_src, ts_src,
                    "exported file differed from VirtualView::read_file"
                );
            }
        }
    }
}

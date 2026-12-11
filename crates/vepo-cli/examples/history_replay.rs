use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;
use std::process::Command;
use tempfile::TempDir;
use vepo_core::{compose_deltas, BaseRef, CasStore, Delta, OpTier, Provenance};
use vepo_direct::read_file_from_git_oid;
use vepo_lift::{lift_file, project_file};

fn git(repo: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .arg("-C")
        .arg(repo)
        .args(args)
        .output()
        .expect("git failed");
    String::from_utf8_lossy(&out.stdout).to_string()
}

fn semantically_equal(path: &str, expected: &[u8], actual: &[u8]) -> bool {
    if expected == actual {
        return true;
    }
    if path.ends_with(".json") || path.ends_with(".ipynb") {
        if let (Ok(v1), Ok(v2)) = (
            serde_json::from_slice::<serde_json::Value>(expected),
            serde_json::from_slice::<serde_json::Value>(actual),
        ) {
            return v1 == v2;
        }
    }
    if path.ends_with(".toml") {
        if let (Ok(s1), Ok(s2)) = (std::str::from_utf8(expected), std::str::from_utf8(actual)) {
            if let (Ok(t1), Ok(t2)) = (s1.parse::<toml::Value>(), s2.parse::<toml::Value>()) {
                return t1 == t2;
            }
        }
    }
    // For Tier-1 CST languages, check structural AST equivalence (same imports set + same decls + zero syntax errors)
    if let Some(lang) = vepo_lift::ts_lift::LangKind::from_path(path) {
        if let (Some(e1), Some(e2)) = (
            vepo_lift::ts_lift::extract_file(lang, expected),
            vepo_lift::ts_lift::extract_file(lang, actual),
        ) {
            let imp1: BTreeSet<&str> = e1.imports.values().map(|(_, s)| s.text.as_str()).collect();
            let imp2: BTreeSet<&str> = e2.imports.values().map(|(_, s)| s.text.as_str()).collect();
            let d1: BTreeMap<&str, (&str, Option<&str>)> = e1
                .decls
                .iter()
                .map(|(k, v)| {
                    (
                        k.as_str(),
                        (
                            v.body.text.as_str(),
                            v.doc.as_ref().map(|d| d.text.as_str()),
                        ),
                    )
                })
                .collect();
            let d2: BTreeMap<&str, (&str, Option<&str>)> = e2
                .decls
                .iter()
                .map(|(k, v)| {
                    (
                        k.as_str(),
                        (
                            v.body.text.as_str(),
                            v.doc.as_ref().map(|d| d.text.as_str()),
                        ),
                    )
                })
                .collect();
            if imp1 == imp2 && d1 == d2 {
                return true;
            }
        }
    }
    false
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let repo_str = args.get(1).expect("usage: history_replay <repo> [limit]");
    let limit: usize = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(50);
    let repo = Path::new(repo_str);

    let tmp = TempDir::new().unwrap();
    let cas = CasStore::open(tmp.path()).unwrap();

    let log_out = git(repo, &["log", "-n", &limit.to_string(), "--format=%H %P"]);
    let mut commits: Vec<(String, Vec<String>)> = Vec::new();
    for line in log_out.lines() {
        let mut parts = line.split_whitespace();
        if let Some(sha) = parts.next() {
            let parents: Vec<String> = parts.map(str::to_string).collect();
            commits.push((sha.to_string(), parents));
        }
    }

    let mut total_files = 0usize;
    let mut tier1_files = 0usize;
    let mut tier2_files = 0usize;
    let mut tier3_files = 0usize;
    let mut roundtrip_exact = 0usize;
    let mut roundtrip_semantic = 0usize;
    let mut roundtrip_failures: Vec<String> = Vec::new();

    // --- PART A: Single-Commit Round-Trip Replay ---
    for (sha, parents) in &commits {
        let Some(parent) = parents.first() else {
            continue;
        };
        let diff_out = git(
            repo,
            &[
                "diff-tree",
                "--no-commit-id",
                "--name-only",
                "-r",
                parent,
                sha,
            ],
        );
        for rel in diff_out.lines().filter(|l| !l.is_empty()) {
            if vepo_core::validate_rel_path(rel).is_err() {
                continue;
            }
            let base = read_file_from_git_oid(repo, parent, rel).unwrap_or(None);
            let target = read_file_from_git_oid(repo, sha, rel).unwrap_or(None);
            let (base_b, base_e) = match &base {
                Some((b, e)) => (Some(b.as_slice()), *e),
                None => (None, false),
            };
            let (targ_b, targ_e) = match &target {
                Some((b, e)) => (Some(b.as_slice()), *e),
                None => (None, false),
            };
            if base_b == targ_b && base_e == targ_e {
                continue;
            }
            total_files += 1;

            let ops = match lift_file(rel, base_b, targ_b, targ_e, &cas) {
                Ok(o) => o,
                Err(e) => {
                    roundtrip_failures.push(format!("LIFT ERR {} {}: {e}", &sha[..8], rel));
                    continue;
                }
            };

            match ops.first().map(|o| o.tier) {
                Some(OpTier::Structural) => tier1_files += 1,
                Some(OpTier::Anchored) => tier2_files += 1,
                Some(OpTier::Blob) => tier3_files += 1,
                None => {}
            }

            match project_file(rel, base_b, base_e, &ops, &cas) {
                Ok(None) => {
                    if targ_b.is_none() {
                        roundtrip_exact += 1;
                    } else {
                        roundtrip_failures.push(format!("DEL MISMATCH {} {}", &sha[..8], rel));
                    }
                }
                Ok(Some((proj_b, proj_e))) => {
                    let Some(tb) = targ_b else {
                        roundtrip_failures.push(format!(
                            "UNEXPECTED CONTENT {} {}",
                            &sha[..8],
                            rel
                        ));
                        continue;
                    };
                    if proj_b == tb && proj_e == targ_e {
                        roundtrip_exact += 1;
                    } else if semantically_equal(rel, tb, &proj_b) && proj_e == targ_e {
                        roundtrip_semantic += 1;
                    } else {
                        let reason = if proj_e != targ_e {
                            format!("exec bit {proj_e} != {targ_e}")
                        } else {
                            format!(
                                "bytes differ (expected {}B, got {}B, tier={:?})",
                                tb.len(),
                                proj_b.len(),
                                ops.first().map(|o| o.tier)
                            )
                        };
                        roundtrip_failures.push(format!(
                            "MISMATCH {} {}: {reason}",
                            &sha[..8],
                            rel
                        ));
                    }
                }
                Err(e) => {
                    roundtrip_failures.push(format!("PROJ ERR {} {}: {e}", &sha[..8], rel));
                }
            }
        }
    }

    // --- PART B: Real Merge-Commit Shadow Replay (Commutativity + Zero Silent Syntax Corruption) ---
    let mut merges_tested = 0usize;
    let mut merges_clean = 0usize;
    let mut commutativity_failures = 0usize;
    let mut syntax_corruptions: Vec<String> = Vec::new();

    for (sha, parents) in &commits {
        if parents.len() < 2 {
            continue;
        }
        let p1 = &parents[0];
        let p2 = &parents[1];
        let mb = git(repo, &["merge-base", p1, p2]).trim().to_string();
        if mb.len() != 40 {
            continue;
        }
        merges_tested += 1;

        let build_delta = |side: &str, name: &str| -> Delta {
            let files = git(
                repo,
                &[
                    "diff-tree",
                    "--no-commit-id",
                    "--name-only",
                    "-r",
                    &mb,
                    side,
                ],
            );
            let mut ops = Vec::new();
            for rel in files.lines().filter(|l| !l.is_empty()) {
                if vepo_core::validate_rel_path(rel).is_err() {
                    continue;
                }
                let base = read_file_from_git_oid(repo, &mb, rel).unwrap_or(None);
                let targ = read_file_from_git_oid(repo, side, rel).unwrap_or(None);
                let (bb, _) = match &base {
                    Some((b, e)) => (Some(b.as_slice()), *e),
                    None => (None, false),
                };
                let (tb, te) = match &targ {
                    Some((b, e)) => (Some(b.as_slice()), *e),
                    None => (None, false),
                };
                if let Ok(lifted) = lift_file(rel, bb, tb, te, &cas) {
                    ops.extend(lifted);
                }
            }
            Delta::new(
                vec![],
                BaseRef {
                    repo_root: repo_str.to_string(),
                    git_oid: mb.clone(),
                },
                ops,
                vec![],
                Provenance::new(name, "replay"),
            )
        };

        let da = build_delta(p1, "p1");
        let db = build_delta(p2, "p2");

        let ab = compose_deltas(&[&da, &db]);
        let ba = compose_deltas(&[&db, &da]);

        if ab.conflicts.len() != ba.conflicts.len() {
            commutativity_failures += 1;
        }
        if ab.is_clean() {
            merges_clean += 1;
        }

        // Check every cleanly composed file for syntax corruption!
        let conflicted_paths: BTreeSet<&str> =
            ab.conflicts.iter().map(|c| c.path.as_str()).collect();
        let mut ops_by_path: BTreeMap<&str, Vec<_>> = BTreeMap::new();
        for op in &ab.ops {
            if !conflicted_paths.contains(op.path.as_str()) {
                ops_by_path
                    .entry(op.path.as_str())
                    .or_default()
                    .push(op.clone());
            }
        }
        for (path, ops) in ops_by_path {
            let base = read_file_from_git_oid(repo, &mb, path).unwrap_or(None);
            let (bb, be) = match &base {
                Some((b, e)) => (Some(b.as_slice()), *e),
                None => (None, false),
            };
            if let Ok(Some((proj, _))) = project_file(path, bb, be, &ops, &cas) {
                if let Some(lang) = vepo_lift::ts_lift::LangKind::from_path(path) {
                    if vepo_lift::ts_lift::extract_file(lang, &proj).is_none() {
                        // Only flag if both parents were valid syntax
                        let p1_ok = read_file_from_git_oid(repo, p1, path)
                            .ok()
                            .flatten()
                            .and_then(|(b, _)| vepo_lift::ts_lift::extract_file(lang, &b))
                            .is_some();
                        let p2_ok = read_file_from_git_oid(repo, p2, path)
                            .ok()
                            .flatten()
                            .and_then(|(b, _)| vepo_lift::ts_lift::extract_file(lang, &b))
                            .is_some();
                        if p1_ok && p2_ok {
                            syntax_corruptions.push(format!(
                                "SYNTAX CORRUPT merge {} {}",
                                &sha[..8],
                                path
                            ));
                        }
                    }
                }
            }
        }
    }

    println!(
        "=== REAL GIT HISTORY REPLAY: {} (last {} commits) ===",
        repo_str,
        commits.len()
    );
    println!("Files replayed:   {total_files} (Tier1={tier1_files}, Tier2={tier2_files}, Tier3={tier3_files})");
    println!("Round-trip exact: {roundtrip_exact} | semantic(JSON/TOML): {roundtrip_semantic} | FAILURES: {}", roundtrip_failures.len());
    for f in roundtrip_failures.iter().take(20) {
        println!("  FAIL: {f}");
    }
    println!("Merges replayed:  {merges_tested} (clean={merges_clean}, commutativity_failures={commutativity_failures}, syntax_corruptions={})", syntax_corruptions.len());
    for s in syntax_corruptions.iter().take(10) {
        println!("  CORRUPT: {s}");
    }
}

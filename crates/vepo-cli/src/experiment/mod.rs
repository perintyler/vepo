//! Bounded, observational checks over one snapshot of independent changes.
mod consistency;
mod edges;
mod plan;
mod probe;
pub(crate) mod queue;
mod race;
mod resume;
mod runner;
pub(crate) use runner::classify;
mod search;

use anyhow::{ensure, Result};
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use vepo_core::{Delta, Provenance, VepoConfig, VepoStore};

#[derive(clap::Args)]
pub struct Args {
    /// One to 32 distinct revisions on one Git base, in mask bit order.
    #[arg(required = true)]
    deltas: Vec<String>,
    /// Maximum subsets, including base and full set. Probes are additional.
    #[arg(long, default_value_t = 64, value_parser = clap::value_parser!(u16).range(2..=256))]
    budget: u16,
    /// Concurrent private checkouts.
    #[arg(long, default_value_t = 2, value_parser = clap::value_parser!(u8).range(1..=8))]
    jobs: u8,
    /// Executable called once per candidate per case with the input as one argument.
    #[arg(long, requires = "cases")]
    probe: Option<String>,
    /// JSON array of {input, expected?} strings. Expected matches stdout exactly.
    #[arg(long, requires = "probe")]
    cases: Option<PathBuf>,
    /// Adaptively certify inclusion-minimal failing combinations (up to 16 changes).
    #[arg(long, conflicts_with_all=["masks","probe"])]
    search: bool,
    /// Exact comma-separated subset masks to evaluate, in input bit order.
    #[arg(long, value_delimiter = ',', conflicts_with = "probe")]
    masks: Vec<u64>,
    /// Caller-supplied fingerprint of external inputs, toolchain and services.
    #[arg(long, conflicts_with = "probe")]
    context: Option<String>,
    /// Trusted prior JSON report. Requires --context and an unchanged local environment.
    #[arg(long, requires = "context")]
    resume: Option<PathBuf>,
    /// Complete alternative Delta to screen and replay after a reproduced failure.
    #[arg(long = "repair", requires = "search")]
    repairs: Vec<String>,
    /// Trusted check. Exit 0 for pass, 1 for assertion failure, other for unknown.
    #[arg(last = true, required = true)]
    command: Vec<String>,
}

pub fn run(root: &Path, args: Args) -> Result<()> {
    ensure!(
        !args.command[0].is_empty() && args.probe.as_deref() != Some(""),
        "empty executable"
    );
    let cfg = VepoConfig::load(root);
    vepo_project::require_private_backend(&cfg.backend)?;
    let store = VepoStore::open(root)?;
    let names: Vec<_> = args
        .deltas
        .iter()
        .chain(&args.repairs)
        .map(String::as_str)
        .collect();
    let n = args.deltas.len();
    ensure!(!args.search || n <= 16, "search supports at most 16 Deltas");
    ensure!(
        args.repairs.len() <= 32,
        "expected at most 32 repair alternatives"
    );
    ensure!(
        args.context.as_ref().is_none_or(|s| !s.trim().is_empty()),
        "empty context"
    );

    ensure!((1..=32).contains(&n), "expected 1 to 32 Deltas");
    let (inputs, pins) = store.retain_inputs(&names)?;
    let base = &inputs[0].base.git_oid;
    let mut sources = Vec::new();
    for (i, d) in inputs.iter().enumerate() {
        ensure!(
            d.base.git_oid == *base && !d.has_conflicts(),
            "expected resolved Deltas on one Git base"
        );
        ensure!(
            !inputs[..i].iter().any(|other| other.id == d.id),
            "duplicate Delta revision"
        );
        if names[i].len() == 64 && names[i].bytes().all(|b| b.is_ascii_hexdigit()) {
            ensure!(
                names[i].eq_ignore_ascii_case(&d.id.0),
                "revision shadowed by a ref"
            );
        }
        if i < n {
            sources.push(json!({"name":names[i],"id":d.id.0,"mask":1u64 << i}));
        }
    }
    let (inputs, repairs) = inputs.split_at(n);
    let cases = args
        .cases
        .as_deref()
        .map(probe::load)
        .transpose()?
        .unwrap_or_default();
    let budget = usize::from(args.budget);
    let space = 1u64 << n;
    let fixed = if args.search {
        vec![]
    } else if args.masks.is_empty() {
        plan::plan(n, budget)
    } else {
        ensure!(args.masks.len() <= budget, "explicit masks exceed budget");
        for (i, &mask) in args.masks.iter().enumerate() {
            ensure!(
                mask < space && !args.masks[..i].contains(&mask),
                "invalid or duplicate subset mask {mask}"
            );
        }
        args.masks.clone()
    };
    if !cases.is_empty() {
        ensure!(
            (0..n).all(|i| fixed.contains(&(1 << i))),
            "increase --budget to include every singleton"
        );
    }
    let sources = Value::Array(sources);
    let fingerprint = || {
        args.context
            .as_deref()
            .map(|context| resume::identity(root, &cfg, base, &sources, &args.command, context))
            .transpose()
    };
    let key = fingerprint()?;
    let mut rows = match (&args.resume, &key) {
        (Some(path), Some(key)) => resume::load(root, path, key, space)?,
        _ => vec![],
    };
    if !args.search {
        rows.retain(|r| fixed.contains(&r["mask"].as_u64().unwrap()));
    }
    ensure!(rows.len() <= budget, "prior observations exceed budget");
    let reused = rows.len();
    // Reconciliation demotes contradictory checks in place. Keep the raw batch
    // results so subsequent observations cannot revive those contradictions.
    let mut raw_rows = rows.clone();
    let mut probes = Vec::new();
    let mut jobs = 0;
    let mut rounds = 0;
    let mut observations = observe(&rows);
    while rows.len() < budget {
        let masks = if args.search {
            search::next(
                n,
                &observations,
                (budget - rows.len()).min(usize::from(args.jobs)),
            )
        } else {
            fixed
                .iter()
                .copied()
                .filter(|m| !observations.iter().any(|(old, _)| old == m))
                .collect()
        };
        if masks.is_empty() {
            break;
        }
        rounds += 1;
        // Match queue's LCA, rename and namespace semantics. Hold the publication
        // lock until the new immutable candidate has its own read pin.
        let subset = |mask: u64| -> Result<Delta> {
            if mask == 0 {
                let empty = Delta::new(
                    vec![],
                    inputs[0].base.clone(),
                    vec![],
                    vec![],
                    Provenance::new("vepo-experiment", "base"),
                );
                pins.put_candidate(&empty)?;
                return Ok(empty);
            }
            if mask.is_power_of_two() {
                return Ok(inputs[mask.trailing_zeros() as usize].clone());
            }
            let members: Vec<_> = inputs
                .iter()
                .enumerate()
                .filter(|(i, _)| mask & (1 << i) != 0)
                .map(|(_, d)| d.clone())
                .collect();
            let ids: Vec<_> = members.iter().map(|d| d.id.0.as_str()).collect();
            let _publication = store.acquire_pub_lock()?;
            let combined =
                vepo_direct::compose_pinned(root, &store, &members, &ids, None, "vepo-experiment")?;
            pins.keep(&combined)?;
            Ok(combined)
        };
        let candidates: Vec<_> = masks.iter().copied().map(subset).collect();

        // Keep pins on the coordinator until all workers have joined. SQLite
        // connections are thread-local. Sort by plan index, never finish order.
        let mut tasks: Vec<_> = (0..masks.len()).map(|i| (i, None)).collect();
        for case in &cases {
            for (i, mask) in masks.iter().enumerate() {
                if mask.is_power_of_two() {
                    tasks.push((i, Some(case)));
                }
            }
        }
        let workers = usize::from(args.jobs).min(tasks.len());
        jobs = jobs.max(workers);
        // A slow check should not hold up unrelated probes in the same queue.
        use std::sync::atomic::{AtomicUsize, Ordering};
        let next = AtomicUsize::new(0);
        let worker = || -> Result<Vec<(usize, Value)>> {
            let store = VepoStore::open(root)?;
            let mut results = Vec::new();
            loop {
                let idx = next.fetch_add(1, Ordering::Relaxed);
                let Some(&(i, case)) = tasks.get(idx) else {
                    break;
                };
                let candidate = &candidates[i];
                let mask = masks[i];
                let row = match (candidate, case) {
                    (Err(error), _) => {
                        json!({"mask":mask,"check":{"outcome":"inconclusive","reason":error.to_string()}})
                    }
                    (Ok(d), Some(case)) => {
                        let cmd = [args.probe.clone().unwrap(), case.input.clone()];
                        let result = runner::run(root, &store, &cfg, d, &cmd);
                        probe::classify(mask, case, result)
                    }
                    (Ok(d), None) => {
                        let check = if d.has_conflicts() {
                            json!({"outcome":"inconclusive","reason":"composition conflict","count":d.conflicts.len()})
                        } else {
                            runner::run(root, &store, &cfg, d, &args.command)
                        };
                        json!({"mask":mask,"candidate_id":(!d.has_conflicts()).then_some(&d.id.0),"check":check})
                    }
                };
                results.push((idx, row));
            }
            Ok(results)
        };
        let mut results = std::thread::scope(|scope| -> Result<Vec<_>> {
            let threads: Vec<_> = (0..workers).map(|_| scope.spawn(worker)).collect();
            let mut all = Vec::new();
            for thread in threads {
                all.extend(thread.join().expect("experiment worker panicked")?);
            }
            Ok(all)
        })?;
        results.sort_unstable_by_key(|r| r.0);
        let mut batch: Vec<_> = results.into_iter().map(|(_, row)| row).collect();
        probes.extend(batch.split_off(masks.len()));
        raw_rows.extend(batch);
        rows.clone_from(&raw_rows);
        consistency::reconcile(&mut rows, &mut probes);
        observations = observe(&rows);
        if !args.search {
            break;
        }
    }
    if !args.search && reused > 0 {
        rows.sort_by_key(|row| fixed.iter().position(|m| Some(*m) == row["mask"].as_u64()));
        observations = observe(&rows);
    }
    let race = if repairs.is_empty() {
        None
    } else if repair_gate(space - 1, &observations) {
        let mut race = race::run(
            root,
            &cfg,
            &args.command,
            repairs,
            args.jobs.into(),
            &raw_rows,
            &mut rows,
        )?;
        observations = observe(&rows);
        if !repair_gate(space - 1, &observations) {
            race["recommended_id"] = Value::Null;
            race["reason"] = json!("repair evidence contradicted the base or full-set check");
        }
        Some(race)
    } else {
        Some(
            json!({"rows":[],"recommended_id":null,"reason":"requires passing base and failing full set"}),
        )
    };
    // The checks are done. A failure from here on costs only the ability to
    // resume from this report, never the results themselves.
    let mut resume_error = None;
    if let Some(identity) = &key {
        for row in &mut rows {
            row["reused"] = json!(row["reused"] == true);
            row.as_object_mut().expect("experiment row").remove("seal");
            if resume_error.is_none()
                && matches!(row["check"]["outcome"].as_str(), Some("pass" | "fail"))
            {
                match resume::seal(root, &identity.key, row) {
                    Ok(seal) => row["seal"] = json!(seal),
                    Err(error) => {
                        resume_error = Some(format!("cannot seal mask {}: {error:#}", row["mask"]));
                    }
                }
            }
        }
        match fingerprint() {
            Ok(Some(now)) if now.key == identity.key => {}
            Ok(Some(now)) => {
                let detail = identity
                    .diagnostics
                    .as_ref()
                    .and_then(|before| resume::difference(before, now.diagnostics.as_ref()))
                    .map_or(String::new(), |detail| format!(": {detail}"));
                resume_error.get_or_insert(format!(
                    "experiment identity changed during execution{detail}"
                ));
            }
            Ok(None) => unreachable!("identity exists whenever a context is given"),
            Err(error) => {
                resume_error
                    .get_or_insert(format!("cannot recompute experiment identity: {error:#}"));
            }
        }
        if resume_error.is_some() {
            for row in &mut rows {
                row.as_object_mut().expect("experiment row").remove("seal");
            }
        }
    }
    let passing: Vec<_> = observations
        .iter()
        .filter_map(|&(m, v)| (v == Some(true)).then_some(m))
        .collect();
    let analysis = edges::analyze(&observations);
    let mut report = json!({
        "version":1,"base":base,"inputs":sources,"command":args.command,"budget":args.budget,
        "jobs":jobs,"untested_subsets":(1u64<<n)-rows.len() as u64,
        "rows":rows,"dependencies":analysis["dependencies"],"repairs":analysis["repairs"],
        "probe":args.probe,"cases":cases,"probes":probes,
        "disagreements":probe::disagreements(&cases,&probes,&passing)
    });
    if args.search || !args.masks.is_empty() || key.is_some() {
        report["planner"] = json!({"rounds":rounds,"executed":rows.len()-reused,"reused":reused});
    }
    match (&key, &resume_error) {
        (Some(identity), None) => {
            report["resume_key"] = json!(identity.key);
            if let Some(diagnostics) = &identity.diagnostics {
                report["resume_identity"] = diagnostics.clone();
            }
        }
        // No key and no seals: `--resume` refuses this report on three counts.
        (Some(_), Some(error)) => {
            report["resumable"] = json!(false);
            report["resume_error"] = json!(error);
        }
        (None, _) => {}
    }
    if args.search {
        report["diagnosis"] = search::diagnosis(n, &observations);
    }
    if let Some(race) = race {
        report["race"] = race;
    }
    println!("{}", serde_json::to_string_pretty(&report)?);
    if let Some(error) = resume_error {
        eprintln!(
            "warning: this report cannot seed --resume: {error}. The results above were \
             still computed and reported. If the identity changed, rows may have observed \
             different inputs; run again for a resumable report."
        );
    }
    Ok(())
}

fn observe(rows: &[Value]) -> Vec<(u64, Option<bool>)> {
    rows.iter()
        .map(|row| {
            (
                row["mask"].as_u64().expect("validated mask"),
                match row["check"]["outcome"].as_str() {
                    Some("pass") => Some(true),
                    Some("fail") => Some(false),
                    _ => None,
                },
            )
        })
        .collect()
}

fn repair_gate(full: u64, observations: &[(u64, Option<bool>)]) -> bool {
    observations.contains(&(0, Some(true))) && observations.contains(&(full, Some(false)))
}

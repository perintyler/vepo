//! Bounded, observational checks over one snapshot of independent changes.
mod consistency;
mod edges;
mod plan;
mod probe;
mod runner;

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
    let names: Vec<_> = args.deltas.iter().map(String::as_str).collect();
    let n = names.len();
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
        sources.push(json!({"name":names[i],"id":d.id.0,"mask":1u64 << i}));
    }
    let cases = args
        .cases
        .as_deref()
        .map(probe::load)
        .transpose()?
        .unwrap_or_default();
    let masks = plan::plan(n, args.budget.into());
    if !cases.is_empty() {
        ensure!(
            (0..n).all(|i| masks.contains(&(1 << i))),
            "increase --budget to include every singleton"
        );
    }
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
    let jobs = usize::from(args.jobs).min(tasks.len());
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
        let threads: Vec<_> = (0..jobs).map(|_| scope.spawn(worker)).collect();
        let mut all = Vec::new();
        for thread in threads {
            all.extend(thread.join().expect("experiment worker panicked")?);
        }
        Ok(all)
    })?;
    results.sort_unstable_by_key(|r| r.0);
    let mut rows: Vec<_> = results.into_iter().map(|(_, row)| row).collect();
    let mut probes = rows.split_off(masks.len());
    consistency::reconcile(&mut rows, &mut probes);
    let observations: Vec<_> = masks
        .iter()
        .zip(&rows)
        .map(|(&mask, row)| {
            let passed = match row["check"]["outcome"].as_str() {
                Some("pass") => Some(true),
                Some("fail") => Some(false),
                _ => None,
            };
            (mask, passed)
        })
        .collect();
    let passing: Vec<_> = observations
        .iter()
        .filter_map(|&(m, v)| (v == Some(true)).then_some(m))
        .collect();
    let analysis = edges::analyze(&observations);
    let report = json!({
        "version":1,"base":base,"inputs":sources,"command":args.command,"budget":args.budget,
        "jobs":jobs,"untested_subsets":(1u64<<n)-rows.len() as u64,
        "rows":rows,"dependencies":analysis["dependencies"],"repairs":analysis["repairs"],
        "probe":args.probe,"cases":cases,"probes":probes,
        "disagreements":probe::disagreements(&cases,&probes,&passing)
    });
    println!("{}", serde_json::to_string_pretty(&report)?);
    Ok(())
}

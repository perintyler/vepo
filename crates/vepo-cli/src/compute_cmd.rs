//! CLI wiring for `vepo compute` (shared content-addressed computation engine).

use anyhow::{bail, Context, Result};
use clap::{Args, Subcommand};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use vepo_core::{DeltaId, VepoStore};
use vepo_project::compute::{
    BatchReport, CacheStats, ComputeEngine, ComputePlan, StepReport, StepStatus,
};

#[derive(Debug, Args)]
pub struct ComputeArgs {
    #[command(subcommand)]
    pub command: ComputeSubcommand,
}

#[derive(Debug, Subcommand)]
pub enum ComputeSubcommand {
    /// Execute a compute plan on a single immutable Delta
    Run {
        /// Target Delta ref name or immutable Delta ID (or unique prefix)
        delta: String,
        /// Path to the JSON compute plan file
        #[arg(long)]
        plan: PathBuf,
        /// Maximum concurrent worker threads (defaults to 1)
        #[arg(long, default_value_t = 1)]
        jobs: usize,
        /// Emit structured JSON output
        #[arg(long)]
        json: bool,
    },
    /// Execute a compute plan across multiple immutable Deltas with shared caching and CSE
    Batch {
        /// Target Delta ref names or immutable Delta IDs
        #[arg(required = true)]
        deltas: Vec<String>,
        /// Path to the JSON compute plan file
        #[arg(long)]
        plan: PathBuf,
        /// Maximum concurrent worker threads (defaults to available parallelism or 4)
        #[arg(long)]
        jobs: Option<usize>,
        /// Emit structured JSON output
        #[arg(long)]
        json: bool,
    },
    /// Show action cache and content-addressed artifact statistics
    Stats {
        /// Emit structured JSON output
        #[arg(long)]
        json: bool,
    },
    /// Prune least-recently-used compute cache entries and unreferenced artifacts
    Prune {
        /// Target maximum artifact cache size in MiB (defaults to 512 MiB)
        #[arg(long, default_value_t = 512)]
        max_mb: u64,
        /// Emit structured JSON output
        #[arg(long)]
        json: bool,
    },
}

/// Run a `vepo compute` subcommand and return the desired process exit code (`0` on success).
pub fn run(repo_root: &Path, args: ComputeArgs) -> Result<i32> {
    match args.command {
        ComputeSubcommand::Run {
            delta,
            plan,
            jobs,
            json,
        } => run_single(repo_root, &delta, &plan, jobs, json),
        ComputeSubcommand::Batch {
            deltas,
            plan,
            jobs,
            json,
        } => run_batch(repo_root, &deltas, &plan, jobs, json),
        ComputeSubcommand::Stats { json } => run_stats(repo_root, json),
        ComputeSubcommand::Prune { max_mb, json } => run_prune(repo_root, max_mb, json),
    }
}

fn load_plan(repo_root: &Path, plan_path: &Path) -> Result<ComputePlan> {
    let resolved = if plan_path.exists() {
        plan_path.to_path_buf()
    } else {
        let candidate = repo_root.join(plan_path);
        if candidate.exists() {
            candidate
        } else {
            plan_path.to_path_buf()
        }
    };
    let raw = fs::read_to_string(&resolved)
        .with_context(|| format!("failed to read compute plan `{}`", resolved.display()))?;
    let plan = ComputePlan::from_json_str(&raw)
        .with_context(|| format!("failed to parse compute plan `{}`", resolved.display()))?;
    Ok(plan)
}

fn validate_immutable_delta(store: &VepoStore, target: &str) -> Result<DeltaId> {
    let delta = store.resolve(target).with_context(|| {
        format!(
            "failed to resolve immutable delta `{target}` (drafts are not supported; pass a saved Delta ref or ID)"
        )
    })?;
    if !delta.conflicts.is_empty() {
        bail!(
            "delta `{target}` ({}) has {} unresolved conflict(s); resolve conflicts before running compute",
            delta.id.short(),
            delta.conflicts.len()
        );
    }
    Ok(delta.id)
}

fn run_single(
    repo_root: &Path,
    delta: &str,
    plan_path: &Path,
    jobs: usize,
    json: bool,
) -> Result<i32> {
    let store = VepoStore::open(repo_root)?;
    let delta_id = validate_immutable_delta(&store, delta)?;
    let plan = load_plan(repo_root, plan_path)?;
    let engine = ComputeEngine::open(repo_root)?;

    let worker_jobs = jobs.max(1);
    let reports = if worker_jobs == 1 {
        engine.run_plan(&store, &delta_id.0, &plan)?
    } else {
        let batch = engine.run_batch(&store, &[delta_id.0], &plan, worker_jobs)?;
        batch.reports.into_values().next().unwrap_or_default()
    };

    if json {
        println!("{}", serde_json::to_string_pretty(&reports)?);
    } else {
        print_step_table(&reports);
    }

    let first_failure = reports.iter().find_map(|r| {
        if r.exit_code != 0 {
            Some(r.exit_code)
        } else if r.status == StepStatus::SkippedFailedDep {
            Some(1)
        } else {
            None
        }
    });

    Ok(first_failure.unwrap_or(0))
}

fn run_batch(
    repo_root: &Path,
    deltas: &[String],
    plan_path: &Path,
    jobs: Option<usize>,
    json: bool,
) -> Result<i32> {
    let store = VepoStore::open(repo_root)?;
    let mut resolved_targets: Vec<(String, String)> = Vec::with_capacity(deltas.len());
    let mut resolved_ids: Vec<String> = Vec::with_capacity(deltas.len());
    for delta in deltas {
        let delta_id = validate_immutable_delta(&store, delta)?;
        resolved_targets.push((delta.clone(), delta_id.0.clone()));
        resolved_ids.push(delta_id.0);
    }
    let plan = load_plan(repo_root, plan_path)?;
    let engine = ComputeEngine::open(repo_root)?;

    let worker_jobs = jobs
        .unwrap_or_else(|| {
            std::thread::available_parallelism()
                .map(|n| n.get())
                .unwrap_or(4)
        })
        .max(1);

    let mut report = engine.run_batch(&store, &resolved_ids, &plan, worker_jobs)?;
    let mut remapped_reports: BTreeMap<String, Vec<StepReport>> = BTreeMap::new();
    for (label, delta_id) in &resolved_targets {
        if let Some(steps) = report.reports.get(delta_id) {
            remapped_reports.insert(label.clone(), steps.clone());
        }
    }
    report.reports = remapped_reports;

    if json {
        println!("{}", serde_json::to_string_pretty(&report)?);
        // Always exit 0 in JSON mode so callers (e.g. benchmark harnesses) can inspect
        // per-candidate pass/fail verdicts in the structured report.
        Ok(0)
    } else {
        print_batch_summary(&report);
        Ok(if report.failed_count > 0 { 1 } else { 0 })
    }
}

fn run_stats(repo_root: &Path, json: bool) -> Result<i32> {
    let engine = ComputeEngine::open(repo_root)?;
    let stats = engine.stats()?;
    if json {
        println!("{}", serde_json::to_string_pretty(&stats)?);
    } else {
        print_stats(&stats);
    }
    Ok(0)
}

fn run_prune(repo_root: &Path, max_mb: u64, json: bool) -> Result<i32> {
    let engine = ComputeEngine::open(repo_root)?;
    let max_bytes = max_mb.saturating_mul(1024 * 1024);
    let reclaimed_bytes = engine.prune(max_bytes)?;
    if json {
        let out = serde_json::json!({
            "max_bytes": max_bytes,
            "reclaimed_bytes": reclaimed_bytes,
        });
        println!("{}", serde_json::to_string_pretty(&out)?);
    } else {
        println!(
            "Pruned compute cache (target max {max_mb} MiB): reclaimed {reclaimed_bytes} bytes"
        );
    }
    Ok(0)
}

fn status_label(status: StepStatus) -> &'static str {
    match status {
        StepStatus::Executed => "executed",
        StepStatus::CacheHit => "cache_hit",
        StepStatus::InflightCoalesced => "coalesced",
        StepStatus::EarlyCutoff => "early_cutoff",
        StepStatus::SkippedFailedDep => "skipped",
    }
}

fn short_digest(digest: Option<&str>) -> &str {
    match digest {
        Some(d) => &d[..d.len().min(12)],
        None => "-",
    }
}

fn print_step_table(reports: &[StepReport]) {
    println!(
        "{:<24} {:<14} {:>4} {:>11} {:>8} {:<12}",
        "STEP", "STATUS", "EXIT", "DURATION_MS", "CPU_MS", "ARTIFACT"
    );
    for r in reports {
        println!(
            "{:<24} {:<14} {:>4} {:>11} {:>8} {:<12}",
            r.step_name,
            status_label(r.status),
            r.exit_code,
            r.duration_ms,
            r.cpu_ms,
            short_digest(r.artifact_digest.as_deref()),
        );
    }
}

fn print_batch_summary(report: &BatchReport) {
    for (delta, steps) in &report.reports {
        println!("Delta: {delta}");
        print_step_table(steps);
        println!();
    }
    println!(
        "Summary: executed={} cache_hits={} inflight_coalesced={} early_cutoffs={} failed={} wall_ms={} total_cpu_ms={}",
        report.executed_count,
        report.cache_hit_count,
        report.coalesced_count,
        report.early_cutoff_count,
        report.failed_count,
        report.total_wall_ms,
        report.total_cpu_ms,
    );
}

fn print_stats(stats: &CacheStats) {
    println!("Compute cache statistics:");
    println!("  actions:        {}", stats.action_count);
    println!("  total_hits:     {}", stats.total_hits);
    println!("  artifacts:      {}", stats.artifact_count);
    println!("  artifact_bytes: {}", stats.artifact_bytes);
    println!("  db_bytes:       {}", stats.db_bytes);
}

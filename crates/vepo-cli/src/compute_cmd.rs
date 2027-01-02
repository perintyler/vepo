//! CLI wiring for `vepo compute` (shared content-addressed computation engine).

use super::live;
use anyhow::{Context, Result};
use clap::{Args, Subcommand};
use std::fs;
use std::path::{Path, PathBuf};
use vepo_core::VepoStore;
use vepo_project::compute::engine::PinnedBatch;
use vepo_project::compute::{
    BatchReport, CacheStats, ComputeEngine, ComputeError, ComputePlan, StepReport, StepStatus,
};

#[derive(Debug, Args)]
pub struct ComputeArgs {
    #[command(subcommand)]
    pub command: ComputeSubcommand,
}

#[derive(Debug, Args)]
pub struct ExecutionArgs {
    /// Require private Linux FUSE views with no checkout fallback.
    /// Reuse requires a deterministic step with env.VEPO_FROZEN_HOST_ID
    /// set to the SHA-256 of its immutable execution image.
    #[arg(long = "virtual")]
    virtual_run: bool,
    /// Populate each native workspace with only the step's selected inputs
    /// and upstream artifacts. This does not sandbox the command.
    #[arg(long, conflicts_with = "virtual_run")]
    selected_inputs: bool,
}

#[derive(Debug, Args)]
pub struct BatchExecutionArgs {
    /// Resolve every target as a named choice in this retained group, without promotion.
    #[arg(long, value_name = "FULL_GROUP_ID")]
    variant_group: Option<String>,
    /// Run every choice in the retained group. Omit positional names.
    #[arg(long, requires = "variant_group", conflicts_with = "deltas")]
    all_choices: bool,
    #[command(flatten)]
    execution: ExecutionArgs,
    /// Reuse a cacheable step's successful results only within this batch.
    /// Repeat for multiple steps. Skips persistent action records for these
    /// steps, but artifacts may persist. Observed inputs are unsupported.
    #[arg(long, value_name = "STEP", num_args = 1)]
    batch_only: Vec<String>,
    /// Apply --batch-only to every cacheable step. Noncacheable steps still run independently.
    #[arg(long, conflicts_with = "batch_only")]
    batch_only_all: bool,
    /// Run STEP using a verified stable copy of the standalone ./NAME
    /// executable from its sole dependency. Requires macOS Seatbelt.
    /// Repeat for multiple steps.
    #[arg(long, value_name = "STEP", num_args = 1)]
    warm_program: Vec<String>,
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
        #[command(flatten)]
        execution: ExecutionArgs,
        /// Maximum concurrent worker threads (defaults to 1)
        #[arg(long, default_value_t = 1)]
        jobs: usize,
        /// Emit structured JSON output
        #[arg(long)]
        json: bool,
    },
    /// Execute a compute plan across multiple immutable Deltas with shared caching and CSE
    Batch {
        /// Delta refs or IDs, or explicit retained choice names with --variant-group.
        #[arg(required_unless_present = "all_choices")]
        deltas: Vec<String>,
        /// Path to the JSON compute plan file
        #[arg(long)]
        plan: PathBuf,
        #[command(flatten)]
        execution: BatchExecutionArgs,
        /// Maximum concurrent worker threads (defaults to available parallelism or 4)
        #[arg(long)]
        jobs: Option<usize>,
        /// Emit structured JSON output
        #[arg(long)]
        json: bool,
        /// Flush one JSON line per finished step, then a complete batch.
        /// Check batch.failed_count even on exit 0. A missing complete
        /// event means the stream is incomplete.
        #[arg(long, conflicts_with = "json")]
        jsonl: bool,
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
            execution,
            jobs,
            json,
        } => run_single(repo_root, &delta, &plan, jobs, json, &execution),
        ComputeSubcommand::Batch {
            deltas,
            plan,
            execution,
            jobs,
            json,
            jsonl,
        } => run_batch(repo_root, &deltas, &plan, jobs, json, jsonl, execution),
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
    let plan_json = fs::read_to_string(&resolved)
        .with_context(|| format!("failed to read compute plan `{}`", resolved.display()))?;
    let plan = ComputePlan::from_json_str(&plan_json)
        .with_context(|| format!("failed to parse compute plan `{}`", resolved.display()))?;
    Ok(plan)
}

fn open_engine(repo_root: &Path, execution: &ExecutionArgs) -> Result<ComputeEngine> {
    Ok(if execution.virtual_run {
        ComputeEngine::open_virtual(repo_root)?
    } else if execution.selected_inputs {
        ComputeEngine::open_selected(repo_root)?
    } else {
        ComputeEngine::open(repo_root)?
    })
}

fn run_single(
    repo_root: &Path,
    delta: &str,
    plan_path: &Path,
    jobs: usize,
    json: bool,
    execution: &ExecutionArgs,
) -> Result<i32> {
    let store = VepoStore::open(repo_root)?;
    let inputs = PinnedBatch::resolve(&store, &[delta.to_owned()])
        .with_context(|| format!("failed to resolve immutable delta `{delta}`"))?;
    let plan = load_plan(repo_root, plan_path)?;
    let engine = open_engine(repo_root, execution)?;
    let batch = engine.run_pinned(&inputs, &plan, jobs)?;
    let reports = batch
        .reports
        .into_values()
        .next()
        .context("missing compute report")?;
    print_single(&reports, json, execution.virtual_run)
}

pub(super) fn run_diagnostic_plan(
    repo_root: &Path,
    target: &str,
    plan_path: &Path,
    cfg: &vepo_core::VepoConfig,
) -> Result<()> {
    let mut plan = load_plan(repo_root, plan_path)?;
    let store = VepoStore::open(repo_root)?;
    let admit = || vepo_project::pnpm::admit_diagnostic_plan(repo_root, target, cfg);
    let readonly = admit()?;
    for step in &mut plan.steps {
        step.readonly_paths.extend_from_slice(&readonly);
    }
    let engine = ComputeEngine::open_virtual(repo_root)?;
    let reports =
        engine.run_plan_with_cancel(&store, target, &plan, Some(live::cancellation()?))?;

    // A writer may have acquired the name or moved it during execution.
    admit()?;
    let selected = reports.first().context("missing compute report")?;
    anyhow::ensure!(
        store.resolve(target)?.id.as_str() == selected.delta_id,
        "stale virtual result: selected revision changed"
    );
    live::finish(0)?;
    live::finish(print_single(&reports, false, true)?)
}

fn print_single(reports: &[StepReport], json: bool, virtual_run: bool) -> Result<i32> {
    if json {
        println!("{}", serde_json::to_string_pretty(reports)?);
    } else if virtual_run {
        // A failed report can mean stderr itself is full or closed. Do not
        // recurse through main's error printer on that same pipe.
        print_virtual(reports)
            .map_err(|_| super::CliExit::new(1, vepo_core::events::Outcome::Io))?;
    } else {
        print_step_table(reports);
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

#[cfg(unix)]
fn print_virtual(reports: &[StepReport]) -> Result<()> {
    use std::{fs::File, io, os::fd::AsFd};
    let mut out = File::from(io::stdout().as_fd().try_clone_to_owned()?);
    let mut err = File::from(io::stderr().as_fd().try_clone_to_owned()?);
    let mut log = |msg: &str| live::write_event(&mut err, msg.as_bytes(), false);
    if let Some(first) = reports.first() {
        log(&format!("[vepo] virtual plan delta={}\n", first.delta_id))?;
    }
    for report in reports {
        live::write_event(&mut out, report.stdout.as_bytes(), false)?;
        log(&report.stderr)?;
        log(&format!(
            "[vepo] {} {} exit={}\n",
            report.step_name,
            status_label(report.status),
            report.exit_code
        ))?;
    }
    Ok(())
}

#[cfg(not(unix))]
fn print_virtual(_: &[StepReport]) -> Result<()> {
    anyhow::bail!("virtual compute requires Linux FUSE")
}

#[derive(serde::Serialize)]
#[serde(tag = "type", rename_all = "lowercase")]
enum BatchEvent<'a> {
    Step {
        label: &'a str,
        report: &'a StepReport,
    },
    Complete {
        batch: &'a BatchReport,
    },
}

impl BatchEvent<'_> {
    fn emit(&self) -> Result<(), ComputeError> {
        use std::io::{self, Write};

        // Workers may finish concurrently. Keep each line intact, including
        // escaped action output, and propagate a closed pipe to the engine.
        let mut out = io::stdout().lock();
        serde_json::to_writer(&mut out, self)?;
        writeln!(out)?;
        out.flush()?;
        Ok(())
    }
}

fn run_batch(
    repo_root: &Path,
    deltas: &[String],
    plan_path: &Path,
    jobs: Option<usize>,
    json: bool,
    jsonl: bool,
    args: BatchExecutionArgs,
) -> Result<i32> {
    let store = VepoStore::open(repo_root)?;
    let inputs = match args.variant_group.as_deref() {
        Some(group) if args.all_choices => PinnedBatch::resolve_all_choices(&store, group)
            .context("failed to resolve all retained choices")?,
        Some(group) => PinnedBatch::resolve_group(&store, group, deltas)
            .context("failed to resolve retained choices")?,
        None => {
            PinnedBatch::resolve(&store, deltas).context("failed to resolve immutable deltas")?
        }
    };
    let plan = load_plan(repo_root, plan_path)?;
    let batch_only = if args.batch_only_all {
        plan.steps
            .iter()
            .filter(|step| step.cacheable)
            .map(|step| step.name.clone())
            .collect()
    } else {
        args.batch_only
    };
    let engine = open_engine(repo_root, &args.execution)?
        .with_batch_only_steps(batch_only)
        .with_warm_program_steps(args.warm_program);

    let worker_jobs = jobs
        .unwrap_or_else(|| {
            std::thread::available_parallelism()
                .map(|n| n.get())
                .unwrap_or(4)
        })
        .max(1);

    let report = if jsonl {
        engine.run_pinned_observed(&inputs, &plan, worker_jobs, |label, report| {
            BatchEvent::Step { label, report }.emit()
        })?
    } else {
        engine.run_pinned(&inputs, &plan, worker_jobs)?
    };
    record_batch(repo_root, &report);

    if jsonl {
        BatchEvent::Complete { batch: &report }.emit()?;
        Ok(0)
    } else if json {
        println!("{}", serde_json::to_string_pretty(&report)?);
        // Always exit 0 in JSON mode so callers (e.g. benchmark harnesses) can inspect
        // per-candidate pass/fail verdicts in the structured report.
        Ok(0)
    } else {
        print_batch_summary(&report);
        Ok(if report.failed_count > 0 { 1 } else { 0 })
    }
}

// Record only completed CLI batches. Shared engine callers such as integration
// have their own telemetry. The report's cache_hit_count combines two statuses.
fn record_batch(repo_root: &Path, report: &BatchReport) {
    let mut steps = vepo_core::events::IntegrationSteps::default();
    for step in report.reports.values().flatten() {
        match step.status {
            StepStatus::Executed => steps.executed += 1,
            StepStatus::CacheHit => steps.cache_hit += 1,
            StepStatus::BatchHit => steps.batch_hit += 1,
            StepStatus::InflightCoalesced => steps.inflight_coalesced += 1,
            StepStatus::EarlyCutoff => steps.early_cutoff += 1,
            StepStatus::SkippedFailedDep => steps.skipped_failed_dep += 1,
        }
    }
    vepo_core::events::record_compute_batch(
        repo_root,
        report.reports.len() as u64,
        report.failed_count as u64,
        report.total_wall_ms,
        report.total_cpu_ms,
        steps,
    );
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
        StepStatus::BatchHit => "batch-hit",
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

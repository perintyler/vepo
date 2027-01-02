use anyhow::{bail, Result};
use chrono::{Duration, NaiveDate, Utc};
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;
use vepo_core::events::{
    events_dir, parse_event_filename, Event, EventKind, IntegrationSteps, Language, Outcome,
    RunContext, RunWarmth, SlotBypassSurface, SlotOperation,
};

pub const STATS_SCHEMA_VERSION: u32 = 1;
pub const MIN_PERCENTILE_SAMPLES: usize = 20;

#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct LatencySummary {
    pub samples: usize,
    pub p50_us: Option<u64>,
    pub p95_us: Option<u64>,
}

impl LatencySummary {
    pub fn from_samples(mut samples: Vec<u64>) -> Self {
        let count = samples.len();
        if count < MIN_PERCENTILE_SAMPLES {
            return Self {
                samples: count,
                p50_us: None,
                p95_us: None,
            };
        }
        samples.sort_unstable();
        Self {
            samples: count,
            p50_us: percentile_sorted(&samples, 50),
            p95_us: percentile_sorted(&samples, 95),
        }
    }

    pub fn format_human(&self) -> String {
        match (self.p50_us, self.p95_us) {
            (Some(p50), Some(p95)) => format!(
                "p50={}  p95={}  (n={})",
                format_us(p50),
                format_us(p95),
                self.samples
            ),
            _ => format!("n/a ({} samples)", self.samples),
        }
    }
}

/// Nearest-rank percentile on a sorted slice of microsecond durations.
pub fn percentile_sorted(sorted: &[u64], pct: u32) -> Option<u64> {
    if sorted.is_empty() {
        return None;
    }
    let n = sorted.len();
    let rank = (n * pct as usize).div_ceil(100);
    let idx = rank.saturating_sub(1).min(n - 1);
    Some(sorted[idx])
}

fn format_us(us: u64) -> String {
    if us < 1_000 {
        format!("{us}us")
    } else if us < 1_000_000 {
        format!("{:.2}ms", us as f64 / 1_000.0)
    } else {
        format!("{:.2}s", us as f64 / 1_000_000.0)
    }
}

pub fn parse_since(spec: &str) -> Result<Duration> {
    let s = spec.trim();
    if s.len() < 2 || !s.is_ascii() {
        bail!("invalid --since duration `{spec}` (expected e.g. 24h, 7d, 30d)");
    }
    let (num_str, unit) = s.split_at(s.len() - 1);
    let n: i64 = num_str
        .parse()
        .map_err(|_| anyhow::anyhow!("invalid --since duration `{spec}`"))?;
    if n <= 0 {
        bail!("--since duration must be positive: `{spec}`");
    }
    let dur = match unit {
        "m" => Duration::try_minutes(n),
        "h" => Duration::try_hours(n),
        "d" => Duration::try_days(n),
        "w" => Duration::try_weeks(n),
        _ => bail!("invalid --since unit `{unit}` in `{spec}` (use m, h, d, or w)"),
    };
    dur.ok_or_else(|| anyhow::anyhow!("--since duration out of range: `{spec}`"))
}

#[derive(Debug, Clone, Serialize)]
pub struct BuildSummary {
    pub sha: String,
    pub dirty: bool,
    pub events: usize,
}

#[derive(Debug, Clone, Serialize)]
pub struct RunOverheadReport {
    pub cold: LatencySummary,
    pub warm: LatencySummary,
    pub leased: LatencySummary,
    pub unknown: LatencySummary,
}

#[derive(Debug, Clone, Serialize)]
pub struct DeclarationCoverage {
    pub declaration: u64,
    pub line: u64,
    pub blob: u64,
    pub total: u64,
    pub declaration_pct: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct SaveReport {
    pub total: usize,
    pub by_outcome: BTreeMap<Outcome, usize>,
    pub large_saves: usize,
    pub large_changes: usize,
    pub large_deletes: usize,
}

#[derive(Debug, Clone, Serialize)]
pub struct IntegrationReport {
    pub by_outcome: BTreeMap<&'static str, usize>,
    pub queue: LatencySummary,
    pub evaluation: LatencySummary,
    pub total: LatencySummary,
    pub additional_checks: u64,
    pub checks_reused: u64,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub steps: Option<IntegrationSteps>,
}

#[derive(Debug, Clone, Default, Serialize)]
pub struct ComputeBatchReport {
    pub batches: u64,
    pub candidates: u64,
    pub failed_steps: u64,
    pub wall_ms: u64,
    pub child_cpu_ms: u64,
    pub steps: IntegrationSteps,
}

#[derive(Debug, Clone, Serialize)]
pub struct StatsReport {
    pub schema: u32,
    pub window: String,
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub repo_only: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub build_filter: Option<String>,
    pub total_events: usize,
    pub commands_total: usize,
    pub active_days: usize,
    pub builds: Vec<BuildSummary>,
    pub operations: BTreeMap<String, LatencySummary>,
    /// The same samples as cmd:slot, including older unclassified events.
    pub slot_operations: BTreeMap<SlotOperation, LatencySummary>,
    pub run_overhead: RunOverheadReport,
    /// A second grouping of the same overhead samples, one context per run.
    pub run_context: BTreeMap<&'static str, LatencySummary>,
    pub declaration_coverage: BTreeMap<Language, DeclarationCoverage>,
    pub failures_by_category: BTreeMap<Outcome, usize>,
    pub saves: SaveReport,
    pub integration: IntegrationReport,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub compute_batch: Option<ComputeBatchReport>,
    /// Leased processes seen running outside their Slot, by observing surface.
    pub slot_bypasses: BTreeMap<SlotBypassSurface, usize>,
}

#[derive(Debug, Clone, Serialize)]
pub struct CompareOpRow {
    pub a: LatencySummary,
    pub b: LatencySummary,
}

#[derive(Debug, Clone, Serialize)]
pub struct CompareReport {
    pub schema: u32,
    pub window: String,
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub repo_only: bool,
    pub sha_a: String,
    pub sha_b: String,
    pub operations: BTreeMap<String, CompareOpRow>,
}

// events::repo_id also allocates missing IDs. Stats must never initialize a store
// or fall back to a machine-wide report when the requested scope is unavailable.
fn existing_repo_id(root: &Path) -> Result<String> {
    let raw = fs::read_to_string(root.join(".vepo/store-id"))
        .map_err(|err| anyhow::anyhow!("--repo-only requires a readable .vepo/store-id ({err})"))?;
    let id = raw.trim();
    if id.is_empty() || !id.bytes().all(|c| c.is_ascii_hexdigit()) {
        bail!("--repo-only requires a valid .vepo/store-id");
    }
    Ok(id.to_owned())
}

fn load_events_from_dir(
    dir: &Path,
    cutoff_date: Option<NaiveDate>,
    repo_id: Option<&str>,
) -> Vec<Event> {
    if !dir.is_dir() {
        return Vec::new();
    }
    let Ok(entries) = fs::read_dir(dir) else {
        return Vec::new();
    };
    let mut files = Vec::new();
    for entry in entries.flatten() {
        let name = entry.file_name();
        let Some(name_str) = name.to_str() else {
            continue;
        };
        let Some(date) = parse_event_filename(name_str) else {
            continue;
        };
        if let Some(min_date) = cutoff_date {
            if date < min_date {
                continue;
            }
        }
        files.push(entry.path());
    }
    files.sort();

    let mut out = Vec::new();
    for path in files {
        let Ok(raw) = fs::read_to_string(&path) else {
            continue;
        };
        for line in raw.lines() {
            let trimmed = line.trim();
            if trimmed.is_empty() {
                continue;
            }
            if let Ok(ev) = serde_json::from_str::<Event>(trimmed) {
                if repo_id.is_none() || ev.repo_id.as_deref() == repo_id {
                    out.push(ev);
                }
            }
        }
    }
    out
}

fn op_label_and_duration(ev: &Event) -> Option<(String, u64)> {
    Some(match &ev.kind {
        EventKind::Command {
            command,
            duration_us,
            ..
        } => (format!("cmd:{}", command.as_str()), *duration_us),
        EventKind::Run { total_us, .. } => ("run".to_string(), *total_us),
        EventKind::Save { duration_us, .. } => ("save".to_string(), *duration_us),
        EventKind::McpTool {
            tool, duration_us, ..
        } => (format!("mcp:{}", tool.as_str()), *duration_us),
        EventKind::SlotBypass { .. }
        | EventKind::Integration { .. }
        | EventKind::ComputeBatch { .. } => return None,
    })
}

// Private jobs always start in fresh checkouts, even when they reuse a base.
// The old warmth field alone cannot identify the execution context.
fn run_context_bucket(leased: bool, context: RunContext, warmth: RunWarmth) -> &'static str {
    if leased {
        return "leased";
    }
    match context {
        RunContext::PrivateBuild => "private_build",
        RunContext::PrivateDiagnostic => "private_diagnostic",
        RunContext::Projected => match warmth {
            RunWarmth::Cold => "projected_cold",
            RunWarmth::Warm => "projected_warm",
            RunWarmth::Unknown => "projected_unknown",
        },
        RunContext::Unknown => "unclassified",
    }
}

pub fn build_stats_report(events: &[Event], window: String) -> StatsReport {
    let mut compute_batch: Option<ComputeBatchReport> = None;
    let mut integration_outcomes = BTreeMap::new();
    let mut queue = Vec::new();
    let mut evaluation = Vec::new();
    let mut total = Vec::new();
    let mut additional_checks = 0u64;
    let mut checks_reused = 0u64;
    let mut steps: Option<IntegrationSteps> = None;
    let mut commands_total = 0usize;
    let mut active_days: BTreeSet<NaiveDate> = BTreeSet::new();
    let mut build_counts: BTreeMap<(String, bool), usize> = BTreeMap::new();
    let mut op_samples: BTreeMap<String, Vec<u64>> = BTreeMap::new();
    let mut slot_samples: BTreeMap<SlotOperation, Vec<u64>> = BTreeMap::new();
    let mut context_samples: BTreeMap<&'static str, Vec<u64>> = BTreeMap::new();
    let mut cold_overhead = Vec::new();
    let mut warm_overhead = Vec::new();
    let mut leased_overhead = Vec::new();
    let mut unknown_overhead = Vec::new();
    let mut lang_totals: BTreeMap<Language, (u64, u64, u64)> = BTreeMap::new();
    let mut failures: BTreeMap<Outcome, usize> = BTreeMap::new();
    let mut slot_bypasses: BTreeMap<SlotBypassSurface, usize> = BTreeMap::new();
    let mut saves_total = 0usize;
    let mut saves_by_outcome: BTreeMap<Outcome, usize> = BTreeMap::new();
    let mut large_saves = 0usize;
    let mut large_changes = 0usize;
    let mut large_deletes = 0usize;

    // Walk up the `op_id -> parent_op_id` ancestor chain for every failed `Save`
    // (covering both 1-hop `Save -> Command` and 2-hop `Save -> Run -> Command/McpTool`)
    // so we don't double-count both the save failure and its parent command/MCP error.
    let parent_by_op: std::collections::HashMap<&str, &str> = events
        .iter()
        .filter_map(|ev| Some((ev.op_id.as_str(), ev.parent_op_id.as_deref()?)))
        .collect();
    let mut failed_save_parents: BTreeSet<String> = BTreeSet::new();
    for ev in events {
        if let EventKind::Save { outcome, .. } = &ev.kind {
            if !outcome.is_ok() {
                let mut cur = ev.parent_op_id.as_deref();
                for _ in 0..8 {
                    let Some(pid) = cur else { break };
                    if !failed_save_parents.insert(pid.to_string()) {
                        break;
                    }
                    cur = parent_by_op.get(pid).copied();
                }
            }
        }
    }

    for ev in events {
        active_days.insert(ev.time.date_naive());
        *build_counts
            .entry((ev.build.sha.clone(), ev.build.dirty))
            .or_insert(0) += 1;

        if let Some((label, dur)) = op_label_and_duration(ev) {
            op_samples.entry(label).or_default().push(dur);
        }

        match &ev.kind {
            EventKind::Command {
                command,
                slot_operation,
                duration_us,
                outcome,
            } => {
                commands_total += 1;
                if *command == vepo_core::events::CommandKind::Slot {
                    slot_samples
                        .entry(slot_operation.unwrap_or(SlotOperation::Unclassified))
                        .or_default()
                        .push(*duration_us);
                }
                if !outcome.is_ok()
                    && *outcome != Outcome::CommandFailed
                    && !failed_save_parents.contains(&ev.op_id)
                {
                    *failures.entry(*outcome).or_insert(0) += 1;
                }
            }
            EventKind::Run {
                total_us,
                exec_us,
                warmth,
                context,
                leased,
                ..
            } => {
                let overhead = total_us.saturating_sub(*exec_us);
                context_samples
                    .entry(run_context_bucket(*leased, *context, *warmth))
                    .or_default()
                    .push(overhead);
                if *leased {
                    leased_overhead.push(overhead);
                } else {
                    match warmth {
                        RunWarmth::Cold => cold_overhead.push(overhead),
                        RunWarmth::Warm => warm_overhead.push(overhead),
                        RunWarmth::Unknown => unknown_overhead.push(overhead),
                    }
                }
            }
            EventKind::Save {
                outcome,
                tiers_by_lang,
                large_change,
                large_delete,
                ..
            } => {
                saves_total += 1;
                *saves_by_outcome.entry(*outcome).or_insert(0) += 1;
                if !outcome.is_ok() {
                    *failures.entry(*outcome).or_insert(0) += 1;
                }
                if *large_change {
                    large_changes += 1;
                }
                if *large_delete {
                    large_deletes += 1;
                }
                if *large_change || *large_delete {
                    large_saves += 1;
                }
                for (lang, tc) in tiers_by_lang {
                    let e = lang_totals.entry(*lang).or_insert((0, 0, 0));
                    e.0 += tc.declaration as u64;
                    e.1 += tc.line as u64;
                    e.2 += tc.blob as u64;
                }
            }
            EventKind::ComputeBatch {
                candidates,
                failed_steps,
                wall_ms,
                child_cpu_ms,
                steps: counts,
            } => {
                let batch = compute_batch.get_or_insert_default();
                batch.batches = batch.batches.saturating_add(1);
                batch.candidates = batch.candidates.saturating_add(*candidates);
                batch.failed_steps = batch.failed_steps.saturating_add(*failed_steps);
                batch.wall_ms = batch.wall_ms.saturating_add(*wall_ms);
                batch.child_cpu_ms = batch.child_cpu_ms.saturating_add(*child_cpu_ms);
                batch.steps.saturating_add_assign(*counts);
            }
            EventKind::Integration {
                outcome,
                queue_us,
                duration_us,
                additional_checks: attempts,
                checks_reused: reused,
                steps: counts,
            } => {
                *integration_outcomes.entry(outcome.as_str()).or_insert(0) += 1;
                queue.push(*queue_us);
                evaluation.push(*duration_us);
                // Preserve the pairing. The sum of two p95s is not the p95 of total latency.
                total.push(queue_us.saturating_add(*duration_us));
                additional_checks = additional_checks.saturating_add(*attempts);
                checks_reused = checks_reused.saturating_add(*reused);
                if let Some(counts) = counts {
                    steps.get_or_insert_default().saturating_add_assign(*counts);
                }
            }
            EventKind::SlotBypass { surface } => {
                *slot_bypasses.entry(*surface).or_insert(0) += 1;
            }
            EventKind::McpTool { outcome, .. } => {
                if !outcome.is_ok()
                    && *outcome != Outcome::CommandFailed
                    && !failed_save_parents.contains(&ev.op_id)
                {
                    *failures.entry(*outcome).or_insert(0) += 1;
                }
            }
        }
    }

    let builds = build_counts
        .into_iter()
        .map(|((sha, dirty), count)| BuildSummary {
            sha,
            dirty,
            events: count,
        })
        .collect();

    let operations = op_samples
        .into_iter()
        .map(|(k, v)| (k, LatencySummary::from_samples(v)))
        .collect();

    let declaration_coverage = lang_totals
        .into_iter()
        .filter_map(|(lang, (d, l, b))| {
            let total = d + l + b;
            if total == 0 {
                return None;
            }
            let pct = (d as f64 * 100.0) / total as f64;
            Some((
                lang,
                DeclarationCoverage {
                    declaration: d,
                    line: l,
                    blob: b,
                    total,
                    declaration_pct: (pct * 10.0).round() / 10.0,
                },
            ))
        })
        .collect();

    StatsReport {
        schema: STATS_SCHEMA_VERSION,
        window,
        repo_only: false,
        build_filter: None,
        total_events: events.len(),
        commands_total,
        compute_batch,
        integration: IntegrationReport {
            by_outcome: integration_outcomes,
            queue: LatencySummary::from_samples(queue),
            evaluation: LatencySummary::from_samples(evaluation),
            total: LatencySummary::from_samples(total),
            additional_checks,
            checks_reused,
            steps,
        },
        active_days: active_days.len(),
        builds,
        operations,
        slot_operations: slot_samples
            .into_iter()
            .map(|(key, samples)| (key, LatencySummary::from_samples(samples)))
            .collect(),
        run_context: context_samples
            .into_iter()
            .map(|(key, samples)| (key, LatencySummary::from_samples(samples)))
            .collect(),
        run_overhead: RunOverheadReport {
            cold: LatencySummary::from_samples(cold_overhead),
            warm: LatencySummary::from_samples(warm_overhead),
            leased: LatencySummary::from_samples(leased_overhead),
            unknown: LatencySummary::from_samples(unknown_overhead),
        },
        declaration_coverage,
        failures_by_category: failures,
        slot_bypasses,
        saves: SaveReport {
            total: saves_total,
            by_outcome: saves_by_outcome,
            large_saves,
            large_changes,
            large_deletes,
        },
    }
}

fn matches_build_selector(build: &vepo_core::events::EventBuild, selector: &str) -> bool {
    if let Some(prefix) = selector
        .strip_suffix("-dirty")
        .or_else(|| selector.strip_suffix(":dirty"))
    {
        !prefix.is_empty() && build.dirty && build.sha.starts_with(prefix)
    } else {
        !build.dirty && build.sha.starts_with(selector)
    }
}

/// Filter selector for `vepo stats --build <selector>`.
///
/// Supports `current` (exact match for the running binary's `(sha, dirty)`),
/// `<sha>-dirty` / `<sha>:dirty` (dirty builds only), `<sha>-clean` / `<sha>:clean`
/// (clean builds only), or a bare `<sha>` prefix (matches both clean and dirty).
fn matches_build_filter(
    build: &vepo_core::events::EventBuild,
    selector: &str,
    current: &vepo_core::events::EventBuild,
) -> bool {
    let sel = selector.trim();
    if sel.eq_ignore_ascii_case("current") {
        return build.sha == current.sha && build.dirty == current.dirty;
    }
    if let Some(prefix) = sel
        .strip_suffix("-dirty")
        .or_else(|| sel.strip_suffix(":dirty"))
    {
        !prefix.is_empty() && build.dirty && build.sha.starts_with(prefix)
    } else if let Some(prefix) = sel
        .strip_suffix("-clean")
        .or_else(|| sel.strip_suffix(":clean"))
    {
        !prefix.is_empty() && !build.dirty && build.sha.starts_with(prefix)
    } else {
        !sel.is_empty() && build.sha.starts_with(sel)
    }
}

fn format_build_filter_label(selector: &str, current: &vepo_core::events::EventBuild) -> String {
    let sel = selector.trim();
    if sel.eq_ignore_ascii_case("current") {
        if current.dirty {
            format!("{}-dirty", current.sha)
        } else {
            current.sha.clone()
        }
    } else {
        sel.to_string()
    }
}

pub fn build_compare_report(
    events: &[Event],
    window: String,
    sha_a: &str,
    sha_b: &str,
) -> CompareReport {
    let mut samples_a: BTreeMap<String, Vec<u64>> = BTreeMap::new();
    let mut samples_b: BTreeMap<String, Vec<u64>> = BTreeMap::new();
    let mut all_ops: BTreeSet<String> = BTreeSet::new();

    for ev in events {
        let match_a = matches_build_selector(&ev.build, sha_a);
        let match_b = matches_build_selector(&ev.build, sha_b);
        if !match_a && !match_b {
            continue;
        }
        let mut entries: Vec<(String, u64)> = op_label_and_duration(ev).into_iter().collect();
        if let EventKind::Run {
            total_us,
            exec_us,
            warmth,
            context,
            leased,
            ..
        } = &ev.kind
        {
            let overhead = total_us.saturating_sub(*exec_us);
            let bucket = if *leased {
                "run_overhead:leased"
            } else {
                match warmth {
                    RunWarmth::Cold => "run_overhead:cold",
                    RunWarmth::Warm => "run_overhead:warm",
                    RunWarmth::Unknown => "run_overhead:unknown",
                }
            };
            entries.push((bucket.to_string(), overhead));
            let context = run_context_bucket(*leased, *context, *warmth);
            entries.push((format!("run_context:{context}"), overhead));
        }
        if let EventKind::Integration {
            queue_us,
            duration_us,
            ..
        } = &ev.kind
        {
            entries.push(("integration:queue".into(), *queue_us));
            entries.push(("integration:evaluation".into(), *duration_us));
            entries.push((
                "integration:total".into(),
                queue_us.saturating_add(*duration_us),
            ));
        }
        for (label, dur) in entries {
            all_ops.insert(label.clone());
            if match_a {
                samples_a.entry(label.clone()).or_default().push(dur);
            }
            if match_b {
                samples_b.entry(label).or_default().push(dur);
            }
        }
    }

    let mut operations = BTreeMap::new();
    for op in all_ops {
        let a = LatencySummary::from_samples(samples_a.remove(&op).unwrap_or_default());
        let b = LatencySummary::from_samples(samples_b.remove(&op).unwrap_or_default());
        operations.insert(op, CompareOpRow { a, b });
    }

    CompareReport {
        schema: STATS_SCHEMA_VERSION,
        window,
        repo_only: false,
        sha_a: sha_a.to_string(),
        sha_b: sha_b.to_string(),
        operations,
    }
}

fn print_compute_steps(s: IntegrationSteps) {
    println!(
        "  Compute steps: {} executed, {} cache hits, {} batch hits, {} coalesced",
        s.executed, s.cache_hit, s.batch_hit, s.inflight_coalesced
    );
    println!(
        "  Early cutoffs: {}  |  Skipped after dependency failure: {}",
        s.early_cutoff, s.skipped_failed_dep
    );
}

fn print_stats_human(r: &StatsReport) {
    if r.repo_only {
        println!("Scope: current repository (tagged events only)");
    }
    if let Some(bf) = &r.build_filter {
        println!("vepo stats (window: {}, build: {})", r.window, bf);
    } else {
        println!("vepo stats (window: {})", r.window);
    }
    println!(
        "Commands: {}  |  Active days: {}  |  Total events: {}",
        r.commands_total, r.active_days, r.total_events
    );
    println!();

    println!("Builds seen:");
    if r.builds.is_empty() {
        println!("  (none)");
    } else {
        for b in &r.builds {
            let state = if b.dirty { "dirty" } else { "clean" };
            println!("  {} ({})  {} events", b.sha, state, b.events);
        }
    }
    println!();

    println!("Operations:");
    if r.operations.is_empty() {
        println!("  (none)");
    } else {
        for (op, sum) in &r.operations {
            println!("  {:<24} {}", op, sum.format_human());
        }
    }
    println!();

    if !r.slot_operations.is_empty() {
        println!("Slot commands by operation (same samples as cmd:slot):");
        for (op, summary) in &r.slot_operations {
            println!("  {:<20} {}", op.as_str(), summary.format_human());
        }
        println!();
    }

    println!("Run overhead (total - exec):");
    if r.run_overhead.cold.samples > 0 {
        println!("  Cold includes fresh private checkouts, which may reuse cached inputs.");
    }
    println!("  {:<12} {}", "cold", r.run_overhead.cold.format_human());
    println!("  {:<12} {}", "warm", r.run_overhead.warm.format_human());
    println!(
        "  {:<12} {}",
        "leased",
        r.run_overhead.leased.format_human()
    );
    if r.run_overhead.unknown.samples > 0 {
        println!(
            "  {:<12} {}",
            "unknown",
            r.run_overhead.unknown.format_human()
        );
    }
    println!();

    if !r.run_context.is_empty() {
        println!("Run overhead by context (same runs):");
        for (context, summary) in &r.run_context {
            println!("  {:<20} {}", context, summary.format_human());
        }
        println!();
    }

    let integration = &r.integration;
    if integration.total.samples > 0 {
        println!(
            "Background integration ({} evaluations):",
            integration.total.samples
        );
        for (outcome, count) in &integration.by_outcome {
            println!("  {outcome:<20} {count}");
        }
        println!("  {:<20} {}", "queue", integration.queue.format_human());
        println!(
            "  {:<20} {}",
            "evaluation",
            integration.evaluation.format_human()
        );
        println!("  {:<20} {}", "total", integration.total.format_human());
        println!(
            "  Isolation attempts: {}  |  Checks reused: {}",
            integration.additional_checks, integration.checks_reused
        );
        if let Some(s) = integration.steps {
            print_compute_steps(s);
        }
        println!();
    }

    if let Some(batch) = &r.compute_batch {
        println!("Compute batches ({}):", batch.batches);
        println!(
            "  Candidates: {}  |  Failed steps: {}",
            batch.candidates, batch.failed_steps
        );
        print_compute_steps(batch.steps);
        println!(
            "  Summed across batches: {} ms wall time, {} ms child CPU",
            batch.wall_ms, batch.child_cpu_ms
        );
        println!();
    }

    println!("Declaration coverage by language:");
    if r.declaration_coverage.is_empty() {
        println!("  (none)");
    } else {
        for (lang, cov) in &r.declaration_coverage {
            println!(
                "  {:<12} {:5.1}%  (decl={} line={} blob={})",
                lang.as_str(),
                cov.declaration_pct,
                cov.declaration,
                cov.line,
                cov.blob
            );
        }
    }
    println!();

    println!("Failures by category:");
    if r.failures_by_category.is_empty() {
        println!("  (none)");
    } else {
        for (cat, count) in &r.failures_by_category {
            println!("  {:<20} {}", cat.as_str(), count);
        }
    }
    println!();

    println!(
        "Saves: {} total (large: {}, >=100 changed: {}, >=50 deleted: {})",
        r.saves.total, r.saves.large_saves, r.saves.large_changes, r.saves.large_deletes
    );
    for (outcome, count) in &r.saves.by_outcome {
        println!("  {:<20} {}", outcome.as_str(), count);
    }
    if !r.slot_bypasses.is_empty() {
        println!();
        println!("Slot bypasses (leased process outside its Slot):");
        for (surface, count) in &r.slot_bypasses {
            println!("  {:<20} {}", surface.as_str(), count);
        }
    }
}

fn print_compare_human(c: &CompareReport) {
    if c.repo_only {
        println!("Scope: current repository (tagged events only)");
    }
    println!(
        "vepo stats --compare {} vs {} (window: {})",
        c.sha_a, c.sha_b, c.window
    );
    if c.operations.is_empty() {
        println!("  (no matching events)");
        return;
    }
    println!("  {:<24} {:<34} {}", "operation", c.sha_a, c.sha_b);
    for (op, row) in &c.operations {
        println!(
            "  {:<24} {:<34} {}",
            op,
            row.a.format_human(),
            row.b.format_human()
        );
    }
}

pub fn cmd_stats(
    repo: Option<&Path>,
    since: Option<&str>,
    all: bool,
    json: bool,
    compare: Option<&[String]>,
    build_filter: Option<&str>,
) -> Result<()> {
    if compare.is_some() && build_filter.is_some() {
        bail!("--build cannot be combined with --compare");
    }
    let now = Utc::now();
    let (window, cutoff) = if all {
        ("all".to_string(), None)
    } else {
        let spec = since.unwrap_or("7d");
        let dur = parse_since(spec)?;
        let c = now
            .checked_sub_signed(dur)
            .ok_or_else(|| anyhow::anyhow!("--since duration out of range: `{spec}`"))?;
        (spec.to_string(), Some(c))
    };

    let cutoff_date = cutoff.and_then(|c| {
        c.checked_sub_signed(Duration::days(1))
            .map(|d| d.date_naive())
    });
    let repo_id = repo.map(existing_repo_id).transpose()?;
    let mut events = match events_dir() {
        Some(dir) => load_events_from_dir(&dir, cutoff_date, repo_id.as_deref()),
        None => Vec::new(),
    };
    if let Some(c) = cutoff {
        events.retain(|e| e.time >= c);
    }
    let resolved_build_filter = if let Some(sel) = build_filter {
        let trimmed = sel.trim();
        if trimmed.is_empty() {
            bail!("--build requires a non-empty SHA prefix or `current`");
        }
        let current = vepo_core::events::EventBuild::current();
        events.retain(|e| matches_build_filter(&e.build, trimmed, &current));
        Some(format_build_filter_label(trimmed, &current))
    } else {
        None
    };

    if let Some(shas) = compare {
        if shas.len() != 2 || shas[0].trim().is_empty() || shas[1].trim().is_empty() {
            bail!("--compare requires two non-empty build SHAs");
        }
        let mut report = build_compare_report(&events, window, shas[0].trim(), shas[1].trim());
        report.repo_only = repo.is_some();
        if json {
            println!("{}", serde_json::to_string(&report)?);
        } else {
            print_compare_human(&report);
        }
    } else {
        let mut report = build_stats_report(&events, window);
        report.repo_only = repo.is_some();
        report.build_filter = resolved_build_filter;
        if json {
            println!("{}", serde_json::to_string(&report)?);
        } else {
            print_stats_human(&report);
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn slot_operations_partition_command_samples_across_schema_one_builds() {
        let mut raw = serde_json::json!({
            "schema": 1, "time": Utc::now(), "build": {"sha":"aaaaaaa","dirty":false},
            "op_id":"legacy", "kind":"command", "command":"slot",
            "duration_us":100, "outcome":"ok"
        });
        let mut events = vec![serde_json::from_value::<Event>(raw.clone()).unwrap()];
        assert!(serde_json::to_value(&events[0])
            .unwrap()
            .get("slot_operation")
            .is_none());
        for op in [
            "future", "create", "sync", "remove", "path", "env", "ls", "seed",
        ] {
            raw["slot_operation"] = op.into();
            raw["op_id"] = op.into();
            events.push(serde_json::from_value(raw.clone()).unwrap());
        }
        raw["slot_operation"] = "sync_hook".into();
        raw["duration_us"] = 300.into();
        for i in 0..20 {
            raw["op_id"] = format!("hook{i}").into();
            events.push(serde_json::from_value(raw.clone()).unwrap());
        }
        let report = build_stats_report(&events, "all".into());
        assert_eq!(report.commands_total, events.len());
        assert_eq!(report.operations.len(), 1);
        assert_eq!(report.operations["cmd:slot"].samples, events.len());
        assert_eq!(report.slot_operations.len(), 9);
        let slots = &report.slot_operations;
        assert_eq!(
            slots.values().map(|s| s.samples).sum::<usize>(),
            events.len()
        );
        assert_eq!(slots[&SlotOperation::Unclassified].samples, 2);
        assert_eq!(slots[&SlotOperation::Sync].p50_us, None);
        assert_eq!(slots[&SlotOperation::SyncHook].p95_us, Some(300));
        for op in slots.keys() {
            assert_eq!(serde_json::to_value(op).unwrap(), op.as_str());
        }
    }

    #[test]
    fn stats_repo_only_never_creates_an_id_or_defaults_to_all() {
        let root = tempfile::tempdir().unwrap();
        let dir = root.path().join(".vepo");
        let id = dir.join("store-id");
        fs::create_dir(&dir).unwrap();
        assert!(cmd_stats(Some(root.path()), None, true, true, None, None).is_err());
        assert!(!id.exists());
        for invalid in ["", "   ", "not-hex"] {
            fs::write(&id, invalid).unwrap();
            assert!(existing_repo_id(root.path()).is_err());
            assert_eq!(fs::read_to_string(&id).unwrap(), invalid);
        }
        fs::write(&id, "abc123\n").unwrap();
        assert_eq!(existing_repo_id(root.path()).unwrap(), "abc123");
    }

    #[test]
    fn stats_repo_only_filters_before_summary_and_comparison() {
        let dir = tempfile::tempdir().unwrap();
        let mut lines = String::new();
        for (i, id) in [Some("abc"), Some("def"), None, Some("abc")]
            .into_iter()
            .enumerate()
        {
            let event = Event {
                schema: 1,
                time: Utc::now(),
                build: vepo_core::events::EventBuild {
                    sha: if i == 0 { "aaaaaaa" } else { "bbbbbbb" }.into(),
                    dirty: false,
                },
                repo_id: id.map(str::to_owned),
                op_id: i.to_string(),
                parent_op_id: None,
                kind: EventKind::Command {
                    command: vepo_core::events::CommandKind::Read,
                    slot_operation: None,
                    outcome: Outcome::Ok,
                    duration_us: 10,
                },
            };
            lines.push_str(&serde_json::to_string(&event).unwrap());
            lines.push('\n');
        }
        fs::write(dir.path().join("2026-01-01.jsonl"), lines).unwrap();
        assert_eq!(load_events_from_dir(dir.path(), None, None).len(), 4);
        let events = load_events_from_dir(dir.path(), None, Some("abc"));
        assert_eq!(build_stats_report(&events, "all".into()).commands_total, 2);
        let comparison = build_compare_report(&events, "all".into(), "aaaaaaa", "bbbbbbb");
        assert_eq!(comparison.operations["cmd:read"].a.samples, 1);
        assert_eq!(comparison.operations["cmd:read"].b.samples, 1);
        assert!(load_events_from_dir(dir.path(), None, Some("fff")).is_empty());
    }

    #[test]
    fn run_context_partitions_mixed_versions_without_changing_overhead() {
        let dir = tempfile::tempdir().unwrap();
        let mut lines = String::new();
        for (i, (context, warmth, leased)) in [
            (None, "cold", false),
            (Some("future_context"), "cold", false),
            (Some("private_build"), "cold", false),
            (Some("private_diagnostic"), "cold", false),
            (Some("projected"), "cold", false),
            (Some("projected"), "warm", false),
            (Some("projected"), "unknown", false),
            (None, "warm", true),
        ]
        .into_iter()
        .enumerate()
        {
            let mut run = serde_json::json!({
                "schema": 1, "kind": "run", "time": "2026-01-01T00:00:00Z",
                "build": {"sha": if i == 0 { "aaaaaaa" } else { "bbbbbbb" }, "dirty": false},
                "op_id": i.to_string(), "total_us": 4000, "exec_us": 1000, "mount_us": 500,
                "warmth": warmth, "leased": leased, "capture": false, "exit_class": "zero"
            });
            if let Some(context) = context {
                run["context"] = context.into();
            }
            lines.push_str(&format!("{run}\n"));
        }
        fs::write(dir.path().join("2026-01-01.jsonl"), lines).unwrap();
        let events = load_events_from_dir(dir.path(), None, None);
        let report = build_stats_report(&events, "all".into());
        assert_eq!(report.operations["run"].samples, 8);
        assert_eq!(report.run_overhead.cold.samples, 5);
        assert_eq!(report.run_overhead.warm.samples, 1);
        assert_eq!(report.run_overhead.unknown.samples, 1);
        assert_eq!(report.run_overhead.leased.samples, 1);
        let compare = build_compare_report(&events, "all".into(), "aaaaaaa", "bbbbbbb");
        assert_eq!(report.run_context.len(), 7);
        for key in [
            "private_build",
            "private_diagnostic",
            "leased",
            "projected_cold",
            "projected_warm",
            "projected_unknown",
            "unclassified",
        ] {
            let old = usize::from(key == "unclassified");
            assert_eq!(report.run_context[key].samples, old + 1);
            let row = &compare.operations[&format!("run_context:{key}")];
            assert_eq!(row.a.samples, old);
            assert_eq!(row.b.samples, 1);
        }
    }

    #[test]
    fn compute_batch_totals_are_optional_saturating_and_separate_from_integration() {
        use vepo_core::events::{EventBuild, IntegrationOutcome};
        let event = |id: &str, kind| Event {
            schema: 1,
            time: Utc::now(),
            build: EventBuild {
                sha: "aaaaaaa".into(),
                dirty: false,
            },
            repo_id: None,
            op_id: id.into(),
            parent_op_id: None,
            kind,
        };
        let mut events = vec![event(
            "integration",
            EventKind::Integration {
                outcome: IntegrationOutcome::Passed,
                queue_us: 1,
                duration_us: 2,
                additional_checks: 0,
                checks_reused: 0,
                steps: Some(IntegrationSteps {
                    executed: 99,
                    ..Default::default()
                }),
            },
        )];
        let legacy = serde_json::to_value(build_stats_report(&events, "all".into())).unwrap();
        assert!(legacy.get("compute_batch").is_none());
        for id in ["first", "second"] {
            events.push(event(
                id,
                EventKind::ComputeBatch {
                    candidates: 4,
                    failed_steps: 1,
                    wall_ms: 10,
                    child_cpu_ms: 16,
                    steps: IntegrationSteps {
                        executed: 3,
                        cache_hit: 1,
                        batch_hit: 2,
                        inflight_coalesced: 4,
                        early_cutoff: 5,
                        skipped_failed_dep: 6,
                    },
                },
            ));
        }
        let report = build_stats_report(&events, "all".into());
        assert_eq!(report.commands_total, 0);
        assert!(report.operations.is_empty());
        assert!(report.failures_by_category.is_empty());
        let json = serde_json::to_value(report).unwrap();
        assert_eq!(json["integration"], legacy["integration"]);
        assert_eq!(
            json["compute_batch"],
            serde_json::json!({
                "batches": 2, "candidates": 8, "failed_steps": 2, "wall_ms": 20, "child_cpu_ms": 32,
                "steps": {"executed": 6, "cache_hit": 2, "batch_hit": 4, "inflight_coalesced": 8,
                          "early_cutoff": 10, "skipped_failed_dep": 12}
            })
        );
        events.push(event(
            "limit",
            EventKind::ComputeBatch {
                candidates: u64::MAX,
                failed_steps: u64::MAX,
                wall_ms: u64::MAX,
                child_cpu_ms: u64::MAX,
                steps: IntegrationSteps {
                    executed: u64::MAX,
                    ..Default::default()
                },
            },
        ));
        let totals = build_stats_report(&events, "all".into())
            .compute_batch
            .unwrap();
        assert_eq!(totals.batches, 3);
        assert_eq!(totals.candidates, u64::MAX);
        assert_eq!(totals.failed_steps, u64::MAX);
        assert_eq!(totals.wall_ms, u64::MAX);
        assert_eq!(totals.child_cpu_ms, u64::MAX);
        assert_eq!(totals.steps.executed, u64::MAX);
    }

    #[test]
    fn integration_stats_pair_latencies_and_keep_diagnostics_separate() {
        use vepo_core::events::{EventBuild, IntegrationOutcome};
        let mut events: Vec<_> = (1..=20u64)
            .map(|i| Event {
                schema: 1,
                time: Utc::now(),
                build: EventBuild {
                    sha: "aaaaaaa".into(),
                    dirty: false,
                },
                repo_id: None,
                op_id: i.to_string(),
                parent_op_id: None,
                kind: EventKind::Integration {
                    outcome: if i <= 10 {
                        IntegrationOutcome::Failed
                    } else {
                        IntegrationOutcome::Superseded
                    },
                    queue_us: i,
                    duration_us: 21 - i,
                    additional_checks: if i <= 10 { 3 } else { 0 },
                    checks_reused: u64::from(i <= 10),
                    steps: (i <= 2).then_some(IntegrationSteps {
                        executed: 1,
                        cache_hit: 2,
                        batch_hit: 3,
                        inflight_coalesced: 4,
                        early_cutoff: 5,
                        skipped_failed_dep: 6,
                    }),
                },
            })
            .collect();
        let report = build_stats_report(&events, "all".into());
        assert_eq!(report.commands_total, 0);
        assert!(report.failures_by_category.is_empty());
        let json = serde_json::to_value(&report).unwrap();
        let i = &json["integration"];
        assert_eq!(
            i["by_outcome"],
            serde_json::json!({"failed":10, "superseded":10})
        );
        assert_eq!(i["additional_checks"], 30);
        assert_eq!(i["checks_reused"], 10);
        assert_eq!(
            i["steps"],
            serde_json::json!({
                "executed":2, "cache_hit":4, "batch_hit":6,
                "inflight_coalesced":8, "early_cutoff":10, "skipped_failed_dep":12
            })
        );
        let legacy = build_stats_report(&events[2..], "all".into()).integration;
        assert!(serde_json::to_value(legacy).unwrap().get("steps").is_none());
        assert_eq!(i["queue"]["p95_us"], 19);
        assert_eq!(i["evaluation"]["p95_us"], 19);
        assert_eq!(i["total"]["p95_us"], 21);
        let compare = build_compare_report(&events, "all".into(), "aaaaaaa", "bbbbbbb");
        assert_eq!(
            compare.operations["integration:total"].a,
            report.integration.total
        );
        assert_eq!(compare.operations["integration:queue"].b.samples, 0);
        events[0].kind = EventKind::Integration {
            outcome: IntegrationOutcome::Failed,
            queue_us: u64::MAX,
            duration_us: 1,
            additional_checks: u64::MAX,
            checks_reused: u64::MAX,
            steps: Some(IntegrationSteps {
                executed: u64::MAX,
                ..Default::default()
            }),
        };
        let saturated = build_stats_report(&events, "all".into()).integration;
        assert_eq!(saturated.additional_checks, u64::MAX);
        assert_eq!(saturated.checks_reused, u64::MAX);
        assert_eq!(saturated.steps.unwrap().executed, u64::MAX);
        assert_eq!(
            build_stats_report(&[], "all".into())
                .integration
                .total
                .samples,
            0
        );
    }

    #[test]
    fn percentiles_match_hand_computed_values() {
        // 20 samples: 1..=20 -> p50 = ceil(10)=10th = 10, p95 = ceil(19)=19th = 19
        let s20: Vec<u64> = (1..=20).collect();
        let sum20 = LatencySummary::from_samples(s20);
        assert_eq!(sum20.samples, 20);
        assert_eq!(sum20.p50_us, Some(10));
        assert_eq!(sum20.p95_us, Some(19));

        // 100 samples: 1..=100 -> p50 = 50, p95 = 95
        let s100: Vec<u64> = (1..=100).rev().collect(); // unsorted input
        let sum100 = LatencySummary::from_samples(s100);
        assert_eq!(sum100.samples, 100);
        assert_eq!(sum100.p50_us, Some(50));
        assert_eq!(sum100.p95_us, Some(95));

        // 25 samples: 10, 20, ..., 250 -> p50 = 13th = 130, p95 = ceil(23.75)=24th = 240
        let s25: Vec<u64> = (1..=25).map(|i| i * 10).collect();
        let sum25 = LatencySummary::from_samples(s25);
        assert_eq!(sum25.samples, 25);
        assert_eq!(sum25.p50_us, Some(130));
        assert_eq!(sum25.p95_us, Some(240));

        // Under 20 samples: n/a (19 samples)
        let s19: Vec<u64> = (1..=19).collect();
        let sum19 = LatencySummary::from_samples(s19);
        assert_eq!(sum19.samples, 19);
        assert_eq!(sum19.p50_us, None);
        assert_eq!(sum19.p95_us, None);
        assert_eq!(sum19.format_human(), "n/a (19 samples)");
    }

    #[test]
    fn parse_since_handles_units_and_rejects_bad_input() {
        assert_eq!(parse_since("24h").unwrap(), Duration::hours(24));
        assert_eq!(parse_since("7d").unwrap(), Duration::days(7));
        assert_eq!(parse_since("2w").unwrap(), Duration::weeks(2));
        assert_eq!(parse_since("30m").unwrap(), Duration::minutes(30));
        assert!(parse_since("0d").is_err());
        assert!(parse_since("abc").is_err());
        assert!(parse_since("7x").is_err());
        assert!(parse_since("7é").is_err());
        assert!(parse_since("99999999999999999d").is_err());
    }

    #[test]
    fn failures_deduplicate_two_hop_save_run_command_and_exclude_child_exit() {
        let now = Utc::now();
        let build = vepo_core::events::EventBuild {
            sha: "1234567".into(),
            dirty: false,
        };
        let events = vec![
            // 2-hop chain: Save (HeadMoved) -> Run -> Command (HeadMoved)
            Event {
                schema: 1,
                time: now,
                build: build.clone(),
                repo_id: None,
                op_id: "cmd11111".into(),
                parent_op_id: None,
                kind: EventKind::Command {
                    command: vepo_core::events::CommandKind::Run,
                    slot_operation: None,
                    outcome: Outcome::HeadMoved,
                    duration_us: 5000,
                },
            },
            Event {
                schema: 1,
                time: now,
                build: build.clone(),
                repo_id: None,
                op_id: "run11111".into(),
                parent_op_id: Some("cmd11111".into()),
                kind: EventKind::Run {
                    total_us: 4000,
                    exec_us: 1000,
                    mount_us: 500,
                    warmth: RunWarmth::Warm,
                    context: RunContext::Projected,
                    leased: true,
                    capture: true,
                    exit_class: vepo_core::events::ExitClass::Zero,
                },
            },
            Event {
                schema: 1,
                time: now,
                build: build.clone(),
                repo_id: None,
                op_id: "sav11111".into(),
                parent_op_id: Some("run11111".into()),
                kind: EventKind::Save {
                    origin: vepo_core::events::SaveOrigin::LeaseCheckpoint,
                    outcome: Outcome::HeadMoved,
                    duration_us: 1000,
                    files_added: 0,
                    files_modified: 0,
                    files_deleted: 0,
                    tiers_by_lang: BTreeMap::new(),
                    large_change: false,
                    large_delete: false,
                },
            },
            // Child non-zero exit (`CommandFailed`) should not appear in vepo failures
            Event {
                schema: 1,
                time: now,
                build,
                repo_id: None,
                op_id: "cmd22222".into(),
                parent_op_id: None,
                kind: EventKind::Command {
                    command: vepo_core::events::CommandKind::Run,
                    slot_operation: None,
                    outcome: Outcome::CommandFailed,
                    duration_us: 2000,
                },
            },
        ];
        let report = build_stats_report(&events, "7d".into());
        assert_eq!(
            report.failures_by_category.get(&Outcome::HeadMoved),
            Some(&1)
        );
        assert_eq!(
            report.failures_by_category.get(&Outcome::CommandFailed),
            None
        );
        assert_eq!(report.failures_by_category.len(), 1);
    }

    #[test]
    fn build_filter_matches_current_bare_dirty_and_clean_selectors() {
        let cur_dirty = vepo_core::events::EventBuild {
            sha: "59db197".into(),
            dirty: true,
        };
        let cur_clean = vepo_core::events::EventBuild {
            sha: "59db197".into(),
            dirty: false,
        };
        let other = vepo_core::events::EventBuild {
            sha: "6d8ab0d".into(),
            dirty: true,
        };

        // `current` matches exact (sha, dirty) of running binary
        assert!(matches_build_filter(&cur_dirty, "current", &cur_dirty));
        assert!(!matches_build_filter(&cur_clean, "current", &cur_dirty));
        assert!(!matches_build_filter(&other, "current", &cur_dirty));
        assert_eq!(
            format_build_filter_label("current", &cur_dirty),
            "59db197-dirty"
        );
        assert_eq!(format_build_filter_label("current", &cur_clean), "59db197");

        // Bare SHA prefix matches both clean and dirty
        assert!(matches_build_filter(&cur_dirty, "59db", &cur_dirty));
        assert!(matches_build_filter(&cur_clean, "59db", &cur_dirty));
        assert!(!matches_build_filter(&other, "59db", &cur_dirty));

        // Explicit -dirty / -clean suffixes
        assert!(matches_build_filter(&cur_dirty, "59db-dirty", &cur_dirty));
        assert!(!matches_build_filter(&cur_clean, "59db-dirty", &cur_dirty));
        assert!(matches_build_filter(&cur_clean, "59db-clean", &cur_dirty));
        assert!(!matches_build_filter(&cur_dirty, "59db-clean", &cur_dirty));
    }
}

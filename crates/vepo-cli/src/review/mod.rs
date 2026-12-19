//! Dedicated Vepo code review workflow (`vepo review`).
mod contract;
mod engine;
mod runner;

use anyhow::Result;
use std::path::{Path, PathBuf};

#[derive(clap::Args, Debug, Clone)]
pub struct Args {
    /// Proposed change to review (Delta ref or full Delta ID)
    pub head: String,

    /// Base Git commit OID or ref (defaults to HEAD)
    #[arg(long)]
    pub base: Option<String>,

    /// Optional competing repair Delta ref(s) or ID(s) to evaluate and compare
    #[arg(long = "repair")]
    pub repairs: Vec<String>,

    /// Expected test name(s) that MUST execute and pass (prevents false passes)
    #[arg(long = "expect-test")]
    pub expect_tests: Vec<String>,

    /// Repeat the head in a fresh Cargo target (repairs always replay)
    #[arg(long)]
    pub replay_clean: bool,

    /// Oracle timeout per run in seconds (0 = no timeout)
    #[arg(long, default_value_t = 120)]
    pub timeout_secs: u64,

    /// New directory for report.json and replay.sh
    #[arg(long)]
    pub out: Option<PathBuf>,

    /// Emit machine-readable `vepo-review-v1` JSON to stdout
    #[arg(long)]
    pub json: bool,

    /// Trusted oracle command (`-- <cmd>...`)
    #[arg(last = true, required = true)]
    pub command: Vec<String>,
}

pub fn run(root: &Path, args: Args) -> Result<()> {
    let report = engine::execute_review(root, &args)?;
    if args.json {
        println!("{}", serde_json::to_string_pretty(&report)?);
    } else {
        println!(
            "Vepo Review {} ({})",
            report.review_id, report.schema_version
        );
        println!("  base:     {}", report.base_oid);
        println!("  head:     {} ({})", report.head_id, report.head_ref);
        println!("  target:   {}", report.target_observed);
        println!(
            "  status:   {} | decision: {} | approval_eligible: {}",
            report.execution_status, report.reviewer_decision, report.approval_eligible
        );
        if !report.approval_blockers.is_empty() {
            println!("  blockers: {}", report.approval_blockers.join("; "));
        }
        println!(
            "  coverage: {}/{} executed ({} passed, {} failed, {} inconclusive, {} replays)",
            report.coverage.executed_cells,
            report.coverage.requested_cells,
            report.coverage.passed_cells,
            report.coverage.failed_cells,
            report.coverage.inconclusive_cells,
            report.coverage.clean_cache_replays,
        );
        for f in &report.findings {
            println!(
                "  finding [{} / {}]: {} (expected: {})",
                f.severity, f.kind, f.observed, f.expected
            );
            if let Some(ref p) = f.path {
                println!("    at {}:{}", p, f.line.unwrap_or(1));
            }
            if let Some(ref rid) = f.smallest_verified_repair.repair_id {
                println!(
                    "    repair: {} (clean_replay={})",
                    rid, f.smallest_verified_repair.verified_on_clean_replay
                );
            }
        }
        println!("  summary:  {}", report.summary);
    }
    Ok(())
}

//! Early-cutoff DAG scheduler with CSE, O(k) Merkle input hashing, two-level singleflight,
//! and bounded worker pool.

use super::executor::{ComputeExecutor, StepEnv};
use super::key::{
    compute_input_digest, compute_key, recipe_digest_with_env, resolve_toolchain_with_path,
    BaseMerkleCache,
};
use super::singleflight::Singleflight;
use super::spec::{ComputePlan, ComputeSpec, InputSpec};
use super::store::{unix_now_secs, ActionRecord, CacheStats, ComputeStore};
use super::ComputeError;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;
use std::time::Instant;
use vepo_core::{CasStore, Delta, VepoStore};
use vepo_direct::VirtualView;

/// Outcome status for one step on one Delta.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum StepStatus {
    Executed,
    CacheHit,
    InflightCoalesced,
    EarlyCutoff,
    SkippedFailedDep,
}

/// Execution / cache report for one step on one Delta.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct StepReport {
    pub delta_id: String,
    pub step_name: String,
    pub compute_key: String,
    pub recipe_digest: String,
    pub input_digest: String,
    pub status: StepStatus,
    pub exit_code: i32,
    pub stdout: String,
    pub stderr: String,
    pub duration_ms: u64,
    pub cpu_ms: u64,
    pub artifact_digest: Option<String>,
}

/// Aggregate report across all Deltas and steps in a `run_batch` invocation.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BatchReport {
    pub reports: BTreeMap<String, Vec<StepReport>>,
    pub total_wall_ms: u64,
    pub total_cpu_ms: u64,
    pub executed_count: usize,
    pub cache_hit_count: usize,
    pub coalesced_count: usize,
    pub early_cutoff_count: usize,
    pub failed_count: usize,
}

#[derive(Debug, Clone)]
struct FlightOutcome {
    exit_code: i32,
    stdout: String,
    stderr: String,
    duration_ms: u64,
    cpu_ms: u64,
    artifact_digest: Option<String>,
}

/// Resolve all labels in one snapshot and keep their objects live through execution.
pub struct PinnedBatch<'a> {
    store: &'a VepoStore,
    _pins: vepo_core::store::ReadPins<'a>,
    deltas: Vec<(String, Delta)>,
}

impl<'a> PinnedBatch<'a> {
    pub fn resolve(store: &'a VepoStore, labels: &[String]) -> Result<Self, ComputeError> {
        let mut seen = HashSet::new();
        let names: Vec<_> = labels
            .iter()
            .map(String::as_str)
            .filter(|name| seen.insert(*name))
            .collect();
        let (inputs, pins) = store.retain_inputs(&names)?;
        let mut deltas = Vec::with_capacity(inputs.len());
        for (label, delta) in names.into_iter().zip(inputs) {
            if !delta.conflicts.is_empty() {
                return Err(ComputeError::InvalidPlan(format!(
                    "delta `{label}` ({}) has unresolved conflicts",
                    delta.id.short()
                )));
            }
            deltas.push((label.to_owned(), delta));
        }
        Ok(Self {
            store,
            _pins: pins,
            deltas,
        })
    }
}

/// Generalized Shared Computation Engine (Architecture A + O(k) Merkle Subtree Hashing).
pub struct ComputeEngine {
    repo_root: PathBuf,
    store: ComputeStore,
    singleflight: Singleflight<FlightOutcome>,
    executor: ComputeExecutor,
    merkle_cache: BaseMerkleCache,
}

impl ComputeEngine {
    /// Open (or initialize) the compute cache, artifact CAS, and CoW workspace pool for `repo_root`.
    pub fn open(repo_root: impl AsRef<Path>) -> Result<Self, ComputeError> {
        let repo_root = repo_root.as_ref().to_path_buf();
        let store = ComputeStore::open(&repo_root)?;
        let singleflight = Singleflight::new(store.compute_root());
        let executor = ComputeExecutor::new(&repo_root, store.compute_root())?;
        let merkle_cache = BaseMerkleCache::new();
        Ok(Self {
            repo_root,
            store,
            singleflight,
            executor,
            merkle_cache,
        })
    }

    pub fn store(&self) -> &ComputeStore {
        &self.store
    }

    pub fn merkle_cache(&self) -> &BaseMerkleCache {
        &self.merkle_cache
    }

    pub fn stats(&self) -> Result<CacheStats, ComputeError> {
        self.store.stats()
    }

    pub fn prune(&self, max_bytes: u64) -> Result<u64, ComputeError> {
        self.store.prune(max_bytes)
    }

    /// Execute a validated `ComputePlan` on a single Delta (named ref or Delta ID).
    pub fn run_plan(
        &self,
        vepo_store: &VepoStore,
        delta_id: &str,
        plan: &ComputePlan,
    ) -> Result<Vec<StepReport>, ComputeError> {
        let batch = self.run_batch(vepo_store, &[delta_id.to_string()], plan, 1)?;
        Ok(batch.reports.into_values().next().unwrap_or_default())
    }

    /// Execute a validated `ComputePlan` across multiple Deltas using a bounded thread pool
    /// of `jobs` workers with level-by-level CSE, two-level singleflight, O(k) Merkle hashing,
    /// and early cutoff.
    pub fn run_batch(
        &self,
        vepo_store: &VepoStore,
        delta_ids: &[String],
        plan: &ComputePlan,
        jobs: usize,
    ) -> Result<BatchReport, ComputeError> {
        let batch = PinnedBatch::resolve(vepo_store, delta_ids)?;
        self.run_pinned(&batch, plan, jobs)
    }

    pub fn run_pinned(
        &self,
        batch: &PinnedBatch<'_>,
        plan: &ComputePlan,
        jobs: usize,
    ) -> Result<BatchReport, ComputeError> {
        let _activity = self.store.acquire_activity_guard()?;
        let t0 = Instant::now();
        let topo_order = plan.validate()?;
        let levels = plan.step_levels(&topo_order);
        let max_level = levels.iter().copied().max().unwrap_or(0);

        let step_cacheable: HashMap<&str, bool> = plan
            .steps
            .iter()
            .map(|s| (s.name.as_str(), s.cacheable))
            .collect();

        // Pre-resolve toolchains and recipe digests once per step using a fresh
        // per-batch binary hash cache and each step's own environment PATH.
        let environments: Vec<_> = plan
            .steps
            .iter()
            .map(|step| self.executor.environment(step))
            .collect::<Result<_, _>>()?;
        let mut tc_batch_cache: HashMap<PathBuf, String> = HashMap::new();
        let mut recipe_digests: Vec<String> = vec![String::new(); plan.steps.len()];
        for &idx in &topo_order {
            let step = &plan.steps[idx];
            let env = &environments[idx];
            let tc_hashes = resolve_toolchain_with_path(
                &step.toolchain,
                env.get(std::ffi::OsStr::new("PATH")).map(|p| p.as_os_str()),
                &self.repo_root,
                &mut tc_batch_cache,
            )?;
            recipe_digests[idx] = recipe_digest_with_env(step, &tc_hashes, env)?;
        }

        let vepo_cas = batch.store.cas();
        let deltas = &batch.deltas;

        // Per-delta completed step reports keyed by step name.
        let delta_states: Vec<Mutex<HashMap<String, StepReport>>> = (0..deltas.len())
            .map(|_| Mutex::new(HashMap::new()))
            .collect();

        let worker_count = jobs.max(1);

        // Execute topological levels in order; within each level, all (delta, step) tasks
        // are independent and run concurrently across `worker_count` threads.
        for level in 0..=max_level {
            let level_steps: Vec<usize> = topo_order
                .iter()
                .copied()
                .filter(|&idx| levels[idx] == level)
                .collect();
            if level_steps.is_empty() {
                continue;
            }

            let mut tasks: Vec<(usize, usize)> =
                Vec::with_capacity(deltas.len() * level_steps.len());
            for d_idx in 0..deltas.len() {
                for &s_idx in &level_steps {
                    tasks.push((d_idx, s_idx));
                }
            }

            let next_task = AtomicUsize::new(0);
            let first_err: Mutex<Option<ComputeError>> = Mutex::new(None);
            let actual_workers = worker_count.min(tasks.len());

            std::thread::scope(|scope| {
                for _ in 0..actual_workers {
                    scope.spawn(|| loop {
                        if first_err
                            .lock()
                            .unwrap_or_else(|e| e.into_inner())
                            .is_some()
                        {
                            break;
                        }
                        let idx = next_task.fetch_add(1, Ordering::Relaxed);
                        if idx >= tasks.len() {
                            break;
                        }
                        let (d_idx, s_idx) = tasks[idx];
                        let delta = &deltas[d_idx].1;
                        let step = &plan.steps[s_idx];
                        let r_digest = &recipe_digests[s_idx];

                        let dep_reports: HashMap<String, StepReport> = {
                            let guard = delta_states[d_idx]
                                .lock()
                                .unwrap_or_else(|e| e.into_inner());
                            step.deps
                                .iter()
                                .filter_map(|dep| guard.get(dep).map(|r| (dep.clone(), r.clone())))
                                .collect()
                        };

                        match self.run_single_step(
                            vepo_cas,
                            delta,
                            step,
                            &environments[s_idx],
                            r_digest,
                            &dep_reports,
                            &step_cacheable,
                        ) {
                            Ok(report) => {
                                let mut guard = delta_states[d_idx]
                                    .lock()
                                    .unwrap_or_else(|e| e.into_inner());
                                guard.insert(step.name.clone(), report);
                            }
                            Err(e) => {
                                let mut err_slot =
                                    first_err.lock().unwrap_or_else(|e| e.into_inner());
                                if err_slot.is_none() {
                                    *err_slot = Some(e);
                                }
                                break;
                            }
                        }
                    });
                }
            });

            if let Some(err) = first_err.into_inner().unwrap_or_else(|e| e.into_inner()) {
                return Err(err);
            }
        }

        // Assemble final BatchReport in topological order per delta.
        let mut reports: BTreeMap<String, Vec<StepReport>> = BTreeMap::new();
        let mut total_cpu_ms = 0u64;
        let mut executed_count = 0usize;
        let mut cache_hit_count = 0usize;
        let mut coalesced_count = 0usize;
        let mut early_cutoff_count = 0usize;
        let mut failed_count = 0usize;

        for (d_idx, (delta_label, _)) in deltas.iter().enumerate() {
            let mut map = delta_states[d_idx]
                .lock()
                .unwrap_or_else(|e| e.into_inner());
            let mut ordered = Vec::with_capacity(topo_order.len());
            for &s_idx in &topo_order {
                let name = &plan.steps[s_idx].name;
                if let Some(rep) = map.remove(name) {
                    total_cpu_ms += rep.cpu_ms;
                    match rep.status {
                        StepStatus::Executed => executed_count += 1,
                        StepStatus::CacheHit => cache_hit_count += 1,
                        StepStatus::InflightCoalesced => coalesced_count += 1,
                        StepStatus::EarlyCutoff => early_cutoff_count += 1,
                        StepStatus::SkippedFailedDep => {}
                    }
                    if rep.exit_code != 0 {
                        failed_count += 1;
                    }
                    ordered.push(rep);
                }
            }
            reports.insert(delta_label.clone(), ordered);
        }

        Ok(BatchReport {
            reports,
            total_wall_ms: t0.elapsed().as_millis() as u64,
            total_cpu_ms,
            executed_count,
            cache_hit_count,
            coalesced_count,
            early_cutoff_count,
            failed_count,
        })
    }

    #[allow(clippy::too_many_arguments)]
    fn run_single_step(
        &self,
        vepo_cas: &CasStore,
        delta: &Delta,
        spec: &ComputeSpec,
        env: &StepEnv,
        r_digest: &str,
        dep_reports: &HashMap<String, StepReport>,
        step_cacheable: &HashMap<&str, bool>,
    ) -> Result<StepReport, ComputeError> {
        let mut upstream_artifacts: BTreeMap<String, String> = BTreeMap::new();
        let mut eligible_early_cutoff = false;
        for dep in &spec.deps {
            if let Some(dep_rep) = dep_reports.get(dep) {
                if dep_rep.exit_code != 0 {
                    return Ok(StepReport {
                        delta_id: delta.id.0.clone(),
                        step_name: spec.name.clone(),
                        compute_key: String::new(),
                        recipe_digest: r_digest.to_string(),
                        input_digest: String::new(),
                        status: StepStatus::SkippedFailedDep,
                        exit_code: -1,
                        stdout: String::new(),
                        stderr: format!(
                            "skipped because upstream dependency {:?} failed (exit {})",
                            dep, dep_rep.exit_code
                        ),
                        duration_ms: 0,
                        cpu_ms: 0,
                        artifact_digest: None,
                    });
                }
                let dep_is_cacheable = step_cacheable.get(dep.as_str()).copied().unwrap_or(true);
                if let Some(ref art) = dep_rep.artifact_digest {
                    upstream_artifacts.insert(dep.clone(), art.clone());
                    // EarlyCutoff applies ONLY when an upstream cacheable dep actually
                    // produced an artifact via fresh execution (or in-flight coalescing)
                    // in this batch, yet the downstream key still matched a prior cache entry.
                    if dep_is_cacheable
                        && matches!(
                            dep_rep.status,
                            StepStatus::Executed | StepStatus::InflightCoalesced
                        )
                    {
                        eligible_early_cutoff = true;
                    }
                }
            }
        }

        let view = VirtualView::for_delta(&self.repo_root, delta, vepo_cas);

        // Fast-path observed-input trace matching when InputSpec::Observed is configured.
        if spec.cacheable {
            if let InputSpec::Observed { .. } = &spec.inputs {
                if let Some(hit) =
                    self.try_observed_cache_hit(&view, spec, r_digest, &upstream_artifacts)?
                {
                    let status = if eligible_early_cutoff {
                        StepStatus::EarlyCutoff
                    } else {
                        StepStatus::CacheHit
                    };
                    return Ok(StepReport {
                        delta_id: delta.id.0.clone(),
                        step_name: spec.name.clone(),
                        compute_key: hit.compute_key,
                        recipe_digest: hit.recipe_digest,
                        input_digest: hit.input_digest,
                        status,
                        exit_code: hit.exit_code,
                        stdout: hit.stdout,
                        stderr: hit.stderr,
                        duration_ms: 0,
                        cpu_ms: 0,
                        artifact_digest: hit.artifact_digest,
                    });
                }
            }
        }

        // O(k) Adaptive Merkle Subtree Input Hashing (base-OID-independent).
        let in_digest = self.merkle_cache.compute_input_digest(
            &self.repo_root,
            delta,
            vepo_cas,
            &spec.inputs,
            &upstream_artifacts,
        )?;
        let c_key = compute_key(r_digest, &in_digest);

        if !spec.cacheable {
            let out = self.executor.execute_with_env(
                &view,
                spec,
                env,
                &upstream_artifacts,
                self.store.cas(),
            )?;
            return Ok(StepReport {
                delta_id: delta.id.0.clone(),
                step_name: spec.name.clone(),
                compute_key: c_key,
                recipe_digest: r_digest.to_string(),
                input_digest: in_digest,
                status: StepStatus::Executed,
                exit_code: out.exit_code,
                stdout: out.stdout,
                stderr: out.stderr,
                duration_ms: out.duration_ms,
                cpu_ms: out.cpu_ms,
                artifact_digest: out.artifact_digest,
            });
        }

        // Lock-free fast path: check SQLite WAL cache before touching singleflight.
        if let Some(hit) = self.store.lookup(&c_key)? {
            let status = if eligible_early_cutoff {
                StepStatus::EarlyCutoff
            } else {
                StepStatus::CacheHit
            };
            return Ok(StepReport {
                delta_id: delta.id.0.clone(),
                step_name: spec.name.clone(),
                compute_key: c_key,
                recipe_digest: r_digest.to_string(),
                input_digest: in_digest,
                status,
                exit_code: hit.exit_code,
                stdout: hit.stdout,
                stderr: hit.stderr,
                duration_ms: 0,
                cpu_ms: 0,
                artifact_digest: hit.artifact_digest,
            });
        }

        // Cache miss: enter two-level singleflight.
        let sf_res = self.singleflight.run(
            &c_key,
            || {
                Ok(self.store.lookup(&c_key)?.map(|rec| FlightOutcome {
                    exit_code: rec.exit_code,
                    stdout: rec.stdout,
                    stderr: rec.stderr,
                    duration_ms: 0,
                    cpu_ms: 0,
                    artifact_digest: rec.artifact_digest,
                }))
            },
            || {
                let out = self.executor.execute_with_env(
                    &view,
                    spec,
                    env,
                    &upstream_artifacts,
                    self.store.cas(),
                )?;
                if out.exit_code == 0 {
                    let now = unix_now_secs();
                    let record = ActionRecord {
                        compute_key: c_key.clone(),
                        recipe_digest: r_digest.to_string(),
                        input_digest: in_digest.clone(),
                        observed_json: None,
                        artifact_digest: out.artifact_digest.clone(),
                        exit_code: out.exit_code,
                        stdout: out.stdout.clone(),
                        stderr: out.stderr.clone(),
                        duration_ms: out.duration_ms,
                        cpu_ms: out.cpu_ms,
                        producer_delta: delta.id.0.clone(),
                        created_at: now,
                        last_used_at: now,
                        hit_count: 0,
                    };
                    self.store.insert(&record)?;
                }
                Ok(FlightOutcome {
                    exit_code: out.exit_code,
                    stdout: out.stdout,
                    stderr: out.stderr,
                    duration_ms: out.duration_ms,
                    cpu_ms: out.cpu_ms,
                    artifact_digest: out.artifact_digest,
                })
            },
        )?;

        let status = if sf_res.coalesced {
            StepStatus::InflightCoalesced
        } else {
            StepStatus::Executed
        };
        let (duration_ms, cpu_ms) = if sf_res.coalesced {
            (0, 0)
        } else {
            (sf_res.value.duration_ms, sf_res.value.cpu_ms)
        };

        Ok(StepReport {
            delta_id: delta.id.0.clone(),
            step_name: spec.name.clone(),
            compute_key: c_key,
            recipe_digest: r_digest.to_string(),
            input_digest: in_digest,
            status,
            exit_code: sf_res.value.exit_code,
            stdout: sf_res.value.stdout,
            stderr: sf_res.value.stderr,
            duration_ms,
            cpu_ms,
            artifact_digest: sf_res.value.artifact_digest,
        })
    }

    fn try_observed_cache_hit(
        &self,
        view: &VirtualView<'_>,
        spec: &ComputeSpec,
        r_digest: &str,
        upstream_artifacts: &BTreeMap<String, String>,
    ) -> Result<Option<ActionRecord>, ComputeError> {
        let candidates = self.store.lookup_by_recipe(r_digest, 32)?;
        for cand in candidates {
            let Some(ref obs_json) = cand.observed_json else {
                continue;
            };
            let Ok(obs_paths) = serde_json::from_str::<BTreeSet<String>>(obs_json) else {
                continue;
            };
            let cand_in =
                compute_input_digest(view, &spec.inputs, upstream_artifacts, Some(&obs_paths))?;
            let cand_key = compute_key(r_digest, &cand_in);
            if cand_key == cand.compute_key {
                if let Some(hit) = self.store.lookup(&cand_key)? {
                    return Ok(Some(hit));
                }
            }
        }
        Ok(None)
    }
}

//! Early-cutoff DAG scheduler with CSE, O(k) Merkle input hashing, two-level singleflight,
//! and bounded worker pool.

use super::executor::{ComputeExecutor, ExecOutcome};
use super::key::{
    compute_input_digest, compute_key, recipe_digest, resolve_toolchain_with_env, BaseMerkleCache,
};
use super::singleflight::Singleflight;
use super::spec::{ComputePlan, ComputeSpec, InputSpec, StepGraph};
use super::store::{unix_now_secs, ActionRecord, CacheStats, ComputeStore};
use super::ComputeError;
use serde::{Deserialize, Serialize};
use std::cell::LazyCell;
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet, VecDeque};
use std::path::{Path, PathBuf};
use std::sync::atomic::AtomicBool;
use std::sync::{Arc, Condvar, Mutex};
use std::time::Instant;
use vepo_core::{CasStore, Delta, VepoStore};
use vepo_direct::VirtualView;

/// Outcome status for one step on one Delta.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum StepStatus {
    Executed,
    CacheHit,
    /// A completed success in this invocation, never a persistent action hit.
    BatchHit,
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

type StepObserver<'a> = dyn Fn(&str, &StepReport) -> Result<(), ComputeError> + Sync + 'a;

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
        Self::from_inputs(store, names.into_iter().map(str::to_owned), inputs, pins)
    }

    /// Resolve only within the retained group. Labels identify reports, never
    /// ordinary refs. The reader pin keeps inherited blobs live if the group
    /// is dropped while the engine runs the in-memory children.
    pub fn resolve_group(
        store: &'a VepoStore,
        group: &str,
        labels: &[String],
    ) -> Result<Self, ComputeError> {
        let (inputs, pins) = store.retain_variant_inputs(group, labels)?;
        Self::from_inputs(store, labels.iter().cloned(), inputs, pins)
    }

    /// Pin all retained choices in group order without resolving their labels as refs.
    pub fn resolve_all_choices(store: &'a VepoStore, group: &str) -> Result<Self, ComputeError> {
        let (deltas, pins) = store.retain_variant_group(group)?;
        Self::from_deltas(store, deltas, pins)
    }

    fn from_inputs(
        store: &'a VepoStore,
        labels: impl ExactSizeIterator<Item = String>,
        inputs: Vec<Delta>,
        pins: vepo_core::store::ReadPins<'a>,
    ) -> Result<Self, ComputeError> {
        if inputs.len() != labels.len() {
            return Err(ComputeError::InvalidPlan(
                "pinned inputs do not match the requested labels".into(),
            ));
        }
        Self::from_deltas(store, labels.zip(inputs).collect(), pins)
    }

    fn from_deltas(
        store: &'a VepoStore,
        deltas: Vec<(String, Delta)>,
        pins: vepo_core::store::ReadPins<'a>,
    ) -> Result<Self, ComputeError> {
        for (label, delta) in &deltas {
            if delta.has_conflicts() {
                return Err(ComputeError::InvalidPlan(format!(
                    "delta `{label}` ({}) has unresolved conflicts",
                    delta.id.short()
                )));
            }
        }
        Ok(Self {
            store,
            _pins: pins,
            deltas,
        })
    }

    // Native compute resolves user labels with the store's normal name-first
    // semantics. Virtual execution also receives immutable IDs from verification,
    // so reject any full ID that resolved to a different revision before work.
    pub(super) fn validate_virtual_ids(&self) -> Result<(), ComputeError> {
        for (label, delta) in &self.deltas {
            if label.len() == 64
                && label.bytes().all(|b| b.is_ascii_hexdigit())
                && label != delta.id.as_str()
            {
                return Err(ComputeError::InvalidPlan(format!(
                    "a Delta ref shadows immutable input ID {label}"
                )));
            }
        }
        Ok(())
    }
}

enum Executor {
    Native(ComputeExecutor),
    Selected(ComputeExecutor),
    #[cfg(target_os = "linux")]
    Virtual(super::virtual_runner::VirtualRunner),
}

impl Executor {
    fn cacheable(&self, step: &ComputeSpec) -> bool {
        match self {
            Self::Native(_) | Self::Selected(_) => step.cacheable,
            #[cfg(target_os = "linux")]
            Self::Virtual(_) => super::key::virtual_cacheable(step),
        }
    }
}

#[cfg(target_os = "macos")]
pub(super) fn warm_program_name(argv0: &str) -> Result<&str, ComputeError> {
    argv0
        .strip_prefix("./")
        .filter(|name| {
            !matches!(*name, "" | "." | "..")
                && name
                    .bytes()
                    .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'.' | b'-' | b'_'))
        })
        .ok_or_else(|| {
            ComputeError::InvalidPlan(
                "warm-program step requires a direct ./NAME command with a single ASCII basename"
                    .into(),
            )
        })
}

/// Generalized Shared Computation Engine (Architecture A + O(k) Merkle Subtree Hashing).
pub struct ComputeEngine {
    repo_root: PathBuf,
    store: ComputeStore,
    singleflight: Singleflight<FlightOutcome>,
    executor: Executor,
    merkle_cache: BaseMerkleCache,
    batch_only: HashSet<String>,
    #[cfg(not(target_os = "macos"))]
    warm_programs_requested: bool,
}

type Task = (usize, usize);

enum Progress {
    Deferred,
    Reported,
}

struct Queue {
    ready: VecDeque<Task>,
    deliveries: VecDeque<(Task, Arc<StepReport>, StepStatus)>,
    flights: HashMap<String, Vec<Task>>,
    batch_success: HashMap<String, Arc<StepReport>>,
    remaining: Vec<Vec<usize>>,
    unfinished: usize,
    error: Option<ComputeError>,
}

/// An identical miss in this batch needs a report, not a blocked worker.
/// Other batches and processes still use the engine's singleflight locks.
struct Dispatch<'a> {
    queue: &'a Mutex<Queue>,
    wake: &'a Condvar,
    task: Task,
}

impl Dispatch<'_> {
    fn defer_duplicate(&self, key: &str, batch_only: bool) -> bool {
        let mut queue = self.queue.lock().unwrap_or_else(|e| e.into_inner());
        if batch_only {
            if let Some(hit) = queue.batch_success.get(key).cloned() {
                queue
                    .deliveries
                    .push_back((self.task, hit, StepStatus::BatchHit));
                return true;
            }
        }
        if let Some(waiters) = queue.flights.get_mut(key) {
            waiters.push(self.task);
            return true;
        }
        queue.flights.insert(key.to_owned(), Vec::new());
        false
    }

    fn release(&self, key: &str, report: &StepReport, batch_only: bool) {
        // Admit future matches and detach existing waiters in one critical section.
        let success = (batch_only && report.exit_code == 0).then(|| Arc::new(report.clone()));
        let mut queue = self.queue.lock().unwrap_or_else(|e| e.into_inner());
        let waiters = queue.flights.remove(key).expect("registered flight");
        if let Some(hit) = &success {
            queue.batch_success.insert(key.to_owned(), hit.clone());
        }
        drop(queue);
        if !waiters.is_empty() {
            // Observers may wait for another label's successor. Make its
            // delivery runnable before invoking even the leader's observer.
            let shared = success.unwrap_or_else(|| Arc::new(report.clone()));
            self.queue
                .lock()
                .unwrap_or_else(|e| e.into_inner())
                .deliveries
                .extend(
                    waiters
                        .into_iter()
                        .map(|task| (task, shared.clone(), StepStatus::InflightCoalesced)),
                );
            self.wake.notify_all();
        }
    }
}

/// A Delta releases its own successors as soon as their last input report
/// has been stored. A failed action still produces a report, so its descendants
/// can emit SkippedFailedDep. Infrastructure or observer errors stop dispatch.
fn run_ready(
    graph: &StepGraph,
    deltas: usize,
    jobs: usize,
    run: impl Fn(Dispatch<'_>, Option<(Arc<StepReport>, StepStatus)>) -> Result<Progress, ComputeError>
        + Sync,
) -> Result<(), ComputeError> {
    let roots: Vec<_> = graph
        .order
        .iter()
        .copied()
        .filter(|&step| graph.dependencies[step] == 0)
        .collect();
    let workers = if jobs <= roots.len() * deltas {
        jobs
    } else {
        jobs.min(deltas * graph.worker_bound())
    };
    let queue = Mutex::new(Queue {
        ready: (0..deltas)
            .flat_map(|d| roots.iter().map(move |&s| (d, s)))
            .collect(),
        flights: HashMap::new(),
        batch_success: HashMap::new(),
        deliveries: VecDeque::new(),
        remaining: vec![graph.dependencies.clone(); deltas],
        unfinished: deltas * graph.order.len(),
        error: None,
    });
    let wake = Condvar::new();
    // A panicking observer must not strand workers waiting for a report
    // that will never arrive. The scoped thread still propagates the panic.
    struct WakeOnPanic<'a>(&'a Mutex<Queue>, &'a Condvar);
    impl Drop for WakeOnPanic<'_> {
        fn drop(&mut self) {
            if std::thread::panicking() {
                let mut q = self.0.lock().unwrap_or_else(|e| e.into_inner());
                q.error = Some(ComputeError::Execution("compute worker panicked".into()));
                self.1.notify_all();
            }
        }
    }

    std::thread::scope(|scope| {
        for _ in 0..workers {
            if let Err(err) = std::thread::Builder::new().spawn_scoped(scope, || {
                let _guard = WakeOnPanic(&queue, &wake);
                let mut q = queue.lock().unwrap_or_else(|e| e.into_inner());
                while q.unfinished > 0 && q.error.is_none() {
                    let ((d, s), shared) =
                        if let Some((task, report, status)) = q.deliveries.pop_front() {
                            (task, Some((report, status)))
                        } else if let Some(task) = q.ready.pop_front() {
                            (task, None)
                        } else {
                            q = wake.wait(q).unwrap_or_else(|e| e.into_inner());
                            continue;
                        };
                    drop(q);
                    let result = run(
                        Dispatch {
                            queue: &queue,
                            wake: &wake,
                            task: (d, s),
                        },
                        shared,
                    );
                    q = queue.lock().unwrap_or_else(|e| e.into_inner());
                    match result {
                        Ok(Progress::Deferred) => continue,
                        Ok(Progress::Reported) => {}
                        Err(err) => {
                            q.error.get_or_insert(err);
                            wake.notify_all();
                            break;
                        }
                    }
                    q.unfinished -= 1;
                    let mut released = 0;
                    for &next in &graph.dependents[s] {
                        q.remaining[d][next] -= 1;
                        if q.remaining[d][next] == 0 {
                            q.ready.push_back((d, next));
                            released += 1;
                        }
                    }
                    // This worker can take the first newly ready task.
                    if q.unfinished == 0 || released > 1 {
                        wake.notify_all();
                    }
                }
            }) {
                let mut q = queue.lock().unwrap_or_else(|e| e.into_inner());
                q.error.get_or_insert(ComputeError::Io(err));
                wake.notify_all();
                break;
            }
        }
    });
    match queue.into_inner().unwrap_or_else(|e| e.into_inner()).error {
        Some(err) => Err(err),
        None => Ok(()),
    }
}

impl ComputeEngine {
    /// Open (or initialize) the compute cache, artifact CAS, and CoW workspace pool for `repo_root`.
    pub fn open(repo_root: impl AsRef<Path>) -> Result<Self, ComputeError> {
        Self::open_with(repo_root.as_ref(), |repo, root| {
            ComputeExecutor::new(repo, root).map(Executor::Native)
        })
    }

    /// Run trusted native commands with only the declared source tree and dependencies.
    /// This limits workspace contents, not access to the host.
    pub fn open_selected(repo_root: impl AsRef<Path>) -> Result<Self, ComputeError> {
        Self::open_with(repo_root.as_ref(), |repo, root| {
            ComputeExecutor::new(repo, root).map(Executor::Selected)
        })
    }

    /// Use the process temporary directory for disposable selected workspaces.
    /// The shared MCP listener inherits a private directory from its guardian,
    /// which can then clean up even when the listener cannot run destructors.
    /// Cache records and artifacts stay in the regular repository store.
    pub fn open_selected_temporary(repo_root: impl AsRef<Path>) -> Result<Self, ComputeError> {
        Self::open_with(repo_root.as_ref(), |repo, root| {
            let mut executor = ComputeExecutor::new(repo, root)?;
            executor.jobs_dir = std::env::temp_dir();
            Ok(Executor::Selected(executor))
        })
    }

    fn selected_repo(&self) -> Result<vepo_direct::PinnedRepo<'_>, ComputeError> {
        vepo_direct::PinnedRepo::open(&self.repo_root)
            .map_err(|e| ComputeError::Execution(format!("opening selected inputs: {e}")))
    }

    /// Require Linux FUSE, including for warm hits. Never construct a CoW executor
    /// or fall back to native execution if the virtual backend is unavailable.
    pub fn open_virtual(repo_root: impl AsRef<Path>) -> Result<Self, ComputeError> {
        #[cfg(target_os = "linux")]
        {
            Self::open_with(repo_root.as_ref(), |repo, root| {
                super::virtual_runner::VirtualRunner::open(repo, root).map(Executor::Virtual)
            })
        }
        #[cfg(not(target_os = "linux"))]
        {
            let _ = repo_root;
            Err(ComputeError::Execution(
                "virtual compute requires Linux FUSE".into(),
            ))
        }
    }

    fn open_with(
        repo_root: &Path,
        open_executor: impl FnOnce(&Path, &Path) -> Result<Executor, ComputeError>,
    ) -> Result<Self, ComputeError> {
        let repo_root = repo_root.to_path_buf();
        let store = ComputeStore::open(&repo_root)?;
        let singleflight = Singleflight::new(store.compute_root());
        let executor = open_executor(&repo_root, store.compute_root())?;
        let merkle_cache = BaseMerkleCache::new();
        Ok(Self {
            repo_root,
            store,
            singleflight,
            executor,
            merkle_cache,
            batch_only: HashSet::new(),
            #[cfg(not(target_os = "macos"))]
            warm_programs_requested: false,
        })
    }

    /// Limit named deterministic steps to reuse within one invocation.
    /// Each batch has its own queue, including concurrent calls on this engine.
    /// Declared output files still go through the normal artifact store.
    pub fn with_batch_only_steps(mut self, names: Vec<String>) -> Self {
        self.batch_only = names.into_iter().collect();
        self
    }

    /// Execute named steps directly from their sole dependency's program.
    /// Unsupported hosts must refuse the request even on a warm cache hit.
    pub fn with_warm_program_steps(mut self, names: Vec<String>) -> Self {
        #[cfg(target_os = "macos")]
        {
            let (Executor::Native(native) | Executor::Selected(native)) = &mut self.executor;
            native.warm_programs = names.into_iter().collect();
        }
        #[cfg(not(target_os = "macos"))]
        {
            self.warm_programs_requested = !names.is_empty();
        }
        self
    }

    #[cfg(target_os = "macos")]
    fn validate_warm_programs(&self, plan: &ComputePlan) -> Result<(), ComputeError> {
        let (Executor::Native(native) | Executor::Selected(native)) = &self.executor;
        if !native.warm_programs.is_empty() && !super::executor::macos_seatbelt_available() {
            return Err(ComputeError::InvalidPlan(
                "warm-program steps require macOS Seatbelt".into(),
            ));
        }
        for name in &native.warm_programs {
            let step = plan.steps.iter().find(|s| &s.name == name).ok_or_else(|| {
                ComputeError::InvalidPlan(format!("unknown warm-program step {name:?}"))
            })?;
            let [dep] = step.deps.as_slice() else {
                return Err(ComputeError::InvalidPlan(format!(
                    "warm-program step {name:?} requires exactly one dependency"
                )));
            };
            // graph() already checked nonempty commands and unique step names.
            let program = warm_program_name(&step.command[0])?;
            if !plan.steps.iter().any(|producer| {
                &producer.name == dep && producer.outputs.iter().any(|root| root == program)
            }) {
                return Err(ComputeError::InvalidPlan(format!(
                    "warm-program step {name:?} requires {program:?} as an exact output root of {dep:?}"
                )));
            }
        }
        Ok(())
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
        self.run_plan_with_cancel(vepo_store, delta_id, plan, None)
    }

    /// Cancellation stops new work and interrupts virtual sandbox execution.
    /// Native commands already running finish before the batch returns.
    pub fn run_plan_with_cancel(
        &self,
        vepo_store: &VepoStore,
        delta_id: &str,
        plan: &ComputePlan,
        cancel: Option<&AtomicBool>,
    ) -> Result<Vec<StepReport>, ComputeError> {
        super::check_cancelled(cancel)?;
        let inputs = PinnedBatch::resolve(vepo_store, &[delta_id.to_string()])?;
        let batch = self.run_pinned_inner(&inputs, plan, 1, cancel, None)?;
        Ok(batch.reports.into_values().next().unwrap_or_default())
    }

    /// Execute a validated `ComputePlan` across multiple Deltas using a bounded thread pool
    /// of `jobs` workers with dependency-driven scheduling, two-level singleflight, O(k) Merkle hashing,
    /// and early cutoff. Virtual executions also share four cross-process lanes
    /// per compute root. Hits and singleflight waiters never reserve a lane.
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
        self.run_pinned_inner(batch, plan, jobs, None, None)
    }

    /// Observe each completed step, including hits, failures and skipped steps,
    /// before making its dependents ready. The first argument is the
    /// requested label. Use the report's pinned `delta_id` for attribution.
    ///
    /// Workers may call the observer concurrently, without holding the results
    /// lock. Keep it short and avoid pruning the active cache. An observer
    /// error fails the batch. In-flight steps can still report, so only a
    /// successful return establishes that the stream is complete.
    pub fn run_pinned_observed(
        &self,
        batch: &PinnedBatch<'_>,
        plan: &ComputePlan,
        jobs: usize,
        observe: impl Fn(&str, &StepReport) -> Result<(), ComputeError> + Sync,
    ) -> Result<BatchReport, ComputeError> {
        self.run_pinned_inner(batch, plan, jobs, None, Some(&observe))
    }

    fn run_pinned_inner(
        &self,
        batch: &PinnedBatch<'_>,
        plan: &ComputePlan,
        jobs: usize,
        cancel: Option<&AtomicBool>,
        observe: Option<&StepObserver<'_>>,
    ) -> Result<BatchReport, ComputeError> {
        #[cfg(not(target_os = "macos"))]
        if self.warm_programs_requested {
            return Err(ComputeError::InvalidPlan(
                "warm-program steps require macOS Seatbelt".into(),
            ));
        }
        let _activity = self.store.activity_guard(cancel)?;
        // Virtual mounts independently authenticate every lazily opened file.
        let verification = match &self.executor {
            Executor::Native(_) => None,
            Executor::Selected(_) => {
                batch.validate_virtual_ids()?;
                if plan
                    .steps
                    .iter()
                    .any(|step| matches!(step.inputs, InputSpec::Observed { .. }))
                {
                    return Err(ComputeError::InvalidPlan(
                        "selected inputs do not support Observed".into(),
                    ));
                }
                // A warm verdict or follower can skip materialization entirely.
                // Validate even excluded paths once per distinct revision before scheduling.
                let repo = self.selected_repo()?;
                let mut validated = HashSet::new();
                for (_, delta) in &batch.deltas {
                    super::check_cancelled(cancel)?;
                    if !validated.insert(delta.id.as_str()) {
                        continue;
                    }
                    let oid = &delta.base.git_oid;
                    if !matches!(oid.len(), 40 | 64) || !super::key::is_pinned_git_oid(oid) {
                        return Err(ComputeError::InvalidPlan(
                            "selected inputs require a pinned Git base".into(),
                        ));
                    }
                    repo.view(delta, batch.store.cas())?;
                }
                None
            }
            #[cfg(target_os = "linux")]
            Executor::Virtual(_) => {
                batch.validate_virtual_ids()?;
                Some(&_activity)
            }
        };
        let t0 = Instant::now();
        let graph = plan.graph(verification.is_some())?;
        #[cfg(target_os = "macos")]
        self.validate_warm_programs(plan)?;
        let topo_order = &graph.order;

        let step_cacheable: HashMap<&str, bool> = plan
            .steps
            .iter()
            .map(|s| (s.name.as_str(), self.executor.cacheable(s)))
            .collect();

        for name in &self.batch_only {
            let step = plan.steps.iter().find(|s| &s.name == name).ok_or_else(|| {
                ComputeError::InvalidPlan(format!("unknown batch-only step {name:?}"))
            })?;
            if !self.executor.cacheable(step) || matches!(step.inputs, InputSpec::Observed { .. }) {
                return Err(ComputeError::InvalidPlan(format!(
                    "batch-only step {name:?} requires a cacheable action with explicit inputs"
                )));
            }
        }

        // Pre-resolve toolchains and recipe digests once per step using a fresh
        // per-batch binary hash cache and each step's own environment PATH.
        let mut tc_batch_cache: HashMap<PathBuf, String> = HashMap::new();
        let mut recipe_digests: Vec<String> = vec![String::new(); plan.steps.len()];
        for &idx in topo_order {
            super::check_cancelled(cancel)?;
            let step = &plan.steps[idx];
            recipe_digests[idx] = match &self.executor {
                Executor::Native(native) | Executor::Selected(native) => {
                    let tc_hashes = resolve_toolchain_with_env(
                        &step.toolchain,
                        &step.env,
                        &self.repo_root,
                        &mut tc_batch_cache,
                    )?;
                    let mut digest = recipe_digest(step, &tc_hashes)?;
                    if matches!(self.executor, Executor::Selected(_)) {
                        // Even FullTree can differ from a clone in filesystem metadata.
                        let mut h = blake3::Hasher::new();
                        h.update(b"vepo.compute.recipe.native-selected.v1\0");
                        h.update(digest.as_bytes());
                        digest = h.finalize().to_hex().to_string();
                    }
                    if native.warm_programs.contains(&step.name) {
                        // Preserve the workspace domain as well as the program's launch mode.
                        let mut h = blake3::Hasher::new();
                        h.update(b"vepo.compute.recipe.warm-program.v1\0");
                        h.update(digest.as_bytes());
                        digest = h.finalize().to_hex().to_string();
                    }
                    digest
                }
                #[cfg(target_os = "linux")]
                Executor::Virtual(_) => {
                    super::key::virtual_recipe_digest(step, &self.repo_root, &mut tc_batch_cache)?
                }
            };
        }

        let deltas = &batch.deltas;
        // Streaming and cancellable calls retain their ordinary scheduling.
        // Only dependency-free steps are guaranteed ready for every Delta.
        if matches!(self.executor, Executor::Selected(_))
            && cancel.is_none()
            && observe.is_none()
            && plan.steps.len() > 1
        {
            if let Some((_, first)) = deltas.first() {
                let oid = &first.base.git_oid;
                if deltas.iter().all(|(_, delta)| &delta.base.git_oid == oid) {
                    let inputs = topo_order
                        .iter()
                        .copied()
                        .filter(|&idx| graph.dependencies[idx] == 0)
                        .map(|idx| &plan.steps[idx].inputs);
                    self.merkle_cache
                        .prime_selected(&self.repo_root, oid, inputs);
                }
            }
        }
        let vepo_cas = batch.store.cas();
        #[cfg(target_os = "linux")]
        let vepo_dir = batch.store.vepo_dir();
        #[cfg(target_os = "linux")]
        let installations = super::deps::Installations::default();

        // Per-delta completed step reports keyed by step name.
        let delta_states: Vec<Mutex<HashMap<String, StepReport>>> = (0..deltas.len())
            .map(|_| Mutex::new(HashMap::new()))
            .collect();

        let worker_count = jobs.max(1);
        #[cfg(target_os = "linux")]
        let worker_count = match &self.executor {
            Executor::Native(_) | Executor::Selected(_) => worker_count,
            Executor::Virtual(_) => worker_count.min(lanes::LIMIT),
        };

        run_ready(&graph, deltas.len(), worker_count, |dispatch, shared| {
            let (d_idx, s_idx) = dispatch.task;
            let (label, delta) = &deltas[d_idx];
            let step = &plan.steps[s_idx];
            let report = if let Some((shared, status)) = shared {
                if self.batch_only.contains(&step.name) {
                    if let Some(digest) = &shared.artifact_digest {
                        self.store.cas().verify_artifact(digest)?;
                    }
                }
                // Names and revision IDs are not part of the action key.
                StepReport {
                    delta_id: delta.id.0.clone(),
                    step_name: step.name.clone(),
                    status,
                    duration_ms: 0,
                    cpu_ms: 0,
                    ..Arc::unwrap_or_clone(shared)
                }
            } else if let Some(report) = self.run_single_step(
                ((worker_count > 1 && cancel.is_none()) || self.batch_only.contains(&step.name))
                    .then_some(&dispatch),
                cancel,
                verification,
                vepo_cas,
                #[cfg(target_os = "linux")]
                vepo_dir,
                #[cfg(target_os = "linux")]
                &installations,
                delta,
                step,
                &recipe_digests[s_idx],
                &delta_states[d_idx],
                &step_cacheable,
            )? {
                report
            } else {
                return Ok(Progress::Deferred);
            };
            if let Some(observe) = observe {
                observe(label, &report)?;
            }
            delta_states[d_idx]
                .lock()
                .unwrap_or_else(|e| e.into_inner())
                .insert(step.name.clone(), report);
            Ok(Progress::Reported)
        })?;

        super::check_cancelled(cancel)?;
        // Assemble final BatchReport in topological order per delta.
        let mut reports: BTreeMap<String, Vec<StepReport>> = BTreeMap::new();
        let mut total_cpu_ms = 0u64;
        let mut executed_count = 0usize;
        let mut cache_hit_count = 0usize;
        let mut coalesced_count = 0usize;
        let mut early_cutoff_count = 0usize;
        let mut failed_count = 0usize;

        for ((delta_label, _), state) in deltas.iter().zip(delta_states) {
            let mut map = state.into_inner().unwrap_or_else(|e| e.into_inner());
            let mut ordered = Vec::with_capacity(topo_order.len());
            for &s_idx in topo_order {
                let name = &plan.steps[s_idx].name;
                if let Some(rep) = map.remove(name) {
                    total_cpu_ms += rep.cpu_ms;
                    match rep.status {
                        StepStatus::Executed => executed_count += 1,
                        StepStatus::CacheHit | StepStatus::BatchHit => cache_hit_count += 1,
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
        dispatch: Option<&Dispatch<'_>>,
        cancel: Option<&AtomicBool>,
        verification: Option<&super::store::StoreActivityGuard>,
        vepo_cas: &CasStore,
        #[cfg(target_os = "linux")] vepo_dir: &Path,
        #[cfg(target_os = "linux")] installations: &super::deps::Installations,
        delta: &Delta,
        spec: &ComputeSpec,
        r_digest: &str,
        state: &Mutex<HashMap<String, StepReport>>,
        step_cacheable: &HashMap<&str, bool>,
    ) -> Result<Option<StepReport>, ComputeError> {
        super::check_cancelled(cancel)?;
        let mut upstream_artifacts: BTreeMap<String, String> = BTreeMap::new();
        let mut eligible_early_cutoff = false;
        // Borrow completed reports only long enough to collect dependency
        // metadata. Never clone logs per edge or hold the lock during I/O.
        if !spec.deps.is_empty() {
            let dep_reports = state.lock().unwrap_or_else(|e| e.into_inner());
            for dep in &spec.deps {
                let dep_rep = dep_reports.get(dep).ok_or_else(|| {
                    ComputeError::Execution(format!("missing completed dependency {dep:?}"))
                })?;
                if dep_rep.exit_code != 0 {
                    return Ok(Some(StepReport {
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
                    }));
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

        // Selected execution builds a pinned view. Other executors need this
        // operation index only for a usable observed trace or actual execution.
        let view = LazyCell::new(|| VirtualView::for_delta(&self.repo_root, delta, vepo_cas));

        #[cfg(target_os = "linux")]
        if matches!(self.executor, Executor::Virtual(_))
            && !super::key::is_pinned_git_oid(&delta.base.git_oid)
        {
            return Err(ComputeError::InvalidPlan(
                "virtual compute requires an immutable Git base".into(),
            ));
        }

        // Fast-path observed-input trace matching when InputSpec::Observed is configured.
        if spec.cacheable && matches!(self.executor, Executor::Native(_)) {
            if let InputSpec::Observed { .. } = &spec.inputs {
                if let Some(hit) =
                    self.try_observed_cache_hit(&view, spec, r_digest, &upstream_artifacts)?
                {
                    let status = if eligible_early_cutoff {
                        StepStatus::EarlyCutoff
                    } else {
                        StepStatus::CacheHit
                    };
                    return Ok(Some(StepReport {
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
                    }));
                }
            }
        }

        // O(k) Adaptive Merkle Subtree Input Hashing (base-OID-independent).
        let source =
            self.merkle_cache
                .input_tree(&self.repo_root, delta, vepo_cas, &spec.inputs)?;
        let in_digest = source.digest_with_artifacts(&upstream_artifacts);
        let c_key = compute_key(r_digest, &in_digest);

        // Validate the pinned installation before looking up a verdict. A stale
        // installation must fail even when another process is already building.
        #[cfg(target_os = "linux")]
        let dependencies = match &self.executor {
            Executor::Virtual(_) => installations.load(
                &self.repo_root,
                vepo_dir,
                vepo_cas,
                delta,
                spec.toolchain.installation_id.as_deref(),
            )?,
            Executor::Native(_) | Executor::Selected(_) => super::deps::Dependencies::default(),
        };

        let execute = || -> Result<ExecOutcome, ComputeError> {
            super::check_cancelled(cancel)?;
            let cas = self.store.cas();
            match &self.executor {
                Executor::Selected(native) => {
                    let repo = self.selected_repo()?;
                    let mut pinned = repo.view(delta, vepo_cas)?;
                    native.execute_selected_step(
                        &mut pinned,
                        &source,
                        spec,
                        &upstream_artifacts,
                        cas,
                        cancel,
                    )
                }
                Executor::Native(native) => {
                    native.execute_step_with_cancel(&view, spec, &upstream_artifacts, cas, cancel)
                }
                #[cfg(target_os = "linux")]
                Executor::Virtual(runner) => {
                    let _lane = lanes::acquire(self.store.compute_root(), cancel)?;
                    runner.execute_step(
                        &view,
                        spec,
                        &upstream_artifacts,
                        cas,
                        source,
                        &dependencies,
                        cancel,
                    )
                }
            }
        };
        // Action keys omit step names. A separate flight namespace keeps a
        // persistent lookup from satisfying a request for a fresh observation.
        let local_key = self
            .batch_only
            .contains(&spec.name)
            .then(|| format!("batch:{c_key}"));
        if !step_cacheable[spec.name.as_str()] || local_key.is_some() {
            if let Some(key) = &local_key {
                if dispatch
                    .expect("batch dispatcher")
                    .defer_duplicate(key, true)
                {
                    return Ok(None);
                }
            }
            let out = execute()?;
            let report = StepReport {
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
            };
            if let Some(key) = &local_key {
                dispatch
                    .expect("batch dispatcher")
                    .release(key, &report, true);
            }
            return Ok(Some(report));
        }

        // Lock-free fast path: check SQLite WAL cache before touching singleflight.
        if let Some(hit) = self.store.lookup_pinned(&c_key, verification, cancel)? {
            let status = if eligible_early_cutoff {
                StepStatus::EarlyCutoff
            } else {
                StepStatus::CacheHit
            };
            return Ok(Some(StepReport {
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
            }));
        }

        if dispatch.is_some_and(|d| d.defer_duplicate(&c_key, false)) {
            return Ok(None);
        }

        // Cache miss: enter two-level singleflight.
        let sf_res = self.singleflight.run_with_cancel(
            &c_key,
            cancel,
            || {
                Ok(self
                    .store
                    .lookup_pinned(&c_key, verification, cancel)?
                    .map(|rec| FlightOutcome {
                        exit_code: rec.exit_code,
                        stdout: rec.stdout,
                        stderr: rec.stderr,
                        duration_ms: 0,
                        cpu_ms: 0,
                        artifact_digest: rec.artifact_digest,
                    }))
            },
            || {
                let out = execute()?;
                super::check_cancelled(cancel)?;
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

        let report = StepReport {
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
        };
        if let Some(dispatch) = dispatch {
            dispatch.release(&report.compute_key, &report, false);
        }
        Ok(Some(report))
    }

    fn try_observed_cache_hit<'a>(
        &self,
        view: &LazyCell<VirtualView<'a>, impl FnOnce() -> VirtualView<'a>>,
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

// Cross-process mount budget. Lock files stay in the compute root so all
// clients contend on the same inodes. Process death releases the locks.
#[cfg(any(target_os = "linux", all(test, unix)))]
mod lanes {
    use std::fs::{File, TryLockError};
    use std::io;
    use std::path::Path;
    use std::time::Duration;

    pub(super) const LIMIT: usize = 4;

    fn try_acquire(root: &Path) -> io::Result<Option<File>> {
        for index in 0..LIMIT {
            let lane = File::options()
                .read(true)
                .write(true)
                .create(true)
                .truncate(false)
                .open(root.join(format!("virtual-lane-{index}.lock")))?;
            match lane.try_lock() {
                Ok(()) => return Ok(Some(lane)),
                Err(TryLockError::WouldBlock) => continue,
                Err(TryLockError::Error(e)) => return Err(e),
            }
        }
        Ok(None)
    }

    pub(super) fn acquire(
        root: &Path,
        cancel: Option<&super::AtomicBool>,
    ) -> Result<File, super::ComputeError> {
        loop {
            super::super::check_cancelled(cancel)?;
            if let Some(lane) = try_acquire(root)? {
                return Ok(lane);
            }
            // No single lane is privileged: any of the four may finish first.
            std::thread::sleep(Duration::from_millis(10));
        }
    }

    #[test]
    fn virtual_lanes_are_shared_across_processes() {
        const CHILD: &str = "VEPO_TEST_LANE_DIRECTORY";
        if let Some(path) = std::env::var_os(CHILD) {
            let root = Path::new(&path);
            assert!(try_acquire(root).unwrap().is_none());
            File::create(root.join("observed-limit")).unwrap();
            return;
        }

        let dir = tempfile::tempdir().unwrap();
        let mut guards = Vec::new();
        for _ in 0..LIMIT {
            guards.push(try_acquire(dir.path()).unwrap().unwrap());
        }
        assert!(try_acquire(dir.path()).unwrap().is_none());
        let cancel = super::AtomicBool::new(true);
        assert!(acquire(dir.path(), Some(&cancel)).is_err());
        let status = std::process::Command::new(std::env::current_exe().unwrap())
            .arg("virtual_lanes_are_shared_across_processes")
            .env(CHILD, dir.path())
            .status()
            .unwrap();
        assert!(status.success());
        assert!(dir.path().join("observed-limit").is_file());

        // Keep the first three busy. A caller must claim the fourth.
        drop(guards.pop());
        let _last = acquire(dir.path(), None).unwrap();
        assert!(try_acquire(dir.path()).unwrap().is_none());
    }
}

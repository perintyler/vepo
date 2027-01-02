//! One session, one bounded set of requested snapshots. Optional sampling of planned refs only.
mod contrast;
mod identity;
mod plan;

use super::{verify, VepoStore};
pub(super) use plan::Plan;
use serde_json::{json, Value};
use std::{
    collections::BTreeMap,
    io,
    path::{Path, PathBuf},
    sync::{Arc, Condvar, Mutex, OnceLock},
    thread,
    time::{Duration, Instant},
};
use vepo_core::{
    events::{record_integration, IntegrationOutcome, IntegrationSteps},
    store::ReadPins,
};

#[derive(Clone, PartialEq)]
struct Key {
    names: Vec<String>,
    ids: Vec<String>,
    target: String,
    profile: String,
}

struct Entry {
    key: Key,
    queued: Instant,
    claimed: OnceLock<()>,
    result: OnceLock<Value>,
}

// A claim cannot be taken over by another worker. Keep the normal completion
// and notification path even if evaluation unwinds, without exposing its payload.
fn evaluate_claim(evaluate: impl FnOnce() -> Result<Value, String>) -> Value {
    match std::panic::catch_unwind(std::panic::AssertUnwindSafe(evaluate)) {
        Ok(Ok(value)) => value,
        Ok(Err(why)) => json!({"status":"unknown","reason":why}),
        Err(_) => json!({"status":"unknown","reason":"integration worker panicked"}),
    }
}

// Restrict telemetry to a fixed outcome and counts from completed reports.
// A discarded evaluation may still have performed useful isolation work.
fn integration_metrics(active: bool, result: &Value) -> (IntegrationOutcome, u64, u64) {
    let outcome = if !active {
        IntegrationOutcome::Superseded
    } else {
        match result["status"].as_str() {
            Some("passed") => IntegrationOutcome::Passed,
            Some("failed") => IntegrationOutcome::Failed,
            Some("mutated") => IntegrationOutcome::Mutated,
            Some("conflict") => IntegrationOutcome::Conflict,
            Some("integrated") => IntegrationOutcome::Integrated,
            _ => IntegrationOutcome::Unknown,
        }
    };
    let isolation = &result["isolation"];
    (
        outcome,
        isolation["additional_checks"].as_u64().unwrap_or_default(),
        isolation["checks_reused"].as_u64().unwrap_or_default(),
    )
}

// Count the worker's original report once, before any compact projections.
// Omit the entire breakdown if even one step cannot be classified.
fn integration_steps(report: &Value) -> Option<IntegrationSteps> {
    use serde::Deserialize;
    use vepo_project::compute::StepStatus;

    let steps = report["steps"].as_array()?;
    if steps.is_empty() {
        return None;
    }
    let mut counts = IntegrationSteps::default();
    for step in steps {
        match StepStatus::deserialize(&step["status"]).ok()? {
            StepStatus::Executed => counts.executed += 1,
            StepStatus::CacheHit => counts.cache_hit += 1,
            StepStatus::BatchHit => counts.batch_hit += 1,
            StepStatus::InflightCoalesced => counts.inflight_coalesced += 1,
            StepStatus::EarlyCutoff => counts.early_cutoff += 1,
            StepStatus::SkippedFailedDep => counts.skipped_failed_dep += 1,
        }
    }
    Some(counts)
}

#[derive(Default)]
struct State {
    entries: Vec<Arc<Entry>>,
    workers: usize,
    stop: bool,
}

impl Plan {
    fn unknown_report(&self, reason: &str, author: bool) -> Value {
        let mut report = json!({"candidates":[],"status":"unknown","reason":reason,"publication_eligible":false});
        if author {
            report["feedback"] = json!([]);
        }
        if self.compact_reports {
            report["compact_reports"] = json!(true);
        }
        report
    }
}

impl State {
    fn refresh(&mut self, keys: Vec<Key>, schedule: bool) {
        self.update(keys, schedule, schedule);
    }

    fn update(&mut self, keys: Vec<Key>, schedule: bool, retry_unknown: bool) {
        // Retain siblings first so a busy author cannot starve another choice.
        self.entries.retain(|e| {
            keys.contains(&e.key)
                && !(retry_unknown && e.result.get().is_some_and(|v| v["status"] == "unknown"))
        });
        if schedule {
            let retained = self.entries.len();
            for key in keys {
                if !self.entries.iter().any(|e| e.key == key) {
                    self.entries.push(Arc::new(Entry {
                        key,
                        queued: Instant::now(),
                        claimed: OnceLock::new(),
                        result: OnceLock::new(),
                    }));
                }
            }
            // Spread the first wave over distinct author revisions so workers
            // are less likely to wait on the same computation. Only reorder
            // new arrivals. Ties and the remaining queue keep plan order.
            let new = &mut self.entries[retained..];
            for i in 1..self.workers.min(new.len()) {
                let (chosen, remaining) = new.split_at_mut(i);
                let overlap = |entry: &Entry| {
                    entry
                        .key
                        .ids
                        .iter()
                        .enumerate()
                        .filter(|(group, id)| {
                            chosen.iter().any(|e| e.key.ids.get(*group) == Some(*id))
                        })
                        .count()
                };
                let best = (0..remaining.len())
                    .min_by_key(|&j| overlap(&remaining[j]))
                    .unwrap();
                remaining[..=best].rotate_right(1);
            }
        }
    }

    // Claim under the state lock in queue order. Keep the entry pending for
    // barriers and reports until the owning worker installs its result.
    // Retries and A -> B -> A replacements each get a fresh entry.
    fn claim(&mut self) -> Option<Arc<Entry>> {
        if self.stop {
            return None;
        }
        self.entries
            .iter()
            .find(|e| e.result.get().is_none() && e.claimed.set(()).is_ok())
            .cloned()
    }

    fn contains(&self, entry: &Arc<Entry>) -> bool {
        self.entries.iter().any(|e| Arc::ptr_eq(e, entry))
    }

    fn active(&self, entry: &Arc<Entry>) -> bool {
        !self.stop && self.contains(entry)
    }

    // Status takes its own snapshot before integration observes the plan.
    // Never attach a newer batch to older author IDs or the same ref at a
    // different commit. A caller may explicitly ask about another branch.
    fn matches_status(&self, target_ref: Option<&str>, status: &Value) -> bool {
        if self.entries.is_empty() {
            return true;
        }
        let Some(deltas) = status["deltas"].as_array() else {
            return false;
        };
        let heads: BTreeMap<_, _> = deltas
            .iter()
            .filter_map(|d| Some((d["name"].as_str()?, d["delta_id"].as_str()?)))
            .collect();
        self.entries.iter().all(|entry| {
            let k = &entry.key;
            (status["target_ref"].as_str() != target_ref || status["target_oid"] == k.target)
                && k.names
                    .iter()
                    .zip(&k.ids)
                    .all(|(name, id)| heads.get(name.as_str()).copied() == Some(id.as_str()))
        })
    }

    // Discovery runs off the dispatch thread. Never displace a concurrently
    // refreshed batch, even if the author IDs came back to their old values.
    fn discover(&mut self, batch: &[Arc<Entry>], keys: Vec<Key>) -> bool {
        if self.stop
            || self.entries.len() != batch.len()
            || !self
                .entries
                .iter()
                .zip(batch)
                .all(|(a, b)| Arc::ptr_eq(a, b))
        {
            return false;
        }
        // An inconclusive attempt is retried only on an explicit author call.
        self.update(keys, true, false);
        true
    }

    fn refresh_batch(&mut self, batch: &[Arc<Entry>], observed: &[Key]) {
        // Observation ran off the dispatch thread. It cannot invalidate a
        // replacement scheduled during that observation, even on A -> B -> A.
        self.entries
            .retain(|e| observed.contains(&e.key) || !batch.iter().any(|old| Arc::ptr_eq(old, e)));
    }

    fn report(&self, plan: &Plan, viewer: Option<(&str, &Value)>) -> Value {
        let mut matched = false;
        let mut feedback = Vec::new();
        let mut rows = Vec::new();
        for names in plan.selections() {
            if let Some(e) = self.entries.iter().find(|e| e.key.names == names) {
                let k = &e.key;
                let mut row = e
                    .result
                    .get()
                    .cloned()
                    .unwrap_or_else(|| json!({"status":"pending"}));
                row["names"] = json!(names);
                row["ids"] = json!(k.ids);
                row["target"] = json!(k.target);
                row["profile"] = json!(k.profile);
                row["publication_eligible"] = json!(false);
                // Never broadcast command messages through the shared candidate list.
                let detail = row
                    .as_object_mut()
                    .and_then(|object| object.remove("detail"));
                if viewer.is_some_and(|(author, id)| {
                    k.names
                        .iter()
                        .zip(&k.ids)
                        .any(|(name, revision)| name == author && id == revision)
                }) {
                    matched = true;
                    if row["status"] == "failed" {
                        let message = detail.unwrap_or_else(|| {
                            Value::String(format!(
                                "Integration check exited with code {}",
                                row["exit_code"]
                            ))
                        });
                        let mut failure = json!({
                            "names": k.names, "ids": k.ids, "target": k.target, "profile": k.profile,
                            "delta_id": row["delta_id"], "status": "failed", "detail": message,
                            "build_id": row["build_id"], "publication_eligible": false
                        });
                        if let Some(isolation) = row.get("isolation").filter(|v| v.is_object()) {
                            failure["isolation"] = isolation.clone();
                        }
                        feedback.push(failure);
                    }
                }
                rows.push(row);
            }
        }
        if viewer.is_some() && !matched {
            // The saved head might have advanced between the tool's own read and our
            // observation. Never attach a pass for an unrelated revision.
            return plan.unknown_report("no matching complete combination", true);
        }
        let mut report = json!({"target_ref":plan.target_ref,"publication_eligible":false});
        if let Some(oid) = &plan.target_oid {
            report["target_oid"] = json!(oid);
        }
        if viewer.is_some() {
            report["feedback"] = Value::Array(feedback);
        }
        report["passing_substitutions"] = Value::Array(contrast::passing_substitutions(
            &rows,
            plan.virtual_compute.is_some() || plan.selected_compute.is_some(),
        ));
        // Contrast needs the full build inputs. Only project the response copies
        // after comparing them, preserving the row indices used by substitutions.
        if plan.compact_reports {
            report["compact_reports"] = json!(true);
            for row in &mut rows {
                if let Some(fields) = row.as_object_mut() {
                    fields.retain(|key, _| {
                        matches!(
                            key.as_str(),
                            "names"
                                | "ids"
                                | "target"
                                | "profile"
                                | "status"
                                | "reason"
                                | "delta_id"
                                | "build_id"
                                | "base_oid"
                                | "exit_code"
                                | "publication_eligible"
                                | "isolation"
                                | "execution"
                                | "runner_mutated_inputs"
                                | "verified"
                        )
                    });
                }
            }
        }
        report["candidates"] = Value::Array(rows);
        report
    }
}

struct Session {
    repo: PathBuf,
    plan: Plan,
    selected: verify::SelectedCache,
    state: Mutex<State>,
    wake: Condvar,
}
impl Session {
    fn planned_names(&self) -> impl Iterator<Item = &str> {
        self.plan.groups.iter().flatten().map(String::as_str)
    }

    // Compare the independently decoded Delta with the exact ref ID sampled
    // in a single snapshot. A missing, moved or empty author cannot contribute.
    fn author_heads<'a>(
        store: &VepoStore,
        names: impl Iterator<Item = &'a str>,
    ) -> Result<BTreeMap<&'a str, vepo_core::DeltaId>, String> {
        let heads = store.selected_ref_ids(names).map_err(|e| e.to_string())?;
        let mut eligible = BTreeMap::new();
        for (name, id) in heads {
            let delta = store.resolve_ref_delta(name).map_err(|e| e.to_string())?;
            if delta.is_some_and(|d| d.id == id && (!d.ops.is_empty() || d.has_conflicts())) {
                eligible.insert(name, id);
            }
        }
        Ok(eligible)
    }

    fn observe(&self, store: &VepoStore) -> Result<Vec<Key>, String> {
        let profile = identity::identity(&self.repo, &self.plan)?;
        let target = identity::target(&self.repo, &self.plan)?;
        let heads = Self::author_heads(store, self.planned_names())?;
        Ok(self
            .plan
            .selections()
            .into_iter()
            .filter_map(|names| {
                let ids = names
                    .iter()
                    .map(|n| heads.get(n.as_str()).map(|id| id.0.clone()))
                    .collect::<Option<_>>()?;
                Some(Key {
                    names,
                    ids,
                    target: target.clone(),
                    profile: profile.clone(),
                })
            })
            .collect())
    }

    fn evaluate<'a>(
        &self,
        store: &'a VepoStore,
        entry: &Arc<Entry>,
        steps: &mut Option<IntegrationSteps>,
    ) -> Result<(Value, ReadPins<'a>), String> {
        let k = &entry.key;
        let active = || self.state.lock().unwrap().active(entry);
        let fresh = || {
            // Keys come from plan.selections(). Recheck only this candidate's
            // ordered inputs, but always resample the tool, dependencies and Git target.
            let profile = identity::identity(&self.repo, &self.plan)?;
            let target = identity::target(&self.repo, &self.plan)?;
            let heads = Self::author_heads(store, k.names.iter().map(String::as_str))?;
            if profile == k.profile
                && target == k.target
                && k.names.len() == k.ids.len()
                && k.names.iter().zip(&k.ids).all(|(name, id)| {
                    heads
                        .get(name.as_str())
                        .is_some_and(|head| head.as_str() == id)
                })
                // Resampling may race shutdown or a replacement with the same
                // key. Only the original entry may schedule another subset.
                && active()
            {
                Ok(())
            } else {
                Err("superseded".to_owned())
            }
        };
        fresh()?;
        let mut v = verify::integrate(
            &self.repo,
            store,
            &k.names,
            &k.ids,
            &k.target,
            &self.plan,
            &k.profile,
            &self.selected,
            &fresh,
            &active,
        )?;
        // A superseded diagnostic must stay hidden, but its completed work
        // still counts. Capture only aggregate statuses before the freshness gates.
        *steps = integration_steps(&v);
        match v["status"].as_str() {
            Some("conflicts") => v["status"] = json!("conflict"),
            Some("passed" | "failed" | "integrated" | "mutated") => {}
            _ => return Err("inconclusive diagnostic".into()),
        }
        // Verification's execution pins have expired. Resolve and retain the
        // exact diagnostic before exposing it. If GC got there first, fail closed.
        let id = v["delta_id"].as_str().ok_or("missing candidate ID")?;
        let (candidate, pins) = store.retain_input(id).map_err(|e| e.to_string())?;
        if candidate.id.as_str() != id {
            return Err("candidate ID mismatch".into());
        }
        fresh()?;
        Ok((v, pins))
    }

    // The optional sampler never executes commands. It remains responsive
    // to supersession while checkers are busy. Avoid Git, decoding
    // Deltas or hashing the verifier on an unchanged set of planned refs.
    fn watch(&self, store: VepoStore) {
        let mut previous = None;
        let minimum = Duration::from_millis(500);
        let mut delay = minimum;
        loop {
            let batch = {
                let state = self.state.lock().unwrap();
                if state.stop {
                    return;
                }
                state.entries.clone()
            };
            let heads = store.selected_ref_ids(self.planned_names());
            if let Ok(heads) = heads {
                if previous.as_ref() != Some(&heads) {
                    let observed = self.observe(&store);
                    let mut state = self.state.lock().unwrap();
                    let valid = observed.is_ok();
                    if state.discover(&batch, observed.unwrap_or_default()) {
                        previous = valid.then_some(heads);
                        self.wake.notify_all();
                    }
                    if valid {
                        delay = minimum;
                    }
                }
            }
            let (state, _) = self
                .wake
                .wait_timeout_while(self.state.lock().unwrap(), delay, |state| !state.stop)
                .unwrap();
            if state.stop {
                return;
            }
            delay = (delay * 2).min(Duration::from_secs(4));
        }
    }

    fn work(&self, store: VepoStore) {
        // ReadPins borrow this worker's SQLite connection. Keep one group per
        // completed entry and reap evictions on wake, even if no new work ran.
        let mut retained: Vec<(Arc<Entry>, ReadPins<'_>)> = Vec::new();
        'work: loop {
            let entry = {
                let mut state = self.state.lock().unwrap();
                loop {
                    if state.stop {
                        return;
                    }
                    if let Some(i) = retained.iter().position(|(e, _)| !state.contains(e)) {
                        drop(state);
                        drop(retained.swap_remove(i));
                        continue 'work;
                    }
                    if let Some(entry) = state.claim() {
                        break entry;
                    }
                    state = self.wake.wait(state).unwrap();
                }
            };
            let start = Instant::now();
            let mut steps = None;
            let result = evaluate_claim(|| {
                let (value, pins) = self.evaluate(&store, &entry, &mut steps)?;
                retained.push((Arc::clone(&entry), pins));
                Ok(value)
            });
            let elapsed = start.elapsed();
            // A removed entry is detached forever, even across A -> B -> A.
            // Snapshot its membership at completion, then release waiters
            // before doing any event I/O.
            let (active, report) = {
                let state = self.state.lock().unwrap();
                let active = state.active(&entry);
                let report = entry.result.get_or_init(|| result);
                self.wake.notify_all();
                (active, report)
            };
            let (outcome, additional, reused) = integration_metrics(active, report);
            record_integration(
                &self.repo,
                outcome,
                start.duration_since(entry.queued).as_micros() as u64,
                elapsed.as_micros() as u64,
                additional,
                reused,
                steps,
            );
        }
    }
}

pub(super) struct Flow {
    session: Arc<Session>,
    workers: Vec<thread::JoinHandle<()>>,
    watcher: Option<thread::JoinHandle<()>>,
}
impl Flow {
    pub(super) fn start(repo: &Path, path: &Path) -> io::Result<Self> {
        let plan = plan::load(path).map_err(io::Error::other)?;
        // Reject an unavailable pin before starting workers. Observations
        // still authenticate it so lost objects detach previous results.
        if plan.target_oid.is_some() {
            identity::target(repo, &plan).map_err(io::Error::other)?;
        }
        let workers = plan.worker_count();
        let session = Arc::new(Session {
            repo: repo.to_owned(),
            plan,
            selected: verify::SelectedCache::default(),
            state: Mutex::new(State {
                workers,
                ..State::default()
            }),
            wake: Condvar::new(),
        });
        // Own every thread immediately so a later open or spawn failure
        // stops and joins the workers already waiting on the session.
        let mut flow = Self {
            session,
            workers: Vec::with_capacity(workers),
            watcher: None,
        };
        for _ in 0..workers {
            let store = VepoStore::open(repo).map_err(io::Error::other)?;
            let work = flow.session.clone();
            flow.workers.push(
                thread::Builder::new()
                    .name("vepo-integrate".into())
                    .spawn(move || work.work(store))?,
            );
        }
        if flow.session.plan.watch_refs {
            let watch = flow.session.clone();
            let reader = VepoStore::open_readonly(repo.join(".vepo")).map_err(io::Error::other)?;
            flow.watcher = Some(
                thread::Builder::new()
                    .name("vepo-watch-refs".into())
                    .spawn(move || watch.watch(reader))?,
            );
        }
        Ok(flow)
    }

    /// Capture the batch before accepting more tool calls. A replacement
    /// releases a waiter on the original entries, even if its key is identical.
    pub(super) fn barrier(
        &self,
        cancelled: Arc<std::sync::atomic::AtomicBool>,
    ) -> impl FnOnce() + Send + 'static {
        let session = self.session.clone();
        let batch = session.state.lock().unwrap().entries.clone();
        move || {
            if cancelled.load(std::sync::atomic::Ordering::Acquire)
                || (!session.plan.watch_refs && batch.iter().all(|e| e.result.get().is_some()))
            {
                return;
            }
            // Watched sessions sample now rather than waiting for the next tick.
            // Keep Git and input hashing outside the session mutex.
            // The status response will take its own final observation.
            let observed = VepoStore::open_readonly(session.repo.join(".vepo"))
                .map_err(|e| e.to_string())
                .and_then(|store| session.observe(&store))
                .unwrap_or_default();
            let mut state = session.state.lock().unwrap();
            let batch = if session.plan.watch_refs {
                // A concurrent observer may already have admitted this snapshot.
                // Wait for its matching entries, never a later unrelated batch.
                if !cancelled.load(std::sync::atomic::Ordering::Acquire) {
                    state.discover(&batch, observed.clone());
                }
                state
                    .entries
                    .iter()
                    .filter(|e| observed.contains(&e.key))
                    .cloned()
                    .collect()
            } else {
                state.refresh_batch(&batch, &observed);
                batch
            };
            session.wake.notify_all();
            while !state.stop
                && !cancelled.load(std::sync::atomic::Ordering::Acquire)
                && batch
                    .iter()
                    .any(|e| e.result.get().is_none() && state.contains(e))
            {
                state = session.wake.wait(state).unwrap();
            }
        }
    }

    pub(super) fn wake_waiters(&self) {
        let _guard = self.session.state.lock().unwrap();
        self.session.wake.notify_all();
    }

    /// Supply the same independent status snapshot to matches_status without
    /// computing ancestry or content equality for every ref in the repository.
    pub(super) fn matrix_snapshot(&self, store: &VepoStore) -> Result<Value, String> {
        let target = identity::target(&self.session.repo, &self.session.plan)?;
        let heads = store
            .selected_ref_ids(self.session.planned_names())
            .map_err(|e| e.to_string())?;
        let deltas: Vec<_> = heads
            .into_iter()
            .map(|(name, id)| {
                json!({
                    "name": name, "delta_id": id.0
                })
            })
            .collect();
        Ok(json!({
            "target_ref": self.session.plan.target_ref, "target_oid": target, "deltas": deltas,
        }))
    }

    pub(super) fn attach(&self, store: Option<&VepoStore>, params: &Value, value: &mut Value) {
        let name = super::resolve_default_delta(&self.session.repo, &params["arguments"]);
        let schedule = match params["name"].as_str() {
            Some("vepo_status") => false,
            Some("vepo_read" | "vepo_edit" | "vepo_batch_edit")
                if self
                    .session
                    .plan
                    .groups
                    .iter()
                    .flatten()
                    .any(|n| n == &name) =>
            {
                true
            }
            _ => return,
        };
        let mut state = self.session.state.lock().unwrap();
        let observed = store
            .ok_or_else(|| "store unavailable".to_string())
            .and_then(|s| self.session.observe(s));
        value["integration"] = match observed {
            Ok(keys) => {
                state.refresh(keys, schedule);
                self.session.wake.notify_all();
                if !schedule
                    && !state.matches_status(self.session.plan.target_ref.as_deref(), value)
                {
                    self.session
                        .plan
                        .unknown_report("status snapshot changed", false)
                } else {
                    state.report(
                        &self.session.plan,
                        schedule.then_some((name.as_str(), &value["delta_id"])),
                    )
                }
            }
            Err(reason) => {
                state.entries.clear();
                self.session.wake.notify_all();
                self.session.plan.unknown_report(&reason, schedule)
            }
        };
    }
}

impl Drop for Flow {
    fn drop(&mut self) {
        self.session.state.lock().unwrap().stop = true;
        self.session.wake.notify_all();
        if let Some(watcher) = self.watcher.take() {
            let _ = watcher.join();
        }
        for worker in self.workers.drain(..) {
            let _ = worker.join();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn key(author: &str, version: &str) -> Key {
        Key {
            names: vec![author.into()],
            ids: vec![version.into()],
            target: "tip".into(),
            profile: "profile".into(),
        }
    }

    #[test]
    fn telemetry_counts_only_reported_checks_and_distinguishes_discarded_results() {
        use IntegrationOutcome::*;
        for (status, outcome) in [
            ("passed", Passed),
            ("failed", Failed),
            ("mutated", Mutated),
            ("conflict", Conflict),
            ("integrated", Integrated),
            ("unknown", Unknown),
            ("unexpected", Unknown),
        ] {
            let result = json!({"status":status, "reason":"private", "additional_checks":99});
            assert_eq!(integration_metrics(true, &result), (outcome, 0, 0));
            assert_eq!(integration_metrics(false, &result), (Superseded, 0, 0));
        }
        let failure = json!({"status":"failed",
            "isolation":{"additional_checks":7,"checks_reused":1}});
        assert_eq!(integration_metrics(true, &failure), (Failed, 7, 1));
        assert_eq!(integration_metrics(false, &failure), (Superseded, 7, 1));
    }

    #[test]
    fn telemetry_counts_reported_step_outcomes_including_failures() {
        let report = json!({"status":"failed","steps":[
            {"status":"Executed","exit_code":0},
            {"status":"CacheHit"},
            {"status":"BatchHit"},
            {"status":"InflightCoalesced"},
            {"status":"EarlyCutoff"},
            {"status":"Executed","exit_code":1},
            {"status":"SkippedFailedDep"}
        ]});
        let counts = integration_steps(&report).unwrap();
        assert_eq!(counts.executed, 2);
        assert_eq!(counts.cache_hit, 1);
        assert_eq!(counts.batch_hit, 1);
        assert_eq!(counts.inflight_coalesced, 1);
        assert_eq!(counts.early_cutoff, 1);
        assert_eq!(counts.skipped_failed_dep, 1);
    }

    #[test]
    fn telemetry_omits_unavailable_and_partial_step_counts() {
        for report in [
            json!({"status":"passed"}),
            json!({"steps":[]}),
            json!({"steps":"private"}),
            json!({"steps":[{"status":"Executed"},{}]}),
            json!({"steps":[{"status":"CacheHit"},{"status":"unknown"}]}),
        ] {
            assert!(integration_steps(&report).is_none());
        }
    }

    #[test]
    fn failure_detail_is_scoped_to_the_exact_author_and_saved_revision() {
        let plan: Plan = serde_json::from_value(json!({
            "groups":[["writer","other"]],"target_ref":"refs/heads/main","command":["/bin/false"]
        }))
        .unwrap();
        let mut state = State::default();
        state.refresh(vec![key("writer", "shared"), key("other", "shared")], true);
        for e in &state.entries {
            e.result.set(json!({
                "status":"failed","detail":e.key.names[0],"delta_id":"composed","build_id":"build",
                "isolation":{"names":e.key.names}
            })).unwrap();
        }
        let report = state.report(&plan, Some(("writer", &json!("shared"))));
        assert_eq!(report["feedback"].as_array().unwrap().len(), 1);
        assert_eq!(report["feedback"][0]["detail"], "writer");
        assert_eq!(report["feedback"][0]["ids"], json!(["shared"]));
        assert_eq!(
            report["feedback"][0]["isolation"],
            json!({"names":["writer"]})
        );
        assert_eq!(report["feedback"][0]["publication_eligible"], false);
        assert!(report["candidates"]
            .as_array()
            .unwrap()
            .iter()
            .all(|r| r.get("detail").is_none()));
        let status = state.report(&plan, None);
        assert!(status.get("feedback").is_none());
        assert_eq!(
            status["candidates"][0]["isolation"],
            report["feedback"][0]["isolation"]
        );
        assert_eq!(report["candidates"], status["candidates"]);
        let stale = state.report(&plan, Some(("writer", &json!("old"))));
        assert_eq!(stale["feedback"], json!([]));
        assert_eq!(stale["candidates"], json!([]));
    }

    #[test]
    fn compact_reports_preserve_feedback_and_substitutions_without_build_inputs() {
        let mut plan: Plan = serde_json::from_value(json!({
            "groups":[["bad","good","pending"]],"target_ref":"refs/heads/main","command":["/bin/false"]
        })).unwrap();
        let mut state = State::default();
        state.refresh(
            vec![
                key("good", "two"),
                key("bad", "one"),
                key("pending", "three"),
            ],
            true,
        );
        for e in state.entries.iter().take(2) {
            let passed = e.key.names[0] == "good";
            let id = &e.key.ids[0];
            let mut row = json!({
                "status": if passed {"passed"} else {"failed"},
                "delta_id":id, "build_id":id,"base_oid":"tip","input_digest":id,
                "pinned_delta_ids":e.key.ids,"verified":passed,"runner_mutated_inputs":false,
                "exit_code":if passed {0} else {1},"extra":"omitted",
                "build_inputs":{"delta_id":id,"base_oid":"tip","profile":"profile",
                    "pinned_delta_ids":e.key.ids,"projected_digest":id}
            });
            if !passed {
                row["detail"] = json!("bad assertion");
                row["isolation"] = json!({"minimal_failures":[["bad"]]});
            }
            e.result.set(row).unwrap();
        }
        let author = json!("one");
        let show = |p: &Plan| state.report(p, Some(("bad", &author)));
        let full = show(&plan);
        assert!(full.get("compact_reports").is_none());
        plan.compact_reports = true;
        let compact = show(&plan);
        assert_eq!(compact["compact_reports"], true);
        assert_eq!(compact["target_ref"], full["target_ref"]);
        assert_eq!(compact["feedback"], full["feedback"]);
        assert_eq!(compact["feedback"][0]["detail"], "bad assertion");
        assert_eq!(
            compact["passing_substitutions"],
            full["passing_substitutions"]
        );
        assert_eq!(compact["passing_substitutions"][0]["failed_index"], 0);
        assert_eq!(compact["passing_substitutions"][0]["passed_index"], 1);
        let mut expected = full["candidates"].clone();
        for row in expected.as_array_mut().unwrap() {
            for key in ["extra", "input_digest", "pinned_delta_ids", "build_inputs"] {
                row.as_object_mut().unwrap().remove(key);
            }
        }
        assert_eq!(compact["candidates"], expected);
        assert_eq!(compact["candidates"][2]["status"], "pending");
        let stale = state.report(&plan, Some(("bad", &json!("old"))));
        assert_eq!(stale["compact_reports"], true);
        assert_eq!(stale["status"], "unknown");
        assert_eq!(stale["feedback"], json!([]));
        assert_eq!(stale["candidates"], json!([]));
        plan.compact_reports = false;
        assert_eq!(show(&plan), full);
    }

    #[test]
    fn unmarked_failure_uses_exit_code_only() {
        let plan: Plan = serde_json::from_value(json!({
            "groups":[["writer"]],"target_ref":"refs/heads/main","command":["/bin/false"]
        }))
        .unwrap();
        let mut state = State::default();
        state.refresh(vec![key("writer", "one")], true);
        let ordinary = || state.report(&plan, Some(("writer", &json!("one"))));
        assert_eq!(ordinary()["feedback"], json!([]));
        state.entries[0]
            .result
            .set(json!({"status":"failed","exit_code":17,"delta_id":"failed-candidate"}))
            .unwrap();
        assert!(ordinary()["feedback"][0].get("isolation").is_none());
        assert_eq!(
            ordinary()["feedback"][0]["detail"],
            "Integration check exited with code 17"
        );
    }

    #[test]
    fn bursts_replace_pending_entries_without_losing_an_unchanged_sibling() {
        let mut state = State::default();
        state.refresh(vec![key("writer", "one"), key("sibling", "same")], true);
        let old = state.entries[0].clone();
        let stable = state.entries[1].clone();
        for n in 0..100 {
            state.refresh(
                vec![key("writer", &n.to_string()), key("sibling", "same")],
                true,
            );
            assert_eq!(state.entries.len(), 2);
            assert!(Arc::ptr_eq(&state.entries[0], &stable));
        }
        state.refresh(vec![key("writer", "one"), key("sibling", "same")], true);
        assert!(!state.active(&old));
        assert!(state.active(&stable));
        old.result.set(json!({"status":"passed"})).unwrap();
        assert!(state.entries.iter().all(|e| e.result.get().is_none()));
        state.refresh(vec![key("writer", "two")], false);
        assert!(state.entries.is_empty(), "status cannot schedule work");
    }

    #[test]
    fn parallel_claims_spread_new_choices_without_overtaking_older_work() {
        let plan: Plan = serde_json::from_value(json!({
            "groups":[["a","b"],["x","y"]], "target_ref":"refs/heads/main",
            "trusted_selected":true, "selected_jobs":2,
            "selected_compute":{"steps":[{"name":"test","command":["/bin/true"]}]}
        }))
        .unwrap();
        let keys = || {
            plan.selections()
                .into_iter()
                .map(|names| Key {
                    ids: names.clone(),
                    names,
                    target: "tip".into(),
                    profile: "profile".into(),
                })
                .collect::<Vec<_>>()
        };
        let mut state = State {
            workers: plan.worker_count(),
            ..State::default()
        };
        state.refresh(keys(), true);
        assert_eq!(state.claim().unwrap().key.names, ["a", "x"]);
        assert_eq!(state.claim().unwrap().key.names, ["b", "y"]);
        let report = state.report(&plan, None);
        assert_eq!(report["candidates"][1]["names"], json!(["a", "y"]));
        let mut changed = keys();
        for k in &mut changed[..2] {
            k.ids[0] = "a2".into();
        }
        state.refresh(changed, true);
        assert_eq!(state.claim().unwrap().key.names, ["b", "x"]);
        let mut serial = State {
            workers: 1,
            ..State::default()
        };
        serial.refresh(keys(), true);
        for names in plan.selections() {
            assert_eq!(serial.claim().unwrap().key.names, names);
        }
    }

    #[test]
    fn claims_keep_pending_entries_visible_and_skip_busy_siblings() {
        let mut state = State::default();
        let keys = || vec![key("a", "1"), key("b", "2"), key("c", "3")];
        state.refresh(keys(), true);
        let first = state.claim().unwrap();
        let second = state.claim().unwrap();
        assert!(Arc::ptr_eq(&first, &state.entries[0]));
        assert!(Arc::ptr_eq(&second, &state.entries[1]));
        second.result.set(json!({"status":"passed"})).unwrap();
        state.refresh(keys(), true);
        assert!(state.active(&first) && first.result.get().is_none());
        let third = state.claim().unwrap();
        assert!(Arc::ptr_eq(&third, &state.entries[2]));
        assert!(state.claim().is_none());
    }

    #[test]
    fn evaluator_panic_completes_claim_and_allows_author_retry() {
        let mut state = State::default();
        let keys = || vec![key("a", "1"), key("b", "2")];
        state.refresh(keys(), true);
        let first = state.claim().unwrap();
        let result = evaluate_claim(|| panic!("private data"));
        assert_eq!(result["status"], "unknown");
        assert!(!result.to_string().contains("private data"));
        first.result.set(result).unwrap();
        let sibling = state.claim().unwrap();
        assert!(Arc::ptr_eq(&sibling, &state.entries[1]));
        state.refresh(keys(), true);
        let retry = state.claim().unwrap();
        assert!(!state.active(&first));
        assert!(state.active(&sibling));
        assert_eq!(retry.key.names, ["a"]);
        assert_eq!(
            evaluate_claim(|| Ok(json!({"status":"passed"})))["status"],
            "passed"
        );
    }

    #[test]
    fn claims_follow_entry_identity_across_replacements_and_retries() {
        let mut state = State::default();
        let keys = || vec![key("a", "1")];
        state.refresh(keys(), true);
        let old = state.claim().unwrap();
        state.refresh(vec![], true);
        state.refresh(keys(), true);
        let current = state.claim().unwrap();
        old.result.set(json!({"status":"passed"})).unwrap();
        assert!(!state.active(&old));
        assert!(state.active(&current) && current.result.get().is_none());
        current.result.set(json!({"status":"unknown"})).unwrap();
        state.refresh(keys(), true);
        let retry = state.claim().unwrap();
        assert!(!state.active(&current));
        assert!(state.active(&retry));
        assert!(state.claim().is_none());
    }

    #[test]
    fn shutdown_stops_subsets_even_for_a_retained_entry() {
        let mut state = State::default();
        state.refresh(vec![key("writer", "one")], true);
        let entry = state.entries[0].clone();
        assert!(state.active(&entry));
        state.stop = true;
        assert!(!state.active(&entry));
        assert!(state.claim().is_none());
    }

    #[test]
    fn status_checks_author_ids_and_only_the_same_target_ref() {
        let mut state = State::default();
        state.refresh(vec![key("writer", "two"), key("review", "same")], true);
        let mut status = json!({
            "target_ref": "refs/heads/main", "target_oid": "tip",
            "deltas": [{"name":"review","delta_id":"same"}, {"name":"writer","delta_id":"one"}]
        });
        let matches = |value: &Value| state.matches_status(Some("refs/heads/main"), value);
        assert!(!matches(&status));
        status["deltas"][1]["delta_id"] = json!("two");
        assert!(matches(&status));
        status["target_oid"] = json!("old");
        assert!(!matches(&status));
        status["target_ref"] = json!("refs/heads/other");
        assert!(matches(&status));
        status["deltas"][0]["name"] = json!("unrelated");
        assert!(!matches(&status));
    }

    #[test]
    fn barrier_observation_only_releases_superseded_members_of_its_batch() {
        let mut state = State::default();
        let keys = || vec![key("old", "a"), key("stable", "x"), key("replaced", "a")];
        state.refresh(keys(), true);
        let batch = state.entries.clone();
        state.refresh(vec![key("old", "a"), key("stable", "x")], false);
        state.refresh(keys(), true);
        let replacement = state.entries[2].clone();
        let mut moved = key("old", "a");
        moved.target = "new".into();
        state.refresh_batch(&batch, &[moved, key("stable", "x")]);
        assert!(!state.contains(&batch[0]));
        assert!(state.contains(&batch[1]));
        assert!(state.contains(&replacement));
        assert_eq!(state.entries.len(), 2);
    }

    #[test]
    fn discovery_preserves_replacements_and_does_not_retry_inconclusive_work() {
        let mut state = State::default();
        assert!(state.discover(&[], vec![key("writer", "one")]));
        let old = state.entries.clone();
        state.refresh(vec![key("writer", "two")], true);
        state.refresh(vec![key("writer", "one")], true);
        let replacement = state.entries.clone();
        assert!(!state.discover(&old, vec![key("writer", "stale")]));
        assert!(state.contains(&replacement[0]));
        replacement[0]
            .result
            .set(json!({"status":"unknown"}))
            .unwrap();
        assert!(state.discover(
            &replacement,
            vec![key("writer", "one"), key("other", "new")]
        ));
        assert!(state.contains(&replacement[0]));
        assert_eq!(state.entries.len(), 2);
        assert!(state.entries[1].result.get().is_none());
    }

    #[test]
    fn retry_only_inconclusive_results_on_demand() {
        let mut state = State::default();
        let keys = || vec![key("good", "x"), key("bad", "y")];
        state.refresh(keys(), true);
        state.entries[0]
            .result
            .set(json!({"status":"passed"}))
            .unwrap();
        state.entries[1]
            .result
            .set(json!({"status":"unknown"}))
            .unwrap();
        state.refresh(keys(), false);
        assert!(state.entries[1].result.get().is_some());
        state.refresh(keys(), true);
        assert_eq!(state.entries[0].result.get().unwrap()["status"], "passed");
        assert!(state.entries[1].result.get().is_none());
    }
}

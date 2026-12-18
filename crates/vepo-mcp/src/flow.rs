//! One connection, one bounded set of requested snapshots. No timer or event backlog.
mod identity;
mod plan;

use super::{verify, VepoStore};
use plan::Plan;
use serde_json::{json, Value};
use std::{
    collections::BTreeMap,
    io,
    path::{Path, PathBuf},
    sync::{Arc, Condvar, Mutex, OnceLock},
    thread,
};

#[derive(PartialEq)]
struct Key {
    names: Vec<String>,
    ids: Vec<String>,
    target: String,
    profile: String,
}

struct Entry {
    key: Key,
    result: OnceLock<Value>,
}

#[derive(Default)]
struct State {
    entries: Vec<Arc<Entry>>,
    stop: bool,
}

impl State {
    fn refresh(&mut self, keys: Vec<Key>, schedule: bool) {
        // Retain siblings first so a busy author cannot starve another choice.
        self.entries.retain(|e| {
            keys.contains(&e.key)
                && !(schedule && e.result.get().is_some_and(|v| v["status"] == "unknown"))
        });
        if schedule {
            for key in keys {
                if !self.entries.iter().any(|e| e.key == key) {
                    self.entries.push(Arc::new(Entry {
                        key,
                        result: OnceLock::new(),
                    }));
                }
            }
        }
    }
    fn report(&self, plan: &Plan) -> Value {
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
                rows.push(row);
            }
        }
        json!({"target_ref":plan.target_ref,"candidates":rows,"publication_eligible":false})
    }
}

struct Session {
    repo: PathBuf,
    plan: Plan,
    state: Mutex<State>,
    wake: Condvar,
}
impl Session {
    fn observe(&self, store: &VepoStore) -> Result<Vec<Key>, String> {
        let profile = identity::identity(&self.repo, &self.plan)?;
        let target = identity::target(&self.repo, &self.plan)?;
        let mut heads: BTreeMap<_, _> = store
            .list_refs()
            .map_err(|e| e.to_string())?
            .into_iter()
            .collect();
        for name in self.plan.groups.iter().flatten() {
            if let Some(id) = heads.get(name) {
                let delta = store.resolve_ref_delta(name).map_err(|e| e.to_string())?;
                if !delta.is_some_and(|d| d.id == *id && (!d.ops.is_empty() || d.has_conflicts())) {
                    heads.remove(name);
                }
            }
        }
        Ok(self
            .plan
            .selections()
            .into_iter()
            .filter_map(|names| {
                let ids = names
                    .iter()
                    .map(|n| heads.get(n).map(|id| id.0.clone()))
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

    fn evaluate(&self, store: &VepoStore, k: &Key) -> Result<Value, String> {
        let fresh = || {
            if self.observe(store)?.contains(k) {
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
            &self.plan.command,
            &k.profile,
        )?;
        fresh()?;
        match v["status"].as_str() {
            Some("conflicts") => v["status"] = json!("conflict"),
            Some("passed" | "failed" | "integrated" | "mutated") => {}
            _ => return Err("inconclusive diagnostic".into()),
        }
        Ok(v)
    }

    fn work(&self, store: VepoStore) {
        loop {
            let entry = {
                let mut state = self.state.lock().unwrap();
                loop {
                    if state.stop {
                        return;
                    }
                    if let Some(e) = state.entries.iter().find(|e| e.result.get().is_none()) {
                        break Arc::clone(e);
                    }
                    state = self.wake.wait(state).unwrap();
                }
            };
            let result = self
                .evaluate(&store, &entry.key)
                .unwrap_or_else(|why| json!({"status":"unknown","reason":why}));
            // A removed entry is detached forever, even across A -> B -> A.
            let _guard = self.state.lock().unwrap();
            let _ = entry.result.set(result);
            self.wake.notify_all();
        }
    }
}

pub(super) struct Flow {
    session: Arc<Session>,
    worker: Option<thread::JoinHandle<()>>,
}
impl Flow {
    pub(super) fn start(repo: &Path, path: &Path) -> io::Result<Self> {
        let plan = plan::load(path).map_err(io::Error::other)?;
        let store = VepoStore::open(repo).map_err(io::Error::other)?;
        let session = Arc::new(Session {
            repo: repo.to_owned(),
            plan,
            state: Mutex::default(),
            wake: Condvar::new(),
        });
        let work = session.clone();
        let worker = thread::Builder::new()
            .name("vepo-integrate".into())
            .spawn(move || work.work(store))?;
        Ok(Self {
            session,
            worker: Some(worker),
        })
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
            let mut state = session.state.lock().unwrap();
            while !state.stop
                && !cancelled.load(std::sync::atomic::Ordering::Acquire)
                && batch.iter().any(|e| {
                    e.result.get().is_none() && state.entries.iter().any(|now| Arc::ptr_eq(now, e))
                })
            {
                state = session.wake.wait(state).unwrap();
            }
        }
    }

    pub(super) fn wake_waiters(&self) {
        let _guard = self.session.state.lock().unwrap();
        self.session.wake.notify_all();
    }

    pub(super) fn attach(&self, store: Option<&VepoStore>, params: &Value, response: &mut Value) {
        let Some(value) = response.get_mut("structuredContent") else {
            return;
        };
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
                if schedule
                    && !state.entries.iter().any(|e| {
                        e.key
                            .names
                            .iter()
                            .zip(&e.key.ids)
                            .any(|(author, id)| author == &name && value["delta_id"] == *id)
                    })
                {
                    // The saved head might have advanced between the tool's own
                    // read and our observation. Do not attach an unrelated pass.
                    json!({"candidates":[],"status":"unknown","reason":"no matching complete combination","publication_eligible":false})
                } else {
                    state.report(&self.session.plan)
                }
            }
            Err(reason) => {
                state.entries.clear();
                self.session.wake.notify_all();
                json!({"candidates":[],"status":"unknown","reason":reason,"publication_eligible":false})
            }
        };
        drop(state);
        let text = value.to_string();
        response["content"][0]["text"] = json!(text);
    }
}

impl Drop for Flow {
    fn drop(&mut self) {
        self.session.state.lock().unwrap().stop = true;
        self.session.wake.notify_all();
        if let Some(worker) = self.worker.take() {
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
        old.result.set(json!({"status":"passed"})).unwrap();
        assert!(state.entries.iter().all(|e| e.result.get().is_none()));
        state.refresh(vec![key("writer", "two")], false);
        assert!(state.entries.is_empty(), "status cannot schedule work");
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

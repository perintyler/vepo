//! Pure scheduler. The session serializes admission and completion and bounds
//! concurrent starts. We retain one snapshot plus the jobs still occupying lanes.
use std::collections::VecDeque;

use super::{Check, Snapshot};
use anyhow::{ensure, Result};

#[derive(Clone, Debug)]
pub(super) struct Job {
    pub id: u64,
    pub generation: u64,
    pub check: Check,
    pub stale: bool,
}

#[derive(Clone, Default)]
pub(super) struct Queue {
    generation: u64,
    last_id: u64,
    pending: VecDeque<Job>,
    running: Vec<Job>,
    failed: bool,
}

impl Queue {
    pub fn generation(&self) -> u64 {
        self.generation
    }

    pub fn active(&self) -> usize {
        self.running.len()
    }

    /// A candidate queue can be prepared privately before replacing the live
    /// queue. Unchanged running jobs already have pins owned by their workers.
    pub fn pending(&self) -> impl Iterator<Item = &Check> {
        self.pending.iter().map(|job| &job.check)
    }

    pub fn success(&self) -> bool {
        self.generation != 0 && !self.failed && self.pending.is_empty() && self.running.is_empty()
    }

    /// Return just the newly superseded jobs. Stale work still occupies its
    /// lane until completion, and can never follow a subsequent reversion.
    pub fn admit(&mut self, snapshot: Snapshot) -> Result<Vec<Job>> {
        snapshot.validate()?;
        let Snapshot { generation, checks } = snapshot;
        ensure!(
            generation > self.generation,
            "generation must strictly increase"
        );
        ensure!(
            self.last_id.checked_add(checks.len() as u64).is_some(),
            "live job IDs exhausted"
        );

        self.generation = generation;
        self.failed = false;
        let mut superseded = Vec::new();
        for job in &mut self.running {
            if !job.stale && !checks.contains(&job.check) {
                job.stale = true;
                superseded.push(job.clone());
            }
        }
        let mut previous = std::mem::take(&mut self.pending);
        for check in checks {
            if self.running.iter().any(|j| !j.stale && j.check == check) {
                continue;
            }
            let id = if let Some(index) = previous.iter().position(|j| j.check == check) {
                previous.remove(index).unwrap().id
            } else {
                self.last_id += 1;
                self.last_id
            };
            self.pending.push_back(Job {
                id,
                generation,
                check,
                stale: false,
            });
        }
        superseded.extend(previous.into_iter().map(|mut job| {
            job.stale = true;
            job
        }));
        Ok(superseded)
    }

    pub fn start(&mut self) -> Option<Job> {
        let job = self.pending.pop_front()?;
        self.running.push(job.clone());
        Some(job)
    }

    /// Only an uninterrupted chain of identical snapshots for this check
    /// follows the latest generation. Stale events keep their start generation.
    pub fn complete(&mut self, id: u64, success: bool) -> Option<Job> {
        let index = self.running.iter().position(|j| j.id == id)?;
        let mut job = self.running.remove(index);
        if !job.stale {
            job.generation = self.generation;
            self.failed |= !success;
        }
        Some(job)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn check(key: &str, inputs: &str) -> Check {
        Check {
            key: key.into(),
            inputs: inputs.chars().map(|c| c.to_string().repeat(64)).collect(),
            argv: vec!["/usr/bin/true".into()],
            installation: None,
            sdk_build: false,
            readonly_paths: Vec::new(),
        }
    }

    fn snapshot(generation: u64, checks: Vec<Check>) -> Snapshot {
        Snapshot { generation, checks }
    }

    #[test]
    fn virtual_source_overlap_and_reverse_completion() {
        let mut q = Queue::default();
        assert!(!q.success());
        let c = check("unrelated", "c");
        q.admit(snapshot(
            1,
            vec![check("unit", "a"), c.clone(), check("both", "ab")],
        ))
        .unwrap();
        let unit = q.start().unwrap();
        let other = q.start().unwrap();
        let mut candidate = q.clone();
        let dropped = candidate
            .admit(snapshot(
                2,
                vec![check("both", "db"), c, check("unit", "d")],
            ))
            .unwrap();
        assert!(candidate
            .pending()
            .cloned()
            .eq([check("both", "db"), check("unit", "d")]));
        assert!(q.pending().cloned().eq([check("both", "ab")]));
        assert_eq!(q.generation(), 1);
        q = candidate;
        assert_eq!(dropped.len(), 2);
        assert!(dropped.iter().all(|j| j.stale && j.generation == 1));
        assert_eq!(q.active(), 2);
        let followed = q.complete(other.id, true).unwrap();
        assert!(!followed.stale);
        assert_eq!(followed.generation, 2);
        let both = q.start().unwrap();
        assert_eq!(both.check, check("both", "db"));
        q.complete(both.id, true).unwrap();
        let current = q.start().unwrap();
        assert_eq!(current.check, check("unit", "d"));
        assert!(q.start().is_none());
        q.complete(current.id, true).unwrap();
        assert!(!q.success());
        let obsolete = q.complete(unit.id, false).unwrap();
        assert!(obsolete.stale);
        assert_eq!(obsolete.generation, 1);
        assert!(q.success());
    }

    #[test]
    fn virtual_source_no_reversion_or_completed_credit() {
        let mut q = Queue::default();
        let a = check("task", "a");
        q.admit(snapshot(1, vec![a.clone()])).unwrap();
        let old = q.start().unwrap();
        q.admit(snapshot(2, vec![check("task", "b")])).unwrap();
        let dropped = q.admit(snapshot(3, vec![a.clone()])).unwrap();
        assert_eq!(dropped.len(), 1);
        assert_eq!(dropped[0].check, check("task", "b"));
        let fresh = q.start().unwrap();
        assert_ne!(old.id, fresh.id);
        assert!(q.complete(old.id, true).unwrap().stale);
        assert!(q.complete(old.id, true).is_none());
        assert!(!q.success());
        q.complete(fresh.id, false).unwrap();
        assert!(!q.success());
        q.admit(snapshot(4, vec![a.clone()])).unwrap();
        let retry = q.start().unwrap();
        q.complete(retry.id, true).unwrap();
        assert!(q.success());
        q.admit(snapshot(5, vec![a])).unwrap();
        assert!(!q.success());
        assert!(q.start().is_some());
    }

    #[test]
    fn virtual_source_admission_is_atomic_and_failures_stick() {
        let mut q = Queue::default();
        let a = check("first", "a");
        q.admit(snapshot(3, vec![a.clone(), check("second", "b")]))
            .unwrap();
        let first = q.start().unwrap();
        for rejected in [
            snapshot(2, vec![a.clone()]),
            snapshot(3, vec![a.clone()]),
            snapshot(4, vec![a.clone(), a]),
        ] {
            assert!(q.admit(rejected).is_err());
        }
        assert_eq!(q.generation(), 3);
        let second = q.start().unwrap();
        assert!(!q.complete(first.id, false).unwrap().stale);
        q.complete(second.id, true).unwrap();
        assert!(!q.success());
    }

    #[test]
    fn virtual_source_sdk_policy_supersedes_an_active_plain_check() {
        let mut plain = check("unit", "a");
        plain.installation = Some("b".repeat(64));
        let mut sdk = plain.clone();
        sdk.sdk_build = true;
        let mut q = Queue::default();
        q.admit(snapshot(1, vec![plain.clone()])).unwrap();
        let active = q.start().unwrap();
        let removed = q.admit(snapshot(2, vec![sdk.clone()])).unwrap();
        assert_eq!(removed.len(), 1);
        assert!(q.complete(active.id, true).unwrap().stale);
        assert_eq!(q.start().unwrap().check, sdk);

        plain.key = "build".into();
        let batch = snapshot(3, vec![plain, sdk]);
        batch.validate().unwrap();
        assert!(crate::live::validate_artifact(&batch).is_err());
    }

    #[test]
    fn virtual_source_identity_covers_order_and_execution_options() {
        let original = check("both", "ab");
        for changed in [
            check("renamed", "ab"),
            check("both", "ba"),
            check("both", "b"),
            Check {
                installation: Some("f".repeat(64)),
                ..original.clone()
            },
            Check {
                readonly_paths: vec!["src".into()],
                ..original.clone()
            },
            Check {
                argv: vec!["/usr/bin/true".into(), "changed".into()],
                ..original.clone()
            },
        ] {
            let mut q = Queue::default();
            q.admit(snapshot(1, vec![original.clone()])).unwrap();
            let first = q.start().unwrap();
            assert!(q
                .admit(snapshot(2, vec![original.clone()]))
                .unwrap()
                .is_empty());
            let removed = q.admit(snapshot(3, vec![changed.clone()])).unwrap();
            assert_eq!(removed.len(), 1);
            assert_eq!(removed[0].id, first.id);
            let obsolete = q.complete(first.id, true).unwrap();
            assert!(obsolete.stale);
            assert_eq!(obsolete.generation, 1);
            assert!(!q.success());
            assert_eq!(q.start().unwrap().check, changed);
        }
    }

    #[test]
    fn virtual_source_removed_job_cannot_mask_current_failure_in_either_order() {
        for stale_first in [true, false] {
            let mut q = Queue::default();
            let keep = check("keep", "b");
            q.admit(snapshot(1, vec![check("drop", "a"), keep.clone()]))
                .unwrap();
            let old = q.start().unwrap();
            let removed = q.admit(snapshot(2, vec![keep])).unwrap();
            assert_eq!(removed.len(), 1);
            assert_eq!(removed[0].id, old.id);
            let current = q.start().unwrap();
            assert_eq!(current.generation, 2);
            let mut ids = [old.id, current.id];
            if !stale_first {
                ids.reverse();
            }
            for id in ids {
                let result = q.complete(id, false).unwrap();
                assert_eq!(result.stale, id == old.id);
            }
            assert_eq!(q.active(), 0);
            assert!(!q.success());
        }
    }
}

//! Two-level singleflight coordinator:
//! - Level 1: in-process sharded `Mutex<HashMap<String, Arc<InflightSlot>>>` + `Condvar`
//!   (zero-polling instant wakeup).
//! - Level 2: cross-process per-key lockfile `.vepo/compute/inflight/<compute_key>.lock`
//!   via `flock` (per-key, never global).
//! - Lock-free fast path for cache hits happens before calling into singleflight.

use super::ComputeError;
use std::collections::HashMap;
use std::fs::{self, File, OpenOptions};
use std::hash::{Hash, Hasher};
use std::path::{Path, PathBuf};
use std::sync::atomic::AtomicBool;
use std::sync::{Arc, Condvar, Mutex};

const NUM_SHARDS: usize = 64;

#[derive(Debug, Clone)]
pub struct SingleflightResult<T> {
    pub value: T,
    /// `true` if this caller coalesced onto another thread's or process's in-flight execution.
    pub coalesced: bool,
}

enum SlotState<T> {
    Running,
    Completed(Result<T, String>),
}

struct InflightSlot<T> {
    state: Mutex<SlotState<T>>,
    cvar: Condvar,
}

impl<T> InflightSlot<T> {
    fn new() -> Self {
        Self {
            state: Mutex::new(SlotState::Running),
            cvar: Condvar::new(),
        }
    }
}

/// Drop guard ensuring that if a leader panics or unwinds, the slot is removed and all
/// waiting followers are woken up immediately (no deadlock).
struct LeaderGuard<'a, T: Clone> {
    shard: &'a Mutex<HashMap<String, Arc<InflightSlot<T>>>>,
    key: String,
    slot: Arc<InflightSlot<T>>,
    finished: bool,
}

impl<'a, T: Clone> LeaderGuard<'a, T> {
    fn finish(mut self, result: Result<T, String>) {
        self.finished = true;
        {
            let mut map = self.shard.lock().unwrap_or_else(|e| e.into_inner());
            map.remove(&self.key);
        }
        let mut st = self.slot.state.lock().unwrap_or_else(|e| e.into_inner());
        *st = SlotState::Completed(result);
        self.slot.cvar.notify_all();
    }
}

impl<T: Clone> Drop for LeaderGuard<'_, T> {
    fn drop(&mut self) {
        if !self.finished {
            {
                let mut map = self.shard.lock().unwrap_or_else(|e| e.into_inner());
                map.remove(&self.key);
            }
            let mut st = self.slot.state.lock().unwrap_or_else(|e| e.into_inner());
            *st = SlotState::Completed(Err("singleflight leader aborted".into()));
            self.slot.cvar.notify_all();
        }
    }
}

/// Per-key cross-process flock guard.
struct CrossProcessLock {
    _file: File,
    lock_path: PathBuf,
}

impl CrossProcessLock {
    fn acquire(
        inflight_dir: &Path,
        key: &str,
        cancel: Option<&AtomicBool>,
    ) -> Result<Self, ComputeError> {
        fs::create_dir_all(inflight_dir)?;
        let safe_key: String = key
            .chars()
            .filter(|c| c.is_ascii_alphanumeric() || *c == '_' || *c == '-')
            .take(64)
            .collect();
        let lock_path = inflight_dir.join(format!("{safe_key}.lock"));
        let file = OpenOptions::new()
            .create(true)
            .read(true)
            .write(true)
            .truncate(false)
            .open(&lock_path)?;
        if let Some(flag) = cancel {
            super::lock_interruptibly(flag, || file.try_lock())?;
        } else {
            acquire_flock_exclusive(&file)?;
        }
        Ok(Self {
            _file: file,
            lock_path,
        })
    }
}

impl Drop for CrossProcessLock {
    fn drop(&mut self) {
        #[cfg(unix)]
        {
            use std::os::unix::io::AsRawFd;
            unsafe {
                libc::flock(self._file.as_raw_fd(), libc::LOCK_UN);
            }
        }
        let _ = &self.lock_path;
    }
}

#[cfg(unix)]
fn acquire_flock_exclusive(file: &File) -> std::io::Result<()> {
    use std::os::unix::io::AsRawFd;
    loop {
        let rc = unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX) };
        if rc == 0 {
            return Ok(());
        }
        let err = std::io::Error::last_os_error();
        if err.kind() != std::io::ErrorKind::Interrupted {
            return Err(err);
        }
    }
}

#[cfg(not(unix))]
fn acquire_flock_exclusive(_file: &File) -> std::io::Result<()> {
    Ok(())
}

/// Sharded in-process + per-key cross-process singleflight coordinator.
pub struct Singleflight<T: Clone> {
    shards: Vec<Mutex<HashMap<String, Arc<InflightSlot<T>>>>>,
    inflight_dir: PathBuf,
}

impl<T: Clone> Singleflight<T> {
    pub fn new(compute_root: &Path) -> Self {
        let mut shards = Vec::with_capacity(NUM_SHARDS);
        for _ in 0..NUM_SHARDS {
            shards.push(Mutex::new(HashMap::new()));
        }
        Self {
            shards,
            inflight_dir: compute_root.join("inflight"),
        }
    }

    fn shard_for(&self, key: &str) -> &Mutex<HashMap<String, Arc<InflightSlot<T>>>> {
        let mut hasher = std::collections::hash_map::DefaultHasher::new();
        key.hash(&mut hasher);
        let idx = (hasher.finish() as usize) % NUM_SHARDS;
        &self.shards[idx]
    }

    /// Execute `work` at most once per `key` across concurrent threads and processes.
    ///
    /// - `recheck_cache` is invoked by the leader *after* acquiring the cross-process per-key
    ///   lock; if another process populated the cache while we waited, returns `coalesced = true`
    ///   without running `work`.
    /// - In-process followers sleep on a `Condvar` (zero polling) and receive the leader's
    ///   result immediately with `coalesced = true`.
    pub fn run<FRecheck, FWork>(
        &self,
        key: &str,
        recheck_cache: FRecheck,
        work: FWork,
    ) -> Result<SingleflightResult<T>, ComputeError>
    where
        FRecheck: FnOnce() -> Result<Option<T>, ComputeError>,
        FWork: FnOnce() -> Result<T, ComputeError>,
    {
        self.run_with_cancel(key, None, recheck_cache, work)
    }

    pub(super) fn run_with_cancel(
        &self,
        key: &str,
        cancel: Option<&AtomicBool>,
        recheck_cache: impl FnOnce() -> Result<Option<T>, ComputeError>,
        work: impl FnOnce() -> Result<T, ComputeError>,
    ) -> Result<SingleflightResult<T>, ComputeError> {
        // A cancellable verification runs one revision sequentially. Coordinate
        // with independent callers via the same file lock and durable success
        // cache, without broadcasting a leader's cancellation to local waiters.
        if cancel.is_some() {
            let _lock = CrossProcessLock::acquire(&self.inflight_dir, key, cancel)?;
            super::check_cancelled(cancel)?;
            if let Some(value) = recheck_cache()? {
                return Ok(SingleflightResult {
                    value,
                    coalesced: true,
                });
            }
            super::check_cancelled(cancel)?;
            return Ok(SingleflightResult {
                value: work()?,
                coalesced: false,
            });
        }
        let shard = self.shard_for(key);

        // Level 1: in-process sharded singleflight.
        let (slot, is_leader) = {
            let mut map = shard.lock().unwrap_or_else(|e| e.into_inner());
            if let Some(existing) = map.get(key) {
                (Arc::clone(existing), false)
            } else {
                let s = Arc::new(InflightSlot::new());
                map.insert(key.to_string(), Arc::clone(&s));
                (s, true)
            }
        };

        if !is_leader {
            let mut st = slot.state.lock().unwrap_or_else(|e| e.into_inner());
            loop {
                match &*st {
                    SlotState::Running => {
                        st = slot.cvar.wait(st).unwrap_or_else(|e| e.into_inner());
                    }
                    SlotState::Completed(Ok(val)) => {
                        return Ok(SingleflightResult {
                            value: val.clone(),
                            coalesced: true,
                        });
                    }
                    SlotState::Completed(Err(msg)) => {
                        return Err(ComputeError::Execution(msg.clone()));
                    }
                }
            }
        }

        let guard = LeaderGuard {
            shard,
            key: key.to_string(),
            slot,
            finished: false,
        };

        // Level 2: cross-process per-key lockfile.
        let _xproc_lock = match CrossProcessLock::acquire(&self.inflight_dir, key, None) {
            Ok(lock) => lock,
            Err(e) => {
                let msg = e.to_string();
                guard.finish(Err(msg));
                return Err(e);
            }
        };

        // Double-check cache after acquiring cross-process lock.
        match recheck_cache() {
            Ok(Some(cached)) => {
                guard.finish(Ok(cached.clone()));
                return Ok(SingleflightResult {
                    value: cached,
                    coalesced: true,
                });
            }
            Ok(None) => {}
            Err(e) => {
                let msg = e.to_string();
                guard.finish(Err(msg));
                return Err(e);
            }
        }

        match work() {
            Ok(val) => {
                guard.finish(Ok(val.clone()));
                Ok(SingleflightResult {
                    value: val,
                    coalesced: false,
                })
            }
            Err(e) => {
                let msg = e.to_string();
                guard.finish(Err(msg));
                Err(e)
            }
        }
    }
}

#[cfg(all(test, unix))]
mod tests {
    use super::*;
    use std::sync::atomic::Ordering;

    #[test]
    fn virtual_cancelled_waiter_does_not_interrupt_the_producer() {
        let dir = tempfile::tempdir().unwrap();
        let flight = Singleflight::new(dir.path());
        let flag = AtomicBool::new(false);
        let result = flight
            .run(
                "key",
                || Ok(None),
                || {
                    std::thread::scope(|scope| {
                        let waiter = scope.spawn(|| {
                            flight.run_with_cancel(
                                "key",
                                Some(&flag),
                                || panic!("still locked"),
                                || panic!("cancelled work"),
                            )
                        });
                        flag.store(true, Ordering::Release);
                        let err = waiter.join().unwrap().unwrap_err();
                        assert!(err.to_string().contains("cancelled"));
                    });
                    Ok(42)
                },
            )
            .unwrap();
        assert_eq!(result.value, 42);
        assert!(!result.coalesced);
        flag.store(false, Ordering::Release);
        let next = flight
            .run_with_cancel("key", Some(&flag), || Ok(Some(42)), || panic!("reran"))
            .unwrap();
        assert!(next.coalesced);
    }
}

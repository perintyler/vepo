//! Foreground session. One controller owns all admission, dispatch and credit
//! decisions. Workers run only immutable attempts on independent store handles.
mod compose;
mod protocol;
mod queue;

pub use protocol::*;

use crate::diagnostic::{self, Diagnostic};
use crate::vfs_engine::Artifact;
use anyhow::{anyhow, ensure, Result};
use queue::{Job, Queue};
use std::{
    collections::HashMap,
    path::Path,
    sync::{
        atomic::{AtomicBool, Ordering},
        Arc,
    },
    thread::{self, JoinHandle},
    time::Duration,
};
use vepo_core::{store::ReadPins, VepoConfig, VepoStore};

/// Send one CLI or MCP request to the trusted foreground team watcher.
/// A lost reply is ambiguous. Query status before resubmitting the saved ID.
#[cfg(unix)]
pub fn team_request(store: &VepoStore, action: impl serde::Serialize) -> Result<serde_json::Value> {
    use anyhow::Context;
    use std::{io::Write, net::Shutdown, os::unix::net::UnixStream};

    ensure!(
        cfg!(target_os = "linux"),
        "team requires Linux virtual execution"
    );
    let bytes = serde_json::to_vec(&action)?;
    ensure!(bytes.len() <= 4096, "team request too large");
    let mut client = UnixStream::connect(store.vepo_dir().join("team.sock"))
        .context("start vepo team watch on the same repository")?;
    client.set_read_timeout(Some(Duration::from_secs(30)))?;
    client.write_all(&bytes)?;
    client.shutdown(Shutdown::Write)?;
    let response: serde_json::Value = serde_json::from_reader(client)?;
    if let Some(err) = response["error"].as_str() {
        anyhow::bail!("{err}")
    }
    ensure!(response["ok"].is_object(), "invalid team response");
    Ok(response["ok"].clone())
}

pub fn finite(
    root: &Path,
    store: &VepoStore,
    jobs: usize,
    cancellation: Option<&AtomicBool>,
    snapshot: Snapshot,
    emit: impl FnMut(&Event) -> Result<()>,
) -> Result<bool> {
    finite_configured(
        root,
        store,
        jobs,
        cancellation,
        snapshot,
        VepoConfig::load_checked(root)?,
        emit,
    )
}

/// Run a finite snapshot with the host policy admitted by the caller.
pub fn finite_configured(
    root: &Path,
    store: &VepoStore,
    jobs: usize,
    cancellation: Option<&AtomicBool>,
    snapshot: Snapshot,
    config: VepoConfig,
    emit: impl FnMut(&Event) -> Result<()>,
) -> Result<bool> {
    run(
        Session {
            root,
            store,
            config,
        },
        jobs,
        cancellation,
        Feed::Once(snapshot),
        None,
        emit,
    )
}

pub fn stream(
    root: &Path,
    store: &VepoStore,
    jobs: usize,
    cancellation: Option<&AtomicBool>,
    emit: impl FnMut(&Event) -> Result<()>,
) -> Result<bool> {
    stream_configured(
        root,
        store,
        jobs,
        cancellation,
        None,
        VepoConfig::load_checked(root)?,
        emit,
    )
}

/// One explicitly ordered batch. Validate framing and the entire cohort before
/// any command starts. The caller declares which inputs suffice for the build.
pub fn artifact_batch(
    root: &Path,
    store: &VepoStore,
    jobs: usize,
    cancellation: Option<&AtomicBool>,
    dir: &str,
    emit: impl FnMut(&Event) -> Result<()>,
) -> Result<bool> {
    stream_configured(
        root,
        store,
        jobs,
        cancellation,
        Some(dir),
        VepoConfig::load_checked(root)?,
        emit,
    )
}

/// Keep the admitted policy across input framing and all worker generations.
pub fn stream_configured(
    root: &Path,
    store: &VepoStore,
    jobs: usize,
    cancellation: Option<&AtomicBool>,
    artifact_dir: Option<&str>,
    config: VepoConfig,
    emit: impl FnMut(&Event) -> Result<()>,
) -> Result<bool> {
    let feed = match artifact_dir {
        Some(dir) => {
            validate_jobs(jobs)?;
            ensure!(
                vepo_core::validate_rel_path(dir)? == dir,
                "expected a canonical artifact directory"
            );
            let mut feed = Feed::Stdin(Vec::new());
            let mut batch = None;
            while !matches!(feed, Feed::Closed) {
                ensure!(
                    !cancellation.is_some_and(|flag| flag.load(Ordering::Acquire)),
                    "live session cancelled"
                );
                if let Some(snapshot) = feed.next(true)? {
                    ensure!(
                        batch.is_none(),
                        "artifact mode requires exactly one snapshot"
                    );
                    validate_artifact(&snapshot)?;
                    batch = Some(snapshot);
                }
            }
            Feed::Once(batch.ok_or_else(|| anyhow!("missing artifact snapshot"))?)
        }
        None => Feed::Stdin(Vec::new()),
    };
    run(
        Session {
            root,
            store,
            config,
        },
        jobs,
        cancellation,
        feed,
        artifact_dir,
        emit,
    )
}

/// Every consumer tests this explicit build. This does not certify that
/// building with additional consumer-only inputs would yield the same files.
pub fn validate_artifact(snapshot: &Snapshot) -> Result<()> {
    snapshot.validate()?;
    ensure!(
        snapshot.checks.len() >= 2,
        "artifact mode requires a producer and consumers"
    );
    let producer = &snapshot.checks[0];
    for consumer in &snapshot.checks[1..] {
        ensure!(
            consumer.inputs.starts_with(&producer.inputs),
            "expected producer inputs as an exact prefix"
        );
        ensure!(
            consumer.installation == producer.installation
                && consumer.readonly_paths == producer.readonly_paths,
            "artifact installation and readonly paths must match"
        );
    }
    Ok(())
}

struct Published {
    producer: String,
    data: Artifact,
}

enum Task {
    Normal,
    Build(String),
    Consume(Arc<Published>),
}

/// Let a local controller supply complete immutable selections. All admission,
/// supersession, cancellation, pinning and result credit still belong to live.
pub fn follow(
    root: &Path,
    store: &VepoStore,
    jobs: usize,
    cancel: &AtomicBool,
    dir: Option<&str>,
    mut poll: impl FnMut() -> Result<Option<Snapshot>>,
    emit: impl FnMut(&Event) -> Result<()>,
) -> Result<bool> {
    run(
        Session {
            root,
            store,
            config: VepoConfig::load_checked(root)?,
        },
        jobs,
        Some(cancel),
        Feed::Poll(&mut poll),
        dir,
        emit,
    )
}

enum Feed<'a> {
    Poll(&'a mut dyn FnMut() -> Result<Option<Snapshot>>),
    Once(Snapshot),
    Stdin(Vec<u8>),
    Closed,
}

const TICK: Duration = Duration::from_millis(25);

impl Feed<'_> {
    // Never block waiting for a complete line. The controller must be able
    // to observe cancellation and completions even halfway through a frame.
    fn next(&mut self, wait: bool) -> Result<Option<Snapshot>> {
        match self {
            Self::Poll(poll) => {
                if wait {
                    thread::sleep(TICK);
                }
                poll()
            }
            Self::Once(_) => {
                let Self::Once(snapshot) = std::mem::replace(self, Self::Closed) else {
                    unreachable!()
                };
                Ok(Some(snapshot))
            }
            Self::Closed => {
                if wait {
                    thread::sleep(TICK);
                }
                Ok(None)
            }
            Self::Stdin(buffer) => {
                if !buffer.contains(&b'\n') {
                    ensure!(buffer.len() <= MAX_LINE_BYTES, "live request too large");
                    match poll_stdin(buffer, wait)? {
                        None => return Ok(None),
                        Some(0) => {
                            let result = if buffer.is_empty() {
                                None
                            } else {
                                Some(parse_snapshot(buffer)?)
                            };
                            *self = Self::Closed;
                            return Ok(result);
                        }
                        Some(_) => {}
                    }
                }
                if let Some(i) = buffer.iter().position(|&b| b == b'\n') {
                    let result = Some(parse_snapshot(&buffer[..i])?);
                    buffer.drain(..=i);
                    Ok(result)
                } else {
                    Ok(None)
                }
            }
        }
    }
}

/// Poll a foreground JSON transport for stdin readiness (including EOF).
/// Returns BrokenPipe if stdout has disconnected. Retry after false. Limit
/// each wait so closure is detected even on Darwin, where monitoring stdout
/// for hangup also requests writable notifications and must be done separately.
#[cfg(unix)]
pub fn poll_stdio(timeout_ms: i32) -> std::io::Result<bool> {
    check_output()?;
    let mut fd = libc::pollfd {
        fd: libc::STDIN_FILENO,
        events: libc::POLLIN,
        revents: 0,
    };
    // SAFETY: poll receives exactly one valid descriptor slot.
    let ready = unsafe { libc::poll(&mut fd, 1, timeout_ms.clamp(0, 100)) };
    if ready < 0 {
        let err = std::io::Error::last_os_error();
        if err.kind() != std::io::ErrorKind::Interrupted {
            return Err(err);
        }
    }
    Ok(ready > 0)
}

#[cfg(unix)]
fn poll_stdin(buffer: &mut Vec<u8>, wait: bool) -> Result<Option<usize>> {
    use std::io;
    if !poll_stdio(if wait { TICK.as_millis() as i32 } else { 0 })? {
        return Ok(None);
    }
    let mut chunk = [0u8; 8192];
    // SAFETY: read receives a writable buffer of the given length.
    // CLI owns stdin exclusively.
    let n = unsafe { libc::read(libc::STDIN_FILENO, chunk.as_mut_ptr().cast(), chunk.len()) };
    if n < 0 {
        let err = io::Error::last_os_error();
        if matches!(
            err.kind(),
            io::ErrorKind::Interrupted | io::ErrorKind::WouldBlock
        ) {
            return Ok(None);
        }
        return Err(err.into());
    }
    buffer.extend_from_slice(&chunk[..n as usize]);
    Ok(Some(n as usize))
}

#[cfg(not(unix))]
fn poll_stdin(_: &mut Vec<u8>, _: bool) -> Result<Option<usize>> {
    anyhow::bail!("live streaming requires Unix")
}

// Broken pipes must also abort idle sessions and long-running checks,
// even when the controller has no events ready to write.
#[cfg(unix)]
fn check_output() -> std::io::Result<()> {
    let mut fd = libc::pollfd {
        fd: libc::STDOUT_FILENO,
        // Darwin only reports a disconnected pipe when monitoring writes.
        events: libc::POLLOUT,
        revents: 0,
    };
    // SAFETY: poll receives exactly one valid descriptor slot.
    if unsafe { libc::poll(&mut fd, 1, 0) } < 0 {
        let err = std::io::Error::last_os_error();
        if err.kind() != std::io::ErrorKind::Interrupted {
            return Err(err);
        }
    }
    if fd.revents & (libc::POLLERR | libc::POLLHUP | libc::POLLNVAL) != 0 {
        return Err(std::io::Error::new(
            std::io::ErrorKind::BrokenPipe,
            "live output closed",
        ));
    }
    Ok(())
}

struct Active<'a> {
    id: u64,
    started_generation: u64,
    integrated: String,
    _pins: ReadPins<'a>,
    handle: JoinHandle<Result<(Diagnostic, Option<Artifact>)>>,
}

impl Active<'_> {
    fn finish(self, queue: &mut Queue, cancelled: bool) -> Result<(Event, Option<Artifact>)> {
        let result = self
            .handle
            .join()
            .map_err(|_| anyhow!("live worker panicked"))?;
        let (result, artifact) = match result {
            Ok((d, a)) => (Ok(d), a),
            Err(e) => (Err(e), None),
        };
        let success = !cancelled
            && result.as_ref().is_ok_and(|d| {
                d.exec.exit_code == 0 && d.receipt.retired && d.delta_id == self.integrated
            });
        let job = queue
            .complete(self.id, success)
            .ok_or_else(|| anyhow!("unknown live job"))?;
        let (diagnostic, error) = match result {
            Ok(d) => (Some(d), None),
            Err(e) => (None, Some(format!("{e:#}"))),
        };
        macro_rules! terminal {
            ($kind:ident) => {
                Event::$kind {
                    generation: job.generation,
                    started_generation: self.started_generation,
                    key: job.check.key,
                    inputs: job.check.inputs,
                    integrated: self.integrated,
                    diagnostic,
                    error,
                    stale: job.stale,
                }
            };
        }
        Ok((
            if cancelled {
                terminal!(Cancelled)
            } else if success {
                terminal!(Finished)
            } else {
                terminal!(Failed)
            },
            artifact,
        ))
    }
}

fn launch<'a>(
    root: &Path,
    job: Job,
    (integrated, pins): (String, ReadPins<'a>),
    stop: Arc<AtomicBool>,
    config: Arc<VepoConfig>,
    task: Task,
) -> Result<Active<'a>> {
    let root = root.to_owned();
    let target = integrated.clone();
    let check = job.check;
    let handle = thread::Builder::new().spawn(move || {
        let store = VepoStore::open(&root)?;
        let request = diagnostic::Request {
            cancellation: Some(&stop),
            target: &target,
            draft_token: None,
            installation: check.installation.as_deref(),
            command: &check.argv,
            capture: false,
            readonly: check.readonly_paths,
        };
        match task {
            Task::Normal => {
                diagnostic::run_configured(&root, &store, request, &config).map(|d| (d, None))
            }
            Task::Build(dir) => diagnostic::produce(&root, &store, request, &config, &dir),
            Task::Consume(x) => {
                diagnostic::consume(&root, &store, request, &config, &x.data, &x.producer)
                    .map(|d| (d, None))
            }
        }
    })?;
    Ok(Active {
        id: job.id,
        started_generation: job.generation,
        integrated,
        _pins: pins,
        handle,
    })
}

struct Session<'a> {
    root: &'a Path,
    store: &'a VepoStore,
    config: VepoConfig,
}

fn run(
    Session {
        root,
        store,
        config,
    }: Session<'_>,
    jobs: usize,
    cancellation: Option<&AtomicBool>,
    mut feed: Feed<'_>,
    artifact_dir: Option<&str>,
    mut emit: impl FnMut(&Event) -> Result<()>,
) -> Result<bool> {
    validate_jobs(jobs)?;
    // Pin the host execution policy, including configured readonly paths,
    // across every generation of this stream.
    let config = Arc::new(config);
    #[cfg(unix)]
    let streaming = matches!(feed, Feed::Stdin(_) | Feed::Poll(_)) || artifact_dir.is_some();
    let check_cancelled = || {
        #[cfg(unix)]
        if streaming {
            check_output()?;
        }
        ensure!(
            !cancellation.is_some_and(|flag| flag.load(Ordering::Acquire)),
            "live session cancelled"
        );
        Ok::<_, anyhow::Error>(())
    };
    let stop = Arc::new(AtomicBool::new(false));
    let mut queue = Queue::default();
    let mut pending = HashMap::new();
    let mut active: Vec<Active<'_>> = Vec::new();
    let mut ready: Option<Arc<Published>> = None;
    let mut fixed: Option<Check> = None;
    let mut wait = false;
    let outcome = (|| -> Result<bool> {
        loop {
            check_cancelled()?;
            if let Some(mut snapshot) = feed.next(wait)? {
                if artifact_dir.is_some() {
                    validate_artifact(&snapshot)?;
                    let producer = &snapshot.checks[0];
                    ensure!(
                        fixed.get_or_insert_with(|| producer.clone()) == producer,
                        "cannot replace a session build"
                    );
                    // Until it finishes, the existing queue follows the identical
                    // in-flight producer. Later selections only rerun consumers.
                    if ready.is_some() {
                        snapshot.checks.remove(0);
                    }
                }
                // Stage the transition privately. Publish only once every
                // pending check has been resolved and pinned. Following jobs
                // retain their original pins and exact integrated ID.
                let mut next = queue.clone();
                let superseded = next.admit(snapshot)?;
                let mut prepared = HashMap::new();
                for check in next.pending() {
                    check_cancelled()?;
                    prepared.insert(
                        check.key.clone(),
                        compose::prepare(root, store, &check.inputs)?,
                    );
                }
                check_cancelled()?;
                queue = next;
                pending = prepared;
                emit(&Event::Accepted {
                    generation: queue.generation(),
                })?;
                for job in superseded {
                    emit(&Event::Superseded {
                        generation: job.generation,
                        key: job.check.key,
                        inputs: job.check.inputs,
                    })?;
                }
            }
            wait = true;
            while let Some(index) = active.iter().position(|a| a.handle.is_finished()) {
                check_cancelled()?;
                let (event, artifact) = active.swap_remove(index).finish(&mut queue, false)?;
                emit(&event)?;
                if artifact_dir.is_some() && ready.is_none() {
                    let Event::Finished { integrated, .. } = event else {
                        return Ok(false);
                    };
                    ready = Some(Arc::new(Published {
                        producer: integrated,
                        data: artifact.ok_or_else(|| anyhow!("missing producer artifact"))?,
                    }));
                }
                wait = false;
            }
            while queue.active() < jobs {
                check_cancelled()?;
                // FIFO admission makes the producer the only runnable check
                // until it has retired and sealed its output.
                let task = match (artifact_dir, &ready) {
                    (None, _) => Task::Normal,
                    (Some(_), Some(x)) => Task::Consume(Arc::clone(x)),
                    (Some(dir), None) if active.is_empty() => Task::Build(dir.to_owned()),
                    _ => break,
                };
                let Some(job) = queue.start() else { break };
                let prepared = pending
                    .remove(&job.check.key)
                    .ok_or_else(|| anyhow!("missing live selection"))?;
                let started = Event::Started {
                    generation: job.generation,
                    key: job.check.key.clone(),
                    inputs: job.check.inputs.clone(),
                    integrated: prepared.0.clone(),
                };
                active.push(launch(
                    root,
                    job,
                    prepared,
                    Arc::clone(&stop),
                    Arc::clone(&config),
                    task,
                )?);
                emit(&started)?;
                wait = false;
            }
            if matches!(feed, Feed::Closed) && active.is_empty() {
                check_cancelled()?;
                return Ok(queue.success());
            }
        }
    })();

    // On malformed input, output failure or interruption, signal every lane
    // before joining any. Keep all pins until the respective worker retires.
    stop.store(true, Ordering::Release);
    for worker in active {
        if let Ok((event, _)) = worker.finish(&mut queue, true) {
            let _ = emit(&event);
        }
    }
    emit(&Event::Summary {
        generation: queue.generation(),
        success: matches!(outcome, Ok(true)),
    })?;
    outcome
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn virtual_source_live_frames_survive_read_ahead() {
        let mut feed = Feed::Stdin(
            b"{\"generation\":1,\"checks\":[]}\n{\"generation\":2,\"checks\":[]}\n\n".to_vec(),
        );
        for generation in [1, 2] {
            assert_eq!(feed.next(false).unwrap().unwrap().generation, generation);
        }
        assert!(feed.next(false).is_err());
        let mut oversized = Feed::Stdin(vec![b' '; MAX_LINE_BYTES + 1]);
        assert!(oversized.next(false).is_err());
    }
}

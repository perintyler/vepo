use serde::{Deserialize, Serialize};
use std::path::{Path, PathBuf};
use std::time::Duration;

/// Metadata filename written at the root of an active leased slot for zero-env discovery.
pub const SLOT_META_FILE: &str = ".vepo-slot-meta";

/// Zero-env lease discovery metadata stored in `<slot_dir>/.vepo-slot-meta`.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct SlotMeta {
    pub delta: String,
    pub sock_path: String,
    pub slot_dir: String,
    pub repo_root: String,
}

/// Write `.vepo-slot-meta` into `slot_dir`.
pub fn write_slot_meta(slot_dir: &Path, meta: &SlotMeta) -> std::io::Result<()> {
    let bytes = serde_json::to_vec(meta).map_err(std::io::Error::other)?;
    std::fs::write(slot_dir.join(SLOT_META_FILE), bytes)
}

/// Remove `.vepo-slot-meta` from `slot_dir` if present.
pub fn remove_slot_meta(slot_dir: &Path) {
    let _ = std::fs::remove_file(slot_dir.join(SLOT_META_FILE));
}

/// Walk ancestors of `cwd` (up to 32 levels) looking for `.vepo-slot-meta` and parse it.
pub fn discover_slot_meta(cwd: &Path) -> Option<SlotMeta> {
    for dir in cwd.ancestors().take(32) {
        let candidate = dir.join(SLOT_META_FILE);
        if candidate.is_file() {
            if let Ok(bytes) = std::fs::read(&candidate) {
                if let Ok(meta) = serde_json::from_slice::<SlotMeta>(&bytes) {
                    return Some(meta);
                }
            }
        }
    }
    None
}

/// Discover `.vepo-slot-meta` from `cwd`, but ONLY if it belongs to `repo_root`
/// (matching either `meta.repo_root` or `meta.slot_dir` after canonicalization).
/// Prevents an outer Vepo slot from leaking its delta into commands/tests targeting
/// a completely different repository.
pub fn discover_slot_meta_for_repo(cwd: &Path, repo_root: &Path) -> Option<SlotMeta> {
    let meta = discover_slot_meta(cwd)?;
    let canon_target = std::fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let canon_meta_repo =
        std::fs::canonicalize(&meta.repo_root).unwrap_or_else(|_| PathBuf::from(&meta.repo_root));
    if canon_meta_repo == canon_target {
        return Some(meta);
    }
    let canon_meta_slot =
        std::fs::canonicalize(&meta.slot_dir).unwrap_or_else(|_| PathBuf::from(&meta.slot_dir));
    if canon_meta_slot == canon_target {
        return Some(meta);
    }
    None
}

/// Compute the Unix domain socket path for a live lease daemon serving `(repo_root, target)`.
pub fn lease_sock_path(repo_root: &Path, target: &str) -> PathBuf {
    let canon = std::fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let key = format!("{}\0{}", canon.to_string_lossy(), target);
    let h = blake3::hash(key.as_bytes()).to_hex().to_string();
    PathBuf::from(format!("/tmp/vepo-l-{}.sock", &h[..16]))
}

/// Shared by the daemon and every client that could otherwise fall through
/// to a new writable checkout when the owning daemon is gone.
pub fn transition_path(repo_root: &Path, target: &str) -> PathBuf {
    let hash = blake3::hash(target.as_bytes()).to_hex();
    repo_root
        .join(".vepo/leases")
        .join(format!("{}.transition", &hash[..16]))
}

pub fn require_no_transition(repo_root: &Path, target: &str) -> Result<(), String> {
    let path = transition_path(repo_root, target);
    if path.try_exists().map_err(|e| e.to_string())? {
        return Err(format!("Slot `{target}` has an unfinished transition. Stop writers and run `vepo slot create {target}` to resume. Keep {} intact.", path.display()));
    }
    Ok(())
}

/// Typed outcome of requesting a live lease daemon to checkpoint its dirty slot writes.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum LeaseCheckpointOutcome {
    /// No active lease daemon is listening for this `(repo_root, target)`.
    NoActiveLease,
    /// The lease daemon acknowledged the checkpoint (`ok: true`).
    Ok { delta_id: Option<String> },
    /// The lease daemon returned an error (`ok: false`), closed the socket, or sent malformed JSON.
    Failed(String),
    /// The checkpoint request or acknowledgement timed out.
    TimedOut,
}

/// Request a live lease daemon for `(repo_root, target)` to checkpoint any pending writes.
pub fn checkpoint_active_lease(
    repo_root: &Path,
    target: &str,
    read_timeout: Duration,
) -> LeaseCheckpointOutcome {
    let sock = lease_sock_path(repo_root, target);
    let result = checkpoint_active_lease_at_sock(&sock, read_timeout);
    if result == LeaseCheckpointOutcome::NoActiveLease {
        if let Err(detail) = require_no_transition(repo_root, target) {
            return LeaseCheckpointOutcome::Failed(detail);
        }
    }
    result
}

/// Request a live lease daemon listening at `sock` to checkpoint any pending writes.
#[cfg(unix)]
pub fn checkpoint_active_lease_at_sock(
    sock: &Path,
    read_timeout: Duration,
) -> LeaseCheckpointOutcome {
    use std::io::{self, BufRead, BufReader, Write};
    use std::os::unix::net::UnixStream;

    if !sock.exists() {
        return LeaseCheckpointOutcome::NoActiveLease;
    }

    let mut stream = match UnixStream::connect(sock) {
        Ok(s) => s,
        Err(e)
            if matches!(
                e.kind(),
                io::ErrorKind::ConnectionRefused | io::ErrorKind::NotFound
            ) =>
        {
            return LeaseCheckpointOutcome::NoActiveLease;
        }
        Err(e) => {
            return LeaseCheckpointOutcome::Failed(format!(
                "failed to connect to lease socket: {e}"
            ));
        }
    };

    let _ = stream.set_write_timeout(Some(Duration::from_millis(200)));
    let _ = stream.set_read_timeout(Some(read_timeout));

    let payload: &[u8] = if vepo_core::events::events_enabled() {
        b"{\"op\":\"checkpoint\",\"capture\":true}\n"
    } else {
        b"{\"op\":\"checkpoint\",\"capture\":true,\"events_off\":true}\n"
    };
    if let Err(e) = stream.write_all(payload).and_then(|()| stream.flush()) {
        if matches!(
            e.kind(),
            io::ErrorKind::WouldBlock | io::ErrorKind::TimedOut
        ) {
            return LeaseCheckpointOutcome::TimedOut;
        }
        return LeaseCheckpointOutcome::Failed(format!(
            "failed to send lease checkpoint request: {e}"
        ));
    }

    let mut resp = String::new();
    match BufReader::new(stream).read_line(&mut resp) {
        Ok(0) => LeaseCheckpointOutcome::Failed("malformed lease checkpoint reply".to_string()),
        Ok(_) => match serde_json::from_str::<serde_json::Value>(resp.trim()) {
            Ok(v) => match v.get("ok").and_then(|b| b.as_bool()) {
                Some(true) => LeaseCheckpointOutcome::Ok {
                    delta_id: v
                        .get("delta_id")
                        .and_then(|s| s.as_str())
                        .map(str::to_string),
                },
                Some(false) => {
                    let msg = v
                        .get("error")
                        .and_then(|s| s.as_str())
                        .unwrap_or("lease checkpoint failed")
                        .to_string();
                    LeaseCheckpointOutcome::Failed(msg)
                }
                None => {
                    LeaseCheckpointOutcome::Failed("malformed lease checkpoint reply".to_string())
                }
            },
            Err(_) => {
                LeaseCheckpointOutcome::Failed("malformed lease checkpoint reply".to_string())
            }
        },
        Err(e)
            if matches!(
                e.kind(),
                io::ErrorKind::WouldBlock | io::ErrorKind::TimedOut
            ) =>
        {
            LeaseCheckpointOutcome::TimedOut
        }
        Err(e) => {
            LeaseCheckpointOutcome::Failed(format!("failed to read lease checkpoint reply: {e}"))
        }
    }
}

#[cfg(not(unix))]
pub fn checkpoint_active_lease_at_sock(
    _sock: &Path,
    _read_timeout: Duration,
) -> LeaseCheckpointOutcome {
    LeaseCheckpointOutcome::NoActiveLease
}

/// Where a run with capture off (`vepo run --no-capture`, MCP `vepo_run` with
/// `capture: false`) executes.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CaptureOffExecution {
    /// In a Slot of its own, mounted from the Delta and never saved.
    OwnSlot,
}

/// The one place that decides where a capture-off run of `target` executes. The CLI and the
/// MCP server both call it before resolving the Delta.
///
/// Contract: nothing a capture-off command writes may ever become visible to a save. A lease
/// saves whatever is in its Slot (autosave, checkpoint, sync, end) and cannot tell a command's
/// writes from the user's edits, so such a command never executes in a leased Slot. The
/// mechanism behind the contract is replaceable: add a variant here when a cheaper way to
/// discard one command's writes exists.
///
/// Today the run gets its own Slot built from the Delta. For it to see the unsaved work in an
/// active lease's Slot, that lease first saves its own pending work, which is the user's and
/// would be saved anyway. If that save fails the run does not start, and the error is returned.
pub fn plan_capture_off_run(repo_root: &Path, target: &str) -> Result<CaptureOffExecution, String> {
    match checkpoint_active_lease(repo_root, target, Duration::from_secs(30)) {
        LeaseCheckpointOutcome::NoActiveLease | LeaseCheckpointOutcome::Ok { .. } => {
            Ok(CaptureOffExecution::OwnSlot)
        }
        LeaseCheckpointOutcome::Failed(detail) => Err(format!(
            "cannot run `{target}` with capture off: the active lease could not save its pending work ({detail})"
        )),
        LeaseCheckpointOutcome::TimedOut => Err(format!(
            "cannot run `{target}` with capture off: the active lease timed out saving its pending work"
        )),
    }
}

/// Send one JSON request to the lease daemon for `(repo_root, target)` and return its reply.
/// `Ok(None)` means no daemon is listening.
#[cfg(unix)]
fn lease_request(
    repo_root: &Path,
    target: &str,
    req: &serde_json::Value,
    read_timeout: Duration,
) -> Result<Option<serde_json::Value>, String> {
    use std::io::{self, BufRead, BufReader, Write};
    use std::os::unix::net::UnixStream;

    let sock = lease_sock_path(repo_root, target);
    if !sock.exists() {
        return Ok(None);
    }
    let mut stream = match UnixStream::connect(&sock) {
        Ok(s) => s,
        Err(e)
            if matches!(
                e.kind(),
                io::ErrorKind::ConnectionRefused | io::ErrorKind::NotFound
            ) =>
        {
            return Ok(None);
        }
        Err(e) => return Err(format!("failed to connect to the Slot's lease: {e}")),
    };
    let _ = stream.set_write_timeout(Some(Duration::from_secs(2)));
    let _ = stream.set_read_timeout(Some(read_timeout));
    let mut line = serde_json::to_string(req).map_err(|e| e.to_string())?;
    line.push('\n');
    stream
        .write_all(line.as_bytes())
        .and_then(|()| stream.flush())
        .map_err(|e| format!("failed to send to the Slot's lease: {e}"))?;
    let mut resp = String::new();
    match BufReader::new(stream).read_line(&mut resp) {
        Ok(0) => Err("the Slot's lease closed the connection".into()),
        Ok(_) => serde_json::from_str(resp.trim())
            .map(Some)
            .map_err(|_| "malformed reply from the Slot's lease".into()),
        Err(e) => Err(format!("no reply from the Slot's lease: {e}")),
    }
}

#[cfg(not(unix))]
fn lease_request(
    _repo_root: &Path,
    _target: &str,
    _req: &serde_json::Value,
    _read_timeout: Duration,
) -> Result<Option<serde_json::Value>, String> {
    Ok(None)
}

fn reply_ok(v: &serde_json::Value) -> Result<(), String> {
    if v.get("ok").and_then(|b| b.as_bool()) == Some(true) {
        Ok(())
    } else {
        Err(v
            .get("error")
            .and_then(|e| e.as_str())
            .unwrap_or("the Slot's lease refused the request")
            .to_string())
    }
}

/// What a live Slot of a Delta holds that the Delta's ref does not.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum SlotWork {
    /// No Slot is open for the Delta.
    NoSlot,
    /// A Slot is open and everything in it that a save would keep is saved.
    Saved { slot_dir: String },
    /// A Slot is open with writes no save has recorded yet.
    Unsaved {
        slot_dir: String,
        paths: Vec<String>,
    },
    /// A Slot is open but could not answer (an older lease daemon, or an error).
    Unknown { slot_dir: String, detail: String },
}

/// Ask the live Slot of `target` (if any) whether it holds unsaved writes. The lease compares
/// what is on disk with the Delta; it saves nothing.
pub fn slot_work(repo_root: &Path, target: &str) -> SlotWork {
    if let Err(detail) = require_no_transition(repo_root, target) {
        return SlotWork::Unknown {
            slot_dir: String::new(),
            detail,
        };
    }
    let req = serde_json::json!({ "op": "unsaved" });
    let slot_dir_of = |v: &serde_json::Value| {
        v.get("slot_dir")
            .and_then(|s| s.as_str())
            .unwrap_or_default()
            .to_string()
    };
    match lease_request(repo_root, target, &req, Duration::from_secs(60)) {
        Ok(None) => SlotWork::NoSlot,
        Ok(Some(v)) => match reply_ok(&v) {
            Ok(()) => {
                let paths: Vec<String> = v
                    .get("unsaved_paths")
                    .and_then(|p| p.as_array())
                    .map(|a| {
                        a.iter()
                            .filter_map(|s| s.as_str().map(str::to_string))
                            .collect()
                    })
                    .unwrap_or_default();
                if paths.is_empty() {
                    SlotWork::Saved {
                        slot_dir: slot_dir_of(&v),
                    }
                } else {
                    SlotWork::Unsaved {
                        slot_dir: slot_dir_of(&v),
                        paths,
                    }
                }
            }
            Err(detail) => SlotWork::Unknown {
                slot_dir: slot_dir_of(&v),
                detail,
            },
        },
        Err(detail) => SlotWork::Unknown {
            slot_dir: String::new(),
            detail,
        },
    }
}

/// What `prepare_drop` did to the Delta's Slot before the ref is deleted.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct DropPrep {
    /// The Slot that was closed, if one was open.
    pub closed_slot: Option<String>,
    /// `--force` only: the ref that keeps the Slot's saved work.
    pub recovered_ref: Option<String>,
    /// Local files the Slot held outside the Delta, moved to this recovery folder.
    pub preserved_dir: Option<String>,
    pub preserved_paths: Vec<String>,
}

fn end_slot(repo_root: &Path, target: &str, prep: &mut DropPrep) -> Result<(), String> {
    let req = serde_json::json!({ "op": "end", "capture": true });
    match lease_request(repo_root, target, &req, Duration::from_secs(300))? {
        None => Ok(()),
        Some(v) => {
            reply_ok(&v)?;
            prep.closed_slot = v
                .get("slot_dir")
                .and_then(|s| s.as_str())
                .map(str::to_string);
            prep.preserved_dir = v
                .get("preserved_dir")
                .and_then(|s| s.as_str())
                .map(str::to_string);
            prep.preserved_paths = v
                .get("preserved_paths")
                .and_then(|p| p.as_array())
                .map(|a| {
                    a.iter()
                        .filter_map(|s| s.as_str().map(str::to_string))
                        .collect()
                })
                .unwrap_or_default();
            Ok(())
        }
    }
}

/// Make `vepo drop <target>` safe for a Delta with an open Slot (spec §3.3 `drop`).
///
/// - No Slot: nothing to do.
/// - A Slot with everything saved: close it (a final save, then reset), so no Slot is left bound
///   to a ref that no longer exists.
/// - A Slot with unsaved writes: refuse with `DIRTY_WORKSPACE`, naming the Slot and how to save or
///   discard the writes; with `force`, save them, keep the result as a new ref
///   `recovered/<target>-<unix time>`, and close the Slot.
///
/// The caller deletes the ref afterwards. Errors are messages for the user.
pub fn prepare_drop(
    repo_root: &Path,
    store: &vepo_core::VepoStore,
    target: &str,
    force: bool,
) -> Result<DropPrep, String> {
    require_no_transition(repo_root, target)?;
    let mut prep = DropPrep::default();
    let (slot_dir, why) = match slot_work(repo_root, target) {
        SlotWork::NoSlot => return Ok(prep),
        SlotWork::Saved { .. } => {
            end_slot(repo_root, target, &mut prep).map_err(|e| {
                format!(
                    "cannot drop `{target}`: closing its Slot failed ({e}); nothing was dropped"
                )
            })?;
            return Ok(prep);
        }
        SlotWork::Unsaved { slot_dir, paths } => {
            let shown: Vec<&str> = paths.iter().take(10).map(String::as_str).collect();
            let more = paths.len().saturating_sub(shown.len());
            let list = if more > 0 {
                format!("{} (and {more} more)", shown.join(", "))
            } else {
                shown.join(", ")
            };
            (
                slot_dir,
                format!("has {} unsaved change(s): {list}", paths.len()),
            )
        }
        SlotWork::Unknown { slot_dir, detail } => (
            slot_dir,
            format!("may hold unsaved changes (its lease could not tell: {detail})"),
        ),
    };
    let slot_label = if slot_dir.is_empty() {
        "an open Slot".to_string()
    } else {
        format!("the Slot at {slot_dir}")
    };
    if !force {
        return Err(format!(
            "DIRTY_WORKSPACE: cannot drop `{target}`: {slot_label} {why}. \
             Save or discard them first: `vepo slot remove {target}` saves them into `{target}` and closes the Slot, \
             `vepo slot remove {target} --no-capture` discards them. \
             Or run `vepo drop {target} --force` to save them as a new ref `recovered/{target}-<time>`, close the Slot, and drop `{target}`."
        ));
    }
    // Closing the Slot saves its writes into `target` first and fails (keeping the Slot) when
    // they cannot be saved, so nothing is dropped unless the work is in the ref.
    end_slot(repo_root, target, &mut prep).map_err(|e| {
        format!("cannot drop `{target}`: saving {slot_label} failed ({e}); nothing was dropped")
    })?;
    let stamp = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0);
    let mut name = format!("recovered/{target}-{stamp}");
    let mut n = 1;
    while store.get_ref_id(&name).ok().flatten().is_some() {
        n += 1;
        name = format!("recovered/{target}-{stamp}-{n}");
    }
    store.fork_with_force(target, &name, false).map_err(|e| {
        format!(
            "closed the Slot and saved its work into `{target}`, but could not keep it as `{name}` ({e}); `{target}` was not dropped"
        )
    })?;
    prep.recovered_ref = Some(name);
    Ok(prep)
}

#[cfg(all(test, unix))]
mod tests {
    use super::*;
    use std::io::{BufRead, BufReader, Write};
    use std::os::unix::net::UnixListener;
    use std::thread;

    fn temp_sock_path(label: &str) -> PathBuf {
        let nanos = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        PathBuf::from(format!(
            "/tmp/vepo-lc-{label}-{}-{nanos}.sock",
            std::process::id()
        ))
    }

    #[test]
    fn checkpoint_ok_returns_delta_id() {
        let sock = temp_sock_path("ok");
        let listener = UnixListener::bind(&sock).unwrap();
        let handle = thread::spawn(move || {
            let (mut stream, _) = listener.accept().unwrap();
            let mut line = String::new();
            BufReader::new(&stream).read_line(&mut line).unwrap();
            assert_eq!(line.trim(), r#"{"op":"checkpoint","capture":true}"#);
            stream
                .write_all(b"{\"ok\":true,\"delta_id\":\"abc123\"}\n")
                .unwrap();
        });

        let outcome = checkpoint_active_lease_at_sock(&sock, Duration::from_millis(500));
        handle.join().unwrap();
        let _ = std::fs::remove_file(&sock);

        assert_eq!(
            outcome,
            LeaseCheckpointOutcome::Ok {
                delta_id: Some("abc123".to_string())
            }
        );
    }

    #[test]
    fn checkpoint_failed_when_ok_false() {
        let sock = temp_sock_path("fail");
        let listener = UnixListener::bind(&sock).unwrap();
        let handle = thread::spawn(move || {
            let (mut stream, _) = listener.accept().unwrap();
            let mut line = String::new();
            let _ = BufReader::new(&stream).read_line(&mut line);
            stream
                .write_all(b"{\"ok\":false,\"error\":\"cas conflict\"}\n")
                .unwrap();
        });

        let outcome = checkpoint_active_lease_at_sock(&sock, Duration::from_millis(500));
        handle.join().unwrap();
        let _ = std::fs::remove_file(&sock);

        assert_eq!(
            outcome,
            LeaseCheckpointOutcome::Failed("cas conflict".to_string())
        );
    }

    #[test]
    fn checkpoint_failed_on_malformed_json_and_eof() {
        let sock = temp_sock_path("malformed");
        let listener = UnixListener::bind(&sock).unwrap();
        let handle = thread::spawn(move || {
            // Connection 1: malformed JSON
            let (mut stream, _) = listener.accept().unwrap();
            let mut line = String::new();
            let _ = BufReader::new(&stream).read_line(&mut line);
            stream.write_all(b"{not-json\n").unwrap();

            // Connection 2: immediate EOF
            let (stream2, _) = listener.accept().unwrap();
            let mut line2 = String::new();
            let _ = BufReader::new(&stream2).read_line(&mut line2);
            drop(stream2);
        });

        let outcome1 = checkpoint_active_lease_at_sock(&sock, Duration::from_millis(500));
        let outcome2 = checkpoint_active_lease_at_sock(&sock, Duration::from_millis(500));
        handle.join().unwrap();
        let _ = std::fs::remove_file(&sock);

        assert_eq!(
            outcome1,
            LeaseCheckpointOutcome::Failed("malformed lease checkpoint reply".to_string())
        );
        assert_eq!(
            outcome2,
            LeaseCheckpointOutcome::Failed("malformed lease checkpoint reply".to_string())
        );
    }

    #[test]
    fn checkpoint_timed_out_when_daemon_stalls() {
        let sock = temp_sock_path("timeout");
        let listener = UnixListener::bind(&sock).unwrap();
        let handle = thread::spawn(move || {
            let (stream, _) = listener.accept().unwrap();
            let mut line = String::new();
            let _ = BufReader::new(&stream).read_line(&mut line);
            thread::sleep(Duration::from_millis(250));
            drop(stream);
        });

        let outcome = checkpoint_active_lease_at_sock(&sock, Duration::from_millis(60));
        handle.join().unwrap();
        let _ = std::fs::remove_file(&sock);

        assert_eq!(outcome, LeaseCheckpointOutcome::TimedOut);
    }

    #[test]
    fn checkpoint_no_active_lease_when_missing_or_stale() {
        let missing = temp_sock_path("missing");
        assert_eq!(
            checkpoint_active_lease_at_sock(&missing, Duration::from_millis(200)),
            LeaseCheckpointOutcome::NoActiveLease
        );

        let stale = temp_sock_path("stale");
        // Bind a SOCK_STREAM Unix socket without calling listen(), then close it.
        // Unlike UnixListener::bind (which calls listen()), a non-listening bound socket
        // cannot be transiently held open in a listen queue by a concurrent test thread's fork().
        {
            use std::ffi::CString;
            use std::os::unix::ffi::OsStrExt;
            let fd = unsafe { libc::socket(libc::AF_UNIX, libc::SOCK_STREAM, 0) };
            assert!(fd >= 0, "socket() failed");
            let mut addr: libc::sockaddr_un = unsafe { std::mem::zeroed() };
            addr.sun_family = libc::AF_UNIX as libc::sa_family_t;
            let cpath = CString::new(stale.as_os_str().as_bytes()).unwrap();
            let bytes = cpath.as_bytes_with_nul();
            assert!(bytes.len() <= addr.sun_path.len());
            for (dst, &src) in addr.sun_path.iter_mut().zip(bytes.iter()) {
                *dst = src as libc::c_char;
            }
            let rc = unsafe {
                libc::bind(
                    fd,
                    (&addr as *const libc::sockaddr_un).cast::<libc::sockaddr>(),
                    std::mem::size_of::<libc::sockaddr_un>() as libc::socklen_t,
                )
            };
            unsafe { libc::close(fd) };
            assert_eq!(rc, 0, "bind() failed");
        }
        assert!(stale.exists());
        assert_eq!(
            checkpoint_active_lease_at_sock(&stale, Duration::from_millis(200)),
            LeaseCheckpointOutcome::NoActiveLease
        );
        let _ = std::fs::remove_file(&stale);
    }
}

#[cfg(test)]
mod slot_meta_tests {
    use super::*;

    #[test]
    fn slot_meta_write_discover_nested_and_remove() {
        let tmp = tempfile::tempdir().unwrap();
        let slot_dir = tmp.path().join("slot-0");
        let nested = slot_dir.join("a").join("b").join("c");
        std::fs::create_dir_all(&nested).unwrap();

        assert_eq!(discover_slot_meta(&nested), None);

        let meta = SlotMeta {
            delta: "feat-zero-env".to_string(),
            sock_path: "/tmp/vepo-l-deadbeef.sock".to_string(),
            slot_dir: slot_dir.display().to_string(),
            repo_root: "/tmp/repo".to_string(),
        };
        write_slot_meta(&slot_dir, &meta).unwrap();
        assert!(slot_dir.join(SLOT_META_FILE).is_file());

        assert_eq!(discover_slot_meta(&slot_dir), Some(meta.clone()));
        assert_eq!(discover_slot_meta(&nested), Some(meta.clone()));

        // Repo-scoped discovery must reject a different repository root
        let other_repo = tmp.path().join("other-repo");
        std::fs::create_dir_all(&other_repo).unwrap();
        assert_eq!(discover_slot_meta_for_repo(&nested, &other_repo), None);
        assert_eq!(
            discover_slot_meta_for_repo(&nested, &slot_dir),
            Some(meta.clone())
        );

        remove_slot_meta(&slot_dir);
        assert!(!slot_dir.join(SLOT_META_FILE).exists());
        assert_eq!(discover_slot_meta(&nested), None);
    }
}

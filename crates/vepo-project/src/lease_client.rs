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
    checkpoint_active_lease_at_sock(&sock, read_timeout)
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

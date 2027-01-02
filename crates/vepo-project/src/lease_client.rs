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
    checkpoint_active_lease_with_parent(repo_root, target, read_timeout, None)
}

/// Checkpoint pending writes and attribute a resulting save to the caller's operation.
pub fn checkpoint_active_lease_with_parent(
    repo_root: &Path,
    target: &str,
    read_timeout: Duration,
    parent_op_id: Option<&str>,
) -> LeaseCheckpointOutcome {
    let sock = lease_sock_path(repo_root, target);
    let result = checkpoint_at_sock(&sock, read_timeout, parent_op_id);
    if result == LeaseCheckpointOutcome::NoActiveLease {
        if let Err(detail) = require_no_transition(repo_root, target) {
            return LeaseCheckpointOutcome::Failed(detail);
        }
    }
    result
}

/// Request a live lease daemon listening at `sock` to checkpoint any pending writes.
pub fn checkpoint_active_lease_at_sock(
    sock: &Path,
    read_timeout: Duration,
) -> LeaseCheckpointOutcome {
    checkpoint_at_sock(sock, read_timeout, None)
}

#[cfg(unix)]
fn checkpoint_at_sock(
    sock: &Path,
    read_timeout: Duration,
    parent_op_id: Option<&str>,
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

    let mut request = serde_json::json!({"op": "checkpoint", "capture": true});
    if !vepo_core::events::events_enabled() {
        request["events_off"] = true.into();
    } else if let Some(id) = parent_op_id {
        request["run_id"] = id.into();
    }
    let payload = format!("{request}\n");
    if let Err(e) = stream
        .write_all(payload.as_bytes())
        .and_then(|()| stream.flush())
    {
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
fn checkpoint_at_sock(
    _sock: &Path,
    _read_timeout: Duration,
    _parent_op_id: Option<&str>,
) -> LeaseCheckpointOutcome {
    LeaseCheckpointOutcome::NoActiveLease
}

/// Save pending owner edits before a separate reader selects its input.
/// Placement belongs to execution::admit. The lease never runs a disposable
/// command, since a later save would include that command's writes.
pub fn checkpoint_before_read(repo_root: &Path, target: &str) -> Result<Option<String>, String> {
    match checkpoint_active_lease(repo_root, target, Duration::from_secs(30)) {
        LeaseCheckpointOutcome::NoActiveLease => Ok(None),
        LeaseCheckpointOutcome::Ok { delta_id } => Ok(delta_id),
        LeaseCheckpointOutcome::Failed(detail) => Err(format!(
            "the active lease could not save its pending work ({detail})"
        )),
        LeaseCheckpointOutcome::TimedOut => Err(format!(
            "the active lease timed out saving pending work for `{target}`"
        )),
    }
}

/// Send one JSON request to the lease daemon at `sock` and return its reply.
/// `Ok(None)` means no daemon is listening.
#[cfg(unix)]
fn lease_request(
    sock: &Path,
    req: &serde_json::Value,
    read_timeout: Duration,
) -> Result<Option<serde_json::Value>, String> {
    use std::io::{self, BufRead, BufReader, Write};
    use std::os::unix::net::UnixStream;

    let mut stream = match UnixStream::connect(sock) {
        Ok(s) => s,
        Err(e)
            if matches!(
                e.kind(),
                io::ErrorKind::ConnectionRefused | io::ErrorKind::NotFound
            ) =>
        {
            return Ok(None);
        }
        Err(e) => return Err(format!("lease socket connect failed: {e}")),
    };
    stream
        .set_write_timeout(Some(Duration::from_secs(2)))
        .and_then(|_| stream.set_read_timeout(Some(read_timeout)))
        .map_err(|e| format!("cannot configure lease timeout: {e}"))?;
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
        Err(e)
            if matches!(
                e.kind(),
                io::ErrorKind::WouldBlock | io::ErrorKind::TimedOut
            ) =>
        {
            Err(format!(
                "lease request timed out after {read_timeout:?}, the daemon may still be completing it"
            ))
        }
        Err(e) => Err(format!("no reply from the Slot's lease: {e}")),
    }
}

#[cfg(not(unix))]
fn lease_request(
    _sock: &Path,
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

pub const LEASE_SYNC_TIMEOUT_ENV: &str = "VEPO_LEASE_SYNC_TIMEOUT_SECS";

/// Capture and explicit lease sync share a timeout. Capture-off checkpoint
/// barriers keep their caller-selected deadlines.
pub fn sync_timeout() -> Duration {
    let secs = std::env::var(LEASE_SYNC_TIMEOUT_ENV)
        .ok()
        .and_then(|s| s.trim().parse().ok())
        .filter(|s| *s > 0)
        .unwrap_or(120);
    Duration::from_secs(secs)
}

/// Both sync_all and checkpoint acknowledge the Slot they actually observed.
/// A missing identity must never silently become Slot 0 or an empty revision.
#[derive(Debug, Deserialize)]
pub struct CaptureReply {
    // Absent on legacy daemons. Paired replies must agree either way.
    slot_session: Option<String>,
    pub slot_dir: PathBuf,
    pub slot_index: usize,
    pub delta_id: String,
    pub base_oid: String,
    #[serde(default)]
    pub compose_project: String,
    #[serde(default)]
    pub services: std::collections::BTreeMap<String, String>,
    pub seatbelt_profile: Option<String>,
    #[serde(default)]
    pub lifted: usize,
    #[serde(default)]
    pub artifacts_ignored: usize,
}

#[derive(Debug, thiserror::Error)]
pub enum CaptureError {
    #[error("lease sync_all failed for `{target}`: {detail}")]
    Sync { target: String, detail: String },
    #[error("lease checkpoint failed for `{target}` after command exited {exit_code}: {detail}")]
    Checkpoint {
        target: String,
        exit_code: i32,
        detail: String,
    },
}

/// Reuse the socket and run ID for both requests. This does not reserve a
/// daemon generation. The current protocol can only detect visible handoffs.
#[derive(Debug)]
pub struct Capture<'a> {
    socket: PathBuf,
    target: &'a str,
    run_id: &'a str,
    slot: CaptureReply,
}

fn capture_request(
    socket: &Path,
    run_id: &str,
    checkpoint: Option<&CaptureReply>,
) -> Result<Option<CaptureReply>, String> {
    let mut req = serde_json::json!({"capture": true, "run_id": run_id});
    if let Some(slot) = checkpoint {
        req["op"] = "checkpoint".into();
        req["expected_base_oid"] = slot.base_oid.as_str().into();
        if let Some(session) = &slot.slot_session {
            req["slot_session"] = session.as_str().into();
        }
    } else {
        req["op"] = "sync_all".into();
    }
    if !vepo_core::events::events_enabled() {
        req["events_off"] = true.into();
    }
    let Some(value) = lease_request(socket, &req, sync_timeout())? else {
        return Ok(None);
    };
    decode_capture(value).map(Some)
}

fn decode_capture(value: serde_json::Value) -> Result<CaptureReply, String> {
    reply_ok(&value)?;
    let reply: CaptureReply =
        serde_json::from_value(value).map_err(|e| format!("invalid lease response: {e}"))?;
    if !reply.slot_dir.is_absolute()
        || reply.slot_session.as_ref().is_some_and(String::is_empty)
        || reply.delta_id.is_empty()
        || reply.base_oid.is_empty()
        || reply.slot_index.checked_mul(100).is_none()
    {
        return Err("invalid lease response: missing or invalid Slot identity".into());
    }
    Ok(reply)
}

/// Only definite absence before launch permits a fresh checkout. sync_all
/// saves outstanding writes before applying a moved ref, unlike bare sync.
pub fn begin_capture<'a>(
    repo_root: &Path,
    target: &'a str,
    run_id: &'a str,
) -> Result<Option<Capture<'a>>, CaptureError> {
    let socket = lease_sock_path(repo_root, target);
    let failed = |detail| CaptureError::Sync {
        target: target.into(),
        detail,
    };
    let Some(slot) = capture_request(&socket, run_id, None).map_err(failed)? else {
        require_no_transition(repo_root, target).map_err(failed)?;
        return Ok(None);
    };
    Ok(Some(Capture {
        socket,
        target,
        run_id,
        slot,
    }))
}

impl Capture<'_> {
    pub fn slot(&self) -> &CaptureReply {
        &self.slot
    }

    /// The child already ran, including on nonzero exit. A failed or
    /// unacknowledged save cannot authorize a second launch.
    pub fn finish(self, exit_code: i32) -> Result<CaptureReply, CaptureError> {
        let failed = |detail| CaptureError::Checkpoint {
            target: self.target.into(),
            exit_code,
            detail,
        };
        let saved = capture_request(&self.socket, self.run_id, Some(&self.slot))
            .map_err(failed)?
            .ok_or_else(|| failed("lease disappeared before checkpoint".into()))?;
        if saved.slot_index != self.slot.slot_index
            || saved.slot_dir != self.slot.slot_dir
            || saved.base_oid != self.slot.base_oid
            || saved.slot_session != self.slot.slot_session
        {
            return Err(failed(
                "lease acknowledged a different Slot, session or base".into(),
            ));
        }
        Ok(saved)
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
    match lease_request(
        &lease_sock_path(repo_root, target),
        &req,
        Duration::from_secs(60),
    ) {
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
    closed_at: Option<vepo_core::DeltaId>,
    // Set only when forced recovery copied a checkpoint made by this end request.
    checkpoint_parent: Option<vepo_core::DeltaId>,
}

impl DropPrep {
    pub fn recovery_notice(&self) -> String {
        let mut note = String::new();
        if let Some(dir) = &self.closed_slot {
            note.push_str(&format!(" Closed Slot at {dir}."));
        }
        if let Some(name) = &self.recovered_ref {
            note.push_str(&format!(" Saved Slot work in `{name}`."));
        }
        if let Some(dir) = &self.preserved_dir {
            note.push_str(&format!(" Kept local files in {dir}."));
        }
        note
    }

    /// Delete only the initial pin or the recovered checkpoint this close made from it.
    /// A later observation of the mutable ref is diagnostic only.
    pub fn finish_drop(
        &self,
        store: &vepo_core::VepoStore,
        target: &str,
        initial: &vepo_core::DeltaId,
    ) -> Result<Option<vepo_core::DeltaId>, String> {
        let expected = self.closed_at.as_ref().unwrap_or(initial);
        let authorized = expected == initial || self.checkpoint_parent.as_ref() == Some(initial);
        if authorized
            && store
                .delete_ref_if_matches(target, expected)
                .map_err(|e| e.to_string())?
        {
            return Ok(Some(expected.clone()));
        }
        let Some(current) = store.get_ref_id(target).map_err(|e| e.to_string())? else {
            return Ok(None);
        };
        Err(format!(
            "STALE_READ: ref `{target}` changed while preparing the drop (started at {}, now {}). Kept `{target}`. Inspect the ref before retrying.",
            initial.0, current.0
        ))
    }
}

fn end_slot(repo_root: &Path, target: &str, prep: &mut DropPrep) -> Result<bool, String> {
    let req = serde_json::json!({ "op": "end", "capture": true });
    match lease_request(
        &lease_sock_path(repo_root, target),
        &req,
        Duration::from_secs(300),
    )? {
        None => Err("the observed Slot disappeared before acknowledging its final save".into()),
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
            let id = v["delta_id"]
                .as_str()
                .filter(|id| {
                    id.len() == vepo_core::DELTA_ID_LEN && id.bytes().all(|c| c.is_ascii_hexdigit())
                })
                .ok_or_else(|| {
                    format!(
                        "missing or invalid final Slot revision.{}",
                        prep.recovery_notice()
                    )
                })?;
            prep.closed_at = Some(vepo_core::HashId(id.to_owned()));
            Ok(v["lifted"].as_u64().is_some_and(|n| n > 0))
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
/// The caller passes its preflight pin to `DropPrep::finish_drop` afterwards. Errors are messages for the user.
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
    let lifted = end_slot(repo_root, target, &mut prep).map_err(|e| {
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
    let saved = prep
        .closed_at
        .as_ref()
        .ok_or("missing final Slot revision")?;
    let checkpoint = store.fork_many(saved.as_str(), std::slice::from_ref(&name), Some(saved)).map_err(|e| {
        format!(
                "could not recover Slot revision {} as `{name}` ({e}). `{target}` was not dropped.{}",
                saved.0, prep.recovery_notice()
            )
    })?;
    if lifted {
        // A rebased lease checkpoint lists the actual previous ref first.
        prep.checkpoint_parent = checkpoint.parents.first().cloned();
    }
    prep.recovered_ref = Some(name);
    Ok(prep)
}

#[cfg(all(test, unix))]
mod tests {
    use super::*;
    use std::io::{BufRead, BufReader, Write};
    use std::os::unix::net::UnixListener;
    use std::thread;

    #[test]
    fn finish_drop_requires_the_initial_pin_or_its_recovered_checkpoint() {
        use vepo_core::{BaseRef, Provenance, VepoStore};

        let repo = tempfile::tempdir().unwrap();
        let store = VepoStore::init(repo.path()).unwrap();
        let advance = |parents| {
            store
                .create_delta(
                    Some("work"),
                    parents,
                    BaseRef {
                        repo_root: repo.path().display().to_string(),
                        git_oid: "a".repeat(40),
                    },
                    vec![],
                    Provenance::new("test", "advance"),
                )
                .unwrap()
        };
        let initial = advance(vec![]).id;
        let prepared = DropPrep::default();
        let checkpoint = advance(vec![initial.clone()]);
        let closed = DropPrep {
            closed_at: Some(checkpoint.id.clone()),
            ..Default::default()
        };

        // Observing the new ID on close does not authorize deleting it.
        let unrelated = DropPrep {
            checkpoint_parent: Some(checkpoint.id.clone()),
            ..closed.clone()
        };
        for prep in [prepared, closed.clone(), unrelated] {
            let err = prep.finish_drop(&store, "work", &initial).unwrap_err();
            assert!(err.contains("STALE_READ"), "{err}");
            assert_eq!(
                store.get_ref_id("work").unwrap().as_ref(),
                Some(&checkpoint.id)
            );
        }

        store
            .create_ref("recovered/work-1", &checkpoint.id)
            .unwrap();
        let recovered = DropPrep {
            recovered_ref: Some("recovered/work-1".into()),
            checkpoint_parent: checkpoint.parents.first().cloned(),
            ..closed
        };
        // A subsequent writer still wins even after a legitimate recovery.
        let later = advance(vec![checkpoint.id.clone()]).id;
        let err = recovered.finish_drop(&store, "work", &initial).unwrap_err();
        assert!(err.contains("STALE_READ"), "{err}");
        assert_eq!(store.get_ref_id("work").unwrap(), Some(later));

        store.set_ref("work", &checkpoint.id).unwrap();
        assert_eq!(
            recovered.finish_drop(&store, "work", &initial).unwrap(),
            Some(checkpoint.id.clone())
        );
        assert_eq!(store.get_ref_id("work").unwrap(), None);
        assert_eq!(
            recovered.finish_drop(&store, "work", &initial).unwrap(),
            None
        );
        assert_eq!(
            store.get_ref_id("recovered/work-1").unwrap(),
            Some(checkpoint.id)
        );
    }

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

    fn capture_reply() -> serde_json::Value {
        serde_json::json!({
            "ok": true, "slot_dir": "/slot", "slot_index": 0,
            "delta_id": "old", "base_oid": "base",
            "services": {"CARGO_TARGET_DIR": "/cache"},
        })
    }

    #[test]
    fn capture_decoder_requires_explicit_identity_and_well_typed_fields() {
        let reply = decode_capture(capture_reply()).unwrap();
        assert_eq!(reply.slot_index, 0);
        assert_eq!(reply.services["CARGO_TARGET_DIR"], "/cache");
        for key in ["ok", "slot_dir", "slot_index", "delta_id", "base_oid"] {
            let mut value = capture_reply();
            value.as_object_mut().unwrap().remove(key);
            assert!(decode_capture(value).is_err(), "{key}");
        }
        for (key, bad) in [
            ("ok", serde_json::json!("true")),
            ("slot_dir", serde_json::json!("relative")),
            ("slot_index", serde_json::json!(usize::MAX)),
            ("slot_session", serde_json::json!("")),
            ("delta_id", serde_json::json!("")),
            ("base_oid", serde_json::json!("")),
            ("services", serde_json::json!({"VAR": false})),
            ("lifted", serde_json::json!("0")),
        ] {
            let mut value = capture_reply();
            value[key] = bad;
            assert!(decode_capture(value).is_err(), "{key}");
        }
        let refused = serde_json::json!({"ok": false, "error": "unsaved work"});
        assert_eq!(decode_capture(refused).unwrap_err(), "unsaved work");
    }

    #[test]
    fn capture_absence_allows_fallback_only_before_launch_and_without_a_transition() {
        let repo = tempfile::tempdir().unwrap();
        let begin = || begin_capture(repo.path(), "draft", "run");
        assert!(begin().unwrap().is_none());
        let transition = transition_path(repo.path(), "draft");
        std::fs::create_dir_all(transition.parent().unwrap()).unwrap();
        std::fs::write(transition, b"interrupted").unwrap();
        assert!(matches!(begin(), Err(CaptureError::Sync { .. })));

        let active = Capture {
            socket: lease_sock_path(repo.path(), "draft"),
            target: "draft",
            run_id: "run",
            slot: decode_capture(capture_reply()).unwrap(),
        };
        assert!(matches!(
            active.finish(0),
            Err(CaptureError::Checkpoint { exit_code: 0, .. })
        ));
    }

    #[test]
    fn capture_pairs_requests_and_checks_the_acknowledged_slot_even_after_nonzero_exit() {
        for key in [
            "delta_id",
            "slot_index",
            "slot_dir",
            "slot_session",
            "base_oid",
            "legacy",
        ] {
            let repo = tempfile::tempdir().unwrap();
            let socket = lease_sock_path(repo.path(), "draft");
            let listener = UnixListener::bind(&socket).unwrap();
            let handle = thread::spawn(move || {
                let mut reply = capture_reply();
                if key != "legacy" {
                    reply["slot_session"] = "session".into();
                }
                for op in ["sync_all", "checkpoint"] {
                    let (mut stream, _) = listener.accept().unwrap();
                    let mut line = String::new();
                    BufReader::new(&stream).read_line(&mut line).unwrap();
                    let req: serde_json::Value = serde_json::from_str(&line).unwrap();
                    assert_eq!(req["op"], op);
                    assert_eq!(req["capture"], true);
                    assert_eq!(req["run_id"], "run");
                    if op == "checkpoint" {
                        assert_eq!(req["expected_base_oid"], "base");
                        assert_eq!(req.get("slot_session"), reply.get("slot_session"));
                        reply["lifted"] = 7.into();
                        reply["artifacts_ignored"] = 2.into();
                        let field = if key == "legacy" { "delta_id" } else { key };
                        reply[field] = match key {
                            "slot_index" => 1.into(),
                            "slot_dir" => "/other".into(),
                            _ => "new".into(),
                        };
                    }
                    writeln!(stream, "{reply}").unwrap();
                }
            });
            let active = begin_capture(repo.path(), "draft", "run").unwrap().unwrap();
            let result = active.finish(23);
            handle.join().unwrap();
            std::fs::remove_file(socket).unwrap();
            if matches!(key, "delta_id" | "legacy") {
                let saved = result.unwrap();
                assert_eq!(saved.delta_id, "new");
                assert_eq!((saved.lifted, saved.artifacts_ignored), (7, 2));
            } else {
                assert!(matches!(
                    result,
                    Err(CaptureError::Checkpoint { exit_code: 23, .. })
                ));
            }
        }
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
        // The daemon reads the request and then holds the connection open, without replying,
        // until the client has given up. A fixed sleep here raced the client's timeout: on a
        // loaded machine the connection could close first, which the client reports as a
        // failure and not as a timeout.
        let (client_done, wait_for_client) = std::sync::mpsc::channel::<()>();
        let handle = thread::spawn(move || {
            let (stream, _) = listener.accept().unwrap();
            let mut line = String::new();
            let _ = BufReader::new(&stream).read_line(&mut line);
            let _ = wait_for_client.recv_timeout(Duration::from_secs(60));
            drop(stream);
        });

        let outcome = checkpoint_active_lease_at_sock(&sock, Duration::from_millis(60));
        let _ = client_done.send(());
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

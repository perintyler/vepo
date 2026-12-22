//! One writer per (repository, task). This lock precedes the independent
//! physical Slot lock, including recovery. Never unlink the lock file.
use super::{lease_meta_path, lease_sock_path, send_lease_req_on, LeaseMeta, LeaseReq, LeaseResp};
use anyhow::{bail, Context, Result};
use std::{
    fs::{self, File},
    io::ErrorKind,
    os::unix::{
        fs::{FileTypeExt, MetadataExt},
        io::AsRawFd,
        net::{UnixListener, UnixStream},
    },
    path::{Path, PathBuf},
};

type Identity = (u64, u64);

fn identity(path: &Path) -> std::io::Result<Identity> {
    let m = fs::symlink_metadata(path)?;
    Ok((m.dev(), m.ino()))
}

struct Registration {
    path: PathBuf,
    id: Identity,
}

impl Registration {
    fn current(&self) -> bool {
        identity(&self.path).ok() == Some(self.id)
    }
}

impl Drop for Registration {
    fn drop(&mut self) {
        // Cooperating replacement is excluded by the task lock. A changed
        // repository or externally replaced endpoint must be left alone.
        if self.current() {
            let _ = fs::remove_file(&self.path);
        }
    }
}

pub(super) struct Owner {
    // Fields drop in declaration order. Release registration before the lock.
    socket: Option<Registration>,
    record: Option<Registration>,
    repo_id: Identity,
    _lock: File,
}

impl Owner {
    pub(super) fn acquire(root: &Path, target: &str) -> Result<Self> {
        let meta = lease_meta_path(root, target);
        let lock = File::options()
            .create(true)
            .truncate(false)
            .read(true)
            .write(true)
            .open(meta.with_extension("owner"))?;
        lock.try_lock().with_context(|| {
            format!("lease for `{target}` is starting, active or closing. Retry after it settles")
        })?;
        // A pre-upgrade daemon does not take this lock. Only a definite
        // stale socket is removable. A failed RPC or timeout is insufficient.
        let sock = lease_sock_path(root, target);
        let prior_socket = match identity(&sock) {
            Ok(id) => Some(id),
            Err(e) if e.kind() == ErrorKind::NotFound => None,
            Err(e) => return Err(e.into()),
        };
        if connect(&sock)?.is_some() {
            bail!("lease for `{target}` already has a live listener");
        }
        if meta.try_exists()? {
            let raw = fs::read(&meta)?;
            let prior: LeaseMeta = serde_json::from_slice(&raw)?;
            if !prior.task_locked && prior.pid > 0 && prior.pid <= i32::MAX as u32 {
                // SAFETY: signal zero only tests existence of this positive PID.
                if unsafe { libc::kill(prior.pid as i32, 0) } == 0
                    || std::io::Error::last_os_error().raw_os_error() != Some(libc::ESRCH)
                {
                    bail!("legacy lease for `{target}` may still be running (pid {}). Inspect its Slot before retrying",prior.pid);
                }
            }
        }
        if let Some(id) = prior_socket {
            if identity(&sock)? != id || !fs::symlink_metadata(&sock)?.file_type().is_socket() {
                bail!("unexpected file at {}", sock.display());
            }
            fs::remove_file(&sock)?;
        }
        Ok(Self {
            socket: None,
            record: None,
            repo_id: identity(&root.join(".vepo"))?,
            _lock: lock,
        })
    }

    pub(super) fn bind(&mut self, root: &Path, meta: &LeaseMeta) -> Result<UnixListener> {
        if identity(&root.join(".vepo"))? != self.repo_id {
            bail!("repository changed during lease startup");
        }
        let sock = PathBuf::from(&meta.sock_path);
        let path = lease_meta_path(root, &meta.delta);
        let listener = UnixListener::bind(&sock)?;
        self.socket = Some(Registration {
            id: identity(&sock)?,
            path: sock,
        });
        let tmp = path.with_extension("publishing");
        fs::write(&tmp, serde_json::to_vec_pretty(meta)?)?;
        let staged = Registration {
            id: identity(&tmp)?,
            path: tmp,
        };
        fs::rename(&staged.path, &path)?;
        self.record = Some(Registration {
            path,
            id: staged.id,
        });
        Ok(listener)
    }

    pub(super) fn same_repo(&self, root: &Path) -> bool {
        identity(&root.join(".vepo")).ok() == Some(self.repo_id)
    }

    pub(super) fn current(&self) -> bool {
        self.socket.as_ref().is_some_and(Registration::current)
            && self.record.as_ref().is_some_and(Registration::current)
    }
}

fn connect(sock: &Path) -> Result<Option<UnixStream>> {
    match UnixStream::connect(sock) {
        Ok(s) => Ok(Some(s)),
        Err(e) if matches!(e.kind(), ErrorKind::ConnectionRefused | ErrorKind::NotFound) => {
            Ok(None)
        }
        Err(e) => Err(e).with_context(|| format!("connecting to {}", sock.display())),
    }
}

// Read the peer of this specific connection, including for older daemons
// that cannot echo a PID in their protocol.
#[cfg(any(target_os = "macos", target_os = "linux"))]
fn peer_pid(stream: &UnixStream) -> Result<u32> {
    #[cfg(target_os = "macos")]
    let (level, option, mut peer) = (libc::SOL_LOCAL, libc::LOCAL_PEERPID, 0 as libc::pid_t);
    #[cfg(target_os = "linux")]
    let (level, option, mut peer) = (
        libc::SOL_SOCKET,
        libc::SO_PEERCRED,
        libc::ucred {
            pid: 0,
            uid: 0,
            gid: 0,
        },
    );
    let len = std::mem::size_of_val(&peer) as libc::socklen_t;
    let mut actual = len;
    // SAFETY: the connected FD is borrowed and the OS-specific output
    // buffer and its size match the selected socket option.
    let rc = unsafe {
        libc::getsockopt(
            stream.as_raw_fd(),
            level,
            option,
            std::ptr::addr_of_mut!(peer).cast(),
            &mut actual,
        )
    };
    if rc != 0 {
        return Err(std::io::Error::last_os_error()).context("identifying lease peer");
    }
    #[cfg(target_os = "linux")]
    let peer = peer.pid;
    if actual != len || peer <= 0 {
        bail!("cannot identify lease peer");
    }
    Ok(peer as u32)
}

#[cfg(not(any(target_os = "macos", target_os = "linux")))]
fn peer_pid(_stream: &UnixStream) -> Result<u32> {
    bail!("lease peer identification unavailable on this platform")
}

pub(super) fn checked_stream(root: &Path, target: &str, meta: &LeaseMeta) -> Result<UnixStream> {
    let sock = lease_sock_path(root, target);
    let stream = UnixStream::connect(&sock)?;
    if meta.delta != target || Path::new(&meta.sock_path) != sock || peer_pid(&stream)? != meta.pid
    {
        bail!("lease registration changed for `{target}`. Retry after checking the active Slot");
    }
    Ok(stream)
}

pub(super) fn ping(root: &Path, target: &str) -> Result<Option<(u32, LeaseResp)>> {
    let Some(stream) = connect(&lease_sock_path(root, target))? else {
        return Ok(None);
    };
    let pid = peer_pid(&stream)?;
    let reply = send_lease_req_on(
        stream,
        &LeaseReq {
            op: "ping".into(),
            ..Default::default()
        },
    )?;
    Ok(Some((pid, reply)))
}

pub(super) fn matches(
    root: &Path,
    target: &str,
    meta: &LeaseMeta,
    pid: u32,
    reply: &LeaseResp,
) -> bool {
    meta.pid == pid
        && meta.delta == target
        && Path::new(&meta.sock_path) == lease_sock_path(root, target)
        && reply.slot_dir.as_ref() == Some(&meta.slot_dir)
        && reply.slot_index == meta.slot_index
}

pub(super) fn active(root: &Path, target: &str) -> Result<Option<LeaseMeta>> {
    let Some((pid, reply)) = ping(root, target)? else {
        return Ok(None);
    };
    if reply.retired == Some(true) {
        return Ok(None);
    }
    let raw = fs::read(lease_meta_path(root, target))
        .context("live lease has no readable registration")?;
    let mut meta: LeaseMeta = serde_json::from_slice(&raw)?;
    if !matches(root, target, &meta, pid, &reply) {
        bail!("lease metadata does not match the responding daemon for `{target}`");
    }
    meta.update_revision(reply);
    if vepo_project::lease_client::transition_path(root, target).try_exists()? {
        let reply = send_lease_req_on(
            checked_stream(root, target, &meta)?,
            &LeaseReq {
                op: "resume".into(),
                ..Default::default()
            },
        )?;
        meta.update_revision(reply);
    }
    Ok(Some(meta))
}

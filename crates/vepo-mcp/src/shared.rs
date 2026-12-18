//! One foreground plan owner. Each Unix stream gets an independent MCP session.
use super::{flow::Flow, serve_peer};
use std::{
    fs::{self, File, Metadata, Permissions},
    io::{self, ErrorKind, Write},
    net::Shutdown,
    os::unix::{
        fs::{FileTypeExt, MetadataExt, PermissionsExt},
        net::{UnixListener, UnixStream},
    },
    path::Path,
    sync::Arc,
    thread,
};

unsafe extern "C" {
    fn geteuid() -> u32;
}

const MAX_PEERS: usize = 16;

fn same_file(a: &Metadata, b: &Metadata) -> bool {
    (a.dev(), a.ino()) == (b.dev(), b.ino())
}

// The CLI guardian holds the directory lock for the lifetime of this process.
fn validate_directory(path: &Path) -> io::Result<File> {
    let parent = path
        .parent()
        .filter(|_| path.is_absolute() && path.file_name().is_some())
        .ok_or_else(|| {
            io::Error::new(ErrorKind::InvalidInput, "expected an absolute socket path")
        })?;
    let meta = parent.symlink_metadata()?;
    // SAFETY: geteuid takes no pointers or arguments.
    if !meta.is_dir() || meta.mode() & 0o077 != 0 || meta.uid() != unsafe { geteuid() } {
        return Err(io::Error::new(
            ErrorKind::PermissionDenied,
            "expected a private socket directory owned by the current user (0700)",
        ));
    }
    let dir = File::open(parent)?;
    if !same_file(&meta, &dir.metadata()?) {
        return Err(io::Error::other("socket directory changed"));
    }
    Ok(dir)
}

struct Endpoint<'a> {
    path: &'a Path,
    identity: Metadata,
    listener: UnixListener,
}

impl<'a> Endpoint<'a> {
    fn bind(path: &'a Path) -> io::Result<Self> {
        let listener = match UnixListener::bind(path) {
            Err(e) if e.kind() == ErrorKind::AddrInUse => {
                let old = path.symlink_metadata()?;
                if !old.file_type().is_socket()
                    || !matches!(UnixStream::connect(path), Err(err) if err.kind() == ErrorKind::ConnectionRefused)
                    || !same_file(&old, &path.symlink_metadata()?)
                {
                    return Err(e);
                }
                fs::remove_file(path)?;
                UnixListener::bind(path)?
            }
            result => result?,
        };
        let endpoint = Self {
            path,
            identity: path.symlink_metadata()?,
            listener,
        };
        fs::set_permissions(path, Permissions::from_mode(0o600))?;
        Ok(endpoint)
    }
}

impl Drop for Endpoint<'_> {
    fn drop(&mut self) {
        if self
            .path
            .symlink_metadata()
            .is_ok_and(|m| m.file_type().is_socket() && same_file(&m, &self.identity))
        {
            let _ = fs::remove_file(self.path);
        }
    }
}

#[derive(Default)]
struct Peers(Vec<(UnixStream, thread::JoinHandle<()>)>);

impl Drop for Peers {
    fn drop(&mut self) {
        for (stream, _) in &self.0 {
            let _ = stream.shutdown(Shutdown::Both);
        }
        for (_, worker) in self.0.drain(..) {
            let _ = worker.join();
        }
    }
}

/// Serve a trusted foreground session until owner stdin closes. The socket
/// grants the same access as stdio, so use a dedicated private directory.
pub fn serve_shared(repo_root: &Path, plan: &Path, socket: &Path) -> io::Result<()> {
    if super::resolve_explicit_or_env_or_slot_delta(repo_root, &serde_json::Value::Null).is_some() {
        return Err(io::Error::new(ErrorKind::InvalidInput, "--listen requires an unbound workspace. Leave the Slot and unset VEPO_DELTA and VEPO_TASK so clients choose their own targets."));
    }
    let _directory = validate_directory(socket)?;
    let integration = Arc::new(Flow::start(repo_root, plan)?);
    let endpoint = Endpoint::bind(socket)?;
    let mut peers = Peers::default();
    let (done, eof) = std::sync::mpsc::channel();
    let wake = socket.to_owned();
    thread::Builder::new()
        .name("vepo-owner".into())
        .spawn(move || {
            let result = io::copy(&mut io::stdin().lock(), &mut io::sink()).map(|_| ());
            // A final empty connection wakes blocking accept without a timer.
            if done.send(result).is_ok() {
                let _ = UnixStream::connect(wake);
            }
        })?;
    {
        let mut out = io::stdout().lock();
        writeln!(out, "READY")?;
        out.flush()?;
    }

    loop {
        let (stream, _) = match endpoint.listener.accept() {
            Err(e) if e.kind() == ErrorKind::Interrupted => continue,
            result => result?,
        };
        if let Ok(result) = eof.try_recv() {
            return result;
        }
        peers.0.retain(|(_, worker)| !worker.is_finished());
        if peers.0.len() >= MAX_PEERS {
            continue;
        }
        // Resource pressure on a new connection must not disconnect
        // existing clients or shut down their verifier.
        let Ok(control) = stream.try_clone() else {
            continue;
        };
        let repo = repo_root.to_owned();
        let flow = integration.clone();
        if let Ok(worker) = thread::Builder::new()
            .name("vepo-peer".into())
            .spawn(move || {
                // Malformed input or a broken pipe terminates only this session.
                let _ = serve_peer(&repo, flow, stream);
            })
        {
            peers.0.push((control, worker));
        }
    }
}

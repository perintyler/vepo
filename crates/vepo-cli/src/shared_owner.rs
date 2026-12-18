//! The foreground CLI owns a pipe. Its independent guardian owns the
//! listener's process group and private diagnostic roots.
use anyhow::{bail, ensure, Result};
use std::{
    fs::{self, File},
    io::{self, Read, Write},
    os::unix::{
        fs::{FileTypeExt, MetadataExt},
        io::AsRawFd,
        process::CommandExt,
    },
    path::{Path, PathBuf},
    process::{Command, Stdio},
};

const GUARD: &str = "__vepo-mcp-guard";
const LISTENER: &str = "__vepo-mcp-listener";
pub fn internal() -> Option<Result<()>> {
    let mut args = std::env::args_os().skip(1);
    let role = args.next()?;
    if role != GUARD && role != LISTENER {
        return None;
    }
    Some((|| {
        let paths: Vec<_> = args.map(PathBuf::from).collect();
        let [repo, plan, socket] = paths.as_slice() else {
            bail!("expected repo, plan and socket")
        };
        unsafe {
            libc::signal(libc::SIGPIPE, libc::SIG_IGN);
        }
        if role == GUARD {
            guard(repo, plan, socket)
        } else {
            Ok(vepo_mcp::serve_shared(repo, plan, socket)?)
        }
    })())
}

pub fn start(repo: &Path, plan: &Path, socket: &Path) -> Result<()> {
    let mut guard = Command::new(std::env::current_exe()?)
        .arg(GUARD)
        .args([repo, plan, socket])
        .process_group(0)
        .stdin(Stdio::piped())
        .spawn()?;
    let mut lifetime = guard.stdin.take().unwrap();
    // Clean stdin EOF requests a drain. Process death simply closes the writer.
    std::thread::Builder::new()
        .name("vepo-lifetime".into())
        .spawn(move || {
            let _ = io::copy(&mut io::stdin().lock(), &mut io::sink());
            let _ = lifetime.write_all(&[1]);
        })?;
    ensure!(guard.wait()?.success(), "shared MCP stopped abnormally");
    Ok(())
}

fn guard(repo: &Path, plan: &Path, socket: &Path) -> Result<()> {
    ensure!(
        socket.is_absolute() && socket.file_name().is_some(),
        "expected absolute socket path"
    );
    let parent = socket.parent().unwrap();
    let info = parent.symlink_metadata()?;
    ensure!(
        info.is_dir() && info.mode() & 0o077 == 0 && info.uid() == unsafe { libc::geteuid() },
        "use a dedicated private socket directory"
    );
    let directory = File::open(parent)?;
    // Serialize a restart with teardown. No PID file or persistent lock record.
    // A second launcher may arrive during cleanup. Never leave an orphan
    // waiting on another session or start a listener after its owner died.
    match directory.try_lock() {
        Ok(()) => (),
        Err(std::fs::TryLockError::Error(e)) => return Err(e.into()),
        Err(std::fs::TryLockError::WouldBlock) => {
            let waiter = directory.try_clone()?;
            let (ready, notify) = std::os::unix::net::UnixStream::pair()?;
            let locked = std::thread::Builder::new().spawn(move || {
                let result = waiter.lock();
                drop(notify);
                result
            })?;
            let mut fds = [
                libc::pollfd {
                    fd: 0,
                    events: libc::POLLIN,
                    revents: 0,
                },
                libc::pollfd {
                    fd: ready.as_raw_fd(),
                    events: libc::POLLIN,
                    revents: 0,
                },
            ];
            // One blocking wait on two events. A busy directory is a startup
            // error once the shutdown grace period plus a margin has elapsed.
            let n = unsafe { libc::poll(fds.as_mut_ptr(), 2, 5000) };
            if n < 0 {
                return Err(io::Error::last_os_error().into());
            }
            ensure!(fds[0].revents == 0, "owner left before listener startup");
            ensure!(n > 0, "shared socket directory busy");
            locked
                .join()
                .map_err(|_| io::Error::other("directory lock failed"))??;
        }
    }
    let meta = directory.metadata()?;
    ensure!(
        (info.dev(), info.ino()) == (meta.dev(), meta.ino()),
        "socket directory changed"
    );
    let jobs = tempfile::Builder::new().prefix("vp-").tempdir()?;
    // Keep the group leader unreaped until after group cleanup.
    unsafe {
        libc::signal(libc::SIGCHLD, libc::SIG_DFL);
    }
    let mut child = Command::new(std::env::current_exe()?)
        .arg(LISTENER)
        .args([repo, plan, socket])
        .process_group(0)
        .env("TMPDIR", jobs.path())
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    let mut identity = None;
    let result = supervise(&mut child, socket, &mut identity);
    let group = child.id() as i32;
    if group > 1 {
        unsafe {
            libc::kill(-group, libc::SIGKILL);
        }
    }
    let status = child.wait()?;
    if let Ok(m) = socket.symlink_metadata() {
        if m.file_type().is_socket() && identity == Some((m.dev(), m.ino())) {
            fs::remove_file(socket)?
        }
    }
    jobs.close()?;
    result?;
    ensure!(status.success(), "listener stopped with {status}");
    Ok(())
}

fn supervise(
    child: &mut std::process::Child,
    socket: &Path,
    identity: &mut Option<(u64, u64)>,
) -> io::Result<()> {
    let mut server = child.stdout.take().unwrap();
    let mut fds = [
        libc::pollfd {
            fd: 0,
            events: libc::POLLIN,
            revents: 0,
        },
        libc::pollfd {
            fd: server.as_raw_fd(),
            events: libc::POLLIN,
            revents: 0,
        },
    ];
    let mut closing = false;
    loop {
        let rc = unsafe { libc::poll(fds.as_mut_ptr(), 2, if closing { 3000 } else { -1 }) };
        if rc < 0 {
            let e = io::Error::last_os_error();
            if e.kind() == io::ErrorKind::Interrupted {
                continue;
            }
            return Err(e);
        }
        if rc == 0 {
            return Err(io::Error::new(
                io::ErrorKind::TimedOut,
                "listener did not drain",
            ));
        }
        if fds[0].revents != 0 {
            let mut byte = [0u8];
            if io::stdin().read(&mut byte)? == 0 {
                return Err(io::Error::other("owner disconnected"));
            }
            child.stdin.take();
            fds[0].fd = -1;
            closing = true;
        }
        if fds[1].revents != 0 {
            let mut bytes = [0; 6];
            let n = server.read(&mut bytes)?;
            if n == 0 {
                return Ok(());
            }
            if identity.is_none() {
                server.read_exact(&mut bytes[n..])?;
                if &bytes != b"READY\n" {
                    return Err(io::Error::other("unexpected startup message"));
                }
                let m = socket.symlink_metadata()?;
                *identity = Some((m.dev(), m.ino()));
                io::stdout().write_all(&bytes)?;
                io::stdout().flush()?;
            }
        }
    }
}

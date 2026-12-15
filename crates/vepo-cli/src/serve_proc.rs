//! Process management for `vepo serve` / `vepo try`.
//!
//! The served command (often `sh -c "<preview_cmd>"` with grandchildren such as `node`) runs in
//! its own process group. [`ServeChild`] owns that group and kills all of it (SIGTERM, a short
//! grace period, then SIGKILL) whenever it is stopped or dropped, so no exit path of
//! `vepo serve` (normal, `?`, panic, restart) leaves a server behind.
//!
//! Three more layers cover the paths where `Drop` does not run:
//!
//! * Signals: [`install_signal_handlers`] makes SIGTERM/SIGINT/SIGHUP set a flag
//!   ([`pending_signal`]) that the serve loop polls; a second signal exits immediately.
//! * SIGKILL / crash of `vepo serve`: a watchdog process (`vepo __serve-watchdog <serve pid>`, in
//!   its own session) holds the read end of a pipe whose write end only `vepo serve` has
//!   (`O_CLOEXEC`, so neither the server nor the watchdog keep it). The watchdog is started
//!   before the server; the forked server child writes its own pid (= pgid) into the pipe in
//!   `pre_exec`, before it execs, so there is no window where the server runs unwatched. On EOF
//!   without the clean-exit byte the watchdog kills the group. On Linux the direct child also gets
//!   `PR_SET_PDEATHSIG(SIGKILL)`.
//! * A pidfile per (repo, delta) under `.vepo/serve/` records the group leader, its start time and
//!   the owning `vepo serve`; the next `vepo serve` for the same delta kills a stale group.
//!
//! Terminal choice: the child is in a background process group, so a read from the TTY would stop
//! it with SIGTTIN. If our stdin is a TTY the child gets `/dev/null` instead; otherwise (pipes,
//! files, agents) stdin is inherited. Ctrl-C reaches only `vepo serve`, which kills the group.

use std::fs::{self, File};
use std::io::{Read, Write};
use std::os::unix::io::{AsRawFd, FromRawFd, OwnedFd};
use std::os::unix::process::CommandExt;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, ExitStatus, Stdio};
use std::sync::atomic::{AtomicI32, Ordering};
use std::time::{Duration, Instant};

/// Hidden argv[1] that turns the `vepo` binary into the watchdog.
pub const WATCHDOG_ARG: &str = "__serve-watchdog";
const GRACE: Duration = Duration::from_millis(2000);
const REAP_WAIT: Duration = Duration::from_millis(2000);
const CLEAN_EXIT_BYTE: u8 = b'D';

static SIGNAL: AtomicI32 = AtomicI32::new(0);

extern "C" fn on_signal(sig: libc::c_int) {
    // Async-signal-safe only: an atomic swap and `_exit`.
    if SIGNAL.swap(sig, Ordering::SeqCst) != 0 {
        // Second signal while cleanup is pending: give up on graceful cleanup; the watchdog
        // still kills the group.
        unsafe { libc::_exit(128 + sig) };
    }
}

/// Route SIGTERM, SIGINT and SIGHUP to a flag read by [`pending_signal`].
pub fn install_signal_handlers() {
    for sig in [libc::SIGTERM, libc::SIGINT, libc::SIGHUP] {
        unsafe {
            let mut sa: libc::sigaction = std::mem::zeroed();
            sa.sa_sigaction = on_signal as extern "C" fn(libc::c_int) as usize;
            libc::sigemptyset(&mut sa.sa_mask);
            sa.sa_flags = 0;
            libc::sigaction(sig, &sa, std::ptr::null_mut());
        }
    }
}

/// The first termination signal received since [`install_signal_handlers`], if any.
pub fn pending_signal() -> Option<i32> {
    match SIGNAL.load(Ordering::SeqCst) {
        0 => None,
        s => Some(s),
    }
}

fn group_alive(pgid: i32) -> bool {
    if pgid <= 1 {
        return false;
    }
    unsafe {
        libc::kill(-pgid, 0) == 0
            || std::io::Error::last_os_error().raw_os_error() == Some(libc::EPERM)
    }
}

/// SIGTERM the group, wait up to `grace` for it to vanish, then SIGKILL it and wait until it is
/// gone. Reaps `child` (the group leader) when given, so zombies do not keep the group "alive".
fn terminate_group(pgid: i32, grace: Duration, mut child: Option<&mut Child>) {
    if pgid <= 1 {
        return;
    }
    let reap = |child: &mut Option<&mut Child>| {
        if let Some(c) = child.as_deref_mut() {
            let _ = c.try_wait();
        }
    };
    unsafe { libc::kill(-pgid, libc::SIGTERM) };
    let deadline = Instant::now() + grace;
    loop {
        reap(&mut child);
        if !group_alive(pgid) || Instant::now() >= deadline {
            break;
        }
        std::thread::sleep(Duration::from_millis(10));
    }
    reap(&mut child);
    if group_alive(pgid) {
        unsafe { libc::kill(-pgid, libc::SIGKILL) };
        let deadline = Instant::now() + REAP_WAIT;
        loop {
            reap(&mut child);
            if !group_alive(pgid) || Instant::now() >= deadline {
                break;
            }
            std::thread::sleep(Duration::from_millis(5));
        }
    }
    if let Some(c) = child {
        let _ = c.wait();
    }
}

/// A value identifying one incarnation of a pid (start time), so a recycled pid is not mistaken
/// for the recorded process. `None` if the process does not exist.
fn proc_marker(pid: i32) -> Option<String> {
    #[cfg(target_os = "linux")]
    {
        let stat = fs::read_to_string(format!("/proc/{pid}/stat")).ok()?;
        let rest = &stat[stat.rfind(')')? + 1..];
        // Fields after the command name: state is field 3, starttime is field 22.
        rest.split_whitespace().nth(19).map(str::to_string)
    }
    #[cfg(not(target_os = "linux"))]
    {
        let out = Command::new("ps")
            .args(["-o", "lstart=", "-p", &pid.to_string()])
            .output()
            .ok()?;
        let s = String::from_utf8_lossy(&out.stdout).trim().to_string();
        if out.status.success() && !s.is_empty() {
            Some(s)
        } else {
            None
        }
    }
}

/// Location of the pidfile for `target` (a delta name) in the repo's store.
pub fn pidfile_path(vepo_dir: &Path, target: &str) -> PathBuf {
    let h = blake3::hash(target.as_bytes()).to_hex();
    vepo_dir
        .join("serve")
        .join(format!("{}.pid", &h.as_str()[..16]))
}

/// Kill a group left behind by a previous `vepo serve` for the same target that died without
/// cleaning up. Returns the pgid that was killed.
pub fn reap_stale(pidfile: &Path) -> Option<i32> {
    let text = fs::read_to_string(pidfile).ok()?;
    let _ = fs::remove_file(pidfile);
    let mut lines = text.lines();
    let pgid: i32 = lines.next()?.parse().ok()?;
    let leader_marker = lines.next().unwrap_or("");
    let owner_pid: i32 = lines.next().and_then(|s| s.parse().ok()).unwrap_or(0);
    let owner_marker = lines.next().unwrap_or("");
    if pgid <= 1 || !group_alive(pgid) {
        return None;
    }
    // The owning `vepo serve` is still running: the group is not stale.
    if owner_pid > 0
        && owner_pid != std::process::id() as i32
        && !owner_marker.is_empty()
        && proc_marker(owner_pid).as_deref() == Some(owner_marker)
    {
        // Put the record back for the live owner.
        let _ = fs::write(pidfile, text);
        return None;
    }
    // While the old group has members its pgid cannot be recycled, so a live leader with a
    // different start time means the group we recorded is gone and `pgid` is a new one.
    if let Some(m) = proc_marker(pgid) {
        if m != leader_marker {
            return None;
        }
    }
    terminate_group(pgid, GRACE, None);
    Some(pgid)
}

/// A running server command and its process group. Dropping it kills the whole group.
pub struct ServeChild {
    child: Child,
    pgid: i32,
    /// Write end of the watchdog pipe; closing it without the clean-exit byte triggers the kill.
    watchdog: Option<File>,
    pidfile: PathBuf,
    stopped: bool,
}

impl ServeChild {
    /// Spawn `cmd` in a new process group and start its watchdog and pidfile.
    pub fn spawn(cmd: &mut Command, pidfile: PathBuf) -> std::io::Result<Self> {
        if unsafe { libc::isatty(0) } == 1 {
            cmd.stdin(Stdio::null());
        }
        let watchdog = match spawn_watchdog() {
            Ok(w) => Some(w),
            Err(e) => {
                eprintln!(
                    "[vepo serve] WARNING: could not start cleanup watchdog ({e}); the server may outlive a killed `vepo serve`"
                );
                None
            }
        };
        let wd_fd = watchdog.as_ref().map_or(-1, |w| w.as_raw_fd());
        unsafe {
            cmd.pre_exec(move || {
                // Only async-signal-safe calls here.
                libc::setpgid(0, 0);
                #[cfg(target_os = "linux")]
                libc::prctl(libc::PR_SET_PDEATHSIG, libc::SIGKILL as libc::c_ulong);
                if wd_fd >= 0 {
                    // Register with the watchdog before exec; the fd is O_CLOEXEC.
                    let pid: i32 = libc::getpid();
                    libc::write(wd_fd, &pid as *const i32 as *const libc::c_void, 4);
                }
                Ok(())
            });
        }
        let child = cmd.spawn()?;
        let pgid = child.id() as i32;
        let this = ServeChild {
            child,
            pgid,
            watchdog,
            pidfile,
            stopped: false,
        };
        this.write_pidfile();
        Ok(this)
    }

    fn write_pidfile(&self) {
        let me = std::process::id() as i32;
        let body = format!(
            "{}\n{}\n{}\n{}\n",
            self.pgid,
            proc_marker(self.pgid).unwrap_or_default(),
            me,
            proc_marker(me).unwrap_or_default()
        );
        if let Some(dir) = self.pidfile.parent() {
            let _ = fs::create_dir_all(dir);
        }
        let _ = fs::write(&self.pidfile, body);
    }

    pub fn try_wait(&mut self) -> std::io::Result<Option<ExitStatus>> {
        self.child.try_wait()
    }

    /// Kill the whole group (TERM, grace, KILL), reap the leader and wait until no member is
    /// left, so ports are free when this returns. Idempotent.
    pub fn stop(&mut self) {
        if self.stopped {
            return;
        }
        self.stopped = true;
        terminate_group(self.pgid, GRACE, Some(&mut self.child));
        if let Some(mut w) = self.watchdog.take() {
            let _ = w.write_all(&[CLEAN_EXIT_BYTE]);
        }
        let _ = fs::remove_file(&self.pidfile);
    }
}

impl Drop for ServeChild {
    fn drop(&mut self) {
        self.stop();
    }
}

fn spawn_watchdog() -> std::io::Result<File> {
    let mut fds = [0 as libc::c_int; 2];
    if unsafe { libc::pipe(fds.as_mut_ptr()) } != 0 {
        return Err(std::io::Error::last_os_error());
    }
    for fd in fds {
        unsafe { libc::fcntl(fd, libc::F_SETFD, libc::FD_CLOEXEC) };
    }
    let (rd, wr) = unsafe { (OwnedFd::from_raw_fd(fds[0]), File::from_raw_fd(fds[1])) };
    let mut cmd = Command::new(std::env::current_exe()?);
    cmd.arg(WATCHDOG_ARG)
        .arg(std::process::id().to_string())
        .stdin(Stdio::from(rd))
        .stdout(Stdio::null())
        .stderr(Stdio::null());
    unsafe {
        cmd.pre_exec(|| {
            libc::setsid();
            Ok(())
        });
    }
    // The watchdog is deliberately not waited for: it outlives us if we are killed. If we exit
    // normally it has already been told to exit (and is reparented to init).
    cmd.spawn()?;
    Ok(wr)
}

/// Entry point of `vepo __serve-watchdog <serve pid>`: stdin is the pipe from `vepo serve`.
/// The first four bytes on it are the server's pid (= pgid); then it waits for EOF or the
/// clean-exit byte.
pub fn run_watchdog() -> ! {
    let mut stdin = std::io::stdin().lock();
    let mut first = [0u8; 4];
    if stdin.read_exact(&mut first).is_err() {
        // `vepo serve` died before a server was started.
        std::process::exit(0);
    }
    let pgid = i32::from_ne_bytes(first);
    let mut buf = [0u8; 16];
    loop {
        match stdin.read(&mut buf) {
            Ok(0) => break,
            Ok(n) => {
                if buf[..n].contains(&CLEAN_EXIT_BYTE) {
                    std::process::exit(0);
                }
            }
            Err(e) if e.kind() == std::io::ErrorKind::Interrupted => {}
            Err(_) => break,
        }
    }
    terminate_group(pgid, GRACE, None);
    std::process::exit(0);
}

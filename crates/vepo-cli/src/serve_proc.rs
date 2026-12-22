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
//!   ([`pending_signal`]) that the serve loop polls (a signal that was ignored on entry, e.g.
//!   SIGHUP under `nohup`, stays ignored). A second signal exits immediately with `_exit`: the
//!   watchdog still kills the server group, but the Slot is not unmounted.
//! * SIGKILL / crash of `vepo serve`: a watchdog process (`vepo __serve-watchdog <serve pid>`, in
//!   its own session) holds the read end of a pipe whose write end only `vepo serve` has
//!   (`O_CLOEXEC`, so neither the server nor the watchdog keep it). The watchdog is started
//!   before the server; the forked server child writes its own pid (= pgid) into the pipe in
//!   `pre_exec`, before it execs, so there is no window where the server runs unwatched. On EOF
//!   without the clean-exit byte the watchdog kills the group. On Linux the direct child also gets
//!   `PR_SET_PDEATHSIG(SIGKILL)`.
//! * One record per running `vepo serve` under `.vepo/serve/<hash of delta>/<serve pid>.pid` holds
//!   the group leader, its start time and the owning `vepo serve`. The next `vepo serve` for the
//!   same delta kills groups whose owner is gone, and never kills when a lookup is uncertain
//!   (see [`stale_verdict`]). Concurrent serves of one delta keep separate records.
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

/// Route SIGTERM, SIGINT and SIGHUP to a flag read by [`pending_signal`]. A signal that is
/// ignored on entry (`nohup`, `cmd &` in a non-interactive shell) is left ignored.
pub fn install_signal_handlers() {
    for sig in [libc::SIGTERM, libc::SIGINT, libc::SIGHUP] {
        unsafe {
            let mut old: libc::sigaction = std::mem::zeroed();
            if libc::sigaction(sig, std::ptr::null(), &mut old) == 0
                && old.sa_sigaction == libc::SIG_IGN
            {
                continue;
            }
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
/// Returns whether the group is gone (false e.g. on EPERM).
fn terminate_group(pgid: i32, grace: Duration, mut child: Option<&mut Child>) -> bool {
    if pgid <= 1 {
        return true;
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
    !group_alive(pgid)
}

/// Result of looking up the start-time marker of a pid.
#[derive(Clone, Debug, PartialEq)]
enum Marker {
    /// The process does not exist.
    Absent,
    /// It may exist but the lookup failed (e.g. `ps` denied by a sandbox).
    Unknown,
    /// Start time identifying this incarnation of the pid.
    Known(String),
}

impl Marker {
    fn recorded(&self) -> String {
        match self {
            Marker::Known(m) => m.clone(),
            _ => String::new(),
        }
    }
}

fn pid_exists(pid: i32) -> bool {
    unsafe {
        libc::kill(pid, 0) == 0
            || std::io::Error::last_os_error().raw_os_error() == Some(libc::EPERM)
    }
}

/// A value identifying one incarnation of a pid (its start time), so a recycled pid is not
/// mistaken for the recorded process.
fn proc_marker(pid: i32) -> Marker {
    if pid <= 0 {
        return Marker::Absent;
    }
    #[cfg(target_os = "linux")]
    {
        match fs::read_to_string(format!("/proc/{pid}/stat")) {
            Ok(stat) => {
                // Fields after the command name: state is field 3, starttime is field 22.
                stat.rfind(')')
                    .and_then(|i| stat[i + 1..].split_whitespace().nth(19).map(str::to_string))
                    .map_or(Marker::Unknown, Marker::Known)
            }
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => Marker::Absent,
            Err(_) => Marker::Unknown,
        }
    }
    #[cfg(not(target_os = "linux"))]
    {
        if !pid_exists(pid) {
            return Marker::Absent;
        }
        // `ps` is setuid on macOS and cannot be executed inside a Seatbelt sandbox, where every
        // lookup would otherwise be `Unknown` and no stale group would ever be killed.
        #[cfg(target_os = "macos")]
        if let Some(marker) = macos_lstart(pid) {
            return marker.map_or(Marker::Absent, Marker::Known);
        }
        // Pin locale and time zone so the text is the same in every run.
        match Command::new("ps")
            .args(["-o", "lstart=", "-p", &pid.to_string()])
            .env("LC_ALL", "C")
            .env("TZ", "UTC")
            .output()
        {
            Ok(out) if out.status.success() => {
                let s = String::from_utf8_lossy(&out.stdout).trim().to_string();
                if s.is_empty() {
                    // `ps` ran but does not list the pid: gone, unless we raced its exit.
                    if pid_exists(pid) {
                        Marker::Unknown
                    } else {
                        Marker::Absent
                    }
                } else {
                    Marker::Known(s)
                }
            }
            _ => Marker::Unknown,
        }
    }
}

/// Start time of `pid` read from the kernel, as the text `LC_ALL=C TZ=UTC ps -o lstart=` prints,
/// so records written through either lookup compare equal. `Some(None)` when the pid is gone,
/// `None` when the lookup itself failed.
#[cfg(target_os = "macos")]
fn macos_lstart(pid: i32) -> Option<Option<String>> {
    // 64-bit `struct kinfo_proc` (frozen ABI). It begins with `kp_proc.p_starttime`.
    const SIZE: usize = 648;
    let mut mib = [libc::CTL_KERN, libc::KERN_PROC, libc::KERN_PROC_PID, pid];
    // u64 storage keeps the leading `timeval` aligned.
    let mut buf = [0u64; SIZE / 8];
    let mut len = SIZE;
    // SAFETY: `buf` is `len` writable bytes and `mib` names a fixed-size read-only query.
    let rc = unsafe {
        libc::sysctl(
            mib.as_mut_ptr(),
            mib.len() as libc::c_uint,
            buf.as_mut_ptr().cast(),
            &mut len,
            std::ptr::null_mut(),
            0,
        )
    };
    if rc != 0 {
        return None;
    }
    if len == 0 {
        return Some(None);
    }
    if len != SIZE {
        return None;
    }
    let secs = buf[0] as libc::time_t;
    let mut text = [0u8; 64];
    // SAFETY: `tm` is plain data filled by `gmtime_r`; `strftime` writes at most `text.len()`.
    let written = unsafe {
        let mut tm: libc::tm = std::mem::zeroed();
        if libc::gmtime_r(&secs, &mut tm).is_null() {
            return None;
        }
        libc::strftime(
            text.as_mut_ptr().cast(),
            text.len(),
            c"%a %b %e %H:%M:%S %Y".as_ptr(),
            &tm,
        )
    };
    if secs == 0 || written == 0 {
        return None;
    }
    Some(Some(
        String::from_utf8_lossy(&text[..written]).trim().to_string(),
    ))
}

/// Directory holding the per-owner records for `target` (a delta name) in the repo's store.
pub fn pid_dir(vepo_dir: &Path, target: &str) -> PathBuf {
    let h = blake3::hash(target.as_bytes()).to_hex();
    vepo_dir.join("serve").join(&h.as_str()[..16])
}

fn record_path(dir: &Path, owner_pid: i32) -> PathBuf {
    dir.join(format!("{owner_pid}.pid"))
}

struct Record {
    pgid: i32,
    leader_marker: String,
    owner_pid: i32,
    owner_marker: String,
}

fn parse_record(text: &str) -> Option<Record> {
    let mut lines = text.lines();
    Some(Record {
        pgid: lines.next()?.parse().ok()?,
        leader_marker: lines.next().unwrap_or("").to_string(),
        owner_pid: lines.next().and_then(|s| s.parse().ok()).unwrap_or(0),
        owner_marker: lines.next().unwrap_or("").to_string(),
    })
}

#[derive(Debug, PartialEq)]
enum Verdict {
    /// The recorded group is gone, or its pgid now belongs to something else.
    Gone,
    /// The owning `vepo serve` is still running: not stale, leave the record.
    Live,
    /// Stale group of a dead owner: kill it.
    Kill,
    /// Cannot tell (missing or unreadable markers): do not kill.
    Unsure,
}

/// Decide whether a record describes a stale group. Fails closed: it only says `Kill` when the
/// group exists, the owner is certainly gone, and the leader is either absent (the group is
/// held up by other members, so its pgid cannot have been recycled) or has the recorded start
/// time.
fn stale_verdict(
    rec: &Record,
    me: i32,
    group_alive: bool,
    owner_alive: bool,
    owner: &Marker,
    leader: &Marker,
) -> Verdict {
    if rec.pgid <= 1 || !group_alive {
        return Verdict::Gone;
    }
    let owner_live = rec.owner_pid > 0
        && rec.owner_pid != me
        && match owner {
            Marker::Absent => false,
            Marker::Unknown => owner_alive,
            Marker::Known(m) => rec.owner_marker.is_empty() || *m == rec.owner_marker,
        };
    if owner_live {
        return Verdict::Live;
    }
    if rec.leader_marker.is_empty() {
        return Verdict::Unsure;
    }
    match leader {
        Marker::Absent => Verdict::Kill,
        Marker::Known(m) if *m == rec.leader_marker => Verdict::Kill,
        Marker::Known(_) => Verdict::Gone,
        Marker::Unknown => Verdict::Unsure,
    }
}

/// Kill groups left behind by earlier `vepo serve` runs for the same target that died without
/// cleaning up. Returns the pgids that were killed (and are gone).
pub fn reap_stale(dir: &Path) -> Vec<i32> {
    let mut killed = Vec::new();
    let Ok(entries) = fs::read_dir(dir) else {
        return killed;
    };
    let me = std::process::id() as i32;
    for e in entries.flatten() {
        let path = e.path();
        let Some(rec) = fs::read_to_string(&path)
            .ok()
            .and_then(|t| parse_record(&t))
        else {
            continue;
        };
        let verdict = stale_verdict(
            &rec,
            me,
            group_alive(rec.pgid),
            rec.owner_pid > 0 && pid_exists(rec.owner_pid),
            &proc_marker(rec.owner_pid),
            &proc_marker(rec.pgid),
        );
        match verdict {
            Verdict::Live => {}
            Verdict::Gone | Verdict::Unsure => {
                let _ = fs::remove_file(&path);
            }
            Verdict::Kill => {
                if terminate_group(rec.pgid, GRACE, None) {
                    killed.push(rec.pgid);
                    let _ = fs::remove_file(&path);
                }
            }
        }
    }
    killed
}

/// A running server command and its process group. Dropping it kills the whole group.
pub struct ServeChild {
    child: Child,
    pgid: i32,
    /// Write end of the watchdog pipe; closing it without the clean-exit byte triggers the kill.
    watchdog: Option<File>,
    /// The watchdog process, reaped in `stop()` so it does not stay a zombie.
    watchdog_child: Option<Child>,
    pidfile: PathBuf,
    stopped: bool,
}

impl ServeChild {
    /// Spawn `cmd` in a new process group and start its watchdog and pidfile.
    pub fn spawn(cmd: &mut Command, pid_dir: &Path) -> std::io::Result<Self> {
        let pidfile = record_path(pid_dir, std::process::id() as i32);
        if unsafe { libc::isatty(0) } == 1 {
            cmd.stdin(Stdio::null());
        }
        let (watchdog, watchdog_child) = match spawn_watchdog() {
            Ok((w, c)) => (Some(w), Some(c)),
            Err(e) => {
                eprintln!(
                    "[vepo serve] WARNING: could not start cleanup watchdog ({e}); the server may outlive a killed `vepo serve`"
                );
                (None, None)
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
            watchdog_child,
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
            proc_marker(self.pgid).recorded(),
            me,
            proc_marker(me).recorded()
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
        if let Some(mut wd) = self.watchdog_child.take() {
            let deadline = Instant::now() + Duration::from_secs(2);
            loop {
                match wd.try_wait() {
                    Ok(Some(_)) | Err(_) => break,
                    Ok(None) if Instant::now() >= deadline => {
                        let _ = wd.kill();
                        let _ = wd.wait();
                        break;
                    }
                    Ok(None) => std::thread::sleep(Duration::from_millis(2)),
                }
            }
        }
        // Only remove our own record (it names our pgid).
        let ours = fs::read_to_string(&self.pidfile)
            .ok()
            .and_then(|t| parse_record(&t))
            .is_some_and(|r| r.pgid == self.pgid);
        if ours {
            let _ = fs::remove_file(&self.pidfile);
        }
    }
}

impl Drop for ServeChild {
    fn drop(&mut self) {
        self.stop();
    }
}

fn spawn_watchdog() -> std::io::Result<(File, Child)> {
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
    // If we are killed the watchdog outlives us; on a clean `stop()` we reap it.
    let child = cmd.spawn()?;
    Ok((wr, child))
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

#[cfg(test)]
mod tests {
    use super::*;

    fn rec(leader: &str, owner: &str) -> Record {
        Record {
            pgid: 4242,
            leader_marker: leader.into(),
            owner_pid: 100,
            owner_marker: owner.into(),
        }
    }
    fn known(s: &str) -> Marker {
        Marker::Known(s.into())
    }
    const ME: i32 = 7;

    #[test]
    fn group_gone_is_gone() {
        let v = stale_verdict(
            &rec("l", "o"),
            ME,
            false,
            false,
            &Marker::Absent,
            &Marker::Absent,
        );
        assert_eq!(v, Verdict::Gone);
    }

    #[test]
    fn dead_owner_and_matching_or_absent_leader_is_killed() {
        let r = rec("l", "o");
        assert_eq!(
            stale_verdict(&r, ME, true, false, &Marker::Absent, &known("l")),
            Verdict::Kill
        );
        assert_eq!(
            stale_verdict(&r, ME, true, false, &Marker::Absent, &Marker::Absent),
            Verdict::Kill
        );
        // Owner pid recycled by another process (different start time).
        assert_eq!(
            stale_verdict(&r, ME, true, true, &known("other"), &known("l")),
            Verdict::Kill
        );
    }

    #[test]
    fn live_owner_is_never_killed() {
        let r = rec("l", "o");
        assert_eq!(
            stale_verdict(&r, ME, true, true, &known("o"), &known("l")),
            Verdict::Live
        );
        // Marker lookup failed but the owner answers kill(0): treat as alive.
        assert_eq!(
            stale_verdict(&r, ME, true, true, &Marker::Unknown, &known("l")),
            Verdict::Live
        );
        // Recorded owner marker was empty: any live process with that pid counts.
        assert_eq!(
            stale_verdict(&rec("l", ""), ME, true, true, &known("x"), &known("l")),
            Verdict::Live
        );
    }

    #[test]
    fn leader_mismatch_or_unknown_is_not_killed() {
        let r = rec("l", "o");
        assert_eq!(
            stale_verdict(&r, ME, true, false, &Marker::Absent, &known("recycled")),
            Verdict::Gone
        );
        assert_eq!(
            stale_verdict(&r, ME, true, false, &Marker::Absent, &Marker::Unknown),
            Verdict::Unsure
        );
    }

    #[test]
    fn empty_recorded_leader_marker_is_never_killed() {
        assert_eq!(
            stale_verdict(&rec("", "o"), ME, true, false, &Marker::Absent, &known("l")),
            Verdict::Unsure
        );
        assert_eq!(
            stale_verdict(
                &rec("", "o"),
                ME,
                true,
                false,
                &Marker::Absent,
                &Marker::Absent
            ),
            Verdict::Unsure
        );
    }

    #[test]
    fn own_pid_as_owner_is_not_live() {
        let mut r = rec("l", "o");
        r.owner_pid = ME;
        assert_eq!(
            stale_verdict(&r, ME, true, true, &known("o"), &known("l")),
            Verdict::Kill
        );
    }

    /// The kernel lookup must print what `ps` prints, or records written by one would never
    /// match the other.
    #[cfg(target_os = "macos")]
    #[test]
    fn macos_kernel_start_time_matches_ps_lstart() {
        let me = std::process::id() as i32;
        let kernel = macos_lstart(me).flatten().expect("own start time");
        assert_eq!(proc_marker(me), Marker::Known(kernel.clone()));
        assert_eq!(macos_lstart(i32::MAX), Some(None));
        match Command::new("ps")
            .args(["-o", "lstart=", "-p", &me.to_string()])
            .env("LC_ALL", "C")
            .env("TZ", "UTC")
            .output()
        {
            Ok(out) if out.status.success() => {
                assert_eq!(String::from_utf8_lossy(&out.stdout).trim(), kernel)
            }
            // A Seatbelt sandbox (such as `vepo check`) refuses to execute setuid `ps`.
            other => eprintln!("skipped: cannot run ps to compare with ({other:?})"),
        }
    }

    #[test]
    fn record_roundtrip() {
        let r = parse_record("12\nabc\n34\ndef\n").unwrap();
        assert_eq!((r.pgid, r.owner_pid), (12, 34));
        assert_eq!(
            (r.leader_marker.as_str(), r.owner_marker.as_str()),
            ("abc", "def")
        );
        assert!(parse_record("junk").is_none());
    }
}

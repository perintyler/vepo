//! `vepo serve` must not leave server processes behind on any exit path.
//!
//! The served command is `sh -c '... sleep 1000 & ...; wait'`, so there is a direct child (the
//! shell) and a grandchild (the sleep). Their pids are recorded to files and checked afterwards.
#![cfg(unix)]

use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::time::{Duration, Instant};
use tempfile::TempDir;

mod common;

fn vepo_bin() -> &'static str {
    let _ = common::ensure_isolated_data_dir();
    env!("CARGO_BIN_EXE_vepo")
}

fn run(cwd: &Path, bin: &str, args: &[&str], stdin: Option<&str>) -> i32 {
    use std::io::Write;
    let mut cmd = Command::new(bin);
    cmd.current_dir(cwd)
        .args(args)
        .stdout(Stdio::null())
        .stderr(Stdio::null());
    if stdin.is_some() {
        cmd.stdin(Stdio::piped());
    }
    let mut c = cmd.spawn().unwrap();
    if let Some(d) = stdin {
        c.stdin.take().unwrap().write_all(d.as_bytes()).unwrap();
    }
    c.wait().unwrap().code().unwrap_or(-1)
}

/// `(state, command name)` of `pid` from the kernel's `kinfo_proc`, or `None` when it is gone.
///
/// `ps` is setuid on macOS and a Seatbelt sandbox refuses to execute setuid programs, so under
/// `vepo check` these tests ask the kernel directly. libproc cannot describe a zombie, sysctl can.
#[cfg(target_os = "macos")]
fn kinfo(pid: i32) -> Option<(u8, String)> {
    // 64-bit `struct kinfo_proc` (frozen ABI): its size, `kp_proc.p_stat`, `kp_proc.p_comm`.
    const SIZE: usize = 648;
    const P_STAT: usize = 36;
    const P_COMM: std::ops::Range<usize> = 243..260;
    let mut mib = [libc::CTL_KERN, libc::KERN_PROC, libc::KERN_PROC_PID, pid];
    let mut buf = [0u8; SIZE];
    let mut len = SIZE;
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
    assert_eq!(
        rc,
        0,
        "sysctl kern.proc.pid.{pid}: {}",
        std::io::Error::last_os_error()
    );
    if len == 0 {
        return None;
    }
    assert_eq!(len, SIZE, "unexpected kinfo_proc size");
    let comm = &buf[P_COMM];
    let comm = &comm[..comm.iter().position(|b| *b == 0).unwrap_or(comm.len())];
    Some((buf[P_STAT], String::from_utf8_lossy(comm).into_owned()))
}

/// True if `pid` exists and is not a zombie.
fn alive(pid: i32) -> bool {
    if unsafe { libc::kill(pid, 0) } != 0 {
        return false;
    }
    #[cfg(target_os = "macos")]
    {
        kinfo(pid).is_some_and(|(stat, _)| u32::from(stat) != libc::SZOMB)
    }
    #[cfg(not(target_os = "macos"))]
    {
        let out = Command::new("ps")
            .args(["-o", "stat=", "-p", &pid.to_string()])
            .output()
            .unwrap();
        let stat = String::from_utf8_lossy(&out.stdout);
        let stat = stat.trim();
        !stat.is_empty() && !stat.starts_with('Z')
    }
}

fn wait_until(what: &str, timeout: Duration, mut f: impl FnMut() -> bool) {
    let deadline = Instant::now() + timeout;
    while Instant::now() < deadline {
        if f() {
            return;
        }
        std::thread::sleep(Duration::from_millis(25));
    }
    panic!("timed out waiting for {what}");
}

fn read_pids(path: &Path) -> Vec<i32> {
    fs::read_to_string(path)
        .unwrap_or_default()
        .lines()
        .filter_map(|l| l.trim().parse().ok())
        .collect()
}

/// Kills every recorded pid (and its group) when dropped, so a failing assertion cannot leak.
struct Cleanup {
    pidfiles: Vec<PathBuf>,
    vepo: Vec<i32>,
}

impl Drop for Cleanup {
    fn drop(&mut self) {
        for v in &self.vepo {
            unsafe { libc::kill(*v, libc::SIGKILL) };
        }
        for f in &self.pidfiles {
            for pid in read_pids(f) {
                unsafe {
                    libc::kill(-pid, libc::SIGKILL);
                    libc::kill(pid, libc::SIGKILL);
                }
            }
        }
        // Watchdogs exit on their own once their group is gone.
    }
}

struct Fixture {
    // Dropped first: it reads the pid files, which live in `_tmp`.
    cleanup: Cleanup,
    _tmp: TempDir,
    repo: PathBuf,
    direct: PathBuf,
    grand: PathBuf,
}

impl Fixture {
    fn new() -> Self {
        let tmp = TempDir::new().unwrap();
        // Slot pools are keyed by the repo directory name, so make it unique per test.
        let repo = tmp.path().join(format!(
            "repo-{}",
            tmp.path().file_name().unwrap().to_string_lossy()
        ));
        fs::create_dir_all(&repo).unwrap();
        let p = repo.as_path();
        run(p, "git", &["init", "-b", "main"], None);
        run(p, "git", &["config", "user.email", "t@vepo.local"], None);
        run(p, "git", &["config", "user.name", "T"], None);
        fs::write(p.join("package.json"), "{\"name\":\"x\"}\n").unwrap();
        fs::write(p.join("a.txt"), "a\n").unwrap();
        run(p, "git", &["add", "."], None);
        run(p, "git", &["commit", "-m", "init"], None);
        assert_eq!(run(p, vepo_bin(), &["init"], None), 0);
        assert_eq!(run(p, vepo_bin(), &["new", "feat"], None), 0);
        assert_eq!(
            run(
                p,
                vepo_bin(),
                &["edit", "feat", "a.txt", "--stdin"],
                Some("b\n")
            ),
            0
        );
        let direct = tmp.path().join("direct.pids");
        let grand = tmp.path().join("grand.pids");
        Fixture {
            cleanup: Cleanup {
                pidfiles: vec![direct.clone(), grand.clone()],
                vepo: vec![],
            },
            _tmp: tmp,
            repo,
            direct,
            grand,
        }
    }

    fn serve(&mut self) -> Child {
        self.serve_opts(false)
    }

    /// `ignore_hup`: start vepo with SIGHUP ignored, as under `nohup`.
    fn serve_opts(&mut self, ignore_hup: bool) -> Child {
        use std::os::unix::process::CommandExt;
        // Direct child: the shell. Grandchild: a sleep in the same process group.
        let script = format!(
            "echo $$ >> '{}'; sleep 1000 & echo $! >> '{}'; wait",
            self.direct.display(),
            self.grand.display()
        );
        let mut cmd = Command::new(vepo_bin());
        if ignore_hup {
            unsafe {
                cmd.pre_exec(|| {
                    libc::signal(libc::SIGHUP, libc::SIG_IGN);
                    Ok(())
                });
            }
        }
        let child = cmd
            .current_dir(&self.repo)
            .args([
                "serve",
                "feat",
                "--poll-ms",
                "50",
                "--",
                "sh",
                "-c",
                &script,
            ])
            .stdout(Stdio::null())
            .stderr(fs::File::create(self._tmp.path().join("serve.log")).unwrap())
            .spawn()
            .unwrap();
        self.cleanup.vepo.push(child.id() as i32);
        child
    }

    /// Waits until the n-th server incarnation has started; returns (direct, grandchild).
    fn started(&self, n: usize) -> (i32, i32) {
        let deadline = Instant::now() + Duration::from_secs(20);
        while read_pids(&self.direct).len() < n || read_pids(&self.grand).len() < n {
            assert!(
                Instant::now() < deadline,
                "server incarnation {n} did not start; serve log:\n{}",
                fs::read_to_string(self._tmp.path().join("serve.log")).unwrap_or_default()
            );
            std::thread::sleep(Duration::from_millis(25));
        }
        (
            read_pids(&self.direct)[n - 1],
            read_pids(&self.grand)[n - 1],
        )
    }
}

fn assert_gone(pids: &[i32], why: &str) {
    wait_until(why, Duration::from_secs(8), || {
        pids.iter().all(|p| !alive(*p))
    });
}

fn signal_exit(sig: i32) {
    let mut fx = Fixture::new();
    let mut vepo = fx.serve();
    let (d, g) = fx.started(1);
    assert!(alive(d) && alive(g));
    unsafe { libc::kill(vepo.id() as i32, sig) };
    let status = vepo.wait().unwrap();
    use std::os::unix::process::ExitStatusExt;
    assert!(
        status.signal().is_none(),
        "vepo should exit by itself: {status:?}"
    );
    // Cleanup is synchronous: nothing may be left once `vepo serve` has exited.
    assert!(!alive(d), "direct child survived");
    assert!(!alive(g), "grandchild survived");
}

#[test]
fn serve_sigterm_kills_whole_group() {
    signal_exit(libc::SIGTERM);
}

#[test]
fn serve_sigint_kills_whole_group() {
    signal_exit(libc::SIGINT);
}

#[test]
fn serve_sighup_kills_whole_group() {
    signal_exit(libc::SIGHUP);
}

#[test]
fn serve_sigkill_watchdog_kills_whole_group() {
    let mut fx = Fixture::new();
    let mut vepo = fx.serve();
    let (d, g) = fx.started(1);
    unsafe { libc::kill(vepo.id() as i32, libc::SIGKILL) };
    vepo.wait().unwrap();
    assert_gone(&[d, g], "children to die after SIGKILL of vepo serve");
}

#[test]
fn serve_normal_exit_of_command_leaves_nothing() {
    let fx = Fixture::new();
    // Command exits by itself after leaving a background sleep behind in its group.
    let script = format!(
        "sleep 1000 & echo $! >> '{}'; echo $$ >> '{}'",
        fx.grand.display(),
        fx.direct.display()
    );
    let st = Command::new(vepo_bin())
        .current_dir(&fx.repo)
        .args([
            "serve",
            "feat",
            "--poll-ms",
            "50",
            "--",
            "sh",
            "-c",
            &script,
        ])
        .output()
        .unwrap();
    assert!(
        st.status.success(),
        "{:?}: {}",
        st.status,
        String::from_utf8_lossy(&st.stderr)
    );
    let g = fx.started(1).1;
    assert!(!alive(g), "background grandchild survived normal exit");
}

#[test]
fn serve_restart_on_dependency_change_kills_old_group() {
    let mut fx = Fixture::new();
    let mut vepo = fx.serve();
    let (d1, g1) = fx.started(1);
    // Changing package.json changes the dependency key and restarts the server command.
    assert_eq!(
        run(
            &fx.repo,
            vepo_bin(),
            &["edit", "feat", "package.json", "--stdin"],
            Some("{\"name\":\"x\",\"version\":\"2\"}\n")
        ),
        0
    );
    let (d2, g2) = fx.started(2);
    assert_ne!(d1, d2);
    assert!(!alive(d1), "old direct child survived restart");
    assert!(!alive(g1), "old grandchild survived restart");
    assert!(alive(d2) && alive(g2));
    unsafe { libc::kill(vepo.id() as i32, libc::SIGTERM) };
    vepo.wait().unwrap();
    assert!(!alive(d2) && !alive(g2));
}

#[test]
fn serve_kills_stale_group_of_previous_killed_run() {
    let mut fx = Fixture::new();
    let mut vepo = fx.serve();
    let (d1, g1) = fx.started(1);
    // Find and kill the watchdog so only the pidfile can clean up, then SIGKILL vepo serve.
    let pidfile_dir = fx.repo.join(".vepo/serve");
    let mut pgid = 0;
    wait_until("pidfile", Duration::from_secs(10), || {
        pgid = fs::read_dir(&pidfile_dir)
            .into_iter()
            .flatten()
            .filter_map(|e| fs::read_dir(e.ok()?.path()).ok())
            .flatten()
            .filter_map(|e| fs::read_to_string(e.ok()?.path()).ok())
            .find_map(|t| t.lines().next().and_then(|l| l.parse().ok()))
            .unwrap_or(0);
        pgid > 0
    });
    assert_eq!(pgid, d1, "pidfile records the server's process group");
    wait_until("watchdog", Duration::from_secs(10), || {
        Command::new("pgrep")
            .args(["-f", &format!("__serve-watchdog {}$", vepo.id())])
            .output()
            .map(|o| !o.stdout.is_empty())
            .unwrap_or(false)
    });
    let pg = Command::new("pgrep")
        .args(["-f", &format!("__serve-watchdog {}$", vepo.id())])
        .output()
        .unwrap();
    for w in String::from_utf8_lossy(&pg.stdout).lines() {
        unsafe { libc::kill(w.trim().parse().unwrap(), libc::SIGKILL) };
    }
    unsafe { libc::kill(vepo.id() as i32, libc::SIGKILL) };
    vepo.wait().unwrap();
    // Linux PDEATHSIG kills the shell; the grandchild is orphaned but still in the old group.
    assert!(
        alive(g1),
        "precondition: orphaned group member must still run"
    );
    let mut vepo2 = fx.serve();
    let (d2, g2) = fx.started(2);
    assert_gone(&[d1, g1], "stale group to be killed by the next serve");
    unsafe { libc::kill(vepo2.id() as i32, libc::SIGTERM) };
    vepo2.wait().unwrap();
    assert!(!alive(d2) && !alive(g2));
}

#[test]
fn serve_keeps_ignored_signals_ignored() {
    let mut fx = Fixture::new();
    let mut vepo = fx.serve_opts(true);
    let (d, g) = fx.started(1);
    unsafe { libc::kill(vepo.id() as i32, libc::SIGHUP) };
    std::thread::sleep(Duration::from_millis(700));
    assert!(
        vepo.try_wait().unwrap().is_none(),
        "SIGHUP must stay ignored"
    );
    assert!(alive(d) && alive(g));
    unsafe { libc::kill(vepo.id() as i32, libc::SIGTERM) };
    vepo.wait().unwrap();
    assert!(!alive(d) && !alive(g));
}

#[test]
fn non_utf8_argument_is_a_usage_error_not_a_panic() {
    use std::os::unix::ffi::OsStrExt;
    let out = Command::new(vepo_bin())
        .arg(std::ffi::OsStr::from_bytes(b"\xff"))
        .output()
        .unwrap();
    let err = String::from_utf8_lossy(&out.stderr);
    assert_eq!(out.status.code(), Some(2), "{err}");
    assert!(!err.contains("panicked"), "{err}");
}

/// Zombie `vepo` children of `parent` (the watchdogs). Other children, such as the detached
/// `rm -rf` of the slot code, are not what this checks.
#[cfg(target_os = "macos")]
fn zombie_children(parent: u32) -> Vec<String> {
    let mut pids = [0 as libc::pid_t; 4096];
    let n = unsafe {
        libc::proc_listchildpids(
            parent as libc::pid_t,
            pids.as_mut_ptr().cast(),
            std::mem::size_of_val(&pids) as libc::c_int,
        )
    };
    assert!(
        n >= 0,
        "proc_listchildpids: {}",
        std::io::Error::last_os_error()
    );
    pids[..n as usize]
        .iter()
        .filter_map(|pid| kinfo(*pid).map(|(stat, comm)| (pid, stat, comm)))
        .filter(|(_, stat, comm)| u32::from(*stat) == libc::SZOMB && comm.contains("vepo"))
        .map(|(pid, _, comm)| format!("{pid} {parent} Z {comm}"))
        .collect()
}

#[cfg(not(target_os = "macos"))]
fn zombie_children(parent: u32) -> Vec<String> {
    let out = Command::new("ps")
        .args(["-A", "-o", "pid=,ppid=,stat=,comm="])
        .output()
        .unwrap();
    String::from_utf8_lossy(&out.stdout)
        .lines()
        .filter(|l| {
            let f: Vec<&str> = l.split_whitespace().collect();
            f.len() >= 4
                && f[3].contains("vepo")
                && f[1] == parent.to_string()
                && f[2].starts_with('Z')
        })
        .map(str::to_string)
        .collect()
}

#[test]
fn serve_restarts_leave_no_zombie_watchdogs() {
    let mut fx = Fixture::new();
    let mut vepo = fx.serve();
    fx.started(1);
    for n in 2..=3 {
        assert_eq!(
            run(
                &fx.repo,
                vepo_bin(),
                &["edit", "feat", "package.json", "--stdin"],
                Some(&format!("{{\"name\":\"x\",\"version\":\"{n}\"}}\n"))
            ),
            0
        );
        fx.started(n);
    }
    let z = zombie_children(vepo.id());
    assert_eq!(z, Vec::<String>::new());
    unsafe { libc::kill(vepo.id() as i32, libc::SIGTERM) };
    vepo.wait().unwrap();
}

#[test]
fn concurrent_serves_of_one_delta_keep_separate_records() {
    let mut fx = Fixture::new();
    let mut first = fx.serve();
    let (d1, g1) = fx.started(1);
    let mut second = fx.serve();
    let (d2, g2) = fx.started(2);
    // The second serve must not have treated the first's live group as stale.
    assert!(
        alive(d1) && alive(g1),
        "second serve killed the first's server"
    );
    let records = || -> usize {
        fs::read_dir(fx.repo.join(".vepo/serve"))
            .unwrap()
            .flat_map(|e| fs::read_dir(e.unwrap().path()).unwrap())
            .count()
    };
    assert_eq!(records(), 2);
    unsafe { libc::kill(second.id() as i32, libc::SIGTERM) };
    second.wait().unwrap();
    assert!(!alive(d2) && !alive(g2));
    assert_eq!(
        records(),
        1,
        "stopping one serve must keep the other's record"
    );
    assert!(alive(d1) && alive(g1));
    unsafe { libc::kill(first.id() as i32, libc::SIGTERM) };
    first.wait().unwrap();
    assert!(!alive(d1) && !alive(g1));
    assert_eq!(records(), 0);
}

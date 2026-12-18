use anyhow::Result;
use std::io::{self, Write};
use std::path::Path;
use std::sync::atomic::{AtomicBool, Ordering};
use vepo_core::events::Outcome;
use vepo_project::diagnostic;

static CANCELLED: AtomicBool = AtomicBool::new(false);

#[cfg(unix)]
extern "C" fn interrupt(_: libc::c_int) {
    CANCELLED.store(true, Ordering::Release);
}

// One foreground command per process. Keep cancellation cooperative through
// retirement, including when the consumer closes its output pipe.
pub(super) fn cancellation() -> Result<&'static AtomicBool> {
    #[cfg(unix)]
    for sig in [libc::SIGINT, libc::SIGTERM, libc::SIGHUP, libc::SIGPIPE] {
        unsafe {
            let mut action: libc::sigaction = std::mem::zeroed();
            action.sa_sigaction = interrupt as *const () as libc::sighandler_t;
            libc::sigemptyset(&mut action.sa_mask);
            if libc::sigaction(sig, &action, std::ptr::null_mut()) != 0 {
                return Err(io::Error::last_os_error().into());
            }
        }
    }
    Ok(&CANCELLED)
}

#[cfg(not(unix))]
pub(super) fn stream(_: &Path, _: u8, _: Option<&str>) -> Result<()> {
    anyhow::bail!("live streaming requires Unix")
}

#[cfg(unix)]
pub(super) fn stream(root: &Path, jobs: u8, artifact_dir: Option<&str>) -> Result<()> {
    let cancel = cancellation()?;
    let store = vepo_core::VepoStore::open(root)?;
    let emit = event_writer()?;
    let ok = match artifact_dir {
        Some(dir) => {
            vepo_project::live::artifact_batch(root, &store, jobs.into(), Some(cancel), dir, emit)?
        }
        None => vepo_project::live::stream(root, &store, jobs.into(), Some(cancel), emit)?,
    };
    finish(if ok { 0 } else { 1 })
}

#[cfg(unix)]
pub(super) fn event_writer() -> Result<impl FnMut(&vepo_project::live::Event) -> Result<()>> {
    use std::os::fd::AsFd;
    let mut out = std::fs::File::from(io::stdout().as_fd().try_clone_to_owned()?);
    let mut broken = false;
    Ok(move |event: &vepo_project::live::Event| {
        // Never append more JSON to a partially written frame.
        anyhow::ensure!(!broken, "live output unavailable");
        let mut line = serde_json::to_vec(event)?;
        line.push(b'\n');
        // Live clients still expect cancellation and summary frames.
        let result = write_event(&mut out, &line, true);
        broken = result.is_err();
        result
    })
}
// Only write pipe-sized chunks after polling so a full pipe cannot
// indefinitely delay retirement on interruption. File writes are unbuffered.
#[cfg(unix)]
pub(super) fn write_event(
    out: &mut std::fs::File,
    mut line: &[u8],
    allow_cancelled: bool,
) -> Result<()> {
    use std::os::fd::AsRawFd;
    let mut fd = libc::pollfd {
        fd: out.as_raw_fd(),
        events: libc::POLLOUT,
        revents: 0,
    };
    while !line.is_empty() {
        if !allow_cancelled {
            finish(0)?;
        }
        // SAFETY: one valid poll descriptor, held open by out.
        match unsafe { libc::poll(&mut fd, 1, 50) } {
            -1 => {
                let e = io::Error::last_os_error();
                if e.kind() != io::ErrorKind::Interrupted {
                    return Err(e.into());
                }
            }
            0 => anyhow::ensure!(!CANCELLED.load(Ordering::Acquire), "live output cancelled"),
            _ => match out.write(&line[..line.len().min(libc::PIPE_BUF)]) {
                Ok(0) => anyhow::bail!("live output closed"),
                Ok(n) => line = &line[n..],
                Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
                Err(e) => return Err(e.into()),
            },
        }
    }
    Ok(())
}

pub(super) fn report(result: diagnostic::Diagnostic) -> Result<()> {
    let mut out = io::stdout().lock();
    out.write_all(result.exec.stdout.as_bytes())?;
    out.flush()?;
    let mut err = io::stderr().lock();
    err.write_all(result.exec.stderr.as_bytes())?;
    let installation = result
        .installation
        .map(|id| format!(" installation={id}"))
        .unwrap_or_default();
    let build = result
        .receipt
        .build()
        .map(|(producer, digest)| {
            format!(
                " producer={producer} build={digest} reuse={}",
                result.receipt.build_reused.unwrap_or(false)
            )
        })
        .unwrap_or_default();
    writeln!(
        err,
        "[vepo] virtual diagnostic delta={}{} exit={} attempt={} retired={} base={} command_us={}{build}",
        result.delta_id,
        installation,
        result.exec.exit_code,
        result.receipt.attempt,
        result.receipt.retired,
        result.base, result.exec.duration_us
    )?;
    finish(result.exec.exit_code)
}

pub(super) fn finish(code: i32) -> Result<()> {
    if code != 0 {
        return Err(super::CliExit::new(code, Outcome::CommandFailed).into());
    }
    anyhow::ensure!(
        !CANCELLED.load(Ordering::Acquire),
        "virtual diagnostic cancelled"
    );
    Ok(())
}

#[test]
fn virtual_source_is_opt_in_and_leaves_child_flags_alone() {
    // The full debug Clap parser exceeds the default test thread stack.
    std::thread::Builder::new()
        .stack_size(8 * 1024 * 1024)
        .spawn(check_run_flags)
        .unwrap()
        .join()
        .unwrap();
}

#[cfg(test)]
fn check_run_flags() {
    use super::{Cli, Cmd};
    use clap::Parser;
    let plan = [
        "vepo",
        "run",
        "saved",
        "--virtual",
        "--no-capture",
        "--plan",
        "tasks.json",
    ];
    assert!(matches!(
        Cli::try_parse_from(plan).unwrap().cmd,
        Cmd::Run {
            virtual_run: true,
            no_capture: true,
            plan: Some(_),
            ..
        }
    ));
    for i in [3, 4] {
        let mut missing = plan.to_vec();
        missing.remove(i);
        assert!(Cli::try_parse_from(missing).is_err());
    }
    for extra in [
        ["--", "tool"],
        ["--installation", "id"],
        ["--readonly", "src"],
        ["--draft-token", "token"],
    ] {
        assert!(Cli::try_parse_from(plan.into_iter().chain(extra)).is_err());
    }
    assert!(Cli::try_parse_from(["vepo", "run", "saved"]).is_err());
    let ordinary = Cli::try_parse_from([
        "vepo",
        "run",
        "saved",
        "--writable-deps",
        "--",
        "tool",
        "--virtual",
    ])
    .unwrap();
    assert!(matches!(ordinary.cmd, Cmd::Run {
        virtual_run: false, installation: None, no_capture: false, command, ..
    } if command == ["tool", "--virtual"]));
    for flags in [
        &["--virtual"][..],
        &["--installation", "id"],
        &["--virtual", "--installation", "id"],
    ] {
        let mut args = vec![
            "vepo",
            "run",
            "draft",
            "--draft-token",
            "token",
            "--no-capture",
        ];
        args.extend_from_slice(flags);
        args.extend(["--", "tool"]);
        assert!(Cli::try_parse_from(&args).is_ok(), "{args:?}");
        args.insert(3, "--writable-deps");
        assert!(Cli::try_parse_from(&args).is_err(), "{args:?}");
    }
}

use super::{contract::detect_test_executable, Args};
use crate::verify_engine::diagnostic_opts;
use anyhow::{ensure, Context, Result};
use serde::Deserialize;
use std::{fs, path::Path};
use vepo_core::{Delta, VepoConfig, VepoStore};
use vepo_project::{run_private_checkout, PrivateUse};

pub(super) struct Attempt {
    pub stdout: String,
    pub stderr: String,
    pub exit_code: i32,
    pub duration_ms: u64,
    pub mutated: bool,
    pub missing_tool: bool,
    pub timed_out: bool,
    pub oracle_sha256: Option<String>,
    pub test_executable_sha256: Option<String>,
    pub input_digest: Option<String>,
}

#[derive(Deserialize)]
struct Outcome {
    oracle_sha256: Option<String>,
    timed_out: bool,
    missing_tool: bool,
}

// The diagnostic owns the checkout until the watchdog has killed the process
// group and reaped its leader. Record timeout and launch failure separately
// from ordinary tests that happen to return 124 or 127.
const WATCHDOG: &str = r#"
import hashlib, json, os, shutil, signal, subprocess, sys

record, limit = sys.argv[1:3]
command = sys.argv[3:]
target = os.path.join(os.path.dirname(record), 'target')
os.environ.update(CARGO_TARGET_DIR=target, CARGO_BUILD_BUILD_DIR=target,
                  CARGO_BUILD_TARGET_DIR=target)
digest = None
missing = timed_out = False
try:
    executable = shutil.which(command[0])
    if executable is None:
        raise FileNotFoundError(command[0])
    h = hashlib.sha256()
    with open(executable, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    digest = h.hexdigest()
    child = subprocess.Popen(command, executable=executable, start_new_session=True,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
except OSError as error:
    print(error, file=sys.stderr)
    missing = True
    code = 127
else:
    try:
        # Include time spent waiting for descendants to close their output.
        out, err = child.communicate(timeout=int(limit) or None)
        code = child.returncode if child.returncode >= 0 else 128 - child.returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            out, err = child.communicate(timeout=2)
        except subprocess.TimeoutExpired as exc:
            # A process that created another session can still hold a pipe.
            out, err = exc.output or b'', exc.stderr or b''
            child.wait()
        code = 124
    sys.stdout.buffer.write(out)
    sys.stderr.buffer.write(err)
with open(record, 'x') as f:
    json.dump(dict(oracle_sha256=digest, timed_out=timed_out, missing_tool=missing), f)
sys.exit(code)
"#;

pub(super) fn run(
    root: &Path,
    store: &VepoStore,
    cfg: &VepoConfig,
    delta: &Delta,
    args: &Args,
) -> Result<Attempt> {
    ensure!(!args.command.is_empty(), "missing review command");
    let scratch = tempfile::tempdir()?;
    let directory = scratch.path().canonicalize()?;
    let record = directory.join("outcome.json");
    let mut argv = vec![
        "-IB".into(),
        "-c".into(),
        WATCHDOG.into(),
        record.display().to_string(),
        args.timeout_secs.to_string(),
    ];
    argv.extend_from_slice(&args.command);
    let result = run_private_checkout(
        store,
        root,
        delta,
        PrivateUse::Diagnostic,
        "python3",
        &argv,
        &diagnostic_opts(cfg),
    )?;
    let exec = result.exec;
    let outcome: Outcome = serde_json::from_slice(
        &fs::read(record).context("review watchdog did not complete (requires Python 3)")?,
    )?;
    // Hash the first Cargo-reported test binary before dropping the fresh
    // target. Never follow an arbitrary path from test output outside it.
    let test_executable_sha256 = detect_test_executable(&exec.stdout, &exec.stderr)
        .and_then(|path| fs::canonicalize(path).ok())
        .filter(|path| path.starts_with(directory.join("target")) && path.is_file())
        .and_then(|path| super::contract::sha256_file(&path).ok());
    Ok(Attempt {
        stdout: exec.stdout,
        stderr: exec.stderr,
        exit_code: exec.exit_code,
        duration_ms: exec.duration_ms as u64,
        mutated: result.inputs_changed.context("unobserved review inputs")?,
        missing_tool: outcome.missing_tool,
        timed_out: outcome.timed_out,
        oracle_sha256: outcome.oracle_sha256,
        test_executable_sha256,
        input_digest: result.input_digest,
    })
}

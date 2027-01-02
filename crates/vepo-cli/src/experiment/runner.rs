use crate::verify_engine::{parse_test_output, persist_bounded_log};
use serde_json::{json, Value};
use std::path::Path;
use vepo_core::{Delta, VepoConfig, VepoStore};
use vepo_project::{run_private_checkout, PrivateUse};

const MAX_STDOUT: usize = 4096;

// The private backend uses from_utf8_lossy. Even a literal replacement character
// is ambiguous, so never promote such text (or a prefix) to an expectation.
pub(super) fn exact_stdout(text: &str) -> Option<&str> {
    (text.len() <= MAX_STDOUT && !text.contains(char::REPLACEMENT_CHARACTER)).then_some(text)
}

pub(super) fn run(
    root: &Path,
    store: &VepoStore,
    cfg: &VepoConfig,
    delta: &Delta,
    command: &[String],
) -> Value {
    let Some((program, args)) = command.split_first() else {
        return json!({"outcome": "inconclusive", "reason": "empty command"});
    };
    let opts = crate::verify_engine::diagnostic_opts(cfg);
    let res = match run_private_checkout(
        store,
        root,
        delta,
        PrivateUse::Diagnostic,
        program,
        args,
        &opts,
    ) {
        Ok(res) => res,
        Err(err) => return json!({"outcome": "inconclusive", "reason": err.to_string()}),
    };
    classify(root, cfg, command, &res)
}

pub(crate) fn classify(
    root: &Path,
    cfg: &VepoConfig,
    command: &[String],
    res: &vepo_project::RunOutcome,
) -> Value {
    let exec = &res.exec;
    let code = exec.exit_code;
    let (id, ..) = persist_bounded_log(root, &exec.stdout, &exec.stderr, MAX_STDOUT);

    // The shared log writer is best-effort. Missing or partial logs cannot
    // support conclusions, even when the command itself completed normally.
    let complete = [
        ("stdout", exec.stdout.len()),
        ("stderr", exec.stderr.len()),
        ("combined", exec.stdout.len() + exec.stderr.len()),
    ]
    .iter()
    .all(|(stream, len)| {
        let path = root.join(".vepo/logs").join(format!("{id}.{stream}"));
        path.metadata()
            .is_ok_and(|meta| meta.is_file() && meta.len() == *len as u64)
    });
    let (outcome, reason) = match code {
        _ if !complete => ("inconclusive", Some("incomplete log")),
        _ if res.inputs_changed != Some(false) => {
            ("inconclusive", Some("input integrity unknown or changed"))
        }
        // A successful probe may itself return a compiler diagnostic.
        0 => ("pass", None),
        _ if parse_test_output(command, &exec.stdout, &exec.stderr, code)
            .setup_or_compile_error =>
        {
            ("inconclusive", Some("setup or compile error"))
        }
        // The readonly launcher can exit 1 before the check even starts.
        1 if !cfg.readonly_paths.is_empty()
            && exec.stderr.lines().any(|line| {
                ["unshare:", "mount:", "vepo: --readonly", "sandbox-exec:"]
                    .iter()
                    .any(|prefix| line.starts_with(prefix))
            }) =>
        {
            ("inconclusive", Some("readonly setup failed"))
        }
        1 => ("fail", None),
        _ => ("inconclusive", Some("unexpected exit code")),
    };
    json!({
        "outcome": outcome, "reason": reason,
        "exit_code": code, "log_id": complete.then_some(id),
        "input_digest": res.input_digest, "auxiliary_digest": res.auxiliary_digest,
        "stdout": exact_stdout(&exec.stdout), "duration_ms": exec.duration_ms,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn observation_is_exact_or_absent() {
        for text in ["", " \t\n", "\r\n", "🌍"] {
            assert_eq!(exact_stdout(text), Some(text));
        }
        assert!(exact_stdout(&"é".repeat(MAX_STDOUT / 2)).is_some());
        assert!(exact_stdout(&"é".repeat(MAX_STDOUT / 2 + 1)).is_none());
        assert!(exact_stdout("x�").is_none());
    }
}

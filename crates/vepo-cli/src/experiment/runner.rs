use crate::verify_engine::persist_bounded_log;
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
    _command: &[String],
    res: &vepo_project::RunOutcome,
) -> Value {
    let exec = &res.exec;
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
    let mut check = vepo_project::isolation::classify(cfg, res, complete);
    check["log_id"] = json!(complete.then_some(id));
    check["stdout"] = json!(exact_stdout(&exec.stdout));
    check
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

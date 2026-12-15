//! Drift check between `docs/INTERFACE_SPEC.md` and the `vepo` binary.
//!
//! Appendix A of the spec holds a table of CLI commands and flags, each marked
//! `implemented`, `partial` or `planned`. This test reads that table and runs
//! `vepo <command> --help` for every row:
//!
//! - `implemented` / `partial`: the command's `--help` must succeed and must list
//!   every flag in the row. A flag the spec says exists but the binary lacks fails.
//! - `planned`: if the row lists flags, the command's `--help` must NOT list them;
//!   if the row lists no flags, the command itself must not exist. Shipping a
//!   planned item without updating its status in the spec fails too.
//!
//! `--help` is handled by clap before any repository or store access, so the test
//! never touches a Git repository.

use std::path::{Path, PathBuf};
use std::process::Command;

const BEGIN: &str = "<!-- spec-surface:begin -->";
const END: &str = "<!-- spec-surface:end -->";

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Status {
    Implemented,
    Partial,
    Planned,
}

#[derive(Debug)]
struct Row {
    line: usize,
    command: Vec<String>,
    flags: Vec<String>,
    status: Status,
}

fn spec_path() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../docs/INTERFACE_SPEC.md")
}

/// Text between backticks in `cell`, in order.
fn backticked(cell: &str) -> Vec<String> {
    cell.split('`')
        .enumerate()
        .filter(|(i, _)| i % 2 == 1)
        .map(|(_, s)| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .collect()
}

fn parse_rows(spec: &str) -> Vec<Row> {
    let start = spec
        .find(BEGIN)
        .unwrap_or_else(|| panic!("`{BEGIN}` marker missing from INTERFACE_SPEC.md"));
    let end = spec
        .find(END)
        .unwrap_or_else(|| panic!("`{END}` marker missing from INTERFACE_SPEC.md"));
    assert!(start < end, "spec-surface markers out of order");
    // 1-based line number of the `BEGIN` marker line.
    let first_line = spec[..start].lines().count() + 1;

    let mut rows = Vec::new();
    for (offset, raw) in spec[start..end].lines().enumerate() {
        let line = raw.trim();
        if !line.starts_with('|') {
            continue;
        }
        let cells: Vec<&str> = line.trim_matches('|').split('|').collect();
        if cells.len() < 3 {
            continue;
        }
        let status_cell = cells[2].trim().to_ascii_lowercase();
        let status = match status_cell.as_str() {
            "implemented" => Status::Implemented,
            "partial" => Status::Partial,
            "planned" => Status::Planned,
            // Header and separator rows.
            "status" => continue,
            s if s.chars().all(|c| c == '-' || c == ':' || c == ' ') => continue,
            other => panic!(
                "INTERFACE_SPEC.md line {}: unknown status `{other}` (use implemented, partial or planned)",
                first_line + offset
            ),
        };
        let cmd_tokens = backticked(cells[0]);
        let cmd = cmd_tokens.first().unwrap_or_else(|| {
            panic!(
                "INTERFACE_SPEC.md line {}: command cell needs a backticked `vepo ...`",
                first_line + offset
            )
        });
        let mut words = cmd.split_whitespace();
        assert_eq!(
            words.next(),
            Some("vepo"),
            "INTERFACE_SPEC.md line {}: command must start with `vepo`",
            first_line + offset
        );
        let command: Vec<String> = words.map(str::to_string).collect();
        let flags: Vec<String> = backticked(cells[1])
            .into_iter()
            .filter(|f| f.starts_with('-'))
            .collect();
        rows.push(Row {
            line: first_line + offset,
            command,
            flags,
            status,
        });
    }
    rows
}

/// Whether `help` mentions `flag` as a whole token (so `--as` does not match `--assume`).
fn help_lists_flag(help: &str, flag: &str) -> bool {
    let is_word = |c: char| c.is_ascii_alphanumeric() || c == '-' || c == '_';
    let mut from = 0;
    while let Some(pos) = help[from..].find(flag) {
        let at = from + pos;
        let before_ok = help[..at].chars().next_back().is_none_or(|c| !is_word(c));
        let after_ok = help[at + flag.len()..]
            .chars()
            .next()
            .is_none_or(|c| !is_word(c));
        if before_ok && after_ok {
            return true;
        }
        from = at + flag.len();
    }
    false
}

/// `(succeeded, combined output)` of `vepo <command...> --help`.
fn help_for(command: &[String], cwd: &Path) -> (bool, String) {
    let out = Command::new(env!("CARGO_BIN_EXE_vepo"))
        .args(command)
        .arg("--help")
        .current_dir(cwd)
        .env("VEPO_EVENTS", "off")
        .output()
        .expect("failed to spawn vepo");
    let mut text = String::from_utf8_lossy(&out.stdout).into_owned();
    text.push_str(&String::from_utf8_lossy(&out.stderr));
    (out.status.success(), text)
}

#[test]
fn spec_surface_table_matches_binary_help() {
    let spec = std::fs::read_to_string(spec_path()).expect("read docs/INTERFACE_SPEC.md");
    let rows = parse_rows(&spec);
    assert!(
        rows.len() >= 40,
        "expected the Appendix A table to have many rows, parsed {}",
        rows.len()
    );
    let cwd = tempfile::tempdir().expect("tempdir");

    let mut failures = Vec::new();
    for row in &rows {
        let name = if row.command.is_empty() {
            "vepo".to_string()
        } else {
            format!("vepo {}", row.command.join(" "))
        };
        let (ok, help) = help_for(&row.command, cwd.path());
        match row.status {
            Status::Implemented | Status::Partial => {
                if !ok {
                    failures.push(format!(
                        "line {}: spec marks `{name}` {:?} but `{name} --help` failed",
                        row.line, row.status
                    ));
                    continue;
                }
                for flag in &row.flags {
                    if !help_lists_flag(&help, flag) {
                        failures.push(format!(
                            "line {}: spec marks `{name} {flag}` {:?} but `{name} --help` does not list `{flag}`",
                            row.line, row.status
                        ));
                    }
                }
            }
            Status::Planned => {
                if row.flags.is_empty() {
                    if ok {
                        failures.push(format!(
                            "line {}: spec marks command `{name}` planned but the binary has it; update its status",
                            row.line
                        ));
                    }
                } else if ok {
                    for flag in &row.flags {
                        if help_lists_flag(&help, flag) {
                            failures.push(format!(
                                "line {}: spec marks `{name} {flag}` planned but `{name} --help` lists it; update its status",
                                row.line
                            ));
                        }
                    }
                }
            }
        }
    }
    assert!(
        failures.is_empty(),
        "docs/INTERFACE_SPEC.md Appendix A has drifted from the binary:\n  {}",
        failures.join("\n  ")
    );
}

#[test]
fn help_lists_flag_matches_whole_tokens_only() {
    let help = "  --as <AS_REF>  Store\n  -t, --target <T>\n  --all-caches";
    assert!(help_lists_flag(help, "--as"));
    assert!(help_lists_flag(help, "-t"));
    assert!(help_lists_flag(help, "--target"));
    assert!(!help_lists_flag(help, "--all"));
    assert!(!help_lists_flag(help, "--assume"));
    assert!(!help_lists_flag(help, "-a"));
}

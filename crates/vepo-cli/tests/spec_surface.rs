//! Drift check between `docs/INTERFACE_SPEC.md` and the `vepo` binary.
//!
//! Appendix A of the spec holds a table of CLI commands and flags, each marked
//! `implemented`, `partial` or `planned`. This test reads that table and runs
//! `vepo <command> --help` for every row:
//!
//! - `implemented` / `partial`: the command's `--help` must succeed and its
//!   `Options:` section must declare every flag in the row (see `option_flags`;
//!   prose mentions do not count). A flag the spec says exists but the binary
//!   lacks fails.
//! - `planned`: if the row lists flags, the command's `--help` must NOT declare them;
//!   if the row lists no flags, the command itself must not exist. Shipping a
//!   planned item without updating its status in the spec fails too.
//!
//! `--help` is handled by clap before any repository or store access, so the test
//! never touches a Git repository.

use std::collections::BTreeSet;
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

/// The flags clap declares in the `Options:` section of `help`.
///
/// Only option lines count: lines in that section whose first non-space character is `-` and
/// that are indented by at most six spaces (clap indents descriptions in the long layout by ten).
/// The flag part of such a line ends at the first run of two spaces or at the end of the line,
/// so a flag mentioned in a description or in the command's about text never counts. Visible
/// aliases (`[alias: --yes]`, `[aliases: --a, --b]`) that clap appends to a description in the
/// section are declared flags too.
fn option_flags(help: &str) -> BTreeSet<String> {
    let mut flags = BTreeSet::new();
    let mut in_options = false;
    for line in help.lines() {
        if !line.starts_with(' ') && !line.is_empty() {
            // Section headers (`Options:`, `Arguments:`, `Usage: ...`) start at column 0.
            in_options = line.trim_end() == "Options:";
            continue;
        }
        if !in_options {
            continue;
        }
        let indent = line.len() - line.trim_start().len();
        let body = line.trim_start();
        if body.starts_with('-') && indent <= 6 {
            let spec = body.split("  ").next().unwrap_or("");
            for tok in spec.split_whitespace() {
                let tok = tok.trim_end_matches(',');
                if tok.starts_with('-') {
                    flags.insert(tok.split('=').next().unwrap_or(tok).to_string());
                }
            }
        }
        for marker in ["[alias: ", "[aliases: "] {
            if let Some(pos) = line.find(marker) {
                let list = line[pos + marker.len()..].split(']').next().unwrap_or("");
                for a in list.split(',') {
                    let a = a.trim();
                    if a.starts_with('-') {
                        flags.insert(a.to_string());
                    }
                }
            }
        }
    }
    flags
}

/// `(succeeded, stdout)` of `vepo <command...> --help`. Help is printed on stdout; stderr is
/// ignored so an error message that happens to mention a flag cannot satisfy the check.
fn help_for(command: &[String], cwd: &Path) -> (bool, String) {
    let out = Command::new(env!("CARGO_BIN_EXE_vepo"))
        .args(command)
        .arg("--help")
        .current_dir(cwd)
        .env("VEPO_EVENTS", "off")
        .output()
        .expect("failed to spawn vepo");
    (
        out.status.success(),
        String::from_utf8_lossy(&out.stdout).into_owned(),
    )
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
        let declared = option_flags(&help);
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
                    if !declared.contains(flag) {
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
                        if declared.contains(flag) {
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

/// Short layout: description on the option line.
const SHORT_HELP: &str =
    "Create a new named Delta anchored at current Git HEAD (or --base <ref|sha>)

Usage: vepo new [OPTIONS] <NAME>

Arguments:
  <NAME>  Name; see also --from

Options:
  -a, --author <AUTHOR>  [default: user]
  -C, --repo <REPO>      Repository root (like -q in other tools)
      --force            Replace an existing ref (unlike --reuse)
      --as <AS_REF>      Store under this ref
      --all-caches       Remove every cache
  -h, --help             Print help
";

/// Long layout: description on the following, deeper-indented lines.
const LONG_HELP: &str = "Land a Delta

Usage: vepo land [OPTIONS] <TARGET>

Options:
  -m, --message <MESSAGE>
          Commit message; a mention of --no-verify here is prose
      --include-new
          Also commit new files [alias: --yes]
      --json
          Emit JSON
  -h, --help
          Print help
";

#[test]
fn option_flags_counts_option_lines_only() {
    let f = option_flags(SHORT_HELP);
    for flag in [
        "-a",
        "--author",
        "-C",
        "--repo",
        "--force",
        "--as",
        "--all-caches",
        "-h",
        "--help",
    ] {
        assert!(f.contains(flag), "{flag} should be declared: {f:?}");
    }
    // Mentioned only in the about text, the Arguments section or a description.
    for prose in ["--base", "--from", "-q", "--reuse"] {
        assert!(
            !f.contains(prose),
            "{prose} is prose, not a declared flag: {f:?}"
        );
    }
    // Whole tokens only.
    assert!(!f.contains("--all"));
    assert!(!f.contains("--assume"));

    let g = option_flags(LONG_HELP);
    for flag in ["-m", "--message", "--include-new", "--yes", "--json"] {
        assert!(g.contains(flag), "{flag} should be declared: {g:?}");
    }
    assert!(
        !g.contains("--no-verify"),
        "prose in a long description: {g:?}"
    );
}

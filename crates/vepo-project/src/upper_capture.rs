//! Reading back the overlay upper directory of a run that happened on another machine (a remote
//! host over SSH, or a Linux VM), shared by the projectors that do so.
//!
//! The commands themselves are passed in by the projector, so the decisions here — what counts as
//! a failed capture, and how a listing is parsed — are tested without a VM or a remote host.

use crate::{ProjectError, RawWrite, RawWriteSet};
use std::io;
use std::process::Output;

/// The command that lists the regular files under `upper`, as an argument vector: those with the
/// owner-execute bit when `executable`, the others when not.
///
/// Only POSIX `find` primaries plus `-print0` are used, so GNU, BusyBox and BSD `find` all accept
/// it (`-printf` is GNU-only). Records are NUL-terminated so that a path may contain a newline.
/// No argument needs quoting beyond what [`find_command_line`] applies, so the vector can also
/// be handed to `limactl shell` as it is.
pub(crate) fn find_argv(upper: &str, executable: bool) -> Vec<String> {
    let mut argv = vec!["find", upper, "-type", "f"];
    if !executable {
        argv.push("!");
    }
    argv.extend(["-perm", "-100", "-print0"]);
    argv.into_iter().map(str::to_string).collect()
}

/// [`find_argv`] as one shell command line, for `ssh <host> <command>`.
pub(crate) fn find_command_line(upper: &str, executable: bool) -> String {
    find_argv(upper, executable)
        .iter()
        .map(|arg| crate::linux_overlay::shell_escape(arg))
        .collect::<Vec<_>>()
        .join(" ")
}

/// Parses the output of [`find_argv`] into paths relative to `upper`. Anything that is not a
/// complete record under `upper` is an error: a listing that was cut short must not be mistaken
/// for a shorter list of writes.
pub(crate) fn parse_listing(upper: &str, stdout: &[u8]) -> Result<Vec<String>, String> {
    let Some(records) = stdout.strip_suffix(b"\0") else {
        return if stdout.is_empty() {
            Ok(Vec::new())
        } else {
            Err("listing is truncated (last record has no terminator)".to_string())
        };
    };
    let prefix = format!("{}/", upper.trim_end_matches('/'));
    records
        .split(|b| *b == 0)
        .map(|record| {
            let shown = String::from_utf8_lossy(record);
            let record =
                std::str::from_utf8(record).map_err(|_| format!("path is not UTF-8: `{shown}`"))?;
            match record.strip_prefix(&prefix) {
                Some(rel) if !rel.is_empty() => Ok(rel.to_string()),
                _ => Err(format!(
                    "listing record `{shown}` is not a file under `{upper}`"
                )),
            }
        })
        .collect()
}

fn failure(what: &str, out: &Output) -> String {
    let stderr = String::from_utf8_lossy(&out.stderr);
    let stderr = stderr.trim();
    let status = match out.status.code() {
        Some(code) => format!("exit code {code}"),
        None => "killed by a signal".to_string(),
    };
    if stderr.is_empty() {
        format!("{what} failed ({status})")
    } else {
        format!("{what} failed ({status}): {stderr}")
    }
}

/// Captures every regular file under the directory `upper` on `location`. `list(executable)`
/// runs [`find_argv`]`(upper, executable)` there and `read` fetches one listed file's bytes,
/// given its path relative to `upper`.
///
/// Either every listed file is returned or the capture is an error. A listing that failed, or a
/// file that could not be read, never becomes an empty or partial write set: the caller would
/// record the run as having written less than it did.
pub(crate) fn capture_upper(
    location: &str,
    upper: &str,
    mut list: impl FnMut(bool) -> io::Result<Output>,
    mut read: impl FnMut(&str) -> io::Result<Output>,
) -> Result<RawWriteSet, ProjectError> {
    let backend = |detail: String| {
        ProjectError::Backend(format!(
            "could not capture the run's writes from {location}: {detail}"
        ))
    };
    let mut writes: Vec<RawWrite> = Vec::new();
    for executable in [false, true] {
        let what = if executable {
            "listing written executable files"
        } else {
            "listing written files"
        };
        let listed = list(executable).map_err(|e| backend(format!("{what} failed: {e}")))?;
        if !listed.status.success() {
            return Err(backend(failure(what, &listed)));
        }
        for path in parse_listing(upper, &listed.stdout).map_err(backend)? {
            if writes.iter().any(|w| w.path == path) {
                return Err(backend(format!(
                    "`{path}` is listed both as executable and as not executable"
                )));
            }
            let what = format!("reading written file `{path}`");
            let content = read(&path).map_err(|e| backend(format!("{what} failed: {e}")))?;
            if !content.status.success() {
                return Err(backend(failure(&what, &content)));
            }
            writes.push(RawWrite {
                path,
                content: Some(content.stdout),
                executable,
                symlink_target: None,
            });
        }
    }
    writes.sort_by(|a, b| a.path.cmp(&b.path));
    Ok(RawWriteSet {
        writes,
        ignored_artifacts: Vec::new(),
    })
}

#[cfg(all(test, unix))]
mod tests {
    use super::*;
    use std::os::unix::process::ExitStatusExt;
    use std::process::ExitStatus;

    fn output(code: i32, stdout: &[u8], stderr: &str) -> io::Result<Output> {
        Ok(Output {
            // A wait status: the exit code is in the high byte.
            status: ExitStatus::from_raw(code << 8),
            stdout: stdout.to_vec(),
            stderr: stderr.as_bytes().to_vec(),
        })
    }

    const UPPER: &str = "/tmp/vepo-x/upper";

    #[test]
    fn find_commands_use_only_portable_primaries() {
        assert_eq!(
            find_argv(UPPER, true).join(" "),
            "find /tmp/vepo-x/upper -type f -perm -100 -print0"
        );
        assert_eq!(
            find_argv(UPPER, false).join(" "),
            "find /tmp/vepo-x/upper -type f ! -perm -100 -print0"
        );
        assert_eq!(
            find_command_line("/tmp/it's here/upper", false),
            r#"'find' '/tmp/it'\''s here/upper' '-type' 'f' '!' '-perm' '-100' '-print0'"#
        );
    }

    #[test]
    fn parse_listing_reads_unusual_paths() {
        assert_eq!(parse_listing(UPPER, b""), Ok(Vec::new()));
        let listed = parse_listing(
            UPPER,
            b"/tmp/vepo-x/upper/src/a b.rs\0/tmp/vepo-x/upper/odd\nname/x\0",
        )
        .unwrap();
        assert_eq!(listed, ["src/a b.rs", "odd\nname/x"]);
    }

    #[test]
    fn parse_listing_rejects_truncated_and_malformed_output() {
        for bad in [
            &b"/tmp/vepo-x/upper/a\0/tmp/vepo-x/upper/b"[..],
            b"/tmp/vepo-x/upper/a\0\0",
            b"a.txt\0",
            b"/tmp/vepo-x/upper-other/a\0",
            b"/tmp/vepo-x/upper/\0",
            b"/tmp/vepo-x/upper\0",
            b"/tmp/vepo-x/upper/\xff\0",
        ] {
            assert!(
                parse_listing(UPPER, bad).is_err(),
                "{:?}",
                String::from_utf8_lossy(bad)
            );
        }
    }

    #[test]
    fn capture_returns_every_listed_file_with_its_exec_bit() {
        let set = capture_upper(
            "test-host",
            UPPER,
            |executable| match executable {
                true => output(0, b"/tmp/vepo-x/upper/run.sh\0", ""),
                false => output(0, b"/tmp/vepo-x/upper/a.txt\0", ""),
            },
            |path| output(0, format!("content of {path}").as_bytes(), ""),
        )
        .unwrap();
        let got: Vec<(&str, &[u8], bool)> = set
            .writes
            .iter()
            .map(|w| (w.path.as_str(), w.content.as_deref().unwrap(), w.executable))
            .collect();
        assert_eq!(
            got,
            [
                ("a.txt", &b"content of a.txt"[..], false),
                ("run.sh", &b"content of run.sh"[..], true)
            ]
        );

        // A run that wrote nothing is still an empty success.
        let none = capture_upper(
            "test-host",
            UPPER,
            |_| output(0, b"", ""),
            |_| unreachable!(),
        )
        .unwrap();
        assert!(none.writes.is_empty());
    }

    #[test]
    fn failed_listing_is_an_error_not_an_empty_write_set() {
        // Either of the two listings failing fails the capture.
        for failing in [false, true] {
            let err = capture_upper(
                "test-host",
                UPPER,
                |executable| match executable == failing {
                    true => output(
                        255,
                        b"",
                        "ssh: connect to host test-host: Connection refused",
                    ),
                    false => output(0, b"", ""),
                },
                |_| unreachable!("nothing was listed"),
            )
            .unwrap_err()
            .to_string();
            assert!(err.contains("test-host"), "{err}");
            assert!(err.contains("exit code 255"), "{err}");
            assert!(err.contains("Connection refused"), "{err}");
        }

        // A `find` that does not know a primary exits non-zero: an error, not "no writes".
        let err = capture_upper(
            "test-host",
            UPPER,
            |_| output(1, b"", "find: unrecognized: -print0"),
            |_| unreachable!("nothing was listed"),
        )
        .unwrap_err()
        .to_string();
        assert!(err.contains("unrecognized: -print0"), "{err}");

        let err = capture_upper(
            "test-host",
            UPPER,
            |_| Err(io::Error::new(io::ErrorKind::NotFound, "no ssh")),
            |_| unreachable!("nothing was listed"),
        )
        .unwrap_err()
        .to_string();
        assert!(err.contains("no ssh"), "{err}");

        // A listing cut off mid-record.
        let err = capture_upper(
            "test-host",
            UPPER,
            |_| output(0, b"/tmp/vepo-x/upper/a.txt\0/tmp/vepo-x/up", ""),
            |_| output(0, b"ok", ""),
        )
        .unwrap_err()
        .to_string();
        assert!(err.contains("truncated"), "{err}");
    }

    #[test]
    fn unreadable_file_fails_the_capture_instead_of_being_dropped() {
        let err = capture_upper(
            "test-host",
            UPPER,
            |executable| match executable {
                true => output(0, b"", ""),
                false => output(
                    0,
                    b"/tmp/vepo-x/upper/a.txt\0/tmp/vepo-x/upper/secret.txt\0",
                    "",
                ),
            },
            |path| match path {
                "secret.txt" => output(1, b"", "cat: secret.txt: Permission denied"),
                _ => output(0, b"ok", ""),
            },
        )
        .unwrap_err()
        .to_string();
        assert!(err.contains("`secret.txt`"), "{err}");
        assert!(err.contains("Permission denied"), "{err}");
    }

    /// The real commands against this machine's `find` (BSD on macOS, GNU or BusyBox on Linux),
    /// both as the `ssh` command line and as the `limactl shell` argument vector.
    #[test]
    fn capture_with_the_local_find_and_cat() {
        use std::os::unix::fs::PermissionsExt;
        use std::process::Command;
        let tmp = tempfile::TempDir::new().unwrap();
        let upper_path = tmp.path().join("up per");
        let upper = upper_path.to_str().unwrap();
        let files: [(&str, u32); 5] = [
            ("plain.txt", 0o644),
            ("with space.txt", 0o600),
            ("bin/run me.sh", 0o755),
            ("deep/er/new\nline.txt", 0o644),
            ("deep/er/tool", 0o700),
        ];
        for (rel, mode) in files {
            let path = upper_path.join(rel);
            std::fs::create_dir_all(path.parent().unwrap()).unwrap();
            std::fs::write(&path, format!("content of {rel}")).unwrap();
            std::fs::set_permissions(&path, std::fs::Permissions::from_mode(mode)).unwrap();
        }
        std::os::unix::fs::symlink("plain.txt", upper_path.join("link")).unwrap();
        let mut want: Vec<(String, String, bool)> = files
            .iter()
            .map(|(rel, mode)| {
                (
                    rel.to_string(),
                    format!("content of {rel}"),
                    mode & 0o100 != 0,
                )
            })
            .collect();
        want.sort();

        let read = |rel: &str| Command::new("cat").arg(upper_path.join(rel)).output();
        let via_shell = |executable: bool| {
            Command::new("sh")
                .args(["-c", &find_command_line(upper, executable)])
                .output()
        };
        let via_argv = |executable: bool| {
            let argv = find_argv(upper, executable);
            Command::new(&argv[0]).args(&argv[1..]).output()
        };
        let lists: [&dyn Fn(bool) -> io::Result<Output>; 2] = [&via_shell, &via_argv];
        for list in lists {
            let set = capture_upper("this machine", upper, list, read).unwrap();
            let got: Vec<(String, String, bool)> = set
                .writes
                .into_iter()
                .map(|w| {
                    let content = String::from_utf8(w.content.unwrap()).unwrap();
                    (w.path, content, w.executable)
                })
                .collect();
            assert_eq!(got, want);
        }

        // A directory that is not there fails the capture.
        let missing = format!("{upper}/absent");
        let err = capture_upper(
            "this machine",
            &missing,
            |executable| {
                Command::new("sh")
                    .args(["-c", &find_command_line(&missing, executable)])
                    .output()
            },
            read,
        )
        .unwrap_err();
        assert!(
            err.to_string().contains("listing written files failed"),
            "{err}"
        );
    }
}

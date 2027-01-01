# Implementation review

Static review of the anonymous candidates against the plan and baseline scripts. Neither candidate was executed.

| Candidate | Verdict as submitted | Changed lines |
| --- | --- | ---: |
| X | Reject | 65 |
| Y | Reject | 68 |

## Shared finding

Both selectors escape non-printable filename characters with `repr`, which keeps filenames inside their selector records. Both shell scripts then render each `WHY` record with `echo` (X line 112, Y line 132). With Bash's `xpg_echo` enabled, including when invoked with `bash -O xpg_echo`, `echo` interprets backslash escapes in its arguments. A newline in a crate filename becomes an escaped newline in the selector record and a physical newline in the displayed reason. A filename containing literal backslash escapes can also create a second line or suppress the expected line ending. The extra displayed lines cannot change the already parsed crate lists, but the output violates the one-line requirement.

## Candidate findings

- X reads both Git outputs directly in Python, where NUL splitting, byte-level deduplication, and filesystem decoding preserve path identity. Its subprocess status handling stops selection before metadata or the checks if path collection fails. Forced selection skips path reads, and the explicit override preserves the baseline order, duplicate count, and blank-line treatment. The original dependency traversal, exit summary, and test passthrough remain intact.
- Y transports NUL-delimited paths through a pipe. The producer returns Git and metadata failures explicitly, and the outer assignment observes them through `pipefail`. The metadata separator is unambiguous for valid Git paths and valid JSON. The override retains order and duplicates. Y carries the override through a Bash read loop even when `CHECK_ALL` already determines the result, and retains whitespace-only override entries during selection, where they cannot trigger any crate. The original dependency traversal, exit summary, and test passthrough remain intact.
- Both copies of `check.sh` are executable. Both avoid temporary files and keep Git-generated paths and Cargo metadata out of the environment. Current base probing and whole-workspace fallback are preserved.

## Recommendation

Render reasons with `printf 'check: %s\n' "${line#WHY=}"`. Add a preservation case with `xpg_echo` enabled to verify that a changed crate filename containing a newline produces one displayed reason and the expected crate lists. X is the smaller fallback if a repair is needed outside scoring, and its direct subprocess calls avoid Y's additional framing protocol. Any repaired candidate still needs the plan's held and preservation checks.

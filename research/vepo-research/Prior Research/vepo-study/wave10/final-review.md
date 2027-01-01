# Final patch review

**Verdict: Approve.** Static comparison of `final/` against `base/` found no blocking defects against `PLAN.md`. This review did not run the scripts, builds, or tests.

Git emits NUL-delimited path bytes for both tracked and untracked discovery. The selector deduplicates complete byte strings before filesystem decoding, keeps the explicit override newline-delimited, and skips collection for forced checks. Each discovery subprocess must succeed before Cargo metadata or any check step runs. The existing base fallback, dependency closure, timing summary and test argument passthrough remain intact.

Filename rendering escapes control characters and undecodable bytes before constructing the selector records. Bash prints reason text with a literal format string, so `xpg_echo` cannot turn the escapes back into newlines. The patch uses Bash 3.2 syntax, Python standard-library calls available with the baseline's Python syntax, and no new Rust dependencies. Both script modes are unchanged. The Rust regression test uses a disposable repository, explicit Git identity, a local path dependency and offline Cargo metadata. Linux adds a raw invalid-byte filename, while other Unix targets exercise carriage return, tab and newline in paths.

Two minor observations:

- `scripts/check.sh:103–109` now prints the base and path count after successful selector completion. The baseline printed that line before Cargo metadata, so it was visible on a metadata failure. The exit status and failure timing summary are preserved.
- `crates/vepo-cli/tests/check_script.rs:2–3,124–151` gates the test itself on Unix but leaves its fixture helpers and `std::fs` import ungated. A non-Unix test build could warn about unused items. The fixture is correctly covered on the required Unix targets.

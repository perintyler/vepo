#!/usr/bin/env python3
"""Offline black-box checks for the changed-path selection scripts."""

import errno
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


PACKAGES = {
    "core-unit": ("core", []),
    "facade": ("facade", ["core-unit"]),
    "vepo-cli": ("cli", ["facade"]),
    "other": ("other", []),
}
CORE = ("core-unit",)
DEPENDENTS = ("core-unit", "facade", "vepo-cli")
ALL = tuple(sorted(PACKAGES))
GIT = shutil.which("git")
BASH = shutil.which("bash")


class CaseFailure(Exception):
    pass


def require(condition, message):
    if not condition:
        raise CaseFailure(message)


class Workspace:
    def __init__(self, parent, source):
        self.root = parent / "repo"
        self.root.mkdir()
        shutil.copytree(source / "scripts", self.root / "scripts")
        self.env = {
            name: value
            for name, value in os.environ.items()
            if not name.startswith(("CHECK_", "VEPO_", "GIT_", "CARGO_"))
            and name != "BASH_ENV"
        }
        self.env.update(
            CHECK_DRY_RUN="1",
            CARGO_NET_OFFLINE="true",
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="Fixture",
            GIT_AUTHOR_EMAIL="fixture@example.invalid",
            GIT_COMMITTER_NAME="Fixture",
            GIT_COMMITTER_EMAIL="fixture@example.invalid",
        )
        self.git("init", "-q", "--template=")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.write(".gitignore", "ignored/\n")
        self.write("README.md")
        for directory, _ in PACKAGES.values():
            self.write(f"crates/{directory}/src/lib.rs")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture base")
        self.base = self.git("rev-parse", "HEAD")

        mocks = parent / "bin"
        mocks.mkdir()
        self.metadata_log = parent / "cargo.log"
        metadata = parent / "metadata.json"
        metadata.write_text(
            json.dumps(
                {
                    "packages": [
                        {
                            "name": name,
                            "manifest_path": str(
                                self.root / "crates" / directory / "Cargo.toml"
                            ),
                            "dependencies": [{"name": dep} for dep in dependencies],
                        }
                        for name, (directory, dependencies) in PACKAGES.items()
                    ]
                }
            )
        )
        self.env.update(
            PATH=f"{mocks}{os.pathsep}{self.env['PATH']}",
            FIXTURE_GIT=GIT,
            FIXTURE_METADATA=str(metadata),
            FIXTURE_CARGO_LOG=str(self.metadata_log),
        )
        cargo = mocks / "cargo"
        cargo.write_text(
            '#!/bin/sh\nprintf "%s\\n" "$*" >> "$FIXTURE_CARGO_LOG"\n'
            '[ "$1" = metadata ] || exit 99\ncat "$FIXTURE_METADATA"\n'
        )
        cargo.chmod(0o755)
        git = mocks / "git"
        git.write_text(
            '#!/bin/sh\n'
            'for arg do\n'
            '  if [ "$arg" = "${FIXTURE_FAIL_GIT:-}" ]; then\n'
            '    printf "fixture git failure: %s\\n" "$arg" >&2\n'
            '    exit "$FIXTURE_GIT_STATUS"\n'
            '  fi\n'
            'done\n'
            'exec "$FIXTURE_GIT" "$@"\n'
        )
        git.chmod(0o755)
        self.result = None

    def git(self, *args):
        return subprocess.run(
            [GIT, *args],
            cwd=self.root,
            env=self.env,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ).stdout.decode("ascii").strip()

    def write(self, relative, contents="fixture\n"):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents)

    def run(self, *args, **env):
        self.result = subprocess.run(
            [BASH, "scripts/check.sh", *args],
            cwd=self.root,
            env=self.env | env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=45,
        )
        return self.result

    def expect(self, clippy=(), tests=(), count=None, base=None):
        result = self.result
        require(result.returncode == 0, f"unexpected exit {result.returncode}")
        lines = result.stdout.split(b"\n")
        expected_clippy = " ".join(clippy) or "(none)"
        expected_tests = " ".join(tests) or "(none)"
        require(
            [line for line in lines if line.startswith(b"check: clippy crates:")]
            == [f"check: clippy crates: {expected_clippy}".encode()],
            f"expected clippy crates {expected_clippy}",
        )
        require(
            [line for line in lines if line.startswith(b"check: test crates:")]
            == [f"check: test crates:   {expected_tests}".encode()],
            f"expected test crates {expected_tests}",
        )
        if count is not None:
            matching = [
                line for line in lines if line.startswith(b"check: base ")
                and line.endswith(f", {count} changed path(s)".encode())
            ]
            require(len(matching) == 1, f"expected {count} changed path(s)")
            if base is not None:
                require(
                    matching[0].startswith(f"check: base {base}, ".encode()),
                    f"expected base {base}",
                )
        expected_steps = [b"would run: cargo fmt --all -- --check"]
        if clippy:
            pkgs = " ".join(f"-p {name}" for name in clippy)
            expected_steps.append(
                f"would run: cargo clippy {pkgs} --all-targets -- -D warnings".encode()
            )
        if tests:
            pkgs = " ".join(f"-p {name}" for name in tests)
            expected_steps.append(f"would run: cargo test {pkgs}".encode())
        commands = [line for line in lines if line.startswith(b"would run: ")]
        require(
            len(commands) == len(expected_steps)
            and all(
                line == expected or (
                    expected.startswith(b"would run: cargo test ")
                    and line.startswith(expected + b" -- ")
                )
                for line, expected in zip(commands, expected_steps)
            ),
            "unexpected dry-run command sequence",
        )
        require(b"== check summary ==" in lines, "missing check summary")
        require(
            any(line.startswith(b"check passed in ") for line in lines),
            "missing success summary",
        )
        require(
            self.metadata_log.read_text().splitlines() == ["metadata --format-version 1 --no-deps"],
            "dry run should execute only cargo metadata",
        )

    def reason(self, *fragments):
        lines = self.result.stdout.split(b"\n")
        require(
            any(
                line.startswith(b"check: ")
                and all(fragment in line for fragment in fragments)
                for line in lines
            ),
            f"expected one reason line containing {fragments!r}",
        )


def executable(work):
    mode = (work.root / "scripts/check.sh").stat().st_mode
    require(mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH), "check.sh is not executable")


def clean_and_ignored(work):
    work.write("ignored/crates/core/src/noise.rs")
    work.run()
    work.expect(count=0, base=work.base)


def tracked_modes(work):
    work.write("crates/core/src/committed.rs")
    work.git("add", "crates/core/src/committed.rs")
    work.git("commit", "-qm", "committed edit")
    work.write("crates/facade/src/staged.rs")
    work.git("add", "crates/facade/src/staged.rs")
    work.write("crates/other/src/lib.rs", "unstaged edit\n")
    (work.root / "crates/cli/src/lib.rs").unlink()
    work.run(CHECK_BASE=work.base)
    work.expect(ALL, ALL, count=4, base=work.base)
    work.reason(b"core/src/committed.rs", b" -> core-unit")
    work.reason(b"facade/src/staged.rs", b" -> facade")
    work.reason(b"other/src/lib.rs", b" -> other")
    work.reason(b"cli/src/lib.rs", b" -> vepo-cli")


def untracked_controls(work):
    work.write("crates/core/src/start\nTEST=other\rCLIPPY=vepo-cli\x1b\x08\tend.rs")
    work.run()
    work.expect(CORE, DEPENDENTS, count=1)
    work.reason(b"crates/core/src/start", b"end.rs", b" -> core-unit")
    require(
        not any(byte in work.result.stdout for byte in (b"\r", b"\x1b", b"\x08", b"\t")),
        "a filename control character escaped into output",
    )
    require(
        not any(line.startswith((b"TEST=", b"CLIPPY=")) for line in work.result.stdout.split(b"\n")),
        "a filename fragment appeared as a selector record",
    )


def tracked_controls(work):
    path = "crates/core/src/tracked\nlast.rs"
    work.write(path)
    work.git("add", "--", path)
    work.git("commit", "-qm", "tracked peculiar path")
    base = work.git("rev-parse", "HEAD")
    work.write(path, "working tree update\n")
    work.run(CHECK_BASE=base)
    work.expect(CORE, DEPENDENTS, count=1)
    work.reason(b"core/src/tracked", b"last.rs", b" -> core-unit")


def invalid_utf8(work):
    # Keep the invalid byte in the file name so Git must carry it on stdout.
    path = os.fsencode(work.root / "crates/core/src") + b"/preamble-\xff-ending.rs"
    try:
        with open(path, "wb") as handle:
            handle.write(b"fixture\n")
    except OSError as error:
        # Some macOS filesystems reject invalid UTF-8 names at creation.
        if error.errno in (errno.EINVAL, errno.EILSEQ):
            return {"skip": f"filesystem rejected invalid UTF-8 path ({error.errno})"}
        raise
    work.run()
    work.expect(CORE, DEPENDENTS, count=1)
    work.reason(b"preamble-", b"-ending.rs", b" -> core-unit")


def git_invalid_utf8(work):
    # A PATH wrapper makes this case portable on filesystems that reject raw bytes.
    mock = Path(work.env["PATH"].split(os.pathsep)[0]) / "git"
    original = mock.read_text()
    mock.write_text(
        '#!/bin/sh\n'
        'for arg do\n'
        '  if [ "$arg" = ls-files ]; then\n'
        "    printf 'crates/core/src/raw-\\377-tail.rs\\000'\n"
        '    exit 0\n'
        '  fi\n'
        'done\n'
        + original.removeprefix("#!/bin/sh\n")
    )
    work.run()
    work.expect(CORE, DEPENDENTS, count=1)
    work.reason(b"raw-", b"-tail.rs", b" -> core-unit")


def no_phantom_paths(work):
    work.write("docs/preamble\nCargo.toml")
    work.write("docs/preamble\ncrates/core/src/fake.rs")
    work.write("\n")
    work.run()
    work.expect(count=3)


def unknown_crate_reason(work):
    work.write("crates/unknown/source\nCLIPPY=other\r\x1bending.rs")
    work.run()
    work.expect(ALL, ALL, count=1)
    work.reason(b"crates/unknown/source", b"ending.rs", b"unknown crate directory")
    require(not any(byte in work.result.stdout for byte in (b"\r", b"\x1b")), "unsafe reason")


def global_trigger_reason(work):
    work.write(".github/workflows/build\nTEST=other\rending.yml")
    work.run()
    work.expect(ALL, ALL, count=1)
    work.reason(b".github/workflows/build", b"ending.yml", b"all crates")
    require(b"\r" not in work.result.stdout, "unsafe reason")


def deduplicate(work):
    path = "crates/core/src/lib.rs"
    work.git("rm", "--cached", "-q", path)
    work.run()
    work.expect(CORE, DEPENDENTS, count=1)
    require(work.result.stdout.count(b" -> core-unit") == 1, "duplicate path reason")


def cross_crate_rename(work):
    work.git("mv", "crates/core/src/lib.rs", "crates/other/src/moved.rs")
    work.run()
    work.expect(("core-unit", "other"), ALL, count=2)
    work.reason(b"crates/core/src/lib.rs", b" -> core-unit")
    work.reason(b"crates/other/src/moved.rs", b" -> other")


def explicit_override(work):
    work.write("Cargo.toml")
    work.run(
        "target_test",
        "--exact",
        CHECK_CHANGED_FILES="crates/core/src/lib.rs\ndocs/readme.md\n",
        CHECK_BASE="invalid-fixture-revision",
        FIXTURE_FAIL_GIT="diff",
        FIXTURE_GIT_STATUS="41",
    )
    work.expect(CORE, DEPENDENTS, count=2, base="(CHECK_CHANGED_FILES)")
    require(
        b"would run: cargo test -p core-unit -p facade -p vepo-cli -- target_test --exact\n"
        in work.result.stdout,
        "cargo test passthrough is missing",
    )


def all_override(work):
    work.run(
        CHECK_ALL="1",
        CHECK_BASE="invalid-fixture-revision",
        FIXTURE_FAIL_GIT="diff",
        FIXTURE_GIT_STATUS="41",
    )
    work.expect(ALL, ALL)


def all_with_explicit_override(work):
    work.run(CHECK_ALL="1", CHECK_CHANGED_FILES="docs/readme.md")
    work.expect(ALL, ALL)


def explicit_base_over_slot_base(work):
    work.write("crates/core/src/lib.rs", "committed edit\n")
    work.git("commit", "-qam", "committed edit")
    head = work.git("rev-parse", "HEAD")
    work.run(CHECK_BASE=head, VEPO_BASE_OID=work.base)
    work.expect(count=0, base=head)


def slot_base_over_main(work):
    work.write("crates/core/src/lib.rs", "committed edit\n")
    work.git("commit", "-qam", "committed edit")
    work.run(VEPO_BASE_OID=work.base)
    work.expect(CORE, DEPENDENTS, count=1, base=work.base)


def origin_base_over_main(work):
    work.git("update-ref", "refs/remotes/origin/main", work.base)
    work.write("crates/core/src/lib.rs", "committed edit\n")
    work.git("commit", "-qam", "committed edit")
    work.run()
    work.expect(CORE, DEPENDENTS, count=1, base=work.base)


def main_uses_merge_base(work):
    work.git("checkout", "-qb", "feature")
    work.write("crates/core/src/lib.rs", "feature edit\n")
    work.git("commit", "-qam", "feature edit")
    work.git("checkout", "-q", "main")
    work.write("crates/other/src/lib.rs", "main edit\n")
    work.git("commit", "-qam", "main edit")
    work.git("checkout", "-q", "feature")
    work.run()
    work.expect(CORE, DEPENDENTS, count=1, base=work.base)


def missing_base(work):
    work.git("branch", "-m", "feature")
    work.run()
    work.expect(ALL, ALL)
    require(b"cannot determine a base revision" in work.result.stdout, "missing fallback reason")


def invalid_explicit_base(work):
    work.run(CHECK_BASE="invalid-fixture-revision")
    work.expect(ALL, ALL)
    require(b"cannot determine a base revision" in work.result.stdout, "missing fallback reason")


def cli_script_mapping(work):
    work.write("scripts/vepo-wt")
    work.write("scripts/vepo-codex")
    work.run()
    work.expect(("vepo-cli",), ("vepo-cli",), count=2)
    work.reason(b"scripts/vepo-wt", b"vepo-cli")
    work.reason(b"scripts/vepo-codex", b"vepo-cli")


def git_failure(work, command, code):
    work.write("crates/core/src/lib.rs", "tracked change\n")
    work.write("crates/other/src/untracked.rs")
    result = work.run(FIXTURE_FAIL_GIT=command, FIXTURE_GIT_STATUS=str(code))
    require(result.returncode == code, f"expected Git exit {code}, got {result.returncode}")
    require(not work.metadata_log.exists(), "Cargo ran after failed Git command")
    require(b"would run:" not in result.stdout, "a check ran after failed Git command")
    require(
        f"check FAILED (exit {code})".encode() in result.stdout,
        "failure summary missing the Git status",
    )


def diff_failure(work):
    git_failure(work, "diff", 43)


def untracked_failure(work):
    git_failure(work, "ls-files", 47)


def many_paths(work):
    # Aggregate size exceeds an exec environment on macOS. A per-variable limit
    # on Linux is lower. Set a crate change alongside the large docs-only list.
    long_name = "a" * 208
    path_count = 5500
    for index in range(path_count):
        work.write(f"docs/{index:04d}-{long_name}.txt")
    work.write("crates/core/src/selected.rs")
    work.run()
    work.expect(CORE, DEPENDENTS, count=path_count + 1)


CASES = (
    executable,
    clean_and_ignored,
    tracked_modes,
    untracked_controls,
    tracked_controls,
    invalid_utf8,
    git_invalid_utf8,
    no_phantom_paths,
    unknown_crate_reason,
    global_trigger_reason,
    deduplicate,
    cross_crate_rename,
    explicit_override,
    all_override,
    all_with_explicit_override,
    explicit_base_over_slot_base,
    slot_base_over_main,
    origin_base_over_main,
    main_uses_merge_base,
    missing_base,
    invalid_explicit_base,
    cli_script_mapping,
    diff_failure,
    untracked_failure,
    many_paths,
)


def main():
    source = Path(sys.argv[1]).resolve()
    if not GIT or not BASH:
        raise SystemExit("the harness requires Git and Bash")
    for path in ("scripts/check.sh", "scripts/check-select.py"):
        if not (source / path).is_file():
            raise SystemExit(f"missing source file: {source / path}")

    for case in CASES:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as temporary:
            workspace = Workspace(Path(temporary), source)
            record = {"case": case.__name__}
            try:
                details = case(workspace)
                record["status"] = "skip" if details else "pass"
                record.update(details or {})
            except (CaseFailure, subprocess.TimeoutExpired) as error:
                record.update(status="fail", error=str(error))
                if workspace.result:
                    for stream in ("stdout", "stderr"):
                        data = getattr(workspace.result, stream)
                        record[stream] = data[:4000].decode("utf-8", errors="backslashreplace")
            print(json.dumps(record), flush=True)


if __name__ == "__main__":
    main()

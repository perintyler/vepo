"""Historical control from the original independent B,A,B,A driver, isolated here."""

from pathlib import Path
import json, tempfile, subprocess as sp, os, time, re, platform
from concurrent.futures import ThreadPoolExecutor
from worker import sha as sha256_file


def run(binary, mode):
    with tempfile.TemporaryDirectory(prefix="baba-") as t:
        root = Path(t)
        repo = root / "repo"
        (repo / "src").mkdir(parents=True)
        (repo / "Cargo.toml").write_text(
            '[package]\nname="demo"\nversion="0.1.0"\nedition="2021"\n'
        )
        (repo / "src/lib.rs").write_text("#[test] fn only_a() {panic!()}\n")
        env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("VEPO_", "GIT_", "CARGO_"))
        }
        env.update(
            HOME=t,
            RUSTUP_HOME=os.environ.get("RUSTUP_HOME", str(Path.home() / ".rustup")),
        )
        runner = root / "record"
        runner.write_text(
            '#!/bin/sh\nset -eu\necho "EXE=$(shasum -a 256 "$1")"\nexec "$@"\n'
        )
        runner.chmod(0o755)
        host = re.search(
            r"host: (.*)", sp.check_output(["rustc", "-vV"], text=True, env=env)
        )[1]
        env["CARGO_TARGET_" + host.upper().replace("-", "_") + "_RUNNER"] = str(runner)
        if mode != "warm":
            env["CARGO_TARGET_DIR"] = str(root / "shared")
        if mode in ("config", "override"):
            (repo / ".cargo").mkdir()
            (repo / ".cargo/config.toml").write_text(
                f'[build]\nbuild-dir = "{root}/conf"\n'
            )
        if mode in ("override", "explicit"):
            env["CARGO_BUILD_BUILD_DIR"] = str(root / "conf")

        def setup(*cmd):
            return sp.run(
                cmd,
                env=env,
                cwd=repo,
                capture_output=True,
                text=True,
                timeout=60,
                check=True,
            ).stdout

        setup("git", "init", "-q")
        setup("git", "add", ".")
        setup(
            "git",
            "-c",
            "user.name=dev",
            "-c",
            "user.email=d@example.org",
            "commit",
            "-qm",
            "test",
        )
        setup(binary, "init")
        setup(binary, "new", "a")
        setup(binary, "fork", "a", "b")
        setup(
            binary,
            "edit",
            "b",
            "src/lib.rs",
            "--replace",
            "only_a() {panic!()}",
            "--with",
            "only_b() {}",
        )
        base = setup("git", "rev-parse", "HEAD").strip()
        ids = {
            k: json.loads(setup(binary, "read", k, "src/lib.rs", "--json"))["delta_id"]
            for k in "ab"
        }
        rows = []

        def launch(k, n, hold=False):
            stmt = 'echo "$VEPO_SLOT $CARGO_TARGET_DIR $CARGO_BUILD_BUILD_DIR"; cat src/lib.rs; '
            if hold:
                stmt += f'touch "$HOME/ready{n}"; i=0; while ! test -f "$HOME/go{n}"; do sleep .05; i=$((i+1)); test "$i" -lt 1800; done; '
            if mode == "fresh":
                stmt += f'export CARGO_TARGET_DIR="$HOME/new{n}{k}" CARGO_BUILD_BUILD_DIR="$HOME/newbuild{n}{k}"; '
            stmt += "exec cargo test --offline --lib"
            return sp.Popen(
                [binary, "run", "--no-capture", k, "--", "sh", "-ec", stmt],
                env=env,
                cwd=repo,
                stdout=sp.PIPE,
                stderr=sp.PIPE,
                text=True,
            )

        def record(k, p):
            out, err = p.communicate(timeout=90)
            tests = re.findall(r"^test (\S+) \.\.\. (\w+)", out, re.M)
            sha = re.search(r"^EXE=([a-f0-9]{64}) ", out, re.M)
            ok = (
                p.returncode == (101 if k == "a" else 0)
                and tests == [("only_" + k, "FAILED" if k == "a" else "ok")]
                and sha != None
            )
            rows.append(
                dict(
                    label=k,
                    id=ids[k],
                    argv=p.args,
                    stdout=out,
                    stderr=err,
                    exit=p.returncode,
                    tests=tests,
                    exe_sha256=sha[1] if sha else None,
                    ok=ok,
                )
            )

        for n in range(2):
            if mode in ("warm", "fresh"):
                for k in "ba":
                    record(k, launch(k, n))
            else:
                a = launch("a", n, True)
                try:
                    for _ in range(1200):
                        if (root / f"ready{n}").exists():
                            break
                        if a.poll() != None:
                            raise RuntimeError(a.communicate())
                        time.sleep(0.05)
                    else:
                        raise TimeoutError("projection")
                    record("b", launch("b", n))
                finally:
                    (root / f"go{n}").touch()
                record("a", a)
        return dict(
            base_oid=base,
            mode=mode,
            shared=(root / "shared").exists(),
            conf=(root / "conf").exists(),
            rows=rows,
        )


def repeat(key, binary, sha):
    if sha256_file(binary) != sha:
        raise ValueError("wrong control executable")
    started = time.time()
    data = dict(
        binary=binary,
        sha256=sha,
        version=sp.check_output([binary, "--version"], text=True).strip(),
        host=platform.platform(),
        load=os.getloadavg(),
        cargo=sp.check_output(["cargo", "--version"], text=True).strip(),
        modes={},
    )
    with ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(
            lambda m: run(binary, m),
            ["warm", "overlap", "explicit", "config", "override", "fresh"],
        ):
            data["modes"][r["mode"]] = r
            print(
                key,
                r["mode"],
                [
                    (x["label"], x["exit"], x["tests"], (x["exe_sha256"] or "")[:8])
                    for x in r["rows"]
                ],
                flush=True,
            )
    data["elapsed_s"] = time.time() - started

    if sha256_file(binary) != sha:
        raise ValueError("wrong control executable")
    Path(key).write_text(json.dumps(data, indent=2) + "\n")

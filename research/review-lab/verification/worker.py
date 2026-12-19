"""One private source tree, one disposable process. No policy decisions here."""

import hashlib, json, os, re, subprocess, sys, time, traceback
from pathlib import Path


def sha(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fingerprint(root):
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            mode, value = "link", os.readlink(p)
        elif p.is_file():
            mode, value = "exe" if p.stat().st_mode & 0o111 else "file", sha(p)
        elif p.is_dir():
            continue
        else:
            raise ValueError(p)
        h.update(json.dumps([str(p.relative_to(root)), mode, value]).encode() + b"\n")
    return h.hexdigest()


def main():
    start = time.monotonic()
    spec = json.loads(Path("job.json").read_text())
    root = Path("src").resolve()
    row = dict(
        id=spec["id"],
        nonce=spec["nonce"],
        uid=os.getuid(),
        commands=[],
        probes=[],
        source=fingerprint(root),
        worker=sha(__file__),
        oracle=sha("probe.py"),
    )

    def invoke(argv):
        before = time.monotonic()
        p = subprocess.run(
            argv,
            cwd=root,
            text=True,
            errors="replace",
            capture_output=True,
            timeout=spec["timeout"],
        )
        row["commands"].append(
            dict(
                argv=list(map(str, argv)),
                exit=p.returncode,
                ms=round(1000 * (time.monotonic() - before), 2),
                stdout=p.stdout[-8192:],
                stderr=p.stderr[-4096:],
            )
        )
        return p

    def build(test):
        argv = [
            "cargo",
            "test" if test else "build",
            "--offline",
            "--locked",
            "--message-format=json",
            "-p",
            spec["package"],
            "--bin",
            spec["bin"],
        ]
        if test:
            argv += ["--no-run"]
        p = invoke(argv)
        if p.returncode:
            raise RuntimeError("build failed")
        artifacts = [
            m["executable"]
            for m in map(json.loads, p.stdout.splitlines())
            if m["reason"] == "compiler-artifact"
            and m["target"]["name"] == spec["bin"]
            and m.get("executable")
            and m["profile"]["test"] == test
        ]
        if len(artifacts) != 1:
            raise RuntimeError("expected one artifact")
        return Path(artifacts[0]).resolve()

    def report(name, ok, evidence):
        row["probes"].append(dict(name=name, ok=ok, evidence=evidence))

    try:
        if row["source"] != spec["source"]:
            raise ValueError("wrong source")
        if spec.get("package"):
            row["cargo"] = invoke(["cargo", "--version"]).stdout.strip()
            row["rustc"] = invoke(["rustc", "--version"]).stdout.strip()
            binary = build(False)
            row["binary"] = sha(binary)
            test = build(True)
            row["test_sha"] = sha(test)
            listed = invoke([test, "--list", "--format", "terse"])
            if listed.returncode:
                raise RuntimeError("test inventory failed")
            row["inventory"] = re.findall(r"^(.+): test$", listed.stdout, re.M)
            if (
                len(row["inventory"]) != len(set(row["inventory"]))
                or not row["inventory"]
            ):
                raise RuntimeError("invalid inventory")
            p = invoke([test, "--test-threads=2", "--color=never"])
            row["suite"] = dict(exit=p.returncode, output=p.stdout, sha_after=sha(test))
        else:
            binary = Path(sys.executable)
            row["binary"] = sha(binary)
        import runpy

        runpy.run_path("probe.py")["run"](binary, spec["base"], report)
        if sha(binary) != row["binary"]:
            raise ValueError("binary changed")
    except Exception:
        row["error"] = traceback.format_exc()[-1800:]
    row["source_after"] = fingerprint(root)
    row["worker_ms"] = round(1000 * (time.monotonic() - start), 2)
    print(json.dumps(row, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()

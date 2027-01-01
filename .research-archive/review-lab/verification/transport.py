"""Separate worker process per job. Linux rootfs is a private Docker copy-on-write layer."""

import io, json, os, signal, subprocess as sp, sys, tarfile, time, tempfile, secrets
from pathlib import Path
from worker import sha
from provision import HERE


def packet(src, oracle, job):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w") as t:
        t.add(src, "src")
        t.add(oracle, "probe.py")
        t.add(HERE / "worker.py", "worker.py")
        b = json.dumps(job).encode()
        entry = tarfile.TarInfo("job.json")
        entry.size = len(b)
        t.addfile(entry, io.BytesIO(b))
    return data.getvalue()


def execute(src, oracle, job, image, cold=False):
    job = dict(job, nonce=secrets.token_hex(16))
    name = "vr-" + job["nonce"]
    started = time.monotonic()
    raw = packet(src, oracle, job)
    with tempfile.TemporaryDirectory() as tmp:
        if image:
            cmd = [
                "docker",
                "run",
                "--pull=never",
                "--name",
                name,
                "--rm",
                "--network=none",
                "--cap-drop=ALL",
                "--security-opt=no-new-privileges",
                "--user",
                "1000:1000",
                "--cpus=4",
                "--memory=4g",
                "--pids-limit=384",
                "-i",
            ]
            if cold:
                cmd += ["-e", "CARGO_TARGET_DIR=/work/cold"]
            cmd += [
                image,
                "sh",
                "-ec",
                "mkdir /work/job; cd /work/job; tar xf -; exec python3 -IB worker.py",
            ]
            env = None
        else:
            with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
                tar.extractall(tmp, filter="data")
            raw = b""
            cmd = [sys.executable, "-IB", "worker.py"]
            env = dict(
                HOME=tmp,
                PATH=os.environ["PATH"],
                TMPDIR=tmp,
                CARGO_TARGET_DIR=tmp + "/build",
                CARGO_HOME=tmp + "/cargo",
                CARGO_INCREMENTAL="0",
                CARGO_PROFILE_DEV_DEBUG="0",
                CARGO_BUILD_JOBS="4",
            )
            if job.get("package"):
                sys.path.insert(0, str(HERE.parent))
                import snapshot

                snapshot.rust_environment(Path(tmp) / "src", env, True)
                env["CARGO_HOME"] = tmp + "/.cargo"
        p = sp.Popen(
            cmd,
            env=env,
            cwd=tmp,
            stdin=sp.PIPE,
            stdout=sp.PIPE,
            stderr=sp.PIPE,
            start_new_session=True,
        )
        try:
            stdout, stderr = p.communicate(raw, timeout=job["timeout"])
        except BaseException:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.communicate()
            if image:
                sp.run(["docker", "rm", "-f", name], capture_output=True, timeout=15)
            raise
        if p.returncode:
            raise RuntimeError(f"worker exit {p.returncode} {stderr[-1000:]}")
        row = json.loads(stdout)
        if (
            any(row[k] != job[k] for k in ("id", "nonce", "source"))
            or row["oracle"] != sha(oracle)
            or row["worker"] != sha(HERE / "worker.py")
        ):
            raise RuntimeError("unbound response")
        if image and row["uid"] != 1000:
            raise RuntimeError("wrong uid")
        row.update(
            image=image,
            cold=cold,
            wall_ms=round(1000 * (time.monotonic() - started), 2),
        )
        row["startup_ms"] = round(row["wall_ms"] - row["worker_ms"], 2)
        return row

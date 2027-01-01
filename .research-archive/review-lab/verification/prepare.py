"""Bind Vepo projections to git exports before any trusted probe runs."""

import sys, io, tarfile, tempfile, json, shutil, time, subprocess, re
from pathlib import Path
from provision import HERE, IMAGE
from worker import sha, fingerprint

sys.path.insert(0, str(HERE.parent))
import snapshot


def prepare(config, out, source, tool):
    start = time.monotonic()
    cfg = json.loads(config.read_text())
    tool = tool.resolve()
    if sha(tool) != cfg["tool"]:
        raise ValueError("coordinator hash")
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        seed = root / "seed"
        pins = snapshot.prepare(source, cfg["base"], cfg["head"], seed)
        if any(pins[r] != cfg[r] for r in ["base", "head"]):
            raise ValueError("require full commit pins")
        repo, env, head = snapshot.workspace(seed, root / "project", pins, tool, "C")

        def v(*args):
            return snapshot.cmd(repo, env, tool, *args)

        v("new", "control", "--base", pins["base"])
        sources = {}
        for role in ["base", "head", *cfg["repairs"]]:
            if not re.fullmatch("[A-Za-z][A-Za-z0-9_-]*", role) or role in sources:
                raise ValueError(role)
            ref = pins["base" if role == "base" else "head"]
            dest = out / "sources" / role
            archive = snapshot.cmd(seed / "repo", env, "git", "archive", ref)
            with tarfile.open(fileobj=io.BytesIO(archive)) as t:
                t.extractall(dest, filter="data")
            delta = {"base": "control", "head": head}.get(role)
            meta = dict(commit=ref)
            if delta is None:
                patch = out / (role + ".patch")
                shutil.copyfile(config.parent / cfg["repairs"][role], patch)
                meta["patch"] = sha(patch)
                snapshot.cmd(dest, env, "git", "apply", "--no-index", str(patch))
                v("fork", head, role)
                for line in patch.read_text().splitlines():
                    if line.startswith("+++ b/"):
                        path = line[6:]
                        v("edit", role, path, "--file", str(dest / path))
                delta = role
            full = json.loads(v("read", delta, "Cargo.toml", "--json"))["delta_id"]
            projected = (
                v(
                    "run",
                    full,
                    "--no-capture",
                    "--",
                    sys.executable,
                    "-IB",
                    str(HERE.parent / "snapshot.py"),
                )
                .decode()
                .strip()
            )
            if projected != fingerprint(dest):
                raise ValueError("git vs Vepo drift: " + role)
            sources[role] = dict(meta, delta=full, digest=projected)
        shutil.copyfile(config.parent / cfg["probe"], out / "probe.py")
        image = subprocess.check_output(
            [
                "docker",
                "image",
                "inspect",
                cfg.get("image", IMAGE),
                "--format",
                "{{.Id}}",
            ],
            text=True,
        ).strip()
        plan = dict(
            pins=pins,
            tool=sha(tool),
            image=image,
            sources=sources,
            worker=sha(HERE / "worker.py"),
            decision_components={
                name: sha(HERE / name)
                for name in (
                    "policy.py",
                    "verify.py",
                    "transport.py",
                    "analyze.py",
                    "audit.py",
                )
            },
            oracle=sha(out / "probe.py"),
            repetitions=2,
            evidence_profile=cfg.get("evidence_profile", "generic"),
            prepare_ms=round((time.monotonic() - start) * 1000, 2),
            **{k: cfg[k] for k in ["package", "bin", "expected", "required"]},
        )
        (out / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")

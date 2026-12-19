"""Separate, exploratory compact-patch workflow, with a matched standard-tools arm."""

import concurrent.futures
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

F = Path(__file__).resolve().parent
D = F.parent
sys.path.insert(0, str(F))
from retrieve import regions


def read(p):
    return json.loads(p.read_text())


def save(p, x):
    p.write_text(json.dumps(x, indent=2) + "\n")


def apply(src, edits):
    lines = src.splitlines(keepends=True)
    limit = len(lines) + 1
    for i, j, s in sorted(edits, reverse=True):
        assert (
            isinstance(i, int)
            and isinstance(j, int)
            and isinstance(s, str)
            and 1 <= i <= j + 1 <= limit
        )
        assert j < limit and len(s) < 25000
        lines[i - 1 : j] = [s.rstrip("\n") + "\n"] if s else []
        limit = i
    return "".join(lines)


def do(task, arm, *, results=None, helper_limit=16):
    F = results or Path(__file__).resolve().parent
    streaming = D.name == "streams"
    out = F / "runs" / task / arm
    case = D / "cases" / task
    spec = read(case / "task.json")
    if (out / "result.json").exists():
        return
    out.mkdir(parents=True, exist_ok=False)
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(
            ("VEPO_", "GIT_", "CODEX_THREAD", "CODEX_SESSION", "CODEX_TOOL")
        )
    }
    mem = []
    if arm == "M" and not streaming:
        for i in range(1, int(task[-1])):
            p = F / "runs" / (task[0] + str(i)) / "M/result.json"
            if p.exists():
                old = read(p)
                if old["public"]:
                    mem.append(
                        [
                            old["task"],
                            old["answer"][:280],
                            [(x["verdict"], x["ms"]) for x in old["trials"]],
                        ]
                    )
    with tempfile.TemporaryDirectory(prefix="compact-study-") as tmp:
        root = Path(tmp).resolve()
        t = time.monotonic()
        origin = time.time()
        target = spec["target"]
        shutil.copytree(case / "public", root, dirs_exist_ok=True)
        h = root / ".trial"
        h.mkdir()
        shutil.copyfile(D / "trial.py", root / "trial.py")
        save(
            h / "settings.json",
            dict(
                target=target,
                engine="plain" if arm == "G" else "vepo",
                origin=origin,
                cli=str(D / "bin/vepo"),
            ),
        )

        def call(*args):
            return subprocess.check_output(
                args, cwd=root, env=env, text=True, timeout=35
            )

        call(sys.executable, "-B", "trial.py", "--setup")
        files = sorted(
            str(p.relative_to(root))
            for p in root.glob("*/*.py")
            if not p.parts[-2].startswith(".")
        )
        sources = {}
        if arm != "G":

            def vepo(*args):
                return subprocess.check_output(
                    [D / "bin/vepo", *args],
                    cwd=root,
                    env=dict(
                        env,
                        VEPO_DATA_DIR=str(h / "data"),
                        VEPO_SKELETON_DIR=str(h / "pool"),
                        VEPO_TRACE_LOG=str(h / "trace.jsonl"),
                    ),
                    text=True,
                )

            vepo("new", "source")
            for f in files:
                sources[f] = json.loads(vepo("read", "source", f, "--json"))["content"]
        else:
            for f in files:
                sources[f] = call("git", "show", "HEAD:" + f)
        assert all(sources[f] == (root / f).read_text() for f in files)
        excerpt, selected = regions(sources, spec["prompt"], helper_limit)
        issue = (
            spec["prompt"].split("Run python3")[0].split(" and run python3")[0].strip()
        )
        policy = (
            "Offer two distinct plausible implementations, with your preferred one first."
            if streaming
            else "Offer a second only if measuring could change the choice."
        )
        smoke = (root / "check.py").read_text()
        if not streaming:
            smoke = smoke[:1350]
        question = f"""Produce a precise Python patch for this {spec["repo"]} task. {issue}
Only change {target}. You are the patch proposer. The runner applies and tests your edits. No tools or file edits. Return only JSON with keys explanation (one sentence on cause), candidates (list of one or two candidate lists). Each list contains edits [first_line,last_line,replacement_string] with 1-based inclusive original line numbers, preserve indentation. Insert before line n with [n,n-1,string]. For new repro.py the single edit is [1,0,string]. Return your best solution first. {policy} Minimize edits.
Example {{"explanation":"reason","candidates":[[[4,4,"    return 2"]]]}}
Public smoke check (the runner executes it)\n{smoke}
Source (numbered)\n{excerpt}"""
        if mem:
            question += "\nEarlier public trial notes, unverified here: " + json.dumps(
                mem
            )
        (out / "prompt").write_text(question)
        save(out / "regions.json", selected)
        setup = time.monotonic() - t
        cmd = [
            "codex",
            "exec",
            "--ephemeral",
            "--skip-git-repo-check",
            "--ignore-user-config",
            "-C",
            str(root),
            "-s",
            "read-only",
            "-m",
            "gpt-6.2-sol",
            "-c",
            'model_reasoning_effort="low"',
            "-c",
            'approval_policy="never"',
            "--json",
            question,
        ]
        with (
            (out / "events.jsonl").open("w") as events,
            (out / "stderr").open("w") as err,
        ):
            p = subprocess.Popen(
                cmd,
                cwd=root,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=events,
                stderr=err,
                start_new_session=True,
            )
            try:
                p.wait(timeout=300)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGTERM)
                p.wait()
        logs = [json.loads(x) for x in (out / "events.jsonl").read_text().splitlines()]
        usage = next((x["usage"] for x in logs if x["type"] == "turn.completed"), None)
        msg = next(
            (
                x["item"]["text"]
                for x in logs
                if x["type"] == "item.completed"
                and x["item"].get("phase") == "final_answer"
            ),
            "",
        )
        usd = (
            (
                (usage["input_tokens"] - usage["cached_input_tokens"]) * 2
                + usage["cached_input_tokens"] * 0.1
                + usage["output_tokens"] * 10
            )
            / 1e6
            if usage
            else None
        )
        row = dict(
            task=task,
            arm=arm,
            usage=usage,
            usd=usd,
            setup_s=setup,
            answer="",
            memory=mem,
            trials=[],
            public=False,
            errors=[],
        )
        try:
            data = json.loads(
                msg.strip().removeprefix("```json").removesuffix("```").strip()
            )
            row["answer"] = data["explanation"]
            assert 1 <= len(data["candidates"]) <= 2
            proposals = []
            for i, edits in enumerate(data["candidates"]):
                try:
                    src = apply(sources.get(target, ""), edits)
                    compile(src, target, "exec")
                    name = "candidate" + str(i) + ".py"
                    (root / name).write_text(src)
                    (out / name).write_text(src)
                    proposals.append(name)
                except Exception as e:
                    row["errors"].append(repr(e))
            if proposals:
                call(sys.executable, "-B", "trial.py", *proposals)
                row["trials"] = [
                    json.loads(x)
                    for x in (h / "executions.jsonl").read_text().splitlines()
                ]
                passed = [x for x in row["trials"] if x["verdict"] == "pass"]
                if passed:

                    def score(x):
                        m = re.search(r"([0-9.]+) ms", x["output"])
                        return (
                            float(m[1])
                            if m and spec["category"] == "optimization"
                            else 0
                        )

                    best = min(passed, key=score)
                    shutil.copyfile(out / best["file"], out / "submission.py")
                    row.update(public=True, sha=best["sha"])
        except Exception as e:
            row["errors"].append(repr(e))
        row["wall_s"] = time.monotonic() - t
        for path in h.glob("*.json*"):
            shutil.copyfile(path, out / path.name)
        save(out / "result.json", row)
        print(
            task,
            arm,
            row["public"],
            usd,
            round(row["wall_s"], 2),
            row["errors"],
            flush=True,
        )


if __name__ == "__main__":
    for task in sys.argv[1:]:
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            jobs = [pool.submit(do, task, a) for a in "GVM"]
            for job in jobs:
                job.result()

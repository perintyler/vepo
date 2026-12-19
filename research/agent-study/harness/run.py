"""One paired experiment block at a time. Never overwrite a trial."""

import concurrent.futures as cf
import hashlib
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

D = Path(__file__).resolve().parent


def dump(p, v):
    p.write_text(json.dumps(v, indent=2) + "\n")


def load(p):
    return json.loads(p.read_text())


def jsonl(p):
    return (
        [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
        if p.exists()
        else []
    )


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prior(rep, task):
    hist = []
    for i in range(1, int(task[1])):
        ref = task[0] + str(i)
        row = load(D / "runs" / rep / ref / "C" / "result.json")
        if row["usage"] and row["trials"]:
            hist.append(
                dict(
                    id=ref,
                    revision=row["revision"][:12],
                    category=row["category"],
                    target=row["target"],
                    public_runs=[
                        (x["verdict"], x["ms"], x["output"][:100])
                        for x in row["trials"]
                    ],
                    agent_note=row["answer"][:520],
                )
            )
    return hist


def prompt(spec, arm, memory):
    issue = re.sub(
        r"\s*\b[Rr]un python3 [^\n.]*check\.py[^.]*\.?", "", spec["prompt"]
    ).strip()
    return (
        f"""Work on this real {spec["repo"]} source snapshot. {issue}
Submit only {spec["target"]} at its actual path. All changes to other files are discarded. Use only this folder's source, no history, network, external files or other agents. Do not inspect .trial, .vepo or .git or modify test infrastructure. You may create temporary complete candidate files here.
Run public checks using python3 trial.py [file.py [other.py]] only. Each supplied complete file is tested as {spec["target"]}; no arguments tests that path. Read the JSON verdict, not the process status. The final file must have a passing public trial by content. Budget: at most three invocations and six candidates, five minutes, 6400 output tokens, be concise. Use targeted reads.
"""
        + (
            "Work conventionally with shell and Python. Tests run sequentially. Choose your own strategy."
            if arm == "A"
            else "Use Vepo speculative execution. Try two distinct, plausible candidates in one trial.py call. It creates isolated Deltas and checks both concurrently. Select the strongest with the public evidence. If only one viable candidate exists, test it and explain why."
        )
        + """
Finish with a short explanation of cause, chosen solution and evidence. Mention a prior evidence ID only if it changed your approach. Do not assume any prior result holds here.
"""
        + (
            (
                "Earlier trials in this repository (unverified public outcomes only): "
                + json.dumps(memory)
            )
            if memory
            else ""
        )
    )


def run(rep, task, arm):
    base = D / "cases" / task
    spec = load(base / "task.json")
    out = D / "runs" / rep / task / arm
    if (out / "result.json").exists():
        return
    out.mkdir(parents=True, exist_ok=False)
    memory = prior(rep, task) if arm == "C" else []
    question = prompt(spec, arm, memory)
    (out / "prompt").write_text(question)
    dump(out / "memory.json", memory)
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(
            ("VEPO_", "GIT_", "CODEX_THREAD", "CODEX_SESSION", "CODEX_TOOL")
        )
    }
    with tempfile.TemporaryDirectory(prefix="agent-study-") as tmp:
        root = Path(tmp).resolve()
        start = time.monotonic()
        shutil.copytree(base / "public", root, dirs_exist_ok=True)
        shutil.copyfile(D / "trial.py", root / "trial.py")
        h = root / ".trial"
        h.mkdir()
        dump(
            h / "settings.json",
            dict(
                origin=time.time() - (time.monotonic() - start),
                target=spec["target"],
                engine="plain" if arm == "A" else "vepo",
                cli=str(D / "bin/vepo"),
            ),
        )
        subprocess.run(
            [sys.executable, "-B", "trial.py", "--setup"],
            cwd=root,
            env=env,
            check=True,
            timeout=40,
        )
        t = time.monotonic()
        cmd = [
            "codex",
            "exec",
            "--ephemeral",
            "--ignore-user-config",
            "--skip-git-repo-check",
            "-C",
            str(root),
            "-s",
            "workspace-write",
            "-m",
            "gpt-6.2-sol",
            "-c",
            'model_reasoning_effort="low"',
            "-c",
            'approval_policy="never"',
            "--json",
            question,
        ]
        deadline = False
        with (
            (out / "events.jsonl").open("w") as events,
            (out / "stderr").open("w") as err,
        ):
            p = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=events,
                stderr=err,
                env=env,
                cwd=root,
                start_new_session=True,
            )
            try:
                p.wait(timeout=300)
            except subprocess.TimeoutExpired:
                deadline = True
                os.killpg(p.pid, signal.SIGTERM)
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid, signal.SIGKILL)
                    p.wait()
        end = time.monotonic()
        logs = jsonl(out / "events.jsonl")
        usage = next((e["usage"] for e in logs if e["type"] == "turn.completed"), None)
        answer = "\n".join(
            e["item"]["text"]
            for e in logs
            if e["type"] == "item.completed"
            and e["item"].get("phase") == "final_answer"
        )
        trials = jsonl(h / "executions.jsonl")
        for f in h.glob("*.json*"):
            shutil.copyfile(f, out / f.name)
        f = root / spec["target"]
        final = None
        if f.is_file() and not f.is_symlink() and f.stat().st_size < 2_000_000:
            final = sha(f)
            shutil.copyfile(f, out / "submission.py")
        named = [x for x in trials if x["verdict"] == "pass" and x["sha"] == final]
        cost = uncached = None
        if usage:
            uncached = (2 * usage["input_tokens"] + 10 * usage["output_tokens"]) / 1e6
            cost = round(uncached - 1.9 * usage["cached_input_tokens"] / 1e6, 8)
        row = dict(
            rep=rep,
            task=task,
            arm=arm,
            category=spec["category"],
            target=spec["target"],
            revision=spec["revision"],
            memory=[x["id"] for x in memory],
            answer=answer,
            exit=p.returncode,
            timeout=deadline,
            setup_s=t - start,
            agent_s=end - t,
            wall_s=end - start,
            usage=usage,
            usd=cost,
            uncached_usd=uncached,
            trials=trials,
            sha=final,
            public_pass=bool(named),
            time_to_final_check_s=min(
                (x["timestamp"] - x["origin"] for x in named), default=None
            ),
        )
        dump(out / "result.json", row)
        print(
            rep,
            task,
            arm,
            row["public_pass"],
            cost,
            len(trials),
            round(end - start, 2),
            flush=True,
        )


def block(rep, task):
    i = (int(task[1]) + int(rep) + int(task[0] == "v")) % 3
    order = "ABC"[i:] + "ABC"[:i]
    with cf.ThreadPoolExecutor(3) as pool:
        fs = [pool.submit(run, rep, task, a) for a in order]
        for f in fs:
            f.result()


if __name__ == "__main__":
    for job in sys.argv[1:]:
        block(*job.split("/"))

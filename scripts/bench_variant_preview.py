#!/usr/bin/env python3
"""Compare individual and batched previews of retained choices on Linux or macOS.

Only use public inputs. JSON includes the path, needle and replacement template.
The file must be tracked UTF-8 text with one match. {n} starts at 1. Sample at
most 4096 choices and 64 MiB of content before deduplication. Preview one path
per choice, in descending order spread across the group.

One warmup per arm precedes alternating pairs. Wall seconds include spawning
the CLI and reading its stdout. CPU seconds are child user plus system time.
Neither includes fixture setup, Python decoding or validation. This diagnostic
covers warm previews only, excluding promotion, execution and publication.
"""

import argparse
import hashlib
import json
import os
import platform
import re
import resource
import shutil
import sqlite3
import statistics
import subprocess
import tempfile
import time
from contextlib import closing
from pathlib import Path

import bench_guard


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def check_store(work, seed):
    uri = (work / ".vepo/vepo.db").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        if (list(db.execute("SELECT name,delta_id FROM refs")) != [("seed", seed)]
                or list(db.execute("SELECT id FROM deltas")) != [(seed,)]
                or list(db.execute("SELECT action,ref_name,new_delta_id FROM op_log"))
                != [("create", "seed", seed)]):
            raise RuntimeError("expected only the seed ref, Delta and creation event")


def run(repo, base, path, needle, replacement, count=4096, sample=32, rounds=3, vepo="vepo"):
    if not 1 <= sample <= count <= 4096 or rounds < 1:
        raise ValueError("require 1 <= sample <= count <= 4096 and positive rounds")
    if not re.fullmatch("[0-9a-f]{40}", base):
        raise ValueError("base must be a full Git SHA-1 commit ID")
    if not path or path.startswith("-") or any(
        part in ("", ".", "..", ".git", ".vepo") for part in path.split("/")
    ):
        raise ValueError("expected a repository-relative file path")
    if not needle or not replacement or "{n}" not in replacement or "\0" in needle + replacement:
        raise ValueError("expected a nonempty needle and replacement containing {n}")
    replacements = [replacement.replace("{n}", str(i + 1)) for i in range(count)]
    if needle in replacements:
        raise ValueError("replacement leaves a candidate unchanged")
    binary = shutil.which(str(vepo))
    if not binary:
        raise ValueError("vepo executable not found")
    binary = Path(binary).resolve()
    fingerprint = hashlib.sha256(binary.read_bytes()).hexdigest()
    repo = Path(repo).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="vepo-preview-", suffix=".noindex") as tmp:
        root = Path(tmp).resolve()
        bench_guard.watch_disk(root.parent)
        work = root / "repo"
        work.mkdir()
        env = dict(
            PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
            VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "slots"),
            VEPO_INDEX_DIR=str(root / "indexes"), VEPO_NO_SHIM="1", VEPO_EVENTS="off",
            GIT_CONFIG_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1",
            GIT_LITERAL_PATHSPECS="1", GIT_ALLOW_PROTOCOL="file", RAYON_NUM_THREADS="1",
        )

        def cmd(*args, data=None):
            return subprocess.check_output(args, input=data, cwd=work, env=env)

        cmd("git", "init", "-q", "-b", "main")
        cmd("git", "fetch", "-q", "--no-tags", "--depth=1", repo.as_uri(), base)
        if cmd("git", "cat-file", "-t", base).strip() != b"commit":
            raise ValueError("base must name a commit")
        cmd("git", "update-ref", "HEAD", base)
        row = cmd("git", "ls-tree", "-z", base, "--", path)
        info, _, filename = row.partition(b"\t")
        mode = info.partition(b" ")[0].decode()
        if filename != path.encode() + b"\0" or mode not in ("100644", "100755"):
            raise ValueError("path must select one tracked regular file")
        text = cmd("git", "cat-file", "blob", f"{base}:{path}").decode()
        start = text.find(needle)
        if "\0" in text or start < 0 or text.find(needle, start + 1) >= 0:
            raise ValueError("needle must occur exactly once in the pinned text file")

        # Include both ends and deliberately request a different order from creation.
        indices = [i * (count - 1) // max(1, sample - 1) for i in reversed(range(sample))]
        fixed = len(text.encode()) - len(needle.encode())
        if sum(fixed + len(replacements[i].encode()) for i in indices) > 64 * 1024 * 1024:
            raise ValueError("sample exceeds the 64 MiB read-batch limit")
        choices = [f"candidate-{i + 1}" for i in range(count)]
        names = [choices[i] for i in indices]
        cmd(binary, "init")
        seed = json.loads(cmd(binary, "new", "seed", "--base", base, "--json"))["delta_id"]
        plan = [{"name": name, "edits": [{"path": path, "replace": needle, "with": value}]}
                for name, value in zip(choices, replacements)]
        receipt = json.loads(cmd(binary, "fork", "seed", "--expected-delta-id", seed,
                                 "--variants", "-", "--retain-group", "--json",
                                 data=json.dumps(plan).encode()))
        group = receipt["group"]
        show = (binary, "variant-group", "show", group, "--json")
        saved = json.loads(cmd(*show))
        ids = [v["delta_id"] for v in saved["variants"]]
        if (receipt["count"] != count or receipt["delta_id"] != seed or receipt["from"] != "seed"
                or saved["group"] != group or saved["delta_id"] != seed
                or [v["name"] for v in saved["variants"]] != choices
                or len(set(ids + [seed])) != count + 1):
            raise RuntimeError("retained group receipt mismatch")
        check_store(work, seed)
        expected = [(choices[i], ids[i], text.replace(needle, replacements[i])) for i in indices]
        calls = {
            "individual": [(binary, "variant-group", "read", group, n, path, "--json")
                           for n in names],
            "batch": [(binary, "variant-group", "read-batch", group,
                       *(arg for n in names for arg in ("--name", n)), path)],
        }

        def measure(arm):
            cpu = child_cpu()
            started = time.monotonic()
            outputs = [cmd(*args) for args in calls[arm]]
            wall = time.monotonic() - started
            cpu = child_cpu() - cpu
            actual = []
            if arm == "individual":
                for raw in outputs:
                    item = json.loads(raw)
                    if (item["group"] != group or item["path"] != path
                            or item["executable"] is not (mode == "100755")):
                        raise RuntimeError("individual preview metadata mismatch")
                    actual.append((item["name"], item["delta_id"], item["content"]))
            else:
                batch = json.loads(outputs[0])
                if (batch["group"] != group or batch["parent_delta_id"] != seed
                        or batch["paths"] != [path] or batch["names"] != names
                        or len(batch["revisions"]) != sample or len(batch["blobs"]) != sample):
                    raise RuntimeError("batch preview metadata mismatch")
                for name, revision in zip(names, batch["revisions"]):
                    file, = revision["files"]
                    if file["executable"] is not (mode == "100755"):
                        raise RuntimeError("batch preview mode mismatch")
                    actual.append((name, revision["delta_id"], batch["blobs"][file["digest"]]))
            if actual != expected:
                raise RuntimeError(f"{arm} preview order, ID or content mismatch")
            check_store(work, seed)
            return dict(arm=arm, calls=len(outputs), verified=sample, cpu=cpu, wall=wall,
                        stdout_bytes=sum(map(len, outputs)))

        warmup = [measure(arm) for arm in calls]
        trials = [dict(round=i + 1, **measure(arm)) for i in range(rounds)
                  for arm in (reversed(calls) if i % 2 else calls)]
        if json.loads(cmd(*show)) != saved or hashlib.sha256(binary.read_bytes()).hexdigest() != fingerprint:
            raise RuntimeError("retained group or Vepo executable changed during the run")
        medians = {arm: {k: statistics.median(t[k] for t in trials if t["arm"] == arm)
                         for k in ("cpu", "wall")} for arm in calls}
        return {
            "label": "diagnostic", "scope": "warm retained single-path previews",
            "platform": platform.platform(), "git": cmd("git", "--version").decode().strip(),
            "vepo": cmd(binary, "--version").decode().strip(), "vepo_sha256": fingerprint,
            "base": base, "path": path, "mode": mode, "needle": needle, "replacement": replacement,
            "seed": seed, "group": group, "refs": 1, "count": count, "sample": sample,
            "names": names, "child_ids": [ids[i] for i in indices], "rounds": rounds,
            "warmup": warmup, "trials": trials, "medians": medians,
            "seconds_saved": {k: medians["individual"][k] - medians["batch"][k]
                              for k in ("cpu", "wall")},
            "load": bench_guard.record(),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--needle", required=True)
    parser.add_argument("--replacement", required=True)
    parser.add_argument("--count", type=int, default=4096)
    parser.add_argument("--sample", type=int, default=32)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--vepo", default="vepo")
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("bench_variant_preview", main))

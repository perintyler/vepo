"""Fixture preparation and reporting shared by the Slot research stages."""
import hashlib
import json
import shutil
import statistics
import subprocess

from git_workflow_bench import GIT_ID

SOURCE = "lib/crc/gen_crc64table.c"


def subset(entries, count):
    """Keep the entire workload, then sample the same ordered set at each scale."""
    required, rest = [], []
    for entry in entries:
        name = entry.split(b"\t", 1)[1]
        (required if name.startswith(b"lib/") else rest).append(entry)
    if not len(required) <= count <= len(entries):
        raise ValueError(f"need {len(required)}..{len(entries)} files")
    rest.sort(key=lambda entry: hashlib.sha256(entry.split(b"\t", 1)[1]).digest())
    return required + rest[:count - len(required)]


def shared_checkout(source, dest, env):
    """Create an empty private repository that can read the fixture objects.

    Git can fall back to a full transport clone for shallow sources even with
    clone --shared. The benchmark uses ordinary private checkouts with .git
    directories. Copy the shallow boundary so history also stops correctly.
    """
    objects = (source / ".git/objects").resolve(strict=True)
    subprocess.run(["git", "init", "-q", str(dest)], env=env, check=True)
    (dest / ".git/objects/info/alternates").write_text(str(objects) + "\n")
    shallow = source / ".git/shallow"
    if shallow.is_file():
        shutil.copyfile(shallow, dest / ".git/shallow")


def fixture(e, directory, size):
    """Share only the input checkout across trials. Always use a private Git index."""
    upstream = e.git(e.pristine, "rev-parse", "HEAD").stdout.strip()
    home = directory / f"kernel-{upstream}-{size}"
    repo = home / "linux"
    ready = home / "fixture.json"
    original = (e.pristine / SOURCE).read_text()
    modified = original.replace("this file is generated", "child tree generated")
    if original == modified:
        raise RuntimeError("CRC generator fixture changed")
    if ready.exists():
        info = json.loads(ready.read_text())
        if (e.git(repo, "rev-parse", "HEAD").stdout.strip() != info["target"]
                or e.git(repo, "diff", "--quiet", "HEAD", check=False).returncode
                or (repo / SOURCE).read_text() != modified):
            raise RuntimeError(f"changed fixture at {home}, use a fresh research directory")
        return repo, info, modified, True

    home.mkdir(parents=True, exist_ok=False)
    def run(*args):
        return e.git(repo, *args).stdout.strip()

    shared_checkout(e.pristine, repo, e.env)
    stamp = run("show", "-s", "--format=%cI", upstream)
    env = dict(e.env, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
    parent = upstream
    if size != "full":
        entries = subprocess.check_output(["git", "ls-tree", "-rz", upstream],
                                          cwd=repo, env=env).rstrip(b"\0").split(b"\0")
        chosen = subset(entries, int(size))
        subprocess.run(["git", "update-index", "-z", "--index-info"], input=b"\0".join(chosen) + b"\0",
                       cwd=repo, env=env, check=True)
        tree = run("write-tree")
        parent = subprocess.check_output(["git", *GIT_ID, "commit-tree", tree, "-m", f"kernel subset {size}"],
                                         cwd=repo, env=env, text=True).strip()
    # A synthetic index already matches parent, but the private clone
    # still has no files. Populate it explicitly.
    run("checkout", "-qf", "--detach", parent)
    (repo / SOURCE).write_text(modified)
    subprocess.run(["git", *GIT_ID, "commit", "-qm", "change CRC banner", "--", SOURCE],
                   cwd=repo, env=env, check=True)
    e.v(repo, "init")
    info = dict(upstream=upstream, parent=parent, target=run("rev-parse", "HEAD"),
                tracked=len(run("ls-files", "-z").split("\0")) - 1)
    ready.write_text(json.dumps(info))
    return repo, info, modified, False


def phases(repo, label):
    """Trace output uses the existing private lease log. No clock synchronization."""
    leases = repo / ".vepo/leases"
    result = {}
    for path in leases.glob("*.json"):
        if json.loads(path.read_text()).get("delta") != label:
            continue
        for line in path.with_suffix(".stderr.log").read_text().splitlines():
            if line.startswith("vepo-slot-phase "):
                _, name, micros = line.split()
                result[name + "_ms"] = int(micros) / 1000
    return result


def leaderboard(data, budget):
    fields = ("open_ms", "read_ms", "compile_ms", "scan_ms", "total_ms", "git_ms", "disk_mb")
    lines = ["# Slot research", "",
             f'{data["stage"]}, {data["tracked"]:,} files, {data["machine"]["platform"]}. '
             f'Fixture preparation took {data["setup_ms"]:.0f} ms. Reused fixture = {data["reused"]}.',
             "", "All times are milliseconds. Total runs through the traversal. Git runs afterwards.", "",
             "| Method | n | Open | First read | Compile + run | Traverse | Total | First Git | Disk MB |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    notes = []
    for method in dict.fromkeys(s["method"] for s in data["samples"]):
        rows = [s for s in data["samples"] if s["method"] == method]
        med = {k: statistics.median(r[k] for r in rows) for k in fields}
        lines.append(f'| {method} | {len(rows)} | ' + " | ".join(f"{med[k]:.2f}" for k in fields) + " |")
        timings = set.intersection(*(set(r) for r in rows)) - set(fields)
        spans = {k: statistics.median(r[k] for r in rows) for k in sorted(timings) if k.endswith("_ms")}
        if spans:
            notes.append(f'- {method} — ' + ", ".join(f"{k[:-3]} {v:.2f}" for k, v in spans.items()))
        if budget and method not in ("plain", "sparse"):
            blockers = [k[:-3] for k in ("attach_ms", "mount_ms", "watcher_ms", "clone_ms")
                        if spans.get(k, 0) >= budget]
            if med["open_ms"] >= budget:
                detail = f' ({", ".join(blockers)} alone exceeds budget)' if blockers else ""
                notes.append(f"- {method} exceeds the {budget:g} ms opening budget{detail}. Hold for optimization.")
    lines.extend(["", "Nested diagnostic timings can overlap.", ""] + notes)
    for b in data["builds"]:
        label = "reused seed, original cost" if b.get("reused") else "new seed"
        lines.append(f'- {b["tree"][:12]} {label} — {b["ms"]:.1f} ms, {b["disk_mb"]:.1f} MB')
    for f in data["failures"]:
        lines.append(f'- FAILED {f["method"]} round {f["iteration"]} — {f["error"]}')
    return "\n".join(lines) + "\n"

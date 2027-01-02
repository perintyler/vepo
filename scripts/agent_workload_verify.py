"""Independent committed-tree oracle for the synthetic multi-agent workload."""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import subprocess


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise RuntimeError(f"duplicate fixture key {key!r}")
        result[key] = value
    return result


def _imports(text):
    match = re.fullmatch(
        r"""import\s*\{\s*([abc](?:\s*,\s*[abc])*)\s*,?\s*\}\s*from\s*(['"])\./lib\2;\s*export\s+const\s+x\s*=\s*a;\s*""",
        text,
    )
    if not match:
        raise RuntimeError("unexpected imports.ts module")
    return Counter(name.strip() for name in match[1].split(","))


def _features(text):
    # Parse only the fixture's TOML subset, including on Python before 3.11.
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines or lines[0] != "[features]":
        raise RuntimeError("unexpected config.toml table")
    pairs = []
    for line in lines[1:]:
        match = re.fullmatch(r"([a-z]+)\s*=\s*(true|false)", line)
        if not match:
            raise RuntimeError("unexpected config.toml assignment")
        pairs.append(match.groups())
    return _unique(pairs)


def _matches(path, before, after, edits):
    if all(edit["kind"] == "append" for edit in edits):
        if not after.startswith(before):
            return False
        # The fixture appends one complete function per candidate. Structural
        # composition can put them in either order and normalize blank lines.
        extra = after[len(before):].splitlines()
        return Counter(line for line in extra if line.strip()) == Counter(
            edit["text"].strip() for edit in edits
        )

    def apply(text, edit):
        if edit["kind"] != "replace" or text.count(edit["old"]) != 1:
            raise RuntimeError(f"ambiguous fixture edit {edit['id']}")
        return text.replace(edit["old"], edit["new"])

    if path == "src/imports.ts":
        original = _imports(before)
        expected = original.copy()
        for edit in edits:
            expected.update(_imports(apply(before, edit)) - original)
        return _imports(after) == expected

    if path == "settings.json":
        expected = json.loads(before, object_pairs_hook=_unique)
        for edit in edits:
            changed = json.loads(apply(before, edit), object_pairs_hook=_unique)
            expected["tasks"].update(changed["tasks"])
        return json.loads(after, object_pairs_hook=_unique) == expected

    for edit in edits:
        before = apply(before, edit)
    if path == "config.toml":
        return _features(after) == _features(before)
    return before == after


def verify_result(repo: Path, base_sha: str, tasks: list[dict], accepted: list[str], env: dict) -> str:
    """Return the full verified HEAD commit ID, or raise on any mismatch.

    The only tracked changes allowed are the effects of the accepted tasks.
    Ignored dependencies are outside this source-tree oracle.
    """
    def git(*args, data=None):
        result = subprocess.run(
            ["git", "--no-replace-objects", *args], input=data, cwd=repo, env=env,
            capture_output=True,
        )
        if result.returncode:
            raise RuntimeError(f"cannot verify {args[0]}: {result.stderr.decode(errors='replace')}")
        return result.stdout

    by_id = {task["id"]: task for task in tasks}
    if len(by_id) != len(tasks) or len(set(accepted)) != len(accepted):
        raise RuntimeError("duplicate candidate ID")
    changes = defaultdict(list)
    for name in accepted:
        task = by_id.get(name)
        if task is None or task.get("should_fail"):
            raise RuntimeError(f"unexpected accepted candidate {name!r}")
        changes[task["file"]].append(task)

    head = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    if not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", base_sha):
        raise RuntimeError("expected a full base commit ID")
    git("merge-base", "--is-ancestor", base_sha, head)

    def tree(commit):
        entries = {}
        for row in git("ls-tree", "-rz", commit).split(b"\0"):
            if not row:
                continue
            meta, name = row.split(b"\t", 1)
            mode, kind, oid = meta.split()
            if kind != b"blob" or mode not in (b"100644", b"100755") or name in entries:
                raise RuntimeError(f"unexpected fixture tree entry {name!r}")
            entries[name] = mode, oid
        return entries

    base, final = tree(base_sha), tree(head)
    if base.keys() != final.keys() or not all(p.encode() in base for p in changes):
        raise RuntimeError("tracked paths differ from the fixture")
    for name, (mode, oid) in base.items():
        if final[name][0] != mode or (name.decode() not in changes and final[name][1] != oid):
            raise RuntimeError(f"unexpected tracked change {name!r}")

    # Batch reads avoid per-path subprocess overhead in the timed verifier.
    ids = {oid for _, oid in [*base.values(), *final.values()]}
    data = git("cat-file", "--batch", data=b"".join(oid + b"\n" for oid in ids))
    # Advance a cursor instead of copying the remaining batch after each blob.
    header = re.compile(rb"([a-f0-9]{40}(?:[a-f0-9]{24})?) blob (0|[1-9][0-9]{0,19})\n")
    blobs = {}
    offset = 0
    for oid in ids:
        match = header.match(data, offset)
        if not match or match[1] != oid:
            raise RuntimeError("invalid Git blob header")
        start = match.end()
        end = start + int(match[2])
        if end >= len(data) or data[end:end + 1] != b"\n":
            raise RuntimeError("invalid Git blob response")
        blobs[oid] = data[start:end]
        offset = end + 1
    if offset != len(data):
        raise RuntimeError("unexpected trailing Git blob data")

    for path, edits in changes.items():
        try:
            before = blobs[base[path.encode()][1]].decode()
            after = blobs[final[path.encode()][1]].decode()
            if not _matches(path, before, after, edits):
                raise RuntimeError(f"incorrect landed edits in {path}")
        except (ValueError, KeyError, TypeError) as exc:
            raise RuntimeError(f"invalid landed file {path}") from exc

    if git("status", "--porcelain=v1", "-z", "--untracked-files=all"):
        raise RuntimeError("dirty checkout after integration")
    for name, (mode, oid) in final.items():
        path = repo / name.decode()
        if (path.is_symlink() or not path.is_file() or path.read_bytes() != blobs[oid]
                or bool(path.stat().st_mode & 0o111) != (mode == b"100755")):
            raise RuntimeError(f"checkout differs from committed file {name!r}")
    if git("rev-parse", "--verify", "HEAD^{commit}").decode().strip() != head:
        raise RuntimeError("HEAD changed during verification")
    return head

"""Execute diagnosis schedules on immutable Vepo revisions. See README.md."""
from collections import Counter
from functools import wraps
import json
from pathlib import Path
import re
import subprocess
from uuid import uuid4

from capacity import bits, diagnose


class Refused(RuntimeError):
    """No reusable answer. Never translate this into a clean or faulty bit."""


def require(test, message):
    if not test:
        raise Refused(message)


def full_id(value):
    return isinstance(value, str) and bool(re.fullmatch("[0-9a-f]{64}", value))


def named_cover(legal, pool):
    """Minimum-cardinality cover, disjoint by downward closure."""
    from functools import cache

    @cache
    def solve(left):
        if not left:
            return ()
        first = left & -left
        return min(((m,) + solve(left ^ m) for m in legal
                    if m & first and m & left == m), key=lambda x: (len(x), x))
    return solve(pool)


def guarded(function):
    """Translate malformed native responses and dispatch errors to abstentions."""
    @wraps(function)
    def run(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except (ValueError, TypeError, AttributeError, IndexError, KeyError, OSError) as exc:
            raise Refused(f"{function.__name__}: {exc}") from exc
    return run


@guarded
def decode(document, status, delta, expected):
    """Check the complete receipt before releasing any file diagnostic."""
    require(document.get("tool") == "tree-sitter", "unexpected verifier")
    results = document["results"]
    require(isinstance(results, list) and len(results) == 1, "expected exactly one target")
    result = results[0]
    require(result["delta_id"] == delta and result["draft"] is None, "wrong target")
    files = result["files"]
    require(isinstance(files, list) and len(files) == len(expected), "incomplete receipt")
    labels = {}
    for f in files:
        path = f["path"]
        require(path in expected and path not in labels, "unexpected file")
        require(f["language"] == "Python" and full_id(f["digest"]), "wrong source type")
        require(f["executable"] is expected[path][1], "mode mismatch")
        issue = f["issue"]
        if issue is not None:
            require(isinstance(issue, dict) and isinstance(issue.get("message"), str)
                    and type(issue.get("line")) is int
                    and type(issue.get("byte_column")) is int, "invalid diagnostic")
        labels[path] = int(issue is not None)
    failed = any(labels.values())
    require((result["status"], status) == (("parse_error", 1) if failed else ("clean", 0)),
            "unavailable or inconsistent syntax receipt")
    return labels


class Session:
    """A single deployment of a plan. Use a private store for generated refs."""

    @guarded
    def __init__(self, repo, proposals, legal, *, executable="vepo", env=None):
        self.repo = Path(repo).resolve(strict=True)
        self.executable = executable
        self.env = env
        self.proposals = tuple(proposals)
        self.legal = frozenset(legal)
        self.counts = Counter()
        self.trace = []
        self.refs = []
        self.original = {}
        require((self.repo / ".vepo").is_dir(), "expected a private Vepo repository")
        require(self.proposals and all(type(m) is int and 0 <= m < 1 << len(self.proposals)
                                       for m in self.legal), "invalid mask or portfolio")
        require(0 in self.legal and all(m ^ b in self.legal for m in self.legal
                                       for b in bits(m)), "family must be hereditary")
        for revision, path in self.proposals:
            require(full_id(revision), "full proposal ID required")
            require(isinstance(path, str) and path.endswith(".py") and
                    not path.startswith("-") and "\x00" not in path and "\\" not in path and
                    all(part not in ("", ".", "..") for part in path.split("/")),
                    "expected a relative Python path")
            require(path not in self.original, "duplicate proposal path")
            self.original[path] = self._read(revision, path)

    def _call(self, command, *args):
        self.counts[command] += 1
        result = subprocess.run([self.executable, "-C", str(self.repo), command, *args],
                                cwd=self.repo, env=self.env, capture_output=True)
        if result.returncode and not (command == "syntax" and result.returncode == 1):
            raise Refused(f"{command} exited {result.returncode}: {result.stderr.decode(errors='replace')}")
        return result

    def _read(self, revision, path):
        r = json.loads(self._call("read", revision, path, "--json").stdout)
        require(r["path"] == path and r["delta_id"] == revision, "wrong saved input")
        require(isinstance(r["content"], str) and type(r["executable"]) is bool,
                "missing content or mode")
        return r["content"], r["executable"]

    @guarded
    def probe(self, mask):
        require(type(mask) is int and mask and mask in self.legal, "illegal probe")
        members = [self.proposals[b.bit_length()-1] for b in bits(mask)]
        delta = members[0][0]
        if len(members) > 1:
            name = "foundations-probe-" + uuid4().hex
            self.refs.append(name)
            self._call("compose", *(r for r, _ in members), "--as", name, "--fail-on-conflict")
            transition = json.loads(self._call("op", "log", "--ref", name, "-l", "1", "--json").stdout)
            require(isinstance(transition, list) and len(transition) == 1 and transition[0]["ref_name"] == name
                    and transition[0]["old_delta_id"] is None, "unexpected probe history")
            delta = transition[0]["new_delta_id"]
            require(full_id(delta), "composition missing")
        expected = {path: self.original[path] for _, path in members}
        for path, pair in expected.items():
            require(self._read(delta, path) == pair, "proposal changed in composition")
        self.counts["file_requests"] += len(expected)
        receipt = self._call("syntax", "--delta", delta, "--json", *expected)
        labels = decode(json.loads(receipt.stdout), receipt.returncode, delta, expected)
        self.counts["verified_files"] += len(labels)
        self.counts["bound_targets"] += 1
        fault = sum(b for b, (_, p) in zip(bits(mask), members) if labels[p])
        self.trace.append(dict(mask=mask, delta=delta, faulty=fault))
        return fault

    def named(self, pool):
        """No sparsity promise. Verify each requested path once."""
        require(type(pool) is int and 0 <= pool < 1 << len(self.proposals), "invalid pool")
        require(all(b in self.legal for b in bits(pool)), "unreachable proposal")
        return sum(self.probe(m) for m in named_cover(self.legal, pool))

    @guarded
    def binary(self, waves):
        """Conditional experiment only. Requires at most one faulty proposal."""
        return diagnose(waves, lambda masks: [int(bool(self.probe(m))) for m in masks])

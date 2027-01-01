"""Plan source edits from pinned Python excerpts. Run from a Vepo repository."""
import argparse
import ast
import io
import json
import os
import re
import subprocess
import sys
import tokenize
from bisect import bisect_right
from pathlib import Path

from anchors import translate
from edits import plan
from focus import focus
from windows import render, windows
from wire import compact, encode


def vepo(*args, data=None):
    return subprocess.check_output(
        [os.environ.get("VEPO_BIN", "vepo"), *args], input=data
    )


def _check_path(pin, path):
    if not isinstance(pin, str) or not re.fullmatch("[0-9a-f]{64}", pin):
        raise ValueError("expected a full lowercase Delta ID")
    if (not isinstance(path, str) or not path.endswith(".py") or path.startswith("-")
            or any(p in {"", ".", ".."} for p in path.split("/")) or "\\" in path):
        raise ValueError("expected a canonical repository-relative Python path")


def read(pin, path):
    _check_path(pin, path)
    item = json.loads(vepo("read", pin, path, "--json"))
    if item["delta_id"] != pin or item["path"] != path:
        raise ValueError("unexpected source binding")
    return item["content"]


def _encoding(raw):
    lines = raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return tokenize.detect_encoding(io.BytesIO(lines).readline)


def excerpts(source, roots, overhead):
    raw = source.encode("utf-8")
    encoding, _ = _encoding(raw)
    if encoding not in ("utf-8", "utf-8-sig", "ascii"):
        raise ValueError("only UTF-8 Python sources are supported")
    raw.decode(encoding)
    parsed = source.removeprefix("\ufeff")
    required = list(focus(parsed, roots))
    tree = ast.parse(parsed)
    # A parenthesized decorator expression can start several lines after @.
    normalized = parsed.replace("\r\n", "\n").replace("\r", "\n")
    marks = [t.start[0] for t in tokenize.generate_tokens(io.StringIO(normalized).readline)
             if t.string == "@" and not t.line[:t.start[1]].strip()]
    selected = {last for _, last in required}
    # Import blocks and module documentation are common edit sites.
    for i, node in enumerate(tree.body):
        if getattr(node, "decorator_list", ()) and node.end_lineno in selected:
            first = node.decorator_list[0].lineno
            index = bisect_right(marks, first) - 1
            if index < 0:
                raise ValueError("cannot locate the opening decorator")
            required.append((marks[index], node.end_lineno))
        if isinstance(node, (ast.Import, ast.ImportFrom)) or (
            i == 0 and isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
        ):
            required.append((node.lineno, node.end_lineno))
    # Map Python physical line numbers to splitlines indices. Extra Unicode
    # separators in a comment or literal must not expose unrelated statements.
    bounds = [0]
    for line in normalized.split("\n"):
        bounds.append(bounds[-1] + len((line + "\n").splitlines(keepends=True)))
    required = [(bounds[a - 1] + 1, bounds[b]) for a, b in required]
    if overhead is None:
        return compact(source, required)
    return render(source, windows(source, required, overhead))


def _guards(pin, targets):
    if not isinstance(pin, str) or not re.fullmatch("[0-9a-f]{64}", pin):
        raise ValueError("expected a full lowercase Delta ID")
    for path in targets:
        _check_path(pin, path)
    report = json.loads(vepo("syntax", "--json", "--delta", pin, *targets))
    row, = report["results"]
    if (row["delta_id"] != pin or row["status"] != "clean" or row.get("draft") is not None
            or [f["path"] for f in row["files"]] != list(targets)):
        raise ValueError("expected a clean, pinned source report")
    guards = {}
    for f in row["files"]:
        if f["issue"] is not None or not re.fullmatch("[0-9a-f]{64}", f["digest"]):
            raise ValueError("invalid syntax receipt")
        guards[f["path"]] = f["digest"]
    return guards


def _snapshot(pin, targets, overhead):
    if overhead is not None and (type(overhead) is not int or overhead < 0):
        raise ValueError("nonnegative byte overhead required")
    if not isinstance(targets, dict) or not targets:
        raise ValueError("supply a path-to-roots object")
    result = {}
    sources = {}
    guards = _guards(pin, targets)
    for path, roots in targets.items():
        if not isinstance(roots, list) or not roots or not all(isinstance(x, str) for x in roots):
            raise ValueError("each file needs a nonempty list of names")
        source = read(pin, path)
        sources[path] = source
        result[path] = excerpts(source, roots, overhead)
    return {"pin": pin, "targets": targets, "overhead": overhead,
            "guards": guards, "windows": result}, sources


def packet(pin, targets, overhead=None):
    return _snapshot(pin, targets, overhead)[0]


def _validate(bundle):
    fresh, sources = _snapshot(bundle["pin"], bundle["targets"], bundle["overhead"])
    if json.dumps(fresh, sort_keys=True) != json.dumps(bundle, sort_keys=True):
        raise ValueError("packet does not match the pinned excerpts")
    return fresh, sources


def resolve(sources, filename):
    if filename in sources:
        return filename
    matches = [p for p in sources if p.rsplit("/", 1)[-1] == filename]
    if len(matches) != 1:
        raise ValueError("unknown or ambiguous filename")
    return matches[0]


def prepare(bundle, requests):
    """Recompute all excerpts against the exact pin before validating any edits."""
    fresh, sources = _validate(bundle)
    if not isinstance(requests, list) or not requests:
        raise ValueError("supply a nonempty array of replacements")
    for item in requests:
        if not isinstance(item, (tuple, list)) or len(item) != 3 or not all(
            isinstance(field, str) for field in item
        ):
            raise ValueError("expected a path, old text and new text")
        filename, old, _ = item
        path = resolve(sources, filename)
        if not any(old in text for _, _, text in fresh["windows"][path]):
            raise ValueError("search text must be visible in one excerpt")
    changes = plan(sources, requests)
    for path, content in changes:
        raw = content.encode("utf-8")
        encoding, _ = _encoding(raw)
        if encoding not in ("utf-8", "utf-8-sig", "ascii"):
            raise ValueError("replacement must preserve UTF-8 decoding")
        compile(raw, path, "exec", dont_inherit=True)
    return [{"path": path, "content": content, "expected_digest": fresh["guards"][path]} for path, content in changes]


def apply(ref, bundle, requests):
    if not ref or ref.startswith("-"):
        raise ValueError("supply a named target")
    changes = prepare(bundle, requests)
    return vepo("edit", ref, "--expected-delta-id", bundle["pin"], "--batch", "-",
                data=json.dumps(changes).encode())


def suggest(bundle, current):
    """Locate original excerpts, without authorizing edits or advancing any cursor."""
    pin = bundle["pin"]
    fresh, sources = _validate(bundle)
    _guards(current, fresh["targets"])
    result = {}
    for p, rows in fresh["windows"].items():
        result[p] = translate(sources[p], read(current, p), [(a, b) for a, b, _ in rows])
    return {"original": pin, "current": current, "suggested_ranges": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    show = commands.add_parser("show")
    show.add_argument("pin")
    show.add_argument("targets", help="JSON object mapping repo paths to lists of root names")
    show.add_argument("--overhead", type=int, help="fixed overhead model instead of compact JSON")
    for action in ("plan", "apply", "suggest"):
        sub = commands.add_parser(action)
        sub.add_argument("packet", type=Path)
        if action == "apply":
            sub.add_argument("ref")
        if action == "suggest":
            sub.add_argument("current")
    args = parser.parse_args()
    if args.action == "show":
        result = packet(args.pin, json.loads(args.targets), args.overhead)
    else:
        with args.packet.open(encoding="utf-8") as stream:
            bundle = json.load(stream)
        if args.action == "suggest":
            result = suggest(bundle, args.current)
        elif args.action == "apply":
            sys.stdout.buffer.write(apply(args.ref, bundle, json.load(sys.stdin)))
            return
        else:
            result = prepare(bundle, json.load(sys.stdin))
    sys.stdout.buffer.write(encode(result) + b"\n")


if __name__ == "__main__":
    main()

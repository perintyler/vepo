"""Route only uniquely owned Python bodies, entirely inside disposable repositories."""

import ast
import json
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from delta_experiments import fixture, pins

FILE = "shop.py"


class Refused(Exception):
    pass


def fresh():
    return "trial-" + uuid4().hex


def snapshot(cli, delta):
    # Export only inside the fixture. Tree object IDs include all paths, modes and bytes.
    commit = json.loads(cli("export", delta, "--branch", fresh(), "--json"))["commit"]
    return cli.git("rev-parse", commit + "^{tree}"), cli.git("show", commit + ":" + FILE)


@dataclass(frozen=True)
class Declaration:
    header: bytes
    body: bytes
    node: ast.FunctionDef = field(compare=False)


def declarations(source):
    """This adapter supports unique, undecorated, one-line functions only."""
    if "\r" in source.replace("\r\n", ""):
        raise Refused("Unsupported line endings")
    result = {}
    try:
        module = ast.parse(source)
    except SyntaxError as error:
        raise Refused("Invalid source") from error
    for node in module.body:
        if (
            not isinstance(node, ast.FunctionDef)
            or node.decorator_list
            or node.name in result
            or node.lineno != node.end_lineno
        ):
            raise Refused("Unsupported declaration")
        # AST columns count UTF-8 bytes. The first statement follows the entire
        # signature, including annotations, defaults and the suite delimiter.
        text = ast.get_source_segment(source, node).encode()
        start = node.body[0].col_offset - node.col_offset
        result[node.name] = Declaration(text[:start], text[start:], node)
    return result


def replace_bodies(source, before, after, names):
    # Keep physical lines intact, including form feeds, comments and trailing space.
    lines = source.encode().split(b"\n")
    for name in names:
        node = before[name].node
        line = lines[node.lineno - 1]
        start, end = node.body[0].col_offset, node.end_col_offset
        lines[node.lineno - 1] = line[:start] + after[name].body + line[end:]
    return b"\n".join(lines)


def owners_for(report, original, parents):
    by_id = {digest: name for name, digest in parents.items()}
    rows = report["parents"]
    if (
        report["delta_id"] != original
        or report["parent_count"] != len(parents)
        or len(rows) != len(parents)
        or len(by_id) != len(rows)
        or {row["parent_delta_id"] for row in rows} != set(by_id)
    ):
        raise Refused("Incomplete parent evidence")
    owners = {}
    for row in rows:
        if row["altered"] or row["dropped"]:
            raise Refused("Non-retained parent edit")
        for key in row["retained"]:
            owners.setdefault(key, set()).add(by_id[row["parent_delta_id"]])
    return owners


def require_current(cli, parents):
    now = pins(cli)
    if any(now.get(name) != digest for name, digest in parents.items()):
        raise Refused("Source ref moved")


def route(cli, original, parents, edited, requested):
    require_current(cli, parents)
    report = json.loads(cli("diff", original, "--integration"))
    owners = owners_for(report, original, parents)
    _, baseline = snapshot(cli, original)
    target_tree, target = snapshot(cli, edited)
    old, new = declarations(baseline), declarations(target)
    changed = {name for name in old if old[name] != new.get(name)}
    if old.keys() != new.keys() or changed != set(requested):
        raise Refused("Unexpected declaration edits")

    proposals, joint = {}, []
    for name in sorted(changed):
        if old[name].header != new[name].header:
            raise Refused("Signature changed")
        refs = owners.get(f"{FILE}::decl:{name}#body", set())
        if len(refs) == 1:
            proposals.setdefault(next(iter(refs)), []).append(name)
        else:
            joint.append(name)
    if replace_bodies(baseline, old, new, changed) != target.encode():
        raise Refused("Edits outside function bodies")

    def amend(digest, names):
        if not names:
            return digest
        trial = fresh()
        cli("fork", digest, trial)
        _, source = snapshot(cli, digest)
        before = declarations(source)
        for name in names:
            if before.get(name) != old[name]:
                raise Refused("Parent body differs")
        replacement = replace_bodies(source, before, new, names)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / FILE
            path.write_bytes(replacement)
            cli("edit", trial, FILE, "--file", str(path))
        after_id = pins(cli)[trial]
        _, updated = snapshot(cli, after_id)
        if updated.encode() != replacement or declarations(updated) != {
            **before,
            **{n: new[n] for n in names},
        }:
            raise Refused("Wrong declaration changed")
        return after_id

    copies = {n: amend(d, proposals.get(n)) for n, d in parents.items()}
    combined = fresh()
    cli("compose", *copies.values(), "--as", combined, "--fail-on-conflict")
    final = amend(pins(cli)[combined], joint)
    if snapshot(cli, final)[0] != target_tree:
        raise Refused("Full tree mismatch")
    require_current(cli, parents)
    return copies, joint, final


def rejects(fn, *args):
    try:
        fn(*args)
    except Refused:
        return
    raise AssertionError("Invalid proposal accepted")


def exercise(root, shared):
    source = (
        "\f\ndef tax(): return 30\n\ndef price(x: int): return 10\n\ndef shipping(): return 20\n"
    )
    cli = fixture(root, shutil.which("vepo"), {FILE: source, "meta": "m0\n"})
    for name in ("A", "B"):
        cli("fork", "old", name)
    cli("edit", "A", FILE, "--replace", "10", "--with", "11")
    if shared:
        cli("edit", "B", FILE, "--replace", "10", "--with", "11")
    cli("edit", "B", FILE, "--replace", "20", "--with", "21")
    refs = pins(cli)
    parents = {n: refs[n] for n in ("A", "B")}
    cli("compose", *parents.values(), "--as", "original", "--fail-on-conflict")
    original = pins(cli)["original"]

    def preview(price=12, shipping=21, tax=30, suffix="", annotation="int"):
        # An independent reviewer supplies a complete file, without using the router.
        target = root / "review.py"
        target.write_text(
            f"\f\ndef tax(): return {tax}\n\ndef price(x: {annotation}): return {price}\n\n"
            f"def shipping(): return {shipping}\n" + suffix
        )
        name = fresh()
        cli("fork", original, name)
        cli("edit", name, FILE, "--file", str(target))
        return pins(cli)[name]

    copies, joint, _ = route(cli, original, parents, preview(shipping=22), ["price", "shipping"])
    assert joint == (["price"] if shared else [])
    assert (copies["A"] == parents["A"]) == shared
    # Check each parent's bytes independently of the recomposed tree.
    assert snapshot(cli, copies["A"])[1] == source.replace("10", "11" if shared else "12")
    expected_b = source.replace("20", "22").replace("10", "11" if shared else "10")
    assert snapshot(cli, copies["B"])[1] == expected_b
    if shared:
        return

    single = preview()
    copies, _, _ = route(cli, original, parents, single, ["price"])
    assert copies["B"] == parents["B"]
    report = json.loads(cli("diff", original, "--integration"))
    report["parents"].pop()
    rejects(owners_for, report, original, parents)
    rejects(route, cli, original, parents, preview(price=11, tax=31), ["price"])
    rejects(route, cli, original, parents, preview(price=11, annotation="float"), ["price"])
    rejects(route, cli, original, parents, preview(price="11 "), ["price"])
    rejects(route, cli, original, parents, preview(price="12 "), ["price"])
    rejects(route, cli, original, parents, preview(suffix="\n"), ["price"])
    cli("fork", single, "removed")
    cli("rm", "removed", "meta")
    rejects(route, cli, original, parents, pins(cli)["removed"], ["price"])
    cli("edit", "A", "meta", "--replace", "m0", "--with", "m1")
    rejects(route, cli, original, parents, single, ["price"])


if __name__ == "__main__":
    for shared in (False, True):
        with tempfile.TemporaryDirectory() as directory:
            exercise(Path(directory).resolve(), shared)
    print("Full-tree round trips passed for single, split and joint reviews")

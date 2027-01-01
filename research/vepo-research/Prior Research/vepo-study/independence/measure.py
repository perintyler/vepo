"""Capture and analyze Vepo contribution, revision and check evidence (Python 3.11+)."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib


ROLES = ("watch", "plan", "docs", "handoff", "restart", "virtual")
ROLE_REFS = tuple("ci66-" + role for role in ROLES)
STAGES = ("ci66-g4", "ci66-safe", "ci66-isolation-011156")
HISTORICAL_REFS = ROLE_REFS + STAGES
FLOW = "crates/vepo-mcp/src/flow.rs"
PLAN = "crates/vepo-mcp/src/flow/plan.rs"
OP_LINE = re.compile(r"^  \[(T\d+)\] (.+?) :: (.+)$")
DEPENDENCY_KINDS = ("dependencies", "dev-dependencies", "build-dependencies")

# These queries check source cites. The edges are interpretations of the matches.
CONTRACTS = (
    ("watch", "plan", FLOW, "self.plan.watch_ms"),
    ("docs", "watch", "examples/integration/README.md", '"watch_ms":'),
    ("docs", "plan", "examples/integration/README.md", '"virtual_compute":'),
    ("restart", "watch", "examples/integration/watch.py", "watch_ms=WATCH_MS"),
    ("restart", "plan", "examples/integration/watch.py", "watch_ms=WATCH_MS"),
    ("virtual", "watch", "examples/integration/virtual_watch.py", '"watch_ms":'),
    ("virtual", "plan", "examples/integration/virtual_watch.py", '"virtual_compute":'),
)


def run(*argv, input_text=None, env=None):
    result = subprocess.run(
        argv, input=input_text, capture_output=True, text=True, check=False,
        timeout=180, env=env,
    )
    if result.returncode:
        raise RuntimeError(f"{argv}: {result.returncode}\n{result.stderr}")
    return result.stdout


def commands(binary):
    def command(*argv, **kwargs):
        return run(binary, *argv, **kwargs)

    return command


def parallel(keys, fetch):
    keys = list(keys)
    with ThreadPoolExecutor(max_workers=6) as workers:
        return dict(zip(keys, workers.map(fetch, keys), strict=True))


def delta_text(vepo, revision, path):
    reply = json.loads(vepo("read", revision, path, "--json"))
    if reply["delta_id"] != revision or reply["path"] != path:
        raise ValueError(f"read returned a different revision or path: {revision}/{path}")
    return reply["content"]


def operations(vepo, revision):
    header, *lines = vepo("diff", revision, "--ops-only").splitlines()
    matches = [OP_LINE.fullmatch(line) for line in lines]
    declared = re.search(r"\((\d+) ops, (\d+) conflicts\)", header)
    if not declared or any(match is None for match in matches):
        raise ValueError(f"unexpected diff format for {revision}: {header}")
    if int(declared[1]) != len(matches):
        raise ValueError(f"incomplete op list for {revision}")
    return [dict(zip(("tier", "path", "key"), match.groups(), strict=True))
            for match in matches]


def review(vepo, revision):
    result = json.loads(vepo("diff", revision, "--integration"))
    if result["delta_id"] != revision:
        raise ValueError(f"unexpected integration review revision {result['delta_id']}")
    return {
        "parent_count": result["parent_count"],
        "parents": [{
            "id": parent["parent_delta_id"], "retained": len(parent["retained"]),
            "altered": parent["altered"], "dropped": parent["dropped"],
        } for parent in result["parents"]],
    }


def patch_signature(vepo, revision, path):
    lines = vepo("diff", revision, path).splitlines()
    first_hunk = next(i for i, line in enumerate(lines) if line.startswith("@@"))
    changed = [line for line in lines[first_hunk:] if line.startswith(("+", "-"))]
    keys = [match[3] for line in lines[:first_hunk] if (match := OP_LINE.fullmatch(line))]
    digest = hashlib.sha256(json.dumps(changed).encode("utf-8")).hexdigest()
    return {"revision": revision, "path": path, "keys": keys, "changed_line_digest": digest,
            "changed_line_count": len(changed)}


def ref_history(vepo, name, revision, limit):
    events = json.loads(vepo("op", "log", "--ref", name, "-l", str(limit), "--json"))
    if not events or events[0]["new_delta_id"] != revision:
        raise ValueError(f"{name} moved during capture, or its head event is unavailable")
    for newer, older in zip(events, events[1:]):
        if newer["old_delta_id"] != older["new_delta_id"] or newer["id"] <= older["id"]:
            raise ValueError(f"discontinuous ref log for {name}")
    return {
        "events": events,
        "starts_with_creation": (
            events[-1]["old_delta_id"] is None and events[-1]["action"] == "create"
        ),
    }


def parser_receipts(vepo, revisions):
    # One path per request makes a parser execution attributable to the exact path.
    requests = [(revision, path) for revision in revisions for path in (FLOW, PLAN)]
    raw = vepo(
        "syntax", "--stream",
        input_text="".join(json.dumps({"deltas": [d], "paths": [p]}) + "\n"
                           for d, p in requests),
    )
    receipts = []
    for (revision, path), line in zip(requests, raw.splitlines(), strict=True):
        reply = json.loads(line)
        result, = reply["report"]["results"]
        file, = result["files"]
        if (result["delta_id"], file["path"]) != (revision, path):
            raise ValueError(f"unexpected syntax response for {revision}/{path}")
        receipts.append({
            "delta": revision, "path": path, "status": result["status"],
            "parses": reply["parses"], "digest": file["digest"],
            "executable": file["executable"], "language": file["language"],
        })
    return receipts


def dependency_names(manifest, inherited):
    tables = [manifest, *manifest.get("target", {}).values()]
    names = set()
    for table in tables:
        for kind in DEPENDENCY_KINDS:
            for name, entry in table.get(kind, {}).items():
                if isinstance(entry, dict) and entry.get("workspace"):
                    entry = inherited[name]
                names.add(entry.get("package", name) if isinstance(entry, dict) else name)
    return names


def check_selection(vepo, revision, role_paths):
    # check-select.py uses only dependency names and manifest paths from Cargo metadata.
    # Reconstruct those fields from the exact virtual manifests, then run the real selector.
    workspace = tomllib.loads(delta_text(vepo, revision, "Cargo.toml"))["workspace"]
    manifests = {member: tomllib.loads(delta_text(vepo, revision, member + "/Cargo.toml"))
                 for member in workspace["members"]}
    root = Path.cwd()
    packages = [{
        "name": manifest["package"]["name"], "manifest_path": str(root / member / "Cargo.toml"),
        "dependencies": [{"name": name} for name in
                         sorted(dependency_names(manifest, workspace.get("dependencies", {})))],
    } for member, manifest in manifests.items()]
    names = {package["name"] for package in packages}
    edges = sorted([package["name"], dep["name"]] for package in packages
                   for dep in package["dependencies"] if dep["name"] in names)
    selector = delta_text(vepo, revision, "scripts/check-select.py")
    selections = {}
    for name, paths in role_paths.items():
        stdout = run(sys.executable, "-IB", "-c", selector, env={
            **os.environ, "CHECK_ALL_FLAG": "", "CHANGED_PATHS": "\n".join(paths),
            "ROOT_DIR": str(root), "META_JSON": json.dumps({"packages": packages}),
        })
        lines = stdout.splitlines()
        if len(lines) < 2 or not lines[0].startswith("CLIPPY=") or not lines[1].startswith("TEST="):
            raise ValueError("unexpected check-select.py output")
        selections[name] = {
            "fmt": True,
            "clippy": lines[0].removeprefix("CLIPPY=").split(),
            "test": lines[1].removeprefix("TEST=").split(),
        }
    return {"revision": revision, "workspace_dependency_edges": edges, "selections": selections}


def fixture_receipt(vepo, binary, revision):
    path = "examples/integration/watch.py"
    script = delta_text(vepo, revision, path)
    # The pinned watch fixture owns a disposable /tmp Git repo and its Vepo data.
    output = run(sys.executable, "-IB", "-c", script, str(Path(binary).resolve()))
    result = json.loads(output)
    return {"source_revision": revision, "script": path, **result}


def capture(binary, wave_refs, limit, fixture, collaboration):
    resolved = shutil.which(binary)
    if resolved is None:
        raise ValueError(f"Vepo binary is unavailable: {binary}")
    binary = str(Path(resolved).resolve())
    with open(binary, "rb") as executable:
        binary_digest = hashlib.file_digest(executable, "sha256").hexdigest()
    vepo = commands(binary)
    status = json.loads(vepo("status", "--json"))
    names = HISTORICAL_REFS + tuple(wave_refs)
    entries = {entry["name"]: entry for entry in status["deltas"]}
    heads = {name: {field: entries[name][field] for field in
                    ("id", "base_oid", "ops", "conflicts", "landed")} for name in names}
    if len({heads[name]["base_oid"] for name in ROLE_REFS}) != 1:
        raise ValueError("original heads do not share one base")
    histories = parallel(names, lambda name: ref_history(vepo, name, heads[name]["id"], limit))
    revisions = {delta for history in histories.values() for event in history["events"]
                 for delta in (event["old_delta_id"], event["new_delta_id"]) if delta}
    reviews = parallel(sorted(revisions), lambda revision: review(vepo, revision))
    operations_by_id = parallel(sorted({row["id"] for row in heads.values()}),
                                lambda revision: operations(vepo, revision))
    original = next(event["old_delta_id"] for event in histories["ci66-g4"]["events"]
                    if event["new_delta_id"] == heads["ci66-g4"]["id"])
    if set(parent["id"] for parent in reviews[original]["parents"]) != {
        heads[name]["id"] for name in ROLE_REFS
    }:
        raise ValueError("original integration does not pin all selected contribution heads")

    paths = {name: sorted({op["path"] for op in operations_by_id[heads[name]["id"]]})
             for name in ROLE_REFS}
    revisions = [original, *(heads[name]["id"] for name in STAGES)]
    revisions.append(revisions[-1])
    safe = heads["ci66-safe"]["id"]
    latest = heads[STAGES[-1]]
    target = status["target_oid"]
    target_overlap = None
    if target:
        changed = set(run("git", "diff", "--name-only", latest["base_oid"], target, "--").splitlines())
        candidate = {op["path"] for op in operations_by_id[latest["id"]]}
        target_overlap = {
            "base": latest["base_oid"], "target": target, "candidate_path_count": len(candidate),
            "target_changed_path_count": len(changed), "shared_paths": sorted(candidate & changed),
        }
    contracts = []
    for consumer, supplier, path, needle in CONTRACTS:
        revision = heads["ci66-" + consumer]["id"]
        matches = [{"line": i, "text": line.strip()}
                   for i, line in enumerate(delta_text(vepo, revision, path).splitlines(), 1)
                   if needle in line]
        if not matches:
            raise ValueError(f"source dependency evidence missing from {revision}/{path}")
        contracts.append({"consumer": "ci66-" + consumer, "supplier": "ci66-" + supplier,
                          "path": path, "revision": revision, "matches": matches})
    return {
        "schema": 1,
        "local_git": {"head": status["head"], "target_ref": status["target_ref"],
                      "target_oid": status["target_oid"]},
        "heads": heads, "wave_refs": wave_refs, "histories": histories,
        "binary": {"version": vepo("--version").strip(), "sha256": binary_digest},
        "collaboration": collaboration,
        "reviews": reviews, "operations": operations_by_id, "original_composition": original,
        "target_overlap": target_overlap,
        "rebase_doc_patch": [
            patch_signature(vepo, revision, "docs/AGENT_DRAFTS.md")
            for revision in (original, heads["ci66-g4"]["id"])
        ],
        "syntax": parser_receipts(vepo, revisions),
        "check_selection": check_selection(vepo, original, paths),
        "inferred_contracts": contracts,
        "synthetic_fixture": fixture_receipt(vepo, binary, safe) if fixture else None,
    }


def analyze(evidence):
    heads = evidence["heads"]
    role_paths = {}
    role_ops = {}
    for name in ROLE_REFS:
        ops = evidence["operations"][heads[name]["id"]]
        role_paths[name] = {op["path"] for op in ops}
        role_ops[name] = {(op["path"], op["key"]) for op in ops}

    pair_overlaps = []
    selections = evidence["check_selection"]["selections"]
    for left, right in combinations(ROLE_REFS, 2):
        pair_overlaps.append({
            "roles": [left, right],
            "paths": sorted(role_paths[left] & role_paths[right]),
            "keys": sorted(role_ops[left] & role_ops[right]),
            "test_crates": sorted(set(selections[left]["test"]) & set(selections[right]["test"])),
        })

    def density(key):
        linked = sum(bool(pair[key]) for pair in pair_overlaps)
        return {"linked": linked, "possible": len(pair_overlaps), "fraction": linked / len(pair_overlaps)}

    original = evidence["original_composition"]
    syntax = evidence["syntax"]
    original_review = evidence["reviews"][original]
    finished = max(datetime.fromisoformat(evidence["histories"][name]["events"][0]["timestamp"])
                   for name in ROLE_REFS)
    composed = datetime.fromisoformat(next(event["timestamp"] for event in
        evidence["histories"]["ci66-g4"]["events"] if event["new_delta_id"] == original))
    stages = [heads[name]["id"] for name in STAGES]
    return {
        "original_composition": original,
        "recorded_ref_events": {name: len(row["events"]) for name, row in evidence["histories"].items()},
        "incomplete_ref_histories": [name for name, row in evidence["histories"].items()
                                     if not row["starts_with_creation"]],
        "unavailable_parent_reviews": {
            revision: row["parent_count"] - len(row["parents"])
            for revision, row in evidence["reviews"].items()
            if row["parent_count"] != len(row["parents"])
        },
        "role_footprints": {name: {"paths": len(role_paths[name]), "keys": len(role_ops[name]),
                                   "test_crates": selections[name]["test"]} for name in ROLE_REFS},
        "pair_overlap": pair_overlaps,
        "projected_pair_density": {key: density(key) for key in ("paths", "keys", "test_crates")},
        "structurally_disjoint_pairs": sum(not pair["keys"] for pair in pair_overlaps),
        "seconds_last_role_ref_event_to_composition_binding": (composed - finished).total_seconds(),
        "composition_review": original_review,
        "rebase_review": evidence["reviews"][stages[0]],
        "rebase_doc_patch": evidence["rebase_doc_patch"],
        "stage_parent_op_changes": {name: {
            "altered": sum(len(parent["altered"]) for parent in evidence["reviews"][heads[name]["id"]]["parents"]),
            "dropped": sum(len(parent["dropped"]) for parent in evidence["reviews"][heads[name]["id"]]["parents"]),
        } for name in STAGES},
        "parser_requests": len(syntax), "parser_executions": sum(row["parses"] for row in syntax),
        "unique_parser_inputs": len({(row["language"], row["digest"]) for row in syntax}),
        "syntax_results": syntax,
        "target_overlap": evidence["target_overlap"],
        "inferred_contract_pair_count": len({
            frozenset((edge["consumer"], edge["supplier"]))
            for edge in evidence["inferred_contracts"]
        }),
        "unknown": {
            "historical_role_to_actor": None,
            "historical_model_tokens_and_effort": None,
            "historical_exact_check_invocations": None,
            "historical_accepted_functional_outcomes": None,
            "historical_human_active_minutes_and_handoffs": None,
        },
    }


def hypergraph(evidence):
    edges = []

    def add(kind, provenance, inputs, outputs, receipt):
        edges.append({"kind": kind, "provenance": provenance, "inputs": inputs,
                      "outputs": outputs, "receipt": receipt})

    for ref, history in evidence["histories"].items():
        for event in history["events"]:
            inputs = [f"ref:{ref}"]
            if event["old_delta_id"]:
                inputs.append(f"delta:{event['old_delta_id']}")
            outputs = [f"ref-event:{event['id']}"]
            if event["new_delta_id"]:
                outputs.append(f"delta:{event['new_delta_id']}")
            add("ref_transition", "observed", inputs, outputs, event)
    for revision, row in evidence["reviews"].items():
        if row["parents"]:
            add("delta_parents", "observed",
                [f"delta:{parent['id']}" for parent in row["parents"]],
                [f"delta:{revision}"], row)
    seen_footprints = set()
    for head in evidence["heads"].values():
        revision = head["id"]
        if revision in seen_footprints:
            continue
        seen_footprints.add(revision)
        for op in evidence["operations"][revision]:
            add("operation_footprint", "observed", [f"delta:{revision}"],
                [f"path:{op['path']}", f"op:{head['base_oid']}:{op['path']}::{op['key']}"], op)
    graph = evidence["check_selection"]
    for consumer, supplier in graph["workspace_dependency_edges"]:
        add("cargo_manifest_dependency", "declared", [f"crate:{supplier}"],
            [f"crate:{consumer}"], {"revision": graph["revision"]})
    for name, selection in graph["selections"].items():
        add("check_selection", "derived", [f"delta:{evidence['heads'][name]['id']}"],
            ["check:fmt", *(f"check:clippy:{crate}" for crate in selection["clippy"]),
             *(f"check:test:{crate}" for crate in selection["test"])],
            {"selector_revision": graph["revision"], "scope": "selection_only"})
    for index, step in enumerate(evidence["syntax"]):
        add("parser_receipt", "observed", [f"delta:{step['delta']}", f"path:{step['path']}",
            f"source:{step['language']}:{step['digest']}"], [f"parser-request:{index}"], step)
    for claim in evidence["inferred_contracts"]:
        add("feature_contract", "inferred", [f"ref:{claim['supplier']}"],
            [f"ref:{claim['consumer']}"], claim)
    patch = evidence["rebase_doc_patch"]
    add("rebase_patch_comparison", "derived",
        [f"delta:{side['revision']}" for side in patch],
        [f"path:{patch[0]['path']}"], patch)
    if target := evidence["target_overlap"]:
        add("local_target_path_overlap", "derived",
            [f"git:{target['base']}", f"git:{target['target']}",
             f"delta:{evidence['heads'][STAGES[-1]]['id']}"],
            ["local-target:changed-paths"], target)
    collaboration = evidence["collaboration"]
    for item in collaboration.get("assignments", []):
        add("agent_assignment", "collaboration_record",
            [f"actor:{item['assigner']}"], [f"actor:{item['actor']}", f"ref:{item['ref']}"], item)
    for item in collaboration.get("messages", []):
        add("agent_message", "collaboration_record",
            [f"actor:{item['sender']}"], [f"actor:{item['recipient']}"], item)
    fixture = evidence["synthetic_fixture"]
    if fixture:
        add("synthetic_watch_fixture", "observed",
            [f"delta:{fixture['source_revision']}", *(
                f"synthetic-delta:{revision}" for revision in fixture["ids"].values()
            )], ["synthetic:watch-fixture"], fixture)
    return {"schema": 1, "edges": edges}


def write_json(path, payload):
    Path(path).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    collect = commands.add_parser("capture")
    collect.add_argument("--vepo", required=True)
    collect.add_argument("--out", required=True)
    collect.add_argument("--ref-log-limit", type=int, default=100)
    collect.add_argument("--wave-ref", action="append", default=[])
    collect.add_argument("--fixture", action="store_true")
    collect.add_argument("--collaboration", help="optional recorded assignment and message metadata")
    report = commands.add_parser("analyze")
    report.add_argument("evidence")
    report.add_argument("--summary", required=True)
    report.add_argument("--graph", required=True)
    args = parser.parse_args()
    if args.operation == "capture":
        if args.ref_log_limit < 1:
            parser.error("--ref-log-limit must be positive")
        collaboration = json.loads(Path(args.collaboration).read_text()) if args.collaboration else {}
        write_json(args.out, capture(args.vepo, args.wave_ref, args.ref_log_limit, args.fixture,
                                     collaboration))
    else:
        evidence = json.loads(Path(args.evidence).read_text())
        if evidence["schema"] != 1:
            parser.error("unsupported evidence schema")
        write_json(args.summary, analyze(evidence))
        write_json(args.graph, hypergraph(evidence))


if __name__ == "__main__":
    main()

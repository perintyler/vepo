"""Joint replay. python3.13 -B ancestry.py /absolute/path/to/vepo > result.json

Run each build separately. Compare normalized reports under observations,
retaining the evidence section for mapping and build identity. No live store.
"""
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter, deque
from contextlib import closing
from pathlib import Path


def planner_counts(db, inputs):
    """Model only round 1 core queries. No inference about elapsed work."""
    parents = {}
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as conn:
        for child, parent in conn.execute("SELECT delta_id, parent_id FROM delta_parents"):
            parents.setdefault(child, []).append(parent)
    old, shared = Counter(), Counter()

    def walk(roots, cost, stop=None):
        seen = set(roots)
        todo = deque(seen)
        while todo:
            v = todo.popleft()
            ps = parents.get(v, ())
            cost["queries"] += 1
            cost["returned_edges"] += len(ps)
            for p in ps:
                if p == stop:
                    return True
                if p not in seen:
                    todo.append(p)
                    seen.add(p)
        return False

    heads = []
    for i, x in enumerate(inputs):
        for j, y in enumerate(inputs):
            if (x == y and j < i) or (x != y and walk([y], old, x)):
                break
        else:
            heads.append(x)
    if len(heads) > 1:
        for h in heads:
            walk([h], old)
    if len(set(inputs)) > 1:
        walk(inputs, shared)
    return {"pairwise": dict(old), "round1": dict(shared), "heads": heads}


def fixture(exe, repair):
    with tempfile.TemporaryDirectory(prefix="joint-ancestry-") as tmp:
        root = Path(tmp)
        env = dict(PATH=os.environ["PATH"], HOME=tmp, GIT_CONFIG_NOSYSTEM="1",
                   GIT_AUTHOR_DATE="2026-01-01T00:00:00Z",
                   GIT_COMMITTER_DATE="2026-01-01T00:00:00Z", LC_ALL="C")
        calls = Counter()
        ids, evidence, results = {}, {}, {}
        path = "case.ts"

        def run(*args, data="", observe=False):
            calls[args[1] if args[0] == exe else "git"] += 1
            p = subprocess.run(args, cwd=root, env=env, input=data, text=True,
                               capture_output=True, timeout=30)
            if observe:
                try:
                    body = json.loads(p.stdout)
                except json.JSONDecodeError:
                    body = p.stdout
                return dict(exit=p.returncode, stdout=body, stderr=p.stderr)
            if p.returncode:
                raise RuntimeError(args, p.returncode, p.stdout, p.stderr)
            return p.stdout

        def pin(ref):
            entry, = json.loads(run(exe, "op", "log", "--ref", ref, "-l", "1", "--json"))
            return entry["new_delta_id"]

        def edit(ref, text):
            run(exe, "edit", ref, path, "--expected-delta-id", pin(ref), "--stdin", data=text)
            ids[ref] = pin(ref)

        def join(ref, names, expected, conflict=False):
            inputs = [ids[n] for n in names]
            counts = planner_counts(root / ".vepo" / "vepo.db", inputs)
            run(exe, "compose", *inputs, "--as", ref)
            ids[ref] = pin(ref)
            read = json.loads(run(exe, "read", ids[ref], path, "--json"))
            records = json.loads(run(exe, "conflicts", ids[ref], "--json"))
            syntax = run(exe, "syntax", "--delta", ids[ref], "--json", path, observe=True)
            assert read["delta_id"] == ids[ref] and not read["executable"]
            assert read["content"] == expected, (ref, read)
            assert len(records) == int(conflict), (ref, records)
            if conflict:
                unavailable, = syntax["stdout"]["results"]
                assert syntax["exit"] == 2 and unavailable["status"] == "unavailable"
                assert "unresolved conflicts" in unavailable["error"]
                rec, = records
                assert rec["key"] == "decl:s#body"
                assert sorted(side["delta_id"] for side in rec["sides"]) == sorted([ids["L"], ids["R"]])
                evidence[ref] = rec["id"]
                # Conflict-side order depends on actual ID ordering. Preserve
                # the sequence and explicit labels for numeric side selection.
            else:
                assert syntax["exit"] == 0 and isinstance(syntax["stdout"], dict), syntax
                parsed, = syntax["stdout"]["results"]
                assert parsed["status"] == "clean" and parsed["files"][0]["issue"] is None
            assert syntax["stdout"]["results"][0]["delta_id"] == ids[ref]
            results[ref] = dict(inputs=inputs, read=read, conflicts=records,
                                syntax=syntax, planner=counts)

        def obj(x, y):
            return f"const s={{x:{x},y:{y}}};\n"

        run("git", "init", "-q", "--template=", "--object-format=sha1")
        (root / path).write_text(obj(0, 0) if repair else "0\n")
        run("git", "add", path)
        run("git", "-c", "user.name=fixture", "-c", "user.email=x@example.invalid",
            "commit", "-qm", "one coordinate")
        (root / "vepo.toml").write_text('merge_fallback = "off"\n')
        run(exe, "init")
        if repair:
            run(exe, "new", "T")
            ids["T"] = pin("T")
            for name, body in [("L", obj(1, 0)), ("R", obj(0, 1))]:
                run(exe, "fork", "T", name)
                edit(name, body)
            join("plain", ["L", "R"], obj(1, 1))
            join("dup", ["L", "R", "L"], obj(0, 0), True)
            assert results["dup"]["planner"]["heads"] == results["plain"]["planner"]["heads"]
        else:
            for name in ["A", "B"]:
                run(exe, "new", name, "--author", name)
                edit(name, "1\n")
            assert ids["A"] != ids["B"]
            run(exe, "fork", "A", "C")
            edit("C", "0\n")
            join("AB", ["A", "B"], "1\n")
            join("BC", ["B", "C"], "1\n")
            join("left", ["AB", "C"], "0\n")
            join("right", ["A", "BC"], "1\n")
            join("flat", ["A", "B", "C"], "1\n")
            join("repeated", ["A", "B", "C", "A"], "1\n")
            assert ids["right"] == ids["BC"]

        # Cross-target observation must preserve the target order and repetitions.
        names = ["plain", "dup", "plain"] if repair else ["left", "right", "flat", "right"]
        pins = [item for name in names for item in ("--delta", ids[name])]
        batch = run(exe, "syntax", *pins, "--json", path, observe=True)
        singles = [results[name]["syntax"]["stdout"]["results"][0] for name in names]
        assert batch["stdout"]["results"] == singles, batch
        assert batch["exit"] == (2 if repair else 0)
        results["batch"] = batch

        aliases = {}
        for name, exact in ids.items():
            aliases.setdefault(exact, "delta:" + name)
        for name, exact in evidence.items():
            aliases[exact] = "conflict:" + name
        report = json.dumps(results, sort_keys=True)
        for old, new in aliases.items():
            report = report.replace(old, new)
        return dict(observations=json.loads(report.replace(tmp, "<repo>")),
                    evidence=dict(ids=ids, conflicts=evidence, calls=calls, raw=results))


if __name__ == "__main__":
    binary = str(Path(sys.argv[1]).resolve(strict=True))
    print(json.dumps(dict(binary=hashlib.sha256(Path(binary).read_bytes()).hexdigest(),
                          version=subprocess.check_output([binary, "--version"], text=True).strip(),
                          clean=fixture(binary, False), repair=fixture(binary, True)),
                     indent=2, sort_keys=True))

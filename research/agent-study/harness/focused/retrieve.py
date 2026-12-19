"""Retrieve definitions from a pinned snapshot using observable names and text alone."""

import ast
import collections
import json
import math
import re
from pathlib import Path


def words(text):
    return set(re.findall(r"[a-z][a-z_]{2,}", text.lower())) - set(
        "the that and with only while for when may more all from into file python behavior test use check should preserve edit script public script correct only value values results this issue explain answer otherwise reproduce pass name run case mode".split()
    )


def regions(sources, query, helper_limit=16):
    files = {}
    for f, source in sources.items():
        lines = source.splitlines()
        for node in ast.parse(source).body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                key = (f, node.name, node.lineno, node.end_lineno)
                files[key] = (
                    words("\n".join(lines[node.lineno - 1 : node.end_lineno])),
                    node,
                )
    freq = collections.Counter(w for s, n in files.values() for w in s)
    desired = words(query)

    def rank(key):
        s, n = files[key]
        return 25 * (
            n.name in desired
            and ("_" in n.name or n.name + "(" in query or "." + n.name in query)
        ) + sum(
            math.log((len(files) + 1) / (freq[w] + 0.1)) for w in desired & s
        ) / math.sqrt(len(s) / 50 + 1)

    chosen = []
    size = 0
    for k in sorted(files, key=rank, reverse=True):
        if rank(k) <= 0 or len(chosen) >= 4:
            break
        f, name, i, j = k
        if chosen and size + (j - i) > 80:
            continue
        if chosen and rank(k) < rank(chosen[0]) * 0.26:
            continue
        chosen.append(k)
        size += j - i
        if len(chosen) == 1 and name in desired and rank(k) > 25:
            break
    for k in list(chosen):
        called = {
            ast.unparse(x.func).split(".")[-1]
            for x in ast.walk(files[k][1])
            if isinstance(x, ast.Call)
        }
        for other in files:
            if (
                other not in chosen
                and other[1] in called
                and other[3] - other[2] < helper_limit
                and size + other[3] - other[2] < 118
            ):
                chosen.append(other)
                size += other[3] - other[2] + 1
    text = []
    for f, name, i, j in chosen:
        lines = sources[f].splitlines()
        text.append(
            f + "\n" + "\n".join(f"{n}: {lines[n - 1]}" for n in range(i, j + 1))
        )
    return "\n".join(text), chosen


if __name__ == "__main__":
    for p in sorted(
        (Path(__file__).resolve().parents[1] / "cases").glob("*/task.json")
    ):
        q = json.loads(p.read_text())
        root = p.parent / "public"
        files = {str(x.relative_to(root)): x.read_text() for x in root.glob("*/*.py")}
        print(p.parent.name, regions(files, q["prompt"])[1])

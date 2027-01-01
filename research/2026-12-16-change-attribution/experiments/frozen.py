"""Independent read-only proof for the four fixed text patches, not a patch tool.
Run from a repository containing the pinned commit. No git index/object writes.
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess

BASE = "6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b"
ROOT = Path(__file__).resolve().parents[2] / "2026-12-16-split-pr"
TREES = dict(first="caebb38dba21eb87f5a5f56959dc44290c104f15",
             rest="2214dc80ca6ee0c7182f06d815829cb2202ba0e1",
             parent="dce29a206d47f56e3334c4afbff06f674be85898",
             moved="e83375d0a91beeb7f19e5f3c36d90b9a35ea6217")
SHARED = "crates/vepo-project/src/reconcile.rs"
CALL = "crates/vepo-cli/src/workspace_mgr.rs"
POOL = "crates/vepo-project/src/reconcile/pool.rs"
TEST = "crates/vepo-cli/tests/workspace_switch.rs"


def git(*args, data=None):
    return subprocess.check_output(["git", "--no-optional-locks", *args], input=data)


def oid(kind, data):
    return hashlib.sha1(kind + b" " + str(len(data)).encode() + b"\0" + data).hexdigest()


def tree_id(entries):
    root = {}
    for name, item in entries.items():
        node = root
        *dirs, leaf = name.split("/")
        for d in dirs:
            node = node.setdefault(d, {})
        node[leaf] = item

    def encode(node):
        def key(name):
            return (name + ("/" if isinstance(node[name], dict) else "")).encode()
        parts = []
        for name in sorted(node, key=key):
            item = node[name]
            mode, sha = ("40000", encode(item)) if isinstance(item, dict) else item
            parts.append((mode + " " + name).encode() + b"\0" + bytes.fromhex(sha))
        return oid(b"tree", b"".join(parts))
    return encode(root)


def apply(name, base, blobs):
    # Strict line coordinates. Only accepts the forms in this fixture.
    path = ROOT / ("heldout" if name == "parent" else "solution") / (name + ".patch")
    patch = path.read_bytes()
    files, payloads = dict(base), {}
    for section in patch.split(b"diff --git a/")[1:]:
        header, *chunks = re.split(rb"(?m)^@@ ", section)
        fn = header.split(b" b/", 1)[0].decode()
        assert fn not in payloads and chunks
        a, b = re.search(rb"(?m)^index ([a-f0-9]+)\.\.([a-f0-9]+)", header).groups()
        mode, old = base.get(fn, ("100644", "0000000"))
        assert old.startswith(a.decode()) and mode == "100644"
        if old not in blobs:
            blobs[old] = git("cat-file", "blob", old)
        src = blobs[old].splitlines(keepends=True)
        pos, out, changes = 0, [], []
        for chunk in chunks:
            info, *lines = chunk.splitlines(keepends=True)
            m = re.match(rb"-(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", info)
            i, n, j, k = [int(v or b"1") for v in m.groups()]
            start = i - bool(n)
            assert pos <= start
            out.extend(src[pos:start])
            pos = start
            assert len(out) == j - bool(k)
            for line in lines:
                assert line[:1] in (b"+", b"-", b" ")
                if not line.startswith(b"+"):
                    assert src[pos] == line[1:]
                    pos += 1
                if not line.startswith(b"-"):
                    out.append(line[1:])
                if not line.startswith(b" "):
                    changes.append(line)
            assert pos == start + n and len(out) == j - bool(k) + k
        data = b"".join(out + src[pos:])
        sha = oid(b"blob", data)
        assert sha.startswith(b.decode())
        files[fn], blobs[sha] = ("100644", sha), data
        payloads[fn] = hashlib.sha256(b"".join(changes)).hexdigest()
    assert tree_id(files) == TREES[name]
    return files, payloads, dict(tree=tree_id(files), changed=len(payloads),
                                sha256=hashlib.sha256(patch).hexdigest(),
                                patch_id=git("patch-id", "--stable", data=patch).decode().split()[0])


def main():
    assert __debug__, "Run without -O"
    files, blobs = {}, {"0000000": b""}
    for row in git("ls-tree", "-rz", BASE).decode().split("\0")[:-1]:
        meta, fn = row.split("\t", 1)
        mode, _, sha = meta.split()
        files[fn] = mode, sha
    assert tree_id(files) == git("rev-parse", BASE + "^{tree}").decode().strip()
    report = {}
    first, p, report["first"] = apply("first", files, blobs)
    rest, _, report["rest"] = apply("rest", first, blobs)
    parent, _, report["parent"] = apply("parent", files, blobs)
    moved, q, report["moved"] = apply("moved", parent, blobs)
    assert p.keys() == q.keys() == {SHARED, CALL, TEST}
    assert report["first"]["patch_id"] != report["moved"]["patch_id"]
    report["first_vs_moved"] = {
        fn: dict(same_blob=first[fn] == moved[fn], same_edit_lines=p[fn] == q[fn])
        for fn in sorted(p)
    }
    # Hand-chosen probes. Search the recovered bytes for facts, not intent.
    for tag, state in (("first", first), ("rest", rest), ("moved", moved)):
        def read(fn):
            return blobs[state[fn][1]]
        src = read(SHARED)
        start = src.index(b"    pub fn decide(")
        method = src[start:src.index(b"\n    }\n", start) + 7]
        probes = {SHARED: b"plan.preserved.insert(path);",
                  CALL: b"Ok(Decision::Preserve) | Err(_) => unattributed.push(p.clone()),",
                  POOL: b"Ok(Decision::Preserve) | Err(_) => return Err(refused(p)),"}
        found = {}
        for fn, needle in probes.items():
            if fn in state:
                s = read(fn)
                assert s.count(needle) == 1 and b".decide()" in s
                found[fn] = s[:s.index(needle)].count(b"\n") + 1
        report[tag].update(decide_sha256=hashlib.sha256(method).hexdigest(),
                           preserve_probe_lines=found,
                           test_blob=state[TEST][1])
    assert len({report[x]["decide_sha256"] for x in ("first", "rest", "moved")}) == 1
    assert POOL not in first and POOL in rest and POOL not in moved
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required. Run without -O.")
    main()

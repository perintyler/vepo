"""Generate and verify a conditional C11 membership index."""

import argparse
from collections import defaultdict
import ctypes as c
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

from action_code import encoder, INPUTS
from legal_policy import compile_all
from legal_faces import domain
from spelling_cost import Work, bits
from spelling_files import assemble
from spelling_program import emit
from spelling_source import require


def generate(rep, cubes, forest, contexts, selectors, work):
    arrays = defaultdict(list)
    active = sum(1 << (v-1) for v in set(rep.values()))
    require(len(rep) == 151)
    arrays["representative"] = [rep[j]-1 for j in range(1, 152)]
    for x, free in cubes:
        arrays["fixed_mask"].extend((active ^ free).to_bytes(19, "little"))
        arrays["required_mask"].extend(x.to_bytes(19, "little"))

    remap = {0: 0}
    branches = []
    for i, node in enumerate(forest.nodes[1:], 1):
        if isinstance(node, bytes):
            remap[i] = len(remap)
            arrays["offset"].append(len(arrays["spelling"]))
            arrays["spelling"].extend(node)
        else:
            branches.append((i, node))
    words = len(remap)-1
    for i, (j, edges) in branches:
        remap[i] = len(remap)
        arrays["position"].append(j)
        arrays["edge_base"].append(len(arrays["symbol"]))
        for x, q in edges:
            arrays["symbol"].append(x)
            arrays["destination"].append(remap[q])
    arrays["edge_base"].append(len(arrays["symbol"]))
    require(len(remap) <= 65536)
    # Dummy dictionary for absent lengths.
    arrays["program"] = [0]
    arrays["program_base"] = [0]
    for _, _, _, row in contexts:
        arrays["program_base"].append(len(arrays["program"]))
        arrays["program"].extend(remap[q] for q in row.values())
    arrays["program_base"].append(len(arrays["program"]))

    def pack(nodes, bias):
        base = len(arrays["variable"])
        def code(q):
            return base + q if q >= 0 else 32768 + bias + (~q)
        for j, lo, hi in nodes:
            arrays["variable"].append(j)
            arrays["successor"].extend((code(lo), code(hi)))
        require(len(arrays["variable"]) < 32768)
        return code

    roots, nodes = selectors
    code = pack(nodes, 1)
    arrays["length_root"] = [code(roots[n]) if n in roots else 32768
                             for n in range(max(roots)+1)]
    messages, tree, planes = encoder(active, contexts, work)
    work["encoder_nodes"] = len(tree)
    code = pack(tree, 0)
    arrays["message_root"] = list(map(code, messages))
    runtime = f"#define WORD_COUNT {words}u\n" + Path(__file__).with_name("legal_index.h").read_text()
    source, size = emit(arrays, runtime=runtime)
    return source, size, planes, remap


def expand(rep, x):
    return sum(1 << (i-1) for i, j in rep.items() if x >> (j-1) & 1).to_bytes(19, "little")


def verify(f, data, forest, contexts, planes, remap, work):
    pairs, stable, _, rep, cubes = data
    f.size_state.restype = c.c_size_t
    f.advice.argtypes = [c.c_char_p]
    f.configure.argtypes = [c.c_void_p, c.c_char_p]
    f.lookup.argtypes = [c.c_void_p, c.c_char_p, c.c_size_t]
    f.context_id.argtypes = [c.c_uint, c.c_char_p]
    f.root_for.argtypes = [c.c_uint, c.c_uint, c.c_uint]
    length = max(t.n for t, *_ in contexts) + 1
    State = c.c_uint16 * length
    state = State()
    require(f.size_state() == c.sizeof(state))
    active = sum(1 << (v-1) for v in set(rep.values()))
    labels = set()
    for x in range(1 << len(INPUTS)):
        y = sum((x >> j & 1) << b for j, b in enumerate(INPUTS))
        msg = f.advice(y.to_bytes(19, "little"))
        require(0 <= msg < 12)
        labels.add(msg)
        for n, k in [(7, msg % 2), (10, msg//2 % 3), (11, msg//6)]:
            require(planes[n][k] >> x & 1)
        work.charge("messages", 1)
    require(len(labels) == 12)
    for i, (t, d, front, choices) in enumerate(contexts, 1):
        for x, free in front.cubes:
            mask = expand(rep, x)
            require(f.context_id(t.n, mask) == i)
            require(not f.configure(state, mask))
            require(state[t.n] == f.root_for(t.n, i, f.advice(mask)))
            work.charge("corners", 1)
        for msg in range(12):
            k = {7: msg % 2, 10: msg//2 % 3, 11: msg//6}.get(t.n, 0)
            root = list(choices.values())[k if len(choices) > 1 else 0]
            require(f.root_for(t.n, i, msg) == remap[root])
            work.charge("decodes", 1)
        for root in choices.values():
            state[t.n] = remap[root]
            for b in bits(t.sample | d):
                word = t.words[b.bit_length()-1]
                yes, hops = forest.lookup(root, word)
                require(f.lookup(state, word, t.n) == 2*hops + yes)
                work.charge("native", 1)
                work.charge("probes", hops)

    rng = Random(525)
    words = set(data[2]) | assemble(pairs, stable, 0) | assemble(pairs, stable, -1)
    words.update(bytes(rng.randrange(256) for _ in range(rng.randrange(100))) for _ in range(300))
    words = sorted(words)
    for x, free in cubes:
        y = x | (free & rng.getrandbits(151))
        mask = expand(rep, y)
        require(not f.configure(state, mask))
        actual = assemble(pairs, stable, int.from_bytes(mask, "little"))
        for word in words:
            require((f.lookup(state, word, len(word)) & 1) == (word in actual))
        work.charge("unions", len(words))
        snapshot = bytes(state)
        for j in range(152):
            other = int.from_bytes(mask, "little") ^ (1 << j)
            same = expand(rep, other) == other.to_bytes(19, "little")
            valid = same and any(other & (active ^ u) == v for v, u in cubes)
            require(f.configure(state, other.to_bytes(19, "little")) == (0 if valid else -1))
            if valid:
                require(not f.configure(state, mask))
            require(bytes(state) == snapshot)
            work.charge("guards", 1)
    return f.size_state()


def run(source, *args):
    hooks = """
unsigned context_id(unsigned n, const unsigned char *mask) {
    return walk(length_root[n], mask);
}
unsigned root_for(unsigned n, unsigned i, unsigned m) {
    return decode(n, i, m);
}
"""
    with TemporaryDirectory(dir=os.environ.get("TMPDIR")) as folder:
        path = Path(folder) / "index.c"
        lib = path.with_suffix(".so")
        path.write_text(source + hooks)
        options = ["-dynamiclib"] if sys.platform == "darwin" else ["-shared", "-fPIC"]
        subprocess.run(["cc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Werror",
                        *options, path, "-o", lib], check=True)
        return verify(c.CDLL(str(lib)), *args)


def main():
    w, u, a, b = Work(), Work(), Work(), Work()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new folder for index.c and flags.json")
    args = parser.parse_args()
    paths, data = domain(w)
    forest, contexts, selectors, total, shared = compile_all(data, w, u, a)
    require((total, shared) == (25677753369316887552, 25678331680329894912))
    print("costs", total, shared, dict(w), dict(u), dict(a))
    try:
        source, size, planes, remap = generate(*data[-2:], forest, contexts, selectors, b)
        print("arrays", size, sha256(source.encode()).hexdigest())
        print("state", run(source, data, forest, contexts, planes, remap, b))
        if args.output:
            args.output.mkdir()
            (args.output / "flags.json").write_text(json.dumps(paths, indent=2) + "\n")
            (args.output / "index.c").write_text(source)
    finally:
        print("work", dict(b))


if __name__ == "__main__":
    main()

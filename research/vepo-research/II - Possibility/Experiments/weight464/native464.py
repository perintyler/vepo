"""Compile and check a native incremental index for the two pinned spelling sets."""

import argparse
import ctypes as c
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

from spelling_cost import Dictionary, Work
from spelling_program import compile_tables, emit
import spelling_program
from weight464 import minimum
from length411 import acquire

plans={}
def select(t,work):
    plans[t.n]=minimum(t,work)[1]
    return plans[t.n]
spelling_program.retain=select
from spelling_source import recover, require


def check(source, words, tables, work, extra=2048):
    with TemporaryDirectory() as folder:
        src = Path(folder) / "index.c"
        lib = Path(folder) / "index.so"
        src.write_text(source)
        link = ["-dynamiclib"] if sys.platform == "darwin" else ["-shared", "-fPIC"]
        subprocess.run(["cc", "-std=c11", "-O0", "-Wall", "-Wextra", "-Werror",
                        *link, src, "-o", lib], check=True)
        f = c.CDLL(str(lib))
        f.size_state.restype = c.c_size_t
        f.init.restype = None
        f.init.argtypes = [c.c_void_p]
        f.lookup.argtypes = [c.c_void_p, c.c_char_p, c.c_size_t]
        f.weighted.restype = c.c_uint32
        for fn in (f.weighted, f.selected, f.toggle):
            fn.argtypes = [c.c_void_p, c.c_uint]
        state = c.create_string_buffer(f.size_state())
        f.init(state)
        index = {s: i for i, s in enumerate(words)}
        current = {n: t.fixed for n, t in tables.items()}

        def verify(n):
            t = tables[n]
            d = current[n]
            cost, pos = t.choose(d)
            if d:
                candidate,pos=min((t.mass + sum(tab[d&m] for m,tab in t.roots[i]),i) for i in plans[n])
                work.charge("menu",sum(len(t.roots[i]) for i in plans[n]))
                require(candidate==cost)
            work.charge("reference_terms", sum(map(len, t.roots)))
            require(f.weighted(state, n) == cost)
            require(f.selected(state, n) == (-1 if pos is None else pos))
            for word in t.words + [bytes([b])*n for b in (0, 128, 255)]:
                hit, count = t.lookup(d, pos, word)
                require(f.lookup(state, word, n) == 2*count + hit)
                work.charge("cases", 1)
                work.charge("probes", count)

        def flip(word):
            n = len(word)
            require(f.toggle(state, index[word]) == 0)
            current[n] ^= tables[n].index[word]
            verify(n)

        require(f.lookup(state, b"", 0) == 0 and f.toggle(state, len(words)) == -1)
        for n in tables:
            verify(n)
        for s in words:
            if tables[len(s)].old & tables[len(s)].index[s]:
                flip(s)
        require(all(current[n] == t.old for n, t in tables.items()))
        for s in words:
            flip(s)
        require(all(current[n] == t.new for n, t in tables.items()))
        for s in reversed(words):
            flip(s)
        rng = Random(452)
        for _ in range(extra):
            flip(rng.choice(words))
        for n in tables:
            verify(n)
        return len(state)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new directory for index.c and flags.json")
    parser.add_argument("--all-positions", action="store_true", help="skip dominance pruning")
    args=parser.parse_args([])
    (a,_),(b,profile)=acquire(sys.argv[1])
    old=set().union(*a.values())
    new=set().union(*b.values())
    construction, codegen, replay = Work(), Work(), Work()
    tables = {n: Dictionary(n, {s for s in old if len(s) == n},
                            {s for s in new if len(s) == n}, profile[n], construction)
              for n in sorted(set(map(len, old | new)))}
    words, arrays = compile_tables(tables, codegen, not args.all_positions)
    require(len(words) == len(set(words)) and set(words) == old ^ new)
    source, total = emit(arrays)
    print("construction", dict(construction))
    print("generate", dict(codegen))
    print("arrays", total, "sha256", sha256(source.encode()).hexdigest())
    roots = arrays["roots"]
    print("positions", len(arrays["rootpos"]), "links", len(arrays["change"]),
          "max per toggle", max(roots[n+1]-roots[n] for n in map(len, words)))
    state = check(source, words, tables, replay)
    print("state bytes", state, "replay", dict(replay))
    if args.output:
        args.output.mkdir()
        (args.output / "index.c").write_text(source)
        flags = [{"name": s.decode("ascii"), "old": s in old} for s in words]
        (args.output / "flags.json").write_text(json.dumps(flags, indent=2)+"\n")


if __name__ == "__main__":
    main()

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

from spelling_cover import minimum_entries
from spelling_cost import Dictionary, Work
from spelling_program import compile_tables, emit
from spelling_source import recover, require


def check(source, words, tables, work, extra=2048, *, menus=None):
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
            work.charge("reference_terms", sum(map(len, t.roots)))
            if menus is not None and d:
                # Check the global optimum separately from the menu tie rule.
                work.charge("menu", sum(len(t.roots[i]) for i in menus[n]))
                score, pos = min((t.mass + sum(values[d & m] for m, values in t.roots[i]), i)
                                 for i in menus[n])
                require(0 <= score-cost <= budget[n])
                cost=score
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
        for s in words:
            n=len(s)
            if (current[n]^target[n])&tables[n].index[s]:flip(s)
        require(current==target)
        totals=[0,0]
        for n,t in tables.items():
            verify(n)
            totals[0]+=f.weighted(state,n)
            totals[1]+=t.replay(target[n])
            require(f.weighted(state,n)==t.choose(target[n])[0]+budget[n])
        print("witness",totals,totals[0]-totals[1])
        require(totals[0]-totals[1]==99)
        return len(state)



from tree467 import data,read
tables,W=data()
source=read()
menus={n:[i for i in range(n) if m>>i&1] for n,(z,m) in source.items()}
budget={n:z for n,(z,m) in source.items()}
target={}
for line in Path(__file__).with_name('tree.log').read_text().splitlines():
    if line.startswith('witness '):
        _,n,z,d,_=line.split()
        assert int(z)==budget[int(n)]
        target[int(n)]=int(d,16)
assert set(target)==set(tables)==set(menus)
C,R=Work(),Work()
words,a=compile_tables(tables,C,menus=menus)
program,size=emit(a)
print("size",size,"sha",sha256(program.encode()).hexdigest(),len(a["change"]),max(map(len,menus.values())))
assert len(a["cost"])==6076
state=check(program,words,tables,R,menus=menus)
print("state",state,"counters",dict(C),dict(R),dict(W))

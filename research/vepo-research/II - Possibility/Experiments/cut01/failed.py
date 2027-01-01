"""Run with Python 3.13, assertions enabled. Emits independent per-case receipts."""
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from random import Random
import json
from compiler import compile_graph
from pareto import frontier
from interval import compile_literal

ROOT = Path(__file__).resolve().parent
rng = Random(1219)
budget = 8


def direct(pat, pairs, mask):
    chunks = [w[mask >> i & 1] for i, w in enumerate(pairs)]
    regions = [bytearray()]
    for chunk in chunks:
        if chunk is None:
            regions.append(bytearray())
        else:
            regions[-1].extend(chunk)
    if any(pat in region for region in regions):
        return 'F'
    return 'U' if len(regions) > 1 else 'P'


def oracle_front(y, scores):
    best = {}
    for x, v in enumerate(y):
        if v != 'P':
            continue
        c = sum(a for i, (a, _) in enumerate(scores) if x >> i & 1)
        g = sum(b for i, (_, b) in enumerate(scores) if x >> i & 1)
        if c <= budget:
            best[c] = min(best.get(c, (-g, x)), (-g, x))
    return [(c, -g, x) for c, (g, x) in sorted(best.items())
            if all(g < t for k, (t, _) in best.items() if k < c)]


def mtbdd(y, order):
    # Reorder the truth vector, eliminate equal branches and share nodes.
    leaves = ['PUF'.index(y[sum(((j >> i) & 1) << b
                                for i, b in enumerate(reversed(order)))])
              for j in range(len(y))]
    ids, widths = {}, []
    for b in reversed(order):
        out = []
        for a, c in zip(leaves[::2], leaves[1::2]):
            out.append(a if a == c else ids.setdefault((b,a,c), len(ids)+3))
        leaves = out
        widths.append(len(set(out)))
    return len(ids), widths[::-1]


def check(name, pat, pairs, scores, order, exhaustive=True):
    n = len(order)
    g = compile_literal(pat, pairs, order)
    f, labels = g.optimize(scores, budget)
    row = dict(name=name,n=n,work=g.work,labels=labels,verdicts=g.counts(),
               support=g.support(),frontier=f,order=order)
    if exhaustive:
        assert n <= 16
        y = ''.join(direct(pat, pairs, i) for i in range(1<<n))
        assert all(g.verdict(x) == v for x,v in enumerate(y))
        assert Counter(y) == Counter(g.counts())
        assert g.support() == [b for b in range(n) if any(
            v != y[x ^ (1<<b)] for x,v in enumerate(y))]
        assert f == oracle_front(y, scores)
        nodes, widths = mtbdd(y, order)
        assert widths == list(map(len, g.layers))
        assert sum(a != b for layer in g.layers for a,b in layer) == nodes
        row.update(mt_nodes=nodes,truth=len(y))
        if n <= 12:
            explicit = compile_graph(n, [((i,),*s) for i,s in enumerate(scores)],
                                     [(tuple(range(n)),y)])
            assert list(frontier(explicit,budget)) == f
            row['wave_edges'] = sum(map(len,explicit[1]))
    if f:
        assert direct(pat,pairs,f[-1][-1]) == 'P'
    print(json.dumps(row))
    return g,f


def real():
    a,b = [(ROOT/f).read_bytes().splitlines(True) for f in ('base.rs','head.rs')]
    blocks = []
    prefix = b''
    for what,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if what == 'equal':
            prefix = b''.join(a[i:j])
        else:
            blocks.append((prefix+b''.join(a[i:j]),prefix+b''.join(b[k:l])))
            prefix = b''
    blocks[-1] = tuple(w+prefix for w in blocks[-1])
    while len(blocks)>12:
        blocks[-2:] = [tuple(map(b''.join,zip(*blocks[-2:])))]
    assert [b''.join(row) for row in zip(*blocks)] == [b''.join(a),b''.join(b)]
    return blocks


def run():
    for j in range(60):
        n = rng.randrange(9)
        def word():
            return bytes(rng.choice([0,97,98]) for _ in range(rng.randrange(5)))
        pat = word() or b'ab'
        pairs = [tuple(None if rng.randrange(7)==0 else word() for _ in (0,1))
                 for _ in range(n)]
        check('seed'+str(j),pat,pairs,[(rng.randrange(4),rng.randrange(-3,5))
              for _ in pairs],rng.sample(range(n), n))
    for label, pat, pairs in [
        ('triple',b'aaa',[(b'',b'a')]*3),
        ('inert',b'zz',[(b'a',b'b')]*12),
        ('opaque',b'ab',[(b'a',None),(None,b''),(b'b',b'ab')]),
        ('tie',b'11',[(b'0',b'1')]*2),
        ('real',b'fn lookup<T>',real()),
        ('pairs',b'11',[(b'0',b'1'),(b'00',b'10')]*6),
        ('large',b'11',[(b'0',b'1'),(b'00',b'10')]*256),
    ]:
        n = len(pairs)
        scores = [(1,1) if label in ('tie','large') else (1,(i*3)%7-2) for i in range(n)]
        for order in [list(range(n)),list(range(0,n,2))+list(range(1,n,2)),
                      list(reversed(range(n)))][:1 if n>12 else 3]:
            g,f = check(label,pat,pairs,scores,order,n<=12)
            if label == 'large':
                assert g.counts()['P'] == 3**256
                assert f[-1] == (8,8,sum(1<<(2*i) for i in range(8)))
            if label == 'tie':
                assert f[-1] == (1,1,1)
    # Four endpoint lengths per run, with a separator after every other block.
    opts = [(b'',b'0'),(b'1',b'001'),(b'',b'0'),(b'',b'00')]*4
    selected = [2,3,4,5,10,11,12,13]
    for order in [list(range(16)),selected+[i for i in range(16) if i not in selected]]:
        g,_ = check('probes',b'0000',opts,[(1,1)]*16,order)
        if order[0]:
            assert len(g.layers[8]) == 256


if __name__ == '__main__':
    assert __debug__
    run()

from project import *
d,raw,costs,keys=json.loads((base/'minimax59/public.json').read_bytes())
paid={p:0 for p in d}
for p,b in keys: paid[p]|=b
B,rows=json.loads((base/'minimax59/game.json').read_bytes())
reduced=json.loads(next(l[9:] for l in Path('result.txt').read_text().splitlines() if l.startswith('retained ')))
for p,m in reduced.items():
    c=max(costs[p][b.bit_length()-1] for b in bits(B[p]))
    F=m&~paid[p]
    assert B[p]&~F==0
    assert any(costs[p][b.bit_length()-1]==c for b in bits(B[p]))
    assert all(costs[p][b.bit_length()-1]==c for b in bits(B[p]))
    assert all(costs[p][b.bit_length()-1]>=c for b in bits(m))
    if m&paid[p]:
        print(p,B[p].bit_count(),sorted(costs[p][b.bit_length()-1]-c for b in bits(m&paid[p])))
index=sorted(map(tuple,keys))
def check(node,f):
    if f<2:
        path,s,children=node
        for child in children: check(child,f+1)
    else: s=node
    active.add(s)
active=set()
for q in [87,88]:
    check(json.loads((base/f'repair62/tree{q}.json').read_bytes()),0)
assert reduced['crates/vepo-cli/tests/warm_target.rs']&512
seen=set()
for s in active:
    for i,(p,b) in enumerate(index):
        if s>>i&1:
            assert reduced[p]&b
            seen.add((p,b))
print('witnesses',len(active),len(seen))

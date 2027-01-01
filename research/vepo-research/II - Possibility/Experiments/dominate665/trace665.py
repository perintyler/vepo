from witness665 import *
from collections import Counter
allcuts=dict(data665())|dict(data665("more"))
prev=readresults()
logs=[]
for f in ['witness','final']:
    for line in Path(__file__).with_name(f+'.log').read_text().splitlines():
        if line.startswith("witness "):logs.append(json.loads(line[8:]))
for p,V,B,T,D in trials():
    if p[0]>16:continue
    U,F,M=encode(V,B,D)
    checked=set()
    w=Work()
    total=Counter()
    full=[]
    for pair,cut,mask,proof,cost in logs:
        if tuple(pair)!=p:continue
        total.update(cost)
        x={i:bool(int(mask,16)>>i&1) for i in V}
        assert valid(x,B) and proof
        c=frozenset(map(tuple,cut))
        assert {r for r in T if not valid(x,[r])}==c
        active=labels(x,D)
        full.append(tuple(M[2*j+int(j not in active)][0] for j in D))
        checked.add(c)
    assert checked==allcuts[p]-prev[p]
    for exact,ok in zip(full,refuted(sorted(F|T),full,w)):
        if not ok:
            vals=refuted(sorted(F|T),[exact+(t,) for i in sorted(V) for t in (i,-i)],w)
            assert any(a and b for a,b in zip(vals[::2],vals[1::2]))
    print('verified',p,len(checked),dict(w),dict(total))

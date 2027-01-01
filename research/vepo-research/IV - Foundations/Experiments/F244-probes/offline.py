from itertools import combinations,combinations_with_replacement,permutations
from collections import Counter
from random import Random
import probes
from pathlib import Path
import os

if os.environ.get("PYTHONPATH"):
    assert Path(probes.__file__).parent==Path(os.environ["PYTHONPATH"])
rng=Random(244)
count=0
def tick():
    global count
    assert count<540000
    count+=1

def check(n,rows):
    table={}
    for k in range(n+1):
        for z in combinations(range(n),k):
            tick()
            table[z]=tuple(next((x for x in row if x in z),None) for row in rows)
    for a in range(n+1):
        for b in range(a,n+1):
            tick()
            study=probes.Study(n,a,b)
            counts=Counter(t for z,t in table.items() if a<=len(z)<=b)
            witness=study.collision(rows)
            assert (witness is None)==(max(counts.values())==1)
            if witness is not None:
                u,v=witness
                assert u!=v and table[u]==table[v] and a<=len(u)<=b and a<=len(v)<=b
            for t,c in counts.items():
                assert study.interpret(rows,t).completions==c
for n in range(1,5):
    choices=[w for k in range(n+1) for w in permutations(range(n),k)]
    for rows in combinations_with_replacement(choices,2):check(n,rows)
print('partial pair audit',count)
for n in (5,6,7):
    for _ in range(500):
        rows=tuple(tuple(rng.sample(range(n),rng.randrange(n+1))) for _ in range(rng.randrange(1,8)))
        check(n,rows)
print('seeded',count)
for n,z in ((16,5),(18,5)):
    for blocks in (0,2,5):
        study=probes.Study(n,z,z)
        record=[0,0,0]
        for inp in combinations(range(n),z):
            tick()
            t=study.simulate(inp,blocks)
            cost=[t.inspections,t.copies,len(t.batches)]
            record=list(map(max,record,cost))
            rows=out=()
            for batch,reply in t.batches:
                rows+=batch
                out+=reply
            assert study.interpret(rows,out).completions==1
        tick()
        w,c,r=study.worst(blocks)
        assert record==[w.inspections,c.copies,len(r.batches)]
        print(n,z,blocks,record)
print('total',count)

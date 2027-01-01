from pathlib import Path
import sys
from itertools import product
sys.path.insert(0,str(Path('research/delta-algebra').resolve()))
from guards import put, Leaf, compile_edits
from trails import count, trails, schedule

f,g = [Leaf(0o100644,s) for s in (b'0',b'1')]
for n in (3,4,5,6,7,8,256):
    local, actions = {}, [[] for j in range(2*n)]
    for i in range(n):
        edges={i:(f,g),n+i:(g,f),(i+1)%n:(f,g)}
        local[i]=list(trails(edges,f))
        assert len(local[i])==2
        for j,(a,b) in edges.items():
            actions[j].append(put(str(i).encode(),b,a))
    result, work=count(local)
    assert (result,work)==(2**n-2,2)
    if n>8:
        print(n,result,work)
        continue
    plans=set()
    possible=0
    for words in product(*local.values()):
        order=schedule(range(2*n),words)
        if order is not None:
            possible+=1
            plans.add(compile_edits(x for j in order for x in actions[j]))
    assert possible==result and len(plans)==1 and None not in plans
    print(n,possible,work,'one canonical plan')

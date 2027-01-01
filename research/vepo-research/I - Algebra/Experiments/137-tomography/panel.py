from verify_prices import history
from tomography import reconstruct
from splitguard import splitguard
from git_replay import TIP,fold,Index,snapshot
from guards import Plan,compose
from collections import Counter
jobs,edges,paths=history()
ids={p:k for k,p in enumerate(sorted({p for job in jobs for p,a,b in job}))}
n=len(jobs)
masks=[sum(1<<ids[p] for p,a,b in job) for job in jobs]
costs=[[abs(i*3//n-j) for j in range(3)] for i in range(n)]
operations=Counter()
def quote(a,b):
    assert 0<=a<=b<=n
    operations.update(queries=1)
    total=0
    for t,(start,end) in enumerate(((0,a),(a,b),(b,n))):
        seen=0
        for i in range(start,end):
            total+=costs[i][t]
            seen|=masks[i]
        total+=seen.bit_count()
    return total
z=reconstruct(n,quote)
assert z.edges==tuple(sorted(edges))
assert z.costs==tuple((a-b,0,c-b) for a,b,c in costs)
assert z.baseline==paths+sum(b for a,b,c in costs)
assert z.queries==operations['queries']
print(TIP,n,paths,len(z.edges),z.queries,(n+1)*(n+2)//2,z.rectangles,z.baseline,z.queries*n)
solution=splitguard(z.costs,z.edges,5000)
x=solution.phases
assert z.price(x)==solution.price+z.baseline==paths+134
total,idx,roots=Plan(),Index(),0
for t in range(3):
    block=fold([e for i,job in enumerate(jobs) if x[i]==t for e in job],Counter())
    assert idx.execute(block)
    roots+=len(block.roots)
    total=compose(total,block)
assert total==fold([e for job in jobs for e in job],Counter())
assert idx.files==snapshot(TIP)
print(solution.visits,z.price(x),roots,idx.work['write'])

from consortium import check,product_plan
from literal import literal
from git_replay import Index,fold,snapshot,git,TIP
from verify_prices import history
from itertools import combinations
from collections import Counter,defaultdict
jobs,edges,p=history()
ids=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
frames=[[p for p,_,_ in job] for job in jobs]
n=len(frames)
unit=[(u,v,1) for u,v in combinations(range(4),2)]
z=product_plan(4,frames,[1]*n,unit)
serial=Index()
compiled=Index()
independent={}
from cutnet import check as robust
from checkpoints import tree
times=sorted({t for t,u,v in z.probes})
pack=tree(range(-1,n-1),frames)
assert len(times)==len(pack.selected)
schedules={1:[(0,1),(1,2),(2,3)],2:[(0,1),(1,2),(2,3),(0,3)],3:list(combinations(range(4),2))}
stats=Counter()
for t,job in enumerate(jobs):
    independent=literal(independent,job)
    assert independent is not None
    serial.serial(job)
    assert compiled.execute(fold(job,Counter()))
    if t in times:
        target=snapshot(ids[t])
        worlds=[target,independent,serial.files,compiled.files]
        stats['calls']+=1
        for u,v in schedules[3]:
            assert worlds[u]==worlds[v]
            stats['pairs']+=1
            stats['rows_compared']+=len(target)
for r,row in schedules.items():
    a=[(t,u,v) for t in times for u,v in row]
    assert robust(4,frames,a,r) is None and robust(4,frames,a,r+1) is not None
    assert len(a)==len(pack.selected)*max(3,2*r)
    fault=[e for e in a if not (e[0]==times[0] and 0 in e)]
    assert len(fault)==len(a)-r and check(4,frames,fault) is not None
    print(r,len(a))
print(TIP,stats)

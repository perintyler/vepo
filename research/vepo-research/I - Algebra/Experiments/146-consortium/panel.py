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
schedule=defaultdict(list)
for j,t in enumerate(sorted({t for t,u,v in z.probes})):
    c=j%4
    schedule[t]=[(c,v) for v in range(4) if v!=c]
probes=[(t,u,v) for t,row in schedule.items() for u,v in row]
assert check(4,frames,probes) is None
assert z.cost==len(probes)
stats=Counter()
counts=Counter()
for t,job in enumerate(jobs):
    independent=literal(independent,job)
    assert independent is not None
    serial.serial(job)
    assert compiled.execute(fold(job,Counter()))
    if t in schedule:
        target=snapshot(ids[t])
        worlds=[target,independent,serial.files,compiled.files]
        stats['calls']+=1
        stats['rows']+=len(target)
        for u,v in schedule[t]:
            assert worlds[u]==worlds[v]
            stats['pairs']+=1
            counts.update((u,v))
            stats['rows_compared']+=len(worlds[u])
print(TIP,n,p,z.cost,stats,counts,flush=True)
for j in range(len(probes)):
    assert check(4,frames,probes[:j]+probes[j+1:]) is not None
print('necessary',len(probes))

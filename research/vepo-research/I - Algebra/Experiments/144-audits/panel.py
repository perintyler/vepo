from audits import Bundle,lifetimes,verify,optimize
from collections import Counter,defaultdict
from guards import Leaf
from git_replay import Index,fold,snapshot,TIP
from verify_prices import history
jobs,edges,p=history()
n=len(jobs)
frames=[[p for p,_,_ in j] for j in jobs]
r=lifetimes(frames)
groups=defaultdict(set)
for k,(i,j,key) in enumerate(r):
    groups['start',i].add(k)
    if j<n-1:groups['end',j].add(k)
print(TIP,n,len(r),p,flush=True)
def solve(tag,prices,cost):
    b=[Bundle(side,t,frozenset(group),cost(side,t,len(group))) for (side,t),group in groups.items() if cost(side,t,len(group)) is not None]
    z=optimize(r,prices,b)
    assert verify(r,prices,b,z)
    print(tag,z.price,len(z.snapshots),Counter(b[i].side for i in z.bundles),sum(y>0 for y in z.packing),z.searches,flush=True)
    return z,b
z,b=solve('old',[1]*n,lambda s,t,k:0 if s=='end' else None)
assert z.snapshots==(n-1,) and z.price==1
class Guarded(Index):
    def change(self,p,v):
        assert p in self.allowed
        super().change(p,v)
index=Guarded()
oracle=snapshot(TIP)
sizes=[]
stats=Counter()
for i,job in enumerate(jobs):
    plan=fold(job,Counter())
    index.allowed=set(frames[i])
    assert set(plan.roots)==index.allowed
    assert dict(plan.inputs)=={p:v for p,v,_ in job if v is not None}
    for row in groups.get(('end',i-1),()):
        p=r[row][2]
        bad=Index()
        bad.files=index.files.copy()
        bad.counts=index.counts.copy()
        old=bad.files.get(p)
        bad.change(p,Leaf(0o100755 if old is None or old.mode!=0o100755 else 0o100644,b'wrong'))
        assert not bad.execute(plan)
        stats['pre']+=1
    assert index.execute(plan)
    sizes.append(len(index.files))
    if i in z.snapshots:
        assert index.files==oracle
        stats['calls']+=1
        stats['rows']+=len(oracle)
for t,(i,j,p) in enumerate(r):
    if j==n-1:
        assert (index.files|{p:Leaf(0o100644,b'wrong')})!=oracle
        stats['terminal']+=1
print(stats,index.work,flush=True)
solve('snapshot',[1]*n,lambda s,t,k:None)
solve('rows',[1+x for x in sizes],lambda s,t,k:1+k)
solve('fixed',[15]*n,lambda s,t,k:2+k)

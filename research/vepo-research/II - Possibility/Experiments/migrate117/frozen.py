from indexer import load
from migration_order import Budget,Scheduler
from migration_check import verify
from route_bounds import direct
from guarded_reach import Diagram
from types import SimpleNamespace
for tag in ['402','513','604','615','021']:
    spec,ids,g,m,n=load(tag)
    t=SimpleNamespace(d=Diagram(n))
    old,new=[direct(t,g,m,x) for x in (0,(1<<n)-1)]
    w=Budget()
    paths=list(range(n))
    plan=Scheduler(paths,old,new,w).solve()
    x=verify(paths,old,new,plan,w.charge)
    assert sum(bool(v&x and v&~x) for v in direct(t,g,m,x))==plan['upper']
    print(tag,plan['lower'],plan['upper'],plan['pairs'],w,t.d.visits)

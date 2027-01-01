from nearest639 import *
from functools import cache
from guarded_reach import labels as bits
class Query:
    def __init__(self):
        self.nodes=[]
        self.unique={}
        self.U=set()
    def make(self,i,a,b):
        if i and a==b:return a
        item=i,a,b
        if item not in self.unique:
            if len(self.nodes)>=150000:raise OverflowError("observer")
            self.unique[item]=len(self.nodes)
            self.nodes.append(item)
            if i:self.U.add(i)
        return self.unique[item]
def histogram(dag,roots,program,w):
    invert=inverter(dag)
    values={}
    for c,P in program:
        if not P:continue
        hit=1
        for t in c:
            u=values.get(abs(t),dag.literal(abs(t)))
            hit=dag.apply(hit,invert(u) if t>0 else u)
        for t in P:
            u=values.get(abs(t),dag.literal(abs(t)))
            values[abs(t)]=dag.apply(u,hit,True) if t>0 else dag.apply(u,invert(hit))
    modes=[(len(S),u) for S,u in roots.items()]
    for i,u in values.items():
        cost=dag.apply(dag.apply(dag.literal(i),invert(u)),dag.apply(dag.literal(-i),u),True)
        modes.append((-1,cost))
    obj=Query()
    @cache
    def join(items):
        w.charge('states',1,200000)
        w.charge('cells',len(items),2000000)
        w.charge('visits',len(items))
        k=min((dag.nodes[u][0] for d,u in items if u>1),default=0)
        if not k:
            chosen=[d for d,u in items if d>=0 and u]
            status=(max(chosen),len(chosen),sum(d<0 and u for d,u in items)-max(chosen)) if chosen and min(chosen)==max(chosen) else None
            return obj.make(0,status,None)
        def side(j):
            out=[]
            for d,u in items:
                if dag.nodes[u][0]==k:u=dag.nodes[u][j]
                if u:out.append((d,u))
            return join(tuple(sorted(out)))
        return obj.make(k,side(1),side(2))
    obj.root=join(tuple(sorted(modes)))
    w.update(qnodes=len(obj.nodes),support=len(obj.U),terminals=sum(not i for i,a,b in obj.nodes))
    join.cache_clear()
    return obj

def query(obj,x):
    u=obj.root
    while True:
        i,a,b=obj.nodes[u]
        if not i:return a
        u=b if x[i] else a
def observed(V,F,G,D,w):
    seq,f=search(F,D,G,Work())
    assert not f
    dag,roots=family(V,F,G,D,seq,Work())
    return histogram(dag,roots,seq,w)
def each():
    L=guards()
    for pair,V,C,E,D,M in formulas():
        if L[pair]:
            for j,F in enumerate([C,C+E]):yield (*pair,j),set(V),F,L[pair],D
if __name__=='__main__':
    for p,V,F,G,D in each():
        w=Work()
        try:
            q=observed(V,F,G,D,w)
            print("observer",p,dict(w))
        except OverflowError as exc:print('limit',p,str(exc),dict(w))

from logic913 import Paths,Budget,defaultdict,Counter,TRUE,graph,matches
from call_paths import insert
from itertools import product,combinations
from collections import deque
from repair_rules import labels,valid

def distinct(dec,links,w):
    arcs=defaultdict(list)
    for i,dst,alias,src,v in links:arcs[src,v].append((i,dst,alias))
    records=defaultdict(lambda:defaultdict(set))
    q=deque()
    def push(slot,fact,term):
        if insert(records[slot][fact],term,w):
            w.charge('proofs',1,200000)
            w.charge('incidence',len(term),2000000)
            q.append((slot,fact,term))
    for f in dec:push((f[1],f[2]),f,frozenset([f[0]]))
    while q:
        key,f,t=q.popleft()
        if t not in records[key][f]:continue
        for v in [key[1],'*']:
            for i,dst,a in arcs.get((key[0],v),()):
                w.charge('traverse',len(t)+1)
                push((dst,key[1] if a=='*' else a),f,t|{i})
    return records

def origins(data,p,name,sig):
    return {f:terms for f,terms in data.get((p,name),{}).items() if matches(f[-1],sig)}
def firing(choices,m):
    return {f for f,row in choices.items() if any(s<=m for s in row)}

class Models:
    def __init__(self,V,rows,seeds,w):
        self.V=set(V)
        self.rows=sorted(set(map(tuple,rows)))
        self.by=defaultdict(list)
        self.forced=set()
        for c in self.rows:
            assert c
            w.charge('input',len(c),2000000)
            for t in c:
                assert abs(t) in V
                self.by[-t].append(c)
            if len(c)==1:self.forced.add(c[0])
        self.w=w
        self.seeds=seeds

    def find(self,need):
        self.split=False
        x=self.solve({},sorted(set(need)|self.forced),0)
        if x is not None:assert valid(x,self.rows) and all(x[abs(i)]==(i>0) for i in need)
        return x

    def solve(self,model,todo,d):
        if d>100:raise OverflowError('depth')
        w=self.w
        w.charge('nodes',1,2000000)
        w['depth']=max(w['depth'],d)
        w.charge('copy',len(model))
        m=model.copy()
        for t in todo:
            i=abs(t)
            if i in m:
                if m[i]!=(t>0):return None
                continue
            m[i]=t>0
            for c in self.by[t]:
                w.charge('bcp',len(c))
                if any(abs(v) in m and m[abs(v)]==(v>0) for v in c):continue
                free=[v for v in c if abs(v) not in m]
                if not free:return None
                if len(free)==1:todo.append(free[0])
        for seed in self.seeds:
            w.charge('fill',len(self.V))
            y=seed|m
            for c in self.rows:
                w.charge('test',len(c))
                if not valid(y,[c]):break
            else:return y
        self.split=True
        v=next(t for t in c if abs(t) not in m)
        for t in [v,-v]:
            x=self.solve(m,[t],d+1)
            if x is not None:return x
        return None

def test():
    from random import Random
    r=Random(914)
    sig=('name',)
    w=Budget()
    dec=[(1,'a','x',sig),(2,'b','x',sig)]
    edges=[(1,'a','x','b','x'),(0,'r','x','a','x')]
    s=origins(distinct(dec,edges,w),'r','x',sig)
    assert len(firing(s,{0,1,2}))==2 and len(firing(s,{0,1}))==1
    assert sorted(len(t) for proofs in s.values() for t in proofs)==[2,3]
    assert not distinct([],[(1,'a','x','b','x'),(2,'b','x','a','x')],w)
    V=range(1,6)
    allm=[dict(zip(V,v)) for v in product([False,True],repeat=5)]
    def term():return r.choice(list(V))*r.choice([-1,1])
    def name():return r.choice('xy')
    def id():return r.choice(list(V))
    def slot():return r.choice('abc')
    for _ in range(80):
        dec=list({(id(),slot(),name(),sig) for _ in range(4)})
        edges=[(id(),slot(),name(),slot(),name()) if r.randrange(2) else (id(),slot(),'*',slot(),'*') for _ in range(8)]
        d=distinct(dec,edges,w)
        b=Paths(dec,edges,w)
        for p,n in product('abc','xy'):
            s=origins(d,p,n,sig)
            for x in allm:
                m={i for i in V if x[i]}
                assert firing(s,m)==b.origins(p,n,sig,m).keys()
        rows={tuple(set(term() for _ in range(3))) for i in range(16)}
        M=Models(V,rows,[allm[0],allm[-1]],w)
        for j in range(8):
            need={term(),term()}
            sol=M.find(need)
            assert (sol is not None)==any(valid(x,rows|{(t,) for t in need}) for x in allm)
    return w

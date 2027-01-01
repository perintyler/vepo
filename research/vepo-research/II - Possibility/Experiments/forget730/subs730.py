from collections import Counter,defaultdict
from pathlib import Path
import ast,gc,resource
from math import prod
from attached_rules import TRUE
from order_blocks import Work
from repair_rules import holds,valid,labels
from preference_cores import simplify_units
from lift_constraints import components

def assemble(args,w):
    x,B,F,D,K=args
    assert valid(x,B)
    V=set(x)
    assert max(V,default=0)<TRUE
    # Negative-index-free flag namespace disjoint from switches and constants
    ids=list(range(TRUE+1,TRUE+len(K)+1))
    rows=set()
    def add(row):
        c=frozenset(row)-{-TRUE}
        w.charge('input',1+len(c),2000000)
        if TRUE not in c and not any(-i in c for i in c):rows.add(c)
    for c in F:add(c)
    for q in D.values():
        if all(holds(x,t) for t in q):
            for t in q:add([t])
        else:add([-t for t in q])
    for j,(_,q,_) in zip(ids,K):
        for t in q:add([-j,t])
        add([j]+[-t for t in q])
    s=simplify_units(rows,w)
    if not s:return None
    fixed,tail=s
    visible=set(ids)-set(map(abs,fixed))
    return visible,set(map(frozenset,tail)),V-set(map(abs,fixed))

class Forget:
    def __init__(self,w,limit):
        self.w=w
        self.limit=limit
        self.at=defaultdict(set)
        self.rows=set()
        self.high=0
        self.watch=defaultdict(list)
    def insert(self,c):
        if c in self.rows:return
        if len(c)>=3:
            for t in sorted(c):
                for d in self.watch[t]:
                    self.w.charge('subsume',1)
                    if d in self.rows and d<=c:return
        key=min(c,key=lambda t:(len(self.at[t]),t))
        if len(c)<=5:
            for d in list(self.at[key]):
                self.w.charge('back',1)
                if c<d:
                    self.rows.remove(d)
                    for t in d:self.at[t].remove(d)
        self.watch[key].append(c)
        self.w.charge('created',1+len(c),self.limit)
        if self.w["created"]%1024<len(c)+1:guard()
        self.high=max(self.high,len(c))
        self.rows.add(c)
        for i in c:self.at[i].add(c)
    def project(self,hidden,rows):
        for c in rows:self.insert(c)
        active={abs(t) for c in rows for t in c}&hidden
        def score(i):
            a,b=len(self.at[i]),len(self.at[-i])
            return a*b,a+b,i
        while active:
            self.w.charge("score",len(active))
            v=min(active,key=score)
            active.remove(v)
            a,b=list(self.at[v]),list(self.at[-v])
            for c in a+b:
                self.rows.remove(c)
                for t in c:self.at[t].remove(c)
            self.w.charge("pairs",len(a)*len(b))
            for x in a:
                for y in b:
                    self.w.charge("resolve",len(x)+len(y))
                    r=(x|y)-{v,-v}
                    if not r:return None
                    if not any(-j in r for j in r):self.insert(r)
            if not len(active)%32:guard()
        assert all(abs(t)>TRUE for c in self.rows for t in c)
        return frozenset(self.rows)

def guard():
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>RSS*1024**2:raise OverflowError("rss")
RSS=240

class Count:
    def __init__(self,w,limit):
        self.w=w
        self.limit=limit
        self.memo={}
    def solve(self,V,rows,pins=frozenset(),depth=0):
        if depth>400:raise OverflowError('depth')
        if rows is None:return 0
        s=simplify_units(rows|{frozenset([t]) for t in pins},self.w)
        if s is None:return 0
        fixed,tail=s
        tail=frozenset(map(frozenset,tail))
        active={abs(t) for c in tail for t in c}
        free=len(V)-len(active)-len(fixed)
        assert free>=0
        return self.visit(tail,active,depth)<<free
    def visit(self,rows,V,depth):
        if not rows:return 1
        if rows not in self.memo:
            if len(self.memo)%128==0:guard()
            self.w.charge('states',1,150000)
            self.w.charge('cache',sum(len(c)+1 for c in rows),self.limit)
            parts=list(components(rows,self.w))
            if len(parts)>1:
                r=prod(self.visit(c,{abs(t) for row in c for t in row},depth+1) for c in parts)
            else:
                freq=Counter(abs(t) for c in rows for t in c)
                pivot=min(V,key=lambda i:(-freq[i],i))
                r=sum(self.solve(V,rows,{t},depth+1) for t in [pivot,-pivot])
            self.memo[rows]=r
        return self.memo[rows]

def solve(args,w,limit=2000000):
    s=assemble(args,w)
    if not s:return 0
    visible,rows,hidden=s
    f=Forget(w,limit)
    rem=f.project(hidden,rows)
    w['width']=f.high
    w['clauses']=len(rem or ())
    del f
    return Count(w,limit).solve(visible,rem)

def trial(key,args,limit=2000000):
    gc.collect()
    w=Work()
    try:
        n=solve(args,w,limit)
        assert n
        prior=(Path(__file__).parent.parent/'moments729/scope.log').read_text().splitlines()
        for line in prior:
            if line.startswith('ok '+str(key)+' '):
                assert n==ast.literal_eval(line[line.rindex('('):])[0]
        print("ok",key,dict(w),n)
    except (OverflowError,RecursionError) as e:print("unknown",key,str(e),dict(w))
if __name__=='__main__':
    from scope719 import cases
    for key,args in cases():trial(key,args,600000)

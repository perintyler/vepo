from integer735 import *
from attached_rules import TRUE
from repair_rules import holds,valid,labels
from lift_constraints import reachable,components
from math import inf,comb
from itertools import combinations

def problem(args,w):
    x,B,F,D,K=args
    assert valid(x,B)
    n=max(x,default=0)
    assert 3*n<TRUE
    rows=set()
    def literal(t,offset):
        if abs(t)==TRUE:return t
        return (-1 if holds(x,t) else 1)*(abs(t)+offset)
    def add(row):
        c=frozenset(row)-{-TRUE}
        w.charge("input",1+len(c),2000000)
        if TRUE not in c and not any(-i in c for i in c):rows.add(c)
    obs={i:q for i,(_,q,_) in enumerate(K)}
    for theory,signals,offset in [(B,obs,0),(F,D,n)]:
        for row in theory:add([literal(t,offset) for t in row])
        for q in signals.values():
            terms=[literal(t,offset) for t in q]
            if all(holds(x,t) for t in q):
                for t in terms:add([t])
            else:add([-t for t in terms])
    pay={i+2*n for i in x}
    for i in x:
        add([-i,i+n,i+2*n])
        add([i,-i-n,i+2*n])
    physical=frozenset(rows)
    flags=set()
    for i,q in obs.items():
        j=TRUE+1+i
        flags.add(j)
        terms=[literal(t,n) for t in q]
        for t in terms:add([-j,t])
        add([j]+[-t for t in terms])
    return physical,rows,flags,pay,3*n

def optimizer(pay,w):
    cache={}
    def minimum(rows,depth=0):
        if depth>400:raise OverflowError("depth")
        if rows in cache:return cache[rows]
        w.charge("states",1,150000)
        w.charge("cells",sum(map(len,rows)),2000000)
        wrong=[c for c in rows if min(c)>0]
        if not wrong:return 0
        parts=list(components(rows,w))
        if len(parts)>1:v=sum(minimum(c,depth+1) for c in parts)
        else:
            i=min(min(wrong,key=lambda c:(len(c),sorted(c))))
            v=inf
            for t in (i,-i):
                s=simplify_units(rows|{frozenset([t])},w)
                if s is not None:
                    fixed,tail=s
                    v=min(v,len(fixed&pay)+minimum(reachable(frozenset(map(frozenset,tail)),w),depth+1))
        cache[rows]=v
        return v
    return minimum

def at_most(X,k,top,rows,w):
    X=sorted(X)
    if k>=len(X):return top
    def add(*ts):
        w.charge("budget",len(ts),2000000)
        rows.add(frozenset(ts))
    if k==0 or comb(len(X),k+1)<=250:
        for group in combinations(X,k+1):add(*(-i for i in group))
        return top
    prev=[]
    for i in X:
        curr=[]
        for j in range(min(len(prev)+1,k)):
            top+=1
            assert top<TRUE
            if j<len(prev):add(-prev[j],top)
            if j:add(-prev[j-1],-i,top)
            else:add(-i,top)
            curr.append(top)
        if len(prev)==k:add(-prev[-1],-i)
        prev=curr
    return top

def solve(args,w):
    physical,rows,flags,pay,top=problem(args,w)
    s=simplify_units(physical,w)
    if s is None:return None
    fixed,tail=s
    total=len(pay&fixed)
    tight=pay&fixed
    active=reachable(frozenset(map(frozenset,tail)),w)
    minimum=optimizer(pay,w)
    for c in components(active,w):
        variables={abs(t) for row in c for t in row}
        X=variables&pay
        g=minimum(c)
        if g==inf:return None
        w.charge("blocks",1)
        tight.update(X)
        total+=g
        top=at_most(X,g,top,rows,w)
    w["live"]=len(tight)
    rows.update(frozenset([-i]) for i in pay-tight)
    s=simplify_units(rows,w)
    assert s is not None
    fixed,tail=s
    a=form((flags-set(map(abs,fixed)),set(map(frozenset,tail)),None),w,True)
    assert a is not None
    count=integer(a,w)
    assert count>0
    return total,count

if __name__=='__main__':
    prev=(Path(__file__).parent.parent/'moments729/scope.log').read_text().splitlines()
    for key,args in cases():
        gc.collect()
        w=Limit()
        try:
            t=solve(args,w)
            print("ok",key,t,dict(w))
            for l in prev:
                if l.startswith("ok "+str(key)+" "):assert ast.literal_eval(l[l.rindex('('):])[2:]==t
        except (OverflowError,RecursionError) as e:print('unknown',key,str(e),dict(w))

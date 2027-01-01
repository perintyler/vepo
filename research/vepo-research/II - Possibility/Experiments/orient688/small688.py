from masks686 import *
from price_pruning import refuted
def literal(i,k):return i if abs(i)==TRUE else i+3000*k*(1 if i>0 else -1)
def key(j):return j+30000
def flip(i,k):return i+40000+3000*k
def encode(a,out,w,level):
    C=set()
    def add(*r):
        s=set(r)-{-TRUE}
        if TRUE in s or any(-t in s for t in s):return
        w.charge('build',len(s),2000000)
        C.add(tuple(sorted(s)))
    fresh=52000
    def term(r):
        nonlocal fresh
        fresh+=1
        assert fresh<TRUE
        for t in r:add(-fresh,t)
        return fresh
    assert max(a.x)<3000 and len(a.obs)<3000
    probes=set().union(*(scope(a.obs[j]) for c,d in out for j in d))
    for k,(c,d) in enumerate(sorted(out)):
        old=lambda i:literal(i,2*k)
        new=lambda i:literal(i,2*k+1)
        support=defaultdict(list)
        for F,f in [(a.B,old),(a.F,new)]:
            for r in sorted(F):
                add(*map(f,r))
                if F is a.F and level:
                    for t in r:
                        if abs(t) not in probes:continue
                        support[abs(t)].append(term({f(t)}|{-f(i) for i in r if i!=t}))
        for j,r in a.obs.items():
            for f,b in [(old,key(j)),(new,-key(j) if j in d else key(j))]:
                for i in r:add(-b,f(i))
                add(b,*(-f(i) for i in r))
            if j in d:
                probes.update(scope(r))
                add(*(flip(i,k) for i in scope(r)))
            elif level and len(scope(r))>=2:
                for t in r:
                    if abs(t) in probes:support[abs(t)].append(term({-key(j),-new(t)}|{new(i) for i in r if i!=t}|{flip(abs(i),k) for i in r if i!=t}))
        for i in sorted(a.x):
            u,v,b=old(i),new(i),flip(i,k)
            add(-u,v,b)
            add(u,-v,b)
            add(-u,-v,-b)
            add(u,v,-b)
            if level and i in probes:add(-b,*support[i])
    return C,probes
def infer(a,out,w,level,cap):
    I=set().union(*(d for c,d in out))
    C,P=encode(a,out,w,level)
    trials={key(j) for j in I}|{flip(i,k) for k in range(3) for i in P}
    for step in range(12):
        f,res=simplify_units(sorted(C),w)
        unresolved=sorted(i for i in trials if i not in f and -i not in f)
        checks=[t for i in unresolved for t in [i,-i]]
        hits={-i for i,ok in zip(checks,refuted(res,[(i,) for i in checks],w)) if ok}
        forced=[]
        for k,(c,d) in enumerate(sorted(out)):
            m={i for i in a.x if flip(i,k) in f or flip(i,k) in hits}
            forced.append(len(m))
            assert len(m)<=c[2]
            if cap and len(m)==c[2]:
                hits.update(-flip(i,k) for i in a.x.keys()-m if -flip(i,k) not in f)
        free=[j for j in sorted(I) if key(j) in unresolved]
        print('probe',level,step,len(C),len(res),len(hits),forced,free,dict(w))
        if not hits:
            assert all((key(j) in f)==(j in a.input) for j in I-set(free))
            return C,f,free
        C.update((t,) for t in hits)
    raise OverflowError('steps')
if __name__=='__main__':
    a,S,out=active()
    for i in [False,True]:infer(a,out,Work(),1,i)

from substitute697 import *
from pathlib import Path
import json
from itertools import combinations
def read():
    for l in Path(__file__).with_name('main.log').read_text().splitlines():
        if l.startswith('choice '):
            _,i,j,k,v,n,m,h=l.split(' ',7)
            yield int(i),(int(j),int(k),int(v),set(json.loads(h.split(']')[0]+']')))
def pack(p,x,V,b,choices):
    pay={}
    for i,(j,k,v,h) in choices.items():
        Q=set().union(*(scope(p.obs[t]) for t in h))
        if Q&V:continue
        paths={p.chunks[t][0] for t in h}
        assert paths.isdisjoint(b)
        assert i in Q and v in Q
        pay[i]=Q,paths,p.chunks[k][0]
    edges=set()
    for a,d in combinations(pay,2):
        A,P,u=pay[a]
        D,R,v=pay[d]
        if A&D or P&R and u!=v:
            edges.add(tuple(sorted([a,d])))
    print('conflict',len(edges),sorted(edges))
    best=set()
    for j in range(100):
        order=sorted(pay,key=lambda i:(choices[i][0]==choices[i][1],i))
        if j:Random(697+j).shuffle(order)
        U=set()
        for i in order:
            if not any(i in e and U.intersection(e) for e in edges):U.add(i)
        if len(U)>len(best):best=U
    return best
def mapped(x,f,q):
    live=set()
    for t in q:
        if abs(t) not in f:
            if holds(x,t):return None
        else:
            i=f[abs(t)]
            live.add(-i if holds(x,t) else i)
    return None if any(-i in live for i in live) else frozenset(live)
def block(p,x,choices,U,free=set()):
    old={i:i for i in U|free}
    new={i:i for i in free}
    for i in U:
        j,k,v,h=choices[i]
        if v!=i:new.update({i:i,v:i})
    return old,new
def validate(p,x,V,b,choices,U,free=set()):
    w=Work()
    support=set(V)
    owner={}
    for i in sorted(U):
        j,k,v,h=choices[i]
        Q=set().union(*(scope(p.obs[t]) for t in h))
        assert support.isdisjoint(Q) and i in Q and v in Q
        support.update(Q)
        path=p.chunks[k][0]
        assert j in h and k in h and h.isdisjoint(p.callers)
        for t in h:
            y,r,n=p.chunks[t]
            assert y not in b and owner.setdefault(y,path)==path
            assert t==k or n>p.chunks[k][2]
    old,new=block(p,x,choices,U,free)
    assert whole(x,old.keys(),p.base)
    def form(z,f,q):
        return mapped(z,f,tuple(-t for t in q))
    def affected(z,f):
        return {j:form(z,f,q) for j,q in p.obs.items()}
    before=affected(x,old)
    for i in U:
        j,k,v,h=choices[i]
        assert before[j] in [{i},{-i}] and all(not before[t] for t in h-{j})
        fixed={t:r for t,r in p.callers.items() if not before[t]}
        fixed.update({t:p.obs[t] for t in h})
        assert simplify_units(sorted(p.final|signed(fixed,p.active^{j})),w) is None
    assert not any(before[t] for t in p.callers if scope(p.obs[t])&U)
    for c,d,m in p.records:
        y=toggle(x,m)
        assert m<=V and valid(y,p.final)
        assert all(mapped(y,new,q) is None for q in p.final)
        after=affected(y,new)
        change={choices[i][1]:i for i in U}
        for j,r in before.items():
            t=after[j]
            if j in change:
                i=change[j]
                assert (r or t) in [{i},{-i}] and not (r and t)
                assert labels(x,{j:p.obs[j]})==labels(y,{j:p.obs[j]})
            elif j in d:assert not r and not t and r!=t
            else:assert r==t
    print('verify',len(U),len(free),dict(w))
if __name__=='__main__':
    args=params()
    choices=dict(read())
    U=pack(*args,choices)
    print('set',len(U),sorted(U))
    validate(*args,choices,U)

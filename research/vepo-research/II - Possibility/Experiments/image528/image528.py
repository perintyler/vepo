from source_ordinal import injective,segments,relation,quotient,read_snapshot,REFS,Work
from attachment_check import SOURCE,ROOT
from visit_route import targets
from collections import Counter,defaultdict
from functools import cache
import json

def recover():
    w=Work()
    old,new=map(read_snapshot,REFS)
    paths,labels,streams=segments(old,new,w)
    injective(streams,len(labels),w)
    clauses=relation(old,new,paths,streams,w)
    rep,C=quotient(set(range(1,len(labels)+1)),clauses,w)
    occ=defaultdict(set)
    arcs=defaultdict(set)
    roots=set()
    for p,stream in zip(paths,streams):
        if not SOURCE.fullmatch(p):continue
        if ROOT.fullmatch(p):roots.add(p)
        for g,buf in stream:
            v=rep[abs(g)]*(1 if g>0 else -1) if g else 0
            if v:occ[abs(v)].add(p)
            for opts in targets(p,buf):
                q,=[q for q in opts if q in paths]
                arcs[q].add((p,v))
    return [sorted(set(rep.values())),C,sorted(roots),{v:sorted(P) for v,P in occ.items()},
            {q:sorted(A) for q,A in arcs.items()},dict(w)]

T=900000
def encode(V,C,roots,occ,arcs,static=False):
    out=set(occ)
    hidden=set(V)-out
    clauses=set()
    count=max(V)
    def create():
        nonlocal count
        count+=1
        assert count<T
        return count
    def add(*args):
        r=set(args)-{-T}
        if T not in r and not any(-i in r for i in r):
            clauses.add(tuple(sorted(r)))
    memo={}
    def OR(args):
        a=set(args)-{-T}
        if not a:return -T
        if T in a or any(-i in a for i in a):return T
        if len(a)==1:return next(iter(a))
        key=tuple(sorted(a))
        if key not in memo:
            q=memo[key]=create()
            out.add(q)
            for v in key:add(-v,q)
            add(-q,*key)
        return memo[key]
    @cache
    def reach(p):
        if p in roots or static:return T
        byparent=defaultdict(list)
        for a,t in arcs[p]:byparent[a].append(t or T)
        return OR(-OR([-reach(a),-OR(lits)]) for a,lits in byparent.items())
    active={i:OR(reach(p) for p in occ[i]) for i in sorted(occ)}
    rename={}
    for i,r in active.items():
        if r!=T:
            v=rename[i]=create()
            hidden.add(v)
            add(-i,r)
            add(-i,v)
            add(i,-r,-v)
    for row in C:
        add(*(rename.get(abs(i),abs(i))*(1 if i>0 else -1) for i in row))
    assert all(abs(i) in out|hidden for r in clauses for i in r)
    return out,hidden,clauses,active,rename

def forget(hidden,C,w):
    uses=defaultdict(set)
    R=set()
    def put(c):
        R.add(c)
        for i in c:uses[i].add(c)
    for row in C:put(row)
    H=set(hidden)
    stack=[]
    while H:
        w.charge('rank',len(H))
        i=min(H,key=lambda j:(len(uses[j])*len(uses[-j]),len(uses[j])+len(uses[-j]),j))
        H.remove(i)
        A,B=uses[i],uses[-i]
        stack.append((i,sorted(A)))
        w.charge('resolve',len(A)*len(B),2000000)
        rows=set()
        for p in A:
            for q in B:
                s=(set(p)|set(q))-{i,-i}
                w.charge('terms',len(s))
                if not any(-j in s for j in s):rows.add(tuple(sorted(s)))
        for c in A|B:
            R.remove(c)
            for t in c:uses[t].remove(c)
        for c in rows:put(c)
        w['peak']=max(w['peak'],len(R))
        if len(R)>400000:raise OverflowError('rows')
    return sorted(R),stack

if __name__=='__main__':
    print(json.dumps(recover(),sort_keys=True))

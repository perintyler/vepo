from problem377 import *
from visit_proof import components,implications
from itertools import combinations,product
def resolve(Q):
    index=defaultdict(set)
    for row in Q:
        for v in row:
            core=tuple(i for i in row if i!=v)
            index[core].add(v)
    return {c:sorted(i for i in V if i>0 and -i in V)for c,V in index.items()if any(-j in V for j in V)}
def models(L,Q,w):
    order=sorted(L,key=lambda v:(-sum(v in c or -v in c for c in Q),v))
    checks=defaultdict(list)
    for c in Q:checks[max(map(abs,c),key=order.index)].append(c)
    def visit(j,S):
        w.charge("search",1)
        if j==len(order):
            w.charge('models',1,200000)
            yield frozenset(S);return
        v=order[j]
        for T in (S,S|{v}):
            w.charge("tests",sum(map(len,checks[v])))
            if valid(T,checks[v]):yield from visit(j+1,T)
    return list(visit(0,set()))
def inspect(L,Q):
    w=Work();M=models(L,Q,w)
    cols=defaultdict(list)
    groups=defaultdict(set)
    for i,S in enumerate(M):
        for v in S:cols[v].append(i)
    for v in L:groups[tuple(cols[v])].add(v)
    eq=sorted(sorted(G)for G in groups.values()if len(G)>1)
    mobile=set()
    for f in set().union(*L.values()):
        E={v for v in L if L[v]=={f}}
        base={}
        for S in M:
            other=base.setdefault(S-E,S)
            mobile.update(S^other)
    occ=resolve(Q)
    def classes(C):
        return sorted(sorted(g)for g in components(implications(set(L),C,w),w)if len(g)>1)
    print("models",len(M),"immobile",sorted(set(L)-mobile),"equal",eq)
    print("resolution",sorted(occ.items()))
    print("classes",classes(Q),classes(Q+list(occ)),w)
    return eq,classes(Q+list(occ))
if __name__=='__main__':
    L,Q,P=instance()
    E,G=inspect(L,Q)
    assert len(models(L,Q,Work()))==14004
    print("exhaustive-match",E==G)
    for i in (886,900,952):
        assert (-2127,-i,2132)in Q and (-2127,i,2132)in Q and (-2132,1616)in Q and (-1616,2127)in Q
    print("labels",[(v,sorted(L[v]))for v in (1616,2127,2132)])
    from gate364 import units
    w=Work()
    assert units(Q,{2174,-2177},w) is None and (-2177,2174)in Q
    for row in E:
        for v in row[1:]:
            assert all(units(Q+list(resolve(Q)),{s*row[0],-s*v},w) is None for s in (1,-1))
    print("failed pairs",w)
    for width,weights in [(3,{1}),(4,{1,3})]:
        L={v:{v}for v in range(1,width+1)}
        Q=[tuple(-i if i in S else i for i in L)for n in sorted(weights)for S in combinations(L,n)]
        assert inspect(L,Q)==([],[])
        assert all(len({tuple(i in X for i in pair)for X in models(L,Q,Work())})==4 for pair in combinations(L,2))

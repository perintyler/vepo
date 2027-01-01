from bounds331 import *
def policy(V,rules,L,k,w):
    rules=list(rules)
    needs={v:[]for v in V}
    for A,B in rules:
        assert A and B and not A&B and A|B<=V
        for b in B:needs[b].append(frozenset(A))
    for row in needs.values():row.sort(key=lambda q:(len(q),sorted(q)))
    S=set();path=[]
    def extend(D,P):
        w.charge('branches',1,1000000)
        if len(D)>120:raise OverflowError('depth')
        best=None
        for x in sorted(D):
            for A in needs[x]:
                w.charge('work',len(A))
                if A.isdisjoint(S) and A.isdisjoint(D):
                    if best is None or len(A)<len(best):best=A
                    if len(best)==1:break
            if best and len(best)==1:break
        if best is None:return D
        for y in sorted(best):
            if len(L[y]|P)<=k:
                z=extend(D|{y},P|L[y])
                if z:return z
        return None
    while S!=V:
        before=len(S)
        for x in sorted(V-S):
            if x not in S and len(L[x])<=k:
                z=extend({x},L[x])
                if z:
                    path.append(z);S.update(z)
        if before==len(S):return path,V-S
    t={x:j for j,row in enumerate(path)for x in row}
    assert len(t)==sum(map(len,path)) and max(files(r,L)for r in path)<=k
    assert all(min(t[x]for x in A)<=min(t[x]for x in B)for A,B in rules)
    return path,set()

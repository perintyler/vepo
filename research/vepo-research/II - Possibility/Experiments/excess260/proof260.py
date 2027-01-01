from boundary259 import *
r=strategy(L,R,A,w)
assert r
solo={15,18,31,43}
shared={i:union(1<<V[i][h][0]for h in indices(C[i]))for i in solo}
assert all(all(V[i][h][0]==V[i][h][1]for h in indices(C[i]))for i in solo)
print('shared',shared)
for i in range(len(L)):
    if i not in P:
        for a in indices(L[i]):
            u,v=r[i,a]
            assert all((a!=u)+(u!=v)+(v!=b)==(a!=b)for b in indices(R[i]))
def legal(F,x,M):
    return all(M[i][j][a]>>b&1 for (i,a),(j,b) in combinations(zip(F,x),2)if j in M[i])
def charge(x,y,recipe):
    return sum((a!=u)+(u!=v)+(v!=b)-(a!=b)for a,b,(u,v)in zip(x,y,recipe))
adj={i:[j for j,T in H[i].items()if j in P and any(C[j]&~T[a]for a in indices(C[i]))]for i in P}
assert sorted(scc(adj))==[[7],[14,20],[15],[16],[18],[31],[32],[43],[44]]
for F in scc(adj):
    for x in product(*(indices(L[i])for i in F)):
        if not legal(F,x,A):continue
        opts=[[h for h in indices(C[i])if all(all(T[h]>>V[j].index(r[j,c])&1 for c in indices(L[j]&A[i][j][a]))
            for j,T in H[i].items()if j not in P)]for i,a in zip(F,x)]
        recipes=[[V[i][h]for i,h in zip(F,z)]for z in product(*opts)if legal(F,z,H)]
        for y in product(*(indices(R[i])for i in F)):
            if not legal(F,y,A):continue
            w.charge('recipes',len(recipes)*len(F))
            cost=min(charge(x,y,q)for q in recipes)
            i=F[0]
            if i in solo:
                goal=int(not shared[i]&((1<<x[0])|(1<<y[0])))
                assert cost==goal
            elif i==14:
                assert y[1]in [9,10,11] and cost<=int(y[1]!=9)
            else:assert cost==0
assert not any(V[20][h][1]==11 for h in indices(C[20]))
# Recompute supports with the destination of the pivot pinned to 10.
D2=list(C)
D2[20]=sum(1<<h for h in indices(C[20])if V[20][h][1]==10)
J=g.close(tuple(D2),[20])
def values(i,m):
    return {V[i][a][0]for a in indices(m)}
block={14,20,25,26,27,29,30}
assert values(29,J[29])=={5,8}and values(30,J[30])=={1,5,8}
assert all(all(V[i][h][0]==V[i][h][1]for h in indices(C[i]))for i in block-{20})
# All combinations of these replacement choices are permitted, conditioned
# on the source pivot, regardless of the fixed choices outside the block.
for a in indices(L[20]):
    replacements={i:J[i]for i in block}
    replacements[20]=1<<V[20].index((a,10))
    assert replacements[20]&J[20]
    for i,M in replacements.items():
        for j,T in H[i].items():
            if j in block:other=replacements[j]
            elif i==20:
                assert j not in P
                other=union(1<<V[j].index(r[j,c])for c in indices(L[j]&A[i][j][a]))
            else:other=C[j]
            assert all(not other&~T[h]for h in indices(M)),(i,j,a)
R2=list(R);R2[20]=1<<10
orig=Graph.__new__(Graph);orig.A=A;orig.w=w
Y=orig.close(tuple(R2),[20])
for i in sorted(block-{20,29,30}):
    assert set(indices(Y[i]))<=values(i,J[i])
print('supports',{i:sorted(values(i,J[i]))for i in sorted(block)},w)

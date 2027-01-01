from boundary259 import *
r=strategy(L,R,A,w)
assert r
for i,m in enumerate(L):
    for a in indices(m):
        if i not in P:
            u,v=r[i,a]
            assert all(int(a!=u)+int(u!=v)+int(v!=b)==int(a!=b)for b in indices(R[i]))
adj={i:{j for j,T in H[i].items()if j in P and any(C[j]&~T[a]for a in indices(C[i]))}for i in P}
def good(F,x,M):return all(M[i][j][a]>>b&1 for (i,a),(j,b) in combinations(zip(F,x),2)if j in M[i])
out=0
for F in scc({i:sorted(G)for i,G in sorted(adj.items())}):
    cost=Counter(); gap=Counter()
    for x in product(*(indices(L[i])for i in F)):
        if not good(F,x,A):continue
        options=[[h for h in indices(C[i])if all(all(T[h]>>V[j].index(r[j,c])&1 for c in indices(L[j]&A[i][j][a]))
            for j,T in H[i].items()if j not in P)]for i,a in zip(F,x)]
        recipes=[[V[i][h]for i,h in zip(F,z)]for z in product(*options)if good(F,z,H)]
        assert recipes
        for y in product(*(indices(R[i])for i in F)):
            if not good(F,y,A):continue
            v=min(sum(int(a!=u)+int(u!=v)+int(v!=b)-int(a!=b)for a,b,(u,v)in zip(x,y,q))for q in recipes)
            cost[v]+=1
            low=min(sum(int(a!=u)+int(u!=v)+int(v!=b)-int(a!=b)for a,b,(u,v)in zip(x,y,[V[i][h]for i,h in zip(F,z)]))for z in product(*(indices(C[i])for i in F))if good(F,z,H))
            gap[v-low]+=1;assert low<=v
            w.charge('try',len(recipes)*len(F))
    print(F,cost,gap)
    out+=max(cost)
print('upper',out,w)

from boundary259 import *
for i in sorted(P):
    worst=0
    for a in indices(L[i]):
        allowed=[h for h in indices(C[i])if all(all(T[h]>>k&1 for k in indices(C[j])if A[i][j][a]>>V[j][k][0]&1)
            for j,T in H[i].items()if j not in P)]
        if not allowed:continue
        z=max(min(int(a!=u)+int(u!=v)+int(v!=b)-int(a!=b)for u,v in (V[i][h]for h in allowed))for b in indices(R[i]))
        if z>worst:print('witness',i,a,z,[V[i][h]for h in allowed])
        worst=max(worst,z)
    print('bound',i,worst,'groups',len([a for a in indices(L[i])]))

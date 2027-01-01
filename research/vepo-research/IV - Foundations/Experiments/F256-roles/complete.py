exec(open('search.py').read().split('for S,T in [((')[0])
def solve(W,I):
    n=len(I)
    M=[[Fraction(W[i][j]) for j in I]+[Fraction(1)] for i in I]
    piv=[]
    for j in range(n):
        k=next((i for i in range(len(piv),n) if M[i][j]),None)
        if k is None:continue
        row=M[k]
        p=len(piv)
        piv.append(j)
        M[k]=M[p]
        M[p]=[x/row[j] for x in row]
        for i in range(n):
            if i!=p and M[i][j]:
                M[i]=[x-M[i][j]*y for x,y in zip(M[i],M[p])]
    if any(r[-1] for r in M[len(piv):]):return None
    ans=[Fraction(0)]*15
    for i,j in enumerate(piv):ans[I[j]]=M[i][-1]
    return ans

def psd(M):
    for i in range(15):
        if M[i][i]<0:return False
        if M[i][i]==0:
            if any(M[i][i+1:]):return False
            continue
        for j in range(i+1,15):
            for k in range(i+1,15):
                M[j][k]-=M[j][i]*M[i][k]/M[i][i]
    return True
def certify(S):
    A=list(combinations(S,2))
    W=[[Fraction(2*sum(ok(a,b,c,d) for a,b in A),len(S)**2) for d in names] for c in names]
    approx=[[float(w) for w in row] for row in W]
    z=[1.0/15]*15
    for k in range(800):
        z=[x*sum(a*b for a,b in zip(row,z)) for x,row in zip(z,approx)]
        scale=sum(z)
        z=[x/scale for x in z]
    I=[i for i in range(15) if z[i]>0.0005]
    visited=set()
    while True:
        tick()
        assert tuple(I) not in visited,(S,I)
        visited.add(tuple(I))
        squared=[[sum(W[i][k]*W[k][j] for k in I) for j in range(15)] for i in range(15)]
        y=solve(squared,I)
        if y is None:
            I.remove(min(I,key=lambda i:z[i]))
            continue
        q=[sum(u*v for u,v in zip(row,y)) if i in I else Fraction(0) for i,row in enumerate(W)]
        assert all(sum(a*b for a,b in zip(W[i],q))==1 for i in I)
        if min(q)<0:
            I.remove(q.index(min(q)))
            continue
        w=[sum(a*b for a,b in zip(row,q)) for row in W]
        if max(w)>1:
            I.append(w.index(max(w)))
            continue
        v=1/sum(q)
        assert sum(a*b for a,b in zip(q,w))==sum(q)
        assert psd([[v*w[i]*w[j]-W[i][j] for j in range(15)] for i in range(15)])
        return v,[(i+1,str(x*v)) for i,x in enumerate(q) if x]

allcases=[]
for n in range(2,16):
    seen=set()
    for S in combinations(names,n):
        if S in seen:continue
        g=orbit(S)
        seen.update(g)
        ans=certify(S)
        if ans is None:print('unresolved',S)
        else:allcases.append((ans[0],S,ans[1]))
    assert len(seen)==comb(15,n)
for v,S,q in sorted(allcases,reverse=True)[:5]:print(v,S,q)
print('certified',len(allcases),cost)

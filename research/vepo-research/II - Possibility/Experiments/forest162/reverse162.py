from math import gcd
from itertools import product
def det(M):
    if len(M)==1:return M[0][0]
    return sum((-1)**i*x*det([row[:i]+row[i+1:] for row in M[1:]]) for i,x in enumerate(M[0]))
def ray(rows):
    d=len(rows)+1
    z=[(-1)**j*det([r[:j]+r[j+1:] for r in rows]) for j in range(d)]
    if max(z)<0:z=[-u for u in z]
    assert min(z)>0 and all(sum(a*b for a,b in zip(z,r))==0 for r in rows)
    return tuple(u//gcd(*z) for u in z)
def delta(d,N,i,j):return 10*d*N*((i==j)-(j==d-1))
def split(n,value):
    assert 0<=value<=n
    weights=[]
    a=1
    while n:
        weights.append(min(a,n))
        n-=weights[-1]
        a*=2
    for k in reversed(weights):
        use=value>=k
        if use:value-=k
        yield k,use
    assert value==0
def verify(d,N,rows,p):
    total=0
    for i,r in enumerate(rows):
        C=10*d
        H=(C+2)*N
        u=[delta(d,N,i,j) for j in range(d)]
        leaves=[(sum(((C+1)*N+s*v)*a for v,a in zip(u,p)),s>0) for s in (1,-1)]
        for j,x in enumerate(r):
            # represent every requested subset sum with the same leaf weights
            for a,use in split(2*N,N+x-u[j]):leaves.append((p[j]*a,use))
        assert sum(a for a,side in leaves)==2*H*sum(p)
        assert sum(a for a,side in leaves if side)==H*sum(p)
        seq=[k for k,(_,side) in enumerate(leaves) if side]+[len(leaves)]
        seq.extend(k for k,(_,side) in enumerate(leaves) if not side)
        peak=cut=0
        for j in seq:
            if j==len(leaves):cut=sum(a for a,s in leaves)-cut
            else:cut+=leaves[j][0]*(1 if leaves[j][1] else -1)
            peak=max(peak,cut)
        assert cut==0 and peak==H*sum(p)
        total+=len(seq)
    return total
def test(d,N):
    C=10*d
    sets=[]
    for i in range(d-1):
        box=range(-N,1 if d==4 and i==0 else N+1)
        sets.append([tuple(delta(d,N,i,j)+v for j,v in enumerate(q)) for q in product(box,repeat=d)])
    rays=set()
    maximum=0
    for k,rows in enumerate(product(*sets)):
        p=ray(rows)
        if not k%101:vertices=verify(d,N,rows,p)
        rays.add(p)
        maximum=max(maximum,max(p))
    assert len(rays)<=250000
    print(d,N,vertices,k+1,len(rays),maximum,'identical upper',(2*N+1)**d,flush=True)
if __name__=='__main__':
    for d,n in [(3,1),(3,2),(3,3),(4,1)]:test(d,n)

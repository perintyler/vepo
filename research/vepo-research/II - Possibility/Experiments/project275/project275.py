from guard274 import *
from fixed252 import ADD
from functools import lru_cache

def layers(V,w):
    d=len(V[0])
    E=[[0]*len(V)for _ in range(max(1,d)+1)]
    w.charge('distance',d*len(V)*(len(V)-1)//2)
    for i,v in enumerate(V):
        for j in range(i):
            row=E[sum(a!=b for a,b in zip(v,V[j]))]
            row[i]|=1<<j
            row[j]|=1<<i
    for k in range(1,len(E)):
        for i in range(len(V)):E[k][i]|=E[k-1][i]
        yield E[k]

def assign(E,R,w):
    by=defaultdict(int)
    for i,m in enumerate(R):by[m]|=1<<i
    owner=[None]*len(R)
    roots=[]
    for r,X in sorted(by.items()):
        w.charge("select",len(by))
        lower=union(Y for q,Y in by.items()if q!=r and not q&~r)
        while X:
            b=X&-X
            C=reach(E,b,X,w)
            L=union(E[i]&lower for i in indices(C))
            if L:
                u=owner[(L&-L).bit_length()-1]
                assert u is not None
            else:
                u=b.bit_length()-1
                roots.append(u)
            for i in indices(C):owner[i]=u
            X^=C
    assert R[roots[0]]==0
    return roots,owner

def project(E,R,w):
    U,A=assign(E,R,w)
    Z=defaultdict(set)
    if len(U)==1:return U,Z
    members=defaultdict(int)
    for i,a in enumerate(A):members[a]|=1<<i
    for i,a in enumerate(A):
        D=E[i]&~members[a]&((1<<i)-1)
        w.charge("edges",D.bit_count())
        for j in indices(D):
            b=A[j]
            m=R[i]|R[j]
            row=Z[min(a,b),max(a,b)]
            w.charge("subs",len(row)+1)
            if any(not q&~m for q in row):continue
            w.charge("accept",1,250000)
            row.difference_update([q for q in row if not m&~q])
            row.add(m)
    return U,Z

def connect(U,Z,R,H,order,w):
    add=ADD([[0,1]for i in order],w)
    @lru_cache(None)
    def guard(m):
        z=-1
        for i in reversed(range(len(order))):
            if m>>order[i]&1:z=add.node(i,[0,z])
        return z
    @lru_cache(None)
    def neg(z):
        if z<=0:return -1-z
        i,ch=add.N[z]
        return add.node(i,[neg(t)for t in ch])
    guards={}
    for edge,row in sorted(Z.items()):
        q=0
        for m in sorted(row):q=add.op('or',q,guard(m))
        guards[edge]=q
    near={i:0 for i in U}
    near[U[0]]=-1
    for _ in U:
        old=dict(near)
        for (a,b),edge in guards.items():
            for i,j in ((a,b),(b,a)):
                if near[j]==guard(R[j]):continue
                near[j]=add.op('or',near[j],add.op('and',near[i],edge))
        if near==old:break
    else:raise AssertionError
    ans=-1
    for i in U:
        ans=add.op('and',ans,add.op('or',neg(guard(R[i])),near[i]))
    suffix=[0]
    for i in order[::-1]:suffix.append(suffix[-1]+H[i])
    suffix.reverse()
    @lru_cache(None)
    def count(z):
        if z<=0:return -z
        i,(l,h)=add.N[z]
        v=0
        for n,x in [((1<<H[order[i]])-1,l),(1,h)]:
            v+=n*count(x)<<(suffix[i+1]-suffix[add.top(x)])
        return v
    weight=count(ans)<<suffix[0]-suffix[add.top(ans)]
    add.apply.cache_clear()
    return weight,add,ans,count.cache_info().currsize

def spectrum275(V,R,H,order,w,verbose=True):
    last=0
    hist={}
    for k,E in enumerate(layers(V,w),1):
        U,Z=project(E,R,w)
        v=Work()
        value,add,z,used=connect(U,Z,R,H,order,v)
        assert last<=value
        if value!=last:hist[k]=value-last
        last=value
        if verbose:print('threshold',k,len(U),len(Z),sum(map(len,Z.values())),used,v,w,flush=True)
        if value==1<<sum(H):break
    assert last==1<<sum(H)
    return hist

if __name__=='__main__':
    for label,Q,T,w in original(sys.argv[1:]):
        V,R,H=build(Q,T,w)
        print("groups",H)
        out=spectrum275(V,R,H,list(range(len(H))),w)
        print("result",label,out,flush=True)
        if label!='B':
            assert ('spectrum '+label+' '+str(out)+' Work')in (Path(__file__).parent.parent/'spectrum273'/'fixed.log').read_text()

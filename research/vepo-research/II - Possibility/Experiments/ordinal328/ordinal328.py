from choose328 import *
from random import Random
def address(index,k,w,model=None):
    N,A,f=index
    assert N>0
    if model is None:assert 0<=k<N
    else:k=0
    bits=[None]*len(A)
    def evaluate(edge):
        x,i=edge
        while i:
            w.charge('hops',1)
            j,a,b=f.nodes[i]
            assert bits[j]!=None
            m,i=b if bits[j]else a
            x*=m
        return x
    values={}
    for j in reversed(range(len(A))):
        v,z=A[j]
        bits[j]=False
        a=evaluate(z)
        bits[j]=True
        b=evaluate(z)
        assert min(a,b)>=0 and a+b
        left,r=divmod(N*a,a+b)
        assert not r
        bit=k>=left if model is None else model[v]
        if bit:
            k+=-left if model is None else left
            N-=left
        else:N=left
        assert N>0
        values[v]=bits[j]=bit
        w.charge("splits",1)
    assert N==1
    if model is None:
        assert k==0
        return values
    return k
def main():
    X,D=inputs()
    rep={i:min(row)for row in components(implications(X,D,Work()),Work())for i in row}
    V,C=reduced322()
    assert V==set(rep.values())
    rng=Random(328)
    w=Work();totals=Counter();directory=[]
    def visit(path,n,R):
        fixed,rest=simplify(C,path,w)
        assert len(fixed)==n and rest==R and set(path)<=fixed
        U=V-set(map(abs,fixed))
        assert support(R)<=U
        if path==(900,-1326,-1787,-1884):return refine(path,n,R)
        local=Work()
        w.charge("trials",1,20)
        order,width=order322(graph322(U,R,10**6),True,local)
        try:index=direct(U,R,order,local)
        except OverflowError as e:
            print("limit",path,e,local,flush=True)
            return refine(path,n,R)
        z,A,f=index
        start=sum(q for p,q in directory)
        directory.append((path,z))
        qwork=Work()
        for k in [0,z-1,z//2]+[rng.randrange(z)for _ in range(9)]:
            M=address(index,k,qwork)
            assert address(index,None,qwork,M)==k
            M.update({abs(x):x>0 for x in fixed})
            Y={i if M[rep[i]] else -i for i in X}
            assert set(path)<=Y and all(any(x in Y for x in c)for c in D)
        totals.update(qwork)
        totals.update({k:local[k]for k in ('apply','index','rank','nodes')})
        print("leaf",path,z.bit_length(),sha256(str(z).encode()).hexdigest(),local['index'],qwork,flush=True)
        return z
    def refine(path,n,R):
        assert len(path)<7
        u=choose(R,w)
        assert u in support(R)
        total=0
        for x in (u,-u):
            S,m=restrict(R,[x],w)
            if S!=None:total+=visit(path+(x,),n+m,S)
        return total
    for path,n,R in leaves(V,C,tree,w):visit(path,n,R)
    a=sum(q for p,q in directory)
    expected=int((Path(__file__).parent.parent/'contract325'/'continued.log').read_text().split('total ')[-1].split()[0])
    assert a==expected
    print("verified",len(directory),sha256(str(a).encode()).hexdigest(),totals,w)
if __name__=='__main__':main()

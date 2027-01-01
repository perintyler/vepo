from verify655 import *
from joined654 import project,pareto,merge,unit
from repair_frontier import options
from repair_rules import valid,toggle,labels
from proof636 import model

def local(ix,x,w):
    try:return pareto([((len(S),len(P),n),tuple(sorted(S))) for S,P,n in options(ix,x,w,True)])
    except KeyError:return None

def full(plan,x,w):
    out=unit
    for ix in plan:
        z=local(ix,x,w)
        if z is None:return None
        out=merge(out,z,w)
    return out

def support(ix):
    return set().union(*(scope(r) for r in ix.guards),
       *(scope(r) for options0 in ix.table.values() for S,L,T in options0 for r in [*L,*(q for p,q,n in T)]))

def compare(k,target,docs):
    a,b,c,d,t,E=docs[k]
    V,F,G,D,K,R=docs[target]
    plan=rename(E,naming(t,K))
    w=Work()
    try:accepted=verify(plan,F,G,D,chunks(K),w)
    except Decline:accepted=False
    assert len(plan)==len(R._indices)
    bad=0
    example=None
    h=Work()
    for src,dst in zip(plan,R._indices,strict=True):
        assert src.guards==dst.guards
        bits=sorted(support(src)|support(dst))
        assert len(bits)<=14
        rows,archive,fixed=project(V,F,bits,h)
        for vals in product([False,True],repeat=len(bits)):
            x=dict(zip(bits,vals))
            if not valid(x,rows):continue
            h.charge('cases',1,200000)
            if local(src,x,h)==local(dst,x,h):continue
            bad+=1
            if example is not None:continue
            z=dict(x)
            z.update({abs(t):t>0 for t in fixed})
            for i,r in reversed(archive):
                z[i]=False
                z[i]=not valid(z,r)
            assert set(z)==V and valid(z,F)
            new=full(plan,z,h)
            ref=full(R._indices,z,h)
            assert new!=ref
            example=z
            invalid=[]
            for cost,S in new or ():
                y=toggle(z,S)
                if not valid(y,F+G) or labels(y,D)!=labels(z,D):invalid.append(S)
            print("witness",k,target,new,ref,'invalid',invalid,hex(sum(1<<j for j in V if z[j])))
    print("check",k,target,accepted,bad,dict(h))
    assert not (accepted and bad)

if __name__=='__main__':
    docs={p[1:]:(V,F,G,D,K,Frontier(F,G,D,chunks(K))) for p,V,F,G,D,K in data() if p[0]==16}
    for k in docs:
        for target in [(8-k[0],k[1]),(8-k[0],1-k[1])]:
            compare(k,target,docs)
